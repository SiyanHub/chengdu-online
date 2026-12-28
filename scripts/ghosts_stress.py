"""Blind geometry checks, separate from the deployable candidate gate."""
from collections import Counter
from ghosts_scan import seam_manifest,np,s,centred,cKDTree
from ghosts_match import Neighbours,site,corroborate,iou

def adjudicate(fit,a,b,g,h):
 if not fit:return False
 med,vote,width,spread,margin=fit
 delta=np.subtract(b['xy'],a['xy'])
 return (len(vote)>=3 and width>=9 and spread<=5.4 and margin>=.60
     and np.linalg.norm(med-delta)<=4.6 and iou(g,h,med)>=.52)

def historical(T,D):
 # These labels are previous review decisions, not field observations.
 # Only test local geometry. The previous inventory has different filters.
 O=T['objects'];G=T['G'];book=seam_manifest()['tiles'].get(T['key'],{})
 counts=Counter({x:0 for x in ('historical','recovered','historicalAliases','wrongHistorical',
   'standingPairs','standingGeometry','standingSite','standingAccepted')})
 for i,j,q in zip(T['x'],T['y'],T['quality']):
  a,b=O[i],O[j]
  former=book.get(a['id'],{}).get('keep',{}).get('id','')
  known=former[:1]in ('w','r')
  # Standing controls combine positive evidence from two different layers.
  # The geometry-only pass is blind to both source classifications.
  standing=(not a['archived']and a['cm'][0]>=.65 and a['cm'][1]>=.45
        and a['sem'][0]>=60 and b['sem'][0]>=75 and q>=.60)
  if not known and not standing:continue
  trial=D.consensus(D.select(a,b))
  ok=adjudicate(trial,a,b,G[i],G[j])
  if known:
   if b['id']==former:counts.update(historical=1,recovered=int(ok))
   else:counts.update(historicalAliases=1,wrongHistorical=int(ok))
  if standing:
   direct=not site(a,b,q)
   proof=D.attempt(T['key'],a,b,G[i],G[j],q)[1]if direct else None
   counts.update(standingPairs=1,standingGeometry=int(ok),standingSite=int(direct),
                standingAccepted=int(bool(proof and not corroborate(a,b,proof))))
 return counts

def clones(T,limit=32):
 # Use held-out OSM footprint geometry, including real spacings, as a stress
 # fixture. Inject copies at a known common shift plus <= 1.2 m error per
 # axis. The warped test observations and their controls never reach city data.
 O=T['objects'];G=T['G'];indices=np.unique(T['y'])
 P=np.array([O[j]['xy']for j in indices]);tree=cKDTree(P)
 cnt=Counter({x:0 for x in ('injected','recovered','falseTargets','wrong','aliased','aliasAccepted')})
 for n,p in enumerate(P):
  if cnt['injected']>=limit:break
  neighbours=tree.query_ball_point(p,177.)
  adjacent=[r for r in neighbours if r!=n and np.linalg.norm(P[r]-p)>14]
  if len(adjacent)<5:continue
  other=sorted(adjacent,key=lambda j:np.linalg.norm(P[j]-p))[:8]
  idx=indices[[n]+other];count=len(idx)
  g=G[idx];xy=P[[n]+other]
  # Two-axis spread avoids using a single uniform street as positive truth.
  width=np.linalg.svd(xy[1:]-xy[1:].mean(axis=0),compute_uv=False)[1]/np.sqrt(count-1)
  if width<14:continue
  delta=np.array([32.,-28.])if n%2 else np.array([-23.,39.])
  jitter=1.2*np.column_stack([np.sin(np.arange(count)+n),np.cos(np.arange(count)+n)])
  jitter[0]=0
  xy_src=xy-delta+jitter
  observed=s.transform(g[0],lambda p:p-delta)
  # Real centered-shape IoU supplies all cross-pair distractors.
  centered=centred(g,xy);A=s.area(g)
  x,y=np.where(np.linalg.norm(xy_src[:,None,:]-xy[None,:,:],axis=2)<106.)
  shared=s.area(s.intersection(centered[x],centered[y]))
  quality=shared/(A[x]+A[y]-shared)
  ok=quality>=.50;x,y,quality=x[ok],y[ok],quality[ok]
  names=[O[t]['id']for t in idx]
  identifiers=['c'+str(i+1)for i in range(count)]
  d=dict(ids=np.array(identifiers+names),batches=np.r_[np.arange(1,count+1),np.zeros(count)],
    a=x,b=y+count,score=quality,size=np.r_[A,A],xy=np.vstack([xy_src,xy]))
  source=dict(id='c1',xy=xy_src[0],area=A[0]);b=O[idx[0]]
  solver=Neighbours(d)
  m=solver.select(source,b)
  assert 0 not in d['a'][m]and count not in d['b'][m]
  result=adjudicate(solver.consensus(m),source,b,observed,g[0])
  cnt.update(injected=1,recovered=int(result))
  for z in y[(x==0)&(y!=0)]:
   wrong=O[idx[z]]
   result=adjudicate(solver.consensus(solver.select(source,wrong)),source,wrong,observed,g[z])
   cnt.update(falseTargets=1,wrong=int(result))
  # A duplicate, equally good full set of references creates a second
  # translation solution. No tie may be resolved by the candidate's shift.
  D=np.arange(count)
  clone=dict(ids=np.r_[d['ids'],np.array(['w'+str(9900000000+i)for i in D])],
    batches=np.r_[d['batches'],np.zeros(count)],size=np.r_[d['size'],A],
    a=np.r_[D,D],b=np.r_[D+count,D+2*count],score=np.ones(2*count),
    xy=np.vstack([d['xy'],xy+np.array([19.,21.])]))
  alias=Neighbours(clone)
  ambiguous=adjudicate(alias.consensus(alias.select(source,b)),source,b,observed,g[0])
  cnt.update(aliased=1,aliasAccepted=int(ambiguous))
 return cnt
