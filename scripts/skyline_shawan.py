"""Shawan Century Space towers, shopping podium and high-level bridge."""
from skyline_base import *
TWINS=['w1272169025','w1272169026']
WEST=[('w1441645724','w1360901732'),('w1441645726','w1441645725')]
MALL='w1360901703'
ARCH='https://www.shijikongjian.cn/news/53'
REPORT='https://e.thecover.cn/shtml/hxdsb/20240112/206976.shtml'
SHELL='https://hxss.com.cn/newsshow/4724.html'
LIFT='https://m.thepaper.cn/newsDetail_forward_23333931'
LIGHTS='https://sdj.alighting.com/design/show/5264.html'
PRIMARY=243.9;SECONDARY=199.9;PODIUM=22.4
BRIDGE=184.;FRAME=3.65
DECK=BRIDGE+4*FRAME
NAVY=0x1d3144
HIGH=0x3b5b70
SKY=0x516e7b
SILVER=0x97aeb3
PEARL=(1.,.812,.585)
SHADE=(.352,.632,.986)
PARK='https://www.openstreetmap.org/way/889116395'
def geometry():
 edges=singleton(shape(SHAWAN,MALL,True))
 axis=[np.asarray(center(shape(SHAWAN,t)))for t in TWINS]
 angle=math.atan2(*(axis[0]-axis[1])[::-1])
 mid=(axis[0]+axis[1])*.5
 each=[*TWINS,MALL,*[t for pair in WEST for t in pair]]
 union=sh.union_all([shape(SHAWAN,t)for t in each])
 assert edges.symmetric_difference(union).area<.01
 for a,b in WEST:
  assert shape(SHAWAN,a).union(shape(SHAWAN,b)).symmetric_difference(shape(SHAWAN,a,True)).area<.01
 # The road-adjacent edge is less affected by the former excavation than
 # the centre. A common datum keeps both bridge abutments at one level.
 elevations=[datum(SHAWAN,x,y)for x,y in sh.get_coordinates(sh.segmentize(edges.boundary,5.))]
 return edges,angle,mid,float(np.median(elevations))
def profile(g):
 pts=np.asarray(g.exterior.coords[:-1])
 edge=np.roll(pts,-1,axis=0)-pts
 angles=np.column_stack([edge[:,1],-edge[:,0]])/np.linalg.norm(edge,axis=1)[:,None]
 normals=(angles+np.roll(angles,1,axis=0))*.5
 normals/=np.maximum(.25,np.sum(normals**2,axis=1))[:,None]
 return np.vstack([pts,pts[0]]),np.vstack([normals,normals[0]])
def shell(p,points,offset,levels,coat,light=BLANK,m=METAL):
 rows=[np.column_stack([points+offset*d,np.full(len(points),z)])for z,d in levels]
 p.loft(rows,coat,light,m,True)
def edge_glow(p,points,offset,z,fade,machine):
 q=len(p.v)
 shell(p,points,offset,[(z-.091,.315),(z+.104,.315)],0xe6cfad,BLANK,LED)
 for i in range(2*len(points)):
  coeff=fade[i%len(points)]
  p.lights[q+i]=(*bulb(PEARL,.032+coeff*(1.614 if not machine else 1.848)),LED)
