"""Check conflict geometries without ever editing the source layers.
1. Explicit underground locations do not become above-ground buildings.
2. CBMF candidates with strong overlap at a road, rail or bridge are flagged for review.
3. Small high-rise anomalies are flagged for local, scale-appropriate re-estimation.
"""
from buildings import *
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
from roads import load_lines
def init():
 global underground
 underground=set(read('cache/underground.json'))
def scan(key):
 rows=inputs(*map(int,key.split('_')))
 if not rows:return key,{},{}
 gg=np.array([r[0] for r in rows]);ids=np.array([r[1] for r in rows])
 area=s.area(gg);height=np.asarray([r[3] for r in rows])
 iscb=np.array([v.startswith('c') for v in ids])
 cen=s.get_coordinates(s.centroid(gg))
 review={}
 for i in np.where(~iscb)[0]:
  if rows[i][1] in underground:review[rows[i][1]]=['underground',1,rows[i][2]]
 # Use the exact local road centerline; exclude footpaths, pedestrian areas and tunnels.
 near=[]
 for o in load_lines(*map(int,key.split('_'))):
  if len(o)<6:continue
  category,g,rank,width,level,_=o
  if level<0 or rank<4 or category not in ('road','rail','runway'):continue
  if width<2.5:continue
  near.append((g,width,level,category,rank))
 if near and iscb.any():
  zones=np.array([g for g,*args in near])
  widths=np.array([w*.5 for g,w,*_ in near])
  # Exclude a small gap at the outer kerb and use flat caps. Adjacent buildings need clearance.
  zones=s.buffer(zones,np.maximum(.71,widths-.26),quad_segs=2,cap_style='flat')
  a,b=s.STRtree(zones).query(gg,predicate='intersects')
  mask=iscb[a]&(area[a]<4400)
  a=a[mask];b=b[mask]
  if len(a):
   overlap=s.area(s.intersection(gg[a],zones[b]))/np.maximum(area[a],.001)
   for j in np.where(overlap>.235)[0]:
    i=a[j];r=near[b[j]];v=float(overlap[j]);oid=rows[i][1]
    typ='elevated' if r[2]>0 else r[3]
    if oid in review and review[oid][1]>v:continue
    review[oid]=[typ,round(v,4),r[-1]]
 # Only flag highly improbable aspect ratios. Keep the original values in every audit record.
 wh=s.bounds(gg);longer=np.maximum(wh[:,2]-wh[:,0],wh[:,3]-wh[:,1])
 candidates=np.where(iscb&(height>21)&(height>np.sqrt(area.clip(.1))*4.45)&(area<380))[0]
 slivers={}
 if len(candidates):
  halls=(area>72)&(height>3)
  if np.any(halls):
   nn=cKDTree(cen[halls]);scale=height[halls]
   for i,neighbors in zip(candidates,nn.query_ball_point(cen[candidates],62)):
    close=scale[neighbors];close=close[close>2]
    median=float(np.median(close)) if len(close) else 0
    slivers[rows[i][1]]=[round(float(height[i]),2),round(float(area[i]),2),round(median,2),len(close)]
 # A retained shape and its complete, raw data remain available regardless of visibility.
 return key,review,slivers
def active_review(v):
 return (v[0]=='underground' or v[0]=='elevated' and v[1]>.479 or v[0]=='rail' and v[1]>.68 or v[0]=='road' and v[1]>.53 or v[0]=='runway' and v[1]>.5)
def run():
 omit={r for g,t,r in data('osm_outlines') if t.get('location')=='underground'}
 dump('cache/underground.json',sorted(omit))
 keys=list(read('city/v2/geometry.json'))
 results={};alerts={};slivers={};objects=Counter();excluded=Counter();t0=now()
 with ProcessPoolExecutor(4,initializer=init) as p:
  for j,(key,review,special) in enumerate(p.map(scan,keys,chunksize=2)):
   drop={oid:v for oid,v in review.items() if active_review(v)}
   if drop:results[key]=drop
   if review:alerts[key]=review
   if special:slivers[key]=special
   objects.update(v[0] for v in review.values())
   excluded.update(v[0] for v in drop.values())
   if j%100==0:print(j,round(now()-t0,1),objects,excluded,flush=True)
 dump('checks/v2/intersections.json',dict(test=objects,excluded=excluded,flagged=alerts))
 dump('cache/remove.json',results)
 dump('checks/v2/narrow.json',slivers)
 print('total',objects,excluded,'narrow',sum(len(v) for v in slivers.values()))
if __name__=='__main__':run()
