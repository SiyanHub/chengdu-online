"""Estimate street-name sign positions about grade junctions.
Coordinates always in metres. Placement is a streetscape cue, not point truth.
"""
from base import *
from stock import stock
from sitework import sample,ground
from scipy.spatial import cKDTree
import shapely as sh
import pyogrio
import sys
from math import hypot
def proposal(rows,indices):
 # For each approach that meets another road, begin just behind the crossing.
 origins=defaultdict(list)
 near=set()
 for i,(g,oid,name,kind,w,lv,rank) in enumerate(rows):
  if lv or rank not in range(2,8) or kind in ('track','steps') or kind.endswith('link'):continue
  if name:near.add(i)
  for p in (g.coords[0],g.coords[-1]):origins[tuple(np.round(p,2))].append((i,w))
 print('possible',len(near),flush=True)
 lines=[];src=[];station=[];lr=[];side=[]
 for i in sorted(near):
  g,oid,name,kind,w,lv,rank=rows[i]
  if len(name)>11 or re.search(r'[^0-9一-鿿Ａ-ＺA-Z·]|高速|立交|停车场|绿道|隧道|特大桥',name)or w>39:continue
  points=sh.get_coordinates(g)
  lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
  starts=[];last=-100.
  for j,p in enumerate(points):
   a=origins.get(tuple(np.round(p,2)),())
   if lengths[j]-last<24.:continue
   width=max([d for k,d in a if k!=i and rows[k][2]!=name]+[0.])
   if width==0 and j>0 and j<len(points)-1:continue
   starts.append((lengths[j],max(1.,width)))
   last=lengths[j]
  for offset,width in starts:
   for t in [1,-1]:
    a=offset+t*(width*.5+7.61)
    if not 2.5<a<lengths[-1]-2.5:continue
    for k,extra in enumerate([0.,4.73,8.35,2.25]):
     b=a+t*extra
     if not 1.46<b<lengths[-1]-1.46:continue
     lines.append(g);station.append(b);src.append((i,indices[i],float(k),rank))
     lr.append(t if k<3 else -t);side.append(w*.5+([1.21,1.16,1.089,1.085][k] if rank>2 else .73))
 print('locations',len(src),flush=True)
 a=np.asarray(station);lines=np.asarray(lines)
 A=sh.get_coordinates(sh.line_interpolate_point(lines,a-1.44))
 B=sh.get_coordinates(sh.line_interpolate_point(lines,a+1.44))
 C=sh.get_coordinates(sh.line_interpolate_point(lines,a))
 d=B-A
 norm=np.linalg.norm(d,axis=1)
 v=d/np.maximum(norm,.01)[:,None]
 perp=v[:,::-1]*np.array([1.,-1.])
 xy=C+perp*(np.array(side)*lr)[:,None]
 return np.column_stack([xy,v,np.asarray(src)])[norm>2.74]
def obstacles(buf,rows):
 geom=[];width=[]
 for g,oid,title,kind,w,layer,rank in rows:
  if not layer:
   geom.append(g)
   width.append(w*.5+.353)
 I=sh.STRtree(geom);G=I.geometries
 w=np.asarray(width)
 mask=np.ones(len(buf),bool)
 for a in range(0,len(buf),15070):
  p=sh.points(buf[a:a+15070,:2]);i,j=I.query(p,predicate='dwithin',distance=21.)
  mask[i[sh.distance(p[i],G[j])<w[j]]+a]=False
 del I,G
 buf=buf[mask]
 water=sh.from_wkb(pyogrio.raw.read('city/Chengdu_vectors.gpkg',layer='water')[2])
 m,n=sh.STRtree(water).query(sh.points(buf[:,:2]),predicate='dwithin',distance=.98)
 keep=np.ones(len(buf),bool);keep[m]=False
 print('road & water',len(buf),keep.sum(),flush=True)
 return buf[keep]
