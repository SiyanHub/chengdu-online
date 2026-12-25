"""Main arch over the water park, junction vault, equipment terraces.
Widths use a 194 m peak span and 155 m edge spans over 443.4 m. The
secondary glazing layout and plant are inferred from photographs.
"""
from globe import *
from math import asin
TR=[20.75,46.68,72.381,74.604,103.92,131.19,161.701,191.7,221.7]
TRUSSES=[-x for x in TR[::-1]]+TR
NAVE=(72,155.,194.)
def arc(L,h,s):
 r=(L*L+h*h)/(2*h)
 theta=asin(L/r)*s
 return r*sin(theta),r*(cos(theta)-1.)
def vault(x,s):
 f=easing((abs(x)-5.2)/216.5)
 w=97-19.5*f
 h=99.9-12.31*f
 y,z=arc(w,h-51.4,s)
 return x,y-.983,z+h
def passage(y,s):
 u=trim((y+185)/94.5)
 w=35.905-.89*u
 x,z=arc(w,16.1,s)
 return -8.05+.449*u+x,y,z+73.6
def roof(p,loc,tr,main=True):
 # The T junction is concealed by the main barrel. A fine secondary grid is in
 # the material, the main seam bars and external walkways have real sections.
 count=44 if main else 20
 grid=np.linspace(-1.,1.,count+1)
 rng=random.Random(19892)
 for i,(a,b)in enumerate(zip(tr,tr[1:])):
  n=1 if b-a<4.1 else (5 if main else 3)
  u=np.linspace(a,b,n+1)
  for j,(x,X) in enumerate(zip(u,u[1:])):
   for k,(s,S) in enumerate(zip(grid,grid[1:])):
    c=scaled((0x4C6370 if i not in(5,11) else 0x5B6975) if main else 0x587682,rng.uniform(.967,1.042))
    q=[loc(x,s),loc(X,s),loc(X,S),loc(x,S)]
    p.q(*(q if main else q[::-1]),c,bulb((.313,.528,.71),.147 if main else .243),VAULT)
    if not j:
     wide=.283 if main else .201
     for off in [-.51,.51] if main else [0.]:
      v=.274 if main else .217
      p.beam(np.add(loc(x+off,s),(0,0,.078)),np.add(loc(x+off,S),(0,0,.078)),wide,v,0xACB6BB,bulb(ICE,.23),METAL)
     if main and k%2==0:p.beam(loc(x-.51,s),loc(x+.51,s),.099,.22,MIST,bulb(ICE,.113),METAL)
   for k in (0,count//4,count//2,3*count//4,count):
    a1,b1=loc(x,grid[k]),loc(X,grid[k])
    p.beam(a1,b1,.315,.341,0xA7B6B9,bulb(ICE,.293),METAL)
   # The strip around the spring line and the outer clerestory.
   for side in (1,-1):
    A=loc(x,side);B=loc(X,side)
    lo=23.41 if main else 14.317
    p.q((*A[:2],lo),(*B[:2],lo),B,A,0x445661,bulb(AMBER,.14),GLASS)
    p.beam(A,B,.492,.391,FROST,bulb(ICE,.133),METAL)
    p.beam(A,(*A[:2],lo),.393,.347,COVER,bulb(ICE,.082),METAL)
    for k in range(3):p.beam((*A[:2],A[2]-k*4.882),(*B[:2],B[2]-k*4.882),.15,.235,MIST,m=METAL)
   if main:
    for k in (-.026,.026):
     A=loc(x,k);B=loc(X,k)
     p.beam(A,B,.466,.414,0xB1B8B4,bulb(ICE,.18),METAL)
    for tx in [x,.5*(x+X)]:p.beam(loc(tx,-.026),loc(tx,.026),.223,.203,COVER,bulb(ICE,.116),METAL)
 # Terminations behind wall. Do not add unsupported overhangs on the inner court.
 for t in [tr[0],tr[-1]]:
  for s,S in zip(grid,grid[1:]):
   a,b=loc(t,s),loc(t,S)
   p.q((*a[:2],18.32),(*b[:2],18.32),b,a,0x425C66,bulb(AMBER,.127),GLASS)
   p.beam(a,b,.381,.421,COVER,bulb(ICE,.088),METAL)
def plant(p,x,y,level,amount):
 # Grilled fan housings and protective upstands on the west plant room.
 w=3.274*amount
 p.block(x,y,level+.45,w,9,.91,0x979993,m=METAL)
 for j in range(amount):
  a=x+(j-.5*(amount-1))*3.274
  p.block(a,y,level+1.98,3.179,8.85,2.27,0xC3C3B9,m=METAL)
  for i in range(3):
   b=y+2.881*(i-1)
   p.revolve(a,b,[(level+3.105,1.318),(level+3.419,1.302),(level+3.472,1.113)],0x494F53,bulb(ICE,.038),METAL,N=12)
   for k in range(3):
    p.block(a,b,level+3.488,2.098,.23,.116,0x78817F,m=METAL,a=pi*k/3+.3)
   p.block(a,b,level+3.523,.562,.562,.159,0xA5A5A1,m=METAL)
def equipment(p):
 p.section('内庭 · 北南机房与屋面附属设施')
 p.block(0,Y,9.651,428.,350.,26.,0x96988E,m=STONE)
 # Inner flat terraces, with the setbacks that appear in the map layers.
 for id,h in [('w795476485',26.24),('w795476487',26.24),('w1297695452',38.377),('w1297695453',42.826),('w1297695454',42.826),('w1297695455',39.88)]:
  g=p.g(id)
  p.extrude(g,21.83,h,0xA4A49C,bulb(WHITE,.037),STONE)
  perimeter(p,g,h+.378,.277,.93,0xBFC0B8,bulb(WHITE,.293),METAL)
  for a,b in edge_loop(g):
   if hypot(*np.subtract(a,b))<7:continue
   for z in np.arange(25.,h-1,.983*4):
    blade(p,a,b,.048,z,z+2.58,0x35414B,bulb(WHITE,.106),GLASS)
 for x in np.arange(-201,201,40.42):plant(p,x+15.,146.,39.897,9)
 for x in (-178,-132,-80,-36,3,51,94,146,180):
  for y in (118.5,):
   p.block(x,y,30.55,31.,12.662,16.64,0x888882,m=STONE)
   for i in [-1,1]:
    hvac(p,x+6.71*i,y,38.885,pi/2,width=4.862,depth=8.834,h=2.219,N=2)
 for s in (-1,1):
  for i in range(6):
   x=(57+i*26.518)*s
   y=99.44-.107*abs(x)
   z=55.94
   p.block(x,y,41.71,25.,13.095,28.12,0x878780,m=STONE)
   for j in (-1,0,1):
    p.block(x+j*7.887,y+1.,z+.063,7.324,8.,.992,0xA8A59E,m=METAL)
    for k in range(8):p.block(x+j*7.887,y+(k-3.5)*.924+1,z+.689,6.911,.477,.343,0x636864,m=METAL)
   x=(63.+i*25.38)*s
   y=-98.41+.086*abs(x)
   p.block(x,y,46.611,25.2,7.184,9.926,MIST,m=STONE)
   p.block(x,y,51.638,25.2,4.162,.575,0xA7A795,m=METAL)
   for j in range(11):p.block(x+2.031*(j-5),y,52.147,1.672,3.723,.753,0x717675,m=METAL)
 # Courtyard levels and longitudinal skylights. The stair cores and exact
 # HVAC configuration are estimates and are excluded from reported heights.
 for s in [-1,1]:
  p.block(124*s,-155.2,25.25,168,60.8,7.79,0x9B9C94,m=STONE)
  for i in range(2):
   x=s*(116.+i*59.)
   y=-150.89
   p.block(x,y,30.731,33.4,22.8,3.335,0x949A94,m=METAL)
   for j in (-1,0,1):hvac(p,x+9.121*j,y+4.182,32.4,0,width=4.812,depth=10.915,h=2.16,N=3)
   for k in range(8):p.block(x+(k-3.5)*3.46,y-6.999,32.85,3.15,5.85,.93,0x4E5D62,m=GLASS)
 for v in (-1,1):
  x=-63.8 if v<0 else 53.
  p.block(x,-148.368,29.33,34.22,57.93,1.019,0xC7C8C1,m=STONE)
  p.block(x,-146.389,30.13,30.61,49.22,.821,0x578B9D,bulb(ICE,.265),VAULT)
  for i in range(9):p.block(x+(i-4)*3.571,-146.2,30.671,.196,48.912,.287,FROST,m=METAL)
def bowl(p):
 equipment(p)
 p.section('中央游艺区 · 三段弧面玻璃穹顶与 18 道主拱')
 roof(p,vault,TRUSSES)
 p.section('东侧连廊 · 横向拱顶')
 roof(p,passage,np.linspace(-188.,-66.,12),False)
