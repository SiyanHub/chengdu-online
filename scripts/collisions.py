"""Broad-phase plan and narrow-phase height test for stacked OSM parts and
CBMF footprints. Signals refer to solid volumes and do not assert building truth.
The test allows overlapping bounds for components that meet at a common slab."""
from stock import *
from placekit import top,ground
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from math import hypot
def tile(key):
 i,j=map(int,key.split('_'))
 rows=stock(key)[0];source=len(rows)
 # Include neighbours that extend out of their tile. Only test each pair once.
 for plus,delta in [(0,1),(1,-1),(1,0),(1,1)]:
  if not source:continue
  name=tid(i+plus,j+delta)
  if Path('cache/edges/'+name+'.pkl').exists():
   rows.extend(data('edges/'+name))
 if not rows:return []
 g=np.array([r[0] for r in rows])
 st=s.STRtree(g)
 a,b=st.query(g[:source]);keep=(a<b)
 a,b=a[keep],b[keep]
 areas=s.area(g)
 overlap=s.area(s.intersection(g[a],g[b]))
 frac=overlap/np.minimum(areas[a],areas[b]).clip(.02)
 idx=np.flatnonzero((overlap>3)&(frac>.12))
 if not len(idx):return []
 h=np.array([q[3] for q in rows]);m=np.array([q[4] for q in rows]);xy=np.array([q[8] for q in rows])
 datum=sample(ground(),*xy.T)
 lo=datum+m;hi=datum+h
 obs=[]
 for u in idx:
  p,q=a[u],b[u]
  delta=min(hi[p],hi[q])-max(lo[p],lo[q])
  if delta<.45:continue
  rate=float(delta/min(h[p]-m[p],h[q]-m[q]))
  def meta(k):
   r=rows[k]
   return [r[1],r[2],r[3],r[4],r[-1].get('_parent'),r[5],round(float(areas[k]),1),round(float(datum[k]),2)]
  obs.append([key,round(float(overlap[u]*delta),1),round(float(frac[u]),4),round(rate,3),round(float(overlap[u]),1),meta(p),meta(q)])
 return obs
def prepare(key):
 i,j=map(int,key.split('_'));rows=stock(key)[0]
 if not rows:return
 g=np.asarray([r[0] for r in rows])
 inside=s.box(i*T-T/2,j*T-T/2,i*T+T/2,j*T+T/2)
 # cross-edge duplicates require an overrun by either piece. Add buffer for
 # large footprints centred just over the adjacent boundary.
 box=s.buffer(inside,-740,quad_segs=1)
 flags=np.flatnonzero(~s.contains(box,g))
 save('edges/'+key,[rows[k] for k in flags])
def scan():
 Path('cache/edges').mkdir(exist_ok=True,parents=True)
 keys=sorted(p.stem for p in Path('city/buildings').glob('*.json'))
 with ProcessPoolExecutor(5) as worker:
  if 'osm' in sys.argv:keys=[p.stem for p in Path('cache/ob').glob('*.pkl')]
  list(worker.map(prepare,keys,chunksize=5))
  hits=sum(list(worker.map(tile,keys,chunksize=5)),[])
 hits.sort(key=lambda x:-x[1])
 print('Total',len(hits),'over 90%',sum(1 for x in hits if x[2]>.9 and x[3]>.8))
 dest=Path('checks/v2/intersections'+('' if 'before' in sys.argv else '-after')+'.json');dump(dest,hits)
 print(Counter(''.join(sorted([x[5][0][0],x[6][0][0]])) for x in hits))
 for r in hits[:24]:print(*r)
if __name__=='__main__':scan()
