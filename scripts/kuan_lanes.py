"""Alley floors, corner portals, courtyards and street furniture."""
from kuan_houses import *
from kuan_gate import gate_screen,alley_title,arcade
from shapely.ops import substring
from shapely.geometry import Point
from shapely import affinity

PAVING=.162
EXITS={BROAD:(-400,0.,7.02,9.1),NARROW:(-378.,-.036,4.68,8.49),WELL:(-365.4,-36.367,5.71,7.3)}
# Hand fit the *stonework* between the actual sides, leaving the surveyed
# road data intact. Several OSM centreline vertices lie noticeably off-centre.
# x = station along the block, y = transverse shift in metres towards NE.
OFFSETS={
 BROAD:[(-400,0),(-393,0),(-385,.61),(-371,1.16),(-366,1.49),(-322,1.49),(-310,0),
     (-168,0),(-162,.198),(-148,.165),(-139,0),(-86,0),(-75,-.456),(-63,-.52),
     (-38,-.632),(-25,-.853),(-15,-.912),(-7,-.699),(0,0)],
 NARROW:[(-378,0),(-366,1.556),(-351,1.15),(-341,.769),(-332,0),
     (-125,0),(-116,.781),(-104,.612),(-96,0),(-12,0),(-3,-.704),(-.036,-.706)],
 WELL:[]}
RANGES={}
MOTION=[]
FACINGS={}
TEAS=[]

def streetpoint(o,x,offset=0.):
 drift=np.interp(x,*zip(*OFFSETS[o]))if OFFSETS[o]else 0.
 return (x,lane(o,x)+float(drift)+offset)

def laystones(p,o):
 west,east,width,depth=EXITS[o]
 rng=random.Random([BROAD,NARROW,WELL].index(o)*50+1353)
 # Course width is an inferred paved central strip, not a surveyed
 # property dimension. Arrises and kerb runs follow all horizontal bends.
 axes=sorted(W[o].coords)
 xs=[west]+[x for x,y in axes if west+.4<x<east-.4]+[east]
 raw=[(x,lane(o,x)) for x in xs]
 xs=sorted(set(xs)|{x for x,y in OFFSETS[o]})
 points=[streetpoint(o,x)for x in xs]
 path=LineString(points)
 adjacent=path.buffer(depth*.91,cap_style='flat',join_style='mitre')
 MOTION.append(adjacent)
 p.section(LABELS[o]+' · 青石板与边沟')
 strip=path.buffer(.5*width+.177,cap_style='flat',join_style='mitre')
 flooring(p,strip,.139,0x555857,STONE)
 half=width*.5
 n=round(width/.53);step=width/n
 def vert(x,y,h):
  a,b=streetpoint(o,x,y);return (a,b,grade(a,b)+h)
 for j in range(n):
  a=-half+j*step+.005;b=a+step-.011
  x=west
  while x<east-.03:
   nl=rng.uniform(.663,1.098)
   if x==west and j%2:nl*=.5
   e=min(east,x+nl)
   if east-e<.233:e=east
   A=x+.005;B=e-.005
   c=rng.choice((0xaaa9a3,0xaca99d,0x94948e,0xaaa79c,0x9f9e94,0xa4a49e))
   z=PAVING+rng.uniform(-.0015,.0015)
   p.q(vert(A,a,z),vert(B,a,z),vert(B,b,z),vert(A,b,z),c,BLANK,STONE)
   x=e
 for sign in (-1,1):
  x=west
  while x<east-.024:
   t=min(x+1.095,east)
   for y,d,col,h in ((half+.084,.124,0x797c7d,.161),(half+.006,.044,0x626565,.165)):
    q=sign*y;r=sign*(y+d)
    p.q(vert(x+.005,q,h),vert(t-.006,q,h),vert(t-.006,r,h),vert(x+.005,r,h),col,BLANK,STONE)
   if rng.random()<.113:
    for i in range(10):
     q=x+(i+1)*.056
     p.q(vert(q,sign*(half+.06),.171),vert(q+.022,sign*(half+.06),.171),vert(q+.022,sign*(half+.197),.171),vert(q,sign*(half+.197),.171),0x41484a,BLANK,METAL)
   x=t
 RANGES[o]=dict(centre_m=round(W[o].length,2),detailed_m=round(path.length,2),slabs_m=width,
  path_m=np.round(points,3).tolist(),axis_m=np.round(raw,3).tolist(),entry=path.coords[-1])

