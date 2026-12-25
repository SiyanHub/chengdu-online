"""Cascading light columns and the southern island garden.
Source geometry in the project CRS. Rotated image coordinates only infer
architectural proportions and small landscape features absent from maps.
"""
from skpbase import *
POOL=PL-.105
CRYSTAL=41;FALL=42
def photo(u,v):
 return (-248.04+.1196*(v-360.1),-721.91+.1198*(u-636.2))
def tower(m,p,i):
 oid=TOWER[i];H=HEIGHTS[i]
 x,y=p.footprint(oid)
 o=Place(*p.geo(x,y),ROT,p.elev+POOL)
 def pt(k,j,r,z):
  a=2*pi*k/j
  return r*cos(a),r*sin(a),z
 def rad(z):return (1.52-.177*z/H) if H>32 else (1.061-.117*z/H)
 def ring(z,w=.0425,e=.054,lit=.213):
  r=rad(z)
  o.revolve(0,0,[(z-w,r-.018),(z-w*.89,r+e),(z+w*.82,r+e),(z+w,r-.011)],0x8E999F,bulb((.451,.696,1.),lit),METAL,40,caps=False)
 def drum(z,h,j):
  # Fall time in the fragment pass is proportional to sqrt(height).
  top=z+h-.051
  pts=56 if H>36 else 40
  for k in range(pts):
   a=pt(k,pts,rad(z)+.015,z)
   b=pt(k+1,pts,rad(z)+.015,z)
   c=pt(k+1,pts,rad(top),top+.051)
   d=pt(k,pts,rad(top),top+.051)
   panel(o,a,b,c,d,0x29313A,BLANK,CRYSTAL,k/pts,(k+1)/pts)
   out=.238+.016*h if z>0.04 else .548
   aa=pt(k,pts,rad(z)+out,z-.034)
   bb=pt(k+1,pts,rad(z)+out,z-.034)
   cc=pt(k+1,pts,rad(top)+.079,top)
   dd=pt(k,pts,rad(top)+.079,top)
   panel(o,aa,bb,cc,dd,0x8DA9BA,BLANK,FALL,k/pts,(k+1)/pts)
  # Discontinuous flash line where the water leaves each metal sleeve
  ring(top+.074,.055,.085,.17)
  r=rad(top)+.032
  o.revolve(0,0,[(top-.031,r+.025),(top+.016,r+.026)],FROST,bulb((.308,.521,1.),2.43),LED,40,caps=False)
  for t in range(1,round(h/.961)):
   d=z+t*h/round(h/.961)
   r=rad(d)+.021
   o.revolve(0,0,[(d-.011,r),(d+.011,r)],SMOKE,bulb(ICE,.124),METAL,32,caps=False)
 o.section('铝合金塔身 · 分段瀑布')
 stops=[0,3.56,7.84,12.29,16.81,21.15,25.134,28.96,32.33,35.23,37.026,38.29] if H==39 else [0,3.56,7.84,12.29,16.64,20.313,23.087,25.427]
 for j,(a,b)in enumerate(zip(stops,stops[1:])):drum(a,b-a,j)
 o.section('顶端 · 环形集水槽')
 r=rad(H);t=stops[-1]
 o.revolve(0,0,[(t-.015,r),(t+.071,r+.085),(H-.059,r+.085),(H,r+.034),(H-.01,r-.137),(H-.182,r-.171)],0x272D32,bulb(ICE,.091),METAL,48)
 o.revolve(0,0,[(H-.204,.56*r),(H-.05,.48*r)],0xC2C5C6,bulb(ICE,.401),METAL,28)
 for a in angles(8):
  o.beam(xy(0,0,r*.436,a,H-.077),xy(0,0,r*.973,a,H-.075),.052,.071,MIST,bulb(ICE,.179),METAL)
 o.revolve(0,0,[(-.297,rad(0)+.027),(.027,rad(0)+.027)],GRAPHITE,bulb(ICE,.17),METAL,42)
 for k,a in enumerate(angles(40)):
  rx,ry,_=xy(0,0,rad(0)+.196,a,.08)
  o.revolve(rx,ry,[(.005,.077),(.039,.059)],FROST,bulb((.241,.526,1.),3.7),LED,6)
 o.luminaire(0,0,.41,7.966,1.01,1)
 o.export(m,'成都 SKP · 生机之塔 '+str(i+1),oid=oid,key=KEY,area=round(pi*rad(0)**2,2),span=H,source='photo',use='tower',basis='设计方高度组 · 航拍定位',links=REFS,replaces=[oid],
  detailText='六支塔共用 26 米和 39 米两个设计高度。保留每个地图圆心，按航拍判断三高三低的分组。直径、锥度和环灯间距为照片估计。水帘和灯光为示意。')
 return dict(oid=oid,x=round(x,3),y=round(y,3),height=H,radius=round(rad(0),3))
