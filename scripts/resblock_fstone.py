"""Decorative low-rise stucco towers, stone gables and rooftop transitions.

Interpret the massing and materials seen on p. 174 of the project profile.
The image does not identify an individual wing or a surveyed ridge height.
"""
from resblock_fdetails import *

def pediment(f,u,v,z,w,deep,h,stone):
 # The apex remains below the original envelope. Clay wings and returns
 # have depth so the edge reads in oblique views from the footpaths.
 t=f.xyz;p=f.p
 p.tri(t(u-w*.5,v,z),t(u+w*.5,v,z),t(u,v,z+h),stone,BLANK,STUCCO)
 for s in (-1,1):
  x0=u+s*(w*.5+.21)
  for k in range(3):
   a=k/3;b=(k+1)/3
   def point(l,offset):return t(u*(1-l)+x0*l,offset,z+h*(1-l)+.062)
   p.q(point(a,v+.25),point(b,v+.25),point(b,v-deep),point(a,v-deep),[0x9f432c,0xb25236,0xa54e34][k],BLANK,CERAMIC)
  f.blade(u,z+h,x0,z,.137,v+.26,0x703d2b,WOOD)
  f.blade(u,z+h-.092,x0,z-.092,.072,v+.154,0xe9d7b7,STONE)
  for x in (.256,.613,.874):
   f.box(u+(x0-u)*x,v+.036,z+h*(1-x)-.148,.112,.269,.129,DARKWOOD,WOOD)
def stair_tower(f,u,span,over):
 p=f.p
 lo=4.402 if over else p.lobby-.033
 z=p.eave+.524;off=.864
 w=span-.066
 f.post(u,off,(z+lo)*.5,w,off+.07,z-lo,0xf1e7cf,STUCCO)
 for sign in (-1.,1.):
  f.post(u+sign*(w*.5-.087),off+.063,(z+lo)*.5,.168,.09,z-lo,SILL,STONE)
 pediment(f,u,off,z,w,2.166,.637,0xf0e3c7)
 # Narrow landing windows and an ornamental rail at the top.
 for n in range(1,p.levels):
  if over and n==1:continue
  base=n*p.pitch
  ww,hh=(1.374,1.956)if n==p.levels-1 else (.82,1.292)
  f.panel(u,off+.032,base+1.437,ww+.157,hh+.19,BRONZE,WOOD)
  film(f,u,off+.062,base+1.437,ww,hh,p.rng.choice(GLAZES),17,bulb(WARM,.093 if n%2==0 else .04))
  f.strip(u,off+.21,base+1.267-hh*.5,ww+.331,.252,.156,STONEWALL,STONE)
  if n==p.levels-1:
   f.strip(u,off+.5,base+.318,ww+.299,.581,.164,STONEWALL,STONE)
   film(f,u,off+.434,base+.804,ww+.093,.927,RAIL,20)
   f.panel(u,off+.467,base+1.283,ww+.148,.077,BRONZE,METAL)
   arch(f,u,off+.155,base+2.512,ww*.56,.238,.126,.181,8)
  elif n%3==0:f.panel(u,off+.093,base+1.438,ww,.056,BRONZE,METAL)
 # Circular cartouche visible above the arch of the entry.
 if over:
  medallion(f,u,off+.069,5.083,.391)
def medallion(f,x,v,z,r):
 f.p.pipe(f.xyz(x,v-.151,z),f.xyz(x,v,z),r,SILL,m=STONE,N=16)
 f.p.pipe(f.xyz(x,v,z),f.xyz(x,v+.061,z),r*.778,CREAM,m=STONE,N=16)
 for k in range(8):
  a=k*pi/4
  def q(w,d):return f.xyz(x+r*(w*sin(a)+d*cos(a)),v+.083,z+r*(d*sin(a)-w*cos(a)))
  f.p.q(q(0,.096),q(-.134,.336),q(0,.629),q(.134,.336),SAND if k%2 else STONEWALL,BLANK,STONE)
def stone_wing(f,u,w,start):
 # Earthen side piers with sunlit cream voussoirs at the top balcony.
 p=f.p
 high=p.eave+.058
 for s in (-1.,1.):
  x=u+s*(w*.5-.068)
  f.post(x,1.214,(start+high)*.5,.376,1.243,high-start,0x7c4637,21)
  for k in range(11):
   z=start+(k+.5)*.322
   f.panel(x,1.252,z,.361,.31,(0x874839,0xa95d48,0xaa7354,0x955840)[(p.no+k)%4],STONE)
 f.strip(u,1.268,high-.061,w+.325,1.288,.319,0x934632,21)
 pediment(f,u,1.232,high,w+.317,2.682,.626,0x854331)

def rooftop(f,w,d):
 p=f.p;z=p.eave;top=p.maximum
 # Split the ridgeline into hipped roof fields and a flat central bay.
 # Side wings vary with the individual plate rather than scaling one roof.
 centre=(.31 if w>35 else .357)*w
 side=(w+.806-centre)*.5
 f.box(0,0,z+.037,centre+.471,d+.267,.226,0xcbb59d,STONE)
 for s in (-1,1):
  u=(side+centre)*.5*s
  piece=f.span(u,side)
  clay_roof(piece,side+.024,d+.866,z,top)
  f.box(0,s*(d*.5+.027),z+.257,centre+.166,.238,.389,SILL,STONE)
  f.box(0,s*(d*.5+.027),z+.45,centre+.146,.351,.075,0xa37453,STONE)
 # Low ventilated lid behind the projecting tower.
 vents(p,*f.xy(0,.54),z+.161,min(4.2,centre*.576),2.517,.821,f.angle)
 for s in (-1.,1.):
  x=s*centre*.402
  f.box(x,0,z+.264,.183,d-.137,.339,0xa78870,METAL)
  f.box(x,0,z+.459,.218,d-.158,.068,DUNE,METAL)