def ribbon_floor(p,geo,H,main,angle,mid,seed):
 pts,norm=profile(geo);blocks=[Face(p,a,b)for a,b in outlines(geo)]
 rng=random.Random(7167+seed)
 # A photographic subdivision. Different sources count the roof and
 # machinery floors differently. The exact locations are not survey data.
 crown=H-(12.19 if main else 6.285)
 levels=[*np.linspace(PODIUM,BRIDGE,43)[:-1],*np.linspace(BRIDGE,DECK,5)[:-1],*np.linspace(DECK,crown,10)] if main else list(np.linspace(PODIUM,crown,46))
 p.section('竖隐玻璃幕墙 · 逐层横明框和避难层')
 shell(p,pts,norm,[(PODIUM-1.72,0.),(crown,0.)],HIGH if main else 0x415c6a,bulb(ICE,.021),GLASS)
 # Brightest on the outward-facing corners. Fade towards the inner reveal.
 if main:
  radial=np.column_stack([np.cos(angle),np.sin(angle)])[0]
  u=np.abs((pts+np.asarray(p.xy)-mid)@radial)
  v=(pts+np.asarray(p.xy)-mid)@np.asarray([sin(angle),-cos(angle)])
 for j,(z0,z1)in enumerate(zip(levels,levels[1:])):
  machine=j in (9,21,33,42,46) if main else j in (12,23,35)
  tone=0x283949 if machine else 0x334958
  shell(p,pts,norm,[(z1-.761,.012),(z1-.55,.276),(z1-.065,.276),(z1+.08,.012)],tone,bulb(ICE,.012))
  shell(p,pts,norm,[(z1-.512,.307),(z1-.351,.307)],SILVER if main else 0x647885,bulb(ICE,.075))
  if main:
   sig=np.clip((u-22.)/17.,0.,1.)
   # Light sweeps across the near elevation and recedes below the crown.
   fade=(.09+.91*sig)*(.26+.74*np.clip((np.abs(v)-4.)/14.,0.,1.))
   fade=np.clip(fade+(.79 if j<16 else .24 if 30<j<42 else .07)*np.clip(1.1-sig,0,1),0,1)
   if 42<=j<=44:fade[:]=1.
   if j>44:fade*=max(.04,1.-(j-44)*.132)
   edge_glow(p,pts,norm,z1-.408,fade,machine)
  else:
   for f in blocks:
    if f.w<17 or machine:continue
    f.panel(0,.334,z1-.389,f.w-.223,.067,0x95acb6,METAL,bulb(ICE,.123))
  for f in blocks:
   if machine and f.w>18:
    f.panel(0,.072,(z1+z0-.714)*.5,min(21.,f.w*.77),z1-z0-.781,0x21313a,METAL)
    for i in range(4):
     f.panel(0,.114,z0+.551+i*.621,min(21.,f.w*.77),.083,0x60727b,METAL)
    continue
   if rng.random()<.776:continue
   # Specialist night light is concentrated at selected glazing bays.
   n=max(1,round(f.w/1.724));w=f.w/n
   for k in range(n):
    if rng.random()<.468:continue
    x=(k+.5-n*.5)*w
    c=WHITE if rng.random()<.535 else SHADE
    f.panel(x,.047,(z0+z1-.72)*.5,w-.082,z1-z0-.84,0x4f6975,GLASS,bulb(c,rng.uniform(.028,.137)))
    if rng.random()<.41:f.panel(x,.06,z1-1.152,w-.23,.16,0x84959b,GLASS,bulb(c,rng.uniform(.197,.58)))
 for f in blocks:
  n=max(1,round(f.w/1.67))
  for j in range(n):
   u=(j-n*.5)*f.w/n
   f.panel(u,.081,(PODIUM+crown)*.5,.047,crown-PODIUM,0x2a424f,METAL)
 p.section('塔冠 · 竖向灯翅与内收设备带')
 shell(p,pts,norm,[(crown,0.),(H,0.)],0x577180,bulb(ICE,.071 if main else .172),GLASS)
 shell(p,pts,norm,[(H-.176,.041),(H,.041),(H,-.296)],0xbccacf,bulb(ICE,.199))
 for f in blocks:
  n=max(1,round(f.w/(1.78 if main else 2.338)))
  for k in range(n):
   u=(k-n*.5)*f.w/n
   f.post(u,.397,(crown+H)*.5,.214,.424,H-crown,0x94a6aa,METAL,bulb(WHITE,.121))
   f.panel(u,.421,(crown+H)*.5,.173 if main else .101,H-crown-.148,FROST,LED,bulb(WHITE,2.761 if main else .769))
  for z in np.linspace(crown,H,5)[1:-1]:
   f.panel(0,.089,z,f.w,.132,0x70838c,METAL)
  if not main:
   f.panel(0,.092,crown+.863,f.w,.183,0xb5c8d1,LED,bulb(ICE,.365))
 terrace(p,geo,H-2.091,0x949c9e,False)
 theta=angle if main else .482
 p.block(0,0,H-1.414,10.476,13.648,1.29,0x859295,m=METAL,a=theta)
 p.block(0,0,H-.721,10.642,13.783,.115,0xb7c2c3,m=METAL,a=theta)
 f=Face.axis(p,0,0,20.,theta)
 for u in (-5.77,0.,5.77):
  for v in (-11.535,11.535):
   x,y=f.xy(u,v)
   if geo.contains(Point(x,y).buffer(3.224)):vents(p,x,y,H-2.081,5.139,3.645,1.179,theta)
