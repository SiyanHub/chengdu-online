"""SKP Park north. The opening in the square canopy, stepped curb,
vents and drop-shaped lawn are identified on the May 2023 overhead view."""
from skpgalleria import *
def stepwell(p,g,z0,z,N=12,d=.421):
 h=(z-z0)/N
 q=g
 for i in range(N):
  u=q.buffer(-d,join_style=2);e=z-i*h
  flat(p,q-u,e,0x868884,bulb(WHITE,.143),MARBLE)
  lift(p,u,e-h,e,0x686766,bulb(WHITE,.078),MARBLE)
  if i%3==0:flat(p,(q-u)-u.buffer(d-.051,join_style=2),e+.01,0xA7A69C,bulb(TAN,.579),METAL)
  q=u
 return q
def nth(u,v):
 return 192.98-(v-331)*.1496,-726.95-(u-665)*.1494
def central(m,p,g):
 o=Place(*P,ROT,p.elev)
 o.section('北馆 · 逐层叠落的下沉庭院')
 x,y=p.footprint(NORTH)
 base=PL-1.913
 q=stepwell(o,g,base,PL,12,.467)
 r=p.g(NORTH)
 hole=rnd(x-5.15,y-5.24,x+5.146,y+5.227,.11)
 z=base+5.067
 flat(o,q-hole,base,0x5B5C5C,bulb(TAN,.199),MARBLE,h=.217)
 for side in [-1,1]:
  for delta in (-4.831,0.,4.831):
   a=(x+delta,y+side*17.857,base+1.113)
   b=(x+delta,y+side*23.339,PL+1.119)
   o.pipe(a,b,.057,0xB1ADA6,bulb(TAN,.429),METAL,N=7)
   for t in (.06,.5,.94):
    p0=blendpt(a,b,t)
    o.pipe(p0,(*p0[:2],p0[2]-1.247),.038,BRONZE,bulb(WHITE,.117),METAL,N=7)
 o.section('北馆 · 香槟色悬挑与玻璃灯带')
 top=sh.box(x-12.055,y-14.835,x+12.073,y+14.718)-hole
 flat(o,top,z+.182,0xDFD2C0,bulb(WHITE,.449),METAL,h=.519)
 outer=r-sh.box(x-12.01,y-11.95,x+12.012,y+11.946)
 flat(o,outer,z+.152,0x8297A2,bulb(ICE,.384),GLASS,h=.403)
 for j in [-1,1]:
  for t in np.arange(-13.63,14.,1.368):
   o.block(x+13.499*j,y+t,z+.163,3.01,.067,.128,ALABASTER,bulb(TAN,.385),METAL)
   o.block(x+t,y+13.499*j,z+.163,.063,3.,.121,ALABASTER,bulb(TAN,.331),METAL)
  o.block(x,y+13.394*j,z+.196,23.93,2.997,.159,0xDED1C4,bulb(WHITE,.349),METAL)
  for s in (-1,1):o.beam((x+5.17*s,y+5.186*j,z+.218),(x+15.*s,y+14.92*j,z+.213),.083,.064,GOLD,bulb(WHITE,.164),METAL)
 for k in range(-5,6):
  for j in [-1,1]:
   o.block(x+k*2.231,y+8.613*j,z+.194,.031,6.673,.033,0xA39887,bulb(AMBER,.211),METAL)
   o.block(x+8.616*j,y+k*2.231,z+.195,6.75,.031,.026,0xA69984,bulb(AMBER,.211),METAL)
 terrace(o,r,z+.259,.194,.613,0x917D66,bulb(TAN,.614),METAL)
 terrace(o,hole,z+.156,.164,.781,0x928372,bulb(AMBER,.389),METAL)
 for s in [-1,1]:
  # The two escalators are visible through the square skylight.
  flights(o,(x-5.01,y+2.082*s),(x+5.03,y+2.082*s),base,L1,3.593,True,0x868686)
  for sy in (-1,1):
   o.beam((x-5.015,y+2.08*s+1.762*sy,base+1.133),(x+5.02,y+2.08*s+1.762*sy,L1+1.136),.26,.189,GRAPHITE,bulb(WHITE,.159),METAL)
  a=(x+10.886*s,y+11.096*s);b=(x+10.886*s,y-11.096*s)
  screen(o,b,a,base,z-.258,1,spacing=1.477,fin=.079,sill=.163,night=.265,glass=0x6A8188,metal=0xB1B3AD,glow=.834)
  o.block(x+10.97*s,y,z-.51,.33,22.584,.745,0x9F8763,bulb(TAN,.538),METAL)
  o.block(x+11.132*s,y,z-.94,.213,22.183,.113,ALABASTER,bulb(TAN,1.941),LED)
  o.block(x+11.73*s,y,base+1.737,1.228,4.27,3.626,0xA9B9B4,bulb(ICE,.347),GLASS)
  for v in (-1,1):
   o.block(x+s*11.436,y+v*10.847,base+2.457,.402,.381,5.3,0xA88858,bulb(TAN,.621),METAL)
   o.block(x+s*7.12,y+v*10.846,base+2.446,.306,.351,5.299,BRONZE,bulb(TAN,.47),METAL)
  o.block(x,y+11.723*s,z-.711,22.871,.947,.913,0xCBBFA9,bulb(TAN,.296),METAL)
  a=pi if s>0 else 0.
  letters(o,'成都 SKP',x,y+12.223*s,z-.71,4.159,.654,ALABASTER,bulb(WHITE,1.541),METAL,a,.087,tol=.007)
  o.luminaire(x,y+12.27*s,base+1.992,11.46,.962)
  for e in [-1,1]:o.luminaire(x+s*11.45,y+8.04*e,base+2.614,11.73,.927)
 centre(o,x,y,PL)
 o.export(m,'成都 SKP · 北馆入口',oid=NORTH,key=KEY,replaces=[NORTH],source='photo',area=round(r.area,1),use='commercial',span=3.42,basis='地图与屋顶俯视图',links=REFS,
  detailText='屋顶外圈依据地图约为 30 × 30 米。方井、两道扶梯、天窗、铺地、花园和周边台阶位置参照 2023 年屋顶航拍图。高度和设备为近似复原。')
