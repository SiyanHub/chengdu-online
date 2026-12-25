"""Public aerial references in research/tianyue.md. Garden circulation,
planting positions and the placement of sports equipment are inferred.
All surfaces conform to the triangulated municipal elevation field.
"""
from sitework import *
from base import read,dump,rect
from playing import Studio
from stock import stock
from porches import lines
from nsu_meadow import bench
from math import acos
from random import Random
from shapely.geometry import box,LineString,Point
from shapely.ops import nearest_points
from shapely import affinity as af
import numpy as np
ID='0_-3'
ORIGIN=(-1056,-10882)
C=0xc8b9a4
LIMESTONE=0xdac2a5
D=0x6c5142
LEAVES=[0x547237,0x547235,0x456730,0x41622e,0x38532d,0x577339,0x647c3c,0x6b8136,0x475e3a,0x53724b]
def union(g):return sh.set_precision(sh.union_all(g),.005)
def path(v,w):return LineString(v).buffer(w*.5,quad_segs=6)
def reset():
 base=Place(*ORIGIN,0,0)
 from pyogrio.raw import read as read_gpkg
 _,_,geo,fields=read_gpkg('city/Chengdu_vectors.gpkg',layer='land',bbox=(-1161,-10968,-911,-10814))
 world=next(g for g,o in zip(sh.from_wkb(geo),fields[0]) if o=='w398484123')
 estate=af.translate(world,-ORIGIN[0],-ORIGIN[1])
 records=stock(ID)[0];
 on=set(read('research/estates.json'))|{'c665254','c665362'}
 solids=union([af.translate(g,-ORIGIN[0],-ORIGIN[1])for g,o,*r in records if o in on and g.intersects(outside(estate,base))])
 # Connect the actual portal geometry, not the centroid.
 porches=np.fromfile('city/v2/porches/'+ID+'.bin','<u2').reshape(-1,4)
 a=lines(np.array([r[0]for r in records]),np.array([r[1]in on for r in records]))
 pts=[];access=[]
 for i,j,pt,uv,d in zip(*a):
  if porches[i,0]!=j+1:continue
  x=pt-ORIGIN+uv*porches[i,1]*.01
  u=np.array([uv[1],-uv[0]])
  pts.append(x+u*1.4)
  access.append(path([x,x+u*min(8.1,.01*porches[i,3]-1)],3.114 if records[i][9].get('_form')==10 else 4.693))
 assert len(access)==23,len(access)
 return base,estate,solids,access
