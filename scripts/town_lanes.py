"""Luodai pedestrian paving, street drainage, threshold and shop amenities."""
from town_tulou import *
import random
from base import rect
A=Axis(375.9299,-9.24967,-.258)
def gate(doc):
 p=Site()
 g=B['c1642762']
 f=A.face(p,0.,0.,11.946,pi/2)
 z=grade(f.x,f.y)+.229
 p.section('老街上街东牌坊与两侧通道')
 p.extrude(g,z+3.827,z+4.271,0x6d432c,m=WOOD)
 crestline(p,g,z+4.273,0xb29877,angle=A.a+pi*.5,details=True)
 for u,v in [(-4.509,1.712),(-4.896,8.973),(-1.619,9.66)]:
  x,y=A.uv(u,v)
  pillar(p,x,y,grade(x,y)+.196,z+3.952-grade(x,y),.166,0x663122)
 for side in (-1,1):
  for out in (False,True):
   u=side*(5.447 if out else 2.974)
   a=f.foot(u)+.163
   cap=z+(4.788 if out else 7.171)
   f.box(u,0,a+.412,.933,1.112,1.198,0x756f64,STONE)
   f.box(u,0,a+.916,1.054,1.247,.191,0x918b7d,STONE)
   f.box(u,0,a+1.198,.761,.867,.439,0xb5ad98,STONE)
   f.box(u,0,av(cap,a+1.227),.517,.546,cap-a-1.185,0x773c28)
   for sign in (-1,1):
    q=A.face(p,0,u,1.,sign*pi*.5)
    q.box(0,.289,a+2.821,.359,.078,2.913,0x8a4224)
    q.panel(0,.338,a+2.847,.268,2.751,0x4f3223)
    for i in (-1,0,1):
     q.panel(0,.358,a+2.831+i*.915,.179,.431,0xad8b55)
    corbel(q,0,cap-.599,.921,True)
  h=f.span(side*4.205,3.079)
  h.box(0,0,z+4.157,3.083,.627,.574,0x672c1e)
  h.box(0,0,z+3.818,3.061,.494,.274,0x91532d)
  for v in (-.573,.571):light(h,0,v,z+3.241,.272)
  hall_roof(p,*h.xy(),3.971,2.887,h.angle,z+4.724,z+5.784,.244,True,False)
 h=f.span(0,6.589)
 h.box(0,0,z+5.719,6.617,.598,2.531,0x764029)
 h.box(0,0,z+4.406,6.917,.673,.302,0x5f2f21)
 h.box(0,0,z+6.816,6.962,.711,.239,0x653122)
 for sign in (-1,1):
  q=A.face(p,0.,0.,6.841,sign*pi*.5)
  spanning(q.span(0,6.024,.242),z+4.762,True)
  plate(q,'洛带古镇',z+5.791,4.572,1.236,.574,0x382a21,0xe6c07b,.423)
  for s in (-1,1):
   q.blade(s*2.762,z+3.496,s*1.945,z+4.391,.213,.122,0x864629)
   light(q,s*2.293,1.049,z+4.089,.341)
   corbel(q.span(s*1.187,1.054,.153),0,z+6.507,.766,False)
  q.box(0,.621,z+6.697,6.763,.521,.163,0xa06133)
 hall_roof(p,*f.xy(),8.656,4.171,f.angle,z+7.079,z+8.864,.269,True,True)
 HALLS['c1642762']=dict(node=GD_GATE,centre=A.uv(),pillar=A.uv(0,2.974),span_m=5.03)
 finish(p,doc,'c1642762','洛带 · 老街入口',1,'地图古镇牌坊点落在北边柱列。门架按老街轴线展开，旁侧遥感轮廓推演为入巷廊檐。牌坊比例、题字及瓦饰为参照照片的近似表现。',[osm(GD_GATE),ENTRY,LOCAL],
  roadspace=[*en(N[GD_GATE].x,N[GD_GATE].y),.337,.337,1,0])

