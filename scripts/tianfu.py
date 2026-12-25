"""Tianfu Square. OSM mapped slab, two eyes, entrances, flower beds and node
centres anchor interpretive architectural elements. 2011 dimensions are used
for the disc and lighting. Lower floor level estimated from exposed facade.
"""
from shu_art import *
from base import data
ORIGIN=(1.595,8.375,.0238)
BASE=-6.16
X,Y=46.26,.25
WX,WY=-43.06,-2.1
LEVEL=-6.54
R=27.35
W=18.59
def datum():return Place(*ORIGIN,BASE)
def warp(p):
 # Fit ramps to the DEM at the pavement boundary only. The broad central field
 # is a single level, preventing the 30 m DSM from raising the pit or street.
 v=np.array(p.v,'f8');x,y,z=v.T
 a,b=p.geo(x,y);dist=sh.distance(sh.points(a,b),plaza().boundary)
 w=np.clip((17.-dist)/17.,0.,1.)
 z+=w*(sample(ground(),a,b)-BASE+.098)
 p.v=v.tolist()
def paving(p):
 p.section('广场板面与东西鱼眼 · 花岗岩分色',MARBLE)
 pad=into(plaza(),p)
 stair1=sh.Polygon([(30,-21.22),(26.22,-26.71),(41.923,-35.41),(46.75,-35.41),(46.75,-26.06),(37.71,-22.33)])
 stair2=sh.box(86.123,11.2,97.56,28.12)
 well1=disk(X,Y,R,128)
 holes=sh.unary_union([well1,stair1,stair2])
 dark=disk(0,0,75,228)&sh.box(-77,-77,77,0)
 # North edge of the eastern lobe is tangent to the main circle.
 dark=dark.union(disk(37.5,0,37.5,132))-disk(-37.5,0,37.5,132)
 gridpatch(p,pad-holes-dark,0,0xC2BEB6,bulb(WHITE,.079),MARBLE,7.5)
 gridpatch(p,dark-holes,0,0x787C81,(.035,.042,.062),MARBLE,7.5)
 p.section('太极 · 直径 150 米的双曲线与地埋灯',METAL)
 for n,r,x,a,b in [(224,75,0,0,TAU),(124,37.5,-37.5,pi,TAU),(124,37.5,37.5,0,pi)]:
  for rad,width,z,c,f in [(r+.507,.961,.016,0x9D927B,.135),(r+.258,.453,.023,0xE6CE98,.611),(r+.129,.225,.036,0xFFECBE,2.39)]:
   g=sh.LineString(circular(x,0,rad-.5*width,a,b,n)).buffer(width*.5,quad_segs=2,cap_style='flat')-holes
   p.extrude(g,z,z,c,bulb(WHITE if f>1 else AMBER,f),LED if f>1 else METAL)
 # Channel covers leading up to the circular plaza.
 for s in (-1,1):
  for u in [106.261,108.28]:
   p.strip([(u*s,t,.033) for t in np.linspace(-73,62,28)],.117,.021,0x656561)
  for t in [-73.12,61.48]:
   for x in np.arange(-103,104,3.6):
    if x*x+t*t<77*77:continue
    p.block(x,t,.042,.119,.273,.037,0xC7B8A3,bulb(WHITE,.768),METAL)
 padline=pad.exterior
 for d in np.arange(0,padline.length,2.77):
  a,b=padline.interpolate(d).coords[0];xx,yy=padline.interpolate(d+.05).coords[0]
  v=atan2(yy-b,xx-a)
  if abs(a)<22 or (abs(b)<85 and abs(a)<131) or abs(b)<7:continue
  p.revolve(.994*a,.988*b,[(-.128,.113),(.671,.113),(.718,.091)],0x656762,bulb(WHITE,.04),N=7)
  p.block(.994*a,.988*b,.592,.227,.213,.03,SILVER,bulb(WHITE,.185),METAL,a=v)
 return holes,pad
