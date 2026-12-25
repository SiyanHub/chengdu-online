"""Financial centre ensemble. Six original petal buildings and the conference
centre. OSM outlines, daylighting courts, terraced green roofs derived using
architectural photographs. Storey counts are hypotheses unless identified.
"""
from icelace import *
from arbor import Garden
from stock import stock
from conservation import revise,proof
K='0_-2'
IDS=['w30525552'+str(i+1) for i in range(6)]
CENTRE='r19267363'
PARK=['w484309799','w481311782']
TOPS=[49.52,43.47,49.31,56.78,52.59,44.44]
FLOORS=[12,11,12,14,13,11]
SNOW=0xB3BCBF;BLUEGREY=0x526777;BAND=0x849496
ERAS=[(0x6D783E,0x919355,0x909F57,0x6C873F,0x707948,0x83975D)]
DAYLIGHT=(.65,.833,1.)
LAMP=(.053,.083,.139)
ROOF='花瓣轮廓取自 OSM，外立面和退台绿化按园区航拍近似。'
def register():
 a={}
 for i,oid in enumerate(IDS):
  origin=['CMAB 匹配估算 52.29 米，采用台阶层高估计。','按花瓣楼外形和相邻楼层高估计。','公开信息涉及 8 至 12 层，采用匹配 CBMF 估高。','拍卖介绍中的楼层范围为 1 至 14 层，按层高推算。','按楼长、航拍轮廓与相邻楼层高估计。','按楼长、航拍轮廓与相邻楼层高估计。'][i]
  a[oid]=proof(K,'evidence','天府国际金融中心 · '+str(i+1)+' 号楼',TOPS[i],FLOORS[i],ROOF+origin,kind='office',tags={'roof:shape':'flat'})
 a[CENTRE]=proof(K,'match','天府新城会议中心 · 7 号楼',24.7,0,'原图外形按航拍识别为蛋形拱顶，以匹配建筑估高 24.7 米为顶点。',kind='civic',tags={'roof:shape':'flat'})
 a['c1622717']=dict(key=K,omit='park',reason='CBMF 轮廓在新公园范围内。近年交子大道影像未见此处 80 米高层，保留原候选待核。')
 a['c3352580']=dict(key=K,omit='landmark',reason='南塔旁映射到露天回车场的边界，按实景保留回车空间。')
 for i,oid in enumerate(PARK):
  a[oid]=proof(K,'osm','金融中心 · '+str(i+8)+' 号楼覆土庭院',2.,0,'公园内低矮 2 米轮廓，按照片解读为覆土庭院，内侧景观仅示意。',kind='roof')
 for oid in ('c3361191','c3361192','c3361196','c3361200','c3361207','c3361211','c3361216','c497527'):
  a[oid]=dict(key=K,omit='landmark',reason='底图的零散窄小轮廓与花瓣楼外墙或地面植被和铺装重叠，按高位照片隔离。')
 revise(a)
