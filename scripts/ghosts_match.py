"""Conservative, candidate-independent translation checks on current 1:1 data.

No output is used by the online city. Acceptance proposals deliberately
avoid the many cases where identical slabs can be paired in different ways.
"""
from collections import Counter
from functools import lru_cache
from base import rect
from ghosts_scan import cKDTree,np,s,tiles,road_cuts
from ghosts_controls import support
from roads import load_lines

def ratio(x,y):return min(x,y)/max(x,y)

def iou(a,b,delta):
 moved=s.transform(a,lambda p:p+delta)
 common=moved.intersection(b).area
 return float(common/(a.area+b.area-common))

def site(a,b,q):
 if a['archived']or a['blocked']or b['blocked']or b['archived']:return 'protected'
 if (a['kind']!='cbResidential'or a['code']not in ('cb','blend')or
     a['labeled']or a['levels']or a['h']<12 or b['h']<10 or
     a['id'][0]!='c'or b['id'][0]not in 'wr'):return 'usage'
 if b['kind']not in ('apartments','residential')and not (
     b['kind']=='yes'and b['code']in ('floor','osm')and
     (b['levels']>=4 or b['h']>=14)):return 'unclassified'
 # Old ambiguous or conflicting judgements are binding. The only grounds
 # that can be rechecked here are support counts from the older context.
 if a['prior']not in ('','cohort','visible'):return 'priorConflict'
 if min(a['zone'],b['zone'])>=0 and a['zone']!=b['zone']:return 'zone'
 if (min(a['area'],b['area'])<220 or min(a['short'],b['short'])<8.8
     or ratio(a['area'],b['area'])<.68 or ratio(a['long'],b['long'])<.65
     or a['h']>1.6*b['h']):return 'scale'
 distance=np.linalg.norm(np.subtract(b['xy'],a['xy']))
 if q<.68 or not 17<=distance<=82:return 'shape'
 u,v=a['sem'],b['sem']
 # Near checks go to 9 m. The final four probes range up to 17 m,
 # which can reach the real building or its neighbour.
 if (not u or not v or min(u[10],v[10])<99 or u[0]>5 or max(u[:6])>17
   or max(u[6:10])>40 or v[0]<83 or v[11]+v[12]>8):return 'land'
 return ''

@lru_cache(maxsize=5)
def streets(k):
 rows=load_lines(*map(int,k.split('_')))
 ways=[s.buffer(g,w*.5,quad_segs=3)for typ,g,*r in rows if typ=='road'
       for _,w,z,_ in [r]if z==0]
 parks=[g for typ,g,*r in rows if typ=='park'and r and r[0]in
      ('pitch','playground','garden','wood','grass','forest','grassland','park')]
 return s.STRtree(ways),s.STRtree(parks)

def conflicts(k,G):
 def share(tree):
  j=tree.query(G,predicate='intersects')
  return float(G.intersection(s.union_all(tree.geometries[j])).area/G.area)if len(j)else 0.
 return [share(tree)for tree in streets(k)]

