"""Associate ground-floor public points with possible wall segments.
No floors or doors are cut out. Metric wall attachment is independently auditable.
We cannot infer whether the shop is still operating or the exact side/building.
"""
from stock import *
from collections import defaultdict,Counter
import sys,struct,itertools,math
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
def custom_refs():
 replaced=set()
 for p in Path('city/v2/places').glob('*.glb'):
  with open(p,'rb') as f:
   f.seek(12);n=int.from_bytes(f.read(4),'little');f.seek(20)
   nodes=json.loads(f.read(n))['nodes']
  for node in nodes:
   obj=node.get('extras',{})
   replaced.update(obj.get('replaces',[]))
   if obj.get('oid'):replaced.add(obj['oid'])
 return replaced
def plan():
 jobs=defaultdict(list)
 for r in data('addresses_on_foot'):
  x,y=r[:2];i,j,I,J=tile_of(np.array([x-166,y-166,x+166,y+166]))
  for a in range(i,I+1):
   for b in range(j,J+1):jobs[tid(a,b)].append(r)
 for g,t,ref in data('osm_outlines'):
  if ref in public_buildings():
   p=g.centroid;z=(p.x,p.y,*public_buildings()[ref],ref,False,False)
   for a,b in {tuple(tile_of(np.array(g.centroid.coords[0]))),tuple(tile_of(np.array(g.representative_point().coords[0])))}:
    jobs[tid(a,b)].append(z)
 valid=read('city/v2/geometry.json')
 return [(key,pts) for key,pts in jobs.items() if key in valid]
@lru_cache(maxsize=1)
def public_buildings():return data('civic_stores')
@lru_cache(maxsize=1)
def exclude():return custom_refs()
blocked={'cbIndustrial','industrial','cbMedical','cbEducation','cbGovernment','government','hospital','school','dormitory','university','temple','manufacture','greenhouse','warehouse','monastery','hangar','grandstand','shrine','castle','chapel','mosque','cathedral','stadium','roof','shed','garages','tomb','church','kiosk','service','bunker','ruins','carport','bridge','tent','grandstand','transformer_tower','water_tower','construction'}
def solve(job):
 key,points=job
 rows=stock(key)[0];g=[r[0] for r in rows]
 local=[z for z,r in enumerate(rows) if r[4]<.18 and r[3]>=2.81]
 tree=s.STRtree([g[z] for z in local])
 roads=p=Path('cache/traffic/'+key+'.pkl')
 rg=[];rw=[];priority=[]
 if p.exists():
  for oid,line,mode,w,layer,*r in data('traffic/'+key)[0]:
   if layer or mode>9 or mode==9:continue
   rg.append(line);rw.append(min(28,w*.5));priority.append(mode)
 rt=s.STRtree(rg)
 @lru_cache(maxsize=5000)
 def sides(j):
  body=s.orient_polygons(s.remove_repeated_points(g[j],tolerance=.000001));walls=[]
  for part in parts(body):
   for a,b in itertools.pairwise(part.exterior.coords):
    x,n=a;dx=b[0]-x;dy=b[1]-n
    u=math.hypot(dx,dy)
    if u<2.051:continue
    walls.append((x,n,dx/u,dy/u,u))
  return walls
 candidates=[]
 for x,n,use,title,node,door,groundlevel in points:
  poi=s.Point(x,n);onbld=not node[0].isdigit();isentry=use=='entry'
  if use=='yes' and not title:continue
  if use=='yes':use='shop'
  near=tree.query(poi,predicate='dwithin',distance=1.03 if isentry else 5.136 if onbld else 4.1)
  items=[]
  for l in sorted(near):
   j=local[l];shape,oid,name,h,z,src,lvl,kind,pt,t=rows[j]
   if onbld and oid!=node:continue
   if not onbld and oid in public_buildings() and not isentry:continue
   if g[j].area>(12000 if isentry else 4150) or g[j].area<24 or oid in exclude() or t.get('location')=='underground':continue
   if kind in blocked or t.get('building:part') or t.get('_parent'):continue
   if not isentry and not onbld:
    if title==name:continue
    if kind in ('detached','bungalow','house','villa','semidetached_house','terrace') or (kind=='cbResidential' and h<6.11 and g[j].area<72):continue
   inside=shape.contains(poi)
   for edge,(a,b,u,v,L) in enumerate(sides(j)):
    if L<(2.31 if isentry else 3.01):continue
    w=1.73 if isentry else min(8.4 if use in ('supermarket','bank','convenience','restaurant','shop') else 6.65,L-.37)
    q=(x-a)*u+(n-b)*v
    t=max(w*.5+.147,min(L-w*.5-.147,q))
    e=a+t*u;f=b+t*v
    dist=math.hypot(e-x,f-n)
    if not onbld and dist>(1.52 if isentry else (8.11 if inside else 4.8)):continue
    if not onbld and not inside and (x-a)*v-(n-b)*u<-.22:continue
    if not isentry and L<3.039:continue
    o=s.Point(e+v*.33,f-u*.33);wc=s.LineString([(e+v*.733-u*(w/2-.075),f-u*.733-v*(w/2-.075)),(e+v*.733+u*(w/2-.075),f-u*.733+v*(w/2-.075))])
    # No blank billboard over blocked gaps or over a neighbouring footprint.
    if tree.query(wc,predicate='dwithin',distance=.672).size:continue
    public=0;free=4;segment=None
    for m in rt.query(o,predicate='dwithin',distance=31.5):
     road=rg[m];pt0=road.interpolate(road.project(o))
     du=pt0.x-e;dv=pt0.y-f
     if du*v-dv*u<.11:continue
     close=math.hypot(du,dv);kerb=close-rw[m]
     if priority[m]>=3:free=min(free,kerb)
     if kerb>20 or (du*v-dv*u)/max(.001,close)<.559:continue
     ray=s.LineString([(e+v*.79,f-u*.79),pt0.coords[0]])
     if tree.query(ray,predicate='intersects').size:continue
     value=(1.56 if 3<priority[m] else 1.217 if priority[m]==2 else 1.)*max(0,1.-.039*max(0,kerb))
     if value>public:public=value;segment=int(m)
    if free<.22 or (not public and not (inside or door or onbld or dist<2)):continue
    score=(.1 if onbld else dist)+(.0 if inside or door or onbld else 1.18)-1.73*public-min(1,w/7)*.54+(.25 if (h>56 or kind=='cbResidential') else 0)
    store=[round(e,3),round(f,3),round(w,2),use,title,oid if onbld else 'n'+node,round(dist,2),round(free,2),int(door),round(u,5),round(v,5)]
    items.append((score,key,oid,edge,round(t,3),store))
  candidates.extend(sorted(items)[:3])
 return candidates

