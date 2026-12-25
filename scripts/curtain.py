"""Mapped envelopes, modular mullions and independent illuminated bays.
Night light use is deterministic and fictional. Room positions are not recovered."""
from urban import *
import random
PALETTE=[(1.,.558,.246),(.914,.751,.516),(.656,.814,.945),(1.,.641,.351),(.959,.811,.656),(.337,.545,.709)]
def side_line(p,a,b,offset,w,h,shade,z,lit=BLANK,m=METAL):
 x,y=a;dx,dy=b[0]-x,b[1]-y;angle=atan2(dy,dx);length=hypot(dx,dy)
 if length<.001:return
 p.block((x+b[0])/2+offset*sin(angle),(y+b[1])/2-offset*cos(angle),z,length+.005,w,h,shade,lit,m,angle)
def blade(p,a,b,offset,z0,z1,col,lit=BLANK,m=METAL):
 x,y=a;dx,dy=b[0]-x,b[1]-y;length=hypot(dx,dy)
 if length<.003:return
 nx=dy/length;ny=-dx/length
 p.q((x+nx*offset,y+ny*offset,z0),(b[0]+nx*offset,b[1]+ny*offset,z0),(b[0]+nx*offset,b[1]+ny*offset,z1),(x+nx*offset,y+ny*offset,z1),col,lit,m)
def screen(p,start,end,z0,z1,floors,spacing=1.68,glass=0x5E8898,metal=0x708693,slab=0x678293,sill=.567,fin=.079,night=.254,rib=0,light=BLANK,edge=(.043,.064,.088),seed=0,glow=.772,solid=False,step=1,edgewidth=.102,scale=1):
 # straight wall with exterior on the right side viewed along tangent
 x,y=start;xx,yy=end;W=hypot(xx-x,yy-y)
 if W<.005:return
 u=(xx-x)/W;v=(yy-y)/W
 def point(q):return x+u*q,y+v*q
 angle=atan2(v,u);h=(z1-z0)/floors;H=z1-z0
 n=max(1,round(W/spacing));w=W/n
 rng=random.Random(seed+int(555+abs(x*3+y*7)))
 def line(off,t,z,d,c,l=BLANK,m=METAL):
  side_line(p,start,end,off,t,d,c,z,l,m)
 for j in range(floors):
  shade=rng.uniform(.857,1.086)
  z=z0+j*h
  if solid or n<2:
   blade(p,start,end,.026,z,z+h,scaled(glass,shade),light,GLASS)
  else:
   lit=False
   for i in range(n):
    if i%step==0:
     lit=rng.random()<night
     color=bulb(rng.choice(PALETTE),glow*rng.uniform(.214,.989)) if lit else bulb(edge,rng.uniform(.08,.377))
    mid=shade*rng.uniform(.921,1.049)
    a,b=point(i*w),point((i+1)*w)
    if lit and rng.random()>.251:
     r=rng.uniform(.46,.881)
     blade(p,a,b,.026,z,z+h*r,scaled(glass,mid),color,GLASS)
     blade(p,a,b,.026,z+h*r,z+h,scaled(glass,mid*.837),bulb(color,.25),GLASS)
    else:blade(p,a,b,.026,z,z+h,scaled(glass,mid),np.add(light,color),GLASS)
  if sill>0:
   blade(p,start,end,.069,z,z+sill,scaled(slab,.955+.082*rng.random()),edge,METAL)
   line(.086,.065,z+sill,.067,metal,bulb(edge,.832),METAL)
  if fin:line(.103,.148,z+.035,edgewidth,metal,bulb(edge,1.103))
  if h>3.3 and fin:blade(p,start,end,.081,z+h-.694,z+h-.638,scaled(metal,.791),edge,METAL)
  if j and j%11==5 and not solid:
   blade(p,start,end,.162,z+.067,z+.299,scaled(slab,.539),bulb(edge,.883),METAL)
 if fin:
  for q in range(n+1):
   major=bool(rib and q%rib==0)
   d=.113 if major else .077
   depth=.343 if major else .14
   pt=point(q*w)
   p.block(pt[0]+v*d,pt[1]-u*d,z0+H*.5,fin*(2.23 if major else 1.),depth,H,scaled(metal,1.135 if major else 1),edge,METAL,angle)
   if major and fin>.14:
    p.block(pt[0]+v*.297,pt[1]-u*.297,z0+H*.5,fin*.664,.065,H,0xB8CBD0,bulb(edge,2.72),LED,angle)
  line(.119,.197,z1-.043,.102,metal,edge)
