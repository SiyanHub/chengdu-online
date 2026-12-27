"""Eastern Hope Tianxiang: cut corners and perimeter retained from the city."""
from skyline_more import *

IDS=['w544847786','w657848082']
PROJECT='w1307164284'
H=219.
# Four low/retail levels and two plant/transfer bands are design allowances.
# Doka gives the typical and final seven floor pitches. The last 12.6 m
# accommodate roof and crown, not additional occupied floors.
PITCH=[8.6,5.2,5.2,5.2]+[6.5 if k in(15,31)else 3.9 for k in range(5,39)]+[6.35]*6+[6.30]
SLABS=np.r_[0.,np.cumsum(PITCH)]
ROOF=float(SLABS[-1])
CLOUD=0xc4cdcc
BLUE=0x4f7685
BROWN=0x554b43
STRIPE=0x304758
REFERENCES=[
 'https://www.doka.com/cn/references/Tianxiang_square',
 'https://www.skyscrapercenter.com/complex/1048',
 'https://www.wacs.cn/index.php?a=show&c=index&catid=50&id=45&m=content',
 'https://www.shjqcz.cn/',way(PROJECT)]
def entrance_axis(p,j):
 return Face(p,*list(outlines(p.domain.simplify(.03)))[3 if j else 0])

def facade(f,index,corner):
 rng=random.Random(96138+index*763)
 # Persistent full-height mullions, grouped around darker, recessed glass.
 n=2*round(f.w/3.1)
 dx=f.w/n
 bottom=SLABS[4]-.08
 for i in range(n+1):
  u=dx*(i-n/2)
  edge=i in (0,n)
  main=edge or (i in (2,n-2))or i%4==0
  z=H-.12 if main else ROOF
  f.post(u,.39 if main else .151,(z+bottom)*.5,.165 if main else .079,
         .42 if main else .185,z-bottom,CLOUD if main else 0x788f97,METAL)
  if edge or main and not corner:
   v=(.155 if i%8 else .33)+rng.random()*.09
   f.panel(u,.403,(z+bottom)*.5,.109 if edge else .068,z-bottom-.1,FROST,LED,bulb(WHITE,v))
 if n>15:
  # Clear vertical recesses near both ends.
  for side in (-1,1):
   u=(n/2-3)*dx*side
   f.panel(u,.107,(bottom+ROOF)/2,dx*1.93,ROOF-bottom,0x244457,GLASS,bulb(ICE,.017))
 for floor in range(5,46):
  low,hi=SLABS[floor-1:floor+1];mechanical=floor in (15,31)
  h=hi-low
  if mechanical:
   f.panel(0,.12,(low+hi)/2,f.w,h,0x263e4a,METAL)
   for k in range(17):f.band(low+.27+.368*k,.12,.1,0x687b81,.187,METAL)
   f.band(hi-.28,.24,.39,CLOUD,.231,METAL)
   continue
  top=floor>=39
  window=h-(1.01 if top else .817)
  for i in range(n):
   u=dx*(i+.5-n/2)
   if not i%3:light=(rng.uniform(.08,.309)if rng.random()>.69 else rng.uniform(.003,.021),rng.choice([WHITE,TEA,ICE]))
   albedo=rng.choice([0x466d7d,0x426a7c,BLUE,0x57808c]if not corner else [0x304f63,0x324f60])
   f.panel(u,.057,low+window/2+.26,dx-.043,window,albedo,GLASS,bulb(light[1],light[0]*rng.uniform(.73,1.)))
  f.band(hi-.39,.084,.784 if top else .611,STRIPE,.088,METAL)
  f.band(hi-.051,.112,.108,MID,.116,METAL)
  if top:
   f.panel(0,.113,low+2.35,f.w,.087,METAL_LIGHT,METAL)
   f.panel(0,.096,low+2.46,f.w,.085,0x314a54,METAL)
 f.band(SLABS[38]+.009,.407,.383,CLOUD,.419,METAL)
 f.band(SLABS[38]-.173,.425,.062,FROST,.437,LED,bulb(ICE,.57))
 # Crown screen stops at exactly 219 m and is open at the centre.
 f.band(ROOF+.178,.434,.353,CLOUD,.413,METAL)
 f.panel(0,.021,(ROOF+H)/2,f.w,H-ROOF,0x284557,METAL)
 for k in range(29):
  f.band(ROOF+.571+k*.398,.167,.106,MID,.16,METAL)
 for k in range(n):
  u=(k+.5-n/2)*dx
  f.post(u,.266,(ROOF+H)/2,.181,.284,H-ROOF-.28,CLOUD,METAL)
  f.panel(u,.281,(ROOF+H)/2,.108,H-ROOF-.45,CLOUD,LED,bulb(WHITE,.553))
 f.band(H-.126,.487,.251,CLOUD,.432,METAL)
 f.panel(0,.44,H-.17,f.w,.147,FROST,LED,bulb(WHITE,.875))
def podium(f):
 n=round(f.w/1.611);dx=f.w/n
 for k in range(4):
  hi=SLABS[k+1];low=SLABS[k] if k else -3.
  for i in range(n):
   u=(i+.5-n/2)*dx
   f.panel(u,.019,(hi+low-.5)/2,dx-.038,hi-low-.51,0x30505d if k else 0x274355,GLASS,
           bulb(TEA,.106 if i%5 else .168))
   if i:f.post(u-dx/2,.129,(hi+low)/2,.091,.168,hi-low,0x797570,METAL)
  f.band(hi-.179,.363,.519,BROWN,.382,STONE)
  f.band(hi-.036,.391,.088,CLOUD,.397,METAL)
  f.band(hi-.408,.317,.064,0xe8d6b8,.391,LED,bulb(WHITE,.469))
 for i in range(n+1):
  if i%4 and i!=n:continue
  u=(i-n/2)*dx
  f.post(u,.354,5.5,.367,.395,16.74,BROWN,STONE)
  f.post(u,.39,11.76,.181,.36,24.82,CLOUD,METAL)
