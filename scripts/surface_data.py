"""Reproject the two categorical/height products into aligned, metre-based tiles.
No textured imagery. Rerunning with additional completed quadkeys fills missing tiles.
"""
from alignment import *
from chm import lon,lat,code
import zlib,os
from concurrent.futures import ProcessPoolExecutor
cache=Path('cache/raster2')
def savearray(k,name,x):
 out=cache/(k+'.'+name);tmp=out.with_suffix('.'+name+'.part')
 with tmp.open('wb') as f:
  f.write(x.shape[0].to_bytes(2,'little'))
  f.write(zlib.compress(memoryview(x),level=2))
 tmp.replace(out)
def array(k,name):
 p=cache/(k+'.'+name)
 if p.is_file():
  with p.open('rb') as f:
   n=int.from_bytes(f.read(2),'little')
   return np.frombuffer(zlib.decompress(f.read()),dtype='u1').reshape(n,n)
def setup():
 global chmbox,jlbox
 chmbox=[]
 tr=pj.Transformer.from_crs('EPSG:4326',CRS,always_xy=True)
 for a,b in keys():
  path=Path('raw')/fn(a,b)
  g=s.transform(s.segmentize(s.box(lon(a),lat(b+1),lon(a+1),lat(b)),.025),tr.transform,interleaved=False)
  chmbox.append((g,path))
 with rio.open('raw/CHRUC_Chengdu.tif') as src:
  jlbox=s.box(*warp.transform_bounds(src.crs,CRS,*src.bounds))
def chmread(paths,l,u,size):
 dst=np.zeros((size,size),'u1')
 step=T//size
 for path in paths:
  with rio.open(path) as src:
   warp.reproject(rio.band(src,1),dst,dst_crs=CRS,dst_transform=Affine(step,0,l,0,-step,u),resampling=warp.Resampling.nearest,num_threads=1,init_dest_nodata=False,warp_mem_limit=128)
 return dst
def build(pair):
 i,j=pair;key=tid(i,j);l,b,r,u=rect(i,j)
 bb=s.box(l,b,r,u);jl=jlbox.intersects(bb)
 files=[path for g,path in chmbox if g.intersects(bb)]
 ready=bool(files) and all(f.is_file() for f in files)
 stats={'key':key,'chm':0,'jl':0}
 with rio.Env(GDAL_CACHEMAX=128000000):
  if jl:
   exists=array(key,'lc')
   if exists is None:
    x=read_jilin(l,u,T,1)
    if not np.any(x):x=np.zeros((1,1),'u1')
    savearray(key,'lc',x)
   else:x=exists
   stats['jl']=int((x>0).sum());del x
  if ready:
   exists=array(key,'chm')
   if exists is None:
    dense=stats['jl']>50000 or (Path('cache/ob/'+key+'.pkl').exists() and Path('cache/ob/'+key+'.pkl').stat().st_size>35000)
    chm=chmread(files,l,u,T if dense else T//2)
    chm[chm>85]=0
    savearray(key,'chm',chm)
   else:chm=exists
   stats['chm']=len(chm)
   stats['trees']=int((chm>=4).sum()*(T//len(chm))**2)
 return stats
def process():
 cache.mkdir(exist_ok=True)
 pairs=tiles(bounds()[0])
 if 'trial' in sys.argv:pairs=[(0,0),(1,0),(0,-2),(-11,6),(0,-1),(-13,5)]
 stats=[];start=now()
 with ProcessPoolExecutor(4,initializer=setup) as p:
  for n,r in enumerate(p.map(build,pairs,chunksize=1)):
   stats.append(r)
   if n%60==0 or n<5:print(n,r,'dt',round(now()-start,1))
 print(len(stats),'chm',sum(bool(r['chm']) for r in stats),'high',sum(r['chm']==4096 for r in stats),'landuse km²',sum(r['jl'] for r in stats)*1.e-6,'secs',round(now()-start,2))
 if 'trial' not in sys.argv:dump('checks/surface.json',stats)
if __name__=='__main__':process()
