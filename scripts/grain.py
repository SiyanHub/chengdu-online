"""Local building coverage at two scales to select finishes on otherwise
unclassified low-rise models. No inferred use or height is stored in the index.
Always rerun after changing source footprints. Coordinates in east/north metres.
"""
from base import *
from stock import stock
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
CELL=64.
def one(k):
 from edition import contents
 rows=stock(k)[0]
 estates=contents(k,rows)
 area=s.area([r[0] for r in rows])
 cm=data('links/'+k) if Path('cache/links/'+k+'.pkl').is_file() else {}
 groups=defaultdict(list)
 for r,group in zip(rows,estates):
  if not group or group[1]!='residential':continue
  _,oid,name,h,base,src,lvl,kind,xy,attrs=r
  if base or attrs.get('_parent') or kind not in ('house','terrace','bungalow','semidetached_house','detached','residential','apartments','cbResidential','yes'):continue
  y=cm.get(oid)
  era=(int(y[4]) if y and y[4] and y[4].isdigit() else 2020 if y and y[4]=='AF2018' else 0)
  groups[group[0]].append([kind,h,lvl,era])
 footprint=np.array([[*r[8],min(5000,a),r[3]] for a,r in zip(area,rows) if r[4]<.75 and a>8],dtype='f8')
 return k,footprint.reshape(-1,4),groups
def profile():
 from scipy.ndimage import gaussian_filter
 t=now()
 keys=list(read('city/v2/geometry.json'))
 groups=defaultdict(list)
 scale={}
 with ProcessPoolExecutor(7) as p:
  for i,(k,u,g) in enumerate(p.map(one,keys,chunksize=4)):
   scale[k]=u
   for group,items in g.items():groups[group].extend(items)
   if not i%100:print(i,round(now()-t,1),flush=True)
 forms={}
 for oid,items in groups.items():
  lv=[h for k,h,lvl,year in items if h>6]
  if not lv:continue
  age=[year for k,h,lvl,year in items if year and h>6]
  old=bool(len(age)>=max(2,.24*len(lv)) and np.median(age)<2001)
  low=sum((h<16 and k in ('house','terrace','semidetached_house','detached','bungalow')) for k,h,lvl,year in items)
  hall=sum(h<16 and lvl>=3 and k in ('terrace','house','detached','semidetached_house') for k,h,lvl,year in items)
  forms[oid]=[old,low,hall,len(lv),float(np.median(lv)),len(age)]
 U=np.vstack(list(scale.values()))
 xy=np.floor(U[:,:2]/CELL).astype('i4')
 origin=xy.min(0)-20
 rx,ry=(xy-origin).T
 size=tuple((xy-origin).max(0)+21)
 a=np.zeros(size,dtype='f4')
 b=np.zeros_like(a)
 np.add.at(a,(rx,ry),U[:,2]/(CELL*CELL))
 np.add.at(b,(rx,ry),U[:,2]*(U[:,3]>17.3)/(CELL*CELL))
 a=np.minimum(a,.91)
 b=np.minimum(b,.91)
 fields=[]
 for data0,sigma in [(a,118.),(a,345.),(b,267.)]:
  fields.append(np.rint(gaussian_filter(data0,sigma/CELL,mode='constant')*1000).clip(0,255).astype('u1'))
 F=np.stack(fields,axis=2)
 save('grain',(origin,F,forms))
 print('coverage per mille',size,origin,len(forms),'old',sum(t[0] for t in forms.values()),'town',sum(t[2]>=3 for t in forms.values()))
 print('quantiles',np.quantile(F[rx,ry],np.arange(.1,1.,.2),axis=0))
 for x,y in [(12082,9914),(0,0),(-15976,14525),(-4457,-428),(-44876,25966),(-43000,26000)]:
  i,j=np.floor([x/CELL,y/CELL]).astype(int)-origin;print(x,y,F[i,j])
 print('ELAPSED',now()-t)
@lru_cache(maxsize=1)
def source():return data('grain') if Path('cache/grain.pkl').is_file() else None
def context(xy):
 if source() is None:return [None]*len(xy),{}
 origin,F,forms=source()
 ids=np.floor(np.asarray(xy)/CELL).astype('i4')-origin
 a,b=np.minimum(np.maximum(ids,0),np.asarray(F.shape[:2])-1).T
 return F[a,b],forms
if __name__=='__main__':profile()
