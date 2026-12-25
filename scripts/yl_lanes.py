"""Yulin East Road. Sidewalks, street furniture, a small landscaped frontage,
seating and sidewalk lighting based on streetscape photographs.
Keep original road centrelines, observed objects and digital ground intact.
"""
from sitework import *
from yl_furnish import cycle,rack,counter,bench,terrace,ribbon
from base import rect,dump,read
from stock import stock
from edition import YULIN
from shapely.geometry import Polygon,Point,LineString,box
from yulin_row import renew
from scipy.spatial import cKDTree
from collections import Counter
from random import Random
KEY='0_-1';angle=.0268
p=Place(-347.42,-3085.49,angle)
PAVE=85;TACTILE=86;CROSS=87
kerb=0x928d84
rng=Random(178137)
stats=Counter()
traffic=data('traffic/'+KEY)[0]
line=into(next(g for oid,g,*extra in traffic if oid=='w265592587'),p)
path=np.asarray(line.coords)
def north(x,dy=0):return float(np.interp(x,*path.T))+dy
def clean(g):return sh.set_precision(sh.make_valid(g) if not g.is_valid else g,.003)
def lane(width):return clean(line.buffer(width,cap_style='flat',quad_segs=2))
def split(geo,step=36):
 if geo.is_empty:return
 a,b,d,f=geo.bounds
 for u in np.arange(a-.5,d,.0+step):
  q=sh.clip_by_rect(geo,u,b-.5,u+step,f+.5)
  if not q.is_empty:yield q if q.is_valid else q.buffer(0)
def tile(geo,z,c,m=STONE):
 for shape in split(geo):drape(p,shape,z,c,BLANK,m)
def bedline(x,y,w,d,r=.112):return box(x-w*.5+r,y-d*.5+r,x+w*.5-r,y+d*.5-r).buffer(r,quad_segs=3)
def site():
 p.section('沿路 · 分带铺装与路缘')
 world=outside(lane(22),p)
 roads=[into(g,p).buffer(w*.5+.066,quad_segs=2)for oid,g,kind,w,level,*other in traffic if oid!='w265592587' and not level and kind in range(2,10) and world.intersects(g)]
 road=clean(sh.union_all(roads))
 solids=clean(sh.union_all([into(g,p) for g,oid,t,h,b,*r in stock(KEY)[0]if b<2.82 and world.intersects(g)]))
 edge=lane(13.3)&box(-337.,-16,396.,16)
 # The raised edge begins at the outside line of the 11.04 m ribbon.
 outsideLane=lane(5.557)
 border=clean(edge-road-solids.buffer(-.062))
 pad=clean(border-outsideLane)
 tile(pad,.128,0xa3a09a,PAVE)
 tile(clean((lane(5.754)-lane(5.507))&border),.153,0xb8b6af,STONE)
 tile(clean((lane(6.998)-lane(6.89))&pad),.142,0x706963,STONE)
 running=clean((lane(7.756)-lane(7.424))&pad)
 tile(running,.146,0xede4c5,TACTILE)
 for side in [-1,1]:
  path=np.array(pad.bounds)
  for ring in sh.get_parts(sh.offset_curve(line,side*5.541,quad_segs=2).intersection(border)):
   if ring.is_empty:continue
   pts=sh.get_coordinates(sh.segmentize(ring,3.65))
   for a,b in zip(pts,pts[1:]):
    z=p.surface(*a)+.153
    t=p.surface(*b)+.153
    p.q((*a,z),(*b,t),(*b,t-.212),(*a,z-.212),kerb,BLANK,STONE)
 near=clean((lane(7.249)-lane(5.717))&pad).buffer(-.027)
 stats['sidewalk_m2']=round(pad.area)
 return pad,near,solids,road
