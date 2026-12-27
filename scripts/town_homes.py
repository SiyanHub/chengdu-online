"""Luodai residential massing, shop rooms and inferred Hakka skywells."""
from town_goods import *
HOUSES={home(i)for i in (405,423,424,427)}
ROOMS={home(i) for i in (344,366,374,377,382,402,403,404,407,412,421,428,432,436,438)}
SIGNS={344:'茶铺',366:'布行',374:'米行',377:'竹编',382:'糕点',402:'供销社饭店',403:'杂货铺',
 404:'水磨凉粉',407:'木作',412:'糖画',421:'盖碗茶',428:'豆花',432:'酒坊',436:'小吃',438:'茶铺'}
RESERVED=HOUSES|ROOMS|SPECIAL
def facing(g,p,road=ROADS):
 options=[]
 for f in frames(p,g,1.51):
  cr=Point(f.xy()).distance(road)
  if Point(f.xy(0.,.583)).distance(road)>cr-.191:continue
  options.append((cr-min(f.w,21.)*.112,f))
 if not options:return None
 return min(options,key=lambda t:t[0])[1]
def normal(p,doc,oid,geom=None,kind=None):
 g=B[oid]if geom is None else geom
 seed=int(oid[1:])
 a=frames(p,g,2.11)
 ls=levels(oid)
 if kind=='wings':ls=1
 wall=TONES[(seed*19+1)%len(TONES)]
 mat=BRICK if oid.startswith('c')or seed%4==0 else 0
 s=top_grade(g)
 roof=s+3.606+2.952*(ls-1)
 bottom=min(elevations(g))-.262
 p.section('石基、街屋与山墙')
 # Cases where small remote sensing roofs cross the mapped lane. Keep
 # the original eave above a passage without deleting the source feature.
 if g.distance(ROADS)<.281:
  assert oid.startswith('c')
  path=ROADS.buffer(1.344,cap_style='square',join_style='mitre')
  p.extrude(g-path,bottom,roof,wall,m=mat)
  p.extrude(g&path,s+2.951,roof,TIMBER[seed%5],m=WOOD)
  COVERED.append(oid)
 else:p.extrude(g,bottom,roof,wall,m=mat)
 crestline(p,g,roof,wall,scaled(TILE,.91+.037*(seed%5)),details=g.distance(OLD)<8.)
 p.section('排铺、挑檐与木格')
 for j,f in enumerate(a):
  if f.w<2.152:continue
  x,y=f.xy()
  dist=Point(x,y).distance(ROADS)
  near=Point(f.xy(0,.764))
  facing_road=near.distance(ROADS)<dist-.32
  if near.distance(ALL)<.222 or (not facing_road and dist>29.):continue
  base=grade(x,y)+.194;cap=roof-2.952*(ls-1)
  if facing_road and dist<12.64 and f.w>3.842 and oid not in COVERED:
   main=Point(x,y).distance(OLD)<8.27 and not oid.startswith('c')
   label=None
   if main and seed%3==2 and f.w>6:label=('草鞋','客家小吃','酒坊','粗粮','竹器','豆干','茶馆')[seed%7]
   timber_front(f,base,cap,roof,seed,ls,main and f.w<24.,0.,label)
  else:
   if sline(f).distance(ROADS)<.773:continue
   f.band(base+.363,.136,.723,0x757265,.096,STONE)
   f.band(roof-.18,.233,.18,TIMBER[seed%5],.218)
   n=max(1,round(f.w/5.729))
   for i in range(n):
    u=f.w*((i+.5)/n-.5)
    q=f.span(u,min(1.729,.627*f.w/n))
    if i%4!=0 or n>1 or dist<11.:
     if dist<16.4:fret(q,q.foot()+1.419,1.266,TIMBER[seed%5],.09)
     else:q.panel(0,.083,q.foot()+2.088,q.w,1.201,0x474d4b,WINDOW,bulb(TEA,.051))
    if ls>1:q.panel(0,.056,roof-1.361,q.w,1.433,0x3d4a4a,WINDOW,bulb(TEA,.052+.013*(i%3)))
    if dist<18.:f.post(u+.473*f.w/n,.142,av(base,roof),.134,.137,roof-base+.166,TIMBER[seed%5])
 if geom is not None:return
 title='老街排屋'if g.distance(OLD)<9 else '巷内民居'
 text='依据轮廓、街道位置和洛带建筑研究估计一至二层。门窗、院落用途、店名与细节均为场景推演。'
 if oid in COVERED:
  title='檐下通路'
  text='小型遥感轮廓与地图步道相交，保留原顶面，临时解释为可通行檐廊。未确认建筑身份。'
 finish(p,doc,oid,'洛带 · '+title,ls,text)