def flowerbeds(p,g):
 # Irregular ribbons of golden perennial, salvia and spring bulbs near the inset paths.
 rng=random.Random(618958)
 rose=[0xBB6F4E,0xA86F7D,0xC5ADB7,0xCB9F75]
 gold=[0xB79631,0xD5BE61,0xB9B03B,0x827935]
 for j,group in enumerate(parts(p,g)):
  q=group.buffer(-.85,quad_segs=3)
  if q.area<18.:continue
  for part in parts(p,q):
   ring=part.exterior
   for i,step0 in enumerate(np.arange(1,ring.length,33.836)):
    if rng.random()<.413:continue
    c=rng.choice([gold,gold,rose]);limit=step0+rng.uniform(4.83,14.138)
    for s in np.arange(step0,min(limit,ring.length),.54):
     x,y=ring.interpolate(s).coords[0];dx,dy=rng.uniform(-.153,.158),rng.uniform(-.194,.19)
     r=.393+rng.random()*.317
     p.ellipsoid(x+dx,y+dy,PL+.239,r,r*.96,.111+rng.random()*.227,rng.choice(c),bulb(TAN,.117),FOLIAGE,6,4)
def extras(p):
 marks=[]
 for u,v in [(434,83),(253,209),(243,510),(391,579),(955,79),(941,197)]:
  x,y=nth(u,v);r=3.043
  p.revolve(x,y,[(PL-.137,r),(PL+.929,r),(PL+1.028,r-.169)],0xAAA490,bulb(TAN,.245),METAL,22)
  p.revolve(x,y,[(PL+.987,r-.33),(PL+1.073,r-.33)],0x476038,bulb(WHITE,.038),LAWN,24)
  marks.append(disk(x,y,r+.29))
 for u,v,w,d in [(149,242,4.03,8.423),(127,443,8.563,3.233),(1005,452,12.02,7.362),(1068,337,2.927,3.18),(428,706,6.31,13.141),(1060,614,8.1,5.42)]:
  x,y=nth(u,v)
  p.block(x,y,PL+.657,w,d,1.346,0x8C8768,bulb(TAN,.262),METAL)
  p.block(x,y,PL+1.379,w+.085,d+.091,.259,0x807C55,bulb(WHITE,.136),STONE)
  p.block(x,y,PL+1.551,w-.384,d-.38,.191,0x5F7832,bulb(WHITE,.122),LAWN)
  marks.append(sh.box(x-w*.5-.2,y-d*.5-.2,x+w*.5+.2,y+d*.5+.2))
 return sh.union_all(marks)
def meridian(p,q):
 p.section('北馆 · 水滴草坪与构图铺装')
 pond=roundcorner(p.poolsXY['w1242432495'],7.248,3)
 # In the spring site view this mapped basin is a continuous bright lawn.
 # Keep the original water polygon for the atlas/source layer.
 flat(p,pond,PL+.093,0x7D8941,bulb(WHITE,.113),LAWN)
 terrace(p,pond,PL+.123,.083,.126,0x9A987A,bulb(TAN,.179),METAL)
 g=sh.box(188.843,-660.138,197.946,-651.014)
 flat(p,g-g.buffer(-2.597),PL+.035,ALABASTER,bulb(WHITE,.274),MARBLE)
 for x,y,w,d in [(185.3,-701.1,1.64,5.432),(200.,-701.19,1.724,5.441),(204.5,-752.,2.178,5.137),(170.,-751.18,4.31,3.141),(216.,-704.225,4.397,6.146)]:
  g=sh.box(x-w*.5,y-d*.5,x+w*.5,y+d*.5)
  flat(p,g-q,PL+.03,0xE0DBCF,bulb(WHITE,.291),MARBLE)
 return pond
