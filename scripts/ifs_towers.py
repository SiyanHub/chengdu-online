"""春熙路国际金融中心. The four mapped footprints stay independent.
CTBUH: office 1/2: 247m and 50F, hotel 3: 188m 48F, residential 4: 198m 46F.
The fine subdivisions and finish interpretation are not construction drawings.
"""
from sitework import *
from stock import stock
from conservation import revise,proof
NAMES=['一号塔 · 办公楼','二号塔 · 办公楼','三号塔 · 酒店','四号塔 · 住宅']
KEYS=['w653498824','w653498825','w653498823','w653498822']
MALL='w430060724';BASE=top(1460,-280);LOW=38.86;PLAZA=LOW+.342
VOLS=[(247.,50,'office'),(247.,50,'office'),(188.,48,'hotel'),(198.,46,'apartments')]
TINT=0x415D68;TRIM=0xA5B6B5;DOWEL=0x839A9F;SURROUND=0xBDCACA;DARK=0x33434A
BLEU=(.433,.713,1);SNOW=(.866,.932,1);ICE=(.53,.806,.928)
def register():
 items={MALL:proof('0_0','photo','成都 IFS · 商业裙楼',LOW,7,'原始高度为地图估值。由露台外立面、15 米熊猫、临街投影及商业层数估计七层平台，不含露台上部的采光盒与商铺。',anchor=[1460,-280],kind='retail',tags={'roof:shape':'flat'})}
 for j,(oid,(h,lev,use)) in enumerate(zip(KEYS,VOLS)):
  note='世界高层建筑与都市人居学会资料。'
  if j<2:note+='原 OSM 标签 248 米、48 层，采用 247 米、50 层的口径。'
  items[oid]=proof('0_0','doc','成都 IFS · '+NAMES[j],h,lev,note,kind=use,tags={'roof:shape':'flat'})
 revise(items)
def footprints():
 return {r[1]:r[0] for r in stock('0_0')[0] if r[1] in KEYS+[MALL,'w653498829']}
def block_axes(g):
 q=next(iter(sh.get_parts(g))).exterior.coords
 a=np.array(q[:-1]);d=np.roll(a,-1,axis=0)-a
 i=int(np.argmax(np.linalg.norm(d,axis=1)))
 angle=atan2(d[i,1],d[i,0])%pi
 if angle>pi/2:angle-=pi
 p=Place(*g.centroid.coords[0],angle,BASE)
 return p,into(g,p)
def datum(p,g,h):
 p.section('首层 · 透明大堂与雨棚',GLASS)
 p.extrude(g,-2.63,.247,0x918E88,m=MARBLE)
 for a,b in edge_loop(g):
  L=hypot(b[0]-a[0],b[1]-a[1]);ang=atan2(b[1]-a[1],b[0]-a[0])
  screen(p,a,b,.214,11.36,1,2.104,0x214251,0x8397A1,0x4E5F63,.409,.193,.237,4,step=3,edge=bulb(WHITE,.072),glow=.338)
  for x in np.linspace(3.431,L-3.431,max(3,round(L/8))):
   rect(p,*a,ang,x,-.21,6.125,.63,.847,11.961,0xB9BEBB,bulb(WHITE,.109),METAL)
  side_line(p,a,b,.226,.911,.446,SILVER,10.812,bulb(WHITE,.219),METAL)
  side_line(p,a,b,.815,.261,.095,0xF6DEAE,10.681,bulb(WHITE,1.254),LED)
  if L<30:continue
  w=min(18.123,L*.715)
  rect(p,*a,ang,L*.5,-2.091,8.863,w,4.056,.361,0x7D8B8D,bulb(WHITE,.167),METAL)
  for dx in np.linspace(-w/2+.123,w/2-.123,8):
   rect(p,*a,ang,L*.5+dx,-2.102,8.669,.087,3.984,.067,0xFFDEAB,bulb(WHITE,2.143),LED)
  for x in [-3.013,0,3.013]:
   rect(p,*a,ang,L*.5+x,-.216,2.936,2.648,.612,5.872,0x2C4549,bulb(WHITE,.114),GLASS)
   for side in [-1,1]:rect(p,*a,ang,L*.5+x+side*.219,-.585,2.234,.071,.119,1.581,SILVER,bulb(WHITE,.48),METAL)
