"""Approach aprons, islands and booth lanes. Distances are visual approximations."""
from scholar import *
from signs import letters
import re,zlib
WARM=(1.,.718,.45);POOL=(.891,.963,1.)
BLUE=0x17688C;RED=0xC62C28;GREEN=0x138571;DARK=0x192D39;EZ=0x183F5F
PALE=0xE2E0D6;SAND=0xB8B2A8;YELLOW=0xE6B548;ORANGE=0xCA5823
PAVEMENT=0x5A5E5C
class Station(Place):
 def __init__(self,oid,v,roads,blocks):
  super().__init__(*v['anchor'],v['angle'])
  self.oid=oid;self.vv=v;self.layout=into(v['shape'],self)
  self.setup=v['islands'];self.axis=v['axis'];self.D=v['depth']
  self.W=v['width'];self.face=v['sign'];self.rng=random.Random(zlib.crc32(oid.encode()))
  self.low=v['min'];self.high=v['h'];self.main=oid=='w843996756'
  self.under=v['over'];self.deck=v['deck'];self.cars=[];self.margins=[]
  self.gdn=Garden(self)
  self.roads=[]
  for id,g,rank,w,layer,ends,lanes,flow,*_ in roads:
   if id not in v['roads'] or bool(layer)!=bool(self.deck):continue
   self.roads.append((into(g,self),w,rank,flow))
  self.blocks=[into(g,self)for g,id in blocks if id!=oid and g.distance(v['shape'])<75.]
  self.surface0=5.51 if self.deck else .192
 def grade(self,x,y,off=0):
  return self.surface(x,y)+self.surface0+off
 def zone(self,g,c,h=.0,m=0,lit=BLANK):
  if g.is_empty:return
  drape(self,g,h+self.surface0,c,lit,m)
 def run(self,x,y,w,d,c=PALE,h=.02):
  self.zone(sh.box(x-.5*w,y-.5*d,x+.5*w,y+.5*d),c,h)
 def up(self,x,y,lo,w,d,h,c=PALE,b=BLANK,m=METAL,a=0):
  self.block(x,y,self.grade(x,y,lo+h*.5),w,d,h,c,b,m,a)
 def linepaint(self,coords,r,c=PALE,h=.022):
  self.zone(sh.LineString(coords).buffer(r*.5,cap_style='flat',join_style='mitre'),c,h)
 def setcar(self,x,y,d):
  yaw=(pi/2)*d
  a,b,c,e=sitegrade(self,np.array([axis(x,y,yaw,u,v)for u,v in ((1.36,0),(-1.36,0),(0,-.821),(0,.821))]),self.surface0-.009)
  X,N=self.geo(x,y)
  self.cars.append([round(float(v),6) for v in (X,N,self.elev+(a+b+c+e)/4,-self.vv['angle']-yaw,self.rng.random(),(a-b)/2.72,(c-e)/1.642)])
 def roadside(self,q):
  # Cover the flared entry, aligning its edges to road-centre sections at the far end.
  p=self;xs=p.setup
  length=max(10.5,p.D*.54)
  apex=68. if p.main else 19. if p.deck else min(62.,length+9.+p.W*.64)
  if p.deck:length=8.9
  sides=[xs[0]-.745,xs[-1]+.745]
  pool=[]
  for t in [apex,apex*.78,apex*.54]:
   scan=sh.LineString([(-p.W*1.3,q*t),(p.W*1.3,q*t)])
   for line,w,rank,d0 in p.roads:
    for a0 in sh.get_parts(line.intersection(scan)):
     if a0.geom_type=='Point' and abs(a0.x)<p.W*.75:
      pool.append((a0.x-w*.5,a0.x+w*.5))
   if pool:apex=t;break
  apex=max(length+3.,apex)
  if pool:bounds=(min(a for a,b in pool),max(b for a,b in pool))
  else:bounds=(sides[0]*.51,sides[1]*.51)
  if p.main:
   # An earlier building outline lies just east of the northbound lanes.
   # Keep the lane flare inside the station and tie it to the four mapped ramps.
   bounds=(-19.487,6.831)if q==1 else(-18.705,6.735)
  if p.deck:bounds=(-2.626,1.45)
  def pt(i,t):
   s0=t*t*(3.-2.*t)
   return sides[i]+s0*(bounds[i]-sides[i]),q*(length+t*(apex-length))
  rim=[[(sides[i],0)]+[pt(i,t) for t in np.linspace(0.,1.,10)] for i in range(2)]
  base=sh.Polygon([*rim[0],*rim[1][::-1]])
  return base,rim
 def apron(self):
  p=self;xs=self.setup
  p.section('两端渐变铺面与导向标线')
  E,r0=p.roadside(-1);N,r1=p.roadside(1)
  bed=sh.make_valid(E|N)
  avoid=sh.union_all([b.buffer(.47,quad_segs=2)for b in p.blocks])
  if not avoid.is_empty:bed=bed-avoid
  p.zone(bed,PAVEMENT,m=49)
  for i in [-1,1]:
   rim=r1 if i==1 else r0
   for line in rim:
    f=sh.LineString(line).buffer(.195,cap_style='flat',join_style='mitre')&bed
    p.zone(f,PALE,.026)
    if p.deck:
     side=1 if line is rim[1] else -1
     a=[(x,y,p.grade(x,y,.482)) for x,y in line]
     p.strip(a,.28,1.067,SAND,BLANK,STONE)
   p.gdn.clear(0,i*12.2,p.W+1.02,25.7)
  if p.deck:
   for g in sh.get_parts(bed):
    p.extrude(g,-.413,-.045,SAND,BLANK,STONE,fn=lambda x,n,z:(x,n,p.grade(x,n,z)))
  for j,(x1,x2) in enumerate(zip(xs,xs[1:])):
   d=p.face or (1 if j>=len(xs)//2 else -1)
   x=(x1+x2)*.5
   y=p.axis
   # Model lane islands rather than assume a mapped count.
   for side in (-1,1):
    h=side*8.23
    if p.deck:h=side*7.68
    if not bed.covers(sh.Point(x,y+h)):continue
    if side==-d:p.run(x,y+h,x2-x1-1.852,.341,PALE,.022)
    for e in (-1,1):p.run(x+e*((x2-x1)*.5-.989),y+h*.5,.153,abs(h),PALE,.023)
    if side!=d and p.main:
     for n in range(4):p.run(x,y+side*(10.77+n*1.86),x2-x1-1.8,.277,0xC8B983,.026)
   if p.rng.random()<.75 and not p.deck:
    along=p.rng.choice((-.4,-5.537,-9.35,6.4,9.36))
    X=x+p.rng.uniform(-.129,.129);Y=y+d*along
    f=sh.box(X-1.02,Y-2.45,X+1.02,Y+2.45)
    if bed.contains(f) and all(f.distance(s)>.362 for s in p.blocks):
     p.setcar(X,Y,d)
   p.margins.append([x2-x1-1.826,min(p.low-p.grade(x,t)for t in (y-3.,y,y+3.))])
  return bed
 def island(self,j,x):
  p=self;y=p.axis
  # Stripe each safety nose, then cap with the booth, display and pair of bollards.
  d=p.face or (1 if j>=len(p.setup)//2 else -1)
  le=6.391 if not p.deck else 5.283
  g=sh.LineString([(x,y-le),(x,y+le)]).buffer(.903,quad_segs=3)
  z=p.grade(x,y);hr=.262
  p.extrude(g,-.04,hr,SAND,BLANK,STONE,fn=lambda a,b,c:(a,b,p.grade(a,b,c)))
  for e in (-1,1):
   E=y+le*e
   p.up(x,E,.23,1.443,.846,.587,0xD7A31F)
   for k in range(5):
    U=x+(k-2)*.267
    a=p.grade(x,E,.258)
    p.beam((U-.118,E+.425*e,a),(U+.118,E+.425*e,a+.54),.032,.169,0x30353A,BLANK,METAL)
   for side in (-1,1):
    u=x+side*.606;v=E-e*.523
    p.up(u,v,.24,.191,.212,1.01,ORANGE,bulb(WARM,.132))
    p.up(u,v,.981,.194,.215,.168,PALE,bulb(POOL,.169))
  if (d>0 and j==len(p.setup)-1) or (d<0 and j==0):return
  H=2.735 if p.under else 2.937
  p.up(x,y,.207,1.466,2.446,.986,0x335664)
  p.up(x,y,1.193,1.428,2.401,H-1.32,0x477084,bulb(POOL,.395),GLASS)
  for i in [-1,1]:
   for s in [-1,1]:
    p.up(x+.683*i,y+1.183*s,1.186,.083,.083,H-1.21,PALE)
   p.up(x+.723*i,y,1.082,.039,2.43,.123,YELLOW,bulb(WARM,.225))
   p.up(x+.719*i,y-.363*d,1.195,.052,.072,H-1.16,PALE)
  p.up(x,y,H-.171,1.653,2.601,.361,PALE,bulb(POOL,.105))
  p.up(x,y,H-.194,1.661,2.624,.066,0x62AEBC,bulb(POOL,.569),LED)
  p.up(x,y-1.617*d,.242,.493,.432,1.668,0xD3D4CA)
  p.up(x,y-1.849*d,1.214,.41,.081,.504,DARK)
  p.up(x,y-1.905*d,1.307,.271,.035,.112,0x82EBA4,bulb((.18,1.,.46),1.609),LED)
