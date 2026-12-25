"""Local ground reconstruction. A reversible cap and a matched perimeter allow
level pools, sloping parkland, raised road shoulders and dry landings in one plan.
All functions work in a Place's metre frame. Never alters the source DEM.
"""
from sitework import *
from base import dump
def roundline(line,closed=False,n=2):
 # Chaikin corner rounding. Retain both ends of open paths.
 v=np.asarray(line,dtype='f8')[:,:2]
 if closed and np.linalg.norm(v[0]-v[-1])<.0001:v=v[:-1]
 for k in range(n):
  a=v if closed else v[:-1]
  b=np.roll(v,-1,axis=0) if closed else v[1:]
  t=np.stack((a*.75+b*.25,b*.75+a*.25),axis=1).reshape(-1,2)
  v=t if closed else np.vstack((v[0],t,v[-1]))
 return v
def roundcorner(poly,step=7,n=2):
 t=sh.segmentize(poly,step)
 if t.geom_type=='Polygon':return sh.Polygon(roundline(t.exterior.coords,True,n),[roundline(q.coords,True,n)for q in t.interiors])
 if t.geom_type=='LineString':return sh.LineString(roundline(t.coords,False,n))
 return sh.union_all([roundcorner(g,step,n)for g in sh.get_parts(t)])
def path(coords,width,n=3):
 return sh.LineString(roundline(coords,False,n)).buffer(width/2,quad_segs=4)
def cubic(t):return t*t*(3-2*t)
def fitted(p,g,grade,col,material=1,light=BLANK,step=2.431,offset=0):
 # Clipped regular mesh. Boundary vertices split neighbouring patches at the
 # same grid lines. Earcut sees only bounded, simple cells on narrow footpaths.
 if g.is_empty or g.area<.0001:return
 l,b,r,u=g.bounds
 x=np.arange(floor(l/step),ceil(r/step))*step
 y=np.arange(floor(b/step),ceil(u/step))*step
 t=sh.box(x,y[:,None],x+step,y[:,None]+step).ravel()
 sh.prepare(g)
 mask=sh.contains_properly(g,t)
 q=t[mask]
 v=[];f=[]
 if len(q):
  X=sh.get_coordinates(q).reshape(-1,5,2)[:,:4,:].reshape(-1,2)
  v.append(X);f.append((np.arange(0,len(X),4)[:,None]+[0,1,2,0,2,3]).reshape(-1,3))
  idx=len(X)
 else:idx=0
 t=t[~mask]
 clips=sh.get_parts(sh.intersection(t[sh.intersects(g,t)],g))
 for piece in clips:
  for face,u in triangulate(piece):
   v.append(face);f.append(u+idx);idx+=len(face)
 if not v:return
 pts,reindex=np.unique(np.vstack(v).round(5),axis=0,return_inverse=True)
 tris=reindex.reshape(-1)[np.vstack(f)]
 keep=(tris[:,0]!=tris[:,1])&(tris[:,0]!=tris[:,2])&(tris[:,2]!=tris[:,1])
 p.mesh(np.c_[pts,grade(pts)+offset],tris[keep],col,light,material)
class Bank:
 def __init__(self,p,outline,water,base=.086):
  self.p=p
  self.shape=sh.orient_polygons(outline)
  self.edge=sh.boundary(self.shape)
  self.ponds=[(sh.orient_polygons(g),z) for g,z in water]
  self.base=base
  self.surface=sh.union_all([g for g,z in water])
  self.land=self.shape-self.surface
  self.mirrors=[]
  for g,z in self.ponds:
   if not self.shape.covers(g):raise ValueError('Basin outside park')
 def ground(self,pts):
  # Blend to the DEM exactly at the boundary. Keep a distinct raised rim
  # above each pool without changing the adjoining road grade.
  v=np.asarray(pts,dtype='f8')
  q=sh.points(v)
  d=sh.distance(self.edge,q)
  Z=sitegrade(self.p,v,self.base)
  for g,z in self.ponds:
   b=sh.distance(g,q)
   t=cubic(np.clip(np.maximum(b*.087,b/np.maximum(d+b,.0001)),0,1))
   Z=Z*t+(z+.211)*(1-t)
  return Z
 def h(self,x,y):return self.ground([(x,y)])[0]
 def save(self,f):
  dump(f,sh.to_geojson(outside(self.shape,self.p)))
 def lawn(self,g,c,m,offset=0,step=2.431,lit=BLANK):
  fitted(self.p,g,self.ground,c,m,lit,step,offset)
 def close(self,tone):
  for ring in [self.shape.exterior,*self.shape.interiors]:
   pts=sh.get_coordinates(sh.segmentize(ring,3.25))
   z=sitegrade(self.p,pts)
   self.p.loft([np.c_[pts,z-.17],np.c_[pts,z+self.base+.003]],tone,BLANK,STONE)
 def rim(self,g,z,water,ink,rim,rimColor=.083):
  p=self.p
  p.extrude(g,z,z,ink,BLANK,water)
  for ring in [g.exterior,*g.interiors]:
   pts=sh.get_coordinates(ring)
   p.loft([np.c_[pts,np.full(len(pts),z-.213)],np.c_[pts,np.full(len(pts),z+.213)]],rim,BLANK,STONE)
   for delta in np.arange(0,ring.length,27):
    x,y=ring.interpolate(delta).coords[0]
    a,b=p.geo(x,y)
    self.mirrors.append([round(a,3),round(-b,3),round(z+p.elev,3)])
  if rimColor:
   self.lawn((g.buffer(rimColor,quad_segs=2)-g)&self.land,rim,STONE,.022,step=3.94)
