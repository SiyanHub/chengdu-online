"""Original courtyard fittings with external walls following the mapped enclosure."""
from daci_halls import *
from shapely.ops import substring
from kuan_gate import crest
CHINESE='https://www.swireproperties.com/-/media/images/swireproperties/media/publications/books-brochures/taikoo-li-chengdu-the-story-of-an-original-development/cd-brochure_sc_20170808.ashx'
LETTERS='https://ameblo.jp/sisiza1949/entry-12971377545.html'
TEAS=[]
def altar(p,x,y,s=1.):
 # Bronze censer, protective roof and approach. No ritual interactions.
 z=grade(x,y)+.205
 def profile(points,c=0x8d6a43):
  p.revolve(x,y,[(z+h*s,r*s)for h,r in points],c,BLANK,COPPER,N=14)
 profile([(-.031,.892),(.144,.881),(.184,.727),(.229,.698)],0x686960)
 for i in range(3):
  a=2*pi*i/3+.191
  u=x+.414*s*cos(a);v=y+.414*s*sin(a)
  p.pipe((u,v,z+.134*s),(u,v,z+.732*s),.084*s,0x604b33,BLANK,COPPER,N=6,r2=.129*s)
 profile([(.512,.458),(.588,.646),(.781,.732),(.889,.632),(.948,.778),(1.051,.779),
       (1.098,.654),(1.048,.573)],0x716145)
 for i in range(4):
  a=2*pi*i/4+.727
  u=x+.697*s*cos(a);v=y+.697*s*sin(a)
  p.pipe((u,v,z+.935*s),(u,v,z+1.973*s),.049*s,0x6b5236,BLANK,COPPER,N=7)
 for h in (1.771,2.292):
  profile([(h,.988),(h+.142,.667),(h+.33,.333),(h+.428,.301),(h+.478,.422)])
  for j in range(6):
   a=pi*j/3
   p.beam((x+.358*s*cos(a),y+.358*s*sin(a),z+(h+.33)*s),(x+1.082*s*cos(a),y+1.082*s*sin(a),z+(h+.147)*s),.038,.071,0xa78956,m=COPPER)
 profile([(2.706,.207),(2.997,.17),(3.117,.075),(3.219,.132),(3.411,.034)],0xa48658)

def walls(doc):
 p=Site()
 p.section('沿寺界墙体与门楼')
 # The two front gate nodes and two rear nodes are retained independently.
 gaps=[box(-12.957,-39.,10.571,-34.5)]
 for oid,loc in N.items():
  if oid[-2:]not in ('83','84','87','88'):continue
  x,y=loc.coords[0]
  gaps.append(box(x-2.011,y-1.531,x+2.011,y+1.531))
  q=Site();q.section('山门侧门 · 开启')
  f=Face.axis(q,x,y,4.521,-.021 if y<0 else pi)
  z=f.foot()+.197
  doorway(f,z,f.w,4.956,2.834,3.841,.604,0x99291e,z-.396)
  f.box(0,.01,z+4.867,4.843,.892,.22,0x605649,STONE)
  f.box(0,0,z+4.651,4.651,.841,.193,0x8e4632,BRICK)
  hall_roof(q,x,y,5.293,2.831,f.angle,z+4.991,z+5.807,0.,True,False)
  for j in (-1,1):
   u=j*1.753
   f.box(u,.303,z+.409,.651,.356,1.037,0x5b5c54,STONE)
   f.box(u,.447,z+3.872,.117,.773,.083,CHESTNUT)
   lantern(q,*f.xy(u,.717),z+3.266,.218,.991,0,.327)
  q.luminaire(x,y,z+.102,3.681,.28,0)
  q.finish(doc,'大慈寺 · '+('南侧院门'if y<0 else '北侧院门'),(x,y),source='photo',oid=oid,
    links=[osm(oid),BUDDHIST],estimated=True,use='landmark',roadspace=[*en(x,y),.24,.24,1,0],
    detailText='门点来自地图，门扇与拱洞为推测的开启状态。')
 # Align the masonry with the mapped perimeter, turning the red southern
 # end of the screen back to the central gate, with clear lateral doors.
 wall=CAMPUS.boundary-sh.union_all(gaps)
 segments=[]
 for line in sh.get_parts(wall):
  if line.geom_type!='LineString':continue
  for a,b in zip(line.coords,line.coords[1:]):
   if length(a,b)>.19:segments.append((a,b))
 segments.extend([((-12.927,-36.773),(-12.827,-32.83)),((10.432,-37.22),(10.371,-33.073))])
 for a,b in segments:
  n=max(1,ceil(length(a,b)/9.))
  for j in range(n):
   u=at(a,b,j/n);v=at(a,b,(j+1)/n);f=Face(p,u,v)
   if f.w<.11:continue
   base=grade(f.x,f.y)
   h=4.521 if f.y<-28 or f.y>149 else 3.873
   col=0x9e3024 if f.y<-24 or f.y>147 else 0xc47e2a
   f.box(0,0,base+h*.5-.127,f.w+.025,.416,h+.365,col,0)
   f.box(0,0,base+.236,f.w+.027,.516,.944,0x535651,BRICK)
   f.box(0,0,base+.731,f.w+.027,.562,.123,0x838471,STONE)
   f.box(0,0,base+h-.092,f.w+.199,.777,.227,0x616355,BRICK)
   f.box(0,0,base+h+.06,f.w+.158,.848,.088,0x464c47,CLAY)
   f.box(0,0,base+h+.199,f.w+.14,.49,.193,0x3e4846,CLAY)
   f.box(-f.w*.5,0,base+h*.5,f.w*.005+.267,.535,h+.257,col,0)
   if f.y<-30:
    for k in range(max(1,round(f.w/.297))):
     u=f.w*((k+.5)/max(1,round(f.w/.297))-.5)
     f.box(u,0,base+h+.157,.116,.818,.091,0x626858,CLAY)
 p.finish(doc,'大慈寺 · 山墙与院墙',(0.,54.),source='photo',oid='w288055435',use='landmark',
   links=[osm('w288055435'),BUDDHIST],estimated=True,detailText='按地图寺界及四处门点布置围墙。墙身高度、颜色、门楼和转折做法均为推断。')

