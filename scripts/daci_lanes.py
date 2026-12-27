"""Public ground, water, cultural details and pedestrian paths of Taikoo Li."""
from daci_mall import *
ZIKU='w1452860754'
TOWER_SOURCE='https://k.sina.com.cn/article_7203183646_1ad57dc1e00100qj95.html'
TOWER_MEDIA='https://sichuan.scol.com.cn/spsc/202503/82916051.html'
BASIN='https://www.lifeweek.com.cn/h5/article/detail.do?artId=253804'
FOUNTAIN='https://www.sohu.com/a/136176550_165054'
# The base layer can contain thin independent remote-sensing outlines
# inside public routes. Keep their footprint as a canopy, not a solid wall.
SHELTER=('c4203524','c4203930','c4203955','c4204219','c4204269','c4204347','c4204417','c1648737')
def cover(doc,oid):
 p=Site();g=B[oid]
 x,y,w,d,a=profile(g)
 floor=footprint(g)
 height=3.281 if oid=='c4204347'else 4.031 if oid=='c1648737'else 3.811
 cap=floor+height
 f=Face.axis(p,x,y,w,a)
 p.section('保留遥感轮廓 · 轻型顶盖')
 p.extrude(g,cap-.191,cap,STEEL,m=METAL)
 p.extrude(g.buffer(-.069),cap-.248,cap-.188,0x8d644a,m=WOOD)
 temple_side=oid in ('c4204417','c4204347')
 if temple_side:plain_ridge(p,g,cap,.358,0x774031,None)
 else:
  p.extrude(g.buffer(-.063),cap,cap+.087,0xa6adb1,m=GLASS)
  for face in frames(p,g,1.213):
   face.band(cap-.121,.067,.044,0xffe1ac,.036,LED,bulb(SOFT,.781))
 posts=0
 for i in range(1+max(1,round(w/5.23))):
  u=(w-.539)*(i/max(1,round(w/5.23))-.5)
  for j in range(1+max(1,round(d/5.23))):
   v=(d-.574)*(j/max(1,round(d/5.23))-.5)
   a1,b1=f.xy(u,v)
   if Point(a1,b1).distance(SPINES)<1.04:continue
   bottom=grade(a1,b1)+.102;posts+=1
   f.box(u,v,av(bottom,cap),.149,.149,cap-bottom,0x713d2f if temple_side else STEEL,METAL)
   f.box(u,v,bottom+.241,.264,.264,.476,0x676759,STONE)
 if oid=='c4204347':
  f.box(0,0,floor+1.146,w-.79,.471,2.261,0x777870,STONE)
  f.box(0,0,floor+.248,w-.392,.718,.517,0x616459,STONE)
  f.box(0,0,floor+2.26,w-.534,.613,.231,0x838375,STONE)
 p.luminaire(x,y,grade(x,y)+.275,3.673,.26,0)
 finish(p,doc,oid,'寺院厢檐'if temple_side else '太古里 · 临街小棚',1,
  '狭小遥感轮廓与步道或庭院相邻。位置和顶面占地照录，按开放雨棚推断，原有实物用途未核实。',[],postCount=posts)
