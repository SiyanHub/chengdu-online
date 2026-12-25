"""Independent placement of the four protruding boxes above Hongxing Road.
Fitted dimensions rounded and corrected for the seams at the underlying wall.
"""
from ifs_green import *
from math import radians
# Convert from the outside of the aluminium cap to the body behind it.
# Each end of the cap has a .259/.212 m overhang and sits .092 m above h.
OPTIONS=[(-107.59,-.2,18.68,18.476,8.678,'GAP'),(-70.91,-1.87,24.352,19.266,10.038,'小米'),(-23.63,-.61,24.392,17.426,10.908,'优衣库'),(21.31,1.47,23.592,17.386,12.648,'国际金融中心')]
def boxes(p,build):
 for j,(x,y,w,d,h,title) in enumerate(OPTIONS):
  t=radians(19.36)if j==3 else 0.
  z=21.957 if j==3 else 27.94
  i=len(p.v)
  build(p,x,w,z,Z+h-z-.69,title,y-d*.5,d,j==3)
  p.block(x,y+d*.5-.041,Z+h*.5,w-.052,.292,h-.51,0xb5c9c8,bulb(ICE,.298),OPAQUE)
  # Fit the rear walls to the storefronts beside the roof garden.
  for u in np.arange(.52,w-.22,1.53):p.block(x-w*.5+u,y+d*.5+.127,Z+(h-.51)*.5,.084,.101,h-.45,0x9baea9,bulb(ICE,.182),METAL)
  for h1 in np.linspace(.321,h-.361,6):
   p.block(x,y+d*.5+.149,Z+h1,w,.096,.076,0x869b9d,BLANK,METAL)
  p.block(x,y+d*.5+.168,Z+.231,w,.146,.46,0x7b8181,BLANK,MARBLE)
  # Narrow fins and opaque band across the roofline.
  for s in (-1,1):
   for Y in np.linspace(y-d*.5+.36,y+d*.5-.35,12):
    p.block(x+s*(w/2+.151),Y,Z+.493*h,.109,.059,h,0x97aaac,bulb(WHITE,.136),METAL)
  if t:
   rot=np.asarray([[cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1]])
   p.v[i:]=list((np.asarray(p.v[i:])-[x,y,0])@rot+[x,y,0])
def sky(p,x,y,w,d,angle,h,z=Z,tint=0x95bcbd,glass=True):
 # Light, shallow skylight with individual curved sheets and a white frame.
 N=max(3,round(w/1.759))
 M=max(2,round(d/1.859))
 def loc(u,v,dz=0):return (*axis(x,y,angle,u,v),z+h+dz+.407*(1-(v/(.5*d))**2))
 for s in range(N):
  for q in range(M):
   a,b=w*(s/N-.5),d*(q/M-.5)
   p.q(loc(a,b),loc(a+w/N,b),loc(a+w/N,b+d/M),loc(a,b+d/M),scaled(tint,1.+.031*((s+q)%4-1.7)),bulb(ICE,.234+.046*((s+q)%4)),OPAQUE if glass else STONE)
 for q in range(M+1):
  b=d*(q/M-.5)
  p.beam(loc(-w*.5,b,.017),loc(w*.5,b,.017),.071 if q%3 else .136,.103,0xb5c4c2,bulb(WHITE,.253),METAL)
 for s in range(N+1):
  a=w*(s/N-.5)
  p.strip([loc(a,v,.032)for v in np.linspace(-d*.5,d*.5,M+1)],.133 if s%3==0 else .074,.071,0xbdccca,bulb(WHITE,.217),METAL)
 for j in [-1,1]:
  p.beam(loc(-w*.5,j*d*.5,-.173),loc(w*.5,j*d*.5,-.173),.205,.482,0xd7d9d0,bulb(WHITE,.165),METAL)
  p.beam(loc(-w*.5,j*d*.5,-.403),loc(w*.5,j*d*.5,-.403),.151,.059,0xfdf4d5,bulb(WHITE,1.142),LED)
  pts=[loc(j*w*.5,v)for v in np.linspace(-d*.5,d*.5,M+1)]
  p.strip(pts,.16,.16,0xd5dbd6,bulb(WHITE,.274),METAL)
  pts2=[(a,b,z+h-.36)for a,b,_ in pts]
  p.loft([pts,pts2],0xaec8c6,bulb(ICE,.124),METAL)