def screen(buf):
 # Nearby building stock, lamps, bus shelters and planted rows.
 tile=tile_of(buf[:,:2])
 groups=defaultdict(list)
 for i,a in enumerate(tile):groups[tid(*a)].append(i)
 G=read('city/v2/geometry.json')
 visible=np.ones(len(tile),bool)
 for it,(key,pool) in enumerate(groups.items()):
  x,y=map(int,key.split('_'));a,b,c,d=rect(x,y)
  id=np.array(pool)
  row=buf[id]
  points=sh.points(row[:,:2])
  keep=np.ones(len(row),bool)
  if key in G:
   g=[q[0]for q in stock(key)[0]if q[4]<3.39]
   xs,ys=sh.STRtree(g).query(points,predicate='dwithin',distance=1.752)
   keep[xs]=False
  feet=[]
  p=Path('city/v2/wood/'+key+'.bin')
  if p.is_file():
   wood=np.fromfile(p,'<i2').reshape(-1,6)
   feet.append(np.c_[a+wood[:,0]*.2,d-wood[:,1]*.2])
  p=Path('city/v2/streets/'+key+'.bin')
  if p.is_file():
   r=np.fromfile(p,'<f4').reshape(-1,8);r=r[r[:,4]>3]
   feet.append(np.c_[x*T+r[:,0],y*T-r[:,2]])
  if feet:
   cum=np.concatenate(feet)
   if len(cum):
    dist,_=cKDTree(cum).query(row[:,:2],distance_upper_bound=2.389)
    keep[dist<2.389]=False
  visible[id[~keep]]=False
  if it%150==0:print('tiles',it,len(groups),int(visible.sum()),flush=True)
 return buf[visible]
def layouts(buf):
 # Reject a post if any actual above-pavement furniture vertex, midpoint,
 # or canopy landing in a handcrafted scene occupies its placement.
 from inspect_city import glb
 valid=np.ones(len(buf),bool)
 tree=cKDTree(buf[:,:2])
 for path in sorted(Path('city/v2/places').glob('*.glb')):
  if path.stem.startswith('gates'):continue
  for node,pts,idx,attrs in glb(path):
   meta=node.get('extras',{})
   pos=node.get('translation')or [0,0,0]
   p=np.array([pos[0],-pos[2]])
   radius=float(np.max(np.abs(pts[:,[0,2]])))*1.46+24
   subset=np.array(tree.query_ball_point(p,radius),int)
   if not len(subset):continue
   row=buf[subset]
   xy=pts[:,[0,2]]*np.array([1.,-1.])+p
   h=pts[:,1]+pos[1]
   dz=h-sample(ground(),*xy.T)
   a=(dz>.297)&(dz<3.51)
   if a.any():
    g=xy[idx[a[idx].any(1)]]
    q=np.concatenate([xy[a],g.mean(1),((g+np.roll(g,-1,axis=1))*.5).reshape(-1,2)])
    d=cKDTree(q).query(row[:,:2],distance_upper_bound=.97)[0]
    valid[subset[d<.97]]=False
   if meta.get('planting'):
    co=np.asarray([r[:2] for r in meta['planting']])
    d=cKDTree(co).query(row[:,:2],distance_upper_bound=2.14)[0]
    valid[subset[d<2.14]]=False
 print('sites avoided',int((~valid).sum()),flush=True)
 return buf[valid]
def choose(buf):
 byroad=defaultdict(list)
 grid=defaultdict(list)
 save0=[]
 for j in np.lexsort((buf[:,1],-buf[:,7],buf[:,6])):
  x,n,cos,sin,i,group,k,rank=buf[j]
  key=tile_of(np.array([x,n]))
  idx=int(group)
  if any(abs(x-u)<158 and abs(n-v)<158 and hypot(x-u,n-v)<146 for u,v in byroad[idx]):continue
  a,b=np.floor(x/18),np.floor(n/18)
  if any(hypot(x-u,n-v)<10.4 for l in range(-1,2) for m in range(-1,2) for u,v in grid[(a+l,b+m)]):continue
  grid[(a,b)].append((x,n))
  byroad[idx].append((x,n))
  save0.append(j)
 return buf[save0]
def pack(buf):
 out=defaultdict(list)
 h=sample(ground(),buf[:,0],buf[:,1])
 names=read('city/v2/roads.json')
 for (x,n,c,s,i,j,k,rank),e in zip(buf,h):
  key=tid(*tile_of(np.array([x,n])))
  out[key].append([round(float(x),3),round(float(n),3),round(float(e),3),round(float(c),5),round(float(s),5),int(j)])
 dump('city/v2/roadboards.json',out)
 stat=dict(placements=len(buf),names=len(set(names[int(t)][0]for t in buf[:,5])),groups=len(set(buf[:,5])),tiles=len(out))
 print(stat)
 dump('checks/v2/roadboards.json',stat,True)
def run():
 if 'layout' in sys.argv:
  pack(choose(layouts(np.load('cache/roadposts.npy'))));return
 if 'resume' not in sys.argv:
  rows,indices=data('plaque_rows')
  buf=obstacles(proposal(rows,indices),rows)
  np.save('cache/roadboards.npy',buf)
 buf=screen(np.load('cache/roadboards.npy'))
 np.save('cache/roadposts.npy',buf)
 pack(choose(layouts(buf)))
if __name__=='__main__':run()