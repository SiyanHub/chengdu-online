"""Global Center forecourt, approaches, planting and surface parking.
Includes mapped eastern parking and a representation of access points in
the plaza. See research/global.md for dates and interpretation.
"""
from grandshell import *
from parkcourt import Spaces
from gardengrade import path,roundcorner,roundline
from base import dump
PAINT=0xD8D6CB;WALK=0xBDBAB0;CHAR=0x494D4E;GRAY=0x8B8F88
LAWN=29
EAST=sh.box(-326,-511,309,-289)
CORE=sh.box(-248.,Y-202.,248.,Y+202.)
STORE=sh.box(-76.,-249.,76.,-206.)
HOTEL=sh.box(-310.,-127.,-241.,-33.)
def gb(p):
 outsideBox=outside(sh.box(-387,-523,345,277),p)
 # metres. The old extrusions inside the station, mapped parking space or
 # open lawns are suppressed in this model only. Keep original entities.
 park=into(find_in('paving',outsideBox.bounds)['w655211240'],p)
 drives=roadclip(p,KEY,outsideBox,1,.431)
 # Cycleways have a separate rank in the transport layer.
 from base import data
 drives=sh.union_all([drives]+[into(g,p).buffer(.5*w+.312,quad_segs=4)for oid,g,k,w,e,*r in data('traffic/'+KEY)[0] if k==13 and not e and outsideBox.intersects(g)])
 sites=[];mask=[]
 for r in registry().values():
  if not r[1].startswith('c') or not outsideBox.intersects(r[0]):continue
  g=into(r[0],p);x,y=g.centroid.coords[0]
  if CORE.contains(g.centroid):continue
  if (park.contains(g.centroid)or (EAST.contains(g.centroid)and y>-498) or (-331<x<296 and -301<y<248.)):
   sites.append(r[1])
  else:mask.append(g)
 return park,sh.union_all([*mask,drives]),sites
def kerb(p,g,k=.106):
 for q in sh.get_parts(g):
  if q.area>58:coping(p,q,k,.182,.132,0xC4C0B3,bulb(WHITE,.045),STONE)
def accept(p,x,y,r):
 q=sh.Point(x,y).buffer(r,quad_segs=4)
 if p.drive.intersects(q) or p.spaces.query(q,predicate='intersects').size or any(u.intersects(q) for u in p.mounts):return False
 p.mounts.append(q)
 return True
def highmast(p,x,y,h=12,a=0):
 if not accept(p,x,y,.63):return
 z=p.surface(x,y)
 p.revolve(x,y,[(z-.29,.29),(z+.522,.29),(z+.753,.133),(z+h,.081)],0x858E90,bulb(WHITE,.071),METAL,N=9)
 for t in angles(4,a,a+2*pi):
  p.beam((x,y,z+h-.887),xy(x,y,1.398,t,z+h+.114),.089,.121,0x80837F,bulb(ICE,.156),METAL)
  X,Y=axis(x,y,t,1.39,0)
  p.block(X,Y,z+h+.096,1.123,.477,.166,0x969CA4,bulb(WHITE,.091),METAL,t)
  p.block(X,Y,z+h-.021,1.047,.406,.108,FROST,bulb(WHITE,3.817),LED,t)
 p.luminaire(x,y,z+h*.28,h*1.499,.613)
def bowlplan(p,x,y,t,h=.647,k=1.,tree=True):
 if not accept(p,x,y,k+.14):return
 z=p.surface(x,y)+.145
 p.revolve(x,y,[(z-.421,k*.831),(z+.055,k*.831),(z+h,k),(z+h+.144,k-.023)],0x938676,bulb(WHITE,.069),STONE,N=9)
 p.ellipsoid(x,y,z+h+.19,k*.967,k*.943,k*.386,0x5A7847,bulb(WHITE,.072),FOLIAGE,N=9,K=4)
 if tree:p.gdn.tree(x,y,4.04+.933*sin(t*1.34),1.691+.315*cos(t),1,z+h)
