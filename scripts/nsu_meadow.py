"""Main plaza lawn, two water surfaces from OSM and north-south garden.
Reference notes in research/neusoft.md. Garden paths, trees and stonework are
interpretations from the college's north and south aerial views, not surveyed.
"""
from scholar import *
from gardengrade import *
from foundation import find_in
from shapely import affinity
GRASS=0x728F48
GREEN=0x54733C
FOL=0x475E30
WETSTONE=0x79776B
AUTUMN=0xBE932B
PATH=0xC2BCA7
def ponds(p):
 refs=find_in('water',(-45155,25495,-44469,25990))
 site=sh.Polygon([(-210,80),(-4,81),(8,64),(11,-132),(5,-148),(-8,-151),(-119,-151.39),(-138.57,-164.423),(-190.72,-161),(-199.15,-151),(-208,-77)])
 site=max(sh.get_parts(site-roadclip(p,TILEKEY,outside(site.buffer(12),p),1,.095)),key=lambda g:g.area)
 water=[]
 for ref,z in [('w1214072214',.772),('w1214072213',-1.698)]:
  old=into(refs[ref],p)
  g=roundcorner(old,8,2)
  print(ref,'OSM',round(old.area,2),'m², rounded',round(g.area,2),'m², shoreline shift max',round(old.hausdorff_distance(g),3))
  water.append((g,z))
 b=Bank(p,site,water)
 b.save('cache/nsulawn.json')
 return b
def rockguard(b,g,z):
 p=b.p;rng=p.rng
 ring=g.exterior
 length=ring.length
 # Rougher wet stones nearest the lawn, longer continuous paved edge along road.
 s=.0
 while s<length:
  x,y=ring.interpolate(s).coords[0]
  rough=y>0 and (y<43 and x<-12 or -132<x<-57 and y<52) or y<-78 and x>-156 and y>-116
  if not rough and rng.random()<.762:s+=.81;continue
  r=rng.uniform(.346,.793) if rough else rng.uniform(.194,.417)
  rr=scaled(rng.choice([0x76755F,0x85816E,0xAAA495,0x777264,0x9F9C8D]),rng.uniform(.868,1.089))
  p.ellipsoid(x,y,z+.107,r,r*rng.uniform(.785,1.31),r*rng.uniform(.38,.755),rr,BLANK,STONE,N=6,K=3,smooth=False)
  s+=r*rng.uniform(1.12,1.87)
def campus_light(p,x,y,z,size=1.0):
 p.block(x,y,z+.391*size,.168,.169,.794*size,0x444B49,CLEAR,METAL)
 p.block(x,y,z+.809*size,.22,.219,.283*size,0xece5cd,bulb(WHITE,1.36),LED)
 p.block(x,y,z+.947*size,.251,.252,.075,0x545B57,CLEAR,METAL)
 p.luminaire(x,y,z+.8,4.57,.48)
def bench(p,x,y,z,a):
 for k in (-1,1):
  ix,iy=axispt(x,y,a,k*.837,0)
  p.block(ix,iy,z+.2,.216,.612,.45,0xA7A391,BLANK,BRICKGREY,a)
 for i in range(4):
  ix,iy=axispt(x,y,a,0,(i-1.5)*.148)
  p.block(ix,iy,z+.47,2.237,.127,.109,0x906442,CLEAR,WOOD,a)
def bronze(p,x,y,z):
 # White branching sculpture visible beside the NE bend of the garden path.
 ink=0xD7DBDA;lit=bulb(WHITE,.12);rng=p.rng
 p.revolve(x,y,[(z-.236,1.474),(z+.136,1.474),(z+.276,1.04)],SLAB,BLANK,STONE,N=18)
 p.revolve(x,y,[(z+.274,.47),(z+.78,.266),(z+2.19,.187),(z+3.13,.068)],ink,lit,METAL,N=10)
 for i in range(14):
  t=2.4*i
  dz=rng.uniform(1.46,3.13)
  r=rng.uniform(.87,1.89)
  a=x+r*cos(t),y+r*sin(t),z+dz+1.129
  p.pipe((x,y,z+dz),a,.081,ink,lit,METAL,N=5,r2=.044,caps=False)
  for j in range(3):
   q=t+(j-1)*.852
   d=rng.uniform(1.13,2.03)
   end=(a[0]+cos(q)*d,a[1]+sin(q)*d,a[2]+rng.uniform(.38,1.46))
   p.pipe(a,end,.042,ink,lit,METAL,N=5,r2=.014,caps=False)
   if j!=1:
    low=np.mean([a,end],axis=0)
    p.pipe(low,low+[sin(q)*.55,-cos(q)*.55,.74],.025,ink,lit,METAL,N=4,r2=.008,caps=False)