def edge_loop(g):
 for piece in sh.get_parts(sh.orient_polygons(g)):
  if piece.geom_type!='Polygon':continue
  for r in [piece.exterior,*piece.interiors]:
   for a,b in zip(r.coords,r.coords[1:]):
    if hypot(a[0]-b[0],a[1]-b[1])>.014:yield a,b
def hvac(p,x,y,z,angle=0,width=3.195,depth=5.64,h=2.22,N=2):
 def cube(a,b,f,w,d,k,col):
  rect(p,x,y,angle,a,b,z+f,w,d,k,col,bulb(WHITE,.012),METAL)
 cube(0,0,h*.504,width-.239,depth-.258,h-.218,0xA3A8A2)
 cube(0,0,.093,width,depth,.175,0x727772)
 cube(0,0,h-.126,width,depth,.135,0xB9BBB2)
 for s in [-1,1]:
  cube(s*(width*.5-.087),0,h*.5,.078,depth-.373,h*.741,0x666C6D)
  for u in np.linspace(.173,.86,7):cube(s*(width*.5-.014),0,h*u,.088,depth-.318,.041,0xABB0AD)
  for v in [-1,1]:cube(s*(width*.5-.11),v*(depth*.5-.115),h*.5,.185,.238,h,0xAAAFAD)
 r=min(depth/N,width)*.394
 for i in range(N):
  xx,yy=axis(x,y,angle,0,-depth/2+depth*(i+.5)/N)
  p.revolve(xx,yy,[(z+h-.066,r+.039),(z+h+.129,r+.039),(z+h+.142,r-.026)],0x394546,BLANK,METAL,N=16)
  band(p,xx,yy,r+.097,z+h+.082,z+h+.161,.101,0x9FA099,BLANK,METAL,n=16)
  for a in angles(6):
   p.beam(xy(xx,yy,r*.092,a,z+h+.179),xy(xx,yy,r*.974,a+.142,z+h+.179),r*.31,.044,0x737C78,m=METAL)
  p.ellipsoid(xx,yy,z+h+.164,r*.215,r*.215,.104,0xB3B4AD,N=8,K=4)
def perimeter(p,g,z,w,h,c,lit=BLANK,m=METAL,offset=0):
 for a,b in edge_loop(g):side_line(p,a,b,offset,w,h,c,z,lit,m)
def canted(p,start,end,z,h,offset,material=0x497080,spacing=2.17):
 # Taper a curtain into the mechanical crown.
 x,y=start;dx,dy=end[0]-x,end[1]-y
 L=hypot(dx,dy)
 if L<.01:return
 def vec(u,t):return (x+dx*u-dy/L*offset*t,y+dy*u+dx/L*offset*t,z+t*h)
 n=round(max(1,L/spacing))
 bands=ceil(h/2.14)
 for j in range(bands):
  t=j/bands;u=(j+1)/bands
  p.q(vec(0,t),vec(1,t),vec(1,u),vec(0,u),scaled(material,.98-.054*(j%2)),(.047,.074,.094),GLASS)
  p.beam(vec(0,u),vec(1,u),.126,.092,0xA4BBBD,(.119,.175,.218),METAL)
 for i in range(n+1):
  p.beam(vec(i/n,0),vec(i/n,1),.119,.157,0x97A6A6,(.08,.1,.12),METAL)
