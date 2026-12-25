"""Generate sample stems from CHMv2 crown peaks. Width & species are inferred.
Use OSM tree/tree_row nodes, road/building exclusion masks and registered surface heights.
"""
from surface_data import *
import rasterio.features as rf
from concurrent.futures import ProcessPoolExecutor
import scipy.ndimage as nd
root=Path('city/v2/wood')
def tree_ledger():
 result=defaultdict(list)
 for x,n,t,tags,oid in data('street_nodes'):
  if t not in ('tree','shrub'):continue
  i,j=tile_of(np.array([x,n]))
  result[tid(i,j)].append([x,n,num(tags.get('height'),1.5 if t=='shrub' else 0),1])
 for g,t,attr,oid in data('street_lines'):
  if t!='tree_row':continue
  for p in s.line_interpolate_point(g,np.linspace(.01,.99,max(1,round(g.length/7.4))),normalized=True):
   x,n=p.coords[0];i,j=tile_of(np.array([x,n]))
   result[tid(i,j)].append([x,n,num(attr.get('height')),2])
 return result
def init():
 global h,world,ndvi,mask,limit,trees
 h=raster('h');mask=raster('mask')
 limit=bounds()[0];s.prepare(limit)
 trees=tree_ledger()
 world=raster('cover8')
 ndvi=(raster('s2_1'),raster('s2_4'))
def occupied(key,l,u,size):
 dx=T/size
 solids=[];lines=[];radius=[];water=[];paved=[]
 for obj in load_lines(*map(int,key.split('_'))):
  k,g=obj[:2]
  if k=='water':water.append(g)
  elif k=='park' and obj[2] in ('pitch',):paved.append(g)
  elif k=='paving' and obj[2] not in ('parking',):paved.append(g)
  elif k in ('road','rail','runway','river'):
   if obj[4]<0:continue
   lines.append(g);radius.append(obj[3]*.5+(.18 if k=='road' else 1.5))
 if lines:solids.extend(s.buffer(lines,radius,quad_segs=2,join_style='bevel'))
 if Path('cache/ob/'+key+'.pkl').exists():solids.extend([r[0] for r in data('ob/'+key)])
 if Path('cache/cb/'+key+'.pkl').exists():solids.extend(data('cb/'+key)[0])
 # Index features straddling a tile boundary.
 i,j=map(int,key.split('_'))
 for x,y in ((i-1,j),(i+1,j),(i,j+1),(i,j-1)):
  k=tid(x,y)
  if Path('cache/ob/'+k+'.pkl').exists():
   a=[r[0] for r in data('ob/'+k)]
   if a:
    a=np.asarray(a)
    solids.extend(a[s.intersects(a,s.box(l,u-T,l+T,u))])
  if Path('cache/cb/'+k+'.pkl').exists():
   a=data('cb/'+k)[0]
   if len(a):solids.extend(a[s.intersects(a,s.box(l,u-T,l+T,u))])
 shapes=[(g,2) for g in paved]+[(g,1) for g in water+solids]
 if not shapes:return np.zeros((size,size),'u1')
 return rf.rasterize(shapes,out_shape=(size,size),transform=Affine(dx,0,l,0,-dx,u),all_touched=True,dtype='u1')