def whorls(p):
 G=p.gardens[BASEPARK]
 # Follow the park outline and soften mitred vertices at curved corners.
 plot=roundcorner(G,10.89,3)
 p.section('南馆公园 · 蝶形水池')
 ponds=[roundcorner(p.poolsXY['w124241380'+str(i)],5.82,3).simplify(.012) for i in range(5,10)]
 surface=sh.union_all(ponds)
 for g in ponds:
  p.pond(g,POOL)
  for w,c,e,k in [(.685,GRAPHITE,.024,0),(.399,0x6E7170,.109,.014),(.192,0x878983,.073,.019)]:
   flat(p,g.buffer(w,quad_segs=2)-g,PL+k,c,bulb(WHITE,e),MARBLE,h=.136 if not k else 0)
 hub=sh.Point(*photo(636,360))
 paving=plot-surface.buffer(.676,quad_segs=2)
 flat(p,paving,PL,ALABASTER,bulb(WHITE,.114),MARBLE)
 for w,z,c in [(4.12,.023,0xA7A69F),(3.923,.038,0xD8D6CD),(3.603,.049,0xB7B6B0)]:
  flat(p,hub.buffer(w)&paving,PL+z,c,bulb(WHITE,.202),MARBLE)
 for a in range(4):
  theta=a*pi*.5
  q=sh.LineString([hub,xy(hub.x,hub.y,4.17,theta,0)[:2]]).buffer(.022)
  flat(p,q&paving,PL+.054,0x625E57,bulb(WHITE,.116),STONE)
 p.section('南馆公园 · 绿化通风口及花径')
 # The edge walk, water rings and the individual branches are all taken from GIS.
 paths=[]
 for id in [13792,*range(13810,13827),13828]:
  q=p.path(id);x,y=q.coords[0]
  w=2.153 if id==13792 else 2.02 if id in (13821,13810,13811,13814,13823) else 1.712
  paths.append(path(q.coords,w,3))
 # Outer edge and pier connections to allow level passage.
 limits=sh.union_all([*paths,surface.buffer(2.073,quad_segs=3),hub.buffer(10.7),sh.box(-259.13,-664.5,-237.31,-648.),sh.box(-259.21,-796.,-236.92,-781.)])
 grass=(plot.buffer(-2.09)-limits).buffer(-.93,quad_segs=4).buffer(.93,quad_segs=5)
 vents=[]
 for u,v,R in [(265,207,3.12),(341,207,3.12),(569,207,3.473),(646,207,3.473),(1029,207,3.092),(1029,283,3.092),(1027,513,3.033),(1027,590,3.033),(874,436,3.081),(265,436,3.1),(265,513,3.1)]:
  x,y=photo(u,v)
  if surface.distance(sh.Point(x,y))<R+.22:continue
  vents.append(sh.Point(x,y).buffer(R+.29,quad_segs=5))
  z=PL+.976
  p.revolve(x,y,[(PL-.057,R-.079),(z-.15,R-.098),(z-.121,R),(z,R)],0x676B62,bulb(WHITE,.137),METAL,28)
  p.revolve(x,y,[(z-.14,R),(z+.043,R)],0xADAAA0,bulb(WHITE,.296),STONE,28)
  p.revolve(x,y,[(z+.016,R-.38),(z+.121,R-.38)],0x576837,bulb(WHITE,.067),LAWN,28)
 for u,v,w,d in [(139,194,7.27,5.62),(151,521,7.2,5.42),(157,585,3.7,3.1),(248,656,4.88,3.7),(425,69,2.55,2.8),(504,71,4.3,3.17),(764,600,5.84,2.6),(807,71,2.86,3.1),(1062,655,2.5,4.11)]:
  x,y=photo(u,v);q=sh.box(x-w/2,y-d/2,x+w/2,y+d/2);vents.append(q.buffer(.32,quad_segs=2))
  p.block(x,y,PL+.594,w,d,1.206,0x6C7059,bulb(WHITE,.071),METAL)
  p.block(x,y,PL+1.299,w+.29,d+.29,.276,0x848274,bulb(WHITE,.233),STONE)
  p.block(x,y,PL+1.458,w-.226,d-.212,.131,0x4F6631,bulb(WHITE,.067),LAWN)
 grass=grass-sh.union_all(vents)
 p.bed(grass,PL+.087,seed=6746,h=.799,coverage=.025,clr=0x617541)
 p.section('南馆公园 · 步道照明')
 for i,(u,v)in enumerate([(313,342),(248,384),(464,180),(359,580),(510,503),(618,156),(804,156),(837,380),(950,307),(958,482),(1118,365),(455,444),(632,540),(803,523),(928,176),(985,432),(396,245),(312,548)]):
  x,y=photo(u,v)
  if surface.distance(sh.Point(x,y))<1.05:continue
  if min((q.distance(sh.Point(x,y))for q in vents),default=4.)<.53:continue
  p.revolve(x,y,[(PL-.026,.152),(PL+.35,.141),(PL+.584,.059),(PL+3.28,.052)],0x40433E,bulb(TAN,.081),METAL,7)
  p.ellipsoid(x,y,PL+3.399,.192,.192,.205,0xFAF0CB,bulb(TAN,5.239),LED,9,5)
  p.luminaire(x,y,PL+1.44,7.469,.824)
 return plot,ponds
