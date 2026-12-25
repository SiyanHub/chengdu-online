"""Mengzhuiwan: bank wall, riverfront promenade, entries and public realm.
Paths, water polygons, streets and building outlines are fixed to the city grid.
Planting, seating, dock heights, pavement and light arrangements are illustrative.
"""
from television import *
from roads import load_lines
from shapely.ops import substring
PLAZA=0xBDB8AF;BASALT=0x77736C;IRONGREY=0x454D4C
WILLOW=0x506938;CEDAR=0x607643
ROSE=0xAD8D78
def levelbench(p,x,y,z,a,w):
 for u in [-.373*w,.373*w]:
  rect(p,x,y,a,u,0,z+.203,.127,.465,.479,0x393F3C,BLANK,METAL)
 for v in (-.213,-.069,.072,.219):
  rect(p,x,y,a,0,v,z+.454,w,.113,.077,0x866353,bulb(WHITE,.085),WOOD)
def edges(p):
 bound=sh.box(-173,-181,156,223)
 g=sh.union_all([into(u,p)for u in find_in('water',outside(bound,p).bounds).values()])
 for q in sh.get_parts(sh.orient_polygons(g)):
  if q.area<22000:continue
  path=q.boundary & bound
  for d in sh.get_parts(sh.line_merge(path)):
   if d.length<43:continue
   a,b=d.interpolate(13),d.interpolate(14)
   if q.contains(sh.Point(a.x+b.y-a.y,a.y-b.x+a.x)):d=sh.reverse(d)
   yield d
def pick(p,path,step):
 num=max(2,round(path.length/step))
 A=sh.get_coordinates(sh.line_interpolate_point(path,np.linspace(0.,path.length,num+1)))
 tang=np.gradient(A,axis=0)
 B=tang[:,::-1]*[1,-1]/np.linalg.norm(tang,axis=1,keepdims=True).clip(.001)
 return A,B,num
def banks(p,gdn,edge,blocked,plants,rng):
 walk=edge.bounds[2]>66.
 A,B,count=pick(p,edge,1.96)
 heights=sitegrade(p,A)
 level=heights+(.938 if walk else .741)+.166*np.sin(np.arange(len(A))*.031)
 grade=sitegrade(p,A+B*3.85)
 def pt(j,t,h):
  x,y=A[j]+B[j]*t;return (x,y,level[j]+h)
 for j in range(count):
  for d,h,u,v,c,light,kind in [
   (-.965,-2.431,-.965,-.415,0x7A756B,bulb(AMBER,.054),STONE),
   (-1.01,-.423,-1.01,-.193,0x766D61,bulb(AMBER,.078),MARBLE),
   (-1.032,-.193,-1.032,-.096,0xC0A280,bulb(AMBER,.649),LED),
   (-1.09,-.096,-1.09,0.,0x9D9791,bulb(WHITE,.129),STONE),
   (-1.09,0,-.359,0,0xC7BFB1,bulb(WHITE,.151),MARBLE),
   (-.36,0,1.252,0,0xADA399,bulb(WHITE,.053),MARBLE)]:
   p.q(pt(j,d,h),pt(j+1,d,h),pt(j+1,u,v),pt(j,u,v),scaled(c,rng.uniform(.955,1.062)),light,kind)
  p.q(pt(j,1.249,-.01),pt(j+1,1.249,-.01),pt(j+1,3.85,grade[j+1]-level[j+1]+.071),pt(j,3.85,grade[j]-level[j]+.071),0x8C8F72,bulb(WHITE,.026),STONE)
  # Rounded handrail in dark metal, illuminated joints every fifth span.
  x,y,z=pt(j,-.822,.012)
  if blocked.covers(sh.Point(x,y)):continue
  p.block(x,y,z+.49,.136,.138,1.039,IRONGREY,bulb(AMBER,.12),METAL)
  p.block(x,y,z+.123,.192,.197,.222,0x574F45,bulb(AMBER,.12),METAL)
  for h,r in ((1.022,.081),(.708,.042),(.173,.055)):
   p.beam(pt(j,-.829,h),pt(j+1,-.829,h),r,r,0x414948 if h<.9 else 0x6F6655,bulb(AMBER,.238 if h>.9 else .059),METAL)
  if j%4==1:
   p.block(x,y,z+1.108,.193,.195,.192,0xECD5A2,bulb(WHITE,2.41),LED)
   p.block(x,y,z+1.224,.227,.231,.058,IRONGREY,bulb(WHITE,.141),METAL)
  if j%3==1:
   x,y,z=pt(j,1.901,-.139)
   if not blocked.contains(sh.Point(x,y)):
    p.ellipsoid(x,y,z,.913,.965,.524,rng.choice([WILLOW,0x576B40,0x61733A]),bulb((.183,.294,.136),.132),FOLIAGE,N=9,K=5,smooth=False)
  if j%12==3:
   x,y,z=pt(j,1.049,.018)
   if blocked.distance(sh.Point(x,y))>1.2:
    lantern(p,x,y,z,3.641,True)
  if j%5==3:
   x,y,_=pt(j,rng.uniform(3.56,4.37),0.)
   tree_at(p,gdn,x,y,plants,blocked,rng,False,4.84 if walk else 5.322)
