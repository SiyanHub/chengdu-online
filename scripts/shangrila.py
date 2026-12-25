"""Shangri-La, a riverfront hotel, office tower, ballroom and podium.
Placement uses two mapped outlines and interpretation of photography of both
river faces. The hotel and office are deliberately separate, including at LOD1.
"""
from curtain import *
from conservation import revise,proof,component
from stock import stock
GOLD=0xF4D158;SANDSTONE=0xC8AF97
X0,Y0,rot=1887.75,-1592.80,-.285
BASE=top(X0,Y0)
GEO='w1356175211'
OFFICE='w1280186909'
TOWER='d:river-hotel'
BROWN=0x786355
def parent_shapes():
 return {r[1]:r[0] for r in stock('0_0')[0] if r[1] in [GEO,OFFICE,'c4200674']}
def hfloor():
 # Slightly splayed wings, recessed central glass division and chamfered stair bays.
 return sh.Polygon([(-35.782,-10.12),(-31.85,-10.27),(-31.74,-13.2),(-25.24,-14.138),(-5.136,-16.221),(-5.12,-15.817),(5.063,-15.811),(5.116,-16.242),(27.1,-14.066),(31.97,-13.099),(32.072,-10.119),(35.832,-10.107),(35.851,6.344),(32.224,6.633),(32.035,9.637),(19.446,10.03),(18.7,10.824),(6.818,10.42),(6.253,9.31),(-6.314,9.31),(-7.286,8.596),(-20.787,7.542),(-21.574,7.006),(-30.864,6.692),(-31.045,5.181),(-35.782,5.011)])
def records():
 p=Place(X0,Y0,rot,BASE)
 hotel=hfloor()
 record=parent_shapes()
 revise({
   GEO: proof('0_0','photo','成都香格里拉大酒店 · 裙楼',17.32,0,'源轮廓包含高层酒店、裙房及宴会厅，按临江外观解读拆分。此处是裙房估计檐高。',kind='commercial',anchor=[X0,Y0],tags={'roof:shape':'flat'}),
   OFFICE:proof('0_0','evidence','成都香格里拉中心 · 写字楼',144,0,'根据滨江路位置、朝向和照片推断该独立轮廓对应写字楼。高度参考 SKYDB，28 层办公空间与整座楼的 30 层口径有别。',kind='office',tags={'roof:shape':'flat'})
 })
 component('0_0',TOWER,GEO,p,hotel,'成都香格里拉大酒店 · 塔楼',155,17.32,'doc','hotel','塔顶高度 155 米，据高层建筑数据库。轮廓由酒店总体轮廓与沿河照片估计，分段起点为裙楼檐口。',36)
 print('hotel area and intersection',round(hotel.area),round(into(record[GEO],p).intersection(hotel).area))
