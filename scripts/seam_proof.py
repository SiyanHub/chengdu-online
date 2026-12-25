"""Measure source, retained counterpart and independent shifted-source coverage.

This is a proposal generator only. It never writes a display-layer manifest.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
os.environ['CHENGDU_SEAMS']='0'
from base import *
from seam_groups import candidates
from seam_context import candidate_set
from stock import stock,manual,peer_estimates,bases,open_roofs,tower_estimates
from roads import load_lines
from surface_data import array
from street_evidence import lc
from functools import lru_cache

@lru_cache(maxsize=4)
def canopy(k):
 return array(k,'chm')

@lru_cache(maxsize=4)
def land(k):
 ways=load_lines(*map(int,k.split('_')))
 roads=[(g,w) for typ,g,*r in ways if typ=='road' for _,w,z,_ in [r] if z==0]
 paths=[s.buffer(g,w*.5,quad_segs=3)for g,w in roads]
 parks=[g for typ,g,*r in ways if typ=='park'and r[0]in ('pitch','playground','garden','wood','grass','forest','grassland','park')]
 return s.STRtree(paths),s.STRtree(parks)

def overlap(g,tree):
 idx=tree.query(g,predicate='intersects')
 if not len(idx):return 0.0
 return float(g.intersection(s.union_all(tree.geometries[idx])).area/g.area)

def sample(g,detail=True):
 # One sample per interior pixel centre, including cells in adjacent tiles.
 # Missing cells do not count as support, even in a partially filled tile.
 x,y,u,v=g.bounds
 nx=np.arange(math.floor(x),math.ceil(u))+.5
 ny=np.arange(math.floor(y),math.ceil(v))+.5
 xx,yy=np.meshgrid(nx,ny)
 take=s.contains_xy(g,xx,yy)
 m,n=xx[take],yy[take]
 count=len(m)
 if count<20:return {}
 tile=tile_of(np.column_stack([m,n]))
 vals=np.zeros(count,'u1')
 trees=np.zeros(count,'u1')
 unique,reverse=np.unique(tile,axis=0,return_inverse=True)
 reverse=reverse.reshape(-1)
 for t,(i,j)in enumerate(unique):
  k=tid(i,j);r=lc(k)
  if r is None:continue
  c=reverse==t
  left,bot,right,top=rect(i,j)
  a=(m[c]-left).astype(int);b=(top-n[c]).astype(int)
  vals[c]=r[b,a]
  if detail:
   z=canopy(k)
   if z is not None and len(z)>1:
    scale=T//len(z);trees[c]=z[b//scale,a//scale]
 def pct(n):return round(float(np.mean(n)*100),1)
 result=dict(roof=pct(vals==6),valid=pct(vals>0))
 if detail:
  k=tid(*tile_of(np.array(g.centroid.coords[0])))
  rd,pk=land(k)
  result.update(cells=count,road=pct(vals==7),water=pct(vals==5),treeGrass=pct((vals==1)|(vals==2)),
    canopyGE5=pct(trees>=5) if canopy(k) is not None else None,
    mappedRoad=round(100*overlap(g,rd),1),mappedPark=round(100*overlap(g,pk),1))
 return result

def offset(g,d):return s.transform(g,lambda p:p+d)

def raw_active(pairs,R):
 which=defaultdict(set)
 for i in pairs:which[R[i]['k'].decode()].add(R[i]['id'].decode())
 stat={}
 for k in sorted(which):
  candidates=which[k]
  protected=set(manual())|set(peer_estimates(k))|set(bases().get(k,{}))|set(open_roofs().get(k,{}))|set(tower_estimates(k))
  for row in stock(k)[0]:
   g,oid,title,h,mn,source,level,use,p,t=row
   if oid not in candidates:continue
   eligible=bool(oid.startswith('c') and oid not in protected and not title and not mn and not level and use=='cbResidential'
      and source in ('cb','blend','narrow') and not any(t.get(k) for k in ('height','_parent','_struct','_frame','building:part')))
   stat[oid]=(row,sample(g),eligible)
 return stat

def independent_support(g):
 # A small registration error of up to about 7 m is credible. Do not call
 # the source empty when any of these shifts recovers a substantial roof.
 steps=[(0,4),(0,7),(0,-6),(6,0),(-6,0),(5,5),(-5,5),(-5,-5),(5,-5)]
 return max(sample(offset(g,v),False).get('roof',0) for v in steps)

def run():
 start=now()
 R,a,b,Q,P,D,raw,back=candidates()
 G=data('seam_groups');context=data('seam_context')
 primary=set(candidate_set(R,a,b,Q,P,D,raw))
 U=R['id']
 witnesses={j:t for group in G.values() for j,*v,t in group}
 by=defaultdict(list)
 for j,d in context.items():by[a[j]].append(j)
 def score(j):
  v=context[j]
  # A comparison score to reject alternative offsets. Not a probability.
  return v['fit']-.48*v['unshifted']+.13*len(witnesses.get(j,()))-.13*v['delta']+1.7*v['held_iou']
 pairs=[]
 for j,r in context.items():
  if j not in primary:continue
  if r['matched']<3 or r['fit']-r['unshifted']<1.25 or r['width']<5 or r['held_iou']<.39 or r['delta']>6.1 or r['scatter']>6.2:
   if U[a[j]]!=b'c672693':continue
  pairs.append(j)
 print('Preliminary pairs',len(pairs),flush=True)
 state=raw_active(np.unique(np.r_[a[pairs],b[pairs]]),R)
 print('Current stock',len(state),'elapsed',round(now()-start,2),flush=True)
 results={}
 names=read('city/v2/precinct/guide.json')
 def desc(i):
  oid=U[i].decode()
  row,cov,eligible=state[oid]
  g=row[0]
  place=names[R['zone'][i]][2] if R['zone'][i] else ''
  return dict(id=oid,key=R['k'][i].decode(),precinct=place,zone=int(R['zone'][i]),size=round(g.area,4),
        centre=np.round(g.centroid.coords[0],3).tolist(),h=round(float(row[3]),4),src=row[5],kind=row[7],surface=cov)
 for j in sorted(pairs,key=lambda j:R['k'][a[j]]):
  i,k=a[j],b[j]
  oid,other=[U[ix].decode()for ix in (i,k)]
  if oid not in state or other not in state:continue
  sx,cov,eligible=state[oid];tx,tcov,_=state[other]
  if not eligible or not cov or not tcov:continue
  d=context[j]
  fitted=np.array(d['median'])-back[i]+back[k]
  reg=offset(sx[0],fitted)
  moved=sample(reg,False)
  if not moved:continue
  area=tx[0].intersection(reg).area
  iou=area/(tx[0].area+sx[0].area-area)
  links=[]
  for z in witnesses.get(j,()):
   p,q=a[z],b[z]
   links.append([U[p].decode(),U[q].decode(),float(round(float(Q[z]),3)),int(R['v'][p,0]),int(R['v'][q,0])])
  alt=max((z for z in by[i]if z!=j),key=score,default=None)
  margin=score(j)-(score(alt)if alt is not None else 0)
  altid=U[b[alt]].decode()if alt is not None else None
  detail=dict(source=desc(i),keep=desc(k),shift=D[j].round(2).tolist(),centredIoU=round(float(Q[j]),4),
   distance=round(float(np.linalg.norm(D[j])),2),short=round(float(R['short'][i]),2),
   regShift=fitted.round(2).tolist(),regIoU=round(float(iou),4),regLand=moved,reg=d,
   nearRoof=independent_support(sx[0]),margin=round(margin,3),alternative=altid,
   aligned=len(links),matches=links[:5])
  results[j]=detail
 save('seam_proof',results)
 print('Rechecked pairs',len(results),'sources',len(set(a[j]for j in results)),'elapsed',round(now()-start,2))
if __name__=='__main__':run()
