"""Point and frontage lookups. Keep the point and the interpreted wall distinct.
Choose an approximately unobstructed camera direction without relocating objects.
Store compact alternate locations for short walls, street trees and narrow alleys.
"""
from base import *
from stock import stock
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
def matches():
 orig=read('city/search.json')
 groups=defaultdict(list)
 for i,(name,x,y,*a) in enumerate(orig):groups[name].append((x,y,i))
 out=read('city/v2/fronts.json')
 walls={a[5]:a for group in out.values() for shops in group.values() for a in shops if a[4]}
 expected={k for k in walls}
 extra=[];linked={};n=0
 def add(name,x,y,ref):
  nonlocal n
  best=min(((math.hypot(x-x1,y-y1),i)for x1,y1,i in groups[name]),default=(99,-1))
  if best[0]<(3.56 if ref.startswith('n') else 61) and str(best[1]) not in linked:i=best[1]
  else:
   i=len(orig)+len(extra)
   extra.append([name,round(x,2),round(y,2),'',ref])
  if ref in walls:linked[str(i)]=ref;expected.discard(ref)
  n+=1
 for x,y,kind,name,node,door,ground in data('addresses_on_foot'):
  if name:add(name,x,y,'n'+node)
 for ref in list(sorted(expected)):
  x,y,_,kind,name,*other=walls[ref]
  add(name,x,y,ref)
 assert not expected
 return dict(alias=extra,link=linked,original=len(orig),observations=n)
@lru_cache(maxsize=1)
def prunes():return read('city/v2/sport/prune.json')
@lru_cache(maxsize=5)
def entities(k):
 if not Path(f'city/v2/solid/{k}.json').exists():return [],np.empty((0,3))
 v=[r[0] for r in stock(k)[0] if r[4]<4.3 and r[3]>1.75]
 p=Path('city/v2/wood')/(k+'.bin')
 if not p.exists():return v,np.empty((0,3))
 x,y=np.array(k.split('_'),int)*4096
 a=np.fromfile(p,'<i2').reshape(-1,6)
 if k in prunes():a[prunes()[k],3]=0
 a=a[(a[:,3]>14)&(a[:,3]<290)]
 return v,np.column_stack([x-2048+a[:,0]*.2,y+2048-a[:,1]*.2,np.maximum(.382,np.minimum((a[:,4]&255)*.0461,a[:,3]*.05))])
def angles(row):
 k,entry=row
 origins=[(u[0],u[1]) for seq in entry.values() for u in seq if u[4]]
 if not origins:return {}
 x,y=np.array(origins).T
 r=38
 x0,y0,x1,y1=tile_of(np.array([min(x)-r,min(y)-r,max(x)+r,max(y)+r]))
 reg=s.box(min(x)-r,min(y)-r,max(x)+r,max(y)+r)
 all=[];stems=[]
 for i in range(x0,x1+1):
  for j in range(y0,y1+1):
   p,a=entities(tid(i,j));all.extend(p)
   if len(a):stems.append(a[s.contains_xy(reg,a[:,0],a[:,1])])
 ix=s.STRtree(all)
 a=np.vstack(stems) if stems else np.empty((0,3))
 wood=s.STRtree(s.points(a[:,:2]))
 out={}
 for oid,fronts in entry.items():
  for x,y,w,kind,name,ref,err,free,door,u,v in fronts:
   if not name:continue
   # A short fan of front views. Reject any route that intersects other blocks.
   theta=math.atan2(v,u)
   ideal=max(6.47,min(13.372,w*1.463))
   p=s.Point(x,y)
   j=wood.query(p,predicate='dwithin',distance=22)
   W=a[j,:]-[x,y,0]
   options=[]
   for shift in [0,-13,14,-26,27,-39,39,-51,51,-58,58]:
    rad=theta+math.radians(shift)
    dx=math.sin(rad);dy=-math.cos(rad)
    line=s.LineString([(x+.619*v,y-.619*u),(x+dx*ideal,y+dy*ideal)])
    b=ix.query(line,predicate='dwithin',distance=.391)
    D=ideal
    if len(b):D=min([D]+[p.distance(s.intersection(line,all[l].buffer(.421,quad_segs=1)))-.401 for l in b])
    if not math.isfinite(D):D=3.3
    d=max(3.36,D)
    penalty=0
    if len(W):
     along=W[:,0]*dx+W[:,1]*dy
     X=np.abs(W[:,0]*dy-W[:,1]*dx)
     aperture=np.maximum(0,(1-along/d)*w*.269)
     bad=(along>0)&(along<d+.76)
     penalty=float(np.clip((W[:,2]+aperture-X)/np.maximum(.3,W[:,2]+aperture),0,1)[bad].sum())
    score=penalty*3.4+max(0,ideal-D)/ideal*2.55+abs(shift)*.012
    if D<3.39:score+=15
    options.append((score,shift,d,D<3.39))
   score,turn,d,blocked=min(options)
   out[ref]=[round(math.degrees(theta)+turn,2),round(d,2),int(blocked),round(score,3)]
 return out
def near_street(d):
 from shapely import STRtree
 nms=[];roads=[]
 for g,t,ref in data('road'):
  n='玉林东路' if str(ref).lstrip('w')=='265592587' else label(t)
  if n and len(n)<23 and t.get('highway') not in ('motorway','motorway_link','services','raceway') and not t.get('tunnel') and not t.get('layer') in ('1','2','3','-1'):
   roads.append(g);nms.append(n)
 W=STRtree(xy(np.asarray(roads)))
 rows=[a for v in read('city/v2/fronts.json').values() for r in v.values() for a in r if a[4]]
 st=s.points([(r[0],r[1]) for r in rows])
 i,j=W.query_nearest(st,max_distance=62.,all_matches=False)
 d['near']={rows[k][5]:nms[l] for k,l in zip(i,j)}
 return d
if __name__=='__main__':
 t=now()
 things=matches()
 if Path('city/v2/fronts.json').exists():
  cut=read('city/v2/fronts.json')
  with ProcessPoolExecutor(6) as pool:
   angles0=[v for v in pool.map(angles,cut.items(),chunksize=3)]
  things['view']={k:v for group in angles0 for k,v in group.items()}
 near_street(things)
 assert set(things['view'])==set(things['link'].values())
 dump('city/v2/find/shops.json',things)
 summary={k:len(v) if isinstance(v,(list,dict)) else v for k,v in things.items()}
 summary['narrow']=sum(v[2] for v in things['view'].values())
 summary['offsetViews']=sum(v[3]>.5 for v in things['view'].values())
 dump('checks/v2/shops-index.json',summary,True)
 print(summary,'elapsed',round(now()-t,2))