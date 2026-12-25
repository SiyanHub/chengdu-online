"""Evaluate the tower detector on plausible *unlabelled* residential footprints.
Write only a reversible cache entry. Installation and geometric safeguards
are separate. No explicit floors or source heights are changed here.
"""
from tower_fit import *
import optical_patch as optical
from concurrent.futures import ProcessPoolExecutor
dest=Path('cache/tower_predictions')
def setup():
 global trained,cols
 trained,cols=data('tower_fit')
 init()
def permitted(t,X,xy):
 urban=(X[:,10]>9)|(X[:,26]>13)|(X[:,20]>8)|(X[:,35]>26)|(X[:,29]>18)
 nearby=(X[:,8]<29000)|(X[:,26]>=17)|(X[:,10]>17)|(X[:,35]>34)
 return (t[:,3]>0)&(t[:,2]!=2)&(X[:,0]>=210)&(X[:,0]<=4160)&(X[:,1]>4.75)&urban&nearby
def task(k):
 d=expand(k,permitted)
 if d is None:return 0,0
 ids,Z,names,q=d
 a,X,xy,t=data('regress/'+k)
 xx=np.concatenate((X[q],Z),1)
 yh=predict(trained,xx[:,cols])
 keep=(yh[:,0]>.25)
 take=q[keep]
 if np.any(keep):
  picture=optical.scene(k,xy[take])
  save('tower_predictions/'+k,(a[take],xy[take],t[take],yh[keep],picture))
 return len(q),len(take)
def run():
 dest.mkdir(exist_ok=True)
 keys=sorted([f.stem for f in Path('cache/regress').glob('*.pkl')],key=lambda k:sum(int(t)**2 for t in k.split('_')))
 start=now();seen=0;total=0
 with ProcessPoolExecutor(5,initializer=setup) as ex:
  for i,(n,m)in enumerate(ex.map(task,keys)):
   seen+=n;total+=m
   if i%40==0:print(i,keys[i],seen,total,round(now()-start,2),flush=True)
 print('done',len(keys),seen,total,round(now()-start,2))
 dump('checks/v2/tower_inference.json',dict(tiles=len(keys),eligible=int(seen),evaluatedOptically=int(total)))
if __name__=='__main__':run()
