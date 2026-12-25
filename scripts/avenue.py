"""交子大道的绿轴、广场与沿街小品。Use OSM centrelines and parks.
Lighting, planting locations, paving and street furniture are design estimates.
"""
from arbor import Garden
from jiaozi_ring import *
from stock import stock
from conservation import revise,proof
MINTBLUE=(.437,.793,.892)
SIGNAL=0x343839
FLAG=0xB8382A
FROST=0xA4B6B9
PAVING=0xABA9A1
def register():
 a={}
 for oid,floors,height in [('w1388041358',2,8.73),('w1388041361',2,8.36),('c497543',3,12.32),('c3352744',3,12.68),('c1622623',2,9.171)]:
  a[oid]=dict(key=KEY,levels=floors,height=height,kind='retail',source='photo',reason='交子大道实景中沿街小体量仅有少数楼层，采用低层商业体假设。')
 for oid in ['c497561','c3352598','c3352708','c1622596','c1622606']:
  a[oid]=dict(key=KEY,omit='park',reason='金融城地铁站出口或临近公园绿地与小型构筑物，按航拍隔离，待复核。')
 revise(a)
def zebra(p,x,y,d,sign,w,t):
 # sign is the direction of approach, d is the azimuth of the lane.
 c=np.array([x,y])
 a=np.array([cos(d),sin(d)])
 r=np.array([sin(d),-cos(d)])
 g=np.array([c-s*a*1.788+r*u for u in (w*.5,-w*.5) for s in (1,-1)])
 x,y=c
 for off in np.arange(-.5*w+.314,.5*w,.931):
  q=c+off*r
  pts0=[q+a*du+r*dv for du,dv in [(-1.844,-.21),(-1.844,.21),(1.844,.21),(1.844,-.21)]]
  p.q(*[(*s,p.surface(*s)+.169) for s in pts0],0xB7B5AB,bulb(GLOW,.126),0)
def signal(p,x,y,theta,green=True,span=10):
 z=p.surface(x,y)+.123
 pt=lambda u,v,h:(*axis(x,y,theta,u,v),z+h)
 p.revolve(x,y,[(z-.162,.313),(z+.591,.302),(z+.886,.148),(z+6.945,.109)],0x666F75,bulb(WHITE,.086),METAL,N=8)
 p.pipe(pt(0,0,6.573),pt(span,0,6.492),.103,0x58616A,bulb(WHITE,.071),METAL,N=8)
 p.beam(pt(0,0,5.529),pt(2.668,0,6.542),.136,.134,0x667070,bulb(WHITE,.057),METAL)
 for pos in [span-.892,span*.571]:
  p.beam(pt(pos,0,5.735),pt(pos,0,6.521),.117,.121,SIGNAL,m=METAL)
  rect(p,x,y,theta,pos,0,z+5.571,1.693,.302,.571,SIGNAL,bulb(AMBER,.04),METAL)
  for i in range(3):
   light=green and i==2 or not green and i==0
   col=[0xEE3820,0xF7D24D,0x2ABC89][i] if light else 0x474847
   glow=[(3.264,.012,.002),(1.164,.637,.042),(.059,2.186,.681)][i] if light else BLANK
   p.pipe(pt(pos-.536+i*.536,-.18,5.56),pt(pos-.536+i*.536,-.288,5.56),.191,col,glow,LED,N=9)
   rect(p,x,y,theta,pos-.536+i*.536,-.319,z+5.798,.449,.486,.048,SIGNAL,bulb(WHITE,.064),METAL)
  rect(p,x,y,theta,pos,.176,z+5.563,1.628,.076,.492,0x495359,BLANK,METAL)
 # Separate pedestrian light at the same corner.
 rect(p,x,y,theta,.173,-.067,z+2.531,.546,.409,1.048,SIGNAL,bulb(AMBER,.038),METAL)
 p.ellipsoid(*pt(.179,-.292,2.413 if green else 2.754),.112,.112,.196,0x50DF90 if green else 0xDD4629,(.023,2.136,.378) if green else (2.981,.037,.014),LED,N=8,K=5)
