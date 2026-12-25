"""Fetch all CHMv2 z10 quadkeys intersecting the municipal boundary, audit before sampling."""
from base import *
import sys
from fetch import get
import rasterio as rio
from concurrent.futures import ThreadPoolExecutor
PREFIX='https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/'
def code(a,b):return ''.join(str(((a>>i)&1)+2*((b>>i)&1)) for i in range(9,-1,-1))
def xyindex(x,y):
 return int((x+180)/360*1024),int((1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*1024)
def lon(a):return a*360/1024-180
def lat(b):return math.degrees(math.atan(math.sinh(math.pi*(1-2*b/1024))))
def keys():
 g=data('borders')[2110264][0]
 x,y,r,t=g.bounds
 i,j=xyindex(x,t);u,v=xyindex(r,y)
 a0,b0=xyindex(*ORIGIN)
 pairs=[(a,b) for a in range(i,u+1) for b in range(j,v+1) if g.intersects(s.box(lon(a),lat(b+1),lon(a+1),lat(b)))]
 return sorted(pairs,key=lambda ab:(ab[0]+.47-a0)**2+(ab[1]+.36-b0)**2)
def fn(a,b):return 'CHMv2_'+code(a,b)+'.tif'
def download(ab):
 a,b=ab;k=code(a,b);name=fn(a,b)
 get(name,PREFIX+k+'.tif')
 with rio.open('raw/'+name) as d:
  assert d.width==32768 and d.height==32768 and d.crs.to_epsg()==3857
  topo=d.read(1,out_shape=(512,512))
  return dict(tile=k,name=name,box=list(d.bounds),size=Path('raw/'+name).stat().st_size,pct=int(np.mean(topo>=3)*100))
if __name__=='__main__':
 pairs=keys();print('keys',len(pairs),pairs,flush=True)
 if 'dry' in sys.argv:quit()
 with ThreadPoolExecutor(3) as pool:
  stats=list(pool.map(download,pairs))
 dump('checks/chm-sources.json',stats,True);print('complete',len(stats),sum(row['size'] for row in stats))