def park(m,p):
 # Reference path completely circumscribes the northern island. The park
 # polygon has multiple open bays which stay free of planting.
 ex=sh.Polygon(p.path(32485))
 island=roundcorner(ex,10.,2).buffer(1.051,quad_segs=5)&CUT.buffer(-.71)
 g=p.gardens[NORTHPARK]
 p.section('北馆 · 隐入公园的双层立面')
 sidewall(p,island,doors=True)
 gatefold(p,73.362,-721.051,-1,45.041)
 q=rnd(169.418,-750.201,216.587,-703.477,.137)
 central(m,p,q)
 voids=sh.union_all([sh.box(135.848,-752.08,142.286,-737.036),sh.box(135.848,-714.39,142.286,-699.12)])
 flat(p,(island-q)-voids,PL,0xAEAFA7,bulb(WHITE,.188),MARBLE)
 lift(p,voids,L1,PL,0x92785C,bulb(TAN,.216),LACE)
 for shaft in sh.get_parts(voids):
  flat(p,shaft,L1-.02,0x9E917B,bulb(TAN,.469),MARBLE)
  for x0 in (135.863,142.273):
   sidewalk(p,sh.LineString([(x0,shaft.bounds[1]),(x0,shaft.bounds[3])]),PL)
   p.luminaire(x0,shaft.centroid.y,L1+1.87,7.23,.91)
 pond=meridian(p,q)
 skip=sh.box(127.253,-737.,148.819,-714.47)
 shell=rnd(124.65,-741.19,149.106,-711.122,1.73)
 # A pair of recessed stairs axes marked either side of a mechanical light well.
 for y,k in [(-699.12,32517),(-752.08,32518)]:
  s=1 if y>-726. else -1
  x=139.067
  p.path(k)
  # Negative rises are mirrored; the mouth at grade has guard rails.
  flights(p,(x,y),(x,y-12.895*s),PL,L1,6.237,True,0x90938F,2)
 p.section('北馆 · 花园与曲折小径')
 paths=[]
 for k in range(32486,32529):
  if k not in p.paths or k in [32489,32496,32497,32501,32502,32517,32518] or 32503<=k<=32514:continue
  g0=p.path(k)
  w=3.451 if k in (32486,32487,32490,32494,32528) else 1.946
  paths.append(path(g0.coords,w,3))
 openings=[];links=[]
 for key in (32489,32502,32501):
  u=p.path(key).coords[0]
  x=u[0]
  y=sh.get_coordinates(island.intersection(sh.LineString([(x,-810),(x,-766)])))[:,1].min()
  conn=sh.box(x-5.145,-804.,x+5.145,-779.)
  links.append(conn)
  openings.append(conn)
  flights(p,(x,y+.122),(x,-800.868),PL,PL,9.835,False)
 flights(p,(193.744,-645.821),(193.744,-643.822),PL,PL,9.84,False)
 openings.extend([sh.box(188.63,-652.14,199.02,-639.),sh.box(245.,-749.76,281.,-705.33)])
 links.extend(openings)
 walks=sh.union_all(paths+links)
 marks=extras(p)
 p.used.update([32496,32497])
 green=roundcorner(g,6.1,2)&island.buffer(-1.952)
 beds=(green-sh.union_all([marks,q.buffer(.71),pond.buffer(3.039),walks,shell])).buffer(-.664,quad_segs=3).buffer(.658,quad_segs=3)
 beds=sh.union_all([f for f in sh.get_parts(beds) if f.area>4.184])
 p.bed(beds,PL+.092,seed=15167,h=.896,coverage=.0321,clr=0x516634,flowers=False)
 flowerbeds(p,beds)
 flat(p,((walks&island)-q)-pond-voids,PL+.023,0xC9C4BC,bulb(WHITE,.311),MARBLE)
 sidewalk(p,island.boundary,cut=sh.union_all(openings))
 p.section('北馆 · 扶梯与设备平台')
 flat(p,skip,PL+.13,0xA4A098,bulb(WHITE,.24),METAL)
 for x0 in [131.,140.49]:
  p.block(x0,-726.,PL+.78,5.64,14.182,1.381,0x96988B,bulb(TAN,.197),METAL)
  for k in range(12):p.block(x0,-732.21+k*1.096,PL+1.567,5.126,.568,.198,0x555C5C,bulb(WHITE,.073),METAL)