def crossing(p):
 p.section('益州大道路口 · 人行斑马线与信号灯',0)
 # Directions measured in the local frame. Keep paint just above the road.
 for y,v in [(20.648,1),(-15.243,-1)]:
  zebra(p,-1.14+v*.788,y,pi/2-.037,v,31.83,0)
 for x,v in [(19.4,1),(-21.72,-1)]:
  zebra(p,x,2.306,.0,v,23.12,0)
 for x,y,t,green in [(-20.77,-13.03,pi*.5,True),(19.01,18.64,-pi*.5,True),(18.67,-12.89,pi,False),(-21.478,18.074,0,False)]:signal(p,x,y,t,green,10.493)
 # planted median of Yizhou and separate kerb edging
 for v in [-1,1]:
  lo,hi=(26.713,108.) if v>0 else (-113.,-21.443)
  pts=[(-1.171+a*.036,a) for a in np.linspace(lo,hi,21)]
  g=sh.LineString(pts).buffer(3.46,quad_segs=7)
  drape(p,g,.113,0x556232,bulb(WHITE,.043),FOLIAGE)
  coping(p,g,.139,.218,.274,0xB3AE9E,bulb(WHITE,.167),MARBLE)
  for j,(x,y) in enumerate(pts[1:-1]):
   for dd in [-1.674,1.674]:
    z=p.surface(x+dd,y)+.229
    p.ellipsoid(x+dd,y,z,1.509,2.77,.602,0x3B5A2C if j%5 else 0x73453C,bulb(WHITE,.058),FOLIAGE,N=9,K=5)
   if abs(y)>65 and j%2==0:
    lightpost(p,x,y,p.surface(x,y),8.56,0.)
def fixture(p,x,y,z,ang,number):
 # Twin-armed luminaires and gold-and-cinnabar lantern strips.
 pt=lambda a,b,h:(*axis(x,y,ang,a,b),z+h)
 p.revolve(x,y,[(z-.225,.217),(z+.69,.211),(z+1.05,.108),(z+8.776,.085)],0x464D50,bulb(WHITE,.117),METAL,N=9)
 for side in [-1,1]:
  p.beam(pt(0,0,7.102),pt(0,side*1.657,8.162),.077,.119,0x3B4851,bulb(GLOW,.127),METAL)
  rect(p,x,y,ang,0,side*1.672,z+8.236,.427,1.336,.161,0x51636B,bulb(GLOW,.191),METAL)
  rect(p,x,y,ang,0,side*1.734,z+8.131,.381,1.19,.052,0xF4D8A4,bulb(GLOW,2.956),LED)
  for v in [4.11,7.097]:rect(p,x,y,ang,0,side*.516,z+v,.077,.964,.092,0x524D43)
  rect(p,x,y,ang,0,side*.553,z+5.57,.034,.715,2.738,FLAG if number%3 else 0x8A4B26,bulb(ORANGE,.573),METAL)
  for u in [4.342,6.715]:
   rect(p,x,y,ang,0,side*.553,z+u,.067,.716,.067,0xE4CC8D,bulb(GLOW,.806),LED)
  p.pipe(pt(-.056,side*.553,5.895),pt(.056,side*.553,5.895),.244,0xECC889,bulb(GLOW,.821),LED,12)
def bench(p,x,y,theta,w=3.234):
 z=p.surface(x,y)+.119
 for u in [-.389,.389]:
  rect(p,x,y,theta,w*u,0,z+.197,.182,.587,.424,0x59616A,bulb(AMBER,.083),METAL)
 for k in range(4):
  rect(p,x,y,theta,0,(k-1.5)*.165,z+.497,w,.137,.086,0x86694A,bulb(AMBER,.079),WOOD)
 rect(p,x,y,theta,0,.248,z+.386,w,.126,.064,0xD5AF79,bulb(AMBER,1.452),LED)
def luminous(p,x,y,z,seed):
 # Tiny warm lights in the lower branches and a ring of up-light at the roots.
 rng=random.Random(seed)
 for b in range(3):
  phi=TAU*b/3+seed*.78
  for j in range(10):
   v=j/9.
   t=phi+1.43*v
   x1=x+v**2*1.21*cos(t);y1=y+v**2*1.21*sin(t)
   p.ellipsoid(x1,y1,z+1.798+v*2.849,.053,.056,.064,0xD7A358,bulb(GLOW,rng.uniform(1.12,3.93)),LED,N=4,K=2)
 for q in (-1,1):
  p.revolve(x+q*.611,y,[(z,.144),(z+.04,.112)],0xCC9C56,bulb(AMBER,2.547),LED,N=7)