def paving(p,estate,solids,access):
 # The street front and the paths through the four parallel ranks of garden homes.
 tracks=[
 (3.03,[(-166,101),(37,99),(134,98.96),(161,95),(161,21),(158,-57),(158,-99)]),
 (3.56,[(-166,-92),(-166,-39),(-160,-22),(-160,0),(-151,11),(-106,11),(-99,31),(-92,42),(9,41),(31,45),(54,39.4),(91,43.2),(108,38),(109,-3),(110,-63),(106,-83),(103,-97),(93,-99),(27,-99),(21,-96),(23,-54),(23,-17),(23,32),(31,45)]),
 (2.49,[(-164,-35.7),(-117,-36),(-90,-35.8),(-47,-34.82),(18,-34.94),(24,-30)]),
 (2.15,[(-166,-71.8),(-95,-71.61),(-25,-71.85),(20,-71.71),(23,-77)]),
 (2.35,[(-162,1.72),(-101,1.68),(-12,1.93),(25,2.057),(34.4,7),(40,4),(47,-2),(63,-4),(72,-9),(78,-35),(83,-47),(88,-57),(108,-63)]),
 (2.62,[(-93.35,-71.69),(-93,-36.48),(-93.39,-3),(-94.21,13),(-95,38),(-90,50),(-86.73,59),(-86.292,84),(-90,101)]),
 (2.84,[(-128,11),(-128,34),(-118,47),(-94,52),(-26,51.5),(-3.96,55),[12.89,59],(12.93,96)]),
 (1.83,[(109,42),(100,57),(104,73),(116,80),(146,79),(161,87)]),
 (1.93,[(56,40),(56,24),(53,15),(53,6),(64,-3),(89,-6),(103,-1),(110,7)]),
 (1.97,[(25,35),(24,13),(32,7),(29,-3),(30,-33),(26,-42),(29,-57),(27,-77)]),
 (1.76,[(29,-40),(34,-45),(38,-45)]),
 (1.96,[(32,7),(37,18),(43,22),(55,20)]),
 (3.04,[(-164,-104.4),(-88,-103.97),(-15,-102.51),(44,-101.24),(120,-101.24),(158,-99)])]
 routes=union([path(b,w) for w,b in tracks]+access+[
  box(60,-103.7,74,-90.64),box(27,-56,37.69,-38),
  box(-141,94,-123,104),box(-93,85,-84,109),box(9.6,85,16,104),
  box(-6,105,96,107),box(89,-105,109,-96),box(24,-104.7,41,-95)])
 center=box(59.3,.58,102.11,35.5)
 plaza=Point(43,11.6).buffer(8.74,quad_segs=14)
 walks=(routes.buffer(.772,quad_segs=3).buffer(-.772,quad_segs=3)&estate)-solids.buffer(.075)
 # Avoid raising the terrain through the original building footprint.
 ground=estate-solids.buffer(.039)
 rim=(solids.buffer(1.212,quad_segs=3)-solids)&estate
 buffers=(walks|rim|plaza|center)&ground
 green=sh.set_precision(ground-buffers.buffer(.07,quad_segs=2),.012)
 p.section('依地形铺砌的院路与出入口')
 drape(p,ground,.037,0x667f4b,m=29)
 drape(p,rim,.069,0x988673,m=STONE)
 drape(p,walks,.101,C,m=MARBLE)
 drape(p,walks.buffer(.061)-walks.buffer(-.15),.132,0x988470,m=STONE)
 drape(p,plaza,.132,0xbbb59b,m=MARBLE)
 drape(p,Point(43,11.6).buffer(7.47),.15,0x989781,m=STONE)
 drape(p,Point(43,11.6).buffer(5.743),.169,0xb5a38b,m=MARBLE)
 # Brick awning shelters a foot path beside the clubhouse.
 drape(p,box(30.189,-39,34.191,-9),.144,0xad9e86,m=STONE)
 drape(p,box(7,52,18,60)-solids,.145,0xbaa88e,m=MARBLE)
 return green,walks,solids,buffers,center
def sports(st):
 s=Studio(st)
 s.regular(71.2,17.67,10.97,23.77,False)
 s.wash(s.rect(17.39,34.06),.091,0x406e78)
 s.racket('tennis',10.97,23.77,0x347ab2)
 # Adjacent half-court. Existence documented, surface and bounds interpreted.
 s.regular(92.124,13.84,14.5,14,False)
 s.wash(s.rect(18.25,19.78),.09,0x438790)
 s.wash(s.rect(14.5,14),.123,0x3b8abc)
 s.boundary(14.5,14,.061)
 s.wash(s.rect(4.9,5.8,0,-4.1),.144,0x40668d)
 s.segment(-2.45,-7,-2.45,-1.2);s.segment(2.45,-7,2.45,-1.2)
 s.segment(-2.45,-1.2,2.45,-1.2)
 s.ink(circular(0,-1.2,1.8,n=25))
 s.ink([(-6.51,-7),*circular(0,-5.425,6.51,pi,0,n=27),(6.51,-7)])
 s.hoop(-7,-1)
 p,ink,kit=s.finish()
 p.section('球场边界和网柱')
 for a,b in [((62.43,.63),(62.43,34.74)),((79.96,.63),(79.96,34.74)),((62.43,34.74),(79.96,34.74)),((62.43,.63),(70.09,.63)),((72.09,.63),(79.96,.63))]:
  d=ceil(hypot(a[0]-b[0],a[1]-b[1])/3.272)
  last=None
  for x,y in np.linspace(a,b,d+1):
   z=kit.surface(x,y)
   kit.pipe((x,y,z+.035),(x,y,z+3.226),.044,0x36554f,N=6)
   if last:
    for height in [.21,1.12,2.12,3.212]:
     kit.beam((last[0],last[1],last[2]+height),(x,y,z+height),.033,.033,0x457564)
    for r in np.linspace(.05,.95,8):
     px,py,pz=r*np.array(last)+(1-r)*np.array([x,y,z])
     kit.beam((px,py,pz+.19),(px,py,pz+3.24),.011,.011,0x476762)
   last=(x,y,z)
 return p,ink,kit
