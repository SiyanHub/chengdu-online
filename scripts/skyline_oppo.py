"""Chengdu OPPO Research & Development Tower. See research/skyline.md."""
from skyline_base import *
MAIN='w1212154634'
IDS=['w1406512'+str(i)for i in range(188,193)]
REF=['https://www.giannibotsford.com/projects/oppo-research-development-headquarters-tower/',
 'https://www.chimsen.com/cn/case/details/post-97.html',
 'https://www.skyscrapercenter.com/building/oppo-headquarters/30287']
# Six bays per long face. Ratios read from the architect's plan are normalised
# inside the four corners of the parent footprint. The elevations between
# the entrance and the top of the northern crown are photographic estimates.
BAYS=[5.91,3.49,6.08,2.70,11.95,3.45,11.88,2.51,6.18,3.12,5.98]
LEVEL=[24,24,35,35,42,42,42,42,42,31,31]
H=[116.9,110.55,165.55,158.7,206.,189.,195.7,189.,200.45,141.2,147.52]
LOBBY=10.32
def corners(p):
 g=singleton(p.into(shape(OPPO,MAIN,True)))
 assert p.domain.symmetric_difference(g).area<.002
 coords=np.asarray(g.exterior.coords)[:-1]
 nw,ne=sorted(coords[coords[:,1]>30],key=lambda a:a[0])
 sw,se=sorted(coords[coords[:,1]<-30],key=lambda a:a[0])
 # Preserve the mapped overall bearing and width. Local side-bay offsets
 # are inferred from floor plans. The installed slab areas have no sub-bays.
 w,e=[.78,2.98,.21,2.9,.98,2.81,.18,2.73,.98,2.88,.17],[.95,2.9,.12,2.73,.38,2.88,.15,2.78,.81,2.84,.17]
 rows=[];fractions=np.r_[0.,np.cumsum(BAYS)]/sum(BAYS)
 for j,(a,b)in enumerate(zip(fractions,fractions[1:])):
  def x(r):
   west,east=at(nw,sw,r),at(ne,se,r)
   return at(west,east,w[j]/35.62),at(east,west,e[j]/35.62)
  rows.append((x(a),x(b)))
 return rows
def mullions(f,bottom,top,width,deep=False):
 n=max(1,round(f.w/width))
 for i in range(n+1):
  u=(i-n/2)*f.w/n
  edge=i in (0,n);wide=not i%3
  c=METAL_LIGHT if edge or wide else MID
  t=.211 if edge else .121 if wide else .065
  depth=.343 if edge else .265 if wide else .157
  if deep:t*=.742
  f.post(u,depth,(top+bottom)/2,t,depth,top-bottom,c,METAL,bulb(ICE,.061 if edge else .016))
  if edge or wide:f.panel(u,depth+.016,(top+bottom)/2,t*.361,top-bottom,FROST,METAL,bulb(WHITE,.105 if edge else .036))