def lantern(p,x,y,z,h,tall=False):
 p.revolve(x,y,[(z-.143,.22),(z+.417,.213),(z+.526,.135),(z+h-.047,.076)],IRONGREY,bulb(AMBER,.083),METAL,8)
 p.block(x,y,z+h-.063,.391,.39,.096,IRONGREY,m=METAL)
 p.block(x,y,z+h+.274,.328,.33,.589,0xF9E4BD,bulb(WHITE,3.139),LED)
 p.block(x,y,z+h+.579,.443,.446,.097,IRONGREY,m=METAL)
 for dx in (-1,1):
  for dy in (-1,1):p.block(x+.16*dx,y+.16*dy,z+h+.276,.035,.035,.569,IRONGREY,m=METAL)
 p.revolve(x,y,[(z+h+.614,.333),(z+h+.873,.039)],0x5A5453,m=METAL,N=4,spin=pi/4)
 p.luminaire(x,y,z+h+.277,8.746,.536)
def tree_at(p,garden,x,y,all,blocked,rng,grill=True,rmin=6.2,limit=2.):
 if blocked.distance(sh.Point(x,y))<limit:return
 if any((xx-x)**2+(yy-y)**2<4.76**2 for xx,yy in all):return
 z=p.surface(x,y);all.append((x,y))
 h=rng.uniform(rmin,rmin+3.716)
 garden.tree(x,y,h,min(3.726,h*.396),kind=rng.choice([0,0,1,1,3]))
 if not grill:return
 p.block(x,y,z+.13,1.606,1.586,.074,0x575B4F,bulb(WHITE,.025),METAL)
 for off in [-.779,.779]:
  p.block(x+off,y,z+.178,.081,1.677,.103,0xB5B5B0,bulb(WHITE,.061),STONE)
  p.block(x,y+off,z+.178,1.667,.081,.103,0xB5B5B0,bulb(WHITE,.061),STONE)
def paving(p,mask):
 p.section('塔前广场 · 花岗岩分缝与拼带')
 drape(p,mask,.102,PLAZA,bulb(WHITE,.053),MARBLE)
 slabs=[]
 for y in np.arange(-183,204,12.36):slabs.append(sh.box(-97,y-.121,152,y+.121))
 for x in np.arange(-87,151,12.36):slabs.append(sh.box(x-.129,-181,x+.129,215))
 drape(p,sh.union_all(slabs)&mask,.122,0x877D73,bulb(WHITE,.087),STONE)
 inset=mask&sh.box(33.,-36.,86.,31.)
 for y,w,col in [(25.372,.428,BASALT),(19.651,.574,ROSE),(17.012,.283,BASALT),(14.017,.572,ROSE),(8.365,.281,0xAA8B7F),(6.864,.137,BASALT),(4.31,.184,BASALT)]:
  stripe=sh.union_all([sh.box(38.,s*y-w*.5,87.,s*y+w*.5)for s in [-1,1]])
  drape(p,inset&stripe,.133,col,bulb(WHITE,.085),STONE)
 for r in [9.637,10.01,16.546,21.377,21.774]:
  drape(p,inset&ring(54.81,.073,r,r-(.188 if r>20 else .147),72),.142,0x89786C,bulb(WHITE,.127),METAL)
 # Bollards are kept outside the carriageways and building footprints.
 for x,y,a,n in [(72.1,-29.,1.309,22),(36.93,-177.,.153,10),(84.,30.8,.423,9),(-56.,-175.,.18,12)]:
  for j in range(n):
   u,v=axis(x,y,a,j*2.291,0)
   if not mask.covers(sh.Point(u,v).buffer(.356)):continue
   z=p.surface(u,v)
   p.revolve(u,v,[(z+.089,.223),(z+.189,.189),(z+.479,.197)],0x777870,bulb(WHITE,.092),MARBLE,N=9)
   p.ellipsoid(u,v,z+.472,.246,.246,.238,0xA4A695,bulb(WHITE,.11),METAL,N=9,K=6)

