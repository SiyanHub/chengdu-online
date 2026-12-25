"""Independent land-cover support for individual building footprint components.
Retain base polygons and observed tags even when multiple dates disagree.
No visual colours are read. Test range around the location to limit the
effect of oblique imagery and projection differences.
"""
from stock import *
from surface_data import array
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys
base=Path('cache/street_evidence')
# m, east and north, relative to mapped footprint
steps=[(0,0),(0,4),(0,9),(0,-5),(-6,0),(6,0),(0,17),(0,-12),(-8,8),(8,8)]
@lru_cache(maxsize=4)
def lc(k):
 u=array(k,'lc')
 return u if u is not None and u.shape==(4096,4096)else None
def coverage(key,G):
 l,b,r,u=rect(*map(int,key.split('_')))
 v=lc(key)
 if v is None:return None
 n=len(G)
 bounds=s.bounds(G)
 info=np.zeros((n,len(steps)+5),'u1')
 s.prepare(G)
 # Stable centres of cells, up to about one sample per square metre for
 # small polygons. Centroid sampling alone is biased at courtyards and wings.
 for start in range(0,len(G),1830):
  gg=G[start:start+1830]
  a,c,e,d=bounds[start:start+1830].T
  w=e-a;h=d-c
  avg=np.sqrt(w*h/571).clip(.86,None)
  X=np.ceil(w/avg).astype(int).clip(3,112);Y=np.ceil(h/avg).astype(int).clip(3,112)
  count=X*Y
  k=np.repeat(np.arange(len(gg)),count)
  off=np.arange(len(k))-np.repeat(np.cumsum(count)-count,count)
  x=a[k]+w[k]*((off%X[k]+.5)/X[k]);y=c[k]+h[k]*((off//X[k]+.5)/Y[k])
  valid=s.contains_xy(gg[k],x,y)
  if not np.any(valid):continue
  k=k[valid];x=x[valid];y=y[valid]
  freq=np.maximum(1,np.bincount(k,minlength=len(gg)))
  def share(mask):return np.rint(np.bincount(k,mask,minlength=len(gg))*100/freq)
  ix=np.int32(np.floor(x-l));iy=np.int32(np.floor(u-y))
  for pos,(dx,dy) in enumerate(steps):
   sx=ix+dx;sy=iy-dy
   p=v[sy.clip(0,4095),sx.clip(0,4095)]
   p[(sx<0)|(sy<0)|(sx>=T)|(sy>=T)]=0
   info[start:start+len(gg),pos]=share(p==6)
   if pos==0:
    for j,q in enumerate([p>0,p==7,p==5,p==2,(p==1)|(p==2)|(p==3)|(p==4)]):
     info[start:start+len(gg),len(steps)+j]=share(q)
 return info
def work(key):
 if lc(key) is None:return 0
 rows=stock(key,fine=False)[0]
 G,idx=s.get_parts([r[0]for r in rows],return_index=True)
 out=coverage(key,G)
 ids=np.array([r[1] for r in rows])[idx]
 with open(base/(key+'.pkl'),'wb') as f:pickle.dump((ids,idx,out,s.area(G)),f,pickle.HIGHEST_PROTOCOL)
 return len(G)
def read_evidence(key):
 return data('street_evidence/'+key)
def mapping(key):
 p=base/(key+'.pkl')
 if not p.is_file():return {}
 ids,idx,v,a=read_evidence(key)
 m=np.r_[0,1+np.flatnonzero(idx[1:]!=idx[:-1])]
 return {str(ids[i]):(v[i:j],a[i:j])for i,j in zip(m,np.r_[m[1:],len(ids)])}
def run():
 base.mkdir(exist_ok=True,parents=True)
 keys=[k for k in read('city/v2/geometry.json') if Path('cache/raster2/'+k+'.lc').is_file()]
 if 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 start=now();acc=0
 with ProcessPoolExecutor(4)as pool:
  for i,r in enumerate(pool.map(work,keys)):
   acc+=r
   if i%26==0:print(i,len(keys),keys[i],acc,round(now()-start,1),flush=True)
 print(len(keys),acc,round(now()-start,1),flush=True)
if __name__=='__main__':run()