def add_actions(p):
 # An open path at the south side of each table leads back to the lane.
 # Teacups are supplied by the interactive layer. Do not duplicate them here.
 p.section('宽巷子茶摊 · 四处可用席位')
 for k,(x,y)in enumerate(((-121.431,6.799),(-129.564,6.871))):
  z=grade(x,y)+.137
  tabletop=z+.762
  w=1.514;d=.716
  f=Face.axis(p,x,y,w)
  for j in range(5):
   f.box(0,(j-2)*d/5,tabletop-.034,w,d/5-.003,.068,0x875133 if j%2 else 0x915939)
  for off in (-1,1):
   f.box(0,off*.267,tabletop-.105,w-.115,.054,.086,0x533a26)
   f.box(off*.682,0,tabletop-.109,.058,d-.081,.099,0x694b32)
   for j in (-1,1):
    f.box(off*.644,j*.248,z+.348,.076,.076,.773,0x644126)
    f.box(off*.644,j*.248,z+.064,.093,.093,.18,0x4b3426)
   f.box(off*.644,0,z+.239,.062,.517,.065,0x734a2c)
  f.box(0,0,z+.266,w-.193,.073,.063,0x533c27)
  for sign in (-1,1):
   cx=x+sign*.398;cy=y-.094
   sx=cx;sy=cy-.692
   seat=grade(sx,sy)+.137+.466
   q=Face.axis(p,sx,sy,.451)
   q.box(0,0,seat-.029,.458,.443,.058,0xad8052)
   q.box(0,0,seat-.09,.402,.382,.077,0x6d4930)
   for i in (-1,1):
    q.box(i*.172,0,seat-.343,.041,.363,.048,0x67472d)
    for j in (-1,1):q.box(i*.17,j*.158,seat-.257,.05,.049,.491,0x775234)
   spot=[*en(sx,sy),BASE+seat,*en(cx,cy),BASE+tabletop,1]
   TEAS.append(np.round(spot,4).tolist())
  p.luminaire(x,y,grade(x,y)+.189,2.882,.31,0)
 # The tea sign is a category marker. Shop placement inferred in the front court.
 x,y=-125.65,9.318
 f=Face.axis(p,x,y,16.218)
 left=f.span(-4.446,6.233);right=f.span(4.446,6.233)
 for a in (left,right):
  z=a.foot()+.132
  for q in (-1,1):
   u=(a.w/2-.236)*q
   a.box(u,0,z+1.681,.172,.182,3.39,PINE)
   a.box(u,0,z+.19,.272,.27,.549,0x68665d,STONE)
   lantern(p,*a.xy(u,.372),z+2.654,.208,.98,2,.198)
  a.box(0,.026,z+3.1,a.w,.24,.228,0x5f3e2e)
  ribbed(a,z+3.62,-.667,.979,.476,width=a.w+.601)
  plate(a,'品茗' if a is left else '川茶',z+2.89,1.616,.51,.221)
  bench(p,*a.xy(0,.179),z,a.angle,w=a.w-.831)
  pot(p,*a.xy(2.28,.642),z,.272)