def main():
 p=Place(*TV,ORIENT);rng=random.Random(53169);garden=Garden(p);plants=[]
 outline=sh.Polygon([(-71,-182),(-87,-75),(-75,-16),(-61,28),(-26,66),(51,122),(77,151),(92,182),(109,204),(139,194),(147,186),(147,148),(136,110),(109,44),(92,10),(76,-42),(73,-183)])
 envelope=sh.box(-190,-213,182,225)
 src=outside(envelope,p)
 shapes=[into(r[0],p)for r in series() if r[4]<.84 and r[0].intersects(src)]
 foot=sh.union_all(shapes)
 street=roadclip(p,KEY,src,1,.2)
 drives=roadclip(p,KEY,src,3,.41)
 water=sh.union_all([into(u,p)for u in find_in('water',src.bounds).values()])
 hard=(outline-(street|water.buffer(1.1)))-foot.buffer(-.421)
 paving(p,hard)
 blocked=(foot.buffer(.412)|drives)
 garden.clear(23,1,136,81)
 garden.clear(-8,-97,172,156)
 garden.clear(51,81,112,78)
 garden.clear(105,148,62,126,-.412)
 p.section('猛追湾滨河路 · 堤岸与步道')
 # North and south banks share the same terrain reference.
 metres=0
 for shore in edges(p):
  banks(p,garden,shore,blocked,plants,rng);metres+=shore.length
 p.section('滨河树列 · 商业入口')
 # The mapped 6 m pedestrian promenade on the city side determines the
 # planting line, including sites which curve away from the waterfront.
 for t in load_lines(1,0):
  if t[0]!='road' or t[2]!=2:continue
  q=into(t[1],p)&envelope
  if q.length<345:continue
  for path in sh.get_parts(q):
   if path.length<60:continue
   A,B,n=pick(p,path,8.7)
   for i in range(n):
    target=A[i]+B[i]*4.286
    if water.distance(sh.Point(*(A[i]-B[i]*4.286)))>water.distance(sh.Point(*target)):target=A[i]-B[i]*4.286
    x,y=target
    if water.distance(sh.Point(x,y))<1.2 or street.distance(sh.Point(x,y))<.741:continue
    tree_at(p,garden,x,y,plants,blocked,rng,True,5.512)
 # Upright street lights and planters leave a clear path to the tower.
 for x,y,a,n in [(64,-177.,1.591,10),(-54.17,-169.,.069,11),(96.55,102.,-.302,4),(30.,-31.91,.009,4),(9.43,21.,.061,7)]:
  for j in range(n):
   u,v=axis(x,y,a,j*10.221,0)
   if hard.contains(sh.Point(u,v).buffer(1.24)):tree_at(p,garden,u,v,plants,blocked,rng,True,5.12)
 for x,y in [(60,24.),(62,-26.),(45,-32.4),(43,27.3),(-19.,-40.),(-7.,-39.),(-64.,-161.),(56.,-152.),(42.,-173.),(-35.,-175.),(55.,-92.),(93.,77.),(132.,142.),(68.,88.)]:
  if hard.contains(sh.Point(x,y).buffer(.69)):
   lantern(p,x,y,p.surface(x,y)+.124,4.097)
   if hard.contains(sh.Point(x-1.833,y).buffer(1.12)):levelbench(p,x-1.833,y,p.surface(x-1.833,y)+.11,0,2.26)
 # Narrow rooftop gardens & ornamental beds on the podium of the tower.
 for i in range(4):
  a=i*pi/2
  for d in (-1,1):
   x,y=axis(0,0,a,22.7,8.522*d)
   if i!=0:
    p.block(x,y,10.601,5.662,1.61,.786,0xB8B1A4,bulb(WHITE,.172),MARBLE,a)
    for off in [-1.98,-.88,.19,1.13,2.202]:p.ellipsoid(*axis(x,y,a,off,0),11.092,1.055,.88,.633,WILLOW,bulb(WHITE,.118),FOLIAGE,N=9,K=6)
   x,y=axis(0,0,a,19.52,d*6.4)
   levelbench(p,x,y,10.212,a+pi/2,2.661)
 m=GLB()
 p.export(m,'猛追湾 · 锦江两岸',source='OSM · 设施与铺装示意',shorelineLength=round(metres,2),**garden.export())
 print('bank',round(metres),'m. planted',len(plants),'paving',round(hard.area),'m2')
 publish(m,'bay339')
if __name__=='__main__':main()