def petal(model,g,i):
 # choose the outward orientation of the long axis
 centre=np.array(g.centroid.coords[0])
 xy=sh.get_coordinates(g)
 d=np.linalg.eigh(np.cov(xy.T))[1][:,-1]
 if d@(centre-[42,-8289])<0:d=-d
 a=atan2(d[1],d[0])
 p=Place(*centre,a)
 shape=max(sh.get_parts(into(g,p)),key=lambda it:it.area)
 shape=sh.orient_polygons(shape)
 inner=shape.buffer(-.984,join_style='mitre');roof=inner.buffer(-.632)
 levels=FLOORS[i];height=TOPS[i];rng=random.Random(i+9908)
 lobby=4.736;h=(height-lobby-.38)/(levels-1)
 X0,Y0,X1,Y1=inner.bounds
 split=levels-3
 dx=(X1-X0-14.88)/split
 p.section('首层 · 外廊与基座',MARBLE)
 p.extrude(shape,-1.75,.356,0xA3A4A3,bulb(DAYLIGHT,.087),MARBLE)
 core=inner.buffer(-1.026)
 p.extrude(core,.31,lobby,0x57707D,bulb(WHITE,.144),GLASS)
 for pt in np.arange(1,inner.length-1.,6.678):
  u,v=sh.line_interpolate_point(inner.exterior,pt).coords[0]
  p.revolve(u,v,[(.331,.432),(.75,.414),(.925,.244),(lobby,.244)],0xB2B8B7,bulb(WHITE,.148),METAL,N=7)
 p.section('逐层退台 · 玻璃幕墙',GLASS)
 for j in range(1,levels):
  z=lobby+h*(j-1);z1=z+h
  xi=X0+max(0,j-2)*dx
  s=inner&sh.box(xi,Y0-4,X1+1,Y1+4)
  if s.is_empty:continue
  p.extrude(s,z-.156,z+.129,0x7F8B8D,LAMP,METAL)
  for A,B in edge_loop(s):
   width=hypot(B[0]-A[0],B[1]-A[1])
   n=max(1,round(width/2.128))
   pts=np.linspace(A,B,n+1)
   for k,(u,v) in enumerate(zip(pts,pts[1:])):
    c=scaled(BLUEGREY,rng.uniform(.878,1.133))
    if k%3==0:lit=bulb(rng.choice(PALETTE),rng.uniform(.163,.452)) if rng.random()<.268 else bulb(DAYLIGHT,rng.uniform(.007,.038))
    blade(p,u,v,.029,z,z1,c,lit,GLASS)
    if k%2==0:
     q=u+.047*unit(np.array([v[1]-u[1],u[0]-v[0]]))
     p.q((*q,z),(*(q+unit(v-u)*.075),z),(*(q+unit(v-u)*.075),z1),(*q,z1),BAND,LAMP,METAL)
   blade(p,A,B,.061,z,z+.588,BAND,LAMP,METAL)
  p.extrude(s,z1-.126,z1+.097,0xC7C8BD,bulb(WHITE,.068),MARBLE)
  if j<2:continue
  # Roof gardens are cut from each floor plate. The new wall always lands
  # on that plate, including the inward-curved ends of the original outline.
  end=xi+dx if j<levels-1 else X1+1
  plot=sh.box(xi+.636,Y0-6,end-.462,Y1+6)&roof
  if plot.area<2:continue
  slices=4 if i in [3,4] else 3
  stripes=np.linspace(Y0-1,Y1+1,slices+1)
  for k,(l,r) in enumerate(zip(stripes,stripes[1:])):
   patch=sh.box(X0-1,l+.335,X1+1,r-.335)&plot
   for cell in sh.get_parts(patch):
    if cell.area<1.5:continue
    p.extrude(cell,z1+.097,z1+.293,rng.choice(ERAS[0]),bulb(DAYLIGHT,.026),FOLIAGE)
    perimeter(p,cell,z1+.313,.193,.195,0xBEC0B4,bulb(WHITE,.082),MARBLE)
    if k>0 and j+1<levels and cell.area>35:
     xmid=cell.centroid.x
     p.beam((xi+.27,l,z1+.45),(xi+dx,l,z1+h+.05),.428,.374,SNOW,bulb(WHITE,.184),METAL)
  p.beam((xi+dx-.443,max(Y0+1,plot.bounds[1]),z1+.287),(xi+dx-.443,min(Y1-1,plot.bounds[3]),z1+.287),.179,.27,BAND,bulb(WHITE,.073),METAL)
 p.section('弧面树枝纹遮阳层',METAL)
 # Thin continuous sunshade cut off at a smooth height envelope.
 edge=sh.segmentize(shape.exterior,3.65)
 q=np.array(edge.coords)
 x=q[:,0]
 apex=np.minimum(height+.068,lobby+h*(2.19+(x-X0)/dx))
 normal=np.gradient(q,axis=0)
 unitn=np.c_[normal[:,1],-normal[:,0]]/np.linalg.norm(normal,axis=1)[:,None].clip(.0001)
 def row(z):return np.c_[q,np.broadcast_to(z,len(x))]
 for u in range(1,levels):
  lower=lobby+h*(u-1)
  upper=lower+h
  a=row(np.minimum(lower,apex));b=row(np.minimum(upper,apex))
  for start,end in groups(np.minimum(apex[:-1],apex[1:])>lower+.064):
   frost(p,a[start:end+1],b[start:end+1],i+u,.11,METAL,(.076,.1,.137),SNOW,True)
   rail(p,a[start:end+1],.194,.148,BAND,bulb(DAYLIGHT,.157),METAL)
 rail(p,row(apex),.37,.339,0xCDD2CD,bulb(WHITE,.632),METAL)
 for u in range(0,len(q)-1,2):
  p.pipe((*q[u],lobby),(*q[u],apex[u]),.105,BAND,LAMP,METAL,N=6)
  r=q[u]-unitn[u]*1.388
  p.beam((*q[u],lobby),(*r,lobby),.172,.185,BAND,LAMP,METAL)
  p.beam((*q[u],apex[u]-.359),(*r,apex[u]-.564),.167,.145,BAND,LAMP,METAL)
 p.export(model,'花瓣楼 · '+str(i+1)+' 号楼',oid=IDS[i],use='office',span=height,key=K,floors=levels,area=round(g.area,2),source='evidence',basis='楼层与公开资料推算',detailText=ROOF+'总高及绿化布局为估计值。',replaces=[IDS[i]])
