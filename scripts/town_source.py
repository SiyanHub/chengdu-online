"""Capture the Luodai old town inputs. Rerun only with complete GIS source caches."""
from base import *
from zipfile import ZipFile
from shapely.affinity import translate
HERE=Path('checks/town')
FILE=HERE/'source.json'
CENTER=(25211.,-2199.)
KEYS=('6_-1','6_0')
MAIN=('w289407988','w477907351')
SIDES=('w477907350','w477907352','w477907354','w485442035','w477909207','w478058859')
def local(g):return translate(g,-CENTER[0],-CENTER[1])
def world(g):return translate(g,*CENTER)
def capture():
 from stock import stock,manual
 from terrain import sample,raster
 from roads import style
 HERE.mkdir(exist_ok=True,parents=True)
 records=dict(frame=dict(center_m=CENTER,longitude_latitude=ORIGIN,projection=CRS),
    buildings={},walks={},places=[],land={},nodes=[],trees=[])
 window=world(s.box(-560,-305,472,337))
 ll=lonlat(window)
 for group in ('road','paving','site','land','park','water','bld'):
  vals=data(group)
  mask=s.intersects(ll,np.array([g for g,*_ in vals]))
  for i in np.nonzero(mask)[0]:
   g,t,oid=vals[i]; geom=xy(g)
   name=label(t)
   if group=='road':
    typ,rank,w,level=style(group,t)
    if level<0:continue
    records['walks'][oid]=dict(name=name,road_rank=rank,width_default_m=round(w,3),type=typ,layer=level,
     tags={k:v for k,v in t.items()if k in ('width','access','covered','surface','bridge','highway')},
     line=s.to_wkt(geom,rounding_precision=5))
   elif group=='bld':
    if name:records['places'].append([name,*np.round(geom.centroid.coords[0],3),oid])
   elif geom.area<800000:
    records['land'][oid]=dict(name=name,kind=group,outline=s.to_wkt(geom,rounding_precision=4),
     tags={k:v for k,v in t.items()if k in ('landuse','amenity','tourism','historic','shop','surface','access','leisure')})
 for x,n,t,oid in data('poi'):
  x,y=proj.transform(x,n)
  if window.contains(s.Point(x,y))and label(t):records['places'].append([label(t),round(x,3),round(y,3),oid])
 for x,y,kind,t,oid in data('street_nodes'):
  if window.contains(s.Point(x,y)):records['nodes'].append([oid,kind,round(x,3),round(y,3),label(t)])
 axes=s.union_all([s.from_wkt(records['walks'][o]['line'])for o in (*MAIN,*SIDES)])
 mask=axes.buffer(97.)
 s.prepare(mask)
 for key in KEYS:
  for g,oid,name,h,mn,src,lv,use,point,t in stock(key)[0]:
   if not mask.intersects(g):continue
   records['buildings'][oid]=dict(name=name,height_m=float(h),min_m=float(mn),source=src,levels=int(lv),kind=use,key=key,
     outline=s.to_wkt(g,rounding_precision=5),manual=oid in manual(),tags={k:v for k,v in t.items()
     if k in ('addr:housenumber','height','roof:shape','roof:height','building:levels','building:material','colour','_parent')})
  with ZipFile('city/library/wood.zip')as datazip: trees=np.frombuffer(datazip.read('wood/'+key+'.bin'),'<i2').reshape(-1,6)
  west,_,_,north=rect(*map(int,key.split('_')))
  for i in np.nonzero(s.contains_xy(mask,west+.2*trees[:,0],north-.2*trees[:,1]))[0]:
   records['trees'].append([key,int(i),*trees[i].tolist()])
 west=24480;east=25856;south=-2624;north=-1632
 grid=np.meshgrid(np.arange(west,east+1,32),np.arange(north,south-1,-32))
 records['dem']=dict(west=west,north=north,step=32,matrix=sample(raster('h'),*grid).tolist())
 dump(FILE,records,False)
 print('Saved',FILE.stat().st_size,{k:len(v)for k,v in records.items()})
if __name__=='__main__':capture()