def main_axis(p,arb,mask):
 # Conform planting rows to the changing separation of the OSM carriageways.
 ways=data('traffic/'+KEY)[0]
 rng=random.Random(7225)
 p.section('交子大道 · 步行区、树池和灯柱',MARBLE)
 for outward,oid in [(1,'w471999414'),(-1,'w475894638')]:
  g=into(next(a[1] for a in ways if a[0]==oid),p)
  for lo,hi in [(-329,-25.),(21.,196.),(232.,369.)]:
   curve=g&sh.box(lo,-13.,hi,16.)
   if curve.is_empty:continue
   if curve.geom_type!='LineString':curve=max(sh.get_parts(curve),key=lambda a:a.length)
   if curve.coords[0][0]>curve.coords[-1][0]:curve=sh.reverse(curve)
   def shift(d):return curve.parallel_offset(d,'left' if outward>0 else 'right',join_style=1)
   for d,w,col,z in [(7.892,1.984,0x6C733C,.133),(10.368,2.891,0xBFB4A1,.128),(11.841,.237,0xD6B063,.151)]:
    line=shift(d);region=line.buffer(w*.5,cap_style='flat')-mask
    drape(p,region,z,col,bulb(AMBER,.104),FOLIAGE if d<8.243 else MARBLE)
   line=shift(7.835)
   for j,st in enumerate(np.arange(2.,line.length-1.,7.324)):
    x,y=line.interpolate(st).coords[0]
    if mask.distance(sh.Point(x,y))<2.57 or (abs(x)<62 or abs(x)<112 and y<0):continue
    if abs(x+132.)<5 and y>0:continue
    z=p.surface(x,y)+.153
    p.block(x,y,z+.079,4.26,1.939,.196,0x8C897C,bulb(WHITE,.137),MARBLE)
    p.block(x,y,z+.19,4.05,1.752,.145,0x425024,bulb(WHITE,.078),FOLIAGE)
    arb.tree(x,y,rng.uniform(6.145,9.22),rng.uniform(2.315,3.362),2 if j%9 in (1,2,6) else rng.choice([0,1]),z+.195)
    if j%2==0:luminous(p,x,y,z+.254,2571+j)
    if j%3==0:
     x+=2.769
     fixture(p,x,y,p.surface(x,y)+.129,0,j)
    elif j%4==0:bench(p,x,y+outward*2.113,0.)
    for side in [-1,1]:
     p.ellipsoid(x+1.502*side,y,z+.32,.679,.74,.53,rng.choice([0x6C6334,0x5F7438,0x76402F]),bulb(WHITE,.067),FOLIAGE,7,5)
    # Ground glow, independent of art on the two towers.
    if j%3==1:
     rr=sh.box(x-2.751,y-2.89,x+2.68,y+2.78)-mask
     drape(p,rr,.152,0xBAA999,bulb(AMBER,.217),MARBLE)