def groups(v):
 b=np.pad(v.astype('i4'),1);q=np.diff(b)
 return zip(np.flatnonzero(q==1),np.flatnonzero(q==-1))

def conference(m,g):
 # Low, pale ellipsoidal roof. Long crown skylight aligned north/south.
 p=Place(*g.centroid.coords[0],.0176+pi/2)
 profile=max(sh.get_parts(into(g,p)),key=lambda a:a.area)
 ratio=profile.area/(pi*61.74*37.03)
 p.section('会议中心 · 椭圆形玻璃门厅',GLASS)
 p.extrude(profile,-1.36,.6,0x9DA49F,LAMP,MARBLE)
 p.extrude(profile.buffer(-1.581),.574,9.348,0x495B61,bulb(WHITE,.257),GLASS)
 for a in angles(112):
  p.pipe((60.822*cos(a),36.321*sin(a),.559),(60.822*cos(a),36.321*sin(a),9.211),.109,0x95A7AE,bulb(DAYLIGHT,.097),METAL,N=6)
 p.section('轻质弧面屋盖 · 经线与采光缝',METAL)
 phi=np.linspace(0,TAU,133);rings=[]
 for j,u in enumerate(np.linspace(-.105,1.551,20)):
  pts=np.c_[61.815*cos(u)*np.cos(phi),37.07*cos(u)*np.sin(phi),np.ones(len(phi))*(8.427+16.273*sin(u))]
  if j:
   for i in range(len(phi)-1):
    code=0xE2DDCE if (i+j)%4 else 0xD6D3C5
    p.q(rings[-1][i],rings[-1][i+1],pts[i+1],pts[i],code,bulb(WHITE,.147+j*.004),METAL)
  rings.append(pts)
  if j%2==0 and j<=16:rail(p,pts,.078,.164,0xB8B8AC,bulb(WHITE,.25),METAL)
 for i in range(0,132,2):pipepath(p,[v[i] for v in rings],.063,0xC0BEB4,bulb(WHITE,.209),METAL,5,False)
 p.revolve(0,0,[(24.652,1.45),(24.7,.955)],PALE,bulb(WHITE,.188),METAL,16,d=.67)
 def pt(x,y):return (x,y,8.55+16.273*sqrt(max(.001,1-(x/61.815)**2-(y/37.07)**2)))
 ts=np.linspace(-49.821,49.821,53)
 for x1,x2 in zip(ts,ts[1:]):
  for v1,v2 in zip([-4.246,-2.135,0.,2.135],[-2.135,0.,2.135,4.246]):
   p.q(pt(x1,v1),pt(x2,v1),pt(x2,v2),pt(x1,v2),0x789196,bulb(DAYLIGHT,.317),GLASS)
   p.beam(pt(x1,v1),pt(x1,v2),.081,.091,SNOW,LAMP,METAL)
   p.beam(pt(x1,v2),pt(x2,v2),.088,.098,SNOW,LAMP,METAL)
 for y in (-4.276,4.276):pipepath(p,[pt(x,y) for x in ts],.159,0xCDCCBF,bulb(WHITE,.329),METAL,N=6)
 p.export(m,'天府新城会议中心',oid=CENTRE,use='civic',span=24.7,key=K,area=round(g.area,2),source='match',basis='匹配估高与航拍',detailText='7 号楼，外壳与采光顶轮廓依据公开照片重建。高度采用匹配建筑估值。',replaces=[CENTRE])
def courtyard(m,oid,g):
 x,n=g.centroid.coords[0];a=-.811 if oid==PARK[0] else 1.94
 p=Place(x,n,a);z=2.04
 shape=max(sh.get_parts(into(g,p)),key=lambda a:a.area)
 p.section('覆土绿化与内院',FOLIAGE)
 inner=sh.Polygon(circular(0,0,28,ry=11.94,n=49))
 p.extrude(shape-inner,-1.145,z,0x536E36,bulb(WHITE,.037),FOLIAGE)
 perimeter(p,inner,z+.084,.322,.289,0xA3A9A0,bulb(WHITE,.251),MARBLE)
 p.extrude(inner,-.86,.42,0x726351,bulb(WHITE,.065),MARBLE)
 for u in [-20,-16,-12,-8,-4,0,4,8,12,16,20]:
  d=sqrt(1-(u/28)**2)
  p.block(u,0,.55,1.83,19.2*d,.27,0x515F3D,bulb(WHITE,.047),FOLIAGE)
  for v in [-7.529,7.529]:p.ellipsoid(u,v*d,.89,.839,.84,.723,0x718047,bulb(WHITE,.052),FOLIAGE,8,4)
 p.export(m,'金融中心 · 低矮庭院',oid=oid,use='roof',span=2,key=K,area=round(g.area,2),source='osm',basis='地图标注与照片解读',detailText='地面低矮轮廓，覆土、天井与内部绿化按周边照片示意。',replaces=[oid])