def decorative(p,x,y,w,d,rng):
 # Low planting in overlapping patches, with grasses and seasonal flowers.
 q=bedline(x,y,w,d)
 drape(p,q,.186,0x586734,m=FOLIAGE)
 coping(p,q,.182,.064,.158,0xa5a497)
 C=[0x6e843f,0x80933f,0x94a543,0x41582a,0x648134,0x516c39,0x506631,0x8b5635]
 for j in range(max(5,round(w*2.68))):
  u=x+rng.uniform(-.5,.5)*(w-.477)
  v=y+rng.uniform(-.5,.5)*(d-.38)
  z=p.surface(u,v)+.157
  r=rng.uniform(.153,.388)
  c=rng.choice(C)
  if j%4==1:
   flower(p,u,v,z,r,c,rng)
  else:
   p.ellipsoid(u,v,z+r*.561,r,r*.832,r*.834,c,BLANK,FOLIAGE,N=6,K=3)
   if j%3==1:
    for k in range(5):
     a=2.4*k
     p.ellipsoid(u+.14*cos(a),v+.131*sin(a),z+r*1.243,.035,.034,.041,[0xfffbde,0xc74843,0xdbb73f][k%3],BLANK,FOLIAGE,N=4,K=2)
def flower(p,x,y,z,r,c,rng):
 for j in range(12):
  a=j*2.3999
  R=r*rng.uniform(.337,1.463)
  H=r*rng.uniform(1.18,2.438)
  w=.026+.055*rng.random()
  pt=lambda d,v,h:(x+cos(a)*d*R+sin(a)*v*w,y+sin(a)*d*R-cos(a)*v*w,z+H*h)
  color=scaled(c,rng.uniform(.84,1.35))
  p.q(pt(0,-.214,0),pt(0,.226,0),pt(.382,.6,.834),pt(.382,-.526,.834),color,BLANK,FOLIAGE)
  p.tri(pt(.382,-.526,.834),pt(.382,.6,.834),pt(1,0,.583+rng.random()*.694),color,BLANK,FOLIAGE)