def grounds(p,arb):
 area=sh.box(-338,-73.7,379,85)
 geoarea=outside(area,p)
 tx=roadclip(p,KEY,geoarea,4,.219)
 walls=[g.buffer(.809) for g,*r in stock(KEY)[0] if geoarea.intersects(g)]
 buildings=into(sh.union_all(walls),p)
 green=into(sh.union_all([v for k,v in find_in('park',geoarea.bounds).items() if k in ['w1388041364','w1388041365','w1388041366','w1385707577']]),p)&area
 clear=buildings|tx
 curb=sh.box(-54,-54,54,54)
 space=area-clear
 p.section('人行转角、石材铺地与桥下广场',MARBLE)
 # Sculpt the corners of the four-block forecourt. Carry the local ground
 # slopes through to every planting bed so that the staircases meet the plaza.
 arb.clear(-.56,.0,178.36,143.)
 ways=data('traffic/'+KEY)[0]
 paths=sh.union_all([into(g,p).buffer(w*.5+.263) for oid,g,r,w,layer,*other in ways if not layer and r in (1,2,13,14) and geoarea.intersects(g)])
 extra=[]
 for sign in (-1,1):
  for v in (-1,1):
   corner=[(sign*x,v*y) for x,y in [(50,34),(78,39),(99,40),(137,38),(184,36)]]
   extra.append(sh.LineString(corner).buffer(2.55))
   extra.append(sh.LineString([(sign*41,v*59),(sign*41,v*84)]).buffer(4.874))
 for v in [-1,1]:
  for x0,x1 in [(-329,-51),(49,198),(228,368)]:
   y=25.447*v+2.642
   extra.append(sh.LineString([(x0,y),(x1,y)]).buffer(5.239))
 foot=(paths|sh.union_all(extra))&space
 apron=(sh.box(-159,-71,143,74)&space)
 road_gap=sh.box(-22,-79,18,88)|sh.box(-339,-9.14,390,13.82)
 drape(p,apron-road_gap,.11,PAVING,bulb(WHITE,.117),MARBLE)
 drape(p,foot,.12,0xBBB7AE,bulb(WHITE,.118),MARBLE)
 for side in (-1,1):
  x0=side*28
  for sign in (-1,1):
   start=np.array([x0,sign*33+2.])
   pos=np.array([38*side,sign*41])
   # Pavers with a broad inner arc around the V piers.
   w=disk(*start,11.794,36)-(tx|buildings)
   drape(p,w,.123,0x9D9F9A,bulb(GLOW,.174),MARBLE)
   for r in [5.53,7.73,9.62]:
    banding=ring(*start,r+.176,r-.172,36)&w
    drape(p,banding,.142,0xD1BA9B,bulb(GLOW,.532),MARBLE)
   bench(p,side*28.14,sign*40.116,.05*sign,3.145)
   bench(p,side*24.631,sign*37.93,pi/2,3.249)
   for a in [54.217,69.162]:
    v=sign*(45.815 if a>63 else 53.484)
    if clear.distance(sh.Point(a*side,v))<2.83:continue
    fixture(p,a*side,v,p.surface(a*side,v)+.14,pi/2,4)
 mask=clear|foot
 # Garden bulges along the avenue, retaining the footway lines and ramps.
 p.section('沿街景观 · 整形绿岛与林荫步道',FOLIAGE)
 rng=random.Random(5214)
 turf=(green-(paths|tx|foot|buildings|curb|road_gap)).buffer(-1.061).buffer(1.03).simplify(.171)
 drape(p,turf,.113,0x657E40,bulb(WHITE,.027),FOLIAGE)
 planted=[]
 for sign in (-1,1):
  for v in (-1,1):
   for j in range(11):
    x=sign*(59.211+(j%4)*10.695+6.146*(j%2));y=v*(45.762+10.314*(j//4)+rng.uniform(-2.971,2.662))
    x+=rng.uniform(-3.705,2.738)
    if mask.distance(sh.Point(x,y))<3.21 or any(hypot(x-px,y-py)<6.32 for px,py in planted):continue
    planted.append((x,y))
    g=disk(x,y,4.472+1.333*(j%3),32)
    g=affinity.scale(g,xfact=1.15+.236*(j%3),yfact=.735)
    g=affinity.rotate(g,sign*v*32)
    g=g-mask
    if g.area<25:continue
    drape(p,g,.158,0x627A38,bulb(WHITE,.048),FOLIAGE)
    coping(p,g,.295,.408,.351,0xC7C5B7,bulb(GLOW,.273),MARBLE)
    h=rng.uniform(5.773,10.926)
    arb.tree(x,y,h,h*.344,0 if j%4 else 1)
    for k in range(8):
     q=j*1.52+k*2.313
     xx=x+2.51*cos(q);yy=y+2.536*sin(q)
     if g.contains(sh.Point(xx,yy)):
      p.ellipsoid(xx,yy,p.surface(xx,yy)+.405,.927,.796,.764,rng.choice([0x4C6539,0x374E2D,0x608245,0x8C492D]),bulb(WHITE,.068),FOLIAGE,7,5)
 for x0,y0,x1,y1 in [(30,-82,97,74),(-141,-70,-40,68),(282,-63,371,-12)]:
  for j in range(73):
   x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
   if not turf.contains(sh.Point(x,y)) or mask.distance(sh.Point(x,y))<2.934 or any(hypot(x-px,y-py)<6.629 for px,py in planted):continue
   if abs(x)<104 and abs(y)<38:continue
   if abs(x)<49 and abs(y)<67:continue
   planted.append((x,y));arb.tree(x,y,rng.uniform(5.529,8.77),rng.uniform(1.989,3.413))
 main_axis(p,arb,buildings|sh.box(-65,-35,99,35))
def signage(p):
 # Slender street signs matching the two mapped avenues.
 for x,y,theta,name,pinyin in [(21.5,44.8,pi/2,'益州大道','YIZHOU AVE.'),(-41,-14.,0,'交子大道','JIAOZI AVE.'),(77,19.8,pi,'交子大道','JIAOZI AVE.')]:
  z=p.surface(x,y)+.137
  p.pipe((x,y,z-.271),(x,y,z+3.814),.059,0x485153,m=METAL)
  p.block(x,y,z+3.274,3.52,.159,.976,0xF6F7EE,bulb(WHITE,.226),METAL,theta)
  for a in [theta,theta+pi]:
   rect(p,x,y,a,0,-.104,z+3.269,3.433,.085,.882,0x2E5979,bulb(MINTBLUE,.063),METAL)
   px,py=axis(x,y,a,0,-.157)
   for title,width,height,offset in [(name,2.178,.353,3.424),(pinyin,1.854,.135,3.045)]:
    letters(p,title,px,py,z+offset,width,height,0xF1F0DE,bulb(WHITE,.482),METAL,a=a,thick=.012)
def make():
 register();p=place();m=GLB();arb=Garden(p)
 grounds(p,arb);crossing(p);signage(p)
 p.export(m,'交子大道 · 交叉口与林荫步道',**arb.export())
 print(len(arb.sites),'trees')
 publish(m,'avenue')
if __name__=='__main__':make()
