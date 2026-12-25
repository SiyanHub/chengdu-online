"""Spatial check of building parts with a nonzero lower edge. Touch is tested
as a graph of overlap in 3D, including side-supported bridges. This is a model
consistency test; never a statement about physical structural safety."""
from stock import *
from placekit import *
def inspect():
 before='before' in sys.argv
 obs=[]
 for k in sorted(Path('cache/ob').glob('*.pkl')):
  rs=data('ob/'+k.stem)
  if not before:rs=stock(k.stem,rs)[0]
  obs.extend((k.stem,r) for r in rs if r[1] not in modifications(k.stem)[0])
 geoms,keymap=[],{};groups=defaultdict(list)
 for j,(key,r) in enumerate(obs):
  geoms.append(r[0]);keymap[r[1]]=j
  groups[r[-1].get('_parent')].append(j)
 pts=np.array([r[8] for k,r in obs]);h=sample(ground(),*pts.T)
 low=h+np.array([r[4] for k,r in obs]);high=h+np.array([r[3] for k,r in obs])
 geom=np.array(geoms)
 tree=sh.STRtree(geom)
 seen=set();near=defaultdict(list)
 for j,(key,r) in enumerate(obs):
  if r[4]<=.25:seen.add(j);continue
  if r[-1].get('_posts'):
   # mesh.extrude appends octagonal shafts with the same identifier as the roof.
   p=np.asarray(r[-1]['_posts'])
   if np.all(sample(ground(),*p[:,:2].T) < low[j]+.21) and any(r[0].covers(sh.Point(x,n))for x,n,rad in p):
    seen.add(j);continue
  g=r[0]
  for v in tree.query(g,predicate='dwithin',distance=.57):
   if j==v or high[v]<low[j]-.48 or high[j]<low[v]-.48:continue
   near[j].append(v)
 while True:
  new=[i for i,v in near.items() if i not in seen and any(j in seen for j in v)]
  if not new:break
  seen.update(new)
 issue=sorted(set(range(len(obs)))-seen,key=lambda j:-obs[j][1][4]*obs[j][1][0].area)
 fp,attrs,oid=projected('bld')
 parents={i:(g,t) for g,t,i in zip(fp,attrs,oid) if i in groups}
 rows=[]
 for j in issue:
  tile,r=obs[j]
  g,oid,name,H,L,src,floors,use,anchor,t=r
  parent=t.get('_parent','');pg,pt=parents.get(parent,(None,{}))
  # Identify an identical whole building outline even if V1 suppressed it.
  frac=round(g.intersection(pg).area/(g.union(pg).area+.001),3) if pg and pg.is_valid else None
  station=(round(g.centroid.x),round(g.centroid.y))
  rows.append([tile,oid,name,use,H,L,round(g.area,2),parent,round(pg.area,2) if pg else None,frac,pt.get('height'),pt.get('building:levels'),len(groups[parent]),t.get('building:part'),station,pt.get('name'),round(r[0].distance(pg),2) if pg else None])
 print('OSM',len(obs),'nonzero',sum(r[4]>.25 for k,r in obs),'No plausible connection to ground',len(rows),'parents',len(set(r[7] for r in rows)))
 dump('checks/v2/overhangs'+('' if before else '-after')+'.json',rows)
 for r in rows[:52]:print(*r[:14],r[-3])
if __name__=='__main__':inspect()