def one(k):
 t0=now()
 i,j=map(int,k.split('_'));l,b,r,u=rect(i,j)
 chm=array(k,'chm')
 if chm is None:raise ValueError(k)
 N=len(chm);dx=T//N
 rng=np.random.default_rng((i+60)*200+j+80)
 lc=array(k,'lc')
 # Select a tall canopy sample per cell but do not assume the pixel represents an individual tree.
 dense=N==4096
 cutoff=4 if dense else 5
 avoid=occupied(k,l,u,N)
 hgt=chm.copy()
 if lc is not None and len(lc)>1:
  lc=lc[::dx,::dx]
  uncertain=(lc==1)&(chm<cutoff)
  # Fallback when CHM is blank inside a mapped patch of trees.
  hgt[uncertain]=6
  hgt[lc==5]=0
 hgt[avoid>0]=0
 mapped=[]
 for x,y,z,t in trees.get(k,[]):
  a=int((x-l)/dx);c=int((u-y)/dx)
  if not 0<=a<N or not 0<=c<N or avoid[c,a]==1 or not s.contains_xy(limit,x,y):continue
  rad=int(4/dx)
  region=np.s_[max(0,c-rad):c+rad+1,max(0,a-rad):a+rad+1]
  ht=z or min(27,max(5,np.percentile(chm[region],80)))
  mapped.append((x,y,ht,t))
  hgt[region]=0
 # Block-local maxima. 6m grid in urban areas and 10m grid in rural/mountainous areas.
 step=6 if dense else 5
 side=N//step
 cells=hgt[:side*step,:side*step].reshape(side,step,side,step).transpose(0,2,1,3).reshape(side,side,-1)
 valid=cells.max(2)>=cutoff
 yy,xx=np.nonzero(valid)
 high=cells[yy,xx]
 weights=rng.integers(0,7,size=high.shape,dtype='u1')
 w=np.maximum(high,1)*2+weights
 w[high<cutoff]=0
 index=np.argmax(w,axis=1)
 rr=yy*step+index//step;cc=xx*step+index%step
 x=l+(cc+rng.uniform(.17,.83,len(cc)))*dx
 n=u-(rr+rng.uniform(.17,.83,len(rr)))*dx
 zz=hgt[rr,cc].astype('f4')
 # Direct data classes 1/2 reserved for actual mapped trees and samples along mapped rows.
 source=np.where(chm[rr,cc]>=cutoff,3,4)
 if not limit.covers(s.box(l,b,r,u)):
  keep=s.contains_xy(limit,x,n)
  x=x[keep];n=n[keep];zz=zz[keep];source=source[keep]
 # Remove near-identical crown samples on adjacent cells. Do not invent positions in gaps.
 if len(x)>1:
  from scipy.spatial import cKDTree
  pairs=cKDTree(np.column_stack([x,n])).query_pairs(3.7 if dense else 5.5,output_type='ndarray')
  if len(pairs):
   a,b1=pairs.T
   keep=np.ones(len(x),bool)
   keep[np.where(zz[a]<zz[b1],a,b1)]=False
   x=x[keep];n=n[keep];zz=zz[keep];source=source[keep]
 if mapped:
  mx,my,mz,ms=np.asarray(mapped).T
  x=np.r_[mx,x];n=np.r_[my,n];zz=np.r_[mz,zz];source=np.r_[ms,source]
 ht=np.clip(zz,1.2,48)
 alt=sample(h,x,n)
 col=np.clip(np.floor((x-L)/8).astype(int),0,ndvi[0].shape[1]-1)
 row=np.clip(np.floor((U-n)/8).astype(int),0,ndvi[0].shape[0]-1)
 a=ndvi[0][row,col].astype('f4');nir=ndvi[1][row,col].astype('f4')
 veg=(nir-a)/(nir+a+.01)
 cols=np.rint(np.clip((veg-.05)*1.35,0,.999)*31)
 rad=np.minimum(6.4 if not dense else 5.05,np.clip(ht*(.23+rng.random(len(x))*.15),1,9.))
 rnd=rng.integers(0,256,len(x))
 out=np.empty((len(x),6),'<i2')
 out[:,0]=np.rint((x-l)*5)
 out[:,1]=np.rint((u-n)*5)
 out[:,2]=np.rint(alt*5)
 out[:,3]=np.rint(ht*10)
 out[:,4]=np.rint(rad*20)+cols*256
 out[:,5]=(source*256+rnd).astype(int)
 out.tofile(root/(k+'.bin'))
 return [k,len(x),len(mapped),int(np.sum(source==3)),int(np.sum(source==4)),round(now()-t0,2)]
def run():
 root.mkdir(parents=True,exist_ok=True)
 q=[tid(i,j) for i,j in tiles(bounds()[0])]
 if 'trial' in sys.argv:q=['0_0','0_-2','-11_6','1_0','-12_8']
 t=now();res=[]
 with ProcessPoolExecutor(4,initializer=init) as p:
  for n,a in enumerate(p.map(one,q,chunksize=1)):
   res.append(a)
   if n%50==0 or n<7:print(n,a,round(now()-t,1))
 stats=dict(count=sum(r[1] for r in res),osm=sum(r[2] for r in res),chm=sum(r[3] for r in res),lc=sum(r[4] for r in res))
 print(stats)
 if 'trial' not in sys.argv:dump('checks/v2/wood.json',dict(**stats,tiles=res))
if __name__=='__main__':run()