def entry_frame(oid,p):
 g=B[oid]
 f=facing(g,p,OLD)
 assert f is not None,oid
 axis=Axis(f.x,f.y,f.angle)
 l,b,r,d=axis.inverse(g).bounds
 assert abs(b)<.047 and abs(l+r)<.493,(oid,(l,b,r,d))
 start=nearest_points(OLD,Point(f.xy()))[0].coords[0]
 return g,f,axis,f.w,d,start
def pier(s,u,v,h,z,c=CHESTNUT):
 s.box(u,v,av(z,h),.184,.192,h-z,c)
 s.box(u,v,z+.197,.288,.264,.437,0x77776a,STONE)
 s.box(u,v,h-.241,.382,.307,.326,0x613d2a)
def stairs(p,A,level):
 # Actual walkable risers and a landing. The top joins the rear gallery.
 n=20;x=5.236;y=6.336
 z0=A.z(x,y)+.224
 step=(level-z0)/n
 assert .119<step<.226,step
 p.section('楼梯踏板与二层挑廊')
 t=A.face(p,0,0,24.)
 for i in range(n):
  z=z0+(i+1)*step
  v=y+.2985*(i+.5)
  t.box(x,-v,z-.089,1.638,.299,.177,0x845632)
  t.box(x,-v+.145,z-.026,1.67,.049,.051,0xad7a45)
  if i%3==0:
   for u in (x-.827,x+.823):t.box(u,-v,z+.364,.073,.074,.889,0x5b402e)
 for u in (x-.827,x+.823):
  for h,c in ((.847,0x714831),(-.191,0x4d3226)):
   p.beam((*A.uv(u,y-.014),z0+h),(*A.uv(u,y+.2985*n),level+h),.094,.09 if h>0 else .243,c,m=WOOD)
 t.box(.041,-13.207,level-.129,12.681,1.873,.258,0x67452c)
 for i in range(26):
  t.box((i-12.5)*.475,-13.224,level-.016,.46,1.842,.053,0x905c37)
 fence(A.face(p,-.926,12.296,10.378),level,0x543d2a)
 for u in (-6.178,6.224):
  fence(A.face(p,u,13.15,1.716,pi/2),level,0x583a28)
 trace('loft',A.points((0,5.578),(x,5.583),(x,13.172),(-3.842,13.172)))
