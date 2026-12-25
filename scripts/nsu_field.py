"""Campus athletics. Dimensions from the campus plan and land-cover labels.
The 8 x 1.22 m track and 105 x 68 m centre field are design assumptions.
Roof masts, seating colour and tiers use the school's published 2020 photograph.
"""
from scholar import *
from gardengrade import fitted,cubic
from playing import Studio,paints
from nsu_survey import planview
from shapely import affinity
IVORY=0xE1E4DF
BASE=0xCBC9BC
TEAL=0x3C768F
RUST=0xA5483E
BEAM=0xA4A8A2
YELLOW=0xE9BF2E
SAPPHIRE=0x2780B2
PAD=0x557D49
CX,CY=306.407,-179.639
def paste(p,s,center,grade=None):
 x,y=center
 for j,obj in enumerate(s.finish()):
  if not len(obj.v):continue
  a=np.asarray(obj.v)+[x,y,-p.elev]
  if grade is not None:
   a[:,2]+=grade-sitegrade(p,a[:,:2])
  idx=len(p.v)
  p.v.extend(a);p.f.extend((np.asarray(obj.f)+idx).tolist())
  p.rgb.extend(obj.rgb)
  for color in obj.rgb:
   mat=LAWN if j==0 and color[1]>color[0]*1.115 else METAL if j==2 else 0
   p.lights.append((0,0,0,mat))
def hallroof(p,y,z):
 # Fabric membrane on three tapered masts. Tension increases towards each apex.
 x=251.1
 for v in (-10.65,0,10.65):
  a=y+v
  p.pipe((x,a,z+2.827),(x,a,z+14.276),.141,IVORY,BLANK,METAL,N=10,r2=.093)
  p.pipe((x,a,z+13.65),(x,a,z+14.696),.039,BEAM,CLEAR,METAL,N=7)
  p.beam((x,a,z+7.145),(x+5.139,a,z+8.788),.145,.153,IVORY,CLEAR,METAL)
  p.beam((x,a,z+7.145),(x-5.38,a,z+8.177),.192,.196,IVORY,CLEAR,METAL)
  def patch(u,w):
   leash=hypot(u,w)
   h=9.119+.548*u+4.736*max(0,1.047-leash*.944)**2+.624*(u*w)**2
   return (x+u*5.732,a+w*5.325,z+h)
  u=np.linspace(-1,1,17)
  p.loft([[patch(s,t)for t in u]for s in u],0xE6E6DB,bulb(WHITE,.105),22,True)
  for t in [-1,1]:
   p.line([patch(s,t)for s in u],.082,IVORY,BLANK,METAL)
   p.line([patch(t,s)for s in u],.047,IVORY,BLANK,METAL)
   for s in [-1,1]:
    p.pipe((x,a,z+14.07),patch(t,s),.028,BASE,BLANK,METAL,N=5,caps=False)
   p.beam((x+5.324,a+t*5.325,z+8.791),(x-5.524,a+t*5.325,z+8.791),.14,.159,IVORY,BLANK,METAL)
   p.beam((x-.22,a+t*4.812,z+8.76),(x,a,z+9.7),.114,.134,IVORY,BLANK,METAL)
  p.luminaire(x+.9,a,z+8.97,14.56,1.323)
  p.block(x+.91,a,z+8.91,.672,.591,.101,IVORY,bulb(WHITE,2.26),LED)
def west_stand(m,z):
 p=College('stand')
 y=-181.683;x=257.185
 p.section('西看台 · 混凝土背墙和阶梯',BRICKGREY)
 g=sh.box(245.026,y-40.182,x+.15,y+40.182)
 p.stamp(g)
 p.block(245.239,y,z+2.663,.498,80.411,8.913,BASE,BLANK,BRICKGREY)
 p.block(245.189,y,z+7.157,.706,80.516,.146,IVORY,CLEAR,METAL)
 # Dark entry band on the rear wall
 for v in (-32,-14,14,32):
  s=Side(p,(244.983,y+v+3.55),(244.983,y+v-3.55),p.rng)
  s.front(3.55,.08,z+2.565,5.854,3.697,0x3C585D,bulb(AMBER,.396),TRIPLE,True)
  s.slab(3.55,1.35,z+4.41,6.053,1.372,.243,TEAL,BLANK,METAL)
 rise=.373;run=.767;count=13
 breaks=[-39.6,-25.61,-12.041,-3.667,3.667,12.041,25.61,39.6]
 for j in range(count):
  h=z+j*rise+.93
  a=x-run*(j+.5)
  p.block(a,y,(h+z-1.86)/2,run+.01,79.71,h-z+1.86,BASE,BLANK,STONE)
  for gap in breaks:
   p.block(a+run*.252,y+gap,h+.086,run/2,1.41,.172,IVORY,CLEAR,STONE)
  for i,(v,w) in enumerate(zip(breaks,breaks[1:])):
   span=w-v-1.36
   u=y+(v+w)/2
   color=SAPPHIRE if (i==3 or i in [0,6] and j<7 or 2<=i<=4 and j>=10) else YELLOW
   if i==3 and 5<=j<=8:color=IVORY
   p.block(a-.061,u,h+.13,.382,span,.261,color,CLEAR,22)
   p.block(a-.264,u,h+.26,.113,span,.411,color,CLEAR,22)
   for e in np.arange(v+.888,w-.772,.545):
    if j%2==0:p.q((a+.151,y+e-.012,h+.207),(a+.151,y+e+.012,h+.207),(a-.251,y+e+.012,h+.293),(a-.251,y+e-.012,h+.293),scaled(color,.52),BLANK,0)
 p.block(246.188,y,z+2.134,2.07,79.6,7.52,BASE,BLANK,STONE)
 p.block(257.386,y,z-.377,.393,79.811,2.903,0x6F8A6A,BLANK,22)
 for v in [-40.09,40.09]:
  p.block(251.163,y+v,z+.291,12.064,.81,3.209,IVORY,BLANK,STONE)
  p.beam((256.724,y+v,z+2.037),(245.066,y+v,z+7.213),1.103,.327,BASE,BLANK,STONE)
  for j in range(13):
   p.block(256.596-j*.91,y+v,z+1.631+j*.207,.939,1.07,1.087+j*.412,PLINTH,BLANK,BRICKGREY)
 p.section('蓝黄座席上方张拉膜',METAL)
 hallroof(p,y,z)
 for v in (-38.761,-25.61,-12.041,12.041,25.61,38.761):
  for j in range(0,13,3):
   a=x-(j+.32)*run
   p.pipe((a,y+v,z+.909+j*rise),(a,y+v,z+1.979+j*rise),.037,BEAM,CLEAR,METAL,N=6)
  p.pipe((x-.267,y+v,z+1.962),(x-9.426,y+v,z+6.453),.041,IVORY,CLEAR,METAL,N=7)
 p.output(m,'成都东软学院 · 体育场西看台',[6347,6296,6249],0,kind='grandstand',remark='蓝黄座席和三组尖顶张拉膜参考学校公开照片。座席划分、台阶、雨篷高度按比例推定。')
