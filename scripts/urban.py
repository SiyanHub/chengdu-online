"""Shared, metric plaza / podium details. Default working plane +X east, +Y north, +Z up."""
from foundation import *
from signs import letters
TAU=2*pi
WHITE=(1,.84,.63);AMBER=(1,.486,.147);BLUE=(.35,.66,1);MINT=(.35,1,.86)
RUST=0x625145;INK=0x292E32;SILVER=0xBFC7C5;SAND=0xCBBDA5;PALE=0xECEAE0
OLDGOLD=0xB6863E;BRASS=0xE4AB45
def axis(x,y,a,u,v):
 return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
def xy(x,y,r,a,z):
 return (x+r*cos(a),y+r*sin(a),z)
def angles(count,a=0,b=TAU):return np.linspace(a,b,count,endpoint=False)
def disk(x,y,r,n=64):return sh.Point(x,y).buffer(r,quad_segs=ceil(n/4))
def ring(x,y,outer,inner,n=64):return disk(x,y,outer,n)-disk(x,y,inner,n)
def band(p,x,y,r,low,hi,w,c,light=BLANK,m=None,start=0,end=TAU,n=64):
 # thin turned strips with explicit upward and outer surface normals
 a=np.linspace(start,end,n+1)
 def row(rad,z):return [(x+rad*cos(b),y+rad*sin(b),z) for b in a]
 if hi>low:
  p.loft([row(r,low),row(r,hi)],c,light,m,True)
  if w>.006:p.loft([row(r-w,hi),row(r-w,low)],c,light,m,True)
 if w>.006:
  p.loft([row(r,hi),row(r-w,hi)],c,light,m,True)
  if hi>low:p.loft([row(r-w,low),row(r,low)],c,light,m,True)
  if end-start<TAU-.001:
   for b in [start,end]:p.q(xy(x,y,r,b,low),xy(x,y,r-w,b,low),xy(x,y,r-w,b,hi),xy(x,y,r,b,hi),c,light,m)
def bezier(xy,n=16):
 points=np.asarray(xy,'f8')
 t=np.linspace(0,1,n+1)[:,None,None];f=points[None]
 for _ in range(1,len(points)):f=f[:,:-1]*(1-t)+f[:,1:]*t
 return f[:,0].tolist()
def chain(*curves,n=12):
 out=[curves[0]]
 for pts in curves[1:]:out.extend(bezier([out[-1],*pts],n)[1:])
 return out
def pipepath(p,path,r,c,light=BLANK,mat=METAL,N=7,caps=True):
 # Continuous sleeve with parallel transported profile. Radii may vary along it.
 pts=np.array(path,dtype='f8');n=len(pts)
 diff=np.diff(pts,axis=0);diff/=np.linalg.norm(diff,axis=1)[:,None].clip(1e-8)
 t=np.vstack([diff[0],diff[:-1]+diff[1:],diff[-1]])
 t/=np.linalg.norm(t,axis=1)[:,None].clip(1e-8)
 u=np.empty_like(t)
 u[0]=unit(np.cross(t[0],[0,1,0] if abs(t[0,2])>.97 else [0,0,1]))
 for i in range(1,n):
  s=u[i-1];v=s-np.dot(t[i],s)*t[i]
  if np.linalg.norm(v)<1e-6:v=np.cross(t[i],t[i-1])
  u[i]=unit(v)
 v=np.cross(t,u)
 a=np.linspace(0,TAU,N+1)
 radii=np.broadcast_to(r,(n,))[:,None,None]
 vertex=pts[:,None,:]+radii*(np.cos(a)[None,:,None]*u[:,None,:]+np.sin(a)[None,:,None]*v[:,None,:])
 p.loft(vertex,c,light,mat,True)
 if caps:
  for j in range(N):
   p.tri(pts[0],vertex[0,j+1],vertex[0,j],c,light,mat)
   p.tri(pts[-1],vertex[-1,j],vertex[-1,j+1],c,light,mat)
def rect(p,x,y,a,u,v,z,w,d,h,c,lit=BLANK,m=None):
 p.block(*axis(x,y,a,u,v),z,w,d,h,c,lit,m,a)