def garden(m):
 p=College('lawn',149)
 b=ponds(p)
 p.section('两湖与驳岸 · 园路边坡',LAKE)
 p.gdn.clear(-102,-42,210.4,220.8)
 p.gdn.clear(-99,-106,196.4,81.4)
 p.gdn.clear(-104,67,51.4,17)
 p.gdn.clear(-144,-151,65,17)
 rng=p.rng
 for lake,z in b.ponds:
  b.rim(lake,z,LAKE,0x375F64,WETSTONE,.214)
  rockguard(b,lake,z)
 b.close(GREEN)
 p.section('坡地草坪与环湖步道',LAWN)
 (northern,_),(southern,_)=b.ponds
 # Vary widths and radii to follow the OSM banks.
 routes=[
  (1.87,[(-207.64,-5),(-197,13),(-200,23),(-184,40),(-165,54),(-156,58),(-132,62),(-106,76)]),
  (1.967,[(-202,-21),(-181,-19),(-174,-16),(-177,7)]),
  (1.84,[(-4,49),(-27,48),(-37,53),(-59,56.95),(-74,63),(-94,74)]),
  (2.57,[(-209,47),(-202,33),(-200,3),(-199,-33),(-202,-61),(-191,-103),(-187,-126),(-192,-155)]),
  (1.481,[(-199,-74),(-190,-66),(-174,-63),(-157,-69),(-149,-79),(-138,-98),(-119,-117),(-91,-116),(-69,-105),(-44,-89),(-38,-68),(-28,-64),(-11,-68),(6,-65)]),
  (2.18,[(-4,17),(-8,7),(-4,-16),(-8,-32),(-4,-49),(-6,-74),(-5,-104),(-9,-127),(-8,-151)]),
  (1.43,[(-34,-43),(-23,-37),(-20,-25),(-26,-11),(-21,-4),(-6,2)])]
 paths=sh.union_all([path(points,d)for d,points in routes]+[sh.Point(-19.5,-23.7).buffer(3.81)])&b.land
 paths=paths-b.surface.buffer(.374)
 # OSM aprons wrap around the north bank. Preserve a narrow stone rim above water.
 border=(paths.buffer(.128,quad_segs=3)-paths)&b.land
 flower=[]
 for x,y,w,h,a in [(-194,27,2.98,8,.56),(-135,41,2.659,4.243,.537),(-41,29,6.771,1.835,-.681),(-168,-83,2.124,4.834,.12),(-165,-61,7.448,1.292,-.53),(-16,-9,2.286,6.657,-.127),(-8,-73,2.01,6.268,.18),(-183,-36,6.83,5.71,.0),(-27,-69,6.854,1.826,.02)]:
  flower.append(affinity.rotate(affinity.scale(sh.Point(x,y).buffer(1),w,h),a,use_radians=True))
 cover=(sh.union_all(flower)&b.land)-paths.buffer(.36)
 lawn=b.land-(paths|border|cover)
 b.lawn(lawn,GRASS,LAWN)
 b.lawn(cover,GREEN,LAWN,offset=.016)
 b.lawn(border,0x808377,BRICKGREY,offset=.013)
 b.lawn(paths,PATH,MARBLE,offset=.024)
 p.section('草坪上的双行汀步',STONE)
 footways=[[(-176,-17),(-174,-34),(-167,-47),(-171,-58),(-174,-63)],[(-174,-63),(-159,-66),(-150,-60.1),(-139,-63.56),(-125,-61),(-113,-58.16),(-94,-64.33),(-80,-61.45),(-62,-67.04),(-52,-68.51),(-28,-64)],[(-21,-24),(-23,-44),(-14,-59),(-9,-66)]]
 for points in footways:
  line=sh.LineString(roundline(points,False,3))
  for dist in np.arange(0,line.length-.514,.571):
   a=line.interpolate(dist)
   c=line.interpolate(dist+.418)
   a0=atan2(c.y-a.y,c.x-a.x)
   if paths.distance(a)<.663:continue
   for v in (-.231,.231):
    x,y=axispt(a.x,a.y,a0,.211,v)
    p.block(x,y,b.h(x,y)+.001,.433,.394,.062,scaled(0xB9B7A1,rng.uniform(.786,1.031)),lit=BLANK,m=STONE,a=a0)
 bronze(p,-19.5,-23.7,b.h(-19.5,-23.7))
 p.section('草坪灯、长凳与树丛',WOOD)
 for x,y in [(-186,-60.5),(-160,-68.8),(-141,-60.7),(-116,-58.8),(-91,-58.96),(-69,-60.14),(-43,-62.04),(-19,-62.87),(-5,-51),(-12,-34),(-14,-12),(-19,8.1),(-42,21.2),(-52,29),(-67,39.7),(-80,44.13),(-99,44.2),(-117,39),(-136,27),(-153,25),(-171,20),(-173,-4),(-172,-22),(-162,-45),(-203,30),(-203,-15),(-201,-48),(-196,-91),(-148,-94),(-128,-105),(-101,-110),(-77,-103),(-54,-91)]:
  if not b.land.covers(sh.Point(x,y)):continue
  campus_light(p,x,y,b.h(x,y))
 for x,y,a in [(-142,-61,.03),(-83,-60,-.12),(-56,-63,-.1),(-167,-43,1.19),(-64,36,-.61),(-115,38,.32),(-36,-33,1.56),(-123,-111,-.39),(-183,-60,.12)]:
  bench(p,x,y,b.h(x,y),a)
 for reg in sh.get_parts(cover):
  l,d,r,t=reg.bounds
  for _ in range(round(reg.area*.86)):
   x=rng.uniform(l,r);y=rng.uniform(d,t)
   if not reg.covers(sh.Point(x,y)):continue
   h=rng.uniform(.39,.939)
   p.ellipsoid(x,y,b.h(x,y)+h*.336,h*1.08,h*.863,h*.596,scaled(rng.choice((FOL,GREEN,0x5B692F,0x6E8A3B,0x89412C)),rng.uniform(.79,1.13)),bulb(WHITE,.01),FOLIAGE,N=6,K=4,smooth=False)
 p.section('环湖树带与草坪孤植',FOLIAGE)
 def stand(x,y,h,r,k):
  if not b.land.contains(sh.Point(x,y)):return
  p.gdn.tree(x,y,h,r,k,b.h(x,y)-.13)
 # Ginkgo crowns appear along the two roads. Positions are inferred.
 for x,y in [(-156,59.21),(-148,60.73),(-139,60.78),(-129,61.43),(-120,63.18),(-111.55,67.16),(-102.15,73.91),(-93.4,72.3),(-84.27,69.86),(-75.4,62.11),(-67,58.17),(-56,57.23),(-46.8,56.63),(-38.7,55.8)]:
  stand(x,y,rng.uniform(7.15,9.83),rng.uniform(2.124,3.11),2)
 for x,y,h,r,k in [(-9,4,15,7.23,0),(-44,14,7,3.68,1),(-26,9,9.81,4.43,0),(-123,28,10.47,4.696,0),(-148,23,7.2,3,1),(-104,42.36,12.09,5.12,3),(-96,41.15,12.4,3.2,3),(-87,44,11.23,3.76,3),(-65,32.31,8.37,3.97,0),(-71,34,6.74,3.1,1),(-133,31,9.02,3.16,0),(-176,-34,12.74,5.25,0),(-191,-34.4,11.68,5.87,3),(-184,-42.5,10.45,3.61,1),(-160,-32.71,9.07,3.41,3),(-39,-18.36,8.13,3.14,1),(-40,-28,10.67,4.06,3),(-27,-43,6.48,2.7,0)]:
  stand(x,y,h,r,k)
 planted=b.land-paths.buffer(.871)
 for i in range(716):
  x=rng.uniform(-206,4)
  y=rng.uniform(-154,67)
  if -168<x<-40 and -102<y<45:continue
  pt=sh.Point(x,y)
  if not planted.covers(pt):continue
  if min(hypot(tx-a,ty-c)for tx,ty in [normalAxis(x,y)]for a,c,*other in p.gdn.sites)<5.62:continue
  if x>-195 and x<-16 and -110<y<48 and rng.random()<.931:continue
  H=rng.uniform(4.14,11.21)
  stand(x,y,H,H*rng.uniform(.24,.46),rng.choice((0,1,0,3,2,3,1)))
 print('Planted',len(p.gdn.sites),'Area',b.shape.area,'water m²',b.surface.area)
 p.output(m,'成都东软学院 · 两湖与中央草坪',anchor=(-103,-44),groundonly=True,mirror=b.mirrors,noShadow=True)
def run():
 m=GLB();garden(m);publish(m,'nsulawn')
if __name__=='__main__':run()
