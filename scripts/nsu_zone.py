"""Campus context: draped drives, patched ground, courts and landscaping.
OSM center lines, additional connections interpreted from the public campus map.
Preserves underlying source geometry. See research/neusoft.md.
"""
from nsu_survey import *
from nsu_meadow import campus_light,bench
from gardengrade import path
from collections import defaultdict
ASPHALT=32;DARK=0x4B5054
PAVE=0xBCBAAD;GRASS=0x688544;PALE=0xDFE0D1
SAND=0xA6A290;LUM=bulb(WHITE,.085)
def minimum(g):return sh.set_precision(g,.008)
def combine(groups):
 a=[v for v in groups if not v.is_empty]
 return minimum(sh.union_all(a))
def visible(p):
 plan,ids,openings,stems=design()
 site=planview(p)
 for v,i,*r in stock(TILEKEY)[0]:
  local=into(v,p)
  if site.intersects(local)and i not in ids:plan[i]=local
 field=into(sh.from_geojson(read('cache/nsufield.json')),p)
 rotary=plan['neusoft']
 courts=plan['hoops']
 exclude=combine([field,rotary,courts,yard(p)])
 drives=roadways(p)
 # A small number of connections depicted on the campus plan but absent from the street database.
 extra=[
  [(-243.81,-171),(-243.837,-111),(-243.68,-101),(-262.76,-97.17),(-262.72,-32.27)],
  [(-241.98,-210.13),(-245.98,-235.43),(-243.66,-268)],
  [(-262,-210),(-212.9,-211.82),(-166.84,-207.34),(-122.13,-199.886),(-52.03,-193.54)],
  [(-206.3,-170.67),(-180.36,-169.96),(-179.38,-203.58),(-181.12,-249.45)],
  [(-113.434,-238.38),(-114.08,-179.88),(-115,-155)],
  [(-52.133,-155.68),(-56.511,-183.1),(-56.782,-226.74),(-55.716,-255.36)],
  [(7,-155.3),(107.1,-155.7),(120.54,-143),(178.53,-143.191),(236,-143.088)],
  [(119.5,-245.22),(119.056,-50.29),(118.295,91.97),(128.9,136.36)],
  [(106.04,7.62),(105.11,-53.16),(150.6,-54.39)],
  [(8.23,-55.38),(3.2,3.24),(19.77,6.57),(116.33,7.71),(243,6.9)],
  [(243.46,123.32),(354.68,123.46)],
  [(244.04,241.18),(256.9,250.36),(349.91,249.63)],
  [(-334.08,-203.65),(-322.37,-203.65),(-306.652,-203.56)],
  [(-342.62,-203.76),(-368.62,-203.76)],
  [(-360.729,58),(-323.5,61.61)]]
 for i,coords in enumerate(extra):drives['drawn'+str(i)]=(sh.LineString(coords),3.622)
 keep=combine([g for k,g in plan.items()if k not in ['neusoft','hoops','stadium']])
 local=minimum(site-exclude)
 margin=combine([sh.box(-120.114,253.364,-83.037,279.225),sh.box(-114.98,182.75,-87.11,255.59),sh.box(-348.98,-219.88,-318.03,-188.59)])
 island=sh.Point(-335.413,-203.904).buffer(15.01,quad_segs=23)-rotary
 drive=combine([v.buffer(w/2+.172,quad_segs=6)for v,w in drives.values()]+[island,sh.box(-116.87,262.19,-85.77,278.597),sh.box(-329.33,-209.763,-305.79,-198.79)])
 drive=(drive.buffer(.92,quad_segs=3).buffer(-.92,quad_segs=3)&local)-keep.buffer(.284,quad_segs=3)
 # A wide, continuous paved walk runs from the north gates to the large open lawn.
 north=sh.box(-114.467,183.59,-88.048,252.846)
 west=sh.Polygon([(-318.19,-199.946),(-307.71,-195.79),(-262.12,-195.512),(-262.243,-223.987),(-305.709,-222.94),(-318.17,-213.283)])
 slabs=[north,west,sh.box(-78.443,254.363,-73.686,265.812)]
 # Traces of pedestrian axes along and across the south side.
 ways=[
 (2.931,[(-322,-143),(-277,-141.66),(-212.84,-141.446)]),
 (3.784,[(-282.169,-142.67),(-281.721,-149.85)]),
 (2.994,[(-260.78,-140.035),(-260.742,-92.976),(-271.393,-78.67),(-306.78,-82.18),(-322.247,-84.54)]),
 (2.968,[(-323.91,-114.103),(-311.11,-114.713),(-295.122,-143)]),
 (3.631,[(-308.35,-205.736),(-274.159,-207.094),(-274.594,-227.641)]),
 (2.668,[(-273.67,-143.47),(-274.223,-108.172),(-259.64,-110.764),(-228.351,-113.012),(-211.59,-112.408)]),
 (2.768,[(-257.349,-121.264),(-258.141,-79.551),(-257.44,-38.712),(-259.96,-3.482),(-272.03,6.807)]),
 (2.962,[(-326,88.348),(-244.34,86.846),(-226.839,111.818),(-221.533,126.67)]),
 (2.845,[(-323.106,254.932),(-237.81,259.32),(-156.41,251.13),(-119.341,248.722)]),
 (2.177,[(-189.848,65.82),(-194.96,91.623),(-193.023,171.596),(-200.2,183)]),
 (3.872,[(-187.747,143.86),(-166.452,148.49),(-154.241,167),(-116.7,167.598),(-99.386,160.24)]),
 (3.241,[(-139.73,104.106),(-113.21,116.451),(-101.176,128.796),(-67.393,106.758),(-55.373,107.53)]),
 (2.695,[(-56.846,106.45),(-79,126.942),(-69.32,150.874),(-80.681,177.452)]),
 (3.716,[(-102.389,180.635),(-101.51,141.771),(-100.358,105.588),(-102,81.733)]),
 (2.441,[(-59.27,155.24),(-1.12,155.34),(23.612,154.61),(29.68,147.23)]),
 (3.888,[(-69.22,106.114),(-16.477,106.356),(12.459,107.991),(45.358,108.352),(85.088,110.835),(102.461,129.246)]),
 (2.389,[(88.97,42.212),(89.335,93.697),(104.536,112.4)]),
 (4.384,[(56.01,44.831),(55.04,27.461),(50.823,12.726),(59.179,4.16)]),
 (2.177,[(84.07,38.037),(75.342,26.613),(54.812,24.439),(35.66,23.73),(15.86,28.53),(0,21.321)]),
 (3.739,[(101.136,13.111),(142.988,11.811),(178.239,9.897),(202.341,9.722),(240.681,10.163)]),
 (2.983,[(173.276,8.839),(171.119,57.312),(176.814,82.136)]),
 (2.574,[(212.779,10.088),(211.348,49.116),(214.567,91.531)]),
 (3.48,[(126.597,-57.696),(142.644,-113.245),(140.896,-142.133)]),
 (2.853,[(107.47,-205.267),(154.823,-205.277),(236.083,-205.709)]),
 (2.42,[(9.317,-162.242),(66.73,-165.966),(111.226,-165.389)]),
 (3.21,[(9.113,-217.383),(27.431,-212.654),(42.591,-183.531),(60.78,-168.714)]),
 (2.746,[(16.451,-141.682),(16.483,-59.828)]),
 (2.687,[(212.042,137.711),(215.665,123.667),(237.798,113.167)]),
 (3.463,[(252.124,-61.161),(252.517,95.287),(250.573,194.213),(247.666,248.934)]),
 (2.634,[(243.441,-84.265),(315.422,-80.763),(353.859,-80.071)]),
 (2.646,[(243.47,-112.947),(261.791,-127.542),(262.564,-139.81)]),
 (2.635,[(239.147,-228.434),(248.876,-230.188),(255.349,-231.122),(264.459,-233.832)])]
 slabs.extend(path(pts,w)for w,pts in ways)
 apron=combine([g.buffer(1.656,quad_segs=3,join_style=2)for k,g in plan.items()if k not in ['northgate','neusoft','hoops','stadium','stand']])
 paving=(combine(slabs+[apron])&local)-keep.buffer(-.141,quad_segs=2)
 paving-=drive
 # Avoid a line where two mapped drives meet. Paving covers the tan farmland artifact.
 p.section('校园草地与两侧小径',LAWN)
 drape(p,local,.107,GRASS,BLANK,LAWN)
 drape(p,paving,.143,0xB0AEA3,CLEAR,MARBLE)
 p.section('园路、白边线与缘石',ASPHALT)
 drape(p,drive,.137,DARK,BLANK,ASPHALT)
 edges=drive.buffer(-.163,quad_segs=3)-drive.buffer(-.258,quad_segs=3)
 drape(p,edges,.157,PALE,LUM,METAL)
 strip=(drive.buffer(.191,quad_segs=2)-drive)&local
 drape(p,strip,.172,0xACADA6,BLANK,BRICKGREY)
 # Only mark the access road and the long west-side route along the lawns.
 paint=[]
 for id in ['w1125226668','w1125226652','w1125226653','w1125226654','w1125226670','w1125226660']:
  route,w=drives[id]
  for s in np.arange(6,route.length-2.48,7.9):
   pt=route.interpolate(s)
   if min([g.distance(pt) for k,(g,w)in drives.items()if k!=id])<3.543:continue
   line=sh.LineString([pt,route.interpolate(s+2.24)]).buffer(.064,cap_style='flat')
   if drive.contains(line):paint.append(line)
 drape(p,combine(paint),.163,0xDEDDD4,LUM,METAL)
 # Tree canopies are kept off the roadway except for overhang.
 return site,plan,stems,drive,paving,keep,margin,local,roadsafe(keep,drive,paving,margin,local)