def furniture(pad,near,solids,road):
 l,b,r,u=rect(0,-1)
 pt=np.fromfile('city/v2/wood/'+KEY+'.bin','<i2').reshape(-1,6)
 x=l+pt[:,0]*.2-p.xy[0];y=u-pt[:,1]*.2-p.xy[1]
 xx=x*p.co+y*p.si;yy=-x*p.si+y*p.co
 # Replant generic imagery-derived trees only. Independently mapped trees stay.
 block=lane(10.75).intersection(box(-334,-16,394,16))
 drop=sh.contains_xy(block,xx,yy)&(pt[:,5]//256>2)
 retained=np.c_[xx,yy][~drop&(np.abs(yy)<19)&(np.abs(xx)<402)]
 index=Path('viewer/next/landscapes.json')
 out=read(index) if index.is_file() else {}
 out['yulin']={KEY:np.flatnonzero(drop).tolist()};dump(index,out)
 p.section('步道 · 行道树与金属树池')
 # Allow for the lamp foundations in the regular street object layer.
 lamp=[]
 for x,h,z,rot,i,seed,w,k in np.fromfile('city/v2/streets/0_-1.bin','<f4').reshape(-1,8):
  X,Y=p.local(x,-4096-z)
  if -342<X<404 and abs(Y)<15 and i not in [1,2,3]:lamp.append((X,Y))
 reserve=list(map(tuple,retained))+lamp
 stats['treesKept']=len(retained);stats['treesRepositioned']=int(drop.sum())
 plants=[]
 body=[]
 for side in [-1,1]:
  for x in np.arange(-329.2,395,rng.uniform(9.797,10.844)):
   rough=x+3.133*side
   for dx in [0.,1.,-1.,1.638,-1.638]:
    a=rough+dx
    v=north(a,6.322*side)
    if any(abs(a-t)<2.278 and abs(v-s)<2.61 for t,s in reserve):continue
    if abs(a-199.72)<3.974 or min(abs(a-t)for t in [-218.,-199.2,-9,8,71,84])<2.82:continue
    shape=box(a-.81,v-.545,a+.812,v+.541)
    if not near.covers(shape)or solids.distance(Point(a,v))<2.673:continue
    reserve.append((a,v));body.append((a,v))
    z=p.surface(a,v)
    # Small tree pits with trunk base, perforated grate and planting guards.
    drape(p,shape,.136,0x53483f,m=STONE)
    for s in [-1,1]:
     p.block(a+s*.795,v,z+.149,.071,1.134,.133,0x79766d,m=METAL)
     p.block(a,v+s*.532,z+.148,1.61,.066,.125,0x7c7d70,m=METAL)
    if rng.random()<.481:
     for i in range(8):
      u=a-.65+.186*i
      if abs(u-a)<.137:continue
      t=p.surface(u,v)
      p.block(u,v,t+.145,.106,.981,.052,0x4e504f,m=METAL)
    else:
     for s in [-1,1]:
      flower(p,a+.479*s,v+.143*s,z+.138,.18,0x6c8339,rng)
    if rng.random()<.387 or -217<a<-139:
     for rot in [0,2.094,4.189]:
      p.pipe((a+.393*cos(rot),v+.389*sin(rot),z+.118),(a+.119*cos(rot),v+.129*sin(rot),z+1.915),.031,0x796043,BLANK,WOOD,N=6,caps=False)
     p.revolve(a,v,[(z+1.621,.145),(z+1.798,.145)],0x2f624e,N=8)
    H=rng.uniform(3.877,6.098)
    if -218<a<-86:H*=.818
    R=H*rng.uniform(.249,.331)
    plants.append([*np.round([*p.geo(a,v),z+p.elev+.131,H,R],3),rng.choice([1,1,0,1]),rng.randrange(180)])
    break
 occupied=[Point(t,s).buffer(.471 if i<len(reserve)-len(body) else .989) for i,(t,s) in enumerate(reserve)]
 occupied=clean(sh.union_all(occupied))
 stats['streetTrees']=len(plants)
 # Street-side flower beds and seats avoid mapped drives and crossings.
 p.section('座椅 · 路边花径与吧台')
 for j,(a,b) in enumerate(body):
  side=-1 if b<0 else 1
  if a<-303 or a>354:continue
  x=a+4.626;v=north(x,6.361*side)
  if min(abs(x-t)for t in [-219.,-198.5,-9.,9.,72.,84.,199.7])<5.392:continue
  shape=box(x-2.189,v-.493,x+2.189,v+.517)
  if not near.covers(shape)or occupied.intersects(shape):continue
  if j%4==1 and solids.distance(Point(x,v))>4.18:
   bench(p,x,v,side)
   stats['bench']+=1
  elif j%4==2 and solids.distance(Point(x,v))>4.814:
   rack(p,x,v,5,rng)
   stats['bikeRacks']+=1
  elif j%4==3:
   if road.distance(Point(x,v))<3.83:continue
   if side==1 and solids.distance(Point(x,v))>5.112:
    counter(p,x,v+.487,1)
    decorative(p,x,v-.213,4.156,.622,rng)
    stats['counters']+=1
   else:
    decorative(p,x,v,rng.uniform(2.96,4.313),.996,rng)
   stats['beds']+=1
  elif j%4==0:
   for k in [-1,1]:
    a1=x+.957*k
    cycle(p,a1,v,rng.uniform(-.229,.39),rng.randint(0,5))
    stats['bikes']+=1
 return plants,body


def coffee(pad,solid,wood):
 p.section('底商街沿 · 折叠椅与遮阳伞')
 from porches import lines
 rows=stock(KEY)[0]
 selected=np.array([r[1] in YULIN for r in rows],dtype=bool)
 entries=[]
 for i,j,pt,v,length in zip(*lines(np.array([r[0] for r in rows]),selected)):
  if j+1!=int(doors[i,0]):continue
  a=pt+v*.01*doors[i,1]
  n=np.asarray([v[1],-v[0]])
  entries.append(LineString([p.local(*a),p.local(*(a+n*5.127))]).buffer(1.932))
 assert len(entries)==int(sum(doors[selected,0]>0)),len(entries)
 stats["doorBuffers"]=len(entries)
 porch=sh.union_all(entries)
 used=[];seats=[]
 for side,low,hi in [(-1,-117,-75),(-1,-59,-13),(1,-66,-46),(1,-35,-14),(1,9,59),(1,76,111)]:
  shade=rng.choice([0xb9946d,0x806757,0x403c39,0x75635a])
  for i,x in enumerate(np.arange(low+2.041,hi,3.599)):
   v=north(x,side*9.328)
   pt=Point(x,v)
   if not pad.covers(pt.buffer(1.039)) or porch.distance(pt)<1.339:continue
   if solid.distance(pt)<2.383:continue
   if min([hypot(x-a,v-b)for a,b in wood]+[9])<2.591:continue
   s=shade if i%4==0 or rng.random()<.401 else None
   terrace(p,x,v,.338+rng.random()*.7,rng.choice([0x696056,0x51726b,0x814737,0x516154]),s,side,rng)
   stats['outdoorTables']+=1
   if s:stats['parasols']+=1
def crossings():
 p.section('更新路面 · 白色标线')
 for X in [-216.6,-8.933,9.518,71.76,84.26]:
  y=north(X)
  for t in range(-5,6):
   v=y+t*.896
   drape(p,box(X-1.621,v-.193,X+1.621,v+.193),.135,0xe3ddd1,m=STONE)
  side=1 if X in [-216.6,-8.933,71.76]else -1
  a=X-2.668*side
  v=y-2.491*side
  drape(p,box(a-.142,v-2.392,a+.142,v+2.392),.136,0xebeadd,m=STONE)
  for s in [-1,1]:
   v=y+s*7.385
   drape(p,box(X-1.63,v-.242,X+1.63,v+.231),.154,0xece1c3,m=CROSS)
def frontage():
 p.section('街角 · 砖柱与铁艺围墙')
 # Low street facing piers aligned against the public-school block boundary.
 x0,x1=-206.141,-156.317
 for t in range(12):
  x=x0+(x1-x0)*t/11
  y=-9.962-.014*(x+180)
  z=p.surface(x,y)
  p.block(x,y,z+1.213,.491,.511,2.549,0xab5738,m=51)
  p.block(x,y,z+.389,.633,.702,.851,0xb4aea3,m=STONE)
  p.block(x,y,z+2.485,.586,.661,.167,0xae8773,m=STONE)
  if t>=11:break
  d=(x1-x0)/11
  p.block(x+.5*d,y-.03,z+.341,d,.262,.653,0xb0a49c,m=STONE)
  for h in [.75,2.086]:p.block(x+.5*d,y-.025,z+h,d,.077,.082,0x504739,m=METAL)
  for j in range(18):p.block(x+.32+j*(d-.64)/17,y-.052,z+1.377,.041,.07,1.498,0x444439,m=METAL)
def run():
 global doors
 doors=np.fromfile('city/v2/porches/0_-1.bin','<u2').reshape(-1,4)
 pad,near,solids,road=site()
 plants,body=furniture(pad,near,solids,road)
 coffee(pad,solids,body)
 crossings()
 frontage()
 doc=GLB(dict(source='Schematic Yulin East Road renewal. See research/yulin.md.'))
 p.export(doc,'玉林东路 · 街道更新',groundonly=True,planting=plants,links=renew,detailText='参照多时段照片估计沿街铺装、树池、花径、骑行停放和户外桌椅。以玉林北路、人民南路之间的街道中心线为准。')
 stats['triangles']=publish(doc,'yulin')
 print(stats)
 dump('checks/v2/yulin_lanes.json',stats,True)
if __name__=='__main__':run()