def bridge(p,angle,mid):
 f=Face.axis(p,*p.local(*mid),24.,angle)
 p.section('空中连廊 · 钢框主跨与悬挑曲面')
 # Central lifted section. The curved return leaves a slim perimeter
 # overlap at each abutment. The surveyed footprints are kept below it.
 def curve(x):return 6.524+.00961*x*x
 def xyz(x,v,z):return f.xyz(x,v,z)
 sub=np.linspace(-16.,16.,33)
 for k,(x,y)in enumerate(zip(sub,sub[1:])):
  for z,coat in [(BRIDGE,0x1c2b44),(DECK,0x768b90)]:
   p.q(xyz(x,-curve(x),z),xyz(y,-curve(y),z),xyz(y,curve(y),z),xyz(x,curve(x),z),coat,BLANK,METAL)
  for side in (-1,1):
   a,b=f.xy(x,side*curve(x)),f.xy(y,side*curve(y))
   g=Face(p,a,b)if side>0 else Face(p,b,a)
   g.panel(0,0,(BRIDGE+DECK)/2,g.w,DECK-BRIDGE,HIGH,GLASS,bulb(ICE,.041))
   if not k%2:g.panel(0,.052,(BRIDGE+DECK)/2,.072,DECK-BRIDGE,0x314551,METAL)
   for i in range(5):
    z=BRIDGE+i*FRAME
    g.band(z-.277,.271,.514,NAVY,.251,METAL)
    bright=1.811 if 0<i<4 else .212
    g.panel(0,.279,z-.408,g.w,.192,CHAMPAGNE,LED,bulb(PEARL,bright))
 for edge in (-12.,12.):
  f.box(edge,0,BRIDGE+.26,.175,curve(12)*2,.478,0x526675,METAL)
 # Static point constellation under the deck, based on the visual motif
 # in the lighting team's completion photographs. No borrowed texture.
 p.section('连廊底面 · 星旋灯点')
 rng=random.Random(182204)
 for i in range(547):
  r=5.486*rng.random()**.798
  a=(i%5)*.4*pi+r*.941+rng.uniform(-.13,.13)
  u=r*cos(a)+rng.uniform(-.31,.31);v=r*sin(a)+rng.uniform(-.33,.33)
  w=rng.uniform(.069,.167)
  c=(.423,.31,1.)if r>2 else(.718,.745,1.)
  z=BRIDGE-.037
  p.q(f.xyz(u-w,v,z),f.xyz(u,v+w,z),f.xyz(u+w,v,z),f.xyz(u,v-w,z),0x808bcb,bulb(c,rng.uniform(1.643,3.986)),LED)
