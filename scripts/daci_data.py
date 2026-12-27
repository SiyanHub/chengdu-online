"""Build the local Taikoo Li and Daci Temple input independently from the viewer.

Run only while the original GIS caches plus local terrain are present. The
small source.json is sufficient for subsequent model builds.
"""
from base import *
from math import sin,cos,radians
from shapely.affinity import rotate,translate
from pathlib import Path
HERE=Path('checks/daci')
FILE=HERE/'source.json'
KEY='0_0'
CENTER=(1693.02,-393.17)
ANGLE=radians(-27.4)
def local(g):return translate(rotate(g,-ANGLE,CENTER,use_radians=True),-CENTER[0],-CENTER[1])
def world(g):return rotate(translate(g,*CENTER),ANGLE,CENTER,use_radians=True)
def capture():
 from stock import stock,manual
 from terrain import sample,raster
 from roads import style
 HERE.mkdir(exist_ok=True,parents=True)
 scope=s.box(-136,-234,174,175)
 window=world(scope)
 snapshot=dict(frame=dict(center_m=CENTER,angle_rad=ANGLE,longitude_latitude=ORIGIN,projection=CRS),
  buildings={},walks={},land={},places=[],entries=[])
 for g,oid,name,h,mn,src,lv,use,pt,t in stock(KEY)[0]:
  if not window.intersects(g):continue
  snapshot['buildings'][oid]=dict(name=name,height_m=float(h),min_m=float(mn),source=src,levels=int(lv),kind=use,
    outline=s.to_wkt(g,rounding_precision=6),manual=oid in manual(),tags={k:v for k,v in t.items()
    if k in ('roof:shape','roof:height','height','building:levels','building:material','colour','amenity','_parent')})
 lon=lonlat(window)
 s.prepare(lon)
 for group in ('land','park','site','paving','water','road'):
  vals=data(group)
  idx=np.flatnonzero(s.intersects(lon,np.array([g for g,*_ in vals])))
  for i in idx:
   g,t,oid=vals[i]
   name=label(t)
   geom=xy(g)
   if group=='road':
    typ,rank,w,level=style(group,t)
    if level<0:continue
    snapshot['walks'][oid]=dict(name=name,road_rank=rank,width_default_m=round(w,3),type=typ,layer=level,
      tags={k:v for k,v in t.items()if k in ('width','access','covered','surface','bridge')},
      line=s.to_wkt(geom,rounding_precision=6))
   else:
    if geom.area>200000:continue
    snapshot['land'][oid]=dict(name=name,kind=group,outline=s.to_wkt(geom,rounding_precision=6),
      tags={k:v for k,v in t.items()if k in ('landuse','amenity','tourism','historic','shop','religion','surface','access')})
 for x,n,t,oid in data('poi'):
  x,y=proj.transform(x,n)
  if not window.intersects(s.Point(x,y)):continue
  if not label(t):continue
  snapshot['places'].append([label(t),round(x,3),round(y,3),oid])
 for x,y,kind,t,oid in data('street_nodes'):
  if not window.intersects(s.Point(x,y))or kind not in ('lift_gate','gate','bollard','artwork','attraction'):continue
  snapshot['entries'].append([oid,kind,round(x,3),round(y,3),label(t)])
 west=1248;east=2144;south=-864;north=32
 x=np.arange(west,east+1,32);y=np.arange(north,south-1,-32)
 level=sample(raster('h'),*np.meshgrid(x,y))
 snapshot['dem']=dict(west=west,north=north,step=32,matrix=level.tolist())
 dump(FILE,snapshot,True)
 print('snapshot',*(len(snapshot[f])for f in ('buildings','walks','places','land','entries')),FILE.stat().st_size)
if __name__=='__main__':capture()