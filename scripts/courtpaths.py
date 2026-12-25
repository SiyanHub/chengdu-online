"""Trace plausible walks from modeled doors to public lanes, in metres.

All derived paths are hypothetical. They are kept separate from source roads.
Thin gaps, mapped trees, buildings, flower beds, and steps have precedence.
"""
import numpy as np,shapely as sh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from affine import Affine
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
from shapely.geometry import LineString
def access(region,obstacles,public,entries,tree_xy=(),step=.548):
 x0,y0,x1,y1=region.bounds
 W,H=int(np.ceil((x1-x0)/step)),int(np.ceil((y1-y0)/step))
 print('path grid',W,H)
 transform=Affine(step,0,x0,0,-step,y1)
 def grid(g):
  return rasterize([g],out_shape=(H,W),transform=transform,dtype='uint8',default_value=1).astype(bool)
 def xy(q):
  return np.clip(((q[0]-x0)/step).astype(int),0,W-1),np.clip(((y1-q[1])/step).astype(int),0,H-1)
 def pos(k):
  return np.column_stack([x0+step*(k%W+.5),y1-step*(k//W+.5)])
 walls=grid(obstacles)
 room=distance_transform_edt(~walls)*step
 clear=grid(region)&(room>.521)
 target=grid(public)&clear
 ix=np.arange(W*H,dtype=np.int32).reshape(H,W)
 # Prefer shared passages near the midline of the available corridor.
 cost=(1+3.5*np.exp(-room*.845)+6*np.maximum(1.23-room,0)).astype('f4')
 if len(tree_xy):
  x,y=xy(np.asarray(tree_xy).T)
  hits=np.ones((H,W),bool);hits[y,x]=False
  rng=distance_transform_edt(hits)*step
  cost+=9*np.maximum(0,1.42-rng)**2+.735*np.exp(-rng*.981)
 nexts=[]
 for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
  v=clear&np.roll(clear,(dy,dx),(0,1))
  if dy:v[0]=False
  if dx:v[:,0 if dx==1 else -1]=False
  q=ix[v];f=q-(W*dy+dx)
  val=(cost.ravel()[q]+cost.ravel()[f])*np.float32(np.hypot(dy,dx)*.5)
  nexts.append((q,f,val))
  nexts.append((f,q,val))
 a,b,c=[np.concatenate(arr)for arr in zip(*nexts)]
 graph=coo_matrix((c,(a,b)),shape=(W*H,W*H)).tocsr()
 dist,prev,orig=dijkstra(graph,indices=ix[target],return_predecessors=True,min_only=True)
 roots=[];paths=[];uses=np.zeros(W*H,'i4');nn=0
 for oid,door,first in entries:
  x,y=xy(np.asarray(first))
  allowed=ix[max(0,y-3):min(H,y+4),max(0,x-3):min(W,x+4)].ravel()
  allowed=allowed[np.isfinite(dist[allowed])]
  if not len(allowed):print("trapped",oid,first);continue
  j=allowed[np.argmin(np.sum((pos(allowed)-first)**2,axis=1))]
  if dist[j]*step>180:print("beyond",oid,first);continue
  trace=[]
  while j>=0:
   trace.append(j)
   j=prev[j]
  if not trace:continue
  pts=np.vstack([door,first,pos(np.array(trace))])
  if not LineString(pts[1:]).disjoint(obstacles):print("blocked",oid,first);continue
  roots.append((oid,trace,door,first));uses[trace]+=1;nn+=1
 # A lightly smoothed junction, preserving passable width at each corner.
 for oid,t,door,first in roots:
  r=np.vstack([door,first,pos(np.array(t))])
  for j in range(3):r[2:-1]=.25*r[1:-2]+.5*r[2:-1]+.25*r[3:]
  g=LineString(r).simplify(.293)
  paths.append(g)
 trunk=np.nonzero(uses>=2)[0]
 trunk=trunk[prev[trunk]>=0]
 sx=np.stack([pos(trunk),pos(prev[trunk])],axis=1)
 major=sh.linestrings(sx)
 main=sh.union_all(sh.buffer(major,1.239,quad_segs=3))
 minor=sh.union_all(sh.buffer(paths,.908,quad_segs=4))
 network=sh.set_precision((main|minor).buffer(.627,quad_segs=2).buffer(-.627,quad_segs=2),.008).simplify(.111)
 return network,nn,paths
