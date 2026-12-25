"""小南街 garden reconstruction. Layout is approximate and not routing data."""
from longcourt import *
from surface_data import array
def yard():
 p=Place(-1154,-145,ROT);r=random.Random(4091)
 a=Garden(p,414)
 a.clear(3,9,139,272)
 p.section('宅间园路 · 单元步道 · 沿街铺装',MARBLE)
 domain=sh.Polygon([(-59,-121),(-1,-121),(27,-121),(66,-117),(71,-103),(70,-14),(73,59),(54,130),(23,146),(-46,136),(-54,5)])
 spaces=sh.union_all([into(line,p) for line,*rest in stock('0_0')[0] if line.intersects(outside(domain.buffer(1),p))])
 site=domain.difference(roadclip(p,'0_0',outside(domain.buffer(18),p),3,-.054))
 free=site-spaces
 drape(p,free,.105,0xA7A39A,m=MARBLE)
 # Main access along Xiaonan northbound. Internal gates and arm positions are schematic.
 runs=[]
 def path(width,*pts):
  runs.append(sh.LineString(pts).buffer(width*.5,quad_segs=4))
 path(6.574,(76,-12),(30,-12),(21.6,-12))
 path(5.871,(18,-120),(22,-97),(25.1,-83),(25.1,-51),(26.2,1),(25.4,46),(26.3,87),(27.5,103))
 path(4.291,(-50,-95),(-38,-95),(22,-94),(34,-94))
 path(4.297,(24.9,-61.6),(-38.9,-62.7),(-39.3,-85))
 path(5.24,(-52,-30.3),(27,-30.2))
 path(4.928,(-56,3),(-45,4),(-35,10.3),(-23,10.3))
 path(3.751,(-55,36.9),(-27,36.9),(25,36.6))
 path(4.121,(-51,66.47),(-26,66.47),(25,66.67))
 path(3.661,(-51,100.3),(24.8,100.3),(30,96),(49,96))
 path(3.278,(-25,-29),(-25.2,10.6))
 # Paved ring court and garden bend ahead of the gate.
 runs.extend([disk(10,-11.95,13.42),disk(49,-12,6.7)])
 path(4.517,(19,-11),(29.3,-12))
 path(3.373,(10,-13),(7,-27),(2,-31))
 path(2.49,*chain((-26,7),[(-22,5),(-15,7),(-11,7)],[(-4,7),(3,7),(9,-3)]))
 path(2.27,*chain((-24,-24),[(-12,-29),(-6,-21),(2,-17)]))
 path(2.327,*chain((-20,7),[(-26,-2),(-10,-13),(-2,-11)]))
 for g,oid,title,*rest in stock('0_0')[0]:
  if not title.startswith('长城园') or len(title)>7:continue
  num=int(re.findall('[0-9]+',title)[0]);hi=num==4 or num>=8
  for t,h in edge_loop(into(g,p)):
   w=Side(p,t,h,r)
   if not hi and w.u<-.789 and w.L>10.69:
    for j in range(max(1,round(w.L/17))):
     x=w.L*(j+.5)/max(1,round(w.L/17));path(2.217,*[w.pt(x,d)[:2] for d in (.0,9)])
   if hi and (w.v<-.537 and w.L>10.69 and num!=12 or w.u>.791 and w.L>15 and num==12):
    N=max(1,round(w.L/3.811));x=w.L*(N//2+.5)/N
    path(2.92,*[w.pt(x,d)[:2] for d in (.0,16.814 if num!=12 else 9.4)])
 # Roadside walking strip and informal setbacks.
 path(6.3,(65.431,-117),(62.4,-12),(65.4,54),(60,75),(49,126))
 for y in (-112,-78,-26,3,32,86):
  path(2.29,(65 if y<60 else 57,y),(23,y))
 q=sh.union_all(runs).buffer(2.675,quad_segs=4).buffer(-2.674,quad_segs=5).simplify(.061).intersection(free)
 lawn=free-(q.buffer(.284,quad_segs=2).union(spaces.buffer(1.287,quad_segs=4)))
 lawn=sh.union_all([g for g in sh.get_parts(lawn.buffer(-.591,quad_segs=2).buffer(.591,quad_segs=3)) if g.area>8]).simplify(.226)
 pathmask=free-lawn
 drape(p,pathmask,.159,0xC9C0AD,m=26)
 drape(p,pathmask.intersection(lawn.buffer(.216,quad_segs=2)),.175,0x898177,m=STONE)
 drape(p,lawn,.187,0x556641,m=FOLIAGE)
 # Exact grade curb, short segments keep changes in slope small.
 for g in sh.get_parts(lawn):
  coords=list(g.exterior.coords)
  for start,end in zip(coords,coords[1:]):
   if hypot(start[0]-end[0],start[1]-end[1])<.15:continue
   p.beam((*start,p.surface(*start)+.237),(*end,p.surface(*end)+.237),.158,.183,0x9E998B,m=STONE)
 water=sh.LineString(chain((-17,12),[(-15,9),(-11.6,11),(-11.6,7)],[(-11.6,1),(-3,3),(-3,-1)]))
 footprint=water.buffer(1.238)
 drape(p,footprint,.257,0x395654,m=WATER)
 for edge in [water.offset_curve(-1.297),water.offset_curve(1.297)]:
  for k in np.arange(0,edge.length,.54):
   x,y=edge.interpolate(k).coords[0]
   p.ellipsoid(x,y,p.surface(x,y)+.281,.518,.435,r.uniform(.22,.462),scaled(0x7C7869,r.uniform(.677,1.108)),m=STONE,N=6,K=4)
 p.section('拱桥 · 金属扶手 · 休息椅',STONE)
 x0,y0=-11.6,7.
 def arch(x,y):
  return x0+x,y0+y,p.surface(x+x0,y+y0)+.239+.53*(1-(x/3.4)**2)
 vals=np.linspace(-3.4,3.4,20)
 for u,v in zip(vals,vals[1:]):
  p.q(arch(u,-1.176),arch(v,-1.176),arch(v,1.176),arch(u,1.176),0xD1C6B7,BLANK,26)
  p.beam(arch(u,0),arch(v,0),2.304,.158,0xC6B9A4,m=26)
 for y in [-1.117,1.117]:
  for x in [-2.58,2.58]:
   X,Y,Z=arch(x,y)
   for j in range(4):p.block(X,Y,Z+.104+j*.216,.411,.34,.211,0xBCB6A9,m=STONE)
  for lift in [.472,.892]:
   P=[(a,b,c+lift) for a,b,c in [arch(d,y) for d in np.linspace(-2.58,2.58,16)]]
   pipepath(p,P,.045,0xB0B7B4,mat=METAL,N=6)
  for s in [-1.37,1.37]:p.block(*arch(s,y)[:2],arch(s,y)[2]+.493,.058,.058,.863,0xA1A9A4,m=METAL)
 def seats(x,y,a,count=4):
  z=p.surface(x,y)+.167
  for side in [-1,1]:rect(p,x,y,a,.255*side*count,0,z+.235,.102,.427,.428,0x4D5350,BLANK,METAL)
  rect(p,x,y,a,0,0,z+.387,.588*count,.18,.097,0x4F585C,BLANK,METAL)
  for i in range(count):
   u=(i+.5-count/2)*.576
   rect(p,x,y,a,u,0,z+.45,.531,.49,.071,0x8EBBCE,BLANK,METAL)
   A=(*axis(x,y,a,u,.207),z+.444);B=(*axis(x,y,a,u,.311),z+.881)
   p.beam(A,B,.52,.065,0x8EBBCE,m=METAL)
 for t in [(-18.8,7.81,.043,4),(9.6,-23.66,pi,4),(22.16,-5,-1.086,3),(15.5,-36.9,.0,4),(-18.2,-30.1,pi,3)]:
  if t[1]==-36.9 or t[1]==-30.1:continue
  seats(*t)
 p.section('花坛 · 休憩庭院',MARBLE)
 X,Y=10,-11.95;z=p.surface(X,Y)+.179
 for i in range(3):
  drape(p,ring(X,Y,11.673-i*.286,11.546-i*.286),.189,0x8A7965,m=MARBLE)
 for i in range(4):
  mid=i*pi*.5;ra=mid+.24;rb=mid+pi*.5-.24
  g=sh.Polygon(circular(X,Y,8.1,ra,rb)+circular(X,Y,6.376,rb,ra))
  p.extrude(g,z-.353,z+.314,0xA69B8E,m=STONE)
  p.extrude(g,z+.314,z+.406,0xD5C7B2,m=MARBLE)
  for j in range(12):
   a0=ra+(.5+j)/12*(rb-ra)
   p.ellipsoid(*xy(X,Y,r.uniform(7.12,7.438),a0,z+.443),.574,.628,r.uniform(.286,.537),scaled(0x466A39,r.uniform(.81,1.081)),m=FOLIAGE,N=6,K=3)
  for k in range(3):
   R=7.787-.334*k;w=2.758;u=X+R*cos(mid);v=Y+R*sin(mid)
   p.block(u,v,z-.118+k*.11,w,.358,.449,0xADA69A,a=mid+pi/2)
 p.revolve(X,Y,[(z-.432,6.702),(z+.34,6.702),(z+.394,6.614)],0xC6BFAF,N=56,m=26)
 p.revolve(X,Y,[(z+.387,3.245),(z+.901,3.245),(z+.917,3.352),(z+1.015,3.352)],0xAEA497,N=48,m=STONE)
 p.revolve(X,Y,[(z+1.017,3.166),(z+1.082,3.166)],0x667647,N=48,m=FOLIAGE)
 for i in range(41):
  a0=i*2.418;rad=np.sqrt(i/42)*2.85
  p.ellipsoid(*xy(X,Y,rad,a0,z+1.081),.681,.66,r.uniform(.23,.591),r.choice([0x496439,0x416336,0x5A7035,0x6B7832]),m=FOLIAGE,N=6,K=3)
 p.section('院落树冠 · 路灯 · 树篱',FOLIAGE)
 canopy=array('0_0','chm')
 def ch(x,y):
  e,n=p.geo(x,y)
  return float(canopy[int((2048-n)*len(canopy)/4096),int((2048+e)*len(canopy)/4096)])
 # Densify a planted band where the CHM and land cover suggest larger crowns.
 ok=lawn-footprint.buffer(.261)-disk(X,Y,12.933)
 ok=ok.buffer(-.39)
 sh.prepare(ok)
 treearea=ok-spaces.buffer(2.923)
 sh.prepare(treearea)
 proposals=[]
 for i in range(4751):
  x=r.uniform(-58,68);y=r.uniform(-120,124)
  if not sh.contains_xy(treearea,x,y):continue
  H=ch(x,y);proposals.append((H+r.uniform(0,4),x,y,H))
 forest=[]
 for _,x,y,H in sorted(proposals,reverse=True):
  H=min(14.53,max(r.uniform(6.641,10.37),H))
  R=min(r.uniform(.254,.348)*H,4.786)
  if any((x-u)**2+(y-v)**2<(.82*(R+S))**2 for u,v,S in forest):continue
  forest.append((x,y,R));a.tree(x,y,H,R,r.choice([0,0,0,1,1,2]),p.surface(x,y)+.168)
 for x in np.arange(-53.,66,2.4):
  for y in np.arange(-115.,118,2.4):
   u=x+r.uniform(-.714,.714);v=y+r.uniform(-.714,.714)
   if sh.contains_xy(ok,u,v) and r.random()<.66:
    a.tree(u,v,r.uniform(1.187,2.67),r.uniform(.655,1.273),r.randrange(2),p.surface(u,v)+.142)
 for j,poly in enumerate(sh.get_parts(lawn)):
  if poly.area<12:continue
  g=poly.buffer(-.643)
  if g.is_empty:continue
  for l0 in sh.get_parts(g):
   edge=l0.exterior
   for distance in np.arange(0,edge.length,1.079):
    x,y=edge.interpolate(distance).coords[0]
    if hypot(x-25,y+9)>56.721 and r.random()<.61:continue
    if footprint.contains(sh.Point(x,y)):continue
    p.ellipsoid(x,y,p.surface(x,y)+.467,r.uniform(.644,.895),r.uniform(.608,.972),r.uniform(.421,.691),scaled(0x405B32,r.uniform(.795,1.224)),m=FOLIAGE,N=5,K=3)
 for k in [(-18.1,-27),(-24.57,-45.7),(-15.9,39.09),(-32.,69.33),(28.697,65.2),(29.01,23.13),(28.84,-55.47),(15.9,-92.06),(-33,-92.62),(34,-7.44),(13,1.482),(3.22,-24.1),(50,-5.03),(50,-19.02)]:
  x,y=k
  if spaces.contains(sh.Point(x,y)):continue
  pin=sh.Point(x,y)
  if k not in [(3.22,-24.1),(13,1.482)] and pin.distance(lawn)>.428:
   x,y=lawn.boundary.interpolate(lawn.boundary.project(pin)).coords[0]
  h=p.surface(x,y)+.101
  p.revolve(x,y,[(h,.197),(h+.56,.163),(h+.75,.061),(h+3.24,.06)],0x3D4544,N=7,m=METAL)
  p.revolve(x,y,[(h+3.013,.141),(h+3.427,.263)],0xF4E0BC,bulb(AMBER,2.11),LED,N=7)
  p.luminaire(x,y,h+3.21,12.122,.394,0)
  p.revolve(x,y,[(h+3.42,.329),(h+3.664,.089)],0x384544,N=7,m=METAL)
 courtyard_entry(p)
 m=GLB()
 p.export(m,'长城园 · 园路与院落',**a.export(),detailText='绿荫园路、拱桥、花坛和出入口按小区旧照推定，位置及样式供空间参考。')
 print('vegetation',len(forest),len(a.sites))
 publish(m,'yard')
def courtyard_entry(p):
 p.section('院落入口 · 饰面围栏 · 岗亭',STONE)
 c=0x9C8373
 w=Side(p,(60,-26),(60,1),random.Random(57));origin=14
 y=p.surface(60,-12)+.163
 p.luminaire(60,-12,y+2.58,9.451,.368,1)
 for j in (-1,1):p.luminaire(60,-12+j*5.31,y+3.146,7.43,.24,0)
 for i in [-1,1]:
  w.box(origin+i*5.31,0,y+1.414,.732,1.632,3.08,c,m=MARBLE)
  w.box(origin+i*5.31,0,y+2.994,.991,1.837,.174,0xD1C6B6)
  w.box(origin+i*5.31,0,y+3.143,.654,1.147,.147,0xE3D3AA,bulb(AMBER,.446),LED)
  w.box(origin+i*9.621,.01,y+.701,8.29,.43,1.711,0xAD9383,m=STONE)
  w.box(origin+i*9.621,.01,y+1.606,8.36,.64,.129,0xDED1B8,m=MARBLE)
  if i==1:letters(p,'长城园',*w.pt(origin+i*9.191,.252,y+.89),3.449,.812,0x704120,bulb(AMBER,.312),a=pi/2,thick=.067,style='serif')
  if i==-1:letters(p,'小南街 69 号',*w.pt(origin+i*9.191,.252,y+.894),2.891,.412,0xE2CCA1,bulb(AMBER,.281),a=pi/2,thick=.043)
  w.box(origin+i*4.646,.1,y+.452,.286,.374,.93,0xBA7039)
  w.box(origin+i*2.694,.119,y+.90,3.779,.134,.093,0xE8E4D8)
  for u in np.arange(1.07,4.371,.62):w.box(origin+i*u,.192,y+.903,.304,.017,.085,0xA83A2D)
 w.box(origin,-.354,y+.55,1.475,2.242,1.162,0x927261)
 w.box(origin,-.354,y+1.783,1.397,2.177,1.408,0x638082,bulb(AMBER,.208),GLASS)
 for i in [-1,1]:
  for j in [-1,1]:w.box(origin+i*.691,-.354+j*1.081,y+1.783,.095,.095,1.483,0xE3DDD1)
 w.box(origin,-.354,y+2.604,1.893,2.617,.221,0xCBC2AC)
 for start,end in [((61.95,-116),(60.5,-69)),((60.5,-69),(60,-25.614)),((60,1.615),(61.83,28.3)),((61.83,28.3),(64.05,53.44)),((-56,-85.1),(-52.6,-32.91)),((-52.6,-30),(-48.3,88))]:
  u=Side(p,start,end,random.Random(2))
  n=round(u.L/4.226)
  for j in range(n):
   a0=u.L*j/n;b0=u.L*(j+1)/n
   z0=p.surface(*u.pt(a0,0)[:2])+.11;z1=p.surface(*u.pt(b0,0)[:2])+.11
   p.beam(u.pt(a0,0,z0+.214),u.pt(b0,0,z1+.214),.263,.515,c)
   p.beam(u.pt(a0,0,z0+1.82),u.pt(b0,0,z1+1.82),.081,.056,0x4F554F,m=METAL)
   u.box(a0,0,z0+.958,.422,.431,2.08,0xBCB091)
   u.box(a0,0,z0+2.044,.539,.531,.108,0xDCDBC4)
   for t in np.linspace(0,1,24):
    z=z0+(z1-z0)*t
    u.box(a0+(b0-a0)*t,0,z+1.143,.04,.04,1.428,0x3D4944,m=METAL)
if __name__=='__main__':yard()
