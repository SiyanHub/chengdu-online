"""Guangdong and Jiangxi guild halls. Axes approximate edges of the original plans."""
import math
from town_shop import *
G=Axis(224.148,-43.153,.179)
J=Axis(-129.661,-5.662,-.535)
GD_PIC='https://ishare.ifeng.com/c/s/7lCSeGa2xzU'
JX_PIC='https://travel.sina.com.cn/news/2009-07-09/101294334.shtml'
def pass_under(p,g,door,z,cap,c=ECRU,angle=None):
 # Allow pedestrian passage while following the three old eave rings.
 p.extrude(g-door,min(elevations(g))-.271,cap,c,m=0)
 p.extrude(g&door,z,z+.217,0x663b23,m=WOOD)
 p.extrude(g&door,z+.217,cap,c,m=0)
 crestline(p,g,cap,c,angle=angle,extend=.417,ridgeCap=2.01,details=True)
def light(f,u,v,z,r=.199,kind=0):
 x,y=f.xy(u,v)
 lantern(f.p,x,y,z,r,1.,kind,.368,a=f.angle)
 f.p.luminaire(x,y,grade(x,y)+.274,3.671,.352,0)
def fire(f,z,span=1.):
 # Abstract four lobes of the high stucco fire wall with a raised middle crest.
 l=f.w*.5
 pts=[]
 for i in range(57):
  k=abs(i-28)/28
  h=(-.211+1.883*math.exp(-k*k*19)+.323*math.exp(-((k-.192)*17)**2)
    +1.372*math.exp(-((k-.514)*8.76)**2)+.956*math.exp(-((k-.831)*12)**2)+.737*math.exp(-((k-.992)*21)**2))
  pts.append((l*(i/28-1),z+h*span))
 f.curve(Polygon([(-l,z-1.196),*pts,(l,z-1.196)]),-.304,.361,0xebe4d3,0)
 for a,b in zip(pts,pts[1:]):
  f.p.beam(f.xyz(a[0],-.104,a[1]),f.xyz(b[0],-.104,b[1]),.468,.148,0x4f514f,m=CLAY)
  f.blade(a[0],a[1]-.187,b[0],b[1]-.187,.063,.078,0x777469,STONE)
 for u in (-l,l):
  f.box(u,0,z+.667*span,.396,.481,.433,0xcecab9,STONE)
  f.box(u,0,z+.992*span,.561,.574,.119,TILE,CLAY)
def incense(f,z,w=3.43,text=None,lighted=True):
 # Gate surround with real opening, threshold and carved jambs.
 for side in (-1,1):
  a=side*(w*.5+.177)
  pillar(f.p,*f.xy(a,.242),f.foot(a)+.207,z-f.foot(a)-.201,.193,0x8e3526)
  f.box(a,-.226,av(f.foot(a)+.431,z),.282,.738,z-f.foot(a)-.422,0x672f23)
  corbel(f,a,z-.642,.93,False)
  if lighted:light(f,a,.773,z-.971,.235)
 f.band(z-.082,.589,.422,0x643420,.363)
 f.band(z+.097,.628,.092,BRASS,.481)
 if text:plate(f,text,z-.468,3.769,.886,.692,0x28271f,0xe2d2a0,.419)
def palm(q,top,z,c=0x713825,upper=True):
 n=max(1,round(q.w/3.391))
 height=top-z
 for i in range(n+1):
  u=(q.w-.273)*(i/n-.5)
  column(q,u,.234,q.foot(u)+.233,top,c,.193,False)
  if i==n:continue
  f=q.span((q.w-.273)*((i+.5)/n-.5),q.w/n-.36)
  lattice(f,f.foot()+.231,c,False,i,True)
  if upper and height>5.1:fret(f,top-2.511,1.841,c,.098,True)
 q.band(z+2.665,.291,.236,c,.296)
 if height>4.21:
  alley_canopy(q,z+3.789,1.162,.431)
  if upper and height>5.1:fence(q.span(0,q.w-.184,.81),top-2.791,c)
 q.band(top-.123,.337,.229,c,.286)