def crown(p,g,h,num):
 p.section('屋面 · 内收机房、散热器与维修带',METAL)
 skin=5.29 if num<=2 else 3.44
 roof=h-skin
 p.extrude(g,roof-.511,roof,0x858C90,bulb(SNOW,.046),MARBLE)
 perimeter(p,g,roof+.203,.321,.531,0xB9BFBE,bulb(SNOW,.125))
 for j,(a,b) in enumerate(edge_loop(g)):
  L=hypot(b[0]-a[0],b[1]-a[1]);ang=atan2(b[1]-a[1],b[0]-a[0])
  blade(p,a,b,0,roof,h,0x405F6D,bulb(ICE,.054),GLASS)
  for k in np.linspace(.121,L-.121,round(L/1.397)+1):
   rect(p,*a,ang,k,.035,roof+skin/2,.121,.332,skin,TRIM,bulb(ICE,.103),METAL)
  for z in np.linspace(roof+.569,h-.432,5):blade(p,a,b,.064,z,z+.152,0x607B83,bulb(SNOW,.078),METAL)
  side_line(p,a,b,0,.937,.562,SURROUND,h-.281,bulb(SNOW,.502),METAL)
  side_line(p,a,b,.478,.179,.163,0xF1F4EF,h-.216,bulb(WHITE,1.66),LED)
  # Airport obstruction lamps are indicative only
  p.revolve(a[0],a[1],[(h-.236,.149),(h+.352,.147)],0xBF4136,(3.07,.047,.036),LED,N=9)
  if num<=2:
   railpath(p,[(*axis(*a,ang,k,1.943),roof) for k in np.linspace(0,L,4)],.061,.951,SILVER,2.11,bulb(WHITE,.052))
 if num<=2:
  p.block(0,0,roof+2.192,35.518,14.625,4.384,0xA6A8A1,bulb(WHITE,.064),METAL)
  p.block(-2.737,0,roof+4.47,30.433,14.934,.233,0xD7D5CB,bulb(WHITE,.083),MARBLE)
  for s in (-1,1):
   for k in range(9):hvac(p,(k-4)*5.941,s*13.714,roof,pi/2,width=3.28,depth=5.431,h=2.118,N=2)
   for k in range(9):
    p.block(0,s*7.38,roof+.46+.39*k,34.832,.205,.158,0x656E70,bulb(SNOW,.024),METAL)
   p.block(s*23.971,0,roof+1.377,6.423,12.18,2.743,0x717D7D,bulb(SNOW,.044),METAL)
   for y in [-4.123,.014,4.152]:hvac(p,s*23.971,y,roof+2.748,pi/2,3.46,5.816,1.141)
   pipepath(p,[(-28.343,s*10.412,roof+.41),(27.718,s*10.412,roof+.41),(27.76,s*7,roof+2.039)],.208,0xB9BBB3)
  for j in range(4):
   p.block(18.12-j*2.544,0,roof+4.698,1.946,6.613,.169,0x777D7C)
 else:
  span=g.bounds[2]-g.bounds[0];len0=span-19.42
  p.block(0,0,roof+1.452,len0,8.986,2.912,0xAAAFAA,bulb(COOLGREEN,.059),MARBLE)
  for i in np.linspace(-span/2+6.11,span/2-6.11,10):
   for j in (-1,1):hvac(p,i,j*7.44,roof,pi/2,2.447,3.583,1.241,N=1)
  for s in (-1,1):p.block(s*(span/2-6.12),0,roof+1.189,6.43,8.95,2.38,0xC6CBC2)
def office_skin(p,g,num):
 p.section('主塔 · 银框双层玻璃幕墙',GLASS)
 # Visible floor bands are not room counts. Split 50 above-ground levels
 # at the large entrance floor and the two mechanical bands.
 z0=11.238;z1=241.744
 for j,(a,b) in enumerate(edge_loop(g)):
  L=hypot(b[0]-a[0],b[1]-a[1]);theta=atan2(b[1]-a[1],b[0]-a[0]);long=L>52.
  C=0x405966 if long else 0x4C6974
  screen(p,a,b,z0,z1,49,1.531,C,0x657B86,0x364E59,.644,.101,.269,0,seed=1508+num*33+j,glow=.694,step=4,edge=bulb(ICE,.038),edgewidth=.079)
  # Dark perimeter frame with polished silver vertical reveals returning at corners.
  for x in [0,L]:
   side=1 if x==0 else -1
   shift=.421 if long else .209
   rect(p,*a,theta,x+side*shift,-.208,128.4,1.07,.374,237.196,DARK,bulb(BLEU,.046),GLASS)
   rect(p,*a,theta,x+side*1.336,-.337,128.4,1.211,.578,237.196,0xB6C4C3,bulb(ICE,.211),METAL)
   rect(p,*a,theta,x+side*1.66,-.642,128.4,.152,.058,236.781,0xC9E2DD,bulb(SNOW,.952),LED)
  for part in range((6 if long else 4)-1):
   x=L*(part+1)/(6 if long else 4)
   rect(p,*a,theta,x,-.226,126.39,.274,.414,230.631,0x94A9B0,bulb(ICE,.125),METAL)
   rect(p,*a,theta,x,-.462,126.39,.062,.067,230.553,0xC7DBDA,bulb(ICE,.169),METAL)
  for k in range(3,48,4):
   h=z0+(z1-z0)*k/49
   side_line(p,a,b,.219,.333,.223,0x394D55,h,bulb(ICE,.058))
   side_line(p,a,b,.286,.373,.093,0x99B2B8,h-.141,bulb(ICE,.108))
  for k in [5,18,39]:
   h=z0+(z1-z0)*k/49
   blade(p,a,b,.167,h,h+(2.996 if k>5 else 1.837),0x47545C,bulb(WHITE,.064),METAL)
   for v in np.arange(.234,2.99 if k>5 else 1.74,.228):
    blade(p,a,b,.24,h+v,h+v+.096,0x919F9F,bulb(WHITE,.113),METAL)
   side_line(p,a,b,.308,.614,.229,0xA3B3B4,h-.066,bulb(SNOW,.464))
  # Hanging frame below the first high-rise storeys.
  for x in [0,L-.734]:
   rect(p,*a,theta,x+.319,-.146,23.598,.641,.486,25.128,TRIM,bulb(ICE,.229),METAL)
  side_line(p,a,b,.321,.807,.832,0xBECAC6,37.179,bulb(SNOW,.353))
  side_line(p,a,b,.592,.342,.152,0xE1DACB,37.922,bulb(WHITE,.987),LED)