def stations(line):
 points=np.asarray(line.coords)
 delta=np.diff(points,axis=0)
 normal=delta[:,::-1]*np.array([-1,1])/np.linalg.norm(delta,axis=1)[:,None]
 arrive=np.vstack([normal[0],normal])
 depart=np.vstack([normal,normal[-1]])
 shift=(arrive+depart)/(1+(arrive*depart).sum(axis=1)[:,None])
 for i,d in enumerate(delta):
  L=math.hypot(*d)
  # Miter the stone courses at each junction and clip excessively sharp turns.
  u,v=shift[i],shift[i+1]
  offset=abs(np.dot(v-u,d/L))
  w=min(1.,L/(offset*5.1))if offset>.1 else 1.
  start,end=points[i],points[i+1]
  def pt(k,s):return tuple((start+s*u*w)*(1-k/L)+(end+s*v*w)*k/L)
  yield L,pt
def course(p,line,is_main,width,seed):
 rng=random.Random(seed)
 palette=(0x928f86,0x85847e,0x929085,0x848483,0x7e817e,0x878477,0x908d84,0x9a9386)
 def field(a,b,c,d,h,col,m=STONE):
  corners=(pt(a,c),pt(a,d),pt(b,d),pt(b,c))
  # Slice only the few long strips and pavers crossing a terrain triangle.
  # Straight interpolation between distant endpoints can bury a drain on a rise.
  def cell(x,y):
   e,n=en(x,y)
   i,j=(e-ORIGIN['west'])/32.,(ORIGIN['north']-n)/32.
   return int(i),int(j),int(i+j)
  if len({cell(x,y)for x,y in corners})==1:quad(p,*corners,h,col,m)
  else:paving(p,Polygon(corners),h,col,m)
 for length0,pt in stations(line):
  length=length0-.008
  n=max(1,round(length/1.628))
  if length<.082:continue
  for s in (-1,1):
   side=2.39 if is_main else width*.5
   if is_main:
    # Narrow edge drains have a dark stone bed. They are deliberately
    # shallow and include frequent covered lengths for crossing.
    field(0,length,s*2.382,s*2.886,.196,0x494f4b)
    for j in range(n):
     a=j*length/n+.009;b=(j+1)*length/n-.009
     field(a,b,s*2.369,s*2.566,.221,0xaaa393)
     field(a,b,s*2.748,s*2.895,.211,0xaba190)
     if rng.random()<.389:field(a,b,s*2.533,s*2.786,.207,0x8f897e)
     field(a,b,s*2.904,s*3.973,.201,rng.choice(palette))
   else:
    field(0,length,s*(side-.228),s*side,.182,0x847b6c)
  inner=2.354 if is_main else width*.5-.233
  # Staggered 80 cm stone courses. Each slab follows the actual local slope.
  rings=max(2,round(2*inner/.794))
  for j in range(rings):
   v0=inner*(2*j/rings-1)+.011;v1=inner*(2*(j+1)/rings-1)-.011
   k=.013
   while k<length-.046:
    a=k;b=min(length-.013,k+rng.uniform(1.071,1.857)*(.547 if j%2==1 and k<.1 else 1.))
    field(a,b,v0,v1,(.203 if is_main else .181)+rng.uniform(0,.003),rng.choice(palette),WALK)
    k=b+.023
def shifted():
 # Keep the two inferred entrance trees. Their original crowns intersect
 # the gate and sign. Move them only while this place overlay is visible.
 openings=[];planting=[];shifted=[]
 targets={4206:(2.367,7.367),4500:(1.472,-6.973)}
 routes=sh.union_all([ROADS,*(LineString(t)for t in ROUTES.values())])
 for key,idx,i,j,_,h,r,s in DATA['trees']:
  west,_,_,north=rect(*map(int,key.split('_')))
  x=west+.2*i-CENTER[0];y=north-.2*j-CENTER[1]
  assert Point(x,y).distance(routes)>.658,(key,idx,x,y)
  if key=='6_-1' and idx in targets:
   a,b=A.uv(*targets[idx])
   assert Point(a,b).distance(ALL)>1.28 and Point(a,b).distance(routes)>4.
   openings.append([*en(x,y),.213,.213,1,0])
   planting.append([*en(a,b),BASE+grade(a,b)+.114,h*.1,.05*(r&255),0,s&255])
   shifted.append(dict(key=key,idx=idx,old=[x,y],placed=[a,b],dist=round(math.hypot(x-a,y-b),3)))
 assert len(planting)==2
 HALLS['c1642762']['trees']=shifted
 return openings,planting