def podium(m,record):
 p=Place(X0,Y0,rot,BASE);g=into(record[GEO],p)
 p.section('石材裙楼 · 大堂与临江立面',STONE)
 p.extrude(g,-2.14,16.964,SANDSTONE,bulb(AMBER,.193),STONE)
 p.extrude(g.buffer(.033,join_style='mitre'),16.94,17.316,0x957E68,bulb(AMBER,.082),STONE)
 p.extrude(g.buffer(-.21),17.326,17.326,0x83837A,bulb(WHITE,.012),STONE)
 for z,w,h,c,intensity in [(1.103,.287,1.719,0x756450,.221),(10.891,.427,.293,0xA48464,.279),(11.348,.633,.174,0xEED3AD,1.42),(16.665,.67,.431,0x9B8065,.278),(16.909,.686,.111,0xF5D28A,1.252),(17.78,.242,.923,0xB49C87,.115)]:
  perimeter(p,g,z,w,h,c,bulb(AMBER,intensity))
 for i,(a,b) in enumerate(edge_loop(g)):
  x,y=a;dx=b[0]-x;dy=b[1]-y
  length=hypot(dx,dy);dx/=length;dy/=length;ang=atan2(dy,dx)
  n=max(1,round(length/10.97))
  for j in range(n):
   w=length/n
   q=x+dx*w*(j+.5);r=y+dy*w*(j+.5)
   if w<3.721:continue
   for z,t,bw in [(5.849,7.656,w-1.328),(13.984,2.639,w-1.922)]:
    rect(p,q,r,ang,0,-.056,z,bw+.413,.225,t+.384,0x726451,bulb(AMBER,.264),METAL)
    rect(p,q,r,ang,0,-.196,z,bw,.119,t,0x46616A,bulb(AMBER,.207+.129*sin(j*31.+i)),GLASS)
    for u in np.linspace(-bw/2,bw/2,max(3,round(bw/2)+1)):
     rect(p,q,r,ang,u,-.325,z,.178,.24,t+.423,BROWN,bulb(AMBER,.113),METAL)
    for v in [t/2,-t/2]+([.991] if t>4 else []):
     rect(p,q,r,ang,0,-.259,z+v,bw+.629,.287,.133,0xAE957B,bulb(AMBER,.327),METAL)
   rect(p,q,r,ang,w*.5,-.36,8.823,.795,.788,15.881,SANDSTONE,bulb(AMBER,.294),STONE)
 p.section('宴会厅 · 机房与采光窗',METAL)
 axis0=.879;cx,cy=40.136,63.153
 rect(p,cx,cy,axis0,0,0,19.886,64.778,51.87,5.14,0xB09981,bulb(AMBER,.13),STONE)
 rect(p,cx,cy,axis0,0,0,22.461,65.006,52.253,.417,0x938A7C,bulb(AMBER,.056),METAL)
 rect(p,cx,cy,axis0,-.04,-2.11,23.74,41.995,34.01,2.567,0x8E908A,bulb(WHITE,.012),METAL)
 for s in [-1,1]:
  for u in np.linspace(-19,19,9):
   q,r=axis(cx,cy,axis0,u,s*21)
   hvac(p,q,r,22.63,axis0)
  for v in np.linspace(-11.5,11.5,4):
   rect(p,cx,cy,axis0,0,v,25.291,40.134,2.849,.639,0x67787B,bulb(WHITE,.18),GLASS)
   for u in np.linspace(-20,20,21):rect(p,cx,cy,axis0,u,v,25.63,.113,2.982,.09,SILVER)
 # Covered entrance on the drive between the hotel and the office building.
 p.section('车道雨棚与灯带',METAL)
 for i in range(5):
  x=53.23+5.152*i
  p.block(x,6.574,8.469,5.157,14.784,.219,0x668A91,bulb(WHITE,.17),GLASS)
  for u in (-1,1):
   p.block(x,6.574+u*7.438,8.373,5.288,.441,.513,0x746654,bulb(AMBER,.494),METAL)
   p.block(x,6.574+u*7.461,8.115,5.211,.278,.041,0xFFDE90,bulb(AMBER,2.412),LED)
   if i%2==0:p.revolve(x,6.574+u*6.84,[(-1.67,.519),(1.394,.405),(8.154,.267)],0xBFA890,bulb(AMBER,.231),STONE)
  p.block(x,6.574,8.626,.141,14.7,.191,0xBFBFB6)
 p.export(m,'成都香格里拉大酒店 · 裙楼与宴会厅',oid=GEO,use='commercial',area=round(g.area,1),key='0_0',source='photo',basis='沿江实景照片推算',detailText='此处为复合裙房。临江檐高约 17.3 米，后部屋顶及设备较高。可单独点选酒店塔楼。',replaces=[GEO,'c4200674'])