def wave(p,points,norm,dist,z):
 # Wrap five commercial levels with alternating shallow sweeps. This is
 # a contour envelope, reconstructed from the public frontage renderings.
 def stations(delta,off):
  return np.column_stack([points+off*norm,dist+z+delta])
 def sweep(a,b,t,u,c,l,m):
  p.loft([stations(a,t),stations(b,u)],c,l,m,True)
 sweep(-.85,-.71,.056,.851,0x536972,BLANK,METAL)
 sweep(-.71,-.212,.851,1.013,0xb1bfc0,bulb(WHITE,.142),METAL)
 sweep(-.212,-.085,1.013,1.047,0xf8ead4,bulb(PEARL,1.155),LED)
 sweep(-.085,0.,1.047,.013,0xe5e7dc,bulb(WHITE,.062),METAL)
def roofdeck(p,geo):
 p.section('裙楼屋面 · 内收机电格栅与检修带')
 # Details stay below the inherited 22.4 m coping and explicitly remain
 # inferred. No cut through either pair of mapped tower footprints.
 z=PODIUM-1.621
 p.extrude(geo,z,z,0x989f9f,m=STONE)
 g=geo.buffer(-1.55)
 panel=sh.orient_polygons(g.buffer(-1.327))
 inner=panel.buffer(-1.219)
 p.extrude(sh.orient_polygons(panel.difference(inner)),z+.024,z+.024,0xb9bdb6,m=STONE)
 p.extrude(sh.orient_polygons(panel.difference(panel.buffer(-.863))),z+.038,z+.038,0x8d9597,m=STONE)
 p.extrude(sh.orient_polygons(geo.buffer(-.061).difference(geo.buffer(-.331))),z-.023,PODIUM,0x8e9699,m=METAL)
 for j,x in enumerate(range(-1688,-1558,8)):
  for y in (3824.,3863.,3876.):
   a,b=p.local(x,y)
   if not g.contains(box(a-3.86,b-3.592,a+3.86,b+3.59)):continue
   p.block(a,b,z+.051,7.845,5.576,.101,0x7d898b,m=METAL)
   if j%4:
    vents(p,a,b,z+.107,5.922,3.882,1.083)
   else:
    p.block(a,b,z+.351,5.967,3.884,.568,0x75868f,m=METAL)
    for k in range(9):p.block(a-2.7+k*.67,b,z+.691,.132,3.791,.149,0xacb3ae,m=METAL)
 # Low glazed inspection strips and joints in the central service walk.
 for y in (3837.,3848.):
  for x in range(-1675,-1567,6):
   a,b=p.local(x,y)
   if not g.contains(box(a-3,b-3,a+3,b+3)):continue
   p.block(a,b,z+.041,5.937,5.762,.081,0xc2c1b8,m=STONE)
   p.block(a,b,z+.207,5.844,3.741,.288,0x73848b,m=METAL)
   for j in range(3):
    for side in (-1,1):
     p.block(a+(j-1.)*1.901,b+.916*side,z+.396,1.791,1.671,.077,0x425764,bulb(ICE,.038),GLASS)
 for y in (3815,3894):
  a,b=p.local(-1642.5,y)
  for j in range(7):
   x=a+j*5.317
   if not g.contains(Point(x,b).buffer(3.)):continue
   vents(p,x,b,z,4.658,3.334,.987)