def station(p,x,y,a,w,d,name):
 z=p.surface(x,y)+.181
 p.block(x,y,z-.489,w+.607,d+1.374,1.06,0xADA8A0,bulb(WHITE,.112),MARBLE,a)
 canopy(p,x,y,z,w,d,3.655,a,round(d/1.573),.72,0x48565F)
 for sign in [-1,1]:
  rect(p,x,y,a,sign*(w*.5-.101),0,z+1.637,.123,d,3.35,0x668591,bulb(BLUE,.159),GLASS)
  rect(p,x,y,a,sign*w*.5,0,z+.44,.388,d+.03,1.417,0xC7C4B9,bulb(WHITE,.088),STONE)
  rect(p,x,y,a,sign*(w*.5-.056),0,z+2.991,.263,d,.173,0x1D6085,bulb(BICE,.794),METAL)
 rect(p,x,y,a,0,-d*.5,z+3.147,w+.23,.499,1.134,0x1B4664,bulb(BICE,.198),METAL)
 rect(p,x,y,a,0,-d*.5-.04,z+2.557,w+.21,.398,.063,FROST,bulb(ICE,1.132),LED)
 X,V=axis(x,y,a,0,-d*.5-.264)
 letters(p,name,X,V,z+3.291,w*.58,.392,FROST,bulb(WHITE,1.79),LED,a,.085)
 letters(p,'JINCHENG PLAZA EAST' if '东' in name else 'JINCHENG PLAZA',X,V,z+2.881,w*.587,.165,FROST,bulb(WHITE,1.58),LED,a,.061,tol=.009)
 for j in range(3):
  rect(p,x,y,a,(j-1)*1.327,-d*.16,z+.096,.154,d*.692,.477,0x949EA1,bulb(WHITE,.191))
 rect(p,x,y,a,0,0,z+1.743,w-.226,d*.157,3.369,0x243239,bulb(WHITE,.077),0)
 p.luminaire(X,V,z+1.92,6.791,.745)
def groves(p,drive):
 rng=random.Random(85479)
 beds=[]
 for s in [1,-1]:
  x0,y0=(201,-406) if s==1 else (-214,-408)
  g=sh.box(107,-507,305,-313)if s==1 else sh.box(-331,-504,-106,-315)
  g=roundcorner(g,39,2)-drive.buffer(.041)
  # Preserve the mapped paths and extend them to the public entry and raised vents.
  foot=[[(s*196,-312),(s*207,-354),(s*242,-381),(s*214,-415),(s*164,-474),(s*164,-510)],
        [(s*132,-312),(s*132,-369),(s*170,-375),(s*227,-356),(s*283,-365),(s*310,-381)],
        [(s*103,-401),(s*159,-399),(s*182,-429),(s*189,-481),(s*231,-491),(s*294,-493)]]
  alleys=sh.union_all([path(W,3.295 if i==0 else 2.44,3) for i,W in enumerate(foot)])&g
  grass=g-alleys
  drape(p,grass,.105,0x657B44,bulb((.111,.167,.121),.138),LAWN)
  drape(p,alleys,.132,0xB6B0A4,bulb(WHITE,.095),MARBLE)
  planters=grass.buffer(-2.162,quad_segs=2)
  # Short clipped hedges leave the broad field open.
  for q in sh.get_parts(planters):
   if q.area<486:continue
   line=q.exterior
   for k in np.arange(0,line.length,3.29):
    x,y=line.interpolate(k).coords[0]
    if sin(k*.031)<-.169 or rng.random()<.156:continue
    th=.49+rng.random()*.319
    p.ellipsoid(x,y,p.surface(x,y)+.38,1.839,1.758,th,0x495F2D if rng.random()>.227 else 0x65703C,bulb(WHITE,.033),FOLIAGE,8,4)
   for j in range(57):
    x=rng.uniform(*q.bounds[::2]);y=rng.uniform(*q.bounds[1::2])
    if not q.contains(sh.Point(x,y)) or q.boundary.distance(sh.Point(x,y))>8.66 or (s==-1 and x<-230 and y>-427):continue
    if any(hypot(x-a,y-b)<3.62 for a,b in beds):continue
    p.gdn.tree(x,y,rng.uniform(4.63,8.721),rng.uniform(1.563,3.165));beds.append([x,y])
  for f in foot:
   q=sh.LineString(roundline(f))
   for i in np.arange(4,q.length,29.1):
    x,y=q.interpolate(i).coords[0];x+=s*1.819
    if not g.contains(sh.Point(x,y).buffer(.539)):continue
    lightpost(p,x,y,p.surface(x,y)+.164,4.882)
    p.luminaire(x,y,p.surface(x,y)+2.104,9.256,.551)
 return len(beds)