def eastern(p):
 p.section('宽巷子 · 东口灰砖门墙')
 f=Face.axis(p,-3.568,5.516,4.692,pi/2)
 z=f.foot()+.156
 gate_screen(f,z,4.615)
 alley_title(f,z,'宽巷子','KUANXIANGZI',-1,True)
 # Side return along the frontage of K2. The entrance passage remains open.
 ret=Face.axis(p,-5.764,3.386,4.545)
 ret.box(0,0,z+1.963,4.524,.45,4.669,0x747977,BRICK)
 ret.box(0,0,z+.294,4.524,.592,.723,0x515952,STONE)
 ribbed(ret,z+4.68,-.369,.568,.317,TILE,.119,width=4.607)
 for q in (-1,1):lantern(p,*ret.xy(q*1.194,.654),z+3.264,.297,.98,0,.585)
 # A high standing, dark timber corner on the other side.
 f2=Face.axis(p,-4.919,-9.591,7.967,pi/2)
 z2=f2.foot()+.154
 f2.box(0,-.024,z2+2.076,7.969,.614,4.466,0x7c8180,BRICK)
 f2.box(0,-.014,z2+.299,8.133,.697,.732,0x535956,STONE)
 f2.box(0,.267,z2+2.78,6.662,.21,2.468,0x474842,WOOD)
 for j in range(22):f2.panel((j-10.5)*.291,.387,z2+2.8,.279,2.398,0x5a4837 if j%2 else 0x524331)
 f2.print('宽窄',0,.413,z2+2.864,3.562,1.507,0xe0d3b9,bulb(TEA,.213),822,.07,tol=.0047)
 for j in (-1,0,1):
  f2.box(1.843*j,.711,z2+4.241,.116,.939,.106,0x302d27)
  f2.box(1.843*j,1.1,z2+4.162,.325,.294,.104,0x524d42)
  f2.box(1.843*j,1.1,z2+4.1,.244,.229,.023,0xffe0a2,LED,bulb(TEA,2.253))
 ribbed(f2,z2+4.795,-.663,.866,.453,width=8.57)
 for j in (-1,1):
  f2.box(3.586*j,.377,z2+2.204,.268,.252,4.473,0x563826)
  lantern(p,*f2.xy(j*2.788,.78),z2+3.493,.302,1.,0,.385)
 for side in (1,-1):p.luminaire(-3.166,4.384*side,grade(-3.166,4.384*side)+.184,4.186,.396,0)
 # Supplemental brick markers at the lower eastern corners.
 for road,x,y,w,h in ((NARROW,-1.461,-60.496,3.714,4.271),(WELL,-37.821,-109.205,3.45,4.336)):
  p.section(LABELS[road]+' · 东侧巷标')
  f=Face.axis(p,x,y,w,pi/2)
  z=f.foot()+.167
  gate_screen(f,z,h);alley_title(f,z,LABELS[road],'ZHAIXIANGZI'if road==NARROW else 'JINGXIANGZI',-1,True)
  for i in (-1,1):
   lantern(p,*f.xy(i*(w/2-.507),.623),z+3.256,.225,.989,0,.644)
  p.luminaire(x+.622,y,z,3.234,.433,0)
 p.section('恺庐 · 四十五度青砖门头推定')
 f=Face(p,(-47.371,-4.721),(-53.095,-10.502))
 arcade(f,f.foot()+.171)
 wall=Face(p,(-53.09,-10.46),(-58.26,-10.45))
 z=wall.foot()+.15
 wall.box(0,0,z+1.467,wall.w,.265,3.192,0x85857a,BRICK)
 wall.box(0,0,z+.254,wall.w,.37,.561,0x646758,STONE)
 ribbed(wall,z+3.267,-.188,.318,.29,width=wall.w+.157)
 wall.print('恺庐茶园',0,.165,z+1.723,2.131,.373,0x30342c,BLANK,680)

def west(p):
 for i,(o,x,y) in enumerate(((BROAD,-387.234,9.61),(NARROW,-368.72,-63.6),(WELL,-360.57,-107.652))):
  p.section(LABELS[o]+' · 西侧入口')
  f=Face.axis(p,x,y,3.621,-pi/2)
  z=f.foot()+.154
  gate_screen(f,z,4.493)
  alley_title(f,z,LABELS[o],('KUANXIANGZI','ZHAIXIANGZI','JINGXIANGZI')[i],1)
  for t in (-1,1):
   f.box(t*1.007,.582,z+4.078,.072,.967,.072,0x4a3833)
   lantern(p,*f.xy(t*1.007,.905),z+3.47,.246,1.137,i%2,.231)
  p.luminaire(x-.562,y,z+.017,3.425,.441,0)