def roadside(doc):
 p=Site()
 p.section('推演的路边坐凳、盆竹与挑灯')
 sidewalks=sh.union_all([ROADS,*(LineString(t)for t in ROUTES.values())])
 obstacles=sh.STRtree([Point(int(k.split('_')[0])*4096-2048+.2*i-CENTER[0],
                          int(k.split('_')[1])*4096+2048-.2*j-CENTER[1]) for k,_,i,j,*_ in DATA['trees']])
 used=[]
 for j in range(63):
  line=W[LOWER if j<37 else UPPER]
  t=(j+.694 if j<37 else j-36.496)*15.69
  if t>line.length:continue
  x,y=line.interpolate(t).coords[0]
  dx,dy=line.interpolate(t+.731).coords[0]
  a=math.atan2(dy-y,dx-x)
  if (j*7)%5<=1:a+=pi
  f=Face.axis(p,x,y,2.5,a).span(0,2.5,-3.347)
  center=Point(f.x,f.y)
  if center.distance(ALL)<1.488 or center.distance(sidewalks)<2.864:continue
  if len(obstacles.query(center,predicate='dwithin',distance=1.59)):continue
  if abs(f.foot(-.93)-f.foot(.93))>.176:continue
  if j%4==0:
   column(f,0,0,f.foot()+.135,f.foot()+3.19,TIMBER[1],.148)
   f.box(0,.257,f.foot()+3.224,.176,1.182,.146,TIMBER[0])
   f.box(0,0,f.foot()+3.374,.613,.589,.171,TILE,CLAY)
   light(f,0,.733,f.foot()+2.661,.189,0)
  else:
   bench(p,f.x,f.y,f.foot()+.179,f.angle,w=1.712)
   bx,by=f.xy(-1.173,.021)
   if j%3:bamboo(p,bx,by,grade(bx,by)+.196,1.354,201+j,3)
  used.append((f.x,f.y))
 p.finish(doc,'洛带 · 木凳、木架和盆竹',(-12.,-17.),source='photo',oid='luodai-furniture',estimated=True,use='landmark',
   links=[LOCAL,FORM],detailText='沿街设施按体验需求避开门洞和中心线摆放，不是实测位置。',fixtures=len(used))
def lanes(doc):
 gate(doc);openings,planting=shifted()
 p=Site()
 main=LineString([*W[LOWER].coords,*list(W[UPPER].coords)[1:]])
 p.section('老街、巷道与连接门前的青石铺地')
 strips=[]
 for i,(o,line)in enumerate(PATHS.items()):
  if o in MAIN:continue
  width=5.189 if o==JIANG else 2.497 if o in (BEI,ZHONG,'w478058858')else 3.497
  strips.append(line.buffer(width*.5+.043,join_style='mitre'))
  course(p,line,False,width,1072+i)
 paving(p,sh.union_all(strips),.153,0x635f55)
 paved=main.buffer(4.,cap_style='flat',join_style='mitre')
 paving(p,paved,.191,0x575950)
 apron=main.buffer(7.63,cap_style='flat',join_style='mitre')
 paving(p,apron-(ALL|paved),.142,0x999080)
 p.section('老街长条石板与双边石沟')
 course(p,main,True,8.,88311)
 p.finish(doc,'洛带 · 上下街与巷道',(-8.,-14.),groundonly=True,openings=openings,planting=planting,links=[LOCAL,LANES,FORM,*map(osm,PATHS)],
   detailText='按九条地图步道放样。老街约八米宽，局部受已有房屋轮廓约束，巷口尺度、排水沟、石料和铺装为参考性推演。')
 roadside(doc)