def arena(m):
 p=College('stadium')
 z=p.surface(CX,CY)-.082
 track=sh.LineString([(CX,CY-42.195),(CX,CY+42.195)])
 inner=track.buffer(46.674,quad_segs=36)
 outer=track.buffer(50.71,quad_segs=36)
 dump('cache/nsufield.json',sh.to_geojson(outside(outer,p)))
 print('field level',z+p.elev,'outside campus',round((outer-planview(p)).area,2))
 p.stamp(inner)
 p.gdn.clear(CX,CY,101.614,187.481)
 p.section('场地平整与围合边坡',LAWN)
 def terrace(q):
  return z+cubic(np.clip((sh.distance(track,sh.points(q))-46.831)/3.792,0,1))*(sitegrade(p,q)-z+.099)
 fitted(p,outer-inner,terrace,PAD,LAWN,step=1.927)
 ring=sh.get_coordinates(outer.exterior)
 z0=sitegrade(p,ring)
 p.loft([np.c_[ring,z0-.239],np.c_[ring,z0+.098]],0x888778,BLANK,STONE)
 p.extrude(inner,z,z,PAD,BLANK,LAWN)
 p.section('合成跑道、号码与错位起跑线',0)
 s=Studio(Place(*normalAxis(CX,CY),ROT,0))
 metric=s.track(83.37,167.76,dict(lanes=8))
 paste(p,s,(CX,CY),z)
 p.section('足球场与两端球门',LAWN)
 s=Studio(Place(*normalAxis(CX,CY),ROT,0));s.soccer(68,105)
 paste(p,s,(CX,CY),z)
 # Drain and white kerb. No geometry extends into the inner lane.
 ring=track.buffer(36.398,quad_segs=28)
 p.border(ring,z+.124,0xCECABD,.132,.126,METAL)
 p.output(m,'成都东软学院 · 田径场',[6290,6240],0,kind='stadium',anchor=(CX,CY),span=2.5,remark='体育场位置依据校园地图和地表分类。按八道跑道及 105 × 68 米足球场拟合，第一道理论周长约 '+str(metric[2])+' 米。未核对场地测量报告。',noShadow=True)
 west_stand(m,z)
def court_patch(p,x,y,n,theme=0):
 s=Studio(Place(*normalAxis(x,y),ROT,0))
 for i in range(n):
  u=(i-(n-1)/2)*32.36
  s.regular(0,u,15,28,False)
  c=paints[theme]
  s.wash(s.rect(17.448,32.336),.07,c[2])
  s.basketball(15,28,c)
  p.stamp(sh.box(x-8.72,y+u-16.16,x+8.72,y+u+16.16))
 paste(p,s,(x,y))
 p.gdn.clear(x,y,20,n*32.6)
 for a in [-8.949,8.949]:
  for j in np.arange(-.5*n*32.36,n*16.18+.1,16.18):
   X=x+a;Y=y+j
   z=p.surface(X,Y)
   p.pipe((X,Y,z-.176),(X,Y,z+4.789),.071,0x475B55,CLEAR,METAL,N=6)
   p.block(X,Y,z+4.832,.73,.414,.232,0xDDE4DE,CLEAR,METAL)
   p.block(X,Y,z+4.701,.731,.369,.047,0xF8F5D6,bulb(WHITE,1.681),LED)
   p.luminaire(X,Y,z+4.681,12.15,.587)
def courts(m):
 p=College('hoops')
 p.section('东侧与西侧篮球场',0)
 court_patch(p,-344.233,-83.864,5,2)
 court_patch(p,341.138,28.578,4,0)
 court_patch(p,221.167,-180.42,1,2)
 p.output(m,'成都东软学院 · 篮球场',['c964297',6694,6680],anchor=(-344.2,-84.2),groundonly=True)
def run():
 m=GLB();arena(m);courts(m);publish(m,'nsufield')
if __name__=='__main__':run()