def entrance(m):
 p=Place(-100.25,-8287.204,.0266)
 p.section('塔间广场和步行入口',MARBLE)
 g=sh.Polygon([(-51,-15),(-47,-39),(-37,-43),(-15,-38),(17,-38),(44,-21),(46,-7),(72,-7),(72,7),(46,7),(46,21),(19,39),(-24,42),(-47,35),(-52,15)])
 drape(p,g,.147,0xB7B9B1,bulb(WHITE,.132),MARBLE)
 for a in [-1,1]:
  for j in range(-3,6):
   v=np.array([[9.31*j-9.2,a*12.6],[9.31*j+6.91,0.]])
   walkway(p,v,.469,.178,0x919796,STONE,bulb(WHITE,.12))
  for j in range(-4,7):
   x=j*9.017
   if abs(j)<4:continue
   v=a*9.885
   lightpost(p,x,v,p.surface(x,v),6.384,pi*.5)
 for j in range(4):
  # small tree groups on corners of the forecourt
  for a in [-1,1]:
   x=-43.982+7.191*(j%2);y=(24.528+j*6.734)*a
   z=p.surface(x,y)
   p.block(x,y,z+.26,4.726,4.633,.378,0x9A9690,bulb(WHITE,.086),MARBLE)
   p.block(x,y,z+.494,4.184,4.071,.129,0x45612E,bulb(WHITE,.036),FOLIAGE)
   tree(p,x,y,z+.334,8.762,.47*j+2.48,j+941)
 a=Garden(p)
 a.clear(-4,0,99,32)
 a.clear(-45,0,21,81)
 # A forecourt over the two drop-shaped pools, with planted islands.
 fill=find_in("land",(-125,-8293,-121,-8280))['w629943608']
 clip=sh.box(-160,-8536,166,-8054)
 walks=[]
 for oid,g,rank,width,layer,*other in data('traffic/0_-2')[0]:
  if rank<=9 and not layer and g.intersects(clip):
   walks.append(g.buffer(width/2+(1.782 if rank>4 else .447)))
 paths=sh.union_all(walks)
 water=find_in('water',(-135,-8536,158,-8056))
 shapes={oid:g for g,oid,*_ in stock(K)[0] if oid in IDS+[CENTRE,'w475895964','w475895965']}
 walls=sh.union_all(list(shapes.values()))
 pool=sh.union_all(list(water.values()))
 lawn=(clip&fill.buffer(-4.1))-paths-walls.buffer(5.6)-pool-outside(sh.box(-52,-38,45,38),p)
 p.section('园区底层绿化与步道',FOLIAGE)
 drape(p,into(lawn,p),.103,0x557738,bulb(WHITE,.012),FOLIAGE)
 for oid,g in shapes.items():
  cur=into(g,p);edge=cur.buffer(5.57)-cur.buffer(-.55)
  if oid.startswith('w475'):continue
  drape(p,edge,.126,0xA3A9A6,bulb(WHITE,.074),MARBLE)
  coping(p,cur.buffer(2.),.15,.195,.054,0xE7DCC9,bulb(WHITE,.283),METAL)
 for oid,g in water.items():
  edge=into(g,p)
  coping(p,edge,.18,.39,.284,0xC7BA9E,bulb(WHITE,.286),MARBLE)
  drape(p,edge,.112,0x345666,bulb(BLUE,.063),WATER)
 for yn in (-1,1):
  walk=[(54,yn*46),(74,yn*64),(83,yn*46),(104,yn*61),(112,yn*53)]
  walkway(p,walk,1.894,.176,0xB1AB9C)
  for x in range(0,8):
   tx=-31+x*11.124;ty=yn*(59+abs(4-x)*3.146)
   if sh.Point(*p.geo(tx,ty)).within(lawn.buffer(-.82)):a.tree(tx,ty,7.627,2.713,0)
 p.export(m,'天府国际金融中心 · 塔间入口广场',**a.export())
def make():
 register();shapes={r[1]:r[0] for r in stock(K)[0]};m=GLB()
 for i,oid in enumerate(IDS):petal(m,shapes[oid],i)
 conference(m,shapes[CENTRE])
 for oid in PARK:courtyard(m,oid,shapes[oid])
 entrance(m)
 publish(m,'petals')
if __name__=='__main__':make()
