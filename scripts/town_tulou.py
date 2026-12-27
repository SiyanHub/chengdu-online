"""Four-storey circular museum. Keep OSM roof rings and source-supported dimensions separate."""
from town_halls import *
T=Axis(77.202,-241.893,-.211)
INNER_AXIS=Axis(77.25,-243.08,0.)
INNER_PIC='https://www.sohu.com/a/457712120_230950'
def ring_pos(A,t,r):
 return A.uv(sin(t)*r,cos(t)*r)
def segment(p,A,a,b,r,inward=True):
 ends=[ring_pos(A,a,r),ring_pos(A,b,r)]
 if not inward:ends.reverse()
 return Face(p,*ends)
def ring_strip(p,A,a,b,r,w,h1,h2,c,m):
 def pt(t,k,h):return (*ring_pos(A,t,k),h)
 p.q(pt(a,r,h1),pt(b,r,h1),pt(b,w,h2),pt(a,w,h2),c,BLANK,m)
def lampion(p,x,y,z):
 # Suspended silk lamp in the three upper galleries.
 bright=bulb((1.,.135,.033),1.594)
 p.revolve(x,y,[(z-.257,.114),(z-.143,.224),(z+.137,.224),(z+.257,.114)],0xc02518,bright,0,N=7)
 p.pipe((x,y,z+.228),(x,y,z+.291),.136,0x75301e,m=WOOD,N=6)
 p.pipe((x,y,z+.264),(x,y,z+.682),.015,0x463124,m=WOOD,N=4)
 p.pipe((x,y,z-.468),(x,y,z-.237),.031,0xb34e27,m=WEAVE,N=4)
def inner_hall(doc):
 A=INNER_AXIS;p=Site()
 g=B[INNER];z=origin_grade(g)
 p.section('中心廊屋、敞口和环形小瓦')
 paving(p,g,.263,0xa89475)
 # Keep a walkable opening following the mapped C-shaped internal ring.
 p.extrude(g,z+3.19,z+3.432,0x745237,m=WOOD)
 x0,x1=radians(-24.),radians(276.)
 for i in range(18):
  a=x0+(x1-x0)*i/18;b=x0+(x1-x0)*(i+1)/18
  q=segment(p,A,a,b,7.147,False)
  for r in (4.578,7.129):
   f=segment(p,A,a,b,r,r<6)
   f.box(0,0,z+3.088,f.w+.067,.198,.233,0x63371f)
   column(f,-f.w/2,0.,f.foot(-f.w/2)+.173,z+3.19,0x753924,.177)
   if i==17:column(f,f.w/2,0.,f.foot(f.w/2)+.173,z+3.19,0x753924,.177)
   if r>6:
    f.box(0,0,z+2.724,f.w,.176,.581,0x6d301f)
    for j in range(6):
     u=f.w*((j+.5)/6-.5)
     f.blade(u-.114,z+2.719,u,z+2.919,.029,.102,0xc49853)
     f.blade(u,z+2.919,u+.114,z+2.719,.029,.102,0xc49853)
    if i not in(0,1,3,7,8,12,16,17):
     lattice(f.span(0,f.w-.194),q.foot()+.229,0x78452c,False,i,True)
   elif i in(2,5,10,13,15):bench(p,f.x,f.y,q.foot()+.229,f.angle,w=f.w-.23)
  for r in (3.57,8.139):
   ring_strip(p,A,a,b,r,5.875,z+3.221,z+4.636,0x424744,CLAY)
   ring_strip(p,A,a,b,r,5.875,z+3.018,z+4.492,0x593625,WOOD)
   ring_strip(p,A,a,b,r,r,z+3.018,z+3.244,0x636459,CLAY)
   for j in range(3):
    t=a+(b-a)*j/3
    p.beam((*ring_pos(A,t,r),z+3.253),(*ring_pos(A,t,5.875),z+4.665),.087,.055,0x606665,m=CLAY)
  segment(p,A,a,b,5.875).box(0,0,z+4.708,q.w*.86,.239,.218,RIM,CLAY)
  if i%3==0:light(q,0,.238,z+2.397,.187)
  if i==1:plate(q,'客家',z+2.706,1.6,.497,.161,0x483123,0xe9bc63,.293)
 trace('inner-pavilion',[ring_pos(A,radians(-55.),r)for r in (10.38,6.642,3.323,.072)])
 finish(p,doc,INNER,'洛带 · 博客楼中央廊屋',1,'保留地图上带缺口的内环，参考照片推演为一层环形廊屋。柱距、开口细部和陈设为体验性布置。',[INNER_PIC,SCOL])
