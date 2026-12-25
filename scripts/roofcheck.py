"""Independent GEOS test of all planned roof zones in selected tiles."""
from stock import *
from itertools import groupby
import shapely as sh
def run():
 totals=Counter();errors=[]
 for key,chunk in groupby((json.loads(s) for s in open('cache/caps.ndjson',encoding='utf8') if len(s)>4),lambda v:v[0]):
  buildings={r[1]:r[0] for r in stock(key)[0]}
  a=[];b=[];ref=[]
  for k,oid,above,x,z,ux,uz,roofs in chunk:
   g=buildings[oid]
   for o in above:g=g-buildings[o]
   totals['buildings']+=1
   for W,D,w,d in roofs:
    a.append(g);ref.append(oid)
    X=x+W*ux-D*uz;N=-z-W*uz-D*ux
    b.append([(X+i*w*ux-j*d*uz,N-i*w*uz-j*d*ux) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
  shapes=sh.polygons(b)
  si=sh.covers(a,shapes)
  totals['rectangles']+=len(si)
  for id in np.where(~si)[0]:
   errors.append([key,ref[id],round(float((shapes[id]-a[id]).area),5)])
  if totals['buildings']//10000!=int((totals['buildings']-len(set(ref)))/10000):print(key,totals,len(errors),flush=True)
 totals['outside']=len(errors)
 dump('checks/v2/roof-fit.json',dict(counts=totals,issues=errors),True)
 print(totals,errors[:4])
if __name__=='__main__':run()
