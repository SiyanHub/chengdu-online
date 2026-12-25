"""Landscape utilities for specific local architectural sites.
Architectural ground is clipped against the actual DEM triangles in map space.
These site plans, trees and planted areas are illustrative unless tagged.
"""
from curtain import *
from terrain import L,U,STEP
from math import floor
from shapely import affinity
def sitegrade(p,points,offset=0):
 x,n=np.asarray(points,dtype='f8').T
 u=x*p.co-n*p.si+p.xy[0]
 v=n*p.co+x*p.si+p.xy[1]
 return sample(ground(),u,v)-p.elev+offset
def drape(p,g,h,col,lit=BLANK,m=MARBLE,seed=None):
 if g.is_empty or g.area<.0004:return
 world=outside(g,p)
 world=sh.set_precision(world,.00013)
 l,b,r,u=world.bounds;step=STEP
 renderer=random.Random(seed) if seed else None
 v=[];t=[]
 sh.prepare(world)
 for ix in range(floor((l-L)/step),ceil((r-L)/step)):
  for iy in range(floor((U-u)/step),ceil((U-b)/step)):
   x,y=L+ix*step,U-iy*step
   for a,b1,c in [((x,y),(x+step,y),(x,y-step)),((x+step,y),(x+step,y-step),(x,y-step))]:
    tri=sh.Polygon([a,b1,c])
    if not world.intersects(tri):continue
    cell=tri if world.covers(tri) else sh.intersection(world,tri)
    if cell.is_empty:continue
    for pts,f in triangulate(cell):
     t.extend(f+len(v));v.extend(pts)
 if not v:return
 x,y=np.array(v).T;bx,by=p.xy
 z=sample(ground(),x,y)-p.elev+h
 pt=np.c_[(x-bx)*p.co+(y-by)*p.si,-(x-bx)*p.si+(y-by)*p.co,z]
 if renderer is None:p.mesh(pt,t,col,lit,m)
 else:
  for a,b,c in t:p.tri(pt[a],pt[b],pt[c],scaled(col,renderer.uniform(.96,1.047)),lit,m)
def coping(p,g,h,w,d,c,lit=BLANK,m=STONE):
 for a,b in edge_loop(sh.segmentize(g,8)):
  p.beam((*a,p.surface(*a)+h),(*b,p.surface(*b)+h),w,d,c,lit,m)
def tree(p,x,y,z,H=5.3,r=1.927,seed=29,col=0x4A6936):
 # Small street trees for local garden vignettes. Preserve a clear trunk and
 # air under a set of irregularly distributed crown clusters.
 rng=random.Random(seed)
 root=(x,y,z);at=(x+.077,y+.121,z+H*.602)
 p.pipe(root,at,.118*H/5,0x59483D,BLANK,WOOD,N=6,r2=.067,caps=False)
 for j in range(6):
  a=j*2.41+rng.uniform(-.38,.38)
  d=rng.uniform(.41,.733)*r if j!=5 else .14
  center=(x+d*cos(a),y+d*sin(a),z+(rng.uniform(.527,.749) if j!=5 else .834)*H)
  branch=(x,y,z+H*rng.uniform(.331,.467))
  p.pipe(branch,center,.057,0x705037,BLANK,WOOD,N=5,r2=.024,caps=False)
  scale=rng.uniform(.429,.758)
  cc=scaled(col,rng.uniform(.844,1.125))
  p.ellipsoid(*center,r*scale,r*scale*rng.uniform(.836,1.202),H*scale*.338,cc,bulb(COOLGREEN,.025),FOLIAGE,N=7,K=5,smooth=True)
COOLGREEN=(.372,.694,.271)
def lightpost(p,x,y,z,h,a=0):
 p.revolve(x,y,[(z-.14,.209),(z+.489,.195),(z+.64,.106),(z+h,.083)],0x586365,bulb(WHITE,.08),METAL,N=7)
 p.block(x,y,z+h,.974,.423,.189,0x788589,bulb(WHITE,.089),METAL,a)
 p.block(x,y,z+h-.114,.892,.391,.062,0xF7E0B9,bulb(WHITE,2.29),LED,a)
def walkway(p,curve,width,z=.157,c=0xC8B7A1,m=MARBLE,lit=BLANK):
 points=np.array(curve,dtype='f8')
 if len(points)<2:return
 d=np.gradient(points,axis=0)
 n=d[:,::-1]*[1,-1]/np.maximum(.000001,np.linalg.norm(d,axis=1)[:,None])
 a=points+n*width*.5;b=points-n*width*.5
 p.loft([np.c_[a,sitegrade(p,a,z)],np.c_[b,sitegrade(p,b,z)]],c,lit,m,True)
def roadclip(p,key,bounds,minRank=1,shoulder=.281):
 # Builder is consistent with the amount of pavement in transport.py.
 result=[]
 for oid,geo,rank,width,level,*rest in data('traffic/'+key)[0]:
  if level or rank<minRank or rank>9 or not bounds.intersects(geo):continue
  curb=(min(width*.142,1.64) if rank>4 else .69) if 4<=rank<=7 and width>4.54 else 0
  result.append(into(geo,p).buffer(width*.5+curb+shoulder,quad_segs=5))
 return sh.union_all(result)
from base import data
