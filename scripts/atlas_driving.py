"""Pack the local navigation diagram. Shape groups are derived from OSM, like the city.
Source rows and the high-resolution runtime geometry stay unchanged. This layer is
solely a visual aid to destination selection, never a connection or speed hint.
"""
from base import projected,parts,bounds,label,s,Path
import gzip, json


def build():
    extent, districts=bounds()
    s.prepare(extent)
    items=[]
    for layer,category in [('land',0),('park',1),('water',2)]:
        geom,tags,_=projected(layer)
        keep=(s.area(geom)>255)&s.intersects(extent,geom)
        for g,t,ok in zip(geom,tags,keep):
            if not ok:continue
            if category==0 and t.get('landuse') in {'construction','military'}:continue
            useful = category!=0 or bool(t.get('amenity') in ('university','hospital','school'))
            text=label(t) if useful else ''
            shape=g.simplify(1.8 if category!=0 else 2.45)
            for p in parts(shape):
                if p.area<245:continue
                if not s.contains(extent,p):
                    clipped=s.intersection(s.make_valid(p),extent)
                else:clipped=p
                for region in parts(clipped):
                    if region.area<245:continue
                    paths=[]
                    for r in [region.exterior,*region.interiors]:
                        pts=(s.get_coordinates(r)[:-1]*2).round().astype('i4').reshape(-1).tolist()
                        if len(pts)>=6:paths.append(pts)
                    if not paths:continue
                    center=region.representative_point()
                    items.append([category, round(region.area),text[:32],round(center.x),round(center.y),
                                  *[round(q) for q in region.bounds],paths])
    return items


if __name__=='__main__':
    data=build()
    raw=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
    blob=gzip.compress(raw,compresslevel=7,mtime=0)
    assert gzip.decompress(blob)==raw
    dest=Path('city/v2/route/context.bin')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(blob)
    print('Shapes',len(data),'named',sum(bool(row[2]) for row in data),'bytes',len(blob))