def hotel_skin(p,g,num):
 p.section('酒店 · 高窗与垂直框架',GLASS)
 for j,(a,b) in enumerate(edge_loop(g)):
  L=hypot(b[0]-a[0],b[1]-a[1]);ang=atan2(b[1]-a[1],b[0]-a[0])
  screen(p,a,b,11.128,184.622,46,1.644,0x314C5A,0x70848F,0x374A55,.544,.102,.309,0,seed=139+j,step=2,glow=.516,edge=bulb(ICE,.054))
  for u in np.linspace(0,L,(8 if L>35 else 4)):
   rect(p,*a,ang,u,-.218,97.904,.349,.433,173.701,0x91A2A8,bulb(ICE,.138),METAL)
  for dz in (30.993,60.287,95.89,144.726):
   side_line(p,a,b,.272,.433,1.947,0x68757B,dz,bulb(ICE,.135))
   side_line(p,a,b,.392,.32,.181,0xB2B8B6,dz+.954,bulb(WHITE,.433))
  for sign in [-1,1]:
   X=1.128 if sign==1 else L-1.128
   rect(p,*a,ang,X,-.398,99.246,.464,.512,176.595,SILVER,bulb(ICE,.253),METAL)
   rect(p,*a,ang,X,-.663,99.246,.112,.075,176.595,0xB0BFC1,bulb(SNOW,.554),LED)
def apartments(p,g,num):
 p.section('住宅 · 横向层板、阳台与竖向窗墙',GLASS)
 for j,(a,b) in enumerate(edge_loop(g)):
  L=hypot(b[0]-a[0],b[1]-a[1]);ang=atan2(b[1]-a[1],b[0]-a[0])
  screen(p,a,b,11.209,194.611,44,1.639,0x394F5F,0x9BAAAE,0xB7BFBD,.866,.134,.31,5,seed=9255+j,step=3,glow=.592,edge=bulb(WHITE,.096))
  for k,h in enumerate(np.linspace(11.209,194.61,45)[1:]):
   side_line(p,a,b,.311,.643,.311,0xDEDFD8,h-.037,bulb(WHITE,.231))
   if k in (13,29,41):
    side_line(p,a,b,.405,.871,.973,0xD7D6D0,h+.452,bulb(WHITE,.192))
   if L>40 and k>4 and k<41:
    for x in [8.798,L-8.798,L/2]:
     rect(p,*a,ang,x,-.539,h,6.798,.677,.288,0xBCBFBB,bulb(WHITE,.194),MARBLE)
     rect(p,*a,ang,x,-.825,h+.646,6.372,.091,.968,0x597D89,bulb(ICE,.059),GLASS)
     rect(p,*a,ang,x,-.889,h+1.146,6.521,.129,.094,0xF2F2E8,bulb(WHITE,.303),METAL)
     for off in (-3.2,0,3.2):rect(p,*a,ang,x+off,-.856,h+.718,.067,.071,1.133,0xD5DAD7,bulb(SNOW,.196),METAL)
  for x in ([0,3.212,L*.504,L-3.212,L] if L>40 else [0,2.957,L-2.957,L]):
   rect(p,*a,ang,x,-.308,102.922,.365,.804,183.829,0xD4D8D5,bulb(WHITE,.174),METAL)
def towers(m,shapes):
 for j,oid in enumerate(KEYS):
  p,g=block_axes(shapes[oid]);num=j+1
  H,F,kind=VOLS[j]
  datum(p,g,H)
  (office_skin if num<=2 else hotel_skin if num==3 else apartments)(p,g,num)
  crown(p,g,H,num)
  p.export(m,'成都 IFS · '+NAMES[j],oid=oid,use=kind,key='0_0',span=H,area=round(g.area,2),floors=F,source='doc',replaces=[oid],basis=f'CTBUH · {H:g} 米 · {F} 层',detailText='采用地上层数。'+('OSM 初始标注为 248 米、48 层。' if num<=2 else '')+'按地图轮廓、建成照片与项目资料复原。幕墙分格、夜灯和机房细部按外观推定。')
if __name__=='__main__':
 register()
 m=GLB();towers(m,footprints());publish(m,'ifstowers')
