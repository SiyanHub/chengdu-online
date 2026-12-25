"""Register remote labels against the projected base. Displacements are in local metres."""
from buildings import *
from roads import load_lines
from chm import keys,fn
from scipy.signal import fftconvolve
from scipy.ndimage import gaussian_filter
import warnings
def read_jilin(x0,n1,sz,step,dx=0,dn=0):
 dst=np.zeros((sz,sz),'u1')
 with rio.open('raw/CHRUC_Chengdu.tif') as src:
  warp.reproject(rio.band(src,1),dst,dst_crs=CRS,dst_transform=Affine(step,0,x0+dx,0,-step,n1+dn),resampling=warp.Resampling.nearest,num_threads=2,warp_mem_limit=160)
 return dst
def canopy_files():
 for a,b in keys():
  f=Path('raw')/fn(a,b)
  if f.is_file():yield f
def heightmap(x0,n1,sz,step,drop=0):
 dst=np.zeros((sz,sz),'u1')
 bb=warp.transform_bounds(CRS,'EPSG:3857',x0,n1-step*sz,x0+step*sz,n1)
 for f in canopy_files():
  with rio.open(f) as src:
   l,b,r,t=src.bounds
   if r<bb[0] or t<bb[1] or l>bb[2] or b>bb[3]:continue
   warp.reproject(rio.band(src,1),dst,dst_crs=CRS,dst_transform=Affine(step,0,x0,0,-step,n1),resampling=warp.Resampling.nearest,num_threads=2,init_dest_nodata=False,warp_mem_limit=160)
 if drop:dst[dst<drop]=0
 return dst
def lag(A,B,m=360,sigma=1):
 def norm(a):
  b=gaussian_filter(np.float32(a),sigma)
  b-=gaussian_filter(b,sigma*6)
  return b/(np.sqrt(np.sum(b*b))+1.e-12)
 # B is source, A reference, report *sampling* offset into source, not translation.
 a,b=norm(A),norm(B)
 v=fftconvolve(b,a[::-1,::-1],'full')
 i,j=np.array(a.shape)-1
 c=v[i-m:i+m+1,j-m:j+m+1]
 dy,dx=np.unravel_index(np.argmax(c),c.shape)
 return int(dx)-m,m-int(dy),round(float(c[dy,dx]),4),round(float(c[m,m]),4)
def check(i,j,step=2):
 sz=T//step
 l,b,r,u=rect(i,j);tr=Affine(step,0,l,0,-step,u)
 lines=load_lines(i,j)
 def mask(gs):
  if not len(gs):return np.zeros((sz,sz),'u1')
  return features.rasterize(gs,out_shape=(sz,sz),transform=tr,dtype='uint8',default_value=1)
 gs=inputs(i,j)
 jlc=read_jilin(l,u,sz,step)
 if not np.any(jlc):return
 print(tid(i,j),'cover',round(float(np.mean(jlc>0)),3),'classes',np.bincount(jlc.ravel()).tolist())
 z={'OSM':mask([r[0] for r in gs if not r[1].startswith('c')]),'CBMF':mask([r[0] for r in gs if r[1].startswith('c')]),'streets':mask([g.buffer(w/2,quad_segs=2) for t,g,pr,w,d,v in (it for it in lines if it[0]=='road') if pr>=3 and d<=0]),'water':mask([g for t,g,k in (it for it in lines if it[0]=='water')])}
 out={}
 for k,layer in z.items():
  if layer.mean()<.001:continue
  jtype=5 if k=='water' else 7 if k=='streets' else 6
  dx,dn,c,c0=lag(layer,jlc==jtype,650//step)
  out[k]=[dx*step,dn*step,c,c0]
 cover=heightmap(l,u,sz,step)
 if np.any(cover>2):
  dx,dn,c,c0=lag(cover>=3,jlc==1,650//step)
  out['canopy']=[dx*step,dn*step,c,c0]
 print(out,flush=True);return out
if __name__=='__main__':
 with rio.open('raw/CHRUC_Chengdu.tif') as src:
  print(src.shape,src.bounds,src.crs,src.transform,src.compression,src.block_shapes,src.overviews(1))
  print('local bounds',warp.transform_bounds(src.crs,CRS,*src.bounds))
 pairs=[(0,0),(1,0),(0,-2),(-1,1),(-2,-1),(2,2),(0,3),(-4,0),(2,-4),(3,0),(0,-5),(-11,6)]
 if 'fine' in sys.argv:
  dump('checks/alignment-fine.json',{tid(i,j):check(i,j,1) for i,j in pairs[:4]},True)
 else:dump('checks/alignment.json',{tid(i,j):check(i,j) for i,j in pairs},True)
