"""Interactive street-side garden tea pavilion in the south-east margin.

A fictional open shelter and ornamental basin. It does not assert a current
business, a surveyed swimming pool, or access to nearby apartments.
"""
from resblock_fhomes import *
from resblock_street import furnish

TEA_POINT=world_f(190.3,-69.422)
SAFFRON=0xe2b365
COBALT=0x315965
RUBY=0x9b4232
MOSS=0x486548

def tile_course(f,u,v,w,d,h=.084,color=0xc4b99f,material=55):
 def pos(a,b):return f.xyz(a,b,f.foot(a,b)+h)
 p=f.p
 p.q(pos(u-w/2,v-d/2),pos(u+w/2,v-d/2),pos(u+w/2,v+d/2),pos(u-w/2,v+d/2),color,BLANK,material)
def mosaic(f):
 # Grade-following stone apron, woven border and ceramic compass medallion.
 for i in range(20):
  for k in range(14):
   u=(i-9.5)*.971;v=k*.966-2.296
   tone=(0xd0c2ab,0xd3c2a7,0xcabda7,0xc7b89e)[(i*7+k*13+i*k)%4]
   if i in (1,18)or k in (1,12):tone=0xa96044
   if i in (2,17)or k in (2,11):tone=0xa79373
   tile_course(f,u,v,.961,.955,.093,tone,STONE)
 for x in (-6.411,6.411):
  for j in range(24):
   tile_course(f,x,3.972+(j-11.5)*.447,.222,.441,.118,(CANAL,0xe8d8b4)[j%2],CERAMIC)
 def q(a,r):
  x=r*cos(a);y=7.782+r*sin(a)
  return f.xyz(x,y,f.foot(x,y)+.132)
 for i in range(24):
  a,b=i*pi/12,(i+1)*pi/12
  c=(COBALT,SAFFRON,0xf4e2b9)[i%3]
  f.p.tri(q(a,0),q(a,.783),q(b,.783),c,BLANK,CERAMIC)
  for inside,outside,col in ((.783,.927,CREAM),(.927,1.048,CANAL),(1.048,1.648,(RUBY,CREAM)[i%2]),(1.648,1.791,COBALT)):
   f.p.q(q(a,inside),q(b,inside),q(b,outside),q(a,outside),col,BLANK,CERAMIC)
 # Small public connection to the street path, south of the tea pavilion.
 for j in range(25):
  v=10.733+(j+.5)*1.03
  tile_course(f,0,v,3.47,1.027,.073,0xb3a38b,55)
  for s in (-1.,1.):tile_course(f,s*1.695,v,.117,1.027,.102,0x83624b,STONE)
def flowerpot(f,u,v,r=.43):
 p=f.p;x,y=f.xy(u,v);z=f.foot(u,v)+.057
 p.revolve(x,y,[(z,r*.622),(z+.067,r*.681),(z+.119,r*.694),(z+.487,r*.908),
    (z+.512,r*.884),(z+.572,r),(z+.624,r)],0xa84e35,m=CERAMIC,N=16)
 p.revolve(x,y,[(z+.556,r+.009),(z+.594,r+.009)],DUNE,m=CERAMIC,N=16,caps=False)
 p.revolve(x,y,[(z+.297,r*.819),(z+.324,r*.822)],0xd3a966,m=CERAMIC,N=16,caps=False)
 p.revolve(x,y,[(z+.618,r*.9),(z+.628,r*.896)],DARKWOOD,m=STONE,N=16)
 for i in range(26):
  a=i*2.39996323
  h=(.796,1.097,.764,.901)[i%4]
  s=(.996,.772,1.225,1.099)[i%4]
  col=(0x608347,0x416836,0x6b873a,0x537635,0x789549)[i%5]
  def tip(k,ds,d):
   return (*f.xy(u+r*(k*cos(a)-ds*sin(a)),v+r*(k*sin(a)+ds*cos(a))),z+d)
  base=tip(.092,0,.621)
  ridge=tip(s*.72,0,h+.057)
  end=tip(s,0,h-.143)
  for j in (-1.,1.):
   side=tip(s*.62,.246*j,h-.041)
   p.q(base,side,end,ridge,col if j>0 else scaled(col,.862),BLANK,FOLIAGE)
 for i in range(8):
  a=i*pi*.25;d=.733 if i%2 else .388
  h=z+(.989 if i%2 else 1.132)+.073*sin(i*5.1)
  pt=f.xyz(u+d*r*cos(a),v+d*r*sin(a),h)
  p.pipe((x,y,z+.612),pt,.011,MOSS,m=FOLIAGE,N=4,caps=False)
  c=(0xdb593e,0xdd9d45,0xf7bc75,0xbf473b)[i%4]
  for k in range(6):
   q=a+k*pi/3
   def petal(y,v,dh):
    return (pt[0]+y*cos(q)+v*sin(q),pt[1]+y*sin(q)-v*cos(q),h+dh)
   p.q(pt,petal(.072,-.044,.017),petal(.115,0,.048),petal(.072,.044,.017),c,BLANK,FOLIAGE)
  p.ellipsoid(*pt[:2],h+.027,.031,.032,.034,SAFFRON,m=FOLIAGE,N=5,K=3)