def paper_tower(doc):
 g=B[ZIKU];x,y=center(g)
 p=Site();p.section('青砖字库与六角石座')
 z=grade(x,y)+.225
 # The OSM hexagon follows the outside edge of the broad eaves and base.
 # The reported area describes a narrower core, approximately 4.39 m².
 spin=4.118
 BRICK_BLUE=0x6d6e67
 GRAY_ROOF=0x535951
 p.extrude(g,min(elevations(g))-.038,z+.234,0x888275,m=STONE)
 def section(points,c,m=BRICK):
  p.revolve(x,y,[(z+h,r)for h,r in points],c,BLANK,m,N=6,spin=spin,smooth=False)
 section([(.16,1.617),(.342,1.611),(.343,1.493),(.49,1.324),(.604,1.341),(.71,1.441)],0x8b8779,STONE)
 section([(.689,1.431),(.816,1.439),(.862,1.281),(3.382,1.289),(3.475,1.39)],BRICK_BLUE)
 section([(3.379,1.344),(3.49,1.54),(3.697,1.538),(3.734,1.679),(3.934,1.658),(4.087,1.119)],GRAY_ROOF)
 section([(4.032,1.124),(4.173,1.167),(4.249,.991),(5.54,.991),(5.67,1.217)],BRICK_BLUE)
 for h0,r,h1 in ((3.802,1.719,4.194),(5.621,1.552,6.879)):
  section([(h0-.165,r*.824),(h0-.052,r*.91),(h0,r),(h0+.118,r),(h1,.834 if h0<4 else .168)],GRAY_ROOF,CLAY)
  for k in range(6):
   a=spin+pi*k/3
   def pt(t,h):return x+t*cos(a),y+t*sin(a),z+h
   v=[pt(.254 if h0>4 else .828,h1+.029),pt(r*.748,h0+.37),pt(r*.986,h0+.266),pt(r*1.058,h0+.387),pt(r*1.099,h0+.597)]
   for left,right in zip(v,v[1:]):p.beam(left,right,.109,.137,0x777466,m=CLAY)
   p.pipe(pt(r*.714,h0-.104),pt(r*.714,h0-.591),.073,0x78746b,m=BRICK,N=6,r2=.119)
 section([(6.827,.181),(6.948,.261),(7.092,.192),(7.16,.247),(7.359,.207),(7.451,.097),(7.60,.034)],0x736e60,STONE)
 p.section('惜字孔、题额与叠涩')
 fronts=[]
 for i in range(6):
  a=spin+(i+.5)*pi/3
  f=Face.axis(p,x+1.118*cos(a),y+1.118*sin(a),1.288,a+pi*.5)
  fronts.append(f)
  f.band(z+.914,.105,.154,0x898376,.093,STONE)
  f.panel(0,.017,z+2.127,1.041,1.737,0x656760,BRICK)
  for t in (-1,1):
   f.post(t*.507,.073,z+2.144,.107,.115,2.288,0x888477,STONE)
   f.strip(0,.113,z+2.17+t*1.019,1.189,.147,.153,0x817e70,STONE)
  f.strip(0,.161,z+3.365,1.428,.235,.122,0x77766b,BRICK)
  f.strip(0,.227,z+3.484,1.471,.264,.089,0x7c7c70,BRICK)
  f.panel(0,-.239,z+4.986,.667,.955,0x545b53,STONE)
  for s in (-1,1):f.post(s*.337,-.176,z+4.939,.091,.126,1.264,0x817f72,BRICK)
  for j in range(5):
   u=(j-2)*.214
   f.box(u,.172,z+3.297,.131,.189,.247,0x706e61,BRICK)
   f.box(u*.787,-.123,z+5.515,.098,.184,.191,0x777268,BRICK)
 # Opening faces approximately northwest in the global frame.
 f=min(fronts,key=lambda q:abs(((q.angle-pi/2+ANGLE-.75*pi)+pi)%(2*pi)-pi))
 f.panel(0,.092,z+2.109,.546,.688,0x272724,0)
 f.curve(Point(0,z+2.412).buffer(.272,quad_segs=6),.071,.037,0x262621,0)
 for j in range(8):
  a=j*pi/8;b=(j+1)*pi/8
  f.blade(cos(a)*.309,z+2.403+sin(a)*.309,cos(b)*.309,z+2.403+sin(b)*.309,.072,.119,0x998e7b,STONE)
 f.box(0,.101,z+1.79,.773,.222,.087,0x777166,STONE)
 f.print('字庫',0,.111,z+2.907,.548,.227,0xb7a689,BLANK,575,.012,tol=.018)
 f.box(0,.104,z+1.371,.699,.039,.429,0xb9b4a6,STONE)
 for k in range(5):f.panel(0,.131,z+1.507-k*.068,.585-.016*(k%3),.017,0x757166,STONE)
 for step in (-1,1):
  a,b=f.xy(step*1.229,.564)
  p.luminaire(a,b,grade(a,b)+.276,2.813,.428,0)
 finish(p,doc,ZIKU,'北糠市街字库',1,
  '地图六角轮廓定位。双层青砖形制与约七点六米高度参考公开报道，砖雕、惜字孔和题额为推测重绘。',[TOWER_SOURCE,TOWER_MEDIA])