def threshold(f):
 z=max(f.foot(u,.61)for u in (-5.64,0,5.64))+.138
 # A short, horizontal plinth extends down to every side of the DEM.
 for i in range(8):
  v=1.115+.306*i
  h=z-.153*i
  f.box(0,v,h-.478,11.632,.331,.955,0x938d83,STONE)
  f.box(0,v,h-.042,11.686,.352,.084,0xb4ada5 if i%2 else 0xbcb9b0,STONE)
 f.box(0,.491,z-.878,11.906,1.002,1.745,0x908e88,STONE)
 flagstones(f,20.,9.2)
 # Glazed paired entrance doors and stone piers. Orientation is inferred.
 for i in range(10):
  u=(i-4.5)*1.129
  f.panel(u,.518,z+1.851,1.127,3.7,0x294552 if i in (0,9) else 0x3f5b65,GLASS,bulb(WHITE,.135))
  f.post(u-.551,.57,z+1.853,.078,.111,3.701,MID,METAL)
  f.strip(u,.599,z+.132,1.129,.108,.229,MID,METAL)
  f.panel(u,.58,z+1.41,1.129,.032,CLOUD,METAL)
  if 0<i<9:
   handle=u+.442*(1 if i%2 else -1)
   f.box(handle,.715,z+1.412,.042,.047,1.471,METAL_LIGHT,METAL)
   for h in (.76,2.06):f.box(handle,.636,z+h,.047,.138,.047,MID,METAL)
 f.box(0,.469,z+3.956,11.8,.446,.678,BROWN,STONE)
 f.print('东方希望天祥广场',0,.71,z+3.967,4.476,.389,FROST,bulb(WHITE,1.056),602,.017,'sans')
 canopy(f,z+4.76,17.697,5.324,2)
 for s in (-1,1):
  u=6.571*s
  f.box(u,.404,z+2.898,1.604,.882,8.663,0x776960,STONE)
  f.box(u,4.277,z+1.502,.743,.857,5.94,0x6c6259,STONE)
  for d in (.162,.366,1.42,2.47,3.52,4.4):
   f.box(u,4.277,z+d,.761,.875,.039,MID if d in (.162,4.4)else 0x473f36,METAL)
  f.box(u+.361*s,4.277,z+2.139,.066,.067,3.725,CLOUD,LED,bulb(WHITE,1.196))
  for t in range(7):f.strip(u,.853,z+.541+t,1.59,.092,.024,BROWN,STONE)
def build(doc):
 datum0=datum(TX,*DATA[TX]['centre'])
 for j,oid in enumerate(IDS):
  p=Tower(TX,[oid],datum0)
  assert abs(p.domain.length-191.55)<1.
  p.section('折角办公楼 · 外轮廓与屋顶')
  p.extrude(p.domain,-3.54,ROOF,0x213c4b,m=METAL)
  terrace(p,p.domain,ROOF+.01)
  skin=p.domain.difference(p.domain.buffer(-.265,join_style='mitre'))
  p.extrude(skin,ROOF,H,STRIPE,m=METAL)
  core=p.domain.buffer(-9.5,join_style='mitre')
  p.extrude(core,ROOF+.01,H-3.8,0x707f84,m=METAL)
  terrace(p,core,H-3.787)
  for a,b in outlines(core):
   f=Face(p,a,b)
   if f.w<1:continue
   for z in (ROOF+2.,ROOF+5.):
    f.panel(0,.032,z,f.w-.531,1.533,DARK,METAL)
    for i in range(9):f.strip(0,.136,z-.647+i*.164,f.w-.51,.147,.05,MID,METAL)
  for a,b in outlines(p.domain.buffer(-.285,join_style='mitre')):
   f=Face(p,b,a)
   if f.w<1:continue
   for i in range(round(f.w/2.92)):
    u=(i+.5)*f.w/round(f.w/2.92)-f.w/2
    f.post(u,.233,(ROOF+H)/2,.194,.284,H-ROOF-.216,MID,METAL)
   for z in (ROOF+1.,ROOF+5.,ROOF+9.,H-.25):f.band(z,.118,.164,MID,.143,METAL)
  for k in (-1,1):
   for t in (-1,0,1):vents(p,5.8*k,t*6.291,H-3.772,6.527,3.981,1.39)
  for i,(a,b) in enumerate(outlines(p.domain.simplify(.03))):
   f=Face(p,a,b)
   p.section('幕墙 · 高区挑高与楼冠'if f.w>26 else'相向折角 · 竖梃与玻璃')
   facade(f,i+5*j,24<f.w<26)
   p.section('低区 · 金属石材收边')
   podium(f)
  p.section('入口 · 雨篷与灯带（推测）')
  threshold(entrance_axis(p,j))
  pos=['西南','东北'][j]
  p.add(doc,'东方希望天祥广场 · '+pos+'塔',H,'施工方及高层建筑数据库均列双塔各 219 米、45 层。保留原有总高与折角轮廓。',
    '标准层 3.9 米。第 39 至 44 层各 6.35 米，末层 6.3 米。低区、设备层、楼冠和出入口按比例推算。',REFERENCES,
    floors=45,src='doc',floorPitches=PITCH,estimatedLevels=[1,2,3,4,15,31],roofDeck_m=round(ROOF,3))
if __name__=='__main__':build_extra(TX,build)