def colonnade(f,z):
 p=f.p
 for v in (.021,3.984):
  for x in (-5.55,-1.85,1.85,5.55):
   f.box(x,v,z+1.59,.554,.563,3.917,0x9b6546,21)
   f.box(x,v,z+.192,.744,.731,.743,0xb09171,STONE)
   f.box(x,v,z+.619,.647,.641,.173,SILL,STONE)
   f.box(x,v,z+2.368,.704,.703,.201,SILL,STONE)
   f.box(x,v,z+3.363,.676,.682,.479,0x9d5738,21)
   if v>1:
    rough_stone(f,x,v+.291,z+1.492,.542,1.568,8,1)
    lantern(f,x,v+.574,z+1.793)
  for u in (-3.7,0,3.7):
   arch(f,u,v+.326,z+2.353,1.575,.909,.196,.609,13)
   arch(Face(p,f.b,f.a),-u,-v+.309,z+2.353,1.575,.909,.202,.631,13)
   # Brick spandrel between the round opening and the edge beam.
   for i in range(12):
    a,b=i*pi/12,(i+1)*pi/12
    for t in (-.261,.263):
     def base(a):return f.xyz(u+1.673*cos(a),v+t,z+2.351+1.018*sin(a))
     l,r=base(a),base(b)
     p.q(l,r,(*r[:2],z+3.607),(*l[:2],z+3.607),0x9c5039,BLANK,21)
  f.box(0,v,z+3.524,11.852,.742,.288,SILL,STONE)
  f.box(0,v,z+3.697,12.147,.821,.164,BRONZE,WOOD)
 for u in (-5.55,-1.85,1.85,5.55):
  f.box(u,1.984,z+3.485,.362,4.459,.269,DARKWOOD,WOOD)
  f.box(u,1.984,z+3.348,.131,3.582,.05,CREAM,LED,bulb(TEA,.574))
 for i in range(22):
  x=(i-10.5)*.532
  f.box(x,1.988,z+3.641,.204,5.129,.198,0x83523a,WOOD)
 clay_roof(f.span(0,12.652,1.961),12.677,5.59,z+3.938,z+5.309)
 for u in (-3.7,0,3.7):
  p.luminaire(*f.xy(u,2.014),z+3.141,5.083,.786,0)
  p.revolve(*f.xy(u,2.105),[(z+3.235,.105),(z+3.368,.263),(z+3.564,.304)],BRONZE,m=METAL,N=8)
  p.revolve(*f.xy(u,2.105),[(z+3.16,.097),(z+3.248,.123)],0xf9d49a,bulb(TEA,1.665),LED,N=8)
 for x in (-1.234,1.234):
  f.box(x,4.583,z+3.497,.083,.711,.163,BRONZE,METAL)
  f.box(x,4.581,z+3.764,.083,.711,.089,BRONZE,METAL)
 f.box(0,4.91,z+3.596,3.277,.248,.819,CANAL,WOOD)
 for h in (3.262,3.926):
  f.box(0,5.046,z+h,3.121,.036,.044,SAFFRON,METAL)
 f.print('红瓦茶廊',0,5.066,z+3.581,2.248,.437,CREAM,bulb(WARM,1.04),654,.017,'serif')
 for x in (-1.85,1.85):medallion(f,x,4.416,z+3.095,.328)