class Neighbours:
 """Only other sources and other OSM targets participate in a vote.

 Numerical ordering of CB records is only a search bound. It never
 contributes a vote and no candidate vector is used for mode selection.
 """
 def __init__(self,D):
  self.D=D
  self.shift=D['xy'][D['b']]-D['xy'][D['a']]
  self.tree=cKDTree(D['xy'][D['a']])

 def select(self,a,b):
  D=self.D
  m=np.asarray(self.tree.query_ball_point(a['xy'],290),int)
  i,j=D['a'][m],D['b'][m]
  src,dst=D['ids'][i],D['ids'][j]
  independent=(src!=a['id'])&(dst!=b['id'])&(dst!=a['id'])
  independent&=(abs(D['batches'][i]-int(a['id'][1:]))<5300)&(D['batches'][j]==0)
  independent&=(D['size'][i]>.26*a['area'])&(D['size'][i]<3.8*a['area'])
  return np.sort(m[independent])

 def assign(self,indices,seed):
  D=self.D
  delta=np.linalg.norm(self.shift[indices]-seed,axis=1)
  # In a repeated row, one-to-one assignments prevent a single popular
  # destination from posing as a line of independent supporting buildings.
  order=np.lexsort((indices,delta-1.2*D['score'][indices]))
  src=set();dst=set();vote=[]
  for n in order:
   if delta[n]>5.4:continue
   r=indices[n];a,b=D['a'][r],D['b'][r]
   if a in src or b in dst:continue
   src.add(a);dst.add(b);vote.append(r)
  return np.array(sorted(vote),int)

 def consensus(self,U):
  if len(U)<3:return None
  tree=cKDTree(self.shift[U])
  clusters={}
  for group in tree.query_ball_point(self.shift[U],7.7):
   if len(group)<2:continue
   region=U[np.asarray(group,int)]
   med=np.median(self.shift[region],axis=0)
   vote=self.assign(region,med)
   if len(vote)<2:continue
   med=np.median(self.shift[vote],axis=0)
   vote=self.assign(U,med)
   if len(vote)<2:continue
   med=np.median(self.shift[vote],axis=0)
   spread=np.linalg.norm(self.shift[vote]-med,axis=1)
   points=self.D['xy'][self.D['a'][vote]]
   width=np.linalg.svd(points-points.mean(axis=0),compute_uv=False)[1]/np.sqrt(len(points))
   fit=float(np.sum(self.D['score'][vote]-.026*spread))
   clusters[tuple(vote)]=(fit,med,vote,float(width),float(spread.max()))
  if not clusters:return None
  winners=sorted(clusters.values(),key=lambda v:-v[0])
  fit,med,vote,width,scatter=winners[0]
  rivals=[score for score,delta,*_ in winners if np.linalg.norm(delta-med)>7.5]
  margin=fit-max(rivals,default=0.)
  return med,vote,width,scatter,margin

 def road_anchor(self,k,U):
  # This alternative is strictly limited to one documented, substantial
  # overlap with a mapped road at a nearby detection. No vote is guessed
  # from the displacement of the proposed pair.
  D=self.D
  roads=road_cuts(k);anchors=[]
  for r in U:
   i,j=D['a'][r],D['b'][r]
   delta=roads.get(D['ids'][i])
   if not delta or delta[3]!='setback'or delta[1]<.20:continue
   if D['roof'][j]<90 or D['score'][r]<.60:continue
   anchors.append(r)
  if len(anchors)!=1:return None
  return self.shift[anchors[0]],np.array(anchors,int),0.,0.,0.

 def attempt(self,k,a,b,g,h,q):
  D=self.D
  U=self.select(a,b)
  normal=self.consensus(U)
  # Two similar towers with no independent third neighbour are an alias
  # risk. Allow one mapped-road anchor only in a tightly constrained case.
  paired=(not a['prior']and q>=.77 and a['sem'][0]<=1 and max(a['sem'][:10])<=7
    and b['sem'][0]>=92 and ((a['sem'][11]>=85 and b['kind']in ('apartments','residential'))
       or (q>=.91 and len(U)==1 and b['code']in ('floor','osm'))))
  if normal and len(normal[1])>=3:
   med,vote,width,scatter,margin=normal
   if margin<.60 or width<9. or scatter>5.4:return 'ambiguous',None
   visible=D['roof'][D['a'][vote]]
   if ((visible>=0)&(visible<=30)).sum()<2:return 'weakControls',None
   mode='cohort'
  elif paired:
   proposal=self.road_anchor(k,U)
   if not proposal:return 'noRoadAnchor',None
   med,vote,width,scatter,margin=proposal
   mode='road'
  else:return 'sparse',None
  # The candidate vector is compared with the fitted result only now.
  # The earlier scalar distance gate did not influence mode selection.
  vector=np.subtract(b['xy'],a['xy'])
  error=float(np.linalg.norm(med-vector))
  held=iou(g,h,med)
  if error>4.6 or held<(.64 if mode=='road'else .52):return 'projection',None
  if mode=='road'and a['sem'][11]>=85 and error>1.6:return 'roadProjection',None
  x0,y0,x1,y1=rect(*map(int,k.split('_')))
  for shape in (g,h):
   l,d,r,u=shape.bounds
   if min(l-x0,d-y0,x1-r,y1-u)<25.:return 'edge',None
  road,park=conflicts(k,h);_,originPark=conflicts(k,g)
  if road>.08 or park>.18:return 'mappedConflict',None
  if mode=='road'and a['sem'][11]<85 and originPark<.50:return 'weakRoad',None
  refs=[(str(D['ids'][D['a'][r]]),str(D['ids'][D['b'][r]]))for r in vote]
  assert all(a['id']not in pair and b['id']not in pair for pair in refs)
  return '',dict(mode=mode,other=len(U),votes=len(vote),margin=round(margin,3),
      width=round(width,2),scatter=round(scatter,2),error=round(error,2),
      held=round(held,4),refs=refs,road=round(road,3),park=round(park,3),
      originPark=round(originPark,3))

def corroborate(a,b,proof):
 # Only now consult CMAB. A negative at the source alone is insufficient.
 # Both stored and independently aligned variants veto activity at origin.
 u,v=a['cm'],b['cm']
 if not u[2]or not v[2]:return 'noIndependentData'
 if u[0]>.08 or u[4]>.01:return 'independentSource'
 if v[4]>.04:return 'independentUsage'
 if min(v[0]-.45,v[3]-.30)<0:return 'independentTarget'
 if b['kind']=='yes'and (v[0]<.70 or v[3]<.40):return 'independentUnknown'
 if proof['mode']=='road'and (v[0]<.50 or v[3]<.35):return 'independentRoad'
 return ''

def contested(T,i,j):
 # Veto competing sources or destinations clustered at one end. Deliberately
 # use all shapes that survived preselection, even protected neighbours.
 x,y=T['x'],T['y'];O=T['objects']
 for src,dst,u,v in [(x,y,i,j),(y,x,j,i)]:
  for other in dst[(src==u)&(dst!=v)]:
   if np.linalg.norm(np.subtract(O[v]['xy'],O[other]['xy']))<10:return True
 return False

def inspect(T):
 D=Neighbours(support(T));O=T['objects'];G=T['G'];k=T['key']
 for i,j,q in zip(T['x'],T['y'],T['quality']):
  a,b=O[i],O[j];reason=site(a,b,q);proof=None
  if not reason:reason,proof=D.attempt(k,a,b,G[i],G[j],q)
  if proof:reason='contested'if contested(T,i,j)else corroborate(a,b,proof)
  yield a,b,float(q),reason,proof

if __name__=='__main__':
 counts=Counter()
 for T in tiles('train'):
  for a,b,q,reason,proof in inspect(T):
   counts[reason or 'accepted']+=1
   if proof:print(T['key'],a['id'],b['id'],round(q,3),reason or 'accepted',proof)
 print(dict(counts))