def shelter(p):
 p.section('会所外 · 连廊及小区花园坐凳')
 for row in range(8):
  y=-39+row*4.123
  for x in (30.398,34.021):
   z=p.surface(x,y)
   p.block(x,y,z+1.689,.182,.193,3.518,0x524b44,BLANK,METAL)
   p.block(x,y,z+.351,.343,.339,.753,0x958572,BLANK,STONE)
  if row==7:continue
  z=p.surface(32.21,y+2.061)
  p.block(32.21,y+2.061,z+3.55,4.174,4.125,.142,0x789185,BLANK,GLASS)
  for i in range(6):p.block(30.264+i*.784,y+2.061,z+3.629,.064,4.126,.081,0x40483c,BLANK,METAL)
  p.block(32.21,y,z+3.463,4.253,.197,.366,0x49483e,BLANK,METAL)
 # Small pergola, open on the inside.
 for row in range(8):
  theta=.22+row*.317
  x=43+6.71*cos(theta);y=11.6+6.71*sin(theta)
  z=p.surface(x,y)
  p.block(x,y,z+1.566,.258,.267,3.02,D,BLANK,WOOD,theta)
  p.block(x,y,z+.329,.371,.379,.662,0xae9273,BLANK,STONE,theta)
  p.block(x,y,z+3.151,2.569,.237,.267,D,BLANK,WOOD,theta)
  if row<7:
   for r in [6.32,7.093]:
    def q(a):
     x=43+r*cos(a);y=11.6+r*sin(a);return (x,y,p.surface(x,y)+3.161)
    p.beam(q(theta),q(theta+.317),.13,.286,D,BLANK,WOOD)
   for d in [.08,.16,.24]:
    x1=43+6.71*cos(theta+d);y1=11.6+6.71*sin(theta+d)
    p.block(x1,y1,p.surface(x1,y1)+3.318,2.48,.091,.176,0x9c6a43,BLANK,WOOD,theta+d)
 for x,y,a in [(41.2,16.61,.39),(47,15.34,-.89),(40.632,5.97,2.518),(-105.8,11.514,0),(33.422,-41.36,0),(108.35,-41.31,pi/2)]:
  bench(p,x,y,p.surface(x,y)+.135,a)

