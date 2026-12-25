"""Visual canopy samples, not an inventory of individual trees. No edits to source geometries."""
from terrain import *
from roads import load_lines
from concurrent.futures import ProcessPoolExecutor
import rasterio.features as rf
def init():
 global h,cover,red,nir,mask
 mask=raster('mask')
 h=raster('h');cover=raster('cover8');red=raster('s2_1');nir=raster('s2_4')
def one(pair):
 i,j=pair;key=tid(i,j)
 l,b,r,u=rect(i,j)
 sl=np.s_[(U-u)//8:(U-b)//8,(l-L)//8:(r-L)//8]
 a=red[sl].astype('f4');v=nir[sl].astype('f4');ndvi=(v-a)/(v+a+.01)
 tree=(cover[sl]==10)&(ndvi>.35)
 # Exclude mapped water, paving, streets, rail, airfields, and modelled building footprints.
 pts=[];roads=[];width=[]
 for t in load_lines(i,j):
  if t[0] in ('water','paving'):pts.append(t[1])
  elif len(t)>=6:roads.append(t[1]);width.append(t[3]/2+2)
 if roads:pts.extend(s.buffer(roads,width,quad_segs=1))
 if Path('cache/ob/'+key+'.pkl').exists():pts.extend([r[0] for r in data('ob/'+key)])
 if Path('cache/cb/'+key+'.pkl').exists():pts.extend(data('cb/'+key)[0])
 if pts:tree&=~rf.rasterize(pts,out_shape=(512,512),transform=Affine(8,0,l,0,-8,u),dtype='u1',all_touched=True).astype(bool)
 row,col=np.where(tree)
 rng=np.random.default_rng((i+80)*100+(j+80))
 if len(row)>25500:
  ix=rng.choice(len(row),25500,replace=False)
  row=row[ix];col=col[ix]
 x=(col+.5)*8+rng.uniform(-1,1,len(row));y=(row+.5)*8+rng.uniform(-1,1,len(row))
 inside=sample(h,l+x,u-y)
 good=mask[np.rint((U-u+y)/STEP).astype('i4'),np.rint((l+x-L)/STEP).astype('i4')]
 out=np.column_stack([x*5,y*5,inside*5,ndvi[row,col]*256,rng.integers(0,6550,len(row))])[good]
 np.rint(out).astype('<i2').tofile('city/trees/'+key+'.bin')
 return [key,len(out)]
if __name__=='__main__':
 Path('city/trees').mkdir(exist_ok=True)
 cells=tiles(bounds()[0]);results=[]
 with ProcessPoolExecutor(4,initializer=init) as pool:
  for ix,result in enumerate(pool.map(one,cells,chunksize=4)):
   results.append(result)
   if ix%100==0:print(ix,result,flush=True)
 dump('checks/canopy.json',results)
 print('samples',sum(v[1] for v in results))

