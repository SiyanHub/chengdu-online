"""Local registration using the original, untrimmed source polygons.

For each possible offset, match nearby original CBMF outlines at the measured
shift and at zero shift. A source and its proposed target are both excluded
from all voting. This catches repeated-row aliases that a centroid test misses.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from base import *
from extract import batch
from scipy.spatial import cKDTree
from seam_groups import candidates

def candidate_set(R,a,b,q,xy,d,raw):
 v=R['v'];src=R['kind'][a];dst=R['kind'][b]
 mag=np.linalg.norm(d,axis=1)
 home=(src==b'cbResidential')&np.isin(dst,[b'apartments',b'residential',b'cbResidential',b'yes'])
 source=R['modifiable'][a]&(R['area'][a]>=133.)&(R['h'][a]>=8.)
 land=(v[a,0]<=19)&(v[a,1:6].max(axis=1)<=48)&(v[a,10]>=94)&(v[b,0]>=55)&(v[b,10]>=90)
 eligible=source&home&land&(mag>=13.)&(mag<101.)&(q>=.432)
 return np.flatnonzero(eligible)

def catalog(keys,hot):
 region=cKDTree(hot)
 names=[];geo=[];raw=[]
 def entries(g,ids,flag):
  if not len(g):return
  c=s.get_coordinates(s.centroid(g))
  area=s.area(g)
  mask=(area>=67.)&(area<=4900.)&(s.get_num_geometries(g)==1)&np.isfinite(region.query(c,distance_upper_bound=380.)[0])
  if not mask.any():return
  if flag:
   old=ids[mask].astype('i8')
   raw.extend(old.tolist())
   names.extend('c'+str(i) for i in old)
  else:
   entries=ids[mask].tolist()
   raw.extend([0]*len(entries));names.extend(entries)
  geo.extend(g[mask])
 for k in keys:
  p=Path('cache/cbraw')/(k+'.pkl')
  if p.exists():
   g,ids,h,cls=batch(p)
   entries(g,ids,True)
  if (Path('cache/ob')/(k+'.pkl')).exists():
   rr=[r for r in data('ob/'+k) if not r[9].get('_parent')]
   if rr:entries(np.array([r[0]for r in rr]),np.array([r[1]for r in rr]),False)
 return np.asarray(raw,'i8'),np.asarray(geo),names

def translated_iou(ga,gb,offset):
 if not len(ga):return np.array([])
 points,row=s.get_coordinates(ga,return_index=True)
 moved=s.set_coordinates(ga.copy(),points+offset[row])
 area=s.area(s.intersection(moved,gb))
 return (area/(s.area(ga)+s.area(gb)-area)).clip(0.,1.)

def one(indices,src,tar,env):
 raw,g,xy,A,tree,names=env
 # Neighbouring source observations come from a narrow, spatially
 # consistent band of CBMF IDs. A numeric gap is not evidence by itself.
 neigh=tree.query_ball_point(xy[src],253.)
 flat=np.concatenate(neigh).astype(int)
 repeat=np.repeat(np.arange(len(src)),list(map(len,neigh)))
 anchor=src[repeat]
 valid=(raw[flat]>0)&(np.abs(raw[flat]-raw[anchor])<4400)&(flat!=anchor)
 valid&=(A[flat]>=.29*A[anchor])&(A[flat]<=3.35*A[anchor])
 nei=flat[valid];row=repeat[valid]
 dx=xy[tar]-xy[src]
 support=np.bincount(row,minlength=len(src))
 def rate(shift):
  moved=xy[nei]+shift[row]
  near=tree.query_ball_point(moved,10.5)
  other=np.concatenate(near).astype(int) if len(near) else np.array([],int)
  pick=np.repeat(np.arange(len(near)),list(map(len,near))).astype(int)
  n=nei[pick];r=row[pick];ref=tar[r]
  ok=(np.abs(raw[other]-raw[ref])<4400)&(other!=ref)&(n!=other)
  ok&=(raw[other]>0)==(raw[ref]>0)
  ok&=(A[n]>.478*A[other])&(A[other]>.478*A[n])
  n=n[ok];r=r[ok];other=other[ok]
  sim=translated_iou(g[n],g[other],shift[r])
  votes=defaultdict(list)
  for j in np.flatnonzero(sim>=.385):
   votes[int(r[j])].append((float(sim[j]),int(n[j]),int(other[j])))
  # One source and one reference each contribute at most one vote.
  unique={}
  for i,lst in votes.items():
   q=[];seen=set()
   for score,x,y in sorted(lst,reverse=True):
    if x in seen or y in seen:continue
    seen.update((x,y));q.append((score,x,y))
   unique[i]=q
  return unique
 votes=rate(dx)
 baseline=rate(np.zeros_like(dx))
 select=[];fits=[];summaries=[]
 for j,idx in enumerate(indices):
  items=votes.get(j,[])
  if len(items)<2:continue
  before=baseline.get(j,[])
  refs=np.array([x for v,x,y in items])
  tars=np.array([y for v,x,y in items])
  offsets=xy[tars]-xy[refs]
  median=np.median(offsets,axis=0)
  errors=np.linalg.norm(offsets-median,axis=1)
  residual=np.linalg.norm(dx[j]-median)
  delta=np.linalg.norm(xy[refs]-xy[src[j]],axis=1)
  pts=np.vstack([xy[refs],xy[src[j]]])
  width=np.sqrt(max(0.,float(np.linalg.eigvalsh(np.cov(pts.T))[0])))
  area=sum(q for q,_,_ in items)
  original=sum(q for q,_,_ in before)
  select.append(j);fits.append(median)
  summaries.append(dict(index=int(idx),available=int(support[j]),matched=len(items),prior=len(before),fit=round(area,3),unshifted=round(original,3),
    median=median.round(3).tolist(),delta=round(float(residual),2),scatter=round(float(np.median(errors)),2),width=round(width,2),
    nearest=round(float(delta.min()),2),far=round(float(delta.max()),2),
    examples=[[names[x],names[y],round(q,3)]for q,x,y in items[:5]]))
 if not select:return {}
 shift=np.vstack(fits)
 iou=translated_iou(g[src[select]],g[tar[select]],shift)
 result={}
 for item,q in zip(summaries,iou):
  i=item.pop('index')
  item['held_iou']=round(float(q),4);result[i]=item
 return result

def run():
 start=now()
 R,a,b,Q,P,D,raw,change=candidates()
 primary=candidate_set(R,a,b,Q,P,D,raw)
 # Also challenge each possible registration with every coarse alternative,
 # including weak or non-residential neighbours in the initial 104 m radius.
 take=np.flatnonzero(np.isin(a,np.unique(a[primary])))
 keys=read('checks/v2/seam_census.json')['active_keys']
 ids=R['id']
 print('Candidate offsets',len(primary),'with alternatives',len(take),'sources',len(np.unique(a[take])),flush=True)
 labels,polys,names=catalog(keys,P[np.unique(a[take])])
 print('Raw neighbours',len(names),round(now()-start,2),flush=True)
 which={o:i for i,o in enumerate(names)}
 mapping=np.array([which.get(o.decode(),-1) for o in ids])
 take=take[(mapping[a[take]]>=0)&(mapping[b[take]]>=0)]
 xy=s.get_coordinates(s.centroid(polys))
 env=(labels,polys,xy,s.area(polys),cKDTree(xy),names)
 output={}
 for offset in range(0,len(take),360):
  ii=take[offset:offset+360]
  output.update(one(ii,mapping[a[ii]],mapping[b[ii]],env))
  if offset%3600==0:print('matched',offset,len(output),round(now()-start,2),flush=True)
 save('seam_context',output)
 print('Pairs',len(output),'sources',len(set(a[i]for i in output)),'sec',round(now()-start,1))
if __name__=='__main__':run()
