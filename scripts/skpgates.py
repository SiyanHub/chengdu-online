"""Street approaches and ventilation pavilions at Chengdu SKP.
Surveyed mapped crossings and paths preserved. Indicative low roofed
features take the place of pre-construction huts within the park."""
from skpgalleria import *
from skpfold import spine
from jincheng import station
def shoulders(p):
 belt=sh.box(-348.24,-859.6,301.6,-596.093)-CUT.buffer(2.941)
 outsidearea=outside(belt,p)
 drives=roadclip(p,KEY,outsidearea,2,.514)|p.path(13787).buffer(1.948)
 q=belt-drives
 # Use the block exterior for tree scatter but keep the access aisle open.
 return q
def seep(p,q):
 p.section('四环一侧 · 海绵绿地与滨路')
 rng=random.Random(23764)
 keys=[13790,13791,13793,13794,13829,13830,13831,32399,32400,32401,32402,32408,32425,32426,32427,32428,32429,32430,32433,32459,32460,32462,32463,32464,32475,32476,32477,32478,32479,32480,32481,32482,32483,13827]+[k for k in range(32503,32515)if k in p.paths and k!=32508]
 paths=[path(p.path(id).coords,3.471 if id in (13793,13794,32401,32428,32480)else 2.622,2) for id in keys]
 for k in range(137,259,40):
  paths.append(path([(k,-600),(k+4.1,-607),(k+19.464,-611.3),(k+23.561,-625),(k+28.3,-635.3),(k+28.61,-643)],1.872))
 for k in [-163.,-101.15,-35.655,28.881,105.,162.,218.]:
  paths.append(path([(k,-797),(k,-818.3),(k-4.2,-826),(k-8,-839),(k-9.,-849.71)],3.712))
 paths+= [path([(286.,-608.),(274.,-635.),(287,-669.),(287.,-713.),(271.,-729.),(283.,-767.),(279.,-787.)],3.81),
  path([(257.7,-728.3),(271.,-730.),(296,-729.)],9.973)]
 for kk in [13793,13794,32401,32428,32462,32463,32481]:p.used.add(kk)
 # Gaps in the continuous perimeter, including both transit gates.
 openareas=[sh.box(-265.,-657.,-231.,-598.),sh.box(-264.,-828.,-232.,-798.),sh.box(-62.,-660.,-9.,-629.926),sh.box(-141.,-645.,-121.,-627.45),sh.box(182.,-645.,201.,-633.),sh.box(-172.,-616.,-150.,-597.),sh.box(26.86,-614.,50.5,-594.),sh.box(-298.,-807.,262.,-800.),sh.box(251.,-747.,277.2,-709.26)]
 # Limit the plaza to the mapped perimeter's outer belt.
 solid=sh.union_all(paths+openareas)
 extra=[]
 for x in [-270.,-212.,-177.,-136.,-95.,-77.,-5.,19.,79.,111.,164.,228.]:
  w=(8.94+rng.random()*4.76)
  y=rng.choice([-633.5,-615.,-818.,-834.])
  g=rnd(x-w*.5,y-2.87,x+w*.5,y+2.87,.71)
  if not q.contains(g) or solid.intersects(g):continue
  extra.append(g)
  z=p.surface(x,y)
  h=rng.uniform(1.04,1.693)
  p.extrude(g,z-.551,z+h,0x626555,bulb(TAN,.147),LACE)
  flat(p,g.buffer(.12),z+h+.142,0x8C896B,bulb(TAN,.093),METAL,h=.221)
  flat(p,g.buffer(-.36),z+h+.184,0x5F6F3A,bulb(TAN,.041),LAWN,h=.132)
 for k in [13790,32400,32402,32428,32460,32475]:
  x,y=p.paths[k].coords[0]
  openareas.append(sh.Point(x,y).buffer(4.27))
 # Long entrances and vent curbs on east side, as seen behind SKP-S.
 marked=[]
 for x,y,w,d in [(-192.,-823.,68.4,8.63),(-94.,-821.,33.2,6.42),(-10.,-822.,39.9,6.828),(76.5,-824.,37.3,7.142),(189.,-819.,33.,7.934),(-265.,-827.,26.,7.7)]:
  g=rnd(x-w*.5,y-d*.5,x+w/2,y+d/2,1.07)
  if not q.covers(g):continue
  z=p.surface(x,y)+.135
  flat(p,g,z+.68,0x36545C,bulb(ICE,.137),GLASS,h=1.04)
  # Shallow curved glass louvres with a rolled end cap.
  for t in np.linspace(-w*.5+.24,w*.5-.24,round(w/1.742)):
   Y=np.linspace(y-d/2,y+d/2,7)
   pts=[(x+t,v,z+.604+.608*(1-((v-y)*2/d)**2))for v in Y]
   p.strip(pts,.139,.138,ALABASTER,bulb(WHITE,.321),METAL)
   for a,b in zip(pts,pts[1:]):p.q(a,b,(min(x+w*.5,b[0]+1.74),*b[1:]),(min(x+w*.5,a[0]+1.74),*a[1:]),0x6F939E,bulb(ICE,.214),GLASS)
  for s in [-1,1]:
   for i in np.arange(-w*.5+4.,w*.5,10.721):
    p.luminaire(x+i,y+d*.55*s,z+.395,4.153,.483)
  extra.append(g.buffer(.441))
 clear=sh.union_all([*paths,*openareas,*extra])
 paths=sh.union_all(paths)
 parks=sh.union_all([sh.box(-294.3,-638.26,265.5,-600.19),sh.box(-298.0,-853.6,260.34,-807.778),sh.box(267.,-853.,302.,-599.),sh.box(-347.,-850.,-314.2,-604.1)])
 grass=((parks&q)-clear).buffer(-.78,quad_segs=3).buffer(.773,quad_segs=3)
 grass=sh.union_all([f for f in sh.get_parts(grass)if f.area>9.1])
 def dr(q,z,c,m=MARBLE):fitted(p,q,lambda pts:sitegrade(p,pts,z),c,m,bulb(WHITE,.081),step=5.173)
 dr(q,.082,0xB2ACA4)
 dr(grass,.151,0x536637,LAWN)
 dr((paths&q)-grass,.176,0xC5C1B6)
 for g in parts(p,grass):
  for ring in [g.exterior,*g.interiors]:
   if ring.length<10.:continue
   for s in np.arange(2,ring.length,13.724):
    x,y=ring.interpolate(s).coords[0];z=p.surface(x,y)+.194
    p.block(x,y,z+.326,.165,.158,.706,0x61614D,bulb(AMBER,.171),METAL)
    p.block(x,y,z+.607,.179,.166,.107,0xE5C77E,bulb(TAN,1.969),LED)
    p.luminaire(x,y,z+.336,4.441,.692)
 # Sparse canopy, mounds and lower clipped foliage along the frontage.
 points=[]
 for q in parts(p,grass.buffer(-1.237,quad_segs=2)):
  if q.area<15:continue
  l,b,r,u=q.bounds
  count=ceil(q.area*(.031 if l>=265. or b<-800. else .023))
  sh.prepare(q)
  for i in range(18*count):
   if count<=0:break
   x,y=rng.uniform(l,r),rng.uniform(b,u)
   if not sh.contains_xy(q,x,y):continue
   if any(abs(x-a)<3.71 and (x-a)**2+(y-b0)**2<3.71**2 for a,b0 in points):continue
   p.gdn.tree(x,y,rng.uniform(3.6,6.7),rng.uniform(1.666,3.069),rng.choice((0,0,1,1,2,3)))
   points.append([x,y]);count-=1
   if rng.random()<.46:
    p.ellipsoid(x,y,p.surface(x,y)+.198,1.672,1.444,.581,0x52682D,bulb(WHITE,.092),FOLIAGE,7,4)