def grow(p,green,walks,solid,buffers,estate):
 i,j=0,-3
 l,b,r,u=rect(i,j)
 pt=np.fromfile('city/v2/wood/'+ID+'.bin','<i2').reshape(-1,6)
 xx=(l+pt[:,0]*.2)-p.xy[0]
 yy=(u-pt[:,1]*.2)-p.xy[1]
 sel=sh.contains_xy(estate,xx,yy)
 good=sh.contains_xy(green.buffer(-.168,quad_segs=2),xx[sel],yy[sel])
 subset=np.nonzero(sel)[0]
 drop=subset[(~good)&(pt[sel,5]//256>2)]
 # Keep all mapped trees. Only trim canopy samples inside paths or structures.
 kept=[(xx[i],yy[i]) for i in np.setdiff1d(subset,drop)]
 known=len(kept)
 rnd=Random(46802)
 p.section('林下花境和通道两侧的树丛')
 edge=walks.boundary
 spot=(green & (walks.buffer(3.758)-walks.buffer(.295)))-solid.buffer(1.19)
 clear=green-solid.buffer(1.82)
 courtyard=clear&union([box(15,-99,114,55),box(-148,36,24,57)])
 sh.prepare(clear);sh.prepare(courtyard);sh.prepare(spot)
 added=[]
 shrubs=0
 for _ in range(5076):
  x=rnd.uniform(-166,157);y=rnd.uniform(-96,101)
  if not sh.contains_xy(clear,x,y):continue
  jungle=sh.contains_xy(courtyard,x,y)
  thick=4.416 if jungle else 6.291
  if (not jungle and rnd.random()<.291)or any(abs(q-x)<thick and (q-x)**2+(w-y)**2<thick**2 for q,w in kept):continue
  H=rnd.uniform(7.115,11.263) if jungle else rnd.uniform(4.982,8.406)
  R=H*rnd.uniform(.336,.447)
  if solid.distance(Point(x,y))<R+.642:continue
  retained=rnd.choice(LEAVES)
  added.append([*np.round([*p.geo(x,y),p.surface(x,y)+.059,H,min(R,4.28)],3),int(retained%2),int((x*.51+y*7.45)*2011)%256])
  kept.append((x,y))
 for _ in range(7860):
  x=rnd.uniform(-165,152);y=rnd.uniform(-96,101)
  if not sh.contains_xy(spot,x,y):continue
  w=rnd.uniform(.27,.946);d=w*rnd.uniform(.48,.832)
  p.ellipsoid(x,y,p.surface(x,y)+.24,w,d,d*1.08,rnd.choice(LEAVES),BLANK,FOLIAGE,N=7,K=4,smooth=True)
  shrubs+=1
 # Pedestrian-scale warm lamps and seating. Clearance to tree stems is tested in plan.
 post=[]
 for v in sh.get_parts(walks):
  if v.area<54:continue
  for a in np.arange(7,v.exterior.length-1,14):
   t=v.exterior.interpolate(a)
   if t.distance(solid)<2 or t.distance(estate.exterior)<.66:continue
   x,y=t.x,t.y
   if any(abs(y-b)<6.3 and (x-u)**2+(y-b)**2<6.3**2 for u,b in post):continue
   if any(abs(y-b)<1.92 and (x-u)**2+(y-b)**2<1.92**2 for u,b in kept):continue
   z=p.surface(x,y)
   p.block(x,y,z+.522,.244,.232,.941,0x534840,BLANK,METAL)
   p.block(x,y,z+.803,.269,.244,.23,0xffe6aa,bulb((1,.66,.31),1.91),LED)
   p.block(x,y,z+.968,.288,.26,.101,D,BLANK,METAL)
   p.luminaire(x,y,z+.853,3.671,.484)
   post.append((x,y))
 print('landscaping',len(kept)-known,'added',len(drop),'removed',known,'retained',shrubs,'shrubs',len(post),'lamps')
 stats=dict(retained=known,added=len(kept)-known,lamps=len(post),shrubs=shrubs)
 return [int(k)for k in drop],stats,added

def run():
 p,estate,solid,access=reset()
 green,walks,solid,buffers,center=paving(p,estate,solid,access)
 assert solid.intersection(center).area==0
 garden,ink,kit=sports(p)
 shelter(kit)
 drop,stats,plants=grow(kit,green,walks,solid,buffers,estate)
 doc=GLB(dict(source='Photographic interpretation. Grounds layout, doors, planting, court dimensions and locations estimated.'))
 garden.export(doc,'天悦府 · 院路及球场面层',groundonly=True,noShadow=True)
 ink.export(doc,'天悦府 · 球场标线',groundonly=True,noShadow=True)
 kit.export(doc,'天悦府 · 体育设施与花园',groundonly=True,planting=plants)
 publish(doc,'tygarden')
 dump('checks/v2/tygarden.json',dict(**stats,areas=dict(walk=round(walks.area,2),green=round(green.area,2),activity=round(center.area,2)),affected=drop,review='位置、尺寸均参照 2022 年航拍、植被和建筑间距推估，非现场测绘'),True)
 index=Path('viewer/next/landscapes.json')
 values=read(index)if index.is_file() else {}
 values['tygarden']={ID:drop}
 dump(index,values)
if __name__=='__main__':run()
