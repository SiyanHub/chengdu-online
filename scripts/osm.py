"""Extract Chengdu using the OSM boundary, keeping original IDs and geographic coordinates."""
import osmium as o, time, shapely as s, numpy as np, pickle, json
from collections import defaultdict,Counter
from pathlib import Path
src='raw/sichuan.osm.pbf'
city=2110264
factory=o.geom.WKBFactory()
def run():
 start=time.time()
 for r in o.FileProcessor(src,o.osm.RELATION).with_filter(o.filter.IdFilter([city])):
  ids=[m.ref for m in r.members if m.role=='subarea']+[city]
 areas={}; features=defaultdict(list); bad=Counter()
 proc=o.FileProcessor(src).with_areas().with_filter(o.filter.KeyFilter('building','building:part','boundary','highway','landuse','waterway','natural','leisure','railway','aeroway','tourism','man_made','place','historic','amenity','shop','public_transport','name'))
 timestamp=proc.header.get('osmosis_replication_timestamp')
 for f in proc:
  t=f.tags
  if f.is_relation(): continue
  if f.is_area() and not f.from_way() and f.orig_id() in ids:
   g=s.from_wkb(factory.create_multipolygon(f))
   areas[f.orig_id()]=(g,dict(t))
   print('boundary',f.orig_id(),t.get('name'),g.bounds,flush=True);continue
  cat=None
  if f.is_node():
   if t.get('name') is None or not (102.92<f.location.lon<104.97 and 30.03<f.location.lat<31.50):continue
   if any(k in t for k in ('tourism','place','historic','railway','man_made','leisure','aeroway','shop','amenity','public_transport','building','natural')):
    features['poi'].append((f.location.lon,f.location.lat,dict(t),f'n{f.id}'))
   continue
  if f.is_way():
   if 'highway' in t and t.get('area')!='yes' and t['highway'] not in ('construction','proposed','abandoned','planned','disused','elevator','razed'):
    cat='road'
   elif t.get('railway') in ('rail','tram','light_rail','subway','monorail','narrow_gauge'):cat='rail'
   elif t.get('aeroway') in ('runway','taxiway') and t.get('area')!='yes':cat='runway'
   elif t.get('waterway') in ('river','stream','canal','drain','ditch'):cat='river'
   if not cat or len(f.nodes)<2:continue
   loc=f.nodes[0].location
   if not loc.valid() or not (102.82<loc.lon<105.07 and 29.93<loc.lat<31.60):continue
  else:
   if t.get('building:part') not in (None,'no'):cat='part'
   elif t.get('building') not in (None,'no','demolished','ruins','proposed'):cat='bld'
   elif t.get('natural') in ('water','bay','wetland') or t.get('waterway') in ('riverbank','dock') or t.get('landuse') in ('reservoir','basin','aquaculture'):cat='water'
   elif (t.get('leisure') in ('park','garden','nature_reserve','golf_course','pitch','recreation_ground','playground') or t.get('landuse') in ('grass','forest','meadow','village_green','recreation_ground','allotments','flowerbed','orchard','plant_nursery') or t.get('natural') in ('wood','scrub','grassland','heath')):cat='park'
   elif t.get('aeroway') in ('apron','runway','taxiway') or t.get('area:highway') or t.get('place')=='square' or t.get('amenity')=='parking' or ('highway' in t and t.get('area')=='yes'):cat='paving'
   elif t.get('landuse') in ('residential','industrial','commercial','retail','construction','education','brownfield','railway','institutional') or t.get('amenity') in ('university','school','hospital','college'):cat='land'
   elif t.get('name') and ('tourism' in t or 'historic' in t or 'leisure' in t or 'place' in t or 'aeroway' in t or 'amenity' in t or 'man_made' in t):cat='site'
   else:continue
   ring=next(iter(f.outer_rings()),None)
   if not ring:bad[cat+'_no_outer']+=1;continue
   loc=ring[0].location
   if not loc.valid() or not (102.82<loc.lon<105.07 and 29.93<loc.lat<31.60):continue
  try:
   wkb=(factory.create_linestring(f) if f.is_way() else factory.create_multipolygon(f))
   features[cat].append((bytes.fromhex(wkb),dict(t),'w'+str(f.id) if f.is_way() else ('w' if f.from_way() else 'r')+str(f.orig_id())))
  except (RuntimeError,ValueError) as e:bad[cat]+=1
 print('read',time.time()-start,'skips',bad,flush=True)
 assert city in areas and len(areas)>=21
 boundary=areas[city][0]
 s.prepare(boundary)
 path=Path('cache')
 with (path/'borders.pkl').open('wb') as out:pickle.dump(areas,out)
 counts={}
 for k,items in features.items():
  if k=='poi':
   keep=s.contains_xy(boundary,*np.asarray([it[:2] for it in items]).T)
   data=[item for item,b in zip(items,keep) if b]
  else:
   geoms=s.from_wkb([t[0] for t in items])
   keep=s.intersects(boundary,geoms)
   data=[(g,t[1],t[2]) for g,t in zip(geoms[keep],(v for v,b in zip(items,keep) if b))]
  counts[k]=len(data)
  print(k,len(items),'=>',len(data),flush=True)
  with (path/(k+'.pkl')).open('wb') as out:pickle.dump(data,out,protocol=5)
  items.clear()
 (path/'osm.json').write_text(json.dumps(dict(timestamp=timestamp,counts=counts,errors=bad),indent=2),encoding='utf-8')
 print('total',time.time()-start)
if __name__=='__main__':run()

