"""Evaluate SinoLC-1 against local vectors. Dyeing roofs based on this product would
be unreliable, so it is only a terrain classification here. Offsets are sampling shifts."""
from surface_data import *
from functools import lru_cache
import cv2
LABELS=np.array([0,7,1,2,2,8,6,3,14,5,1,0,2]+[0]*243,'u1')
SINO=Path("raw/SinoLC1_Chengdu.tif")
def source():return rio.open(SINO)
def regrid(i,j,n=2048,shift=(0.,0.)):
 l,b,r,u=rect(i,j);dst=np.zeros((n,n),'u1')
 src=source()
 out=Affine(T/n,0,l+shift[0],0,-T/n,u+shift[1])
 with src:warp.reproject(rio.band(src,1),dst,dst_crs=CRS,dst_transform=out,resampling=warp.Resampling.nearest,num_threads=1,warp_mem_limit=96)
 return dst
def inspect_meta():
 d=source()
 print(d.name,d.shape,d.bounds,d.crs,d.transform,d.compression,d.block_shapes,d.overviews(1),'nodata',d.nodata)
 print('local bounds',warp.transform_bounds(d.crs,CRS,*d.bounds))
 a=d.read(1,out_shape=(4096,4096))
 d.close()
 print('bins',[(k,v) for k,v in enumerate(np.bincount(a.ravel())) if v])
def compare(i,j,n=1024):
 t=now();k=tid(i,j)
 f=regrid(i,j,n);dx=T//n
 if not np.any(f):return {}
 l,b,r,u=rect(i,j);tr=Affine(dx,0,l,0,-dx,u)
 out={'coverage':round(float((f>0).mean()),4)}
 def test(key,items,sample,m=620):
  if isinstance(items,list):
   if not len(items):return
   ref=features.rasterize(items,out_shape=f.shape,transform=tr,dtype='u1',default_value=1,all_touched=False)
  else:ref=items
  if ref.mean()<.0018 or ref.mean()>.986 or sample.mean()<.0018:return
  out[key]=lag(ref,sample,m=m//dx,sigma=max(.72,2/dx))
  out[key]=[out[key][0]*dx,out[key][1]*dx,*out[key][2:]]
 li=load_lines(i,j)
 obs=Path('cache/ob/'+k+'.pkl');cb=Path('cache/cb/'+k+'.pkl')
 if obs.is_file():test('osm',[v[0] for v in data('ob/'+k)],f==6)
 if cb.is_file():test('cb',list(data('cb/'+k)[0]),f==6)
 test('road',[g.buffer(w/2,quad_segs=2) for _,g,a,w,z,_e in (v for v in li if v[0]=='road') if z<=0 and a>=3],f==1)
 test('water',[v[1] for v in li if v[0]=='water'],f==9)
 ch=array(k,'chm')
 if ch is not None:
  ca=np.float32(ch>3)
  ca=cv2.resize(ca,(n,n),interpolation=cv2.INTER_AREA)
  test('chm',ca,f==2)
 elif n<=1024:print('no cheight',k)
 jl=array(k,'lc')
 if jl is not None and len(jl)>1:
  test('jl',jl[::dx,::dx]==6,f==6)
 print(k,out,'dt',round(now()-t,2),flush=True);return out
def main():
 cv2.setNumThreads(1)
 inspect_meta()
 pairs=[(0,0),(-5,4),(-11,6),(-11,9),(0,-2),(1,0),(-3,-3),(2,-4),(-9,-4),(4,1),(9,-9),(-8,3),(-5,7),(-13,2),(-10,1),(11,-6),(6,4),(0,16),(4,-12)]
 if 'sample' in sys.argv:pairs=pairs[:4]
 dump('checks/v2/sinoreg.json',{tid(i,j):compare(i,j,2048 if 'fine' in sys.argv else 1024) for i,j in pairs},True)
if __name__=='__main__':main()