def terrace(p):
 # A single level water surface against the small rectangular northern tank.
 g=POOL
 z=footprint(g,.248)
 p.extrude(g,min(elevations(g))-.091,z,0x40625a,m=WATER)
 lip=g.buffer(.231,join_style='mitre')-g
 p.extrude(lip,min(elevations(lip))-.214,z+.064,0x877f6a,m=STONE)
 for sign in (-1,1):
  # Leave the short ritual axis visible over the pool.
  f=Face.axis(p,sign*6.725+.27,55.24,8.39,-pi+.016)
  for j in range(5):
   u=f.w*(j/4-.5)
   f.box(u,0,z+.397,.112,.142,.744,0x8f9185,STONE)
   f.box(u,0,z+.797,.162,.195,.118,0xb9b4a2,STONE)
  f.box(0,0,z+.693,f.w+.139,.147,.121,0xada996,STONE)
  f.box(0,0,z+.391,f.w,.109,.173,0x918f7c,STONE)

def temple_ground(doc):
 p=Site();p.section('庙前与中庭铺石')
 paving(p,CAMPUS-POOL,.178,0xaeaa9c,WALK)
 for x0,x1,y0,y1 in [(-4.34,4.34,6.19,29.888),(-5.09,5.09,55.949,84.335),(-4.09,4.13,103.181,124.373),
                      (-5.86,6.105,143.251,161.128),(-5.657,5.225,-22.12,-6.38)]:
  cols=round((x1-x0)/.923);rows=round((y1-y0)/1.214)
  for i in range(cols):
   for j in range(rows):
    l=x0+(x1-x0)*i/cols+.008;r=x0+(x1-x0)*(i+1)/cols-.008
    a=y0+(y1-y0)*j/rows+.008;b=y0+(y1-y0)*(j+1)/rows-.008
    c=(0x9c9b8f,0xaba89d,0x9f9a89,0xaca596)[(i*11+j*7+j*i)%4]
    surface_mesh(p,(l,a),(r,a),(r,b),(l,b),c,.208)
  for x in (x0,x1):pathstrip(p,[(x,y0),(x,y1)],.114,0x676962,.213)
 p.section('前庭水池、香炉与树池')
 terrace(p)
 for x,y,s in ((.19,18.857,.893),(.324,69.21,1.104),(2.123,114.853,.819)):altar(p,x,y,s)
 # Existing mapped trunks and canopy centres stay in place. Planters are
 # separate and low to allow foot traffic along the edges.
 for x,y in ((-9.85,77.34),(9.04,78.52),(-9.31,64.81),(8.38,65.391),
             (-5.83,27.219),(6.46,27.88),(-6.43,8.79),(5.43,9.473),(-13.8,106.96),(13.37,107.12)):
  g=Point(x,y).buffer(.839,quad_segs=3)
  z=grade(x,y)
  p.extrude(g,z+.164,z+.293,0x5b5c43,m=STONE)
  p.extrude(g.buffer(.14,quad_segs=1)-g,z+.145,z+.383,0x817c6c,m=STONE)
 for a,b in ((-12.693,72.332),(12.548,74.445),(-12.237,112.673),(12.073,109.985)):
  bench(p,a,b,grade(a,b)+.184,pi/2,w=2.033)
 # The untagged inferred centre at the Guanyin doorway falls in front of
 # its plaque. Keep it a few metres to the side, same canopy height.
 op=[[*en(.422,29.183),.231,.231,1.,0.]]
 plant=[[*en(-3.347,25.569),BASE+grade(-3.347,25.569)+.213,11.,2.9,0,131]]
 p.finish(doc,'大慈寺 · 中庭和池畔香炉',(.32,69.22),source='photo',oid='dc-courts',use='landmark',
    openings=op,planting=plant,links=[osm('w288055435'),osm('w653870399'),TEMPLE],
    estimated=True,detailText='水池据原地图。石板、护栏、香炉及庭院装饰按传统形态推演，树池结合已有树冠点。')