def hanging(p):
 p.section('巷口悬灯与木檐线')
 for i,(o,x)in enumerate(((BROAD,-9.41),(BROAD,-18.642),(BROAD,-32.96),(BROAD,-71.66),(BROAD,-117.96),(BROAD,-151.672),
      (BROAD,-198.761),(BROAD,-234.93),(BROAD,-312.812),(BROAD,-359.341),
      (NARROW,-18.285),(NARROW,-62.332),(NARROW,-101.87),(NARROW,-143.63),(NARROW,-195.784),(NARROW,-256.348),(NARROW,-340.926))):
  y=lane(o,x)
  a,b=y-4.323,y+4.523
  # Span between the actual opposing wall lines, not the nominal road ribbon.
  row=LineString([(x,y-22),(x,y+22)])
  intersections=[g.intersection(row) for oid,g in B.items()if oid[-3:] and g.intersects(row)]
  ys=[u for g in intersections for t,u in sh.get_coordinates(g)]
  if not any(j<y for j in ys) or not any(j>y for j in ys):continue
  a=max(j for j in ys if j<y);b=min(j for j in ys if j>y)
  if a+4.16>b or b-a>15.5:continue
  def z(q):return grade(x,y)+4.313+.254*(i%3)-.586*(1-4*(q-.5)**2)
  pts=[(x,a+(b-a)*t,z(t)) for t in np.linspace(0,1,11)]
  p.line(pts,.012,0x463429,BLANK,METAL,N=3)
  count=min(9,max(4,round((b-a)/1.33)))
  edge=1.301/(b-a)
  for t in np.linspace(edge,1.-edge,count):
   colour=0 if i%4<3 else 2
   lantern(p,x,a+(b-a)*t,z(t)-.344,.179,.951,colour,.344-.179*.951*(1.23 if colour==0 else 1.56))
  p.luminaire(x,y,grade(x,y)+.176,3.841,.295,0)

def plaza(p):
 p.section('东广场 · 青石铺地与街区导览')
 g=next(local(sh.from_wkt(v))for k,t,v in DATA['land']if k=='paving' and local(sh.from_wkt(v)).distance(Point(32,2))<.1)
 flooring(p,g,.123,0xb7afa0,WALK)
 for i in range(6):
  x=4.219+i*9.76
  detail=box(x,-27,x+.166,47)&g
  flooring(p,detail,.134,0x8a8880,STONE)
 a,b=12.171,10.642
 f=Face.axis(p,a,b,8.615,.873)
 z=max(f.foot(u)for u in (-4,0,4))+.111
 f.box(0,0,z-.136,9.171,1.744,.437,0x746e5f,STONE)
 f.box(0,0,z+.188,8.922,1.373,.252,0x524f46,STONE)
 f.box(0,0,z+1.313,8.449,.571,2.084,0x7c817c,BRICK)
 f.box(0,0,z+2.413,8.717,.759,.201,0x4d534e,CLAY)
 f.box(0,0,z+2.572,8.914,.824,.14,0x656862,CLAY)
 f.print('宽窄巷子',0,.304,z+1.529,5.274,1.031,0xf1ddbf,bulb(TEA,.315),778,.037,tol=.005)
 f.print('KUANZHAI ALLEYS',0,.31,z+.709,3.428,.162,GOLD,bulb(TEA,.285),style='sans')
 for j in (-1,1):
  pot(p,*f.xy(3.782*j,.486),z+.312,.345)
  f.box(j*3.711,-.092,z+1.378,.465,.788,2.11,0x616664,BRICK)
 f2=Face.axis(p,4.668,-7.249,3.446,1.522)
 z=f2.foot()+.16
 for sign in (-1,1):f2.box(sign*1.473,0,z+1.124,.092,.086,2.383,0x4e3724)
 f2.box(0,0,z+1.379,3.307,.135,1.754,0x373e3b,WOOD)
 f2.panel(0,.078,z+1.365,3.062,1.488,0xcebd96,WOOD)
 for j,t in enumerate((BROAD,NARROW,WELL)):
  f2.panel(-.222,.091,z+1.811-j*.4,2.117,.032,0x413f36)
  f2.print(LABELS[t],1.048,.094,z+1.824-j*.4,.551,.155,0x362a21)
 for j in (-.931,.121,.578):f2.panel(j,.093,z+1.611,.024,.445,0x735039)
 p.luminaire(a,b,z+.251,4.166,.328,0)