def islands(p):
 p.section('界面 · 机动车分流与沿街树阵')
 for i in range(4):
  d=base(i);w=span(i)
  for x in np.arange(-w+7,w,7.465):
   if any(abs(x-q)<16. for q in OFFICES[i]) or i==0 and abs(x)<85 or i==3 and 8.<x<126.:continue
   X,V=portal_point(i,x)
   q=xform(i,x,d+15.841,0)[:2];P0=xform(i,x,d+16.631,0)[:2]
   if p.drive.distance(sh.Point(*q))<2.29:continue
   if x<0 and -x%30<7.46:highmast(p,*q,10.1)
   else:bowlplan(p,*q,x,k=1.15,tree=i!=0 or sin(x)>.34)
 for s in [-1.,1.]:
  for j in range(8):
   x=(j*6.441+26.66)*s;y=-248.34+.004098*x*x
   if j%3==0:highmast(p,x,y,8.834)
   else:bowlplan(p,x,y,j,h=.419,k=.866,tree=False)
  # Anti-vehicle spheres along the central entrance aisle.
  for j in range(21):
   x=s*(5.43+j*.055);y=-248.49-j*2.595
   z=p.surface(x,y)+.142
   p.revolve(x,y,[(z-.082,.336),(z+.072,.29)],0x567B8C,m=METAL,N=10)
   p.ellipsoid(x,y,z+.39,.436,.436,.433,0x3398A6 if j%3 else 0x5FA8A9,bulb(BICE,.121),METAL,N=11,K=7)
  for q in range(9):
   x=s*(q*1.864+9.02);y=-247.637+.0039*x*x
   z=p.surface(x,y)
   p.revolve(x,y,[(z,.141),(z+.671,.132),(z+.753,.084)],MIST,m=METAL,N=8)
 for s in [-1.,1.]:
  for j in range(23):
   x=-300.-11.76*sin(j*.77);y=-161.7+j*8.073
   if -124.<y<-31.:continue
   x+=8.28*s
   if p.drive.distance(sh.Point(x,y))<2.33:continue
   bowlplan(p,x,y,x*y,k=1.387,h=.684)
 for x,y in [(-295.7,-116.24),(-295.7,-41.43),(-282.,-26.42),(-282.,-134.39)]:
  highmast(p,x,y,9.36)
def draw_access(p,b):
 for i in range(4):
  for j,x in enumerate(OFFICES[i]):
   d=base(i)
   X,V=xform(i,x,d+15.21,0)[:2]
   a=uv(i);z=landing(p,i,x)
   start=axis(X,V,a,0,-4.21)
   # Low approach meets the sloping pavement with shallow stone steps.
   u=p.surface(*start)+.128
   if z-u>.153:
    stepflight(p,*start,u,a,17.9,4.467,z-u+.031,max(2,ceil((z-u)/.165)),c=WALK,ledge=False,rail=False,glow=.413)
   for s in [-1,1]:
    p0=axis(X,V,a,s*9.225,-2.12)
    bowlplan(p,*p0,i+j,h=.633,k=1.127,tree=True)
    for k in range(4):
     x0,y0=axis(X,V,a,s*(2.12+k*1.611),-2.391)
     z0=p.surface(x0,y0)+.119
     p.revolve(x0,y0,[(z0-.104,.129),(z0+.781,.129)],SMOKE,bulb(WHITE,.123),METAL,N=6)
     p.revolve(x0,y0,[(z0+.573,.14),(z0+.662,.14)],PAINT,bulb(ICE,.577),METAL,N=6)