def tulou(doc):
 p=Site();A=T;g=B[TULOU]
 roof=max(sh.get_parts(g),key=lambda q:q.area)
 x,y=A.uv()
 z=grade(x,y)+.245
 cap=z+15.443
 n=48
 dt=2*pi/n
 base=min(elevations(g))-.447
 p.section('土色外墙、石脚和高窗')
 paving(p,Polygon(roof.exterior),.244,0xab9476)
 # Two nested walls. The mapped outer roof averages ~60m across, the published diameter is 52m.
 # Keep the former for eaves and use the latter at the wall.
 for i in range(n):
  a,b=dt*i,dt*(i+1)
  front=i in (0,n-1)
  outer=segment(p,A,a,b,26.,False)
  low=z+4.824 if front else base
  shade=(0xc6a278,0xc5a377,0xc29f74,0xc4a074)[i%4]
  outer.panel(0,0,av(low,cap),outer.w+.019,cap-low,shade,0)
  if not front:
   outer.strip(0,.124,av(base,z+1.832),outer.w+.083,.159,z+1.832-base,0x85786b,STONE)
   outer.strip(0,.211,z+1.809,outer.w+.057,.263,.144,0x685e51,STONE)
   for j in range(3):
    outer.panel(0,.021,z+3.792*(1+j),outer.w,.067,0xb0906a,0)
  if not front:
   for k in range(3):
    v=z+5.233+3.823*k
    if k==0 and i%2:continue
    width=1.059 if k>0 else .763
    outer.panel(0,.046,v+.687,width+.207,1.609,0x473629,0)
    outer.panel(0,.079,v+.687,width-.05,1.342,0x344543,WINDOW,bulb(TEA,.071 if (i+k)%3 else .166))
    for s in (-1,0,1):outer.panel(s*width*.267,.118,v+.692,.066,1.421,0x704628)
    outer.strip(0,.209,v-.079,width+.38,.281,.151,0x816349)
  outer.strip(0,.24,cap-.334,outer.w+.133,.49,.418,0x6b4730)
  for k in range(3):
   u=outer.w*(k-1)*.32
   outer.box(u,.781,cap-.191,.137,1.651,.149,0x71452b)
  # Layers of dark grey tiles. Eave sampled at the existing roof polygon.
  for r in (12.568,):
   ring_strip(p,A,a,b,r,21.143,z+15.367,z+18.607,0x52534f,CLAY)
   ring_strip(p,A,a,b,r,21.143,z+15.173,z+18.253,0x5c3c2d,WOOD)
   ring_strip(p,A,a,b,r,r,z+15.157,z+15.387,0x5f5e57,CLAY)
  def radius(t):
   line=LineString([A.uv(),ring_pos(A,t,33.)])
   hit=sh.intersection(line,roof.exterior)
   return hit.distance(Point(A.uv()))
  ra,rb=radius(a),radius(b)
  def rquad(h1,h2,c,m):
   p.q((*ring_pos(A,a,ra),h1),(*ring_pos(A,b,rb),h1),(*ring_pos(A,b,21.143),h2),(*ring_pos(A,a,21.143),h2),c,BLANK,m)
  rquad(z+14.673,z+18.607,TILE,CLAY)
  rquad(z+14.487,z+18.32,0x654830,WOOD)
  q=Face(p,ring_pos(A,b,rb),ring_pos(A,a,ra))
  q.strip(0,0,z+14.556,q.w+.085,.167,.256,0x535650,CLAY)
  segment(p,A,a,b,21.143).box(0,0,z+18.672,3.037,.491,.256,0x60615b,CLAY)
  for j in range(6):
   t=a+dt*j/6.
   for r,height in ((12.564,15.395),(ra+(rb-ra)*j/6,14.704)):
    p.beam((*ring_pos(A,t,r),z+height),(*ring_pos(A,t,21.171),z+18.627),.078,.061,0x686a65,m=CLAY)
  # Interior storefronts and floors inside the ring.
  inner=segment(p,A,a,b,16.788)
  h=z+4.217 if front else base
  inner.panel(0,0,av(h,z+16.971),inner.w+.046,z+16.971-h,0x835035,WOOD)
  for k in range(4):
   lowZ=z+3.788*k
   if not k and front:continue
   if not k:
    lattice(inner.span(0,inner.w-.181),inner.foot()+.23,0x633d24,i%3==0,i,True)
    inner.box(0,0,lowZ+2.784,inner.w+.139,.273,.292,0x81442a)
   else:
    f=inner.span(0,inner.w-.294)
    f.panel(0,.068,lowZ+1.891,f.w,2.475,0x3e4441,WINDOW,bulb(TEA,.114 if i%4 else .067))
    for u in (-.38,0,.38):f.panel(u*f.w,.097,lowZ+1.859,.084,2.49,0x683d27)
    f.panel(0,.099,lowZ+2.782,f.w,.129,0x683d27)
   inner.post(-inner.w*.487,.214,lowZ+1.493,.131,.187,3.728,0x54321f)
   ring_strip(p,A,a,b,13.271,17.091,lowZ+3.612,lowZ+3.612,0x72412a,WOOD)
   ring_strip(p,A,a,b,13.271,17.091,lowZ+3.793,lowZ+3.793,0x855438,WOOD)
   q=segment(p,A,a,b,13.27)
   q.box(0,0,lowZ+3.674,q.w+.052,.203,.384,0x69351f)
   q.panel(0,.117,lowZ+3.741,q.w,.045,0xbf914c)
 p.section('四层排柱、回廊、栏杆与挑灯')
 for i in range(24):
  a=dt*(2*i-1);b=a+dt*2
  q=segment(p,A,a,b,13.623)
  x,y=ring_pos(A,a,13.623)
  floor=grade(x,y)+.237
  p.pipe((x,y,floor),(x,y,z+15.47),.152,0x6e3421,m=WOOD,N=8,r2=.123)
  p.revolve(x,y,[(floor,.284),(floor+.142,.281),(floor+.258,.217),(floor+.384,.17)],0x999189,BLANK,STONE,N=8)
  q.box(0,0,z+15.247,q.w+.127,.282,.283,TIMBER[0])
  for k in range(4):
   a0=z+k*3.788
   q.box(-q.w*.49,-1.561,a0+3.497,.212,3.811,.287,0x60331f)
   q.strip(0,.198,a0+3.179,q.w,.227,.197,0x83492b)
   for s in (-1,1):q.blade(s*q.w*.468,a0+2.635,s*q.w*.337,a0+3.163,.092,.214,0x974f2b)
   if k:
    q.box(0,.147,a0+.945,q.w+.109,.14,.119,0x653a26)
    q.box(0,.143,a0+.391,q.w,.114,.082,0x723d26)
    for j in range(10):
     u=q.w*((j+.5)/10-.5)
     q.panel(u,.173,a0+.482,.091,.856,0x7a462b)
   x,y=q.xy(0,.578)
   if k:lampion(p,x,y,a0+2.576)
   elif i:
    light(q,0,.51,a0+2.523,.194,0)
   for side in (-1,1):
    q.box(side*q.w*.478,.132,a0+3.117,.35,.579,.226,0x874531)
    q.box(side*q.w*.478,.133,a0+3.224,.482,.66,.066,0x9b6540)
 p.section('北侧入楼、深门洞与招牌')
 cx=26*cos(dt)
 front=A.face(p,0,cx,6.957,pi)
 back=A.face(p,0,16.788*cos(dt),4.55)
 doorway(front,z,6.959,5.382,4.246,4.443,.423,0x997c58,base=base)
 for side in (-1,1):
  q=Face(p,A.uv(2.176*side,cx),A.uv(2.176*side,16.525))
  q.box(0,0,av(base,z+4.957),q.w+.076,.214,z+4.957-base,0x885537)
  for vv in (cx,16.672):column(A.face(p,0,vv,5.2),side*2.234,0,A.z(2.29*side,vv)+.093,z+4.487,0x733620,.287,True)
  light(front,side*3.157,.773,z+4.119,.306)
 front.band(z+5.284,.591,.337,0x603620,.576)
 front.band(z+5.467,.761,.129,0x966443,.699)
 plate(front,'博客樓',z+5.222,3.759,1.071,.974,0x392d22,0xeabc65,.49)
 alley_canopy(front.span(0,9.224),z+6.366,2.276,.564,True)
 soffit(A,p,0,16.781,25.771,z+4.374,4.373,5)
 front.box(0,-4.717,z+4.641,4.458,9.793,.554,0x754726)
 back.band(z+4.132,.587,.363,0x805337,.391)
 # Accessible paving from Fengyi lane via the mapped square and ring path.
 foyer=LineString([*W['w593116290'].coords[::-1],A.uv(0,26.)])
 paving(p,foyer.buffer(2.097),.229,0x918270)
 entrance=[W[FENG].coords[0],*W['w593116290'].coords[::-1],*A.points((0,29.841),(0,19.476),(0,10.641))]
 trace('museum',entrance)
 trace('gallery',[ring_pos(A,i*dt,14.831)for i in range(49)])
 trace('ring',[ring_pos(INNER_AXIS,i*dt,10.279)for i in range(49)])
 HALLS[TULOU]=dict(diameter_m=52.,height_m=18.8,axis=[*T.uv(),T.a],outer_eave_m=round(roof.exterior.length/pi,3),inner_eave_m=round(roof.interiors[0].length/pi,3),study_gate=A.uv(0,cx))
 finish(p,doc,TULOU,'洛带 · 博客楼',4,'按公开直径五十二米、总高十八点八米和地图四层重建。外缘图廓约六十米，解释为挑檐。主入口、外墙线、栏杆、门窗及内廊由照片和道路推定。',[SCOL,MUSEUM,INNER_PIC])
 inner_hall(doc)