def mall(doc,edges,base):
 p=Tower(SHAWAN,[MALL],base);raw=singleton(p.into(edges))
 p.section('商业裙楼 · 临街橱窗、卷面与弧形灯带')
 g=sh.segmentize(raw,4.5)
 pts,norm=profile(g)
 target=pts+np.array(p.xy)
 levels=[8.133,11.633,15.157,18.702,PODIUM]
 # Ground varies considerably along the mapped podium outline.
 # Window and mullion bases follow the original terrain, never float.
 for j,(a,b)in enumerate(outlines(g)):
  f=Face(p,a,b)
  z=min(f.foot(),f.foot(f.w/2),f.foot(-f.w/2))-1.49
  f.panel(0,0,(PODIUM+z)/2,f.w,PODIUM-z,0x465e6d,GLASS,bulb(ICE,.073))
  n=max(1,round(f.w/1.872))
  for i in range(n):
   u=(i-.5*n)*f.w/n
   f.post(u,.118,(PODIUM+z)/2,.127,.164,PODIUM-z,0x566975,METAL)
  if j%4==0:
   f.post(0,.208,(PODIUM+z)/2,.366,.246,PODIUM-z,0xa3afaa,MARBLE)
  for k,(h,t)in enumerate(zip([z,*levels[:-1]],levels)):
   if (j+31*k)%7 in (0,1,5):
    f.panel(0,.045,(h+t-.59)/2,f.w,t-h-.816,0x576b71,GLASS,bulb(TEA,.109 if k%3 else .191))
    f.panel(0,.066,t-1.55,f.w-.225,.118,0x92a19c,GLASS,bulb(TEA,.493))
   if k==0 and t-h>10.362:
    f.panel(0,.183,h+5.412,f.w,.185,0xc1c5bb,METAL)
 for i,z in enumerate(levels):
  v=target[:,0];n=target[:,1]
  distance=np.hypot(v+1618.,n-3808.)
  delta=1.223*np.exp(-(distance/18.3)**2)*np.cos((v+1633.4)/13.33-i*.839)
  if i==4:delta[:]=0.
  wave(p,pts,norm,delta,z)
 # Extend the roof to the inward side of the four connected towers.
 roofdeck(p,p.domain)
 p.section('主入口 · 挑檐与双旋转门')
 walls=[Face(p,a,b)for a,b in outlines(raw)]
 for k,goal in enumerate([(-1498,3810),(-1580,3891),(-1692,3766)]):
  f=min(walls,key=lambda f:length(goal,p.geo(f.x,f.y)))
  assert f.w>18.
  floor=f.foot()+.057
  entrance(f,11.69,floor,3.113,'世纪空间',2)
  canopy(f,floor+4.581,min(20.713,f.w*.811),4.352,2)
  flagstones(f,min(f.w*.828,22.9),5.535)
 p.add(doc,'沙湾 · 世纪空间商业裙楼',PODIUM,'施工方资料 · 5 层 · 保留原模型估高',
  '五层按施工方资料。原始楼体分区复合为一个商业底座，22.4 米沿用原模型的估高。曲面、入口和横向飘带按公开照片与效果图推定。',[SHELL,LIGHTS,ARCH],5,'retail','photo')
def build(doc):
 edges,angle,mid,base=geometry()
 for i,oid in enumerate(TWINS):
  p=Tower(SHAWAN,[oid],base)
  ribbon_floor(p,p.domain,PRIMARY,True,angle,mid,i)
  if i==0:bridge(p,angle,mid)
  p.add(doc,'沙湾 · 世纪空间'+('东北塔与空中连廊'if not i else'西南塔'),PRIMARY,
   '钢结构施工方资料 · 塔楼标高 243.9 米',
   '以沙湾四塔共同基面定位。48 至 51 层设悬挑结构，吊装记录显示连廊提升约 184 米，最大跨度 24 米。总层数有 61 与 65 两种口径，幕墙层带、桥面宽、灯光和机房按照片推定。',[SHELL,LIFT,ARCH,LIGHTS,REPORT,PARK],
   bridgeReference_m=[BRIDGE,24.,FRAME],levelReports=[61,65],siteGrade=base)
 for i,pair in enumerate(WEST):
  p=Tower(SHAWAN,pair,base)
  geo=singleton(p.into(shape(SHAWAN,pair[0],True)))
  ribbon_floor(p,geo,SECONDARY,False,angle,mid,11+i)
  p.add(doc,'沙湾 · 世纪空间西翼'+('南塔'if not i else'北塔'),SECONDARY,
   '项目资料 · 约 199.9 米',
   '将同一塔楼的外环和中央填充恢复为一个可选楼体。轮廓按地图，标高与项目资料相符，横向明框、楼层分格和塔冠为推定。',[ARCH,LIFT,LIGHTS,PARK],siteGrade=base)
 mall(doc,edges,base)
if __name__=='__main__':model(SHAWAN,build)