def hotel(m):
 p=Place(X0,Y0,rot,BASE);g=hfloor()
 p.section('酒店客房层 · 蓝灰玻璃与铝线脚',GLASS)
 for j,(a,b) in enumerate(edge_loop(g)):
  L=hypot(b[0]-a[0],b[1]-a[1])
  mid=(a[0]+b[0])/2
  core=abs(mid)<5.08
  glazing=0x508098 if core else 0x49788C if mid<0 else 0x497589
  screen(p,a,b,17.318,140.671,32,1.792,glazing,0x85989B if core else 0x9CAEB0,0x6A8893,.367 if core else .645,.065 if core else .107,.139 if core else .274,0 if core else 2,edge=(.021,.043,.069),seed=1212+j,glow=.671,solid=core or L<3.2,step=2,edgewidth=.193)
  if L>8 and not core:
   stripes=round(L/4.026)
   for i in range(stripes):
    u=(i+.5)/stripes
    x=(1-u)*a[0]+u*b[0];y=(1-u)*a[1]+u*b[1]
    v=(b[1]-a[1])/L;t=(a[0]-b[0])/L
    for h in np.linspace(17.502,136.906,32):
     p.block(x+.243*v,y+.243*t,h+.72,.637,.168,1.427,0xAFC0C1,(.046,.052,.068),METAL,atan2(v,-t))
 p.section('退台机房与切角玻璃冠',GLASS)
 p.extrude(g,140.272,140.72,0x536975,(.02,.052,.072),METAL)
 for side in [-1,1]:
  x=32.093*side
  p.block(x,0,141.144,5.706,15.247,1.1,0x7D9194,(.041,.085,.124))
  p.block(x,0,141.705,5.963,15.507,.21,0xBDD6DD,(.291,.373,.462),LED)
 p.block(0,-1.232,147.029,44.75,20.331,12.902,0x5B6D72,(.047,.097,.12))
 for side in [-1,1]:
  for face in [-1,1]:
   sy=-15.928 if face<0 else 9.017
   corners=[(4.677*side,sy,140.65),(31.916*side,sy+1.431*(1 if face<0 else -1),140.65),(21.92*side,sy+1.02*(1 if face<0 else -1),155),(4.677*side,sy,155)]
   def point(u,v):
    s,t,r,q=np.array(corners);return (1-v)*((1-u)*s+t*u)+v*((1-u)*q+u*r)
   p.q(*corners,0x62909D,(.021,.071,.085),GLASS)
   for v in np.linspace(0,1,7):p.beam(point(0,v),point(1,v),.169,.129,0x9BB6BD,(.056,.093,.117),METAL)
   for u in np.linspace(0,1,13):p.beam(point(u,0),point(u,1),.096,.104,0x8B9FA2,(.047,.063,.098),METAL)
   faceX=side*14.426
   # Plain text based on name, no embedded logo image.
   if (face==-1 and side==1) or (face==1 and side==-1):
    pa=pi if face==1 else 0
    p.section('酒店楼顶 · 标识字',METAL)
    letters(p,'Shangri-La',faceX,sy+face*.356,146.896,14.811,2.604,0xF5CD4A,(3.31,1.99,.141),LED,pa,thick=.211,style='serif',weight=800)
    letters(p,'S',faceX,sy+face*.352,151.629,2.95,2.943,0xFFF19A,(3.99,2.048,.154),LED,pa,thick=.283,style='serif',weight=720)
    hoop=ring(0,0,2.105,1.872,44)
    p.extrude(hoop,0,.112,GOLD,(3.569,2.014,.153),LED,fn=lambda a,b,h:(faceX+a,sy+face*(h+.282),151.544+b))
  sx=side*31.916
  p.q((sx,-14.497,140.632),(sx,7.586,140.632),(side*21.92,7.997,155),(side*21.92,-14.908,155),0x678793,(.076,.114,.115),GLASS)
  for y in np.linspace(-14.522,7.644,14):
   p.beam((sx,y,140.658),(side*21.91,y,155),.156,.136,0x95A9AC,(.146,.176,.188),METAL)
 p.section('顶部风道',METAL)
 for j in range(7):hvac(p,-17.732+5.723*j,-1.542,153.43,pi*.5,2.663,4.333,1.346)
 for y in (-15.932,9.093):p.block(0,y,147.542,9.428,.705,13.781,0x548698,(.041,.087,.099),GLASS)
 p.export(m,'成都香格里拉大酒店 · 塔楼',oid=TOWER,use='hotel',span=155,area=round(g.area,2),key='0_0',floors=36,source='doc',basis='Skyscraper Center · 155 米',detailText='36 层。按建筑师与酒店公开照片解释折面、楼顶与临江角度。塔楼平面从综合体轮廓推断，基准取室外地坪。',replaces=[TOWER])
