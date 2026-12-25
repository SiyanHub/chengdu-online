"""Exterior public space studies. No household level information.
All dimensions in metres. Street furniture is estimated, not surveyed.
"""
from placekit import *
from random import Random
from math import radians
steel=0x4d5454
nickel=0xafb5b3
birch=0xca9b71
ribbon=0x36393c
beige=0xe0d7c0
def cycle(p,x,y,a,bike=0,dy=0):
 c=[0x3996c0,0xf8bc23,0x329a98,0xf3bf34,0x398995][bike%5]
 h=p.surface(x,y)+.151+dy
 co,si=cos(a),sin(a)
 pt=lambda u,v,z:(x+u*co-v*si,y+u*si+v*co,h+z)
 def rod(u,v,r,C=steel,n=5):
  p.pipe(pt(*u),pt(*v),r,C,BLANK,METAL,N=n,caps=False)
 def beam(u,v,r,s,C=steel):p.beam(pt(*u),pt(*v),r,s,C,BLANK,METAL)
 # Pneumatic tires, two spoke groups and drive sprocket.
 for u in [-.531,.531]:
  z=.317
  n=19;t=np.linspace(0,2*pi,n+1)
  pp=lambda s,r:(u+r*cos(s),0,z+r*sin(s))
  for j,b in enumerate(t[:-1]):
   rod(pp(b,.296),pp(t[j+1],.296),.026,0x2a292a)
   if j%2==0:rod((u,0,.317),pp(b,.264),.006,0x888780,3)
   if .086<=b<=2.8:rod(pp(b,.347),pp(t[j+1],.347),.023,c)
  rod((u,-.037,.317),(u,.037,.317),.059,steel)
 for s in [-1,1]:
  rod((-.536,s*.049,.319),(-.194,s*.032,.601),.016,c)
  rod((-.536,s*.049,.319),(-.063,s*.032,.289),.019,c)
  rod((.533,s*.053,.32),(.411,s*.035,.694),.024,c)
 rod((-.215,0,.748),(-.065,0,.29),.027,c)
 rod((-.053,0,.299),(.394,0,.631),.043,c)
 rod((-.137,0,.475),(.364,0,.704),.023,c)
 rod((-.286,0,.969),(-.183,0,.671),.017,steel)
 p.block(*pt(-.258,0,.957),.236,.143,.061,0x24292d,a=a)
 rod((.4,0,.619),(.314,0,1.062),.023,nickel)
 rod((.31,-.29,1.067),(.31,.29,1.067),.024,steel)
 rod((-.064,-.037,.287),(-.126,-.159,.01),.013,steel)
 for s in [-1,1]:
  rod((.314,s*.212,1.064),(.204,s*.28,1.083),.022,0x29262b)
  for z in [.778,.92,.949]:rod((.451,s*.161,z),(.693,s*.161,z),.01,ribbon)
  for t in [.455,.557,.681]:
   rod((t,s*.16,.748),(t,s*.16,.954),.01,ribbon)
  rod((.459,s*.131,.759),(.405,s*.035,.67),.012,steel)
 for t in [.454,.681]:
  for z in [.777,.929,.954]:rod((t,.165,z),(t,-.165,z),.01,ribbon)
 p.block(*pt(.57,0,.769),.265,.318,.027,0x383439,a=a)
 p.pipe(pt(-.076,-.035,.309),pt(-.076,.035,.309),.104,0x3d4345,N=9)
def rack(p,x,y,n,rng):
 for k in range(n):
  u=x+(k-.5*(n-1))*.632
  z=p.surface(u,y)+.112
  p.line([(u-.216,y+.013,z),(u-.216,y+.013,z+.452),(u-.164,y+.013,z+.519),(u+.15,y+.013,z+.519),(u+.213,y+.013,z+.454),(u+.213,y+.013,z)],.023,nickel,BLANK,METAL,N=6)
  if rng.random()<.628:cycle(p,u,y+.289,rng.uniform(1.414,1.83),rng.randint(0,4))