def screen(doc):
 x,y=-1.194,-53.607
 p=Site();p.section('白墙、灰砖压顶与石须弥座')
 f=Face.axis(p,x,y,16.814,-.016)
 z=grade(x,y)+.226
 f.box(0,0,z+.307,f.w+.651,1.314,1.81,0x706d62,BRICK)
 f.box(0,0,z+1.133,f.w+.611,1.418,.203,0x9e9580,STONE)
 f.box(0,0,z+2.804,f.w,.831,3.178,0xe3dfce,0)
 f.box(0,0,z+4.327,f.w+.264,1.092,.237,0x7c7566,STONE)
 f.box(0,0,z+4.519,f.w+.447,1.314,.18,0x55594e,BRICK)
 for sign in (-1,1):
  u=sign*8.172
  f.box(u,0,z+2.637,.498,1.169,3.561,0x8d8978,BRICK)
  f.box(u,0,z+4.241,.657,1.326,.212,0x5d6055,STONE)
  f.box(u,0,z+.463,.861,1.471,1.691,0x817c6d,BRICK)
  f.box(u,0,z+1.217,.932,1.649,.194,0x9e957e,STONE)
  q=f if sign<0 else Face(p,f.b,f.a)
  name='福祿壽'if sign<0 else '精妙冠世'
  # Each character is a separate original Noto-based panel. No rubbing
  # or relief is copied from a photograph.
  for k,t in enumerate(name):
   center=(k+.5-len(name)*.5)*(3.426 if sign<0 else 2.847)
   q.print(t,center,.441,z+2.756,1.717,1.821,0x453d2f,BLANK,782,.064,tol=.009)
   if sign<0:ring(q,center,.446,z+2.736,1.294,.041,0x8c8772,STONE,n=32)
  for u in (-7.682,7.682):
   q.post(u,.472,z+2.777,.111,.167,2.791,0x918e80,STONE)
   for d in (-1,1):
    for k in range(4):
     q.blade(u,z+1.277*d+2.756-k*.112*d,u*.937,z+1.277*d+2.757-.117*k*d,.044,.501,0x817969,STONE)
  for t in (.431,1.013):
   q.band(z+t,.162,.112,0x827e73,.728,STONE)
  for j in range(14):
   q.panel((j-6.5)*1.147,.671,z+.717,.923,.389,0x7e7a70,STONE)
  for u in (-6.128,-2.224,2.224,6.128):
   a,b=q.xy(u,1.294)
   p.luminaire(a,b,grade(a,b)+.251,3.192,.371,0)
 hall_roof(p,x,y,18.179,2.512,f.angle,z+4.586,z+5.358,0.,True,False)
 p.finish(doc,'大慈寺 · 漫广场照壁',(x,y),source='photo',estimated=True,oid='dc-screen',use='landmark',
  links=[CHINESE,LETTERS,osm('r19870910')],detailText='照壁按山门与水池相对位置布置。面向寺院的精妙冠世、背面的福禄寿据游记重绘，具体高度、书法及门前间距待核。')

def level_pools(g,step=.462):
 # Clip the individual 32 m terrain triangles against height intervals.
 # Every water surface stays horizontal. The elevation bands are an
 # explicit DEM adaptation, not a claim that the pool has these steps.
 low=min(elevations(g));high=max(elevations(g))
 tree=terrain_cells()
 pools={}
 for index in sorted(tree.query(g)):
  cell=tree.geometries[index]
  if not cell.intersects(g):continue
  a,b,c=sh.get_coordinates(cell)[:3]
  initial=[(x,y,grade(x,y))for x,y in (a,b,c)]
  def clip(points,h,sign):
   out=[]
   for p,q in zip(points,points[1:]+points[:1]):
    za=(p[2]-h)*sign;zb=(q[2]-h)*sign
    if za>=0:out.append(p)
    if (za<0)!=(zb<0):out.append((*at(p,q,za/(za-zb)),h))
   return out
  for j in range(ceil((high-low)/step)+1):
   z=low+step*j
   outline=clip(clip(initial,z,1),z+step,-1)
   if len(outline)<3:continue
   patch=g&Polygon([t[:2]for t in outline])
   if patch.area>.008:pools.setdefault(j,[]).append(patch)
 for key,patches in sorted(pools.items()):
  pad=sh.union_all(patches,grid_size=.0001)
  yield pad,min(high,low+(key+1)*step)