def grounds(p,holes):
 p.section('草坪、节庆花境与边石',FOLIAGE)
 for oid,k in find_in('park',(-135,-90,141,90)).items():
  if oid not in ('w1303858049','w1303858050','w1395271423','w815853372','w815853371','w1395271424','w1303858047','w815853373','w815853375','w1303858048','w1395271427','w1395271431','w1395271432','r19252926'):continue
  bed=into(k,p).buffer(-.21)
  bed=bed-holes.buffer(.34)
  if oid.startswith('w81585') or oid.startswith('w139527143'):bed=bed-disk(0,0,75.783,128)
  if bed.is_empty:continue
  bed=bed.simplify(.14)
  lip=sh.segmentize(bed.buffer(.246),3)
  p.extrude(lip,-.052,.209,0x838B79,(.042,.043,.027),STONE,tops=False)
  gridpatch(p,lip-bed,.209,0xB9B1A3,bulb(WHITE,.061),STONE,5)
  shade=0x739047 if oid!='r19252926' else 0x8C8B48
  gridpatch(p,bed,.264,shade,(.017,.029,.011),FOLIAGE,5)
  p.extrude(sh.segmentize(bed,3),.188,.265,shade,(.024,.041,.016),FOLIAGE,tops=False)
  if oid in ('r19252926','w1303858049','w1303858048','w1395271427','w1395271423','w1395271424'):continue
  # A low floral seasonal border; leave centre lawns open.
  path=bed.buffer(-.77).simplify(.28)
  for shape in sh.get_parts(path):
   if shape.area<12:continue
   edge=shape.exterior
   p.extrude(sh.segmentize(edge.buffer(.63,quad_segs=3),2.3),.244,.461,0x66383D,(.056,.01,.012),FOLIAGE,tops=False)
   gridpatch(p,edge.buffer(.625,quad_segs=3),.46,0xA63A53,(.068,.011,.013),FOLIAGE,5)
   for j,d in enumerate(np.arange(0,edge.length,1.16)):
    a,b=edge.interpolate(d).coords[0]
    c,f=edge.interpolate((d+.06)%edge.length).coords[0];angle=atan2(f-b,c-a)
    col=[0xA7435A,0xBA4868,0xCA4B70,0xB44368,0xD95272,0xBD364B,0xBC3E62][(j*37+j//9)%7]
    p.block(a,b,.464,1.18,.93+.19*sin(j*2.537),.082+.059*sin(j*.92),col,(.066,.013,.019),FOLIAGE,angle)
  # Sight line to the East and West eyes stays clear.
 for x in [-108,107]:
  for y in [-65,-42,-13,12,35,55]:
   seat(p,x,y,-pi/2 if x>0 else pi/2,2.851)
 for x in [-140.95,140.05]:
  for y in [-66,-54,-31,-16,21,39,55]:
   seat(p,x,y,-pi/2 if x<0 else pi/2,2.751)
 # Eastern lightwell bands in the mapped grass roof. The polygon has real holes.
 p.section('东南下沉通道 · 采光带',GLASS)
 g=into(find_in('park',(77,-29,95,-17))['r19252926'],p)
 for s in g.interiors:
  face=sh.Polygon(s)
  p.extrude(face.buffer(.183),.11,.518,0x606752,bulb(AMBER,.108),STONE)
  p.extrude(face,.474,.572,0x9EB8B4,bulb(WHITE,.522),GLASS)
  line=s.coords
  railpath(p,[(a,b,.578) for a,b in line],.041,.796,0x676F6B,2.152)
 for i,yy in enumerate([-95.89]):
  p.section('南侧两处廊架',METAL)
  for x in [-62.91,70.42]:
   for y in [-2.67,2.67]:
    p.block(x,yy+y,3.564,57.507,.214,.231,0x868581,bulb(AMBER,.133))
    for u in np.linspace(-27.57,27.57,9):
     p.pipe((x+u,yy+y,.012),(x+u,yy+y,3.61),.098,SILVER,m=METAL)
   p.block(x,yy,3.813,57.501,5.939,.186,0x827361,bulb(AMBER,.113),WOOD)
   for u in np.linspace(-28.6,28.6,114):
    p.block(x+u,yy,3.959,.138,6.222,.171,0x9F8563,bulb(AMBER,.07),WOOD)
   for u in np.linspace(-24,24,6):seat(p,x+u,yy,pi,4.432)
def gate(p):
 # Flag stand at mapped n12914973349 and two long basins to either side.
 p.section('北缘叠水池与旗台',STONE)
 for g,t,tags,oid in data('street_lines'):
  if oid not in ('w918585284','w918585285'):continue
  shape=sh.Polygon(into(g,p))
  x,y=shape.centroid.coords[0]
  lip=sh.segmentize(shape,3)
  p.extrude(lip,0,.611,0x686F6A,bulb(AMBER,.119),STONE,tops=False)
  gridpatch(p,lip-lip.buffer(-.284),.612,0x96998E,bulb(WHITE,.081),STONE,3)
  gridpatch(p,shape.buffer(-.264),.553,0x639A9B,(.052,.149,.216),WATER,3)
  a=atan2(.8,76) if x<0 else atan2(-.503,76)
  for u in np.arange(-37.125,37.,1.5):
   q=2.46*cos(u/7.8)
   for v in (-1.33,1.33):
    xx,yy=axis(x,y,a,u,v)
    p.block(xx,yy,.615,.2,.2,.13,0xB8CBCC,(.561,.899,1.416),LED)
    if v>0:
     p.pipe((xx,yy,.688),(xx,yy,.928+abs(q)*.503),.052,0xABCFD0,(.25,.573,.932),WATER,N=5,r2=.013,caps=False)
   xx,yy=axis(x,y,a,u,-3.45)
   p.block(xx,yy,.406,1.477,.084,.089,0xFCDEAD,bulb(AMBER,1.57),LED,a)
 for i in range(4):
  p.block(.7,75.527,.181*i+.082,12.264-.652*i,7.412-.667*i,.185,0x97897B,bulb(AMBER,.089),MARBLE)
 p.block(.7,75.527,.99,3.71,2.225,.656,0x9C674E,bulb(AMBER,.119),STONE)
 p.pipe((.7,75.527,1.287),(.7,75.527,24.1),.127,SILVER,bulb(WHITE,.174),METAL,14,.075)
 p.ellipsoid(.7,75.527,24.2,.153,.153,.148,BRASS,bulb(AMBER,.504),N=10,K=6)
 def flag(u,v):return (.7-u,75.527+.257*sin(u*2.82)*min(u,1),23.72-v-.183*u+.073*sin(u*3.2))
 p.loft([[flag(x,y) for x in np.linspace(.073,4.566,22)] for y in np.linspace(0,3,5)],0xC92721,(.4,.022,.004),0,True)
 # Canton and four smaller stars directed toward the large one.
 for i,(u,v) in enumerate([(.776,.75),(1.519,.296),(1.828,.59),(1.83,1.051),(1.51,1.369)]):
  spin=-pi/2 if not i else atan2(.75-v,.776-u)
  poly=sh.Polygon([(u+(1 if j%2==0 else .382)*(.448 if not i else .149)*cos(q+spin),v+(1 if j%2==0 else .382)*(.448 if not i else .149)*sin(q+spin)) for j,q in enumerate(angles(10))])
  for s in [-1,1]:
   p.extrude(poly,.0,.0,0xFFDB35,bulb(AMBER,.754),0,fn=lambda a,b,d:np.array(flag(a,b))+[0,s*.035,0])
 for side in (-1,1):
  for y in [-71.22,63.2]:floodlight(p,side*105.792,y)
  for y in [-68.,-22.92,23.8,68.]:cultural(p,side*142.25,y,0)
  cultural(p,side*21.28,79.15,0)
  cultural(p,side*20.95,-99.97,0)
def west(p):
 x,y=WX,WY
 p.section('西鱼眼 · 环形水景',STONE)
 band(p,x,y,W,.032,.409,.49,0x4B4C4A,bulb(AMBER,.123),STONE,n=128)
 band(p,x,y,W+.1,.411,.475,.669,0x746962,bulb(WHITE,.123),MARBLE,n=128)
 p.extrude(disk(x,y,W-.42,128),.312,.312,0x789391,(.04,.137,.168),WATER)
 for r in [9.53,12.703,16.292]:
  band(p,x,y,r,.322,.333,.275,0x273631,bulb(WHITE,.063),STONE,n=112)
  for i,a in enumerate(angles(ceil(5.3*r))):
   u,v,h=xy(x,y,r-.133,a,.32)
   p.pipe((u,v,h),(u,v,h+.179),.047,0xA2A499,bulb(AMBER,.094),METAL,N=5,r2=.036,caps=False)
   if i%2==0:
    p.block(*xy(x,y,r+.079,a,h+.062),.12,.158,.098,0xB5DDDC,(.539,1.527,1.631),LED,a)
    H=1.9+.86*sin(6*a)+.428*cos(3*a)
    if r<14:H*=.62
    jet=[xy(x,y,r-.133-1.311*t,a,h+.172+H*4*t*(1-t)-.156*t) for t in np.linspace(0,1,9)]
    pipepath(p,jet,.026,0xC0DADA,(.173,.514,.74),WATER,4,False)
 p.revolve(x,y,[(.143,8.223),(.824,8.249),(.876,8.322),(.94,8.25)],0x455554,bulb(WHITE,.058),N=80)
 band(p,x,y,8.256,.577,.692,.041,0x94B5A0,bulb(AMBER,.54),LED,n=80)
 for a in angles(8):
  p.block(*xy(x,y,8.15,a,.841),.609,.667,.927,DEEP,bulb(AMBER,.088),COPPER,a)
  for h in [.721,.951,1.157]:
   p.block(*xy(x,y,8.464,a,h),.039,.537,.081,MIDGOLD,bulb(AMBER,1.34),COPPER,a)
 for a in angles(17,-.349,2.17):
  p.block(*xy(x,y,4.452,a,1.527),.124,.66,1.32,0xB4CCCA,bulb(WHITE,.17),GLASS,a)
  p.block(*xy(x,y,4.534,a,1.527),.085,.041,1.376,SILVER,bulb(WHITE,.128),METAL,a)
 return p

def well(p):
 x,y=X,Y;z=LEVEL
 p.section('东鱼眼 · 下沉广场内壁与商铺界面',STONE)
 p.extrude(disk(x,y,R+.157,128),z-.294,z,0xB9B9A9,(.183,.192,.138),MARBLE)
 for r in (8.126,12.964,17.361,22.542):
  band(p,x,y,r,z+.018,z+.029,.273,0x536A6A,(.061,.147,.153),STONE,n=88)
 p.extrude(disk(x,y,8.258,80),z,z+.218,0x7A8989,(.084,.107,.106),MARBLE)
 p.extrude(disk(x,y,4.409,64),z+.161,z+.447,0x485856,(.056,.095,.087),STONE)
 band(p,x,y,8.287,z+.209,z+.244,.209,BRASS,bulb(AMBER,.93),COPPER,n=76)
 for a in angles(28):
  xx,yy,_=xy(x,y,6.367,a,0)
  p.block(xx,yy,z+.239,.815,.391,.08,0xBFC9C1,bulb(WHITE,.682),LED,a)
 # Shopfronts divided by structural bays, plus balcony fascia.
 n=44
 for i,a in enumerate(angles(n)):
  depth=26.953
  w=TAU*depth/n
  if not 27<=i<=33:
   p.block(*xy(x,y,depth,a,z+2.104),.283,w+.032,4.246,0x3C4A4B,bulb(WHITE,.117),STONE,a)
   col,light=[(0x89988F,(.58,.401,.24)),(0x51666D,(.107,.214,.242)),(0xB28D68,(.65,.382,.164)),(0x3A4A4B,(.104,.071,.053))][(i*i+i//4)%4]
   p.block(*xy(x,y,depth-.197,a,z+1.839),.113,w-.242,3.567,col,light,GLASS,a)
   for u in [-.38,0,.38]:
    p.block(*xy(x,y,depth-.27,a+u*TAU/n,z+1.836),.077,.091,3.624,0x686666,bulb(WHITE,.057),METAL,a)
   p.block(*xy(x,y,depth-.19,a,z+4.103),.222,w-.067,.645,0x6B4B37,bulb(AMBER,.968),WOOD,a)
   p.block(*xy(x,y,depth-.412,a,z+3.754),.148,w-.051,.059,0xF4E6CD,bulb(WHITE,2.439),LED,a)
   p.block(*xy(x,y,depth-.092,a+pi/n,z+2.213),.624,.371,4.596,0xA38364,bulb(AMBER,.173),STONE,a+pi/n)
 # Cut stair in the south-west part of the ring.
 for a,b in [(-1.547,pi+1.034)]:
  band(p,x,y,R+.087,-2.172,.016,1.197,0x665748,bulb(AMBER,.246),STONE,a,b,114)
  band(p,x,y,R+.252,.02,.193,1.323,0x877D72,bulb(WHITE,.141),MARBLE,a,b,114)
  band(p,x,y,R-.891,-1.981,-1.822,.202,GLINT,bulb(AMBER,3.32),LED,a,b,114)
  border=[(u,v,.152) for u,v in circular(x,y,R-.526,a,b,104)]
  railpath(p,border,.073,1.133,0x405C56,1.346,bulb(AMBER,.326))
  band(p,x,y,R-.832,-1.572,-1.438,.361,0x865C32,bulb(AMBER,1.079),METAL,a,b,114)
 p.section('站口 · 玻璃拱棚、楼梯与顶灯',GLASS)
 for side,label,u,v,rot in [(-1,'B',45.43,-12.06,0),(1,'A',55.22,12.41,pi)]:
  # Two escalator canopies and the end signs come from mapped entrance nodes.
  canopy(p,u,v,z,7.48,10.155,3.661,rot+pi/2,11,1.183,0x81ABB5)
  p.block(u,v,z+.063,9.98,7.32,.168,0x616F70,bulb(BLUE,.08),STONE)
  for xx in [-1,1]:
   for k in range(10):
    p.block(u-.21+xx*2.256,v+side*(k*.385-1.36),z+.16+.069*k,2.814,.371,.109,SILVER,bulb(WHITE,.108),METAL)
  for du in [-3.343,0,3.343]:
   p.beam((u+du,v-side*3.28,z+.553),(u+du,v+side*2.592,z+1.246),.171,.695,0x94ABAC,bulb(BLUE,.121),GLASS)
   p.beam((u+du,v-side*3.31,z+.931),(u+du,v+side*2.661,z+1.671),.166,.077,0x1F2829,m=METAL)
  v1=v-side*3.776
  p.block(u,v1,z+3.146,8.795,.168,.857,0x176C8C,(.015,.113,.178),METAL)
  angle=pi if side<0 else 0
  letters(p,label+'  天府广场站',u,v1-.089*side,z+3.156,5.074,.494,PALE,bulb(WHITE,2.339),LED,angle,.022)
 # West side of the inner bowl carries a stepped, scalloped water feature.
 p.section('黄龙云形叠水 · 分层水面',WATER)
 for j in range(10):
  r0=14.7+j*1.099;zz=z+.474+j*.441;rid=np.linspace(pi-.622+.016*j,pi+.728-.015*j,61)
  def pt(a,r,t):
   return xy(x,y,r+.524*cos(a*17)+.236*sin(a*8-j*.412),a,t)
  p.loft([[pt(a,r0,h) for a in rid] for h in (zz-.546,zz)],0xBCAC88,bulb(AMBER,.314),STONE,True)
  p.loft([[pt(a,r,zz) for a in rid] for r in (r0+1.402,r0)],0x639CAD,(.042,.315,.313),WATER,True)
  p.loft([[pt(a,r,zz+.029) for a in rid] for r in (r0+.121,r0-.018)],0xCDC693,(.416,.59,.493),MARBLE,True)
 p.section('下沉广场 · 弧形主梯',STONE)
 # Stair winds beside the circular opening. Retaining faces surround the entire well.
 outline=sh.Polygon([(30,-21.22),(26.22,-26.71),(41.923,-35.41),(46.75,-35.41),(46.75,-26.06),(37.71,-22.33)])
 p.extrude(outline,z-.248,z,0x897B6B,bulb(WHITE,.128),MARBLE)
 path=[(26.22,-26.71,z),(41.923,-35.41,z),(46.75,-35.41,z),(46.75,-26.06,z)]
 p.loft([path,[(u,v,.082) for u,v,t in path]],0x8C867E,bulb(AMBER,.29),STONE)
 p.q((30,-21.22,0),(30,-21.22,z),(26.22,-26.71,z),(26.22,-26.71,0),0x787065,bulb(AMBER,.166),STONE)
 railpath(p,[(a,b,.05) for a,b,t in path],.087,1.112,0x47615D,1.702,bulb(AMBER,.173))
 t0,t1=np.arctan2(-23.92,-18.272),np.arctan2(-30.871,.197)
 steps=40
 for i in range(steps):
  zz=-i*(-z)/steps
  b=t0+(t1-t0)*i/steps
  band(p,x,y,33.234,zz+z/steps-.034,zz,6.99,0xB3B1AA,bulb(WHITE,.126),MARBLE,b,b+(t1-t0)/steps+.0001,1)
  if i%4==2:p.beam(xy(x,y,26.699,b,zz-.056),xy(x,y,33.113,b,zz-.056),.056,.059,0xF1DABD,bulb(AMBER,1.865),LED)
 for r in (26.514,29.792,33.051):
  railpath(p,[xy(x,y,r,a,-(a-t0)/(t1-t0)*(-z)) for a in np.linspace(t0,t1,24)],.063,.993,0x425056,1.782,bulb(WHITE,.079))
 # Auxiliary opening in the northeast. Another stair and an elevator at D.
 p.section('附属出入口与东南角电梯',METAL)
 p.extrude(sh.box(86.095,11.14,97.58,28.153),z-.052,0,0x676E6D,bulb(WHITE,.236),STONE,tops=False)
 p.block(91.848,19.653,z,11.763,17.128,.146,0x9E9791,bulb(WHITE,.197),MARBLE)
 stepflight(p,91.86,14.258,z+.063,0,9.745,13.76,-z-.064,39)
 railpath(p,[(86.112,28.113,.025),(86.112,11.198,.025),(97.569,11.198,.025),(97.569,28.113,.025)],.068,1.116,0x4A5555,1.777,bulb(AMBER,.276),True)
 canopy(p,61.1,-55.54,.17,4.314,4.408,3.749,0,5,.266)
 p.block(61.1,-55.54,1.841,3.896,3.971,3.741,0x70999F,(.11,.284,.28),GLASS)
 for si in [-1,1]:
  for t in [-1,1]:p.block(61.1+1.92*si,-55.54+t*1.965,1.93,.097,.097,3.872,SILVER)
 p.block(61.1,-57.561,2.92,3.951,.142,.626,0x246882,(.012,.114,.176),METAL)
 letters(p,'D  天府广场站',61.1,-57.636,2.917,3.269,.352,0xE8EBD5,bulb(WHITE,2.388),LED,thick=.039)
def assemble():
 m=GLB()
 p=datum()
 holes,pad=paving(p);grounds(p,holes);gate(p)
 warp(p)
 p.export(m,'天府广场 · 铺地与文化柱',replaces=['w1395271429','w1395271430','c1650754','c1650787','c1650869','c1650980','c1651018','c1651075','c1651117'],area=round(pad.area,2),key='0_0')
 p=datum();well(p)
 p.export(m,'东广场 · 下沉庭院与地铁入口',key='0_0',depth=-LEVEL,source='photo')
 p=datum();west(p)
 p.export(m,'西广场 · 环池水景',replaces=['w815853368','w1395650545'],key='0_0')
 p=datum();sunbird(p)
 p.export(m,'天府广场 · 太阳神鸟',oid='w549931755',area=164.8,source='osm',span=.8,key='0_0',basis='地图标注的台座高度',detailText='斜置圆台，中央十二芒，外圈四鸟。金属浮雕为示意，地面栏杆高度另计。',replaces=['w549931755'])
 for x,y,level,a,side,oid in [(X,Y,LEVEL,-1.264,'东','w1395650546'),(WX,WY,.924,1.884,'西','w1395650544')]:
  p=Place(*datum().geo(x,y),ORIGIN[-1],BASE+level)
  dragon(p,0,0,0,10.66-level,a,side+'鱼眼')
  basis='2007 年施工报道' if x>0 else '据照片估计西侧高度'
  p.export(m,'天府广场 · '+side+'鱼眼龙腾',oid=oid,area=round(pi*8.256**2,1),key='0_0',source='local' if x>0 else 'photo',basis=basis,detailText='以雕塑基座为零点。东侧基座位于下沉广场，暂估低于地面 6.54 米。托盘、螺旋金带和纹饰按照片比例绘制。',replaces=[oid])
 publish(m,'tianfu')
if __name__=='__main__':assemble()