def chair(p,x,y,z,angle,c,small=1.):
 def pt(u,v,h):return (x+small*(u*cos(angle)-v*sin(angle)),y+small*(u*sin(angle)+v*cos(angle)),z+h*small)
 for s in [-1,1]:
  for q in [-1,1]:
   p.pipe(pt(s*.234,.243*q,-.022),pt(s*.234,-.19*q,.487),.013,steel,BLANK,METAL,N=5)
  p.pipe(pt(.222*s,.113,.235),pt(s*.235,.26,.891),.013,steel,BLANK,METAL,N=5)
  p.pipe(pt(s*.234,-.117,.378),pt(s*.234,-.119,.612),.014,steel,BLANK,METAL,N=5)
  p.beam(pt(s*.234,-.144,.606),pt(s*.234,.23,.61),.048,.029,c)
 p.q(pt(-.244,.194,.472),pt(-.244,-.219,.418),pt(.244,-.219,.418),pt(.244,.194,.472),c,BLANK,WEAVE)
 for h1,h2 in [(.527,.822),(.814,.867)]:
  q=.166+.105*(h1-.3)
  p.q(pt(-.239,q,h1),pt(.239,q,h1),pt(.239,q+.042*(h2-h1),h2),pt(-.239,q+.042*(h2-h1),h2),c,BLANK,WEAVE)
def terrace(p,x,y,a,c,canopy,side,rng):
 z=p.surface(x,y)+.141
 p.revolve(x,y,[(-.047+z,.204),(z,.233),(z+.056,.221),(z+.08,.054),(z+.659,.047),(z+.671,.183),(z+.694,.436),(z+.731,.436),(z+.742,.422)],0x71533a,BLANK,WOOD,N=13)
 for i in range(3):
  q=a+2*pi*i/3
  u=x+.718*cos(q);v=y+.718*sin(q)
  chair(p,u,v,p.surface(u,v)+.145,q-pi/2,c)
  if rng.random()>.57:
   dx=x+.239*cos(q);dy=y+.239*sin(q)
   p.revolve(dx,dy,[(z+.741,.035),(z+.897,.049),(z+.899,.053),(z+.921,.053),(z+.925,.022)],0xe3d9c0,BLANK,CERAMIC,N=6)
 if not canopy:return
 R=1.372
 p.pipe((x,y,z+.741),(x,y,z+2.785),.03,ribbon,N=7)
 n=8
 def pt(i,q,h):
  a=i*2*pi/n+.392699
  return x+R*cos(a)*q,y+R*sin(a)*q,z+h
 for i in range(n):
  mid=i+.5;col=scaled(canopy,1.037 if i%2 else .91)
  for k in [i,mid]:
   p.tri((x,y,z+2.921),pt(k,1,2.356 if k==i else 2.31),pt(k+.5,1,2.356 if k==mid else 2.31),col,BLANK,WEAVE)
   p.q(pt(k,1,2.367 if k==i else 2.322),pt(k+.5,1,2.36 if k==mid else 2.32),pt(k+.5,1,2.222 if k==mid else 2.14),pt(k,1,2.22 if k==i else 2.141),col,BLANK,WEAVE)
  p.pipe(pt(i,.2,2.759),pt(i,.994,2.36),.016,steel,N=4,caps=False)
  p.pipe((x,y,z+2.217),pt(i,.46,2.607),.009,steel,N=4,caps=False)
 p.revolve(x,y,[(z+2.887,.122),(z+2.923,.116),(z+2.995,.04)],steel,N=8)
def bench(p,x,y,s=1):
 z=p.surface(x,y)+.143
 for u in [x-.846,x+.846]:
  p.block(u,y,z+.174,.139,.442,.47,ribbon,m=METAL)
  p.beam((u,y-.226*s,z+.116),(u,y-.337*s,z+.821),.081,.072,ribbon,m=METAL)
 for j in range(5):
  p.block(x,y+.103*(j-2),z+.435,2.03,.097,.069,birch,m=WOOD)
 for j in range(3):
  p.block(x,y-(.277+.018*j)*s,z+.578+.108*j,2.043,.067,.089,birch,m=WOOD)
def counter(p,x,y,s):
 z0=p.surface(x,y)+.138
 for u in [x-1.795,x,x+1.795]:
  z=p.surface(u,y)+.108
  p.block(u,y,(z+z0+1.013)*.5,.085,.109,z0+1.091-z,steel,m=METAL)
 p.block(x,y,z0+1.075,4.02,.463,.086,0x98938a,m=METAL)
 p.block(x,y-.151*s,z0+1.022,3.887,.042,.026,0xffeace,(.67,.384,.144),LED)
 for j in range(6):
  u=x+(j-2.5)*.641;v=y+.469*s
  z=p.surface(u,v)+.113
  p.revolve(u,v,[(z-.028,.143),(z+.054,.145),(z+.098,.051),(z+.664,.053),(z+.676,.169),(z+.726,.171),(z+.737,.144)],0x434a4a,BLANK,METAL,N=9)
  p.revolve(u,v,[(z+.707,.184),(z+.745,.184)],0x987358,BLANK,WOOD,N=9)
