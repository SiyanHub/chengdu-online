"""Intersect finite-height CBMF candidates with the actual elevated mesh,
including the part of a span just across a sector boundary. OSM objects that
meet the surface are reviewed separately. No change to the GeoPackage.
"""
from stock import *
from spans import under
from concurrent.futures import ProcessPoolExecutor
import sys
@lru_cache(maxsize=20)
def from_cell(k):
 file=Path('cache/spans')/(k+'.pkl')
 if file.exists():return data('spans/'+k)
 return []
def shapes(key):
 S=[];low=[];high=[];sources=[];ranks=[]
 i,j=map(int,key.split('_'))
 a,b,c,d=rect(i,j)
 for u in (i-1,i,i+1):
  for v in (j-1,j,j+1):
   for oid,rank,layer,w,A,B,z,mask in from_cell(tid(u,v)):
    if rank<3 or rank>10 or w<2.61:continue
    if (i!=u or j!=v) and (A[:,0].max()<a-132 or A[:,0].min()>c+132 or A[:,1].max()<b-132 or A[:,1].min()>d+132):continue
    S.append(np.concatenate([B[:-1],B[1:,::-1]],axis=1))
    sources.extend([oid]*(len(B)-1))
    ranks.extend([rank]*(len(B)-1))
    low.append(np.minimum(z[1:],z[:-1])-under(rank,w))
    high.append(np.maximum(z[1:],z[:-1]))
 if not S:return
 Q=s.polygons(np.concatenate(S))
 bad=~s.is_valid(Q)
 if bad.any():Q[bad]=s.make_valid(Q[bad])
 return Q,np.concatenate(low),np.concatenate(high),sources,ranks
# Decisions from span_review.py. Severe matches to long road corridors stay
# available under Review. Uncertain edges on broad industrial sites are trimmed only.
CORRIDOR=set("""c3925457 c3607298 c3514639 c756307 c4124929 c3640747 c3586735 c3605491 c3512459 c3438373 c3438655 c3636547 c3438846""".split())
def init():
 global field,judged
 field=raster('h')
 judged=read('checks/v2/span-review.json') if 'first' not in sys.argv and Path('checks/v2/span-review.json').exists() else {}
def check(k):
 trial='audit' in sys.argv
 patches={};events=[];cnt=Counter()
 def finish():
  if not trial:save('spanclear/'+k,patches)
  return k,cnt,events
 terrain=shapes(k)
 if terrain is None:return finish()
 Q,lo,hi,ways,ranks=terrain
 rows=stock(k,elevated=trial)[0]
 if not rows:return finish()
 shapes0=np.array([r[0]for r in rows])
 points=np.array([r[8]for r in rows])
 z=sample(field,*points.T)
 high=z+np.array([r[3]for r in rows]);low=z+np.array([r[4]for r in rows])
 u,v=s.STRtree(shapes0).query(Q,predicate='intersects')
 cnt['planPairs']+=len(u)
 mask=(lo[u]+.05<high[v])&(hi[u]+.03>low[v])
 u=u[mask];v=v[mask]
 if not len(u):return finish()
 a=s.area(s.intersection(shapes0[v],Q[u]))
 records=defaultdict(list)
 for pos in np.flatnonzero(a>.18):records[v[pos]].append(int(u[pos]))
 for b,ids in records.items():
  g,oid,title,H,M,src,level,use,pt,t=rows[b]
  if t.get('_posts'):cnt['openPlan']+=1;continue
  before=g.area
  tot=s.union_all(Q[ids])
  incision=g.intersection(tot)
  if incision.area<1.9 or incision.area/before<.0037:continue
  inner=tot.buffer(-.291,quad_segs=2)
  if inner.is_empty or g.intersection(inner).area<.97:continue
  links=sorted(set(ways[m]for m in ids))
  overlap=round(incision.area,1);reason=''
  if not oid.startswith('c') or M>0 or oid in manual() or t.get('_parent') or before>3400 and oid not in judged:
   cnt['retained']+=1;method='retained'
  else:
   # Dilation includes the merging corners of neighbouring deck triangles.
   void=tot.buffer(.226,quad_segs=2,join_style='bevel')
   rest=s.difference(g,void)
   solids=[p for p in s.get_parts(rest)if p.geom_type=='Polygon' and p.area>10 and p.buffer(-.814).area>.8]
   new=s.MultiPolygon(solids)
   if not new.is_valid:new=new.buffer(0)
   size=new.area;fraction=1-size/before
   if oid in CORRIDOR:
    new=None;method='elevated'
    reason=f'狭长轮廓沿 {judged[oid]["way"]} 延伸约 {judged[oid]["length"]} 米，重叠高架，疑似将桥面提取为建筑。保留原始记录供复核。'
   elif size<14 or fraction>.697:
    new=None;method='elevated'
    reason='推算体量穿过高架结构，轮廓主体移至待复核层。'
   else:
    method='setback'
    reason=f'相邻的高架桥面与此推算体量在高度上重叠。在原有 {before:.1f} 平方米外轮廓中保留约 {size:.1f} 平方米。'
   if oid in road_cuts(k):reason=road_cuts(k)[oid][2]+' '+reason
   patches[oid]=(new,round(fraction,5),reason+' 高架段 '+','.join(links[:3])+'。',method)
   cnt[method]+=1
  events.append([oid,k,method,round(before,1),overlap,round(high[b]-np.max(lo[ids]),2),links,round(pt[0]),round(pt[1]),use,title])
 return finish()
def run():
 Path('cache/spanclear').mkdir(exist_ok=True,parents=True)
 keys=list(read('city/v2/geometry.json'))
 start=now();summary=Counter();changes=[]
 with ProcessPoolExecutor(4,initializer=init) as pool:
  for j,(k,c,d) in enumerate(pool.map(check,keys,chunksize=4)):
   changes+=d;summary+=c
   if j%150==0:print(j,k,len(changes),round(now()-start,2),flush=True)
 print(summary)
 dest='checks/v2/bridge_overlap'+('_after' if 'audit' in sys.argv else '_first' if 'first' in sys.argv else '')+'.json'
 dump(dest,dict(counts=summary,features=sorted(changes,key=lambda v:-v[4])))
if __name__=='__main__':run()