def relief(p):
 p.section('窄巷子 · 拴马石和青砖院墙')
 x,y=P['n14213426413'].coords[0]
 f=Face.axis(p,x,y+.159,4.361)
 z=f.foot()+.155
 f.box(0,.016,z+1.293,f.w,.293,2.947,0x81827c,BRICK)
 f.box(0,.043,z+.217,f.w+.046,.344,.681,0x5a615e,STONE)
 f.box(0,.079,z+2.759,f.w+.105,.587,.135,0x535955,STONE)
 ribbed(f,z+3.142,-.237,.567,.319,curve=.095,width=f.w+.314)
 f.box(0,.156,z+1.325,.669,.271,1.181,0x9e9681,STONE)
 f.box(0,.296,z+1.36,.46,.297,.316,0x766c5b,STONE)
 ring(f,0,.451,z+1.238,.148,.041,0x353027,COPPER,n=18)
 f.panel(-.494,.186,z+.834,.221,.483,0x514638)
 for i,t in enumerate('拴马石'):f.print(t,-.494,.195,z+.978-.144*i,.114,.115,0xe4c897)
 # A small original bronze silhouette as a visual cue to the hitching post.
 points=[(.788,1.041),(1.207,1.539),(1.089,1.733),(.852,1.79),(.761,1.632),(.581,1.697),
   (.603,1.866),(.98,2.239),(1.043,2.531),(1.182,2.316),(1.389,2.503),(1.392,2.27),
   (1.736,2.01),(1.887,1.676),(1.82,1.11),(1.671,.967)]
 f.curve(Polygon([(a,b+z)for a,b in points]),.166,.113,0x533b2b,COPPER)
 ring(f,1.06,.282,z+2.04,.051,.035,0xc79d62,COPPER)
 for j in range(5):f.blade(1.371+.084*j,z+2.224-.099*j,1.543+.079*j,z+1.874-.117*j,.026,.281,BRASS)
 p.luminaire(x,y-.244,z,2.636,.299,0)

def waterwell(p):
 x=-68.452;y=lane(WELL,x)+3.633;z=grade(x,y)+.134
 p.section('井巷子 · 古井意象')
 p.revolve(x,y,[(z-.21,1.253),(z+.072,1.251),(z+.146,1.034),(z+.269,.96),
               (z+.509,.867),(z+.64,.989),(z+.77,.946),(z+.763,.609),(z+.139,.578)],0x8f8b7a,BLANK,STONE,N=10,caps=False)
 p.revolve(x,y,[(z+.083,.61),(z+.142,.606)],0x1f3936,BLANK,WATER,N=11)
 f=Face.axis(p,x,y,2.591)
 for i in (-1,1):
  f.box(i*1.124,0,z+1.029,.134,.137,2.384,PINE)
  f.box(i*1.124,.014,z+2.17,.214,.221,.145,CHESTNUT)
 p.pipe(f.xyz(-1.358,0,z+1.737),f.xyz(1.347,0,z+1.737),.121,0x74503a,BLANK,WOOD,N=9)
 p.pipe((x,y,z+.313),(x,y,z+1.739),.027,0xb39578,BLANK,WOOD,N=5)
 for j in range(8):
  start=-.279+j*.058
  p.pipe(f.xyz(start,0,z+1.737),f.xyz(start+.041,0,z+1.737),.14,0xc18950,BLANK,WOOD,N=8,caps=False)
 p.pipe((x+1.271,y,z+1.741),(x+1.271,y+.151,z+2.0),.047,CHESTNUT,m=WOOD,N=5)
 p.pipe((x+1.271,y+.151,z+2.),(x+1.587,y+.151,z+2.),.044,CHESTNUT,m=WOOD,N=5)
 p.luminaire(x,y,z+.07,2.67,.392,0)