def tea_counter(f,z):
 p=f.p
 # Kiln-glazed tea tins, a small display board and two shelves.
 f.box(0,.003,z+1.245,3.152,.316,2.804,BRONZE,WOOD)
 f.box(0,1.041,z+.496,3.184,.796,1.096,CANAL,WOOD)
 f.box(0,1.071,z+1.045,3.312,.967,.108,0xdebd87,WOOD)
 for j in range(13):
  x=(j-6)*.233
  f.box(x,1.448,z+.531,.036,.061,.893,BRASS,METAL)
 for n in range(3):
  f.box(0,.309,z+1.193+n*.352,2.817,.479,.064,0xa77c4d,WOOD)
  for i in range(9):
   x=(i-4)*.29
   h=z+1.227+n*.352
   col=(CANAL,0xd6a55f,CLAY,0xedc593)[(n*9+i*7)%4]
   p.revolve(*f.xy(x,.307),[(h,.081),(h+.048,.107),(h+.194,.107),(h+.222,.086)],col,m=CERAMIC,N=8)
   p.revolve(*f.xy(x,.307),[(h+.221,.091),(h+.247,.094)],BRASS,m=METAL,N=8)
 f.box(0,.265,z+2.434,2.912,.322,.489,0x683d2d,WOOD)
 f.print('盖 碗 茶',0,.439,z+2.428,1.482,.299,CREAM,bulb(WARM,.732),666,.016,'serif')
 for side in (-1,1):
  u=side*1.109;x,y=f.xy(u,1.197)
  p.revolve(x,y,[(z+1.096,.099),(z+1.198,.168),(z+1.325,.169),(z+1.411,.095)],0x90604b,m=CERAMIC,N=14)
  p.revolve(x,y,[(z+1.411,.111),(z+1.451,.121),(z+1.491,.036),(z+1.536,.049)],0x73452f,m=CERAMIC,N=12)
def bowl(f,u,v):
 # Small game fountain. Proportions deliberately differ from any survey.
 p=f.p;x,y=f.xy(u,v);z=f.foot(u,v)
 p.revolve(x,y,[(z-.173,1.917),(z+.376,1.898),(z+.466,1.969),(z+.514,1.954)],0x9f6c4f,m=STONE,N=32)
 p.revolve(x,y,[(z+.446,1.835),(z+.529,1.809)],0x375e63,m=WATER,N=32)
 p.revolve(x,y,[(z+.512,1.919),(z+.567,1.928)],0xf0c89d,m=STONE,N=32,caps=False)
 for i in range(32):
  a=i*pi/16;b=(i+1)*pi/16
  def edge(a,r):return (x+r*cos(a),y+r*sin(a),z+.572)
  p.q(edge(a,1.763),edge(a,1.928),edge(b,1.928),edge(b,1.763),CANAL if i%2 else DUNE,BLANK,CERAMIC)
 p.luminaire(x,y,z+1.61,4.369,.668,0)
 p.revolve(x,y,[(z+.521,.388),(z+.802,.293),(z+1.009,.639),(z+1.086,.666)],0xb89572,m=STONE,N=20)
 p.revolve(x,y,[(z+1.079,.617),(z+1.091,.611)],0x3e6268,m=WATER,N=24)
 p.revolve(x,y,[(z+1.091,.18),(z+1.189,.169),(z+1.351,.061)],BRASS,m=COPPER,N=12)
 for i in range(8):
  a=i*pi/4
  pts=[(x+(.593+.36*t)*cos(a),y+(.593+.36*t)*sin(a),z+1.089+.228*t-.794*t*t)
       for t in np.linspace(0.,1.,8)]
  p.line(pts,.014,0x9dcac9,m=WATER,N=5)
  for k in range(2):
   cx,cy,h=pts[-1]
   ring=[(cx+.142*(k+1)*cos(t),cy+.142*(k+1)*sin(t),z+.536)
     for t in np.linspace(0.,2*pi,13)]
   p.line(ring,.007,0x87a8a6,m=WATER,N=3)
def street_tea(p):
 f=Face.axis(p,*p.local(*TEA_POINT),11.1,ANGLE_F)
 spot=bounds_f(f,-8.871,8.871,-1.3,10.611)
 assert LOT.contains(spot) and spot.distance(STATIC)>4.9 and spot.distance(TREES)>3.7 and spot.distance(WALKS)>2.9
 p.section('街边茶廊 · 游戏布置')
 z=f.foot(0,2.08)+.094
 mosaic(f)
 colonnade(f,z)
 tea_counter(f,z)
 p.section('两处可交互盖碗茶席')
 chairs=[furnish(f,u) for u in (-3.7,3.7)]
 p.section('茶廊花钵与景观水碗')
 for s in (-1.,1.):
  for x,v in ((6.954,4.534),(2.21,4.873),(2.368,.434),(5.183,.816)):
   flowerpot(f,s*x,v,.354 if x<3 else .465)
 bowl(f,-5.101,8.176)
 for i in range(3):flowerpot(f,4.681+.895*i,8.358,.539)
 return chairs