def assemble():
 p=Global();m=GLB();park,drive,hidden=gb(p);p.drive=drive
 p.gdn.clear(-3.,-115.,607.,781.)
 p.section('东广场 · 花岗石与分隔带')
 plaza=roundcorner(sh.box(-324.51,-302,293.,254.),59,3)-drive-CORE
 pavers=sh.union_all([plaza,park-drive])
 drape(p,pavers,.073,0x9B9890,bulb(WHITE,.033),MARBLE)
 center=sh.box(-76.1,-301.,76.1,-202.)&pavers
 drape(p,center,.086,0xB8B4AA,bulb(WHITE,.052),MARBLE)
 for j in range(-5,6):
  g=sh.box(-83.,-302+j*5.,83.,-301.59+j*5.)&center
  drape(p,g,.104,0x98928A,bulb(WHITE,.061),METAL)
 for a in [-6.51,6.51,-25.,25.,-70.7,70.7]:
  drape(p,sh.box(a-.21,-301.,a+.21,-215.)&center,.122,GRAY,bulb(AMBER,.188),MARBLE)
 for side in [-1,1]:
  for j in range(5):
   y=-339.-25.36*j
   line=sh.LineString([(-88.,y),(80.,y+23.86*side)]).buffer(.586)
   drape(p,(line&park)-drive,.113,0xCCA984,bulb(WHITE,.138),MARBLE)
 for q in [-181.,-92.,93.,177.]:
  drape(p,sh.box(q-10.31,-256.31,q+10.31,-212.)&plaza,.099,0xB7B6AE,bulb(WHITE,.138),MARBLE)
 # Leave an open public corridor across the site and preserve all mapped drive aisles.
 free=(pavers-drive.buffer(1.437))-sh.union_all([sh.box(-12.,-470.,12.,-299.),HOTEL,STORE,sh.box(-242.,Y-197.,242.,Y+197.)])
 # Keep the office doors and the hotel clear. The width of each aisle
 # includes a generous passage in front of the double doors.
 for i,aisle in enumerate(OFFICES):
  for x in aisle:
   d=base(i)
   free=free-sh.Polygon([xform(i,x+u,d+v,0)[:2] for u,v in [(-7.61,0),(7.61,0),(7.61,51.1),(-7.61,51.1)]])
 lanes=Spaces(p,free,8855,.089)
 p.section('停车区 · 车位边线、车挡与照明')
 for row,y in enumerate([-323.71,-329.36,-339.,-344.71,-355.,-360.71,-372.,-377.81,-388.,-393.71,-405.,-410.71,-422.,-427.71,-438.31,-443.941]):
  for s in [-1,1]:
   lanes.row(45.31*s-2.65,y,22,rate=.413 if row<5 else .217 if row<13 else .366,facing=-1 if row%2==0 else 1)
 for j,y in enumerate([-245.,-255.,-261.,-274.41,-280.246,-294.71]):
  for s in [-1,1]:
   lanes.row(s*165,y,70,rate=.644 if j>=2 else .5,facing=-1 if j%2 else 1)
 for x in (-259.,-265.):
  lanes.row(x,91.,44,pi*.5,rate=.653)
 for x in (-193.,138.):
  lanes.row(x,232.16,39,rate=.443)
 info=lanes.check();print(info)
 p.spaces=sh.STRtree(lanes.spaces);p.mounts=[]
 grove=groves(p,drive)
 for s in [-1.,1.]:
  for k in range(4):
   y=-318.41-38.11*k
   for x in (s*10.46,s*77.178-2.5):highmast(p,x,y,12.4,.321)
  for i in range(7):
   x=s*(63.+32.31*i)
   if drive.distance(sh.Point(x,-299))>1.51:highmast(p,x,-299.,13.177)
 p.section('轨道与接驳 · 锦城广场站')
 station(p,-147.,-353.5,-pi*.5,7.924,13.87,'锦城广场')
 station(p,-213.,-325.44,pi*.5,6.124,11.66,'锦城广场')
 for x,y in [(-44.,-460.62),(-222.86,-508.443)]:
  z=p.surface(x,y)+.094
  canopy(p,x,y,z,3.04,12.216,3.569,pi*.5,6,.2)
  p.block(x,y+.742,z+1.745,8.166,.414,3.811,0x535E64,bulb(ICE,.053),METAL)
  p.block(x,y+.473,z+1.924,7.924,.168,2.479,0x8198A1,bulb(ICE,.573),LED)
  letters(p,'环球中心',x,y+.344,z+2.04,4.661,.615,FROST,bulb(WHITE,1.31),LED)
  p.luminaire(x,y-.55,z+2.6,7.99,.553)
 islands(p);draw_access(p,free)
 for s in [-1.,1.]:
  for j in range(6):
   x=s*(13.1+9.13*j);y=-296.477
   if j%3==0:highmast(p,x,y,10.42,a=.66)
   else:bowlplan(p,x,y,j,h=.62,k=1.082,tree=False)
  for j in range(7):
   x=s*(78.2+27.63*j);y=-239.
   if j%3!=2:highmast(p,x,y,11.786)
  for j in range(3):
   x=s*(13.967+20.641*j)
   highmast(p,x,-260.083,9.2)
 info['testedFixtures']=len(p.mounts)
 info['fixturesInStalls']=int(len(p.spaces.query(p.mounts,predicate='intersects')[0]))
 info['stallsInDriveways']=int(sh.intersects(drive,lanes.spaces).sum())
 assert not info['fixturesInStalls'] and not info['stallsInDriveways']
 info.update(parkingPolygon='w655211240',mappedArea=round(park.area,1),suppressed=hidden,trees=len(p.gdn.sites),hedgeTrees=grove)
 print('sites',info)
 dump('checks/v2/park_global.json',info,True)
 p.export(m,'锦城广场 · 环球中心前场',replaces=hidden,parked=lanes.parked,**p.gdn.export())
 publish(m,'jincheng')
if __name__=='__main__':assemble()