def brickwalk(p):
 p.section('井巷子 · 砖文化墙与镂空景窗')
 rng=random.Random(46)
 for block,(x0,x1)in enumerate(((-363.8,-305.),(-302.4,-224.33),(-222.37,-177.91),(-173.7,-132.4),(-130.3,-43.97))):
  n=max(2,round((x1-x0)/7.137))
  for j in range(n):
   x=x0+(x1-x0)*j/n
   u=x0+(x1-x0)*(j+1)/n
   a,b=streetpoint(WELL,u,-2.838),streetpoint(WELL,x,-2.838)
   f=Face(p,a,b);z=f.foot()+.125
   h=2.118+.131*((j//2+block)%6)+.263*(block%2)
   c=rng.choice((0x8a7965,0x7d807d,0x877769,0x959188,0x696e70))
   if j%5==1:
    hole=Point(0,z+h*.514).buffer(.831,quad_segs=8)
    f.curve(box(-f.w*.5,z-.357,f.w*.5,z+h)-hole,-.13,.26,c,BRICK)
    ring(f,0,.137,z+h*.514,1.04,.172,0x78705f,STONE,n=28)
    for t in np.arange(-.76,.8,.221):
     f.panel(t,.078,z+h*.514,.039,2*sqrt(.831**2-t*t),WALNUT)
   else:
    f.box(0,0,z+(h-.326)*.5,f.w,.304,h+.326,c,BRICK)
   f.box(0,0,z+.117,f.w,.394,.36,0x575753,STONE)
   f.box(0,0,z+h+.056,f.w,.416,.128,0x585750,STONE)
   f.box(f.w*.5,0,z+h*.5,.347,.477,h+.091,scaled(c,.954),BRICK)
   f.box(f.w*.5,0,z+h+.101,.489,.562,.126,0x504a43,STONE)
   if j%5==1:continue
   tint=(0x605747,0x80664d,0x8d7356,0x5d5850)[(j+block)%4]
   strategy=(j+block)%4
   if strategy==0:
    # Abstract linework evokes a stepped city profile without reproducing a mural.
    for k in range(13):
     uu=f.w*((k+.5)/13-.5)
     depth=.144+rng.random()*.101
     hh=.376+.547*rng.random()+.28*(k%3==2)
     f.box(uu,depth,z+.392+hh*.5,f.w/13-.054,.16,hh,scaled(tint,rng.uniform(.82,1.16)),BRICK)
     f.box(uu,depth,z+.401+hh,f.w/13-.011,.203,.079,0x615442,STONE)
    for u in (-.649,.772):ring(f,u,.187,z+h*.828,.262,.063,0x8f7253,COPPER,n=11)
   elif strategy==1:
    for q in range(4):
     width=.94+q*.817
     f.panel(0,.156+q*.002,z+.648+q*.329,width,.265,tint,BRICK)
     for i in range(5):
      f.panel((i-2)*width*.142,.174,z+.648+q*.329,.053,.219,c,BRICK)
   elif strategy==2 and j in (0,2,5,8):
    f.box(0,.157,z+h*.552,2.996,.109,1.063,0x504637,STONE)
    f.print('井巷子' if block%2 else '少城',0,.218,z+h*.552,1.974,.487,0xdec295,bulb(TEA,.142),723)
   else:
    for i in range(8):
     u=f.w*((i+.5)/8-.5)
     f.box(u,.177,z+h*.599,.42,.123,.42,tint,STONE)
     ring(f,u,.242,z+h*.6,.141,.034,0xbc965a,COPPER,BLANK,n=8)
   if j%3==0:p.luminaire(*f.xy(0,.383),z+.042,2.892,.195,0)

def entry_clearance(doc):
 # Street nodes tagged barrier=gate. The generic representation puts a
 # *closed* horizontal arm through this pedestrian route. Model the posts
 # and folded leaves in the same position with 5.07 m clear between them.
 for oid,x,y,direction in (('n11846079902',-6.222249546,.07190274,1),
                           ('n11846079901',-391.629402469,1.157871633,-1)):
  p=Site();p.section('街口门柱与收拢的活动栅')
  for sign in (-1,1):
   a,b=x,y+sign*2.744
   h=grade(a,b)+.151
   f=Face.axis(p,a,b,.483,direction*pi*.5)
   f.box(0,0,h+.175,.417,.431,.434,0x66655f,STONE)
   f.box(0,0,h+.424,.389,.429,.074,0x8a8b7e,STONE)
   f.box(0,0,h+.795,.277,.303,.706,0x544231,METAL)
   f.box(0,0,h+1.125,.346,.372,.086,0x8e806a,STONE)
   f.box(0,0,h+1.197,.246,.244,.088,0x655a48,STONE)
   for q in (-1,1):
    f.box(0,.147*q,h+.838,.18,.022,.358,0xbd984f,METAL)
    f.box(0,.163*q,h+.838,.151,.021,.332,0x624929,METAL)
    f.box(0,.178*q,h+.838,.049,.011,.266,SUN,LED,bulb(TEA,.547))
   for zz in (.289,.974):f.box(0,-.651,h+zz,.102,1.146,.075,0x614e3f,METAL)
   for i in range(7):f.box(0,-.278-.146*i,h+.642,.046,.047,.716,0x726957,METAL)
  E,N=en(x,y)
  p.finish(doc,'宽巷子 · '+('东'if direction==1 else '西')+'侧门柱',(x,y),oid=oid,source='photo',use='landmark',estimated=True,
    roadspace=[E,N,.21,.21,1,0],links=['https://www.openstreetmap.org/node/'+oid[1:]],
    detailText='地图记录街口有门。门柱与开启状态按步行场景推算，位置遵循节点，外观未经测量。')

# Each source here is a predicted tree centre, not a surveyed specimen.
# Move these five crowns clear of thresholds while this place is active.
SHIFTED=[
 # original tile index, projected x/y in 0.2 m quanta from NW, height, radius, seed, new local x/y
 (18935,4191,6399,7.,1.8,118,-237.84,6.41),
 (19014,3508,6441,4.,1.45,109,-357.89,-64.85),
 (19015,4161,6426,11.,3.25,57,-240.9,-.914),
 (20284,4988,6904,5.,1.9,96,-53.816,-8.38),
 (20344,5216,6942,6.,2.2,216,-6.07,8.947)]

def grounds(doc):
 p=Site()
 RANGES.clear();MOTION.clear();TEAS.clear()
 entry_clearance(doc)
 for o in STREETS:laystones(p,o)
 p.section('院门与侧巷的地面连接')
 passages=[W[o].buffer(1.592 if DATA['walks'][o]['road_rank']==1 else 2.885,cap_style='flat',join_style='mitre') for o in LINKS]
 paths=sh.union_all([*passages,*MOTION,box(-136.69,6.24,-113.419,16.407),box(-5.89,-13.81,2.33,14.736)])
 for d in PORTS:
  u,v=d['centre'];o=d['road']
  paths=paths.union(LineString([(u,v),(u,lane(o,u))]).buffer(d['width']*.854,cap_style='flat'))
 field=paths.difference(sh.union_all(list(B.values())))
 plaza(p)
 # Keep a small height offset above old generic ribbons and below the flags.
 flooring(p,field,.129,0xb0aa9d,WALK)
 openings=[[-2048+i*.2,2048-j*.2,.22,.22,1,0]for _,i,j,*_ in SHIFTED]
 planting=[[*en(x,y),grade(x,y)+BASE+.103,h,r,0,seed]for _,i,j,h,r,seed,x,y in SHIFTED]
 p.finish(doc,'宽窄巷子 · 青石路与东广场',(-180.,-31.),groundonly=True,openings=openings,planting=planting,
    links=LINKS_OSM+[HISTORY],detailText='按三条地图巷线、东广场边界与巷间通道推算青石路、导向牌和排水边。')
 p=Site();eastern(p);west(p);hanging(p)
 p.finish(doc,'宽窄巷子 · 巷口门墙与悬灯',(-4.,3.),oid='kz-mouth',source='photo',use='landmark',
  links=[KAILU,MEDIA,REPORT],estimated=True,detailText='参考街巷照片推算灰砖巷标、茶褐木斗、悬灯和恺庐斜门。门牌位置、字样、灯光及构件尺度未实测。')
 p=Site();relief(p)
 p.finish(doc,'窄巷子 · 拴马石',P['n14213426413'].coords[0],oid='n14213426413',source='photo',use='landmark',links=[REPORT,'https://www.openstreetmap.org/node/14213426413'],
  estimated=True,detailText='拴马石依地图节点定位。石环、院墙和铜色马首以简化几何表现，具体尺寸与造型据报道推想。')
 p=Site();brickwalk(p);waterwell(p)
 p.finish(doc,'井巷子 · 砖文化景墙',(-177.,-116.),oid='kz-jing',source='photo',use='landmark',
  estimated=True,links=[REPORT,LINKS_OSM[2]],detailText='沿井巷子南侧推测景墙、漏窗和井台位置，以独立设计的几何纹样表现城廓与旧砖。壁画、长度及坐标未经实测。')
 p=Site();add_actions(p)
 p.finish(doc,'宽巷子 · 临街茶席',(-125.441,6.76),oid='kz-tea',source='photo',use='landmark',
  links=[REPORT,LINKS_OSM[0]],estimated=True,detailText='参考宽巷子品茗习俗，在有余地的沿街前院设置两桌茶席。座席与互动为游玩设计。',teaSeats=TEAS)
 print('Tea places',TEAS)
 print('Lanes',[(key,value['detailed_m'])for key,value in RANGES.items()])