def strips(A,p,x,y,w,angle=0.,upper=1,top=None,portal=None):
 f=A.face(p,x,y,w,angle)
 z=f.foot()+.223
 for j in (-1,1):
  d=w/2-1.998
  q=f.span((w*.5-.5*d)*j,d)
  palm(q,top if top else z+6.112,z,upper=bool(upper))
 incense(f.span(0,5.714),z+4.081,3.478,portal)
 return f
def soffit(A,p,u,lower,upper,cap,width,steps):
 for i in range(steps):
  v=lower+(upper-lower)*(.5+i)/steps
  f=A.face(p,u,v,width)
  f.box(0,0,cap-.164,width,.269,.322,0x714833)
  for sign in (-1,1):
   f.box(sign*(width*.5-.24),0,cap-.308,.329,.522,.241,0xa05a33)
   f.box(sign*(width*.5-.24),0,cap-.418,.274,.373,.057,0xc59555)
  if i%2==0:light(f,0,0,cap-.744,.173,2)
def guangdong(doc):
 A=G;p=Site();g=B[GD]
 original=max(sh.get_parts(g),key=lambda q:q.area)
 voids=sorted((Polygon(r)for r in original.interiors),key=lambda q:q.area,reverse=True)
 assert len(voids)==3
 floor=Polygon(original.exterior)
 paving(p,floor,.232,0xa79a83)
 u=-1.97
 gate=A.rect(u-1.751,-37.5,u+1.751,.327)
 first=g&A.rect(-25,-7.665,22,.18)
 second=(g&A.rect(-25,-24.197,22,.18))-first
 third=(g&A.rect(-25,-36.413,22,.18))-(first|second)
 back=g-(first|second|third)
 assert abs(sum(a.area for a in (first,second,third,back))-g.area)<.01
 p.section('玉皇殿三层与花式封火墙')
 z=A.z()+.224
 high=z+13.67
 pass_under(p,first,gate,z+4.277,high,0xece6d8,A.a)
 fire(A.face(p,0,.079,25.693,pi),z+14.246)
 for side in (-1,1):
  f=A.face(p,12.721*side,-3.831,7.82,side*pi*.5)
  fire(f,z+14.719,.726)
  f.band(z+.224,.201,2.219,0x827f76,.196,STONE)
 north=A.face(p,0,.071,25.533,pi)
 for s in (-1,1):
  l,r=(-12.752,-2.32)if s==-1 else (6.344,12.741)
  q=north.span(av(l,r),r-l)
  q.band(z+.46,.287,2.93,0x747268,.227,STONE)
  q.band(z+1.917,.355,.174,0x8c8b7f,.318,STONE)
  q.band(z+6.412,.198,.182,0xc8bdaa,.192,STONE)
  for i in range(1+int(q.w/3.76)):
   v=q.w*((i+.5)/(1+int(q.w/3.76))-.5)
   q.panel(v,.173,z+11.964,.396,.593,CHAR,STONE)
   q.box(v,.189,z+12.317,.546,.223,.127,ASH,STONE)
 entrance=A.face(p,u,.11,8.62,pi)
 doorway(entrance,z,8.635,5.847,3.417,3.933,.582,0xd7cdb4,z-.724)
 for side in (-1,1):
  for u0 in (2.277,3.943):
   entrance.box(side*u0,.381,z+2.872,.341,.521,5.892,0xf2e8ce,STONE)
   entrance.box(side*u0,.418,z+.621,.476,.627,1.598,0x807b73,STONE)
   entrance.box(side*u0,.424,z+5.516,.591,.712,.292,0x735c48,STONE)
  light(entrance,side*2.262,.923,z+3.531,.327)
 entrance.band(z+5.61,.722,.232,0x655c4b,.563,STONE)
 plate(entrance,'廣東會館',z+4.792,3.927,.824,.591,0x242624,0xede0b4,.452)
 hall_roof(p,*entrance.xy(0.,.703),9.371,2.467,entrance.angle,z+5.873,z+6.958,.275,False,False)
 fire(entrance.span(0,6.697,.248),z+6.159,.818)
 soffit(A,p,u,-7.5,0.,z+4.277,3.568,4)
 f=A.face(p,u,-7.79,8.936)
 incense(f.span(0,5.877),z+4.306,3.47,'玉皇殿')
 for side in (-1,1):
  q=f.span(side*3.189,2.346)
  lattice(q,q.foot()+.21,TIMBER[1],True,0,True)
 for j in range(2):
  floorZ=z+4.699+j*4.124
  f.box(0,.352,floorZ,9.411,1.071,.28,WALNUT)
  fence(f.span(0,9.43,.776),floorZ+.123,TIMBER[3])
  for k in range(3):
   q=f.span(3.022*(k-1),2.773)
   fret(q,floorZ+.479,2.661,TIMBER[1],.162,True)
   q.post(-1.389,.273,floorZ+2.078,.21,.308,4.171,RUST)
  spanning(f,floorZ+3.474,True)
  alley_canopy(f,floorZ+4.031,1.422,.274)
 p.section('中轴天井与正殿')
 for geom,lo,hi,ht in ((second,-24.23,-14.04,6.319),(third,-36.38,-28.18,7.184)):
  s=A.z(u,av(lo,hi))+.244
  pass_under(p,geom,gate,s+4.322,s+ht,ECRU,A.a)
  soffit(A,p,u,lo,hi,s+4.322,3.542,4)
  for v,a in ((lo,0.),(hi,pi)):
   strips(A,p,u,v,21.784 if lo<-30 and a==0 else 8.574,a,1,s+ht)
 for v,w in ((-10.731,5.996),(-26.289,3.6)):
  for s in (-1,1):
   x=(-6.396 if s<0 else 4.059)if v>-14 else (-7.561 if s<0 else 2.398)
   q=A.face(p,x,v,w,-s*pi*.5)
   palm(q,q.foot()+5.756,q.foot()+.233)
 p.section('层廊、戏楼与前庭')
 stage=back&A.rect(-26,-70,23,-63.057)
 flanks=back-stage
 a=top_grade(stage)
 p.extrude(stage,min(elevations(stage))-.444,a+6.721,ECRU)
 crestline(p,stage,a+6.721,ECRU,angle=A.a,details=True)
 for piece in pieces(flanks,.365):
  b=top_grade(piece)
  p.extrude(piece,min(elevations(piece))-.211,b+6.586,ECRU)
  crestline(p,piece,b+6.586,ECRU,angle=A.a+pi*.5,details=True)
 for x,angle in ((-15.021,pi*.5),(11.421,-pi*.5)):
  f=A.face(p,x,-49.521,24.876,angle)
  base=f.foot()+.246
  palm(f,base+6.292,base)
  for i in range(7):
   u0=(i-3)*3.905
   column(f,u0,1.221,f.foot(u0)+.158,base+6.263,0x7a3224,.196)
   if i%2:light(f,u0,1.614,base+2.613,.19)
  f.box(0,.668,base+3.312,f.w+.12,1.387,.172,0x674027)
  alley_canopy(f,base+6.363,1.637,.392)
 f=A.face(p,u,-62.744,13.682,pi)
 z=f.foot()+1.697
 f.box(0,1.346,z-1.114,f.w,3.856,2.231,0x756a5a,STONE)
 f.box(0,1.375,z,f.w+.319,3.996,.186,0x997449)
 for side in (-1,1):
  for v in (.525,2.762):
   pillar(p,*f.xy(side*5.883,v),z+.052,4.913,.207,TERRA)
   corbel(f.span(0,f.w,v),side*5.883,z+4.499,.941)
  fence(A.face(p,u+5.931*side,-61.276,2.556,side*pi*.5),z+.057,CHESTNUT)
  light(f,side*4.973,2.776,z+3.978,.243)
 for i in range(5):
  q=f.span((i-2)*2.157,1.972)
  lattice(q,z+.085,TIMBER[3],i==2,i,True)
 # A reversible set of stage steps at one side. Its location is for this scene.
 p.section('木台、侧梯与雕花背屏')
 sx=4.016
 start=-56.513;step=.296
 h=A.z(u+sx,start)+.239
 level=z+.096
 for i in range(10):
  ht=h+(level-h)*(i+1)/10
  q=A.face(p,u+sx,start-(i+.5)*step,2.159,pi)
  q.box(0,0,av(ht,h-.374),q.w,step+.003,ht-h+.374,0x746753,STONE)
  q.box(0,.119,ht-.047,q.w+.036,.076,.079,0x9f8660)
 for s in (-1,1):
  x=u+sx+s*1.018
  for j in (0,4,9):
   q=A.face(p,x,start-step*(j+.5),1.)
   h1=h+(level-h)*(j+1)/10
   q.box(0,0,h1+.421,.117,.117,.913,0x75431f)
  p.beam((*A.uv(x,start-.074),h+.947),(*A.uv(x,start-2.913),level+.858),.11,.097,0x653824,m=WOOD)
  q=A.face(p,u+s*8.04,-62.621,3.1,pi)
  q.box(0,0,z+1.58,3.478,.369,5.689,0x744026)
  for i in range(2):fret(q.span(0,2.745,.19),z+2.851*i-.711,1.927,0x483120,.096,True)
  q.box(0,.186,z+3.947,3.894,.438,.362,0x62341e)
  alley_canopy(q,z+4.658,1.529,.496)
 for i in range(5):
  q=f.span((i-2)*2.189,2.164,.096)
  fret(q,z+2.714,1.517,TIMBER[3],.135,True)
  q.box(1.082,.171,z+2.056,.117,.178,4.133,TIMBER[0])
 f.band(z+4.501,.558,.402,0x693822,.368)
 trace('guangdong-stage',A.points((u,-55.614),(u+sx,-55.514),(u+sx,-60.763),(u,-60.861)))
 spanning(f.span(0,f.w,2.89),z+4.369,True)
 plate(f,'南華宮',z+3.638,3.517,.926,2.822,0x263e37,0xdbc390,.47)
 hall_roof(p,*f.xy(0,1.757),14.593,5.163,f.angle,z+5.296,z+7.373,.269,False)
 hall_roof(p,*f.xy(0,1.369),11.121,4.447,f.angle,z+6.72,z+8.497,.257,True,False)
 trace('guangdong',[nearest_points(OLD,Point(A.uv(u,1.15)))[0].coords[0],*A.points((u,3.021),(u,-38.78),(u,-56.114))])
 HALLS[GD]=dict(mapped_void_m2=[round(t.area,3)for t in voids],street_entry=A.uv(u,0),assumed_gate=True,design_height_m=16.)
 finish(p,doc,GD,'洛带 · 广东会馆',3,'原图外缘和三处庭院，参考建筑研究重建约十六米的三层玉皇殿、封火墙和前庭戏楼。廊柱、南华宫匾、游玩用侧梯及通行位置为辅助体验推演。',[PAPER,GD_SOURCE,GD_PIC])
 # An automated outline has one disconnected component almost entirely inside a courtyard.
 # Keep the outlying houses and move the uncertain portion into a contrasting stone apron.
 p=Site();outside,inside=sorted(sh.get_parts(B[GD_EXTRA]),key=lambda q:q.area,reverse=True)
 fraction=inside.intersection(voids[0]).area/inside.area
 assert fraction>.98 and outside.distance(g)<.2
 normal(p,doc,GD_EXTRA,outside,'wings')
 p.section('待核的院中轮廓与地坪')
 paving(p,inside,.238,0xb4aa97)
 for side in (-1,1):
  for j in range(3):
   q=A.face(p,u+7.416*side,-46.681-3.286*j,2.173,0.)
   bench(p,q.x,q.y,q.foot()+.241,q.angle,w=2.219)
 HALLS[GD_EXTRA]=dict(retained_m2=round(outside.area,3),surface_only_m2=round(inside.area,3),courtyard_overlap=round(fraction,4),prior=STOCK[GD_EXTRA]['height_m'])
 finish(p,doc,GD_EXTRA,'洛带 · 会馆侧屋及院坪',1,'多片遥感轮廓中的一片与会馆院洞和地图庭院冲突。侧屋照原轮廓建体，院内部分保留为不同石色的地坪，遮罩可逆，实际用途未核。',[PAPER,osm(GD),osm('w478058850')])