def ribbon(f,seed,j,zlow=0.,onlyEnd=False):
 high=H[j];top=H[j]-.062
 if high<=zlow+.01:return
 deep=j%2==1 or f.w<3.95
 tint=0x354959 if deep else 0x526875 if j in (4,6,10) else 0x495f6d
 if onlyEnd:tint=0x465968
 rng=random.Random(seed)
 if zlow<LOBBY:
  z=(zlow+LOBBY)/2
  f.panel(0,0,z,f.w,LOBBY-zlow,0x334956,GLASS,bulb(TEA,.107))
  f.band(.271,.122,.414,MID,.087,METAL)
  for z in (3.85,7.21,10.128):
   f.band(z,.119,.112,MID,.086,METAL)
   if z>9:f.panel(0,.116,z-.11,f.w,.041,FROST,LED,bulb(TEA,.316))
  mullions(f,zlow,LOBBY,1.49,deep)
  zlow=LOBBY
 if top<=zlow:return
 step=(189.-LOBBY)/41.
 zs=[LOBBY+step*i for i in range(42)]
 zlist=[zlow,*[a for a in zs if zlow+.23<a<top-.23],top]
 for z0,z1 in zip(zlist,zlist[1:]):
  z=(z0+z1)/2;h=z1-z0
  sky=z0>=zs[LEVEL[j]-1]-.23
  if sky:
   f.panel(0,0,z,f.w,h,0x58707a if not deep else 0x314248,GLASS,bulb(ICE,.063))
   for k in range(1,math.ceil(h/4.65)):
    f.panel(0,.038,z0+h*k/math.ceil(h/4.65),f.w,.084,0x465660,METAL)
   continue
  # Reflectance changes gently over groups of panes. Continuous projecting
  # mullions retain their relief at pedestrian and diagonal viewpoints.
  n=max(1,round(f.w/1.48))
  cluster=rng.random()<.32
  for i in range(n):
   u=(i+.5-n*.5)*f.w/n
   lit=cluster and rng.random()<.648
   c=scaled(tint,1.+.129*z/200+rng.uniform(-.052,.065))
   v=bulb(TEA,rng.uniform(.065,.224))if lit else bulb(ICE,.013)
   f.panel(u,0,z,f.w/n,h,c,GLASS,v)
   if lit and f.w>4.:
    f.panel(u,.021,z1-.68,f.w/n-.258,.166,0x829097,GLASS,bulb(TEA,rng.uniform(.54,1.17)))
    if i%2:f.panel(u-.104,.022,z0+.781,f.w/n-.551,.37,0x3e545b,GLASS)
   if rng.random()<.055:
    f.panel(u,.018,z+.31,f.w/n-.121,h*.681,0x77868c,GLASS,bulb(WHITE,.038))
  f.panel(0,.032,z0+.343,f.w,.683,scaled(tint,.812),GLASS,bulb(ICE,.011))
  f.panel(0,.055,z0+.067,f.w,.081,0x293a45,METAL)
  if deep:f.panel(0,.045,z1-.274,f.w,.225,0x263b47,METAL)
 mullions(f,zlow,top,1.48,deep)
 f.band(high-.101,.403,.202,METAL_LIGHT,.176,METAL,bulb(ICE,.061))
def plantings(p):
 from sitework import tree
 p.section('明日巴适公园边缘 · 林带与矮灯')
 park=p.into(shape(OPPO,'w1436936198',True))
 grass=sh.union_all([box(-42.,-26.,-28.,42.),box(-29.,39.1,-13.8,61.),box(13.8,39.1,37.,61.)])
 clip=park.intersection(grass)
 for oid,record in p.src['blocks'].items():
  if oid in IDS:continue
  clip=clip.difference(p.into(shape(OPPO,oid)).buffer(1.4))
 # Use the extent of the public park and keep the two entrances clear.
 # Plant positions, spring foliage and garden lamps are illustrative.
 for x in range(-42,37,3):
  for y in range(-27,61,3):
   g=clip.intersection(box(x,y,x+3,y+3))
   for points,t in triangulate(g):
    p.mesh([(a,b,p.surface(a,b)+.083)for a,b in points],t,0x758844,m=53)
 rng=random.Random(82615)
 pals=[0x5e793a,0x648540,0x7b8843,0x5b743f,0x758839,0x7e8139]
 rows=[(-32.66+i*.13,-22+6.812*i)for i in range(10)]
 rows.extend([(-38.35,-19+8.322*i)for i in range(8)])
 for sign in (-1,1):rows.extend([(sign*(17.+6.135*i),44.+8.038*j)for i in range(4)for j in range(2)])
 for k,(x,y)in enumerate(rows):
  x+=rng.uniform(-.729,.729);y+=rng.uniform(-1.12,1.12)
  if not clip.contains(Point(x,y).buffer(1.)):continue
  z=p.surface(x,y)+.061
  h=rng.uniform(7.728,10.274)
  tree(p,x,y,z,h,rng.uniform(1.51,2.039),3611+k,pals[k%len(pals)])
  for j in range(3):
   a=2*pi*j/3+k*.692
   u,v=x+cos(a),y+sin(a)
   p.pipe((u,v,p.surface(u,v)),(x,y,z+2.077),.048,0x746348,m=WOOD,N=5,caps=False)
 for k in range(7):
  x,y=-28.431,k*9.176-19.
  z=p.surface(x,y)
  p.block(x,y,z+.411,.185,.185,.803,DARK,m=METAL)
  p.block(x,y,z+.775,.202,.202,.123,FROST,bulb(TEA,.735),LED)
  p.luminaire(x,y,z+.756,3.671,.348)