def office(m,record):
 g0=record[OFFICE];cx,cy=g0.centroid.coords[0]
 p=Place(cx,cy,-.929);g=into(g0,p)
 p.section('东侧写字楼 · 竖直石材竖梃',METAL)
 g=sh.box(-20.671,-15.345,20.671,15.345)
 p.extrude(g,-1.881,6.812,0x525E62,bulb(AMBER,.072),STONE)
 for j,(a,b) in enumerate(edge_loop(g)):
  w=hypot(a[0]-b[0],a[1]-b[1])
  o=atan2(b[1]-a[1],b[0]-a[0])
  mid=axis(*a,o,w/2,0)
  screen(p,a,b,6.803,128.921,29,2.014,0x425967,0xA3B0B5,0xBCC1BA,.988,.23,.246,0,edge=(.053,.085,.097),seed=613+j,glow=.59,step=3,edgewidth=.196)
  if w>35:
   for sign in (-1,1):
    rect(p,*mid,o,sign*16.76,-.183,67.553,7.614,.578,123.116,0x39586A,(.01,.044,.061),GLASS)
    for h in np.linspace(6.766,128.76,30):
     rect(p,*mid,o,sign*16.79,-.516,h,7.779,.154,.709,0xBCC5BC,(.09,.108,.102),METAL)
   for x in np.linspace(-12.886,12.886,12):rect(p,*mid,o,x,-.296,66.75,.327,.419,125.217,0xC5CEC6,(.093,.144,.166),METAL)
  for q in np.linspace(-w/2,w/2,7):rect(p,*mid,o,q,-.275,3.84,.728,.772,7.672,0xD3C7AF,bulb(WHITE,.189),STONE)
  rect(p,*mid,o,0,-.492,6.186,w,.945,.175,0xF8D79E,bulb(AMBER,1.601),LED)
 p.section('写字楼 · 设备层与百叶',METAL)
 p.block(0,0,135.82,32.194,26.093,14.36,0xABB0AB,bulb(WHITE,.05),METAL)
 for s in [-1,1]:
  p.block(0,s*13.131,135.05,28.22,.319,7.21,0x454B49,bulb(WHITE,.113),METAL)
  for x in np.linspace(-14.099,14.099,31):p.block(x,s*13.423,135.274,.178,.512,7.29,0xBFC4B8,bulb(WHITE,.201),METAL)
  for x in [-18.91,18.91]:p.block(x,s*9.81,131.51,2.464,9.501,5.855,0xB8BCB6,bulb(WHITE,.078))
 p.block(0,0,143.5,32.335,26.251,1,0xC7CBBC,bulb(WHITE,.113))
 for j in range(6):hvac(p,-12.716+5.12*j,0,144,width=3.59,depth=7.136,h=1.222)
 p.export(m,'香格里拉中心 · 写字楼',oid=OFFICE,use='office',span=144,area=round(g0.area,2),source='evidence',key='0_0',basis='SKYDB · 144 米参考值',detailText='以方位、临江轮廓和实景判读独立楼块。业主介绍为 28 层办公空间，开业报道为 30 层。本模型楼顶附件另计。',replaces=[OFFICE,'c489765'])
if __name__=='__main__':
 records()
 m=GLB()
 g=parent_shapes()
 podium(m,g);hotel(m);office(m,g);publish(m,'riverhotel')