def stepflight(p,x,y,z,angle,w,length,rise,steps,c=0xAEAFA9,ledge=True,rail=True,glow=.16):
 # First riser centred at local -y edge, climb along local +y
 pt=lambda u,v,h:(*axis(x,y,angle,u,v),z+h)
 for j in range(steps):
  h=rise*(j+1)/steps;d=length/steps
  pos=d*(j+.5)
  rect(p,x,y,angle,0,pos,z+h*.5-.025,w,d+.001,h+.05,c,BLANK,MARBLE)
  if glow and j%4==3:
   rect(p,x,y,angle,0,d*j-.007,z+h-.049,w-.1,.021,.025,0xD2C6AA,bulb(WHITE,glow),LED)
 if ledge:
  for sign in (-1,1):
   u=sign*(w*.5+.127)
   p.beam(pt(u,0,.09),pt(u,length,rise+.09),.279,.49,0x9C9991,BLANK,STONE)
   p.beam(pt(u,0,.35),pt(u,length,rise+.35),.312,.06,0xD0CCC3,bulb(WHITE,.03),STONE)
 if rail:
  for u in [-w*.5-.08,w*.5+.08]+([0] if w>6 else []):
   for f in np.linspace(0,1,ceil(length/1.62)+1):
    p.pipe(pt(u,length*f,rise*f),pt(u,length*f,rise*f+1.04),.039,0x838C89,N=6,caps=False)
   for h in [.61,1.05]:p.pipe(pt(u,0,h),pt(u,length,h+rise),.043,SILVER,bulb(WHITE,.055),METAL,N=6)
def railpath(p,path,width=.064,h=1.09,tone=0x757B7B,interval=1.76,light=BLANK,glass=False):
 path=np.asarray(path,'f8')
 ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
 s=np.linspace(0,ln[-1],max(2,int(ceil(ln[-1]/interval))+1))
 posts=np.stack([np.interp(s,ln,a) for a in path.T],axis=1)
 for x,y,z in posts:p.block(x,y,z+h*.5,width,width,h,tone,BLANK,METAL)
 if glass:
  p.loft([posts+[0,0,h*.095],posts+[0,0,h*.892]],0x89AEAF,bulb(BLUE,.07),GLASS)
 else:
  for j in [.24,.55,.82]:p.strip(posts+[0,0,h*j],width*.53,width*.54,tone,BLANK,METAL)
 p.strip(posts+[0,0,h],width*1.34,width*1.17,scaled(tone,1.13),light,METAL)
def seat(p,x,y,a,w=2.1,c=0x876950):
 for u in (-.367*w,.367*w):
  rect(p,x,y,a,u,0,.194,.098,.49,.404,0x474847,BLANK,METAL)
 for q in [-.18,-.06,.06,.18]:
  rect(p,x,y,a,0,q,.424,w,.106,.064,c,BLANK,WOOD)
def gridpatch(p,shape,z,c,lum=BLANK,m=STONE,step=8):
 # Terrain-aware overlays. Clip by intersecting grid squares and preserve holes.
 g=sh.set_precision(shape,.0003)
 if g.is_empty:return
 x1,y1,x2,y2=g.bounds
 for y in np.arange(y1,y2,step):
  for x in np.arange(x1,x2,step):
   tile=sh.box(x,y,x+step,y+step)
   if not g.intersects(tile):continue
   clip=tile if g.covers(tile) else tile & g
   for a,t in triangulate(clip):
    p.mesh(np.column_stack([a,np.full(len(a),z)]),t,c,lum,m)
def canopy(p,x,y,z,dx,dy,H,angle=0,cols=10,arch=.62,c=0x7197A0):
 # Barrel-vaulted glass subway roof, zinc ribs and edge fascias
 def at(q,u,v=0):
  return (*axis(x,y,angle,q,u),z+H+arch*(1-(2*q/dx)**2)+v)
 def row(u,v=0):return [at(j,u,v) for j in np.linspace(-dx/2,dx/2,9)]
 for i,b in enumerate(np.linspace(-dy/2,dy/2,cols+1)):
  p.strip(row(b),.083,.072,0xD6D7D0,bulb(WHITE,.17),METAL)
  if i:
   p.loft([row(b-dy/cols,-.024),row(b,-.024)],scaled(c,.94+.06*(i%2)),bulb(BLUE,.165),GLASS,True)
  if i%3==0 or i==cols:
   for u in [-dx*.5+.1,dx*.5-.1]:
    a=at(u,b)
    p.pipe((*a[:2],z-.2),a,.09,0x84918F,N=7,m=METAL)
 for i,q in enumerate(np.linspace(-dx/2,dx/2,9)):
  p.beam(at(q,-dy/2),at(q,dy/2),.074,.087,0xC4C6C5,bulb(WHITE,.053),METAL)
  if i==0 or i==8:p.beam(at(q,-dy/2,-.128),at(q,dy/2,-.128),.153,.226,0x8D928E,bulb(WHITE,.095),METAL)