def tea(doc):
 # Stand and drink via the normal street interface without static bowls.
 x,y=P['n10789394091'].coords[0]
 TEAS.clear()
 p=Site();p.section('禅茶堂 · 廊下入口和窗格')
 e=Face.axis(p,37.846,30.474,4.103,-.015)
 z=e.foot()+.208
 plate(e,'禪茶堂',z+3.624,2.347,.719,.346,0x634127,BRASS,.451)
 ribbed(e,z+4.699,-.377,.873,.439,curve=.088,width=5.071)
 for sign in (-1,1):
  e.box(sign*1.896,.095,z+1.876,.234,.279,4.018,0x64432e)
  lantern(p,*e.xy(sign*1.896,.693),z+3.421,.232,1.,2,.444)
 # Extend the small courtyard into a shaded side nook.
 f=Face.axis(p,39.059,49.614,10.191)
 z=f.foot()+.177
 f.box(0,.14,z+1.641,f.w,.344,3.419,0x745441)
 for u in (-3.223,0,3.223):
  q=f.span(u,2.852,.336)
  timber_window(q,z+.777,2.227,2,PINE,False,.223,True)
 ribbed(f,z+4.033,.025,1.861,.661,TILE,.189)
 for u in (-4.667,-1.639,1.619,4.661):
  a,b=f.xy(u,1.346)
  pillar(p,a,b,grade(a,b)+.181,3.413,.142,CHESTNUT)
  lantern(p,*f.xy(u,1.697),z+2.673,.189,1.,2,.328)
 for j in (-1,1):
  x0,y0=x+j*2.778,y+.117
  f=Face.axis(p,x0,y0,1.431)
  top=f.foot()+.941
  for i in range(7):f.box(0,.105*(i-3),top-.041,1.437,.102,.082,0x9b633b if i%2 else 0x99623b)
  for sign in (-1,1):
   f.box(0,sign*.301,top-.133,1.356,.069,.142,0x724524)
   for u in (-.61,.61):f.box(u,sign*.284,top-.431,.082,.081,.798,0x79502f)
   a,b=f.xy(.365*sign,.813)
   table=f.xy(.365*sign,.127)
   seat=grade(a,b)+.178+.458
   s=Face.axis(p,a,b,.487)
   s.box(0,0,seat-.037,.463,.444,.072,0xaa7647)
   s.box(0,0,seat-.093,.411,.414,.081,0x845936)
   for m in (-1,1):
    s.box(0,m*.166,seat-.309,.402,.036,.051,0x7b512f)
    for n in (-1,1):
     u,v=s.xy(.171*n,.171*m)
     p.pipe((u,v,seat-.492),(u,v,seat-.066),.031,0x956034,BLANK,WOOD,N=6)
   TEAS.append(np.round([*en(a,b),BASE+seat,*en(*table),BASE+top,1.],4).tolist())
  bench(p,x0,y0+1.041,grade(x0,y0+1.041)+.193,0,w=1.653)
  p.luminaire(x0,y0,grade(x0,y0)+.219,2.721,.247,0)
 for i,(a,b)in enumerate(((32.434,45.83),(44.433,41.052),(43.261,47.71))):
  bamboo(p,a,b,grade(a,b)+.184,2.514,131+i,n=5)
 p.finish(doc,'大慈寺 · 禅茶堂',(x,y),source='photo',use='landmark',oid='n10789394091',teaSeats=TEAS,
  links=[osm('n10789394091'),BUDDHIST],estimated=True,
  detailText='茶堂依地图点定位，穿廊、四张可坐木凳、茶桌及竹景为游玩设计。原有院落外框保留。')

def courtyard(doc):
 walls(doc);temple_ground(doc);tea(doc)
