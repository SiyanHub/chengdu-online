"""Preserve only the measured streets, polygons and local DEM needed by the alley model."""
from base import *
from pathlib import Path
from math import sin,cos,radians
from shapely.affinity import rotate,translate

HERE=Path('checks/kuanzhai')
FILE=HERE/'source.json'
KEY='0_0'
NAMES={'w355848641':'宽巷子','w188099179':'窄巷子','w306455471':'井巷子','w834227925':'支矶石街',
       'w352188736':'下同仁路','w806416279':'长顺上街'}
CENTER=(-1000.2384800749426,652.3794810313213)
ANGLE=radians(-27.4)
def local(g):return translate(rotate(g,-ANGLE,CENTER,use_radians=True),-CENTER[0],-CENTER[1])
def world(g):return rotate(translate(g,*CENTER),ANGLE,CENTER,use_radians=True)
def capture():
 from stock import stock,manual
 from terrain import sample,raster
 from surface_data import array
 from roads import load_lines
 HERE.mkdir(exist_ok=True,parents=True)
 scope=s.box(-435,-129,78,82);window=world(scope)
 snapshot=dict(frame=dict(center_m=CENTER,angle_rad=ANGLE,longitude_latitude=ORIGIN,projection=CRS),
   note='OSM road widths may be defaults. Heights in this snapshot include remote estimates. See research/kuanzhai.md. Coordinates in projected metres.',
   buildings={},walks={},land=[],places=[])
 for g,oid,t,h,mn,src,lv,use,pt,info in stock(KEY)[0]:
  if not window.intersects(g):continue
  snapshot['buildings'][oid]=dict(name=t,height_m=float(h),min_m=float(mn),source=src,levels=int(lv),kind=use,
       outline=s.to_wkt(g,rounding_precision=6),protected=bool(mn or lv or src not in ('match','grid','cb','blend','thin','rule')or oid in manual()),
       tags={k:v for k,v in info.items() if k in ('addr:housenumber','addr:street','roof:shape','building:material','building:colour','_parent')})
 for oid,g,rank,width,level,*r in data('traffic/'+KEY)[0]:
  if not window.intersects(g) or level:continue
  snapshot['walks'][oid]=dict(road_rank=int(rank),width_default_m=round(float(width),3),name=NAMES.get(oid,''),line=s.to_wkt(g,rounding_precision=6))
 for kind,g,*r in load_lines(0,0):
  if kind not in ('paving','park','water')or not g.intersects(window):continue
  snapshot['land'].append([kind,r[0],s.to_wkt(g,rounding_precision=4)])
 for t,x,y,en,oid in data('places'):
  if not window.intersects(s.Point(x,y)):continue
  if oid in snapshot['walks']:snapshot['walks'][oid]['name']=t
  if oid.startswith('n') or any(w in t for w in ('巷','广场','街','院')):snapshot['places'].append([t,x,y,oid])
 # This exact DEM window uses the same NW-SE projection and triangle split as terrain.py.
 west=-1632;east=-736;south=288;north=1120
 x=np.arange(west,east+1,32);y=np.arange(north,south-1,-32)
 level=sample(raster('h'),*np.meshgrid(x,y))
 snapshot['dem']=dict(west=west,north=north,step=32,matrix=level.tolist())
 dump(FILE,snapshot,True)
 rows=[]
 for layer in ('lc','chm'):
  raster=array(KEY,layer)
  assert raster.shape==(4096,4096)
  rows.append(raster[2048-north:2048-south,2048+west:2048+east])
 # Use this temporary numeric crop only to examine roof, garden and canopy hypotheses.
 np.savez_compressed(HERE/'land.npz',lc=rows[0],chm=rows[1],left=west,top=north)
 print('snapshot',len(snapshot['buildings']),len(snapshot['walks']),len(snapshot['places']),len(snapshot['land']),FILE.stat().st_size)
if __name__=='__main__':capture()