def splash(doc):
 p=Site();p.section('漫广场水池与护沿')
 levels=[]
 for g,h in level_pools(LAKE):
  levels.append(round(h+BASE+.223,3))
  p.extrude(g,min(elevations(g))-.079,h+.223,0x4b7370,m=WATER)
  p.extrude(g-g.buffer(-.071,join_style='mitre'),h-.271,h+.24,0x676e68,m=STONE)
 # A narrow coping and low guard around the actual polygon. The outside
 # footway remains at ground level on all four sides of the reflecting pool.
 for a,b in outlines(LAKE):
  f=Face(p,a,b)
  n=max(2,ceil(f.w/1.481))
  for i in range(n):
   start=f.xy(f.w*(i/n-.5),.087);end=f.xy(f.w*((i+1)/n-.5),.087)
   z0=grade(*start);z1=grade(*end)
   p.beam((*start,z0+.48),(*end,z1+.48),.238,.614,0x747670,m=STONE)
   p.beam((*start,z0+.8),(*end,z1+.8),.32,.081,0xb3b1a4,m=STONE)
   if i%3==0:p.beam((*start,z0+.696),(*end,z1+.696),.249,.048,0xfbe5ad,bulb(SOFT,.431),LED)
 p.finish(doc,'太古里 · 漫广场水池',center(LAKE),source='photo',oid='w1160111456',use='landmark',
  estimated=True,links=[osm('w1160111456'),BASIN],surfaceZ=levels,
  detailText='水域据地图。地形网格有约三米高差，游戏里分段设水平水面和护沿，分级为地形适配。')
def wayfinder(p,x,y,h,a,title,direction):
 z=grade(x,y)+.238
 f=Face.axis(p,x,y,.896,a)
 f.box(0,0,z+h*.5-.014,f.w,.173,h+.064,0x242925,METAL)
 f.box(0,0,z+.087,f.w+.083,.246,.232,0x41423d,METAL)
 for q in (f,Face(p,f.b,f.a)):
  q.panel(0,.098,z+h-.128,q.w,.078,0xe7c861,LED,bulb(SOFT,.528))
  q.print(title,0,.109,z+h-.472,.717,.191,0xf7efdd,bulb(SOFT,.683),549,0,'sans',.022)
  q.print('TAIKOO LI',0,.109,z+h-.736,.668,.096,0xddd5be,bulb(SOFT,.565),568,0,'sans',.018)
  q.panel(0,.101,z+h-1.011,.723,.01,0xa4894e,COPPER)
  for i,t in enumerate(direction):
   q.print(t,0,.124,z+h-1.436-.281*i,.216,.221,0xe9cf8c,bulb(SOFT,.637),474,0,'sans',.021)
  for j in range(3):
   q.panel(0,.102,z+.594+j*.077,.481-(j%2)*.12,.014,0xc8c1ab,LED,bulb(SOFT,.432))
def paving_joints(p,line,width,col,seed):
 # Grouted stone slabs follow the slope. Clip the strip around sharp
 # corners rather than overlapping two rows on a turn.
 choices=(0x92938d,0xa5a59c,0x9f9f96,0x9b9b93,0x999890,0xadada2)
 for a,b in zip(line.coords,list(line.coords)[1:]):
  f=Face(p,a,b)
  if f.w<2.18:continue
  rows=max(2,round(f.w/1.358));n=max(2,round(width/.813))
  for i in range(rows):
   u1=(i/rows-.5)*f.w+.009;u2=((i+1)/rows-.5)*f.w-.009
   for j in range(n):
    v1=(j/n-.5)*width+.008;v2=((j+1)/n-.5)*width-.008
    c=choices[(5*i+7*j+seed+i*j)%len(choices)]
    if j in (0,n-1) and seed%2==0:c=0x797c76
    surface_mesh(p,f.xy(u1,v1),f.xy(u1,v2),f.xy(u2,v2),f.xy(u2,v1),c,.264+.003*(seed%4))
  for sign in (-1,1):
   v=sign*width*.503
   pathstrip(p,[f.xy(-f.w*.497,v),f.xy(f.w*.497,v)],.092,col,.291)
   for j in range(1,round(f.w/6.18)):
    u=f.w*(j/round(f.w/6.18)-.5)
    surface_mesh(p,f.xy(u-.513,v-.058),f.xy(u-.513,v+.058),f.xy(u+.513,v+.058),f.xy(u+.513,v-.058),0xf7e5c3,.301,LED,bulb(SOFT,.497))