def signage(p,x,y,a,w):
 z=p.surface(x,y)+.172
 p.block(x,y,z-.091,w,1.096,.444,0xA9A494,bulb(WHITE,.147),STONE,a)
 for d in (-1.,1.):
  X,Y=axis(x,y,a,0,-.137*d)
  t=a if d==1 else a+pi
  letters(p,'SKP',X,Y,z+1.146,w*.641,2.016,0xADA69C,bulb(WHITE,1.26),METAL,t,.291,weight=500,spacing=.133)
  p.luminaire(*axis(x,y,a,0,-1.097*d),z+.348,7.21,.721)
def approach(p):
 p.section('成都 SKP · 绿轴与屋顶花园四周')
 q=shoulders(p)
 seep(p,q)
 p.section('天府大道 · 锦城广场东站')
 station(p,-161.348,-605.214,pi*.5,6.14,13.887,'锦城广场东 B')
 station(p,38.491,-605.735,-pi*.5,6.36,14.048,'锦城广场东 A')
 p.section('南馆 · 夹层天桥和小型廊盖')
 for A,B,stop in [(-642.11,-658.18,-614.78),(-802.638,-785.51,-819.977)]:
  flights(p,(-248.,A),(-248.,B),PL+.041,PL+.037,20.081,False)
  slope=p.surface(-248.,stop)+.168
  flights(p,(-248.,stop),(-248.,A),slope,PL+.041,20.041,False)
  s=1 if A>B else -1
  spine(p,-247.94,A+s*18.7,B+s*6.19,10.16,s)
  for x0 in (-257.16,-238.71):
   for y0 in np.linspace(A,B,6):
    p.luminaire(x0,y0,PL+.931,4.981,.736)
 # Level east-side passage joining the north garden landing to the public pavement.
 flights(p,(262.36,-728.),(274.6,-728.),PL+.017,p.surface(274.6,-728.)+.153,24.48,False)
 # Perimeter coping. Keep all bridge and stair approaches open.
 slots=[(-248.,20.08),(-195.614,10.37),(-161.17,7.34),(-131.06,7.99),(-101.32,7.34),(-67.8,8.71),(-35.87,49.2),(-6.51,8.55),(28.436,7.343),(58.024,10.52),(104.64,10.37),(162.44,10.53),(193.75,10.33),(218.35,10.45)]
 facing=[]
 for x,w in slots:
  for y in (-644.04,-800.55):
   if y<-770:
    if x==193.75:continue
    if x==-35.87:w=7.374
   if y>-700 and x in (104.64,162.44,218.35):continue
   facing.append(sh.box(x-w*.5-.201,y-2.4,x+w*.5+.201,y+2.4))
 facing.append(sh.box(262.,-741.,268.,-715.))
 sidewalk(p,CUT.boundary,PL,sh.union_all(facing))
 for k in [-1.,1.]:
  signage(p,-35.915+k*20.412,-632.416,pi,7.49)
 signage(p,-230.168,-641.379,pi,9.601)
 signage(p,208.543,-638.986,pi,8.069)
 return []