def jiangxi(doc):
 A=J
 u=-1.99
 refs=[PAPER,JX_SOURCE,JX_PIC,osm('n4713180916')]
 for oid,v,lo,hi,w,height,text in ((home(433),3.447,-1.739,8.422,18.336,5.682,'萬壽宮'),(home(384),-34.7,-39.592,-30.309,20.774,5.253,'江西會館')):
  p=Site();g=B[oid];z=A.z(u,v)+.245
  p.section('万寿宫木门厅、檐柱与透空花窗')
  door=A.rect(u-1.773,lo-.842,u+1.773,hi+.851)
  pass_under(p,g,door,z+4.263,z+height,0xe7dfcf,A.a)
  sleeves=A.rect(u-5.137,lo-2.411,u+5.137,hi+2.141)-g
  paving(p,g|sleeves,.232,0xaba292)
  outer=oid==home(433)
  for vv,a in ((lo,0),(hi,pi)):
   street=(a==pi)==outer
   f=strips(A,p,u,vv,w,a,1,z+height,None)
   if street:
    # Main elevation faces south. North is a modeled back route to the old street.
    plate(f,text,z+3.796,4.374 if not outer else 3.652,.906,.729,0x252525,0xeeddb7,.481)
    hall_roof(p,*f.xy(0,.468),9.012,2.172,f.angle,z+4.524,z+5.74,.183,False,False)
    for side in (-1,1):
     n=side*3.92
     pillar(p,*f.xy(n,.869),f.foot(n)+.221,z+4.479-f.foot(n)-.218,.201,RUST)
     corbel(f.span(n,1.422,.768),0,z+3.771,.911,True)
     light(f,side*6.121,.894,z+2.833,.198)
   else:f.band(z+height-.243,.454,.352,0x653d2a,.346)
  for sign in (-1,1):
   q=A.face(p,u+sign*1.759,v,(hi-lo)-.486,-sign*pi*.5)
   for i in range(3):
    m=q.span((i-1)*q.w*.337,q.w*.273)
    fret(m,z+1.09,1.853,TIMBER[1],.113,True)
    m.box(0,.24,z+1.068,m.w+.347,.226,.176,TIMBER[0])
   q.band(z+.472,.146,1.093,0x734429,.187)
  soffit(A,p,u,lo+.12,hi-.12,z+4.263,3.881,4)
  label='万寿宫北侧门厅'if outer else '江西会馆前厅'
  finish(p,doc,oid,'洛带 · '+label,1,'沿用相邻房屋原轮廓，根据万寿宫地图点、院落朝向和研究文章推定建筑关系。标牌、门廊和穿行位置未经实测。',refs)
 p=Site();g=B[JX]
 z=top_grade(g)
 p.section('复院两厢、小戏台和穿堂')
 court=A.rect(-6.872,-22.246,3.279,-16.177)
 body=g-court
 through=A.rect(u-2.261,-27.388,u+4.419,-10.796)
 for east in (False,True):
  low,hi=(3.271,10.151)if east else (-12.623,-6.81)
  flank=(body&A.rect(low,-30,hi,-2.014))-through
  for h in pieces(flank,.3):
   p.extrude(h,min(elevations(h))-.193,z+4.333,ECRU)
   crestline(p,h,z+4.333,ECRU,angle=A.a+pi*.5)
  for a,b,x in ((-10.939,-2.313,2.703 if east else -6.911),(-22.112,-16.206,3.132 if east else -6.765)):
   q=A.face(p,x,av(a,b),b-a,(-1 if east else 1)*pi*.5)
   palm(q,z+4.336,z,upper=False)
  f=A.face(p,10.073 if east else -12.559,-15.79,26.873,(1 if east else -1)*pi*.5)
  f.band(z+.367,.136,1.492,0x827771,.113,STONE)
  f.band(z+4.143,.357,.216,TIMBER[0],.226)
  for j in range(6):
   q=f.span((j-2.5)*4.261,1.678)
   fret(q,z+1.354,1.611,TIMBER[3],.12,True)
  if east:
   alley_canopy(f,z+4.483,1.187,.582)
   for j in range(5):
    x0=6.156*(j-2)
    column(f,x0,.924,f.foot(x0)+.194,z+3.884,TIMBER[2],.166)
    if j%2:light(f,x0,1.268,z+3.261)
 for low,hi in ((-27.241,-22.246),(-16.177,-10.921)):
  section=body&A.rect(-7.074,low,3.455,hi)
  pass_under(p,section,through,z+4.221,z+5.372,0xe6dec9,A.a)
  soffit(A,p,u+1.057,low,hi,z+4.229,6.772,3)
  for vv in (low,hi):
   f=A.face(p,u,vv,9.873,pi if vv==hi else 0.)
   for sign in (-1,1):
    a=sign*4.533
    column(f,a,.117,f.foot(a)+.211,z+4.454,TIMBER[1],.219,True)
   spanning(f,z+4.021,True)
   f.band(z+4.468,.441,.217,CHESTNUT,.351)
 # Little stage extends from the middle hall into the northern courtyard.
 f=A.face(p,u,-10.741,4.625,pi)
 a=z+.861
 f.box(0,1.023,z+.138,f.w,3.558,1.409,0x766e65,STONE)
 f.box(0,1.188,a,f.w+.087,3.424,.164,0x95693f)
 for side in (-1,1):
  pillar(p,*f.xy(2.051*side,2.546),a+.07,3.239,.13,TERRA)
  corbel(f.span(2.051*side,1.,2.458),0,a+2.697,.784,False)
  fence(A.face(p,u+side*2.023,-9.759,2.619,side*pi*.5),a+.061,TIMBER[3])
  light(f,side*1.668,2.604,a+2.268,.169)
 f.box(0,-.116,a+1.591,f.w,.141,3.222,0x543126)
 for j in range(3):
  for k in (0.,pi):
   q=A.face(p,u+(j-1)*1.461,-10.782 if k else -11.067,1.338,k)
   lattice(q,a+.093,0x85482f,False,j,True)
 hall_roof(p,*f.xy(0,1.615),5.386,3.572,f.angle,a+3.144,a+4.556,.244,True)
 paving(p,A.rect(-7.267,-30.92,3.794,-1.023),.239,0xa69d8a)
 trace('jiangxi',[nearest_points(OLD,Point(A.uv(u,8.5)))[0].coords[0],*A.points((u,10.),(u,-4.073),(1.571,-5.956),(1.567,-16.687),(u,-20.),(u,-41.657),(12.892,-41.659))])
 HALLS[JX]=dict(rear=home(433),front=home(384),assumed_skywell_m2=round(court.area,3),stage_w_m=f.w)
 finish(p,doc,JX,'洛带 · 江西会馆',1,'保留会馆轮廓，依据建筑研究加入天井和背对中厅的小戏台，并开放侧面绕行。室内分间、屋面和台口尺寸为推演。',refs)
def halls(doc):
 guangdong(doc)
 jiangxi(doc)
