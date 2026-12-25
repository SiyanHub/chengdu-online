"""Quantify the unmodelled roof shapes before inferring any new slopes."""
from stock import stock
from architecture import design
from base import *
from concurrent.futures import ProcessPoolExecutor
import sys
from roofgen import skeleton_net
def start():
 import cv2;cv2.setNumThreads(1)
def task(k):
 rows=stock(k)[0]
 meta=design(k,rows)
 placed=np.fromfile('city/v2/solid/'+k+'.bin','u1').reshape(-1,6)
 assert len(rows)==len(placed)
 A=np.array([v[0] for v in rows])
 t=meta['pitch']
 count=Counter()
 high=Counter()
 pattern=Counter()
 ids=np.flatnonzero(((t==1)|(t==2))&(placed[:,2]==0))
 full=A[ids]
 a=s.get_geometry(full,0)
 weight=s.area(a)
 nv=s.get_num_coordinates(a)-1
 tags=np.array([bool(rows[x][9].get('roof:shape')) for x in ids])
 simple=(s.get_num_geometries(full)==1)&(s.get_type_id(a)==3)&(s.get_num_interior_rings(a)==0)&(nv>=4)
 test=((weight>=28)&(weight<1300)&(nv<=22))|((tags.astype(bool)|(placed[ids,0]==6))&(nv<=48)&(weight>=10))
 keep=simple&test
 info=np.flatnonzero(keep)
 if len(info):
  g=a[info];c=s.get_coordinates(g)
  v=s.get_num_coordinates(g);starts=np.cumsum(v)-v
  d=np.linalg.norm(np.diff(c,axis=0,append=c[0:1]),axis=1)
  d[starts+v-1]=1e4
  width=np.minimum.reduceat(d,starts)
  fx=4*np.pi*s.area(g)/s.length(g)**2
  ok=(width>1.351)&(fx>.275)
  if np.any(~ok):keep[info[~ok]]=False
 for j,u in enumerate(ids):
  r=rows[u]
  typ=int(placed[u,0])
  category='direct' if tags[j] else 'temple' if typ==6 else 'house' if r[1][0]!='c' else 'remote'
  num=int(nv[j]);key='<=4' if num<=4 else '5..8' if num<=8 else '9..14' if num<=14 else '15..20' if num<=20 else '>20'
  pattern[(category,key)]+=1
  count[category]+=1
  if keep[j]:high[category]+=1
 tkey=np.nonzero(keep)[0]
 return count,pattern,high,len(tkey),dict(Counter(map(int,t[ids[keep]])))
if __name__=='__main__':
 q=list(read('city/v2/geometry.json'))
 q.sort(key=lambda k:sum(int(a)**2 for a in k.split('_')))
 if 'trial' in sys.argv:q=q[:25]+q[110:135]+q[600:610]
 report={};N=Counter();M=Counter();H=Counter();C=Counter()
 t=now()
 with ProcessPoolExecutor(5,initializer=start) as p:
  for n,(a,b,c,d,e) in enumerate(p.map(task,q,chunksize=3)):
   N.update(a);M.update(b);H.update(c);C.update(e)
   report[q[n]]=d
   if n%130==0:print(n,round(now()-t,1),N,H,flush=True)
 print(N,M,H,C)
 print('completed',round(now()-t,1))
 if 'trial' not in sys.argv:dump('checks/v2/roof-opportunity.json',dict(baseline=N,filtered=H,dist={a+' '+b:k for (a,b),k in M.items()},pitches=C,tiles=report),True)