def match(jobs,workers):
 t=now()
 if workers>1:
  with ProcessPoolExecutor(workers) as pool:choices=[v for group in pool.map(solve,jobs,chunksize=6) for v in group]
 else:choices=[v for job in jobs for v in solve(job)]
 available=sorted(choices,key=lambda r:(not r[-1][5].startswith(('w','r')),not r[-1][8],not bool(r[-1][4]),r[0],r[1],r[2],r[-1][5]))
 chosen=set();target=defaultdict(lambda:defaultdict(list));sides=defaultdict(list);hist=Counter();tags=Counter()
 for score,key,oid,edge,dist,v in available:
  if v[5] in chosen:continue
  adj=sides[(oid,edge)]
  if any(abs(u-dist)<.5*(a+v[2])+.235 for u,a in adj):continue
  if any(math.hypot(v[0]-x[0],v[1]-x[1])<1.65 for x in target[key][oid]):continue
  adj.append((dist,v[2]));chosen.add(v[5]);hist[v[3]]+=1
  tags['signed' if v[4] else 'unnamed']+=1
  tags['door' if v[8] else 'poi' if v[5].startswith('n') else 'whole building']+=1
  target[key][oid].append(v)
 print('time',round(now()-t,2),'tiles',len(jobs),len(target),'links',len(chosen),'buildings',sum(map(len,target.values())),hist.most_common(10),tags,flush=True)
 return target
def summarize(output):
 allfront=[v for places in output.values()for slots in places.values()for v in slots]
 grounded=[v for v in allfront if v[5].startswith('n')]
 out=dict(objects=sum(map(len,output.values())),signs=sum(1 for v in allfront if v[4]),points=len(allfront),direct_door=sum(r[8] for r in allfront),mappedBuilding=len(allfront)-len(grounded),nodeOffsets=np.round(np.percentile([r[6] for r in grounded],[0,50,75,95,100]),3).tolist() if grounded else [],uses=Counter(z[3] for z in allfront))
 assert len({v[5] for v in allfront})==len(allfront)
 dump('checks/v2/fronts.json',out,True)
 return out
if __name__=='__main__':
 jobs=plan()
 if len(sys.argv)>1:
  jobset=set(sys.argv[1:])
  jobs=[(k,v) for k,v in jobs if k in jobset]
  out=match(jobs,1);dump('cache/preview_links.json',out)
 else:
  all=match(jobs,6)
  dump('cache/fronts.all.json',all)
  import subprocess
  subprocess.run(['node','scripts/frontcheck.mjs','--filter'],check=True)
  summarize(read('city/v2/fronts.json'))