def shop(p,x,y,w,d,a,h,lantern=True,roof=0xb5c7c5,step=3,base=Z):
 points=[axis(x,y,a,u*w*.5,v*d*.5) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for j,(u,v) in enumerate(zip(points,points[1:]+points[:1])):
  screen(p,u,v,base,base+h-.131,1,1.449,0x395660,0x889498,0x788d93,.38,.087,.513,len(points)+j,glow=.533,step=step,seed=int(abs(x*12+y*37)+j*976))
 if lantern:sky(p,x,y,w+.954,d+.842,a,h,base,roof)
 else:
  p.block(x,y,base+h-.214,w+.321,d+.377,.471,roof,bulb(WHITE,.105),MARBLE,a)
  for u,v in zip(points,points[1:]+points[:1]):
   p.beam((*u,base+h+.099),(*v,base+h+.099),.176,.298,0xe2ded6,bulb(WHITE,.179),MARBLE)
def gate(p,x,y,a,w=4.78,d=2.739,h=3.641):
 # A transparent entrance vestibule facing local -Y. Doors, side lights,
 # overhead lettering band, handles and a surrounding brass reveal.
 def at(u,v,z):return (*axis(x,y,a,u,v),Z+z)
 for s in [-1,1]:
  p.block(*at(s*(w-.166)*.5,.5*d,h*.5),.213,d,h,0x5a6a69,bulb(WHITE,.197),GLASS,a)
  p.block(*at(s*(w-.167)*.5,-.044,h*.5),.129,.162,h,0x8e7e63,bulb(AMBER,.268),METAL,a)
  p.block(*at(s*w*.241,0,1.462),w*.453,.121,2.891,0x577c82,bulb(WHITE,.207),GLASS,a)
  p.block(*at(s*.118,-.148,1.206),.044,.061,1.111,0xffda8c,bulb(AMBER,.442),METAL,a)
  p.block(*at(s*(w*.446+.38),-.323,.347),.532,.548,.694,0x4e514c,BLANK,STONE,a)
  for j in range(4):
   p.ellipsoid(*at(s*(w*.446+.38+.14*cos(j*1.571)),-.323+.134*sin(j*1.57),.871),.246,.231,.288,0x587039,BLANK,FOLIAGE,N=6,K=4)
 p.block(*at(0,0,h-.336),w,.146,.647,0x3f4e4d,bulb(SNOW,.209),METAL,a)
 p.block(*at(0,d*.414,h),w+.424,d+.893,.129,0xb18e65,bulb(WHITE,.339),METAL,a)
 p.block(*at(0,-.664,h-.073),w+.421,.108,.076,0xfbd59b,bulb(WHITE,1.773),LED,a)
 p.luminaire(*at(0,-.75,h-.148),6.6,.796)
def transit(p,x,y,a=0.):
 # Glass lanterns along the main roof route.
 p.block(x,y,Z+2.536,3.913,3.873,5.058,0x416871,bulb(ICE,.376),GLASS,a)
 for t in range(4):
  q=a+t*pi/2
  for u in [-2.045,-1.791,0,1.791,2.045]:
   rect(p,x,y,q,u,-2.061,Z+2.61,.084,.135,5.314,0xcecfc5,bulb(WHITE,.381),METAL)
  for h in [.191,2.738,4.976,5.201]:
   rect(p,x,y,q,0,-2.045,Z+h,4.269,.132,.129,0xdad8c3,bulb(WHITE,.441),METAL)
  rect(p,x,y,q,0,-2.116,Z+4.982,4.087,.084,.078,0xffe5ba,bulb(WHITE,1.31),LED)
 p.block(x,y,Z+5.32,4.412,4.461,.217,0xAECBC7,bulb(WHITE,.317),OPAQUE,a)
 p.luminaire(x,y,Z+5.17,7.963,.845)
def link(p,a,b,width,h,div=2):
 x,y=(a[0]+b[0])*.5,(a[1]+b[1])*.5
 d=atan2(b[1]-a[1],b[0]-a[0]);l=hypot(a[0]-b[0],a[1]-b[1])
 sky(p,x,y,l,width,d,h,tint=0xd1d8cf)
 for j in range(1,max(2,round(l/6.772))):
  for s in [-1,1]:
   u,v=axis(x,y,d,l*(j/max(2,round(l/6.772))-.5),s*(width/2-.461))
   p.pipe((u,v,Z),(u,v,Z+h),.103,0xb3bfb9,bulb(WHITE,.127),METAL,N=8)
def east(p):
 p.section('光廊 · 平顶采光厅和两处玻璃门斗',GLASS)
 shop(p,-54.906,15.09,43.88,15.37,-.009,5.674,roof=0x98b6bb)
 # Recessed curtain wall between the great glass boxes and skyline.
 shop(p,-52.57,4.616,37.13,7.324,0,5.114,False,0x6f8082)
 gate(p,-48.265,25.168,pi,5.78,2.44)
 gate(p,-72.06,25.149,pi,4.253,2.31)
 link(p,(-36.677,17.833),(3.147,14.153),6.678,4.97)
 transit(p,1.34,38.667,.724)
 link(p,(2.209,41.626),(8.97,61.428),4.113,4.926)
 transit(p,-108.885,39.05,.004)
 link(p,(-109.019,40.089),(-118.365,48.474),3.827,4.973)
 link(p,(-117.43,9.211),(-112.163,28.37),4.184,5.287)
 link(p,(23.47,12.179),(28.452,29.17),3.619,5.171)
 # Circular paving inlay at the bend in the main walk.
 for k in range(4):
  r=7.477+k*.658
  disk=Point(-8.197,54.81).buffer(r,quad_segs=28)
  ink=(disk-disk.buffer(-.211,quad_segs=28))
  p.extrude(ink,Z+.011,Z+.018,0xcdc8ba,bulb(WHITE,.141),MARBLE)


def cap(p,x,y,z,w,d,name,level):
 # Panel backs, shadow joint between the cap and the raised hatch.
 u=w-4.314;v=d-4.126
 p.block(x,y,z+.023,w-2.308,d-2.233,.102,0x3a3c37,bulb(WHITE,.044),MARBLE)
 p.block(x,y,z+.086,u,v,.15,0x888982,bulb(WHITE,.078),MARBLE)
 i=round(u/1.784);j=round(v/1.767)
 rng=Random(round(41*w))
 for a in range(i):
  for b in range(j):
   p.block(x+((a+.5)/i-.5)*u,y+((b+.5)/j-.5)*v,z+.184,u/i-.052,v/j-.043,.052,scaled(0xc2c4c1,rng.uniform(.942,1.043)),bulb(WHITE,.084),MARBLE)
 for s in [-1,1]:
  # Rolled edge and drainage slots.
  for l,b,a in [(w,d,0),(d,w,pi*.5)]:
   rect(p,x,y,a,0,s*(b*.5-.077),z+.069,l,.171,.211,0xb5bfbd,bulb(WHITE,.093),METAL)
   rect(p,x,y,a,0,s*(b*.5-.92),z+.043,l-1.741,.097,.152,0x8b8f89,BLANK,METAL)
   count=round((l-2.295)/3.131)
   for i in range(count):rect(p,x,y,a,(l-2.31)*((i+.5)/count-.5),s*(b*.5-1.695),z+.082,.053,.932,.06,0x909495,BLANK,METAL)
 if level or name=='GAP':
  a=x-w*.216 if level else x
  b=y+d*.249 if level else y
  A,B=(w*.194,d*.201) if level else (w*.092,d*.439)
  p.block(a,b,z+.25,A,B,.21,0x353836,BLANK,METAL)
  for i in range(12):
   p.block(a,b+B*((i+.5)/12-.5),z+.37,A-.17,.079,.092,0x616660,BLANK,METAL)
  for s in [-1,1]:p.block(a+s*A*.488,b,z+.359,.109,B+.08,.14,0xb2bcbb,BLANK,METAL)