def roadsafe(keep,drive,paving,margin,local):
 return minimum(local.buffer(-.176,quad_segs=2)-combine([keep.buffer(1.91,quad_segs=2),drive.buffer(1.022,quad_segs=2),paving.buffer(.531,quad_segs=2),margin]))

def planting(p,result):
 site,plan,stems,drive,pave,keep,margin,local,safe=result
 drive=minimum(drive)
 # Exclude open quadrangles, sign sightlines, the clock landing and library steps.
 avoid=combine([sh.box(-291.8,183.9,-246.1,208.81),sh.box(-123.7,76.04,-80.19,180.96),
  sh.box(-56.63,74.361,-8.551,142.923),sh.box(-150.244,252.772,-68.993,282.849),
  sh.box(25.34,125.43,104.426,176.02),sh.box(5.13,42.17,85.148,98.53),
  sh.box(-190.44,74.244,-136.616,145.683),sh.box(-361.813,-220.034,-309.82,-181.275),
  sh.box(10.47,-51.67,113.141,1.547),sh.box(-12.813,185.723,111.543,232.12),
  sh.box(-255.341,110.93,-206.08,163.648)])
 safe=safe-avoid
 sh.prepare(safe)
 # Prune coarse trees only in the campus rectangle. Transfer measured-model
 # crown samples when they do not interfere with the newly known footprints.
 p.gdn.clear(0,1,721.2,550.4)
 buckets=defaultdict(list)
 def insert(x,y,r):buckets[(int(x//7),int(y//7))].append((x,y,r))
 for a,b,z,h,r,*rest in stems:insert(*p.local(a,b),r)
 def accept(x,y,h,r,k):
  if not sh.contains_xy(safe,x,y):return False
  i,j=int(x//7),int(y//7)
  for u in range(i-2,i+3):
   for v in range(j-2,j+3):
    if any((x-a)**2+(y-b)**2<(1.74+.621*(c+r))**2 for a,b,c in buckets.get((u,v),())):return False
  insert(x,y,r)
  p.gdn.tree(x,y,h,r,k,z=p.surface(x,y)+.016)
  return True
 rng=p.rng
 # Project deliberate rows first. Close to the field the row follows the perimeter curve.
 for v in np.arange(0,217.21,7.73):
  y=54.272-v
  accept(-217.841+.012*v,y,rng.uniform(8.72,12.35),rng.uniform(2.88,4.67),2 if v<131.2 else 0)
 for i in range(18):
  for x in (-122.613,-79.672):
   y=76.23+i*9.71
   accept(x,y,rng.uniform(7.831,11.39),rng.uniform(2.369,4.098),rng.choice([3,3,0,1]))
 for y in np.arange(-226,-127,8.413):
  accept(360.22,y,rng.uniform(6.41,9.95),rng.uniform(1.994,3.438),0)
 for x,y,h,r,k in [(-314.124,-190.262,12,4.97,0),(-300.74,-200.645,13.86,4.359,0),(-312.035,-222.393,11.73,5.87,0),(-301.836,-217.813,9.49,4.554,1),
  (-119.18,84.45,12.66,5.76,3),(-12.5,66.432,7.74,3.723,1),(6.7,83.91,17.77,6.68,3),(6.8,95.1,14.471,5.168,3),(-196.84,-152.42,12.37,4.991,0)]:
  accept(x,y,h,r,k)
 # Earlier canopy model is tied to the original CHM. Position and crown height are retained
 # for sites that pass clearance checks. The species and the remainder of the planting are illustrative.
 tree=np.fromfile('city/v2/wood/-11_6.bin','<i2').reshape(-1,6)
 xp=tree[:,0]/5-11*4096-2048;yp=6*4096+2048-tree[:,1]/5
 keep1=sh.contains_xy(outside(site,p),xp,yp)
 merged=0
 for X,Y,t in zip(xp[keep1],yp[keep1],tree[keep1]):
  x,y=p.local(X,Y);h=t[3]/10;r=(t[4]&255)/20
  if accept(x,y,h,r,rng.choice([0,0,1,3,3,2])):merged+=1
 # Fine canopy at the east and west borders matches the scale of campus photographs.
 xy=np.column_stack((rng.choices(np.arange(-354.7,362,.148),k=6634),rng.choices(np.arange(-269,271,.166),k=6634)))
 for i,(x,y) in enumerate(xy):
  if not sh.contains_xy(safe,x,y):continue
  if -188<x<14 and -238<y<-159 and rng.random()<.52:continue
  rim=abs(x)>316 or y< -229 or y>235
  if not rim and rng.random()>.586:continue
  h=rng.uniform(5.312,14.226 if rim else 11.79)
  kind=rng.choice([0,0,0,0,1,1,3,3,2,0])
  accept(x,y,h,h*(rng.uniform(.224,.336)if kind==3 else rng.uniform(.279,.466)),kind)
 print('rows and stems',len(p.gdn.sites),'incl prior crown sites',merged,'safe m²',safe.area)
 # Pole lamps clear the asphalt and the parapets of the draped terrain.
 p.section('校园照明',METAL)
 poles=[]
 for line,width in roadways(p).values():
  if line.length<32:continue
  for i,off in enumerate(np.arange(6.37,line.length-2.29,28.613)):
   c,d=line.interpolate(off-.483),line.interpolate(off+.483)
   a=atan2(d.y-c.y,d.x-c.x)
   for side in (1,-1):
    x,y=axispt(c.x,c.y,a,.483,side*(.681+width*.5))
    pt=sh.Point(x,y)
    if drive.distance(pt)<.16 or keep.distance(pt)<1.347 or not local.contains(pt)or avoid.contains(pt):continue
    if min([hypot(x-u,y-v)for u,v in poles]+[100])<12.2:continue
    poles.append((x,y))
    z=p.surface(x,y)+.136
    lightpost(p,x,y,z,3.869,a)
    p.luminaire(x,y,z+3.862,9.23,.726)
    break
 # Garden seating to the side of the paths. Do not cast a shadow from the large flat patches.
 for x,y,a in [(-134.037,111,0),(-102.623,146,0),(-195,168,.5),(42.927,28.285,.1),(75.17,110.8,0),(-246.256,92.661,0),(-232.89,-113.773,.03),(-122.447,-201.563,0)]:
  bench(p,x,y,p.surface(x,y)+.148,a)
def run():
 p=College('grounds')
 area=visible(p)
 planting(p,area)
 g=GLB()
 p.output(g,'成都东软学院 · 院落与园路',anchor=(2,1),groundonly=True,noShadow=True)
 publish(g,'nsuzone')
if __name__=='__main__':run()