def courtyard_home(doc,oid):
 p=Site()
 g,f,A,w,d,start=entry_frame(oid,p)
 seed=int(oid[-3:])
 tall=levels(oid);stairs_on=oid==home(405)
 z=top_grade(g);floor=z+3.233
 cap=z+3.678+(tall-1)*3.145
 width=12.89 if stairs_on else w*.497
 front=4.621 if stairs_on else d*.294;rear=14.184 if stairs_on else d*.732
 opening=3.234 if stairs_on else 2.377
 p.section('上下堂、左右厢房与天井')
 yard=A.rect(-width*.5,front,width*.5,rear)
 assert g.covers(yard)
 body=g-yard
 passage=A.rect(-opening*.5,-.464,opening*.5,front+.51)
 col=TONES[seed%6]
 p.extrude(body-passage,min(elevations(g))-.134,cap,col,m=0)
 p.extrude(body&passage,floor-.382,floor-.214,0x5d4032,m=WOOD)
 p.extrude(body&passage,floor-.214,cap,col,m=0)
 paving(p,g,.215,0x939181,WALK)
 paving(p,yard,.233,0xa19c8c,STONE)
 for u in (-opening*.5,opening*.5):
  t=A.face(p,u,front*.5,front,pi/2*(1 if u<0 else -1))
  t.band(floor-.549,.151,.178,CHESTNUT,.114)
  for s in (-1,1):t.post(.468*front*s,.087,av(floor,z),.181,.123,floor-z+.293,0x684831)
  lantern(p,*t.xy(0,.21),floor-.795,.135,1.,2,.318)
 frontmask=A.rect(-w,front-.001,w,front+rear-front+.001)
 for h in pieces(body-frontmask):
  crestline(p,h,cap,col,angle=A.a,extend=.542,details=True)
 for h in pieces(body&frontmask):
  crestline(p,h,cap-.276,col,angle=A.a+pi/2,extend=.493,details=True)
 p.section('三开间格扇与下堂入口')
 timber_front(f,f.foot()+.197,z+3.343,cap,seed,tall,True,opening)
 for side in (-1,1):
  f.box((opening*.5+.166)*side,.173,z+1.368,.16,.176,2.69,0x8e3728,WOOD)
  f.panel((opening*.5+.166)*side,.265,z+1.434,.118,2.214,0xb5452b)
  if not stairs_on:
   words=('门前山色好'if side>0 else '檐下燕声新')
   for j,t in enumerate(words):
    tx=(opening*.5+.166)*side
    f.print(t,tx,.286,z+2.143-j*.352,.179,.225,0xe3ba73,bulb(TEA,.147),690,0,'serif',.011)
 f.box(0,.168,z+2.906,opening+.238,.126,.309,0x55372b)
 for s in (-1,1):f.box(s*.819,.263,z+2.932,.184,.219,.16,0x91683d)
 p.section('天井灰砖、回廊与晾晒竹具')
 for side in (-1,1):
  edge=A.face(p,side*width*.5,(front+rear)*.5,rear-front,pi/2 if side<0 else -pi/2)
  for j in range(3):
   q=edge.span(edge.w*(j-1)/3,edge.w/3-.239)
   if stairs_on and side>0:
    fret(q,cap-2.439,1.626,WALNUT,.117,True)
    continue
   lattice(q,q.foot()+.228,WALNUT,j==1,seed,True)
   if tall==2:fret(q,cap-2.367,1.631,CHESTNUT,.106,True)
   edge.post((j-1.5)*edge.w/3,.144,av(edge.foot(),cap),.16,.177,cap-edge.foot(),WALNUT)
  if not stairs_on or side<0:alley_canopy(edge,z+3.552,1.122,.437)
 rear_f=A.face(p,0,rear,width)
 for j in range(3):
  q=rear_f.span((j-1)*width/3,width/3-.389)
  lattice(q,q.foot()+.217,CHESTNUT,j==1,seed,True)
  if tall==2:fret(q,cap-2.721,1.861,WALNUT,.06,True)
  u=(j-1.5)*width/3
  if not stairs_on or u<3.73:
   pier(rear_f,u,1.71 if stairs_on else .82,cap-.089,rear_f.foot(u,1.)+.22)
 for t in (-1,1):
  lantern(p,*rear_f.xy(t*width*.273,1.086),z+2.494,.182,1.,0,.433)
  f2=A.face(p,t*(width+opening)*.251,front,(width-opening)*.45,pi)
  lattice(f2,f2.foot()+.222,CHESTNUT,False,seed,False)
  if tall>1:fret(f2,cap-2.444,1.588,CHESTNUT,.098)
  rear_f.box(t*1.085,.176,z+1.443,.148,.093,2.11,0x8b2d1e)
  if stairs_on:
   for j,t0 in enumerate('春风盈小院'if t>0 else '竹影上西楼'):
    rear_f.print(t0,t*1.085,.243,z+2.121-j*.334,.139,.184,0xf2bf73,bulb(TEA,.171),700,0,'serif',.007)
 if stairs_on:
  stairs(p,A,floor)
  fitting(f,f.foot()+.208,opening)
  breezeway(p,A,front,opening,z,cap)
  for i in (-1,0,1):lantern(p,*rear_f.xy(i*3.304,1.473),cap-1.137,.217,1.,0,.682)
 else:alley_canopy(rear_f,z+3.406,1.035,.461)
 tx,ty=A.uv(-width*.274,rear-1.349)
 bamboo(p,tx,ty,grade(tx,ty)+.24,2.032,seed,3)
 if width>7.236:
  tx,ty=A.uv(-width*.273,front+.843)
  bench(p,tx,ty,grade(tx,ty)+.246,A.a,w=1.629)
 # A small masonry drain at the low edge, separate from the walking lane.
 h=A.face(p,-width*.341,(front+rear)*.5,1.246)
 h.box(0,0,h.foot()+.26,1.137,.356,.062,0x60625c,STONE)
 for i in range(8):h.panel((i-3.5)*.131,.181,h.foot()+.263,.061,.045,0x373735)
 a,b=A.uv(0,(front+rear)*.5)
 p.luminaire(a,b,grade(a,b)+.268,4.287,.26,0)
 p.luminaire(f.x,f.y,f.foot()+.264,3.953,.311,0)
 plateau=A.uv(0.,(front+rear)*.5)
 trace(oid+'-court',[start,A.uv(0,-1.181),A.uv(0,.62),plateau,A.uv(0,rear-1.46)])
 VOIDS[oid]=dict(outline=sh.to_wkt(yard,rounding_precision=3),area=round(yard.area,2),floor=tall,stairs=stairs_on)
 finish(p,doc,oid,'洛带 · '+('天井楼廊'if stairs_on else '客家民居'),
  tall,'按原图外框推演上下堂、两厢和中间采光天井。门洞、内部隔断、楼梯和家具为体验场景，未进行户内测绘。')
