"""Repeated buildings with locally comparable OSM information, plus a separate shape screen.
Only use labels from other footprints. Support is deliberately quite limited outside mapped areas.
Validation A omits targets at random by ID. B holds out entire 2x2 km blocks. These answer
different questions and neither is an independent height survey.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from stock import *
from architecture import RES,FACTORY,OPEN,LOW,PARKS,GLASS
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
import zlib
# Groups are for morphologic compatibility. 0 has no reliable building use.
def usecode(kind):
 if kind=='yes':return 0
 if kind in LOW:return 2
 if kind in RES:return 1
 if kind in FACTORY:return 4
 if kind in GLASS:return 3
 if kind in ('school','university','cbEducation'):return 5
 return 10
def geometry(gg):
 rect=s.minimum_rotated_rectangle(gg)
 if not np.all(s.get_type_id(rect)==3):raise ValueError('non polygon oriented box')
 A=s.area(gg)
 d=np.diff(s.get_coordinates(rect).reshape((-1,5,2))[:,:3],axis=1)
 dims=np.linalg.norm(d,axis=2)
 vec=d[np.arange(len(A)),np.argmax(dims,axis=1)]
 be=np.arctan2(vec[:,1],vec[:,0])
 x,y=s.get_coordinates(s.centroid(gg)).T
 short=np.amin(dims,1);long=np.amax(dims,1)
 return np.column_stack([x,y,A,short,long,be,A/(short*long),s.length(gg)/(short+long)*.5])
def initref():
 global idx,labels,tree
 labels=data('neighbour_index')
 idx=labels[1];tree=cKDTree(idx[:,:2])
def makeindex():
 ids,X,xy,t,pred,fold=data('heldout')
 info={o:(g,usecode(t.get('building','yes'))) for g,t,o in data('osm_outlines') if not t.get('_parent')}
 good=[i for i,o in enumerate(ids) if o in info and info[o][1]<10 and str(o) not in manual()]
 ii=np.array(good)
 ids=ids[ii]
 G=geometry(np.asarray([info[o][0] for o in ids]))
 uses=np.array([info[o][1] for o in ids])
 values=np.column_stack((G,uses,t[ii,0],t[ii,1],fold[ii],np.array([zlib.crc32(o.encode())%5 for o in ids])))
 assert np.max(np.abs(G[:,:2]-xy[ii]))<.05
 assert len(np.unique(ids))==len(ii)
 save('neighbour_index',(ids,values,ii))
def match(q,fold=0):
 # x,n,A,width,depth,bearing,solid,complexity,use
 mapped=tree.query_ball_point(q[:,:2],205.)
 lengths=np.array(list(map(len,mapped)),int)
 if not lengths.sum():return {}
 ia=np.repeat(np.arange(len(q)),lengths);ib=np.fromiter((i for u in mapped for i in u),np.intp)
 f=q[ia];g=idx[ib]
 D=np.linalg.norm(f[:,:2]-g[:,:2],axis=1)
 a,w,l=np.abs(np.log(f[:,2:5]/g[:,2:5])).T
 same=(g[:,8]==f[:,8])
 compatible=same|(((g[:,8]==0)|(f[:,8]==0))&(np.maximum(g[:,8],f[:,8])<=2))|((g[:,8]+f[:,8]==3)&(np.minimum(g[:,8],f[:,8])>=1))
 # 90-degree rotations are common in L-shaped residential estates.
 b=np.abs(np.sin(2*(f[:,5]-g[:,5])))
 fa=np.abs(f[:,6]-g[:,6]);fb=np.abs(np.log(f[:,7]/g[:,7]))
 score=.65*(D/150.)**1.45+(w/.28)**1.6+(l/.29)**1.6+(a/.39)**1.35+(b/.52)**1.35+(fa/.25)**1.45+(fb/.24)**1.4+.22*(~same)
 ok=compatible&(D>5.)&(score<2.9)&(b<.68)&(w<.34)&(l<.34)&(a<.43)&(g[:,9]<=156.)
 # A large set of consecutive OSM footprints has a single floor and no other detail.
 # Never transfer an isolated one-floor default to a neighbouring block.
 ok&=~((g[:,10]==1)&(g[:,9]<=4.0))
 if fold:ok&=f[:,fold]!=g[:,fold]
 # Sort by target, compatibility score, then reference index for deterministic ties.
 ii=np.flatnonzero(ok)
 order=ii[np.lexsort((ib[ii],score[ii],ia[ii]))]
 votes={}
 if not len(order):return votes
 boundaries=np.flatnonzero(np.diff(ia[order]))+1
 for I in np.split(order,boundaries):
  i=ia[I[0]];best=I[0];a0=score[best];R=I[score[I]<=min(a0+1.2,2.9)][:7]
  targetH=g[R,9]
  # Require either a near copy immediately adjacent, or a consensus from >1 independent ID.
  if len(R)==1:
   if a0>.53 or D[best]>93:continue
   cand=targetH[0];weight=.88
  else:
   select=np.argsort(targetH)
   W=np.exp(-score[R])
   k=np.searchsorted(np.cumsum(W[select]),W.sum()*.5)
   cand=targetH[select[k]]
   agree=np.abs(targetH-cand)<=max(cand*.19,2.7)
   if not agree[0] or W[agree].sum()<W.sum()*.73 or agree.sum()<2:continue
   if a0>1.65 and (agree.sum()<3 or a0>2.15):continue
   weight=.94 if a0<.55 else .86 if a0<1.1 else .72
   R=R[agree]
  if cand>=42 and (f[best,2]<132 or f[best,3]<6):continue
  if cand>=80 and (len(R)<2 and a0>.28 or f[best,3]<8.):continue
  votes[i]=(float(cand),weight,len(R),int(ib[best]),round(float(a0),3),round(float(D[best]),1))
 return votes
def validation():
 import calibrate as c
 c.names=names=read('cache/predictors.json')
 ids,X,xy,t,pred,fold=data('heldout')
 ids1,q,ii=labels
 old=c.baseline(X,names)
 blend,keep=c.propose(X,old,pred)
 current=np.where((t[:,2]!=2)&keep,blend,old)[ii]
 rows={}
 for mode,j in [('id',12),('spatial',11)]:
  chosen=match(q,j)
  valid=np.isfinite(current)
  answers=current.copy();has=np.zeros(len(q),bool)
  for i,(goal,frac,n,ref,score,dist) in chosen.items():
   assert q[i,j]!=q[ref,j] and ids1[i]!=ids1[ref]
   answers[i]=current[i]*(1-frac)+goal*frac
   has[i]=True
  d={'all':np.ones(len(q),bool),'neighbours':has,'metres':has&(q[:,10]==2),'floors':has&(q[:,10]==1),'residential':has&(q[:,8]==1),'elevated':has&(q[:,9]>=50),'low':has&(q[:,9]<11)}
  z=q[:,9]
  for k,v in d.items():
   masks=valid&v
   vals=[c.stats(z[masks],r[masks]) for r in (old[ii],current,answers)]
   print(mode,k,[r[:6] for r in vals if r])
   rows[mode+'_'+k]=vals
 dump('checks/v2/repeats.json',dict(validation='Spatial uses 5 folds of 2 km squares for local labels and estimator. ID uses 5 random folds only for local labels. Both use original spatially held-out regressor per record. Same OSM height/levels proxies as estimate.py. No survey inference.',columns=['n','reference mean','prediction mean','median |diff|','mean |diff|','P90 |diff|','mean rel %','within 5 m %'],methods=['CBMF or CNBH median','calibrate blend when eligible','proximal consensus then blend'],results=rows),True)
def one(key):
 # Use final footprint including road trims. Do not shift urban morphology to match the neighbours.
 rows=stock(key,peer=False)[0];changes={};stats=Counter();d=[]
 def suitable(r):
  g,o,t,h,base,src,lvl,kind,pt,attr=r
  return src in ('blend','grid','cb','match','narrow','rule') and not base and not lvl and usecode(kind)<10 and not attr.get('_parent') and not attr.get('_struct') and o not in manual() and o not in ('w430060724','w1356175211')
 R=[r for r in rows if suitable(r)]
 if not len(R):return [key,stats]
 geo=np.array([r[0] for r in R]);xy=s.get_coordinates(s.centroid(geo));area=s.area(geo)
 dist,J=tree.query(xy,distance_upper_bound=205.)
 usable=(area>=42)&(area<=5500)&np.isfinite(dist)
 heights=np.array([r[3] for r in R])
 cb=np.array([r[1][0]=='c' for r in R])
 # Narrow fragments can be intrinsically small or the residual of a clipped polygon.
 # Limit screen to unaided detections. Preserve high slender landmarks and mapped dimensions.
 slender=cb&(area<179)&(heights>6.8)&((2*area/(s.length(geo)+.1)<4.45)|(heights>2.8*np.sqrt(area)))
 subset=np.flatnonzero(usable|slender)
 if len(subset):
  Q=geometry(geo[subset])
  S=np.where(usable[subset])[0]
  classes=np.asarray([usecode(R[i][7]) for i in subset])
  F=np.column_stack((Q,classes))
  if len(S):
   results=match(F[S])
   for j,(goal,w,qty,k,score,st) in results.items():
    i=subset[S[j]];g,oid,title,h,m,src,lvl,kind,pt,attr=R[i]
    if (oid.startswith('c') and (qty<2 and score>.34 or score>1.25)) or classes[S[j]]==3 and score>.48:continue
    if (goal<h*.36 and qty<2 and score>.22) or (goal>h*3.5 and qty<2 and score>.25):continue
    x=round(h*(1-w)+goal*w,2)
    if abs(x-h)<max(1.4,h*.069):continue
    changes[oid]=(x,'near',round(h,2),[str(labels[0][k]),goal,qty,st,score])
    stats['near']+=1;stats['nearCB' if cb[i] else 'nearOSM']+=1
  for j in np.where(slender[subset])[0]:
   i=subset[j];A,W,D=Q[j,2:5];h=heights[i]
   if W>6.6:continue
   # Conservative envelope: 1 floor at 1.5 m, 2 floors at 3 m, about 4 floors at 5 m.
   cap=max(3.35,1.74*W+.35 if W<3.5 else 2.88*W-3.64)
   cap=max(cap,4.5 if D>10 and W>2.45 else 3.35)
   if A>80 and W>4.8:cap*=1.24
   if h-cap<max(2.45,.25*h):continue
   oid=R[i][1]
   if oid in changes:continue
   changes[oid]=(round(float(cap),2),'thin',round(float(h),2),[round(float(W),2)])
   stats['thin']+=1
   if W<2:stats['width_lt_2m']+=1
   if h>=20:stats['thin_gt_20m']+=1
   if h>=45:stats['thin_gt_45m']+=1
 save('peers/'+key,changes)
 return [key,stats]
def apply():
 Path('cache/peers').mkdir(exist_ok=True)
 keys=list(read('city/v2/geometry.json'));z=Counter();t0=now();table={}
 with ProcessPoolExecutor(5,initializer=initref) as pool:
  for i,(k,r) in enumerate(pool.map(one,keys,chunksize=4)):
   z.update(r);table[k]=dict(r)
   if i%180==0:print(i,z,round(now()-t0,1),flush=True)
 print('finished',z)
 dump('checks/v2/peers.json',dict(counts=z,tiles=table),True)
if __name__=='__main__':
 makeindex();initref();validation()
 if 'check' not in sys.argv:apply()