def jets(p):
 # Stylised flush fountain heads in the commercial plaza. Leave the
 # north-south centre aisle open into the shop.
 for side in (-1,1):
  for j in range(11):
   x=109.97+side*(4.211+sin(j*.48)*1.619);y=-144.609+j*1.461
   z=grade(x,y)+.254
   h=.646+1.527*abs(sin(.43*j+.21*side))
   p.revolve(x,y,[(z-.021,.298),(z+.021,.277),(z+.041,.246)],0x828880,BLANK,METAL,N=8)
   p.revolve(x,y,[(z+.051,.219),(z+.058,.125)],0xc4d6d3,bulb(LEDWHITE,.747),LED,N=8)
   p.pipe((x,y,z+.044),(x,y,z+h),.055,0xabcdef,bulb(LEDWHITE,.338),WATER,N=5,r2=.041)
   for k in range(4):
    theta=k*pi*.5+j
    def at_height(t):
     a=.095*t+.304*t*t*t
     return x+a*cos(theta),y+a*sin(theta),z+.056+h*(4*t*(1.-t))*(.817+.068*k)
    for tick in range(5):
     point=at_height(tick*.166)
     target=at_height((tick+1)*.166)
     c=0xcce3eb if (k+tick)%3 else 0xaccbdc
     p.pipe(point,target,.019,c,bulb(LEDWHITE,.647),WATER,N=4,r2=.014,caps=False)
    for t in (.871,.934,.984):
     p.pipe(at_height(t),at_height(t+.02),.016,0xd8e7ef,bulb(LEDWHITE,.625),WATER,N=3,caps=False)
   if j%3==0:p.luminaire(x,y,z+.052,1.84,.291,2)
def plaza(doc):
 p=Site();p.section('沿街石铺地与街心路缘')
 foot=(SHOPS&box(-103.,-202.,183.,169.))-CAMPUS-LAKE-LAND['w653814117']
 paving(p,foot,.204,0x9d9b90,WALK)
 for g in (COURT,EDGE,box(92.4,-150.,124.866,-124.49)):
  paving(p,g,.222,0xa8a597,STONE)
  paving(p,g-g.buffer(-.728,join_style='mitre'),.231,0x86867f,STONE)
 for i,(oid,way)in enumerate(PEDESTRIAN.items()):
  width=4.52 if DATA['walks'][oid]['name']else 3.393
  if oid=='w653814111':width=2.972
  # Interior footways only. Avoid painting over the perimetric roads.
  segments=sh.get_parts(way&foot)
  for g in segments:
   if g.geom_type=='LineString'and g.length>3.:
    paving_joints(p,g,width,0x50534f,i)
 for x in (-22.745,-19.103,21.482):
  pathstrip(p,[(x,-85.673),(x,-78.394)],.148,0x62645f,.246)
 for y in (-40.1,-51.12,-77.747,-84.987):
  pathstrip(p,[(-22.738,y),(18.147,y)],.154,0x62645f,.246)
 p.section('标识、街角座凳与景观')
 for x,y,a,t in ((-.498,-91.063,0,'大慈寺'),(14.662,-49.101,-.123,'漫广场'),(65.174,-40.643,0,'东里'),
                (100.067,-147.51,.041,'东里'),(-62.48,-47.103,pi,'西里'),(-62.207,-92.31,pi,'中里'),
                (13.115,-151.85,0,'北糠市街'),(-67.291,-166.187,pi*.5,'笔帖式街'),(135.371,-76.826,-pi*.5,'东里广场')):
  wayfinder(p,x,y,3.697,a,'太古里',t)
 for i,(x,y,a)in enumerate(((-15.361,-78.327,0),(14.4,-78.761,0),(6.637,-78.571,0),
   (-18.117,-52.497,0),(-12.486,-52.42,0),(15.793,-52.473,0),(54.734,-49.16,0),
   (73.173,-42.,0),(82.296,-41.83,0),(61.637,29.98,pi*.5),(61.863,51.881,pi*.5),
   (61.534,71.036,pi*.5),(138.747,-79.056,-.073),(150.616,-79.443,0),
   (120.661,-138.147,pi*.5),(97.214,-131.672,-pi*.5))):
  if Point(x,y).distance(SPINES)<1.924:continue
  bench(p,x,y,grade(x,y)+.228,a,w=2.345)
  q=Face.axis(p,x,y,3.214,a)
  for t in (-1,1):
   xx,yy=q.xy(t*1.827,.063)
   if Point(xx,yy).distance(SPINES)<1.51:continue
   bamboo(p,xx,yy,grade(xx,yy)+.221,1.378+.119*(i%3),31*i+t,3)
 p.section('商业广场喷水点')
 jets(p)
 p.finish(doc,'成都太古里 · 商街与广场',(2.818,-117.873),source='photo',oid='w430133363',use='landmark',
   estimated=True,links=[osm('w430133363'),SWIRE,BOOK,LIGHTING,FOUNTAIN],detailText='商街、广场和步道中心线沿用地图。东广场喷泉参考开业后报道。石板、导向牌、射灯、座凳、植栽及喷水点为体验性布置。')
def public_space(doc):
 for oid in SHELTER:cover(doc,oid)
 paper_tower(doc);screen(doc);splash(doc);plaza(doc)
