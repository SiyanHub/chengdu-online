"""Build remote and shape predictors for independent cross-tile tests.
No OSM height or floor information may be used as a predictor, even on
nearby buildings in the same development. Floor-derived labels are proxies.
"""
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
from terrain import *
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
from buildings import inputs
from surface_data import array
import cv2,sys,warnings
cv2.setNumThreads(1)
warnings.filterwarnings('ignore',message='All-NaN')
warnings.filterwarnings('ignore',message='Mean of empty slice')
cache=Path('cache/shadow')
def init():
 global bands
 bands=[raster('s2_'+str(k)) for k in range(1,5)]

# Work on the original reflectance grids before any display tone mapping.
def spectral(pos):
 x,n=pos.T
 dy,dx=np.mgrid[-15:16,-15:16].reshape(2,-1)
 a=np.clip(np.floor((U-n)/8).astype(int),15,bands[0].shape[0]-16)
 b=np.clip(np.floor((x-L)/8).astype(int),15,bands[0].shape[1]-16)
 rows=a[:,None]+dy;cols=b[:,None]+dx
 r,g,bl,nir=[f[rows,cols].astype('f4') for f in bands]
 gray=.45*r+.35*g+.2*bl
 ndvi=(nir-r)/(nir+r+.01)
 blue=(bl-r)/(bl+r+.01)
 # Day-lit sides and oblique shadows jointly describe concentration.
 # Pixel coverage and acquisition time vary; test as a proxy, never
 # convert one observed shadow pixel directly into a building elevation.
 fade=gray*.66+nir*.34
 out={}
 radius=np.hypot(dy,dx)*8
 axis=-(dy*.732+dx*.682)*8
 across=(dy*.682-dx*.732)*8
 for k,pick in enumerate([radius<19,(radius>=19)&(radius<44),(radius>=44)&(radius<91),radius>=91]):
  def stat(label,v):
   out[label+str(k)]=v
  for key,f in [('grey',gray),('ndvi',ndvi),('blue',blue),('nir',nir),('shadow',fade)]:
   h=f[:,pick]
   stat(key+'Mean',h.mean(1));stat(key+'Std',h.std(1))
   if key in ('grey','nir','shadow'):
    for v,lab in [(np.amin,'Min'),(np.amax,'Max')]:stat(key+lab,v(h,1))
  for i,value in enumerate([30,42,54]):
   stat('shade'+str(i),np.mean((fade[:,pick]<value),1))
  stat('cold',np.mean(blue[:,pick]>.12,1))
 if len(pos):
  for i,(a,b) in enumerate([(12,37),(37,69),(69,109)]):
   keep=(np.abs(across)<=17)&(np.abs(axis)>=a)&(np.abs(axis)<b)
   for name,v in [('value',gray),('cast',fade),('nearIR',nir),('blue',blue)]:
    front=v[:,keep&(axis<0)].mean(1)
    back=v[:,keep&(axis>0)].mean(1)
    out[name+'Dip'+str(i)]=front-back
    out[name+'Back'+str(i)]=back
 return out

def shape_neighbourhood(g,X,pos):
 # Envelope axes, relative density, repetition and setbacks. This distinguishes
 # small industrial plots, narrow alley settlements and open high-rise rows.
 cub=s.minimum_rotated_rectangle(s.convex_hull(g))
 vertices=s.get_coordinates(cub).reshape(-1,5,2)
 d=np.diff(vertices[:,:3],axis=1)
 spans=np.linalg.norm(d,axis=-1).clip(.1)
 D=d[np.arange(len(g)),spans.argmax(1)]
 theta=np.arctan2(D[:,1],D[:,0])
 area=X[:,0];length=X[:,2]
 short=spans.min(1);long=spans.max(1)
 rt=long/short
 rate=area/(short*long)
 ratio=length/(short+long)*.5
 edges=s.get_num_coordinates(s.simplify(g,.46))
 complexity=s.get_num_coordinates(s.simplify(g,1.6))
 centers=s.get_coordinates(s.point_on_surface(g))
 asym=np.linalg.norm(centers-pos,axis=1)/np.sqrt(area)
 features=dict(short=short,long=long,elongated=rt,rectangle=rate,notch=ratio,sides=edges,corners=complexity,asym=asym)
 if not len(g):return features
 tree=cKDTree(pos)
 sep,index=tree.query(pos,k=25,distance_upper_bound=268.)
 dist=sep[:,1:];idx=index[:,1:]
 def arr(v):return np.r_[v,np.nan][idx]
 aligned=np.abs(np.cos(theta[:,None]-arr(theta)))>.985
 comparable=(np.abs(np.log(arr(short)/short[:,None]))<.18)&(np.abs(np.log(arr(long)/long[:,None]))<.23)
 same=(np.abs(arr(rate)-rate[:,None])<.094)&comparable
 same_mass=same&aligned
 features['same']=(same).sum(1)
 features['row']=(same_mass).sum(1)
 features['axes']=aligned.sum(1)
 features['r_spacing']=np.min(np.where(same_mass,dist,310.),axis=1).clip(0,310)
 for k,n in enumerate([4,14,24]):
  c=str(k)
  features['coverage'+c]=(np.nansum(arr(area)[:,:n],1)+area)/(np.pi*np.maximum(2,dist[:,n-1].clip(0,268))**2)
  features['spacing'+c]=np.median(dist[:,:n],axis=1).clip(0,268)
  features['aligned'+c]=aligned[:,:n].sum(1)
  for name,v in [('width',short),('length',long),('elongate',rt),('coverageVR',rate),('note',ratio),('corners',complexity),('cbRaw',X[:,26]),('cn9',X[:,10]),('dsm8',X[:,20])]:
   features['near'+name+c]=np.nanmedian(arr(v)[:,:n],1)
 # Exact contact to closest neighbours rather than centre-to-centre distances.
 for size in (24,80,170):
  inside=dist<size
  features['same'+str(size)]=(same&inside).sum(1)
  features['fill'+str(size)]=np.nansum(np.where(inside,arr(area),0),1)/(math.pi*size**2)
 ok_v=np.minimum(idx[:,:12],len(g)-1)
 dd=s.distance(g[:,None],g[ok_v])
 dd[np.isinf(dist[:,:12])]=310.
 for j in (0,2,5):features['separation'+str(j)]=np.partition(dd,j,1)[:,j]
 return features
