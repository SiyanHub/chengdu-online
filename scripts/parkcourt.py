"""Rectangular surface parking stalls and grade-aware vehicles.
All coordinates metre-local. Source parking polygons stay authoritative.
The striping, occupancy and vehicle positions are not observational data.
"""
from sitework import *
from base import dump
class Spaces:
 def __init__(self,p,clear,seed=559,lift=.081):
  self.p=p;self.rng=random.Random(seed);self.lift=lift
  self.free=clear;self.spaces=[];self.parked=[];self.lines=[];self.length=5.43;self.d=2.721
  sh.prepare(self.free)
 def row(self,x,y,N,angle=0,rate=.51,facing=1):
  # angle is direction along the row, not the long axis of each stall
  s=self;g=self.free;p=self.p;d=self.d;l=self.length;rng=self.rng
  m=[(x,y)for x,y in (axis(x,y,angle,(i-(N-1)*.5)*d,0) for i in range(N))]
  quads=[];lines=[];spaces=[]
  cs=np.asarray([axis(x,y,angle,u,v)for x,y in m for u,v in [(1.2,0),(-1.2,0),(0,2.55),(0,-2.55)]])
  z=sitegrade(p,cs).reshape(-1,4)
  grads=np.hypot((z[:,0]-z[:,1])/2.4,(z[:,2]-z[:,3])/5.1)
  for (x,y),slope in zip(m,grads):
   if slope>.083:continue
   def at(u,v):return axis(x,y,angle,u,v)
   q=sh.Polygon([at(u*d,v*l)for u,v in ((-.49,-.498),(.49,-.498),(.49,.498),(-.49,.498))])
   if not g.contains(q):continue
   q0=at(-.5*d,-.5*l*facing);q1=at(-.5*d,.5*l*facing);q2=at(.5*d,.5*l*facing)
   for a,b in ((q0,q1),(q1,q2),(q2,at(.5*d,-.5*l*facing))):
    u,v=np.subtract(b,a);z=hypot(u,v);dx=.057*v/z;dy=-.057*u/z
    quads.append([(a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy),(b[0]-dx,b[1]-dy),(a[0]-dx,a[1]-dy)])
   self.spaces.append(q)
   if rng.random()<rate:
    facing1=(1 if rng.random()<.621 else -1)*facing
    X,Y=at(rng.uniform(-.103,.103),rng.uniform(-.226,.226))
    t=angle+pi*.5*facing1+rng.uniform(-.024,.024)
    spaces.append((X,Y,t,rng.random()))
  if quads:
   v=np.array(quads).reshape(-1,2)
   pos=sitegrade(p,v,self.lift+.032)
   p.mesh(np.c_[v,pos],(np.arange(len(quads))[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3),0xE1DDD3,bulb(WHITE,.148),METAL)
  if spaces:
   points=np.array([axis(x,y,t,u,v)for x,y,t,seed in spaces for u,v in ((1.36,0),(-1.36,0),(0,-.821),(0,.821))])
   surface=sitegrade(p,points,self.lift-.018).reshape(-1,4)
   rotation=atan2(p.si,p.co)
   for (x,y,t,s),(a,b,c,d) in zip(spaces,surface):
    X,Y=p.geo(x,y)
    self.parked.append([round(float(v),6) for v in (X,Y,p.elev+(a+b+c+d)/4,-rotation-t,s,(a-b)/2.72,(c-d)/1.642)])
 def check(self):
  t=sh.STRtree(self.spaces)
  a,b=t.query(self.spaces,predicate='intersects')
  d=sh.area(sh.intersection(np.array(self.spaces)[a[a<b]],np.array(self.spaces)[b[a<b]]))
  assert d.sum()<.01,('stalls overlap',d.sum())
  assert all(self.free.covers(q) for q in self.spaces)
  slopes=np.linalg.norm(np.asarray(self.parked)[:,5:],axis=1)
  return dict(spaces=len(self.spaces),parked=len(self.parked),overlap=float(d.sum()),maxSlope=round(float(slopes.max()),4))