def build(doc):
 p=Tower(OPPO,IDS)
 rows=corners(p)
 bays=[Polygon([nw,sw,se,ne])for (nw,ne),(sw,se)in rows]
 footprint=sh.union_all(bays)
 assert p.domain.buffer(.011).covers(footprint)
 p.section('底座 · 南北双旋转门和挑檐')
 # Floor plan narrows to a recess between each adjacent pair of bays.
 p.extrude(sh.orient_polygons(footprint),-1.,.138,0x858b8a,m=MARBLE)
 for k in (0,1):
  i=10*k
  a,b=rows[i][k]
  f=Face(p,a,b)if k else Face(p,b,a)
  ribbon(f,209+k,i,.127,True)
  canopy(f,6.575,f.w*.841,6.53)
  entrance(f,11.64,.147,3.77,'OPPO')
  flagstones(f,26.,10.8)
  for sign in (-1,1):
   u=sign*f.w*.344
   f.box(u,.125,2.569,.733,.391,4.82,0xa3afb2,METAL)
   f.box(u,.372,1.631,.5,.118,.982,DARK,METAL)
   f.panel(u,.439,1.711,.402,.429,0x436b74,LED,bulb(ICE,.213))
 p.section('幕墙 · 东西各六道错位窗带与铝竖梃')
 for j,((nw,ne),(sw,se))in enumerate(rows):
  ribbon(Face(p,nw,sw),310+j,j,.127)
  ribbon(Face(p,se,ne),87+j,j,.127)
 p.section('退台 · 凹槽、端墙与塔顶发光字')
 for i in range(10):
  # Shared end walls stop where the neighbouring mass begins. Do not emit
  # internal coincident faces or ten hidden roofs beneath the tower.
  a,b=rows[i][1];c,d=rows[i+1][0]
  tall=i if H[i]>H[i+1]else i+1
  l,r=(a,b)if i%2==0 else(c,d)
  q,t=(c,d)if i%2==0 else(a,b)
  outer=i if i%2==0 else i+1
  for j,(x,y)in enumerate(((l,q),(t,r))):
   if outer>i:x,y=y,x
   ribbon(Face(p,x,y),812+i*2+j,outer,.127)
  f=Face(p,q,t)if tall==i else Face(p,t,q)
  ribbon(f,912+i,tall,min(H[i],H[i+1])-.096,True)
  if tall==4 and i==3:
   f.print('oppo',0,.534,198.829,17.38,4.472,FROST,bulb(WHITE,2.11),594,.073,'sans',.022)
 p.section('顶部 · 内收机房、楼板压边与百叶')
 for i,g in enumerate(bays):
  high=H[i];low=high-(1.695 if i%2==0 else .654)
  terrace(p,g,low)
  if i%2:continue
  x,y=center(g)
  if i in (4,6):
   p.block(x,y,low+.487,9.13,6.58,.964,0x8f9a9b,m=METAL)
   p.block(x,y,low+1.008,9.32,6.694,.142,0xbfc7c5,m=METAL)
   for k in (-1,1):
    for row in (-1,1):vents(p,x+k*8.,y+row*1.665,low,4.44,2.853)
  else:
   for k in (-1,1):vents(p,x+k*4.57,y,low,4.581,2.513)
 plantings(p)
 p.add(doc,'OPPO 成都研发大楼',206.,'项目资料与高层建筑数据库 · 206 米 · 42 层',
  '按新川园区 1 号楼的项目高度重建。原图将五段楼身分别按 34、40、48 层估高。南北错台、六组侧窗、雨篷及幕墙分格参照建筑师发布的照片与平面，公园树阵和细部为推定。',[*REF,way('w1436936198')],42,oid=MAIN,
  mappedEnvelopeArea=round(p.domain.area,2),modelPlinthArea=round(footprint.area,2),intermediateBays_m=H)
if __name__=='__main__':model(OPPO,build)