def classified(k,pos):
 # Categorical observations from CHRUC. Aggregate at multiple scales;
 # tree heights in CHMv2 are used for landscape context only.
 i,j=map(int,k.split('_'))
 left,_,_,top=rect(i,j)
 lc=array(k,'lc');cover=array(k,'chm')
 out={}
 offsets=np.arange(-112,113,5.);u,v=np.meshgrid(offsets,offsets)
 u=u.ravel();v=v.ravel();r=np.hypot(u,v)
 for code,new,values in [('j',lc,{'build':(6,),'paved':(7,),'water':(5,),'tree':(1,),'soil':(2,3,4)}),('m',cover,{'canopy':(3,),'large':(8,)})]:
  for t,m in enumerate([r<16,(r>=16)&(r<39),(r>=39)&(r<79),r>=79]):
   valid=new is not None and len(new)>=1024
   if valid:
    step=T//len(new)
    x=((pos[:,0,None]-left+u[m])/step).astype('i4')
    y=((top-pos[:,1,None]-v[m])/step).astype('i4')
    inside=(x>=0)&(y>=0)&(x<len(new))&(y<len(new))
    val=new[y.clip(0,len(new)-1),x.clip(0,len(new)-1)]
    if code=='j':inside&=val>0
    count=inside.sum(1)
   for name,z in values.items():
    if valid:
     if code=='m':support=val>=z[0]
     elif len(z)==1:support=val==z[0]
     else:support=np.isin(val,z)
     score=(inside&support).sum(1)/count.clip(1)
     score[count<inside.shape[1]*.37]=np.nan
    else:score=np.full(len(pos),np.nan)
    out[name+str(t)]=score
 return out
def expand(k,t):
 ids,X,xy,tags=data('regress/'+k)
 keep=np.flatnonzero(t(tags,X,xy))
 if not len(keep):return
 rows=inputs(*map(int,k.split('_')))
 assert np.array_equal(ids,np.array([r[1]for r in rows])),k
 g=np.asarray([r[0] for r in rows])
 geom=shape_neighbourhood(g,X,xy)
 agg=[]
 for start in range(0,len(keep),800):
  take=keep[start:start+800]
  pts=xy[take];a={name:v[take] for name,v in geom.items()}
  a.update(spectral(pts))
  a.update(classified(k,pts))
  agg.append(np.column_stack(list(a.values())).astype('f4'))
 return ids[keep],np.concatenate(agg),list(a),keep
def task(k):
 d=expand(k,lambda t,X,xy:t[:,1]>0)
 if d is None:return
 save('shadow/'+k,d)
 return k,len(d[0]),len(d[2])
def run():
 keys=[f.stem for f in Path('cache/regress').glob('*.pkl') if (Path('cache/ob')/f.name).is_file()]
 cache.mkdir(exist_ok=True)
 print(len(keys),'tiles')
 start=now();total=0
 with ProcessPoolExecutor(5,initializer=init) as pool:
  for i,v in enumerate(pool.map(task,keys)):
   if v:
    k,n,p=v;total+=n
    if total//780!=(total-n)//780:print(k,i,n,total,p,round(now()-start,2),flush=True)
 print(total,round(now()-start,2))
if __name__=='__main__':run()
