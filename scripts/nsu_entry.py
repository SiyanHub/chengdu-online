"""College entrances and A11. Campus map, school photographs and OSM roads.
Retain modeled signage as editable geometric type, not bitmap facsimiles.
"""
from scholar import *
from nsu_meadow import campus_light
from gardengrade import path
from shapely import affinity
ARCH=0x86806F
STONE_PALE=0xC4C1AE
PAPER=0xEAE9DC
STEEL=0x374548
FOREST=0x566D38
def north(m):
 p=College('northgate')
 p.section('北正门 · 朱红门扇和铜钉',METAL)
 cy=260.8
 z=p.surface(-101.53,cy)+.372
 drape(p,sh.box(-114.44,252.91,-88.05,270.18),.244,0xB7BBAD,CLEAR,MARBLE)
 for i,cx in enumerate([-112.55,-105.12,-97.823,-90.42]):
  a=(1.5-i)*.137
  w,d,h=.623,4.108,9.209
  c=0xC81320
  g=affinity.rotate(sh.box(cx-w*.5,cy-d*.5,cx+w*.5,cy+d*.5),a,use_radians=True)
  p.stamp(g)
  p.block(cx,cy,z+h*.5-.218,w,d,h+.483,c,CLEAR,METAL,a)
  p.block(cx,cy,z+h+.045,w+.027,d+.029,.064,0x77202A,CLEAR,METAL,a)
  p.block(cx,cy,z+.094,w+.129,d+.1,.38,0x69282B,BLANK,METAL,a)
  for j in range(1,9):
   h0=j*1.019
   # thin shadow lines on the panel ends
   p.block(cx,cy,z+h0,w+.015,d+.01,.029,0x721C23,BLANK,METAL,a)
  for side in [-1,1]:
   for row in range(9):
    for col in range(7):
     x,y=axispt(cx,cy,a,side*(w/2+.012),(col-3)*.551)
     p.ellipsoid(x,y,z+.5124+row*1.016,.074,.082,.081,0x563D25,bulb(AMBER,.056),COPPER,N=6,K=3)
   # Round central knocker plate
   pt=lambda q,k:(*axispt(cx,cy,a,side*(w/2+q),1.6),z+k)
   p.pipe(pt(0,4.096),pt(.063,4.096),.247,0x594330,BLANK,COPPER,N=16)
   p.pipe(pt(.066,4.096),pt(.161,4.096),.096,0x95794A,CLEAR,COPPER,N=9)
   p.line([(*axispt(cx,cy,a,side*(w/2+.138),1.6+.137*cos(v)),z+3.928+.144*sin(v))for v in angles(16,True)],.024,0x655137,BLANK,COPPER)
  p.luminaire(cx,cy+2.63,z+.64,4.52,.863)
  p.luminaire(cx,cy-2.78,z+.64,4.52,.91)
 p.section('灰砖校名墙',BRICKGREY)
 x=-130.27;y=263.213
 z=p.surface(x,y)+.22
 p.stamp(sh.box(x-6.814,y-.617,x+6.814,y+.617))
 p.block(x,y,z+1.93,13.628,1.258,5.261,0x939784,BLANK,BRICKGREY)
 p.block(x,y,z+4.617,13.186,1.128,.114,0xB7A994,BLANK,26)
 letters(p,'成都东软学院',x,y+.629,z+2.783,10.348,1.26,0xEEE9DE,bulb(WHITE,.27),STONE,a=pi,thick=.136,style='serif',weight=830,spacing=.202)
 for q in [-4,-1.7,1.7,4]:
  p.block(x+q,y+1.04,z+.01,.351,.262,.19,0x343B3A,CLEAR,METAL)
  p.block(x+q,y+1.04,z+.119,.294,.233,.031,0xFFFFE3,bulb(WHITE,1.316),LED)
  p.luminaire(x+q,y+1.21,z+.51,4.97,.912)
 # Planting strip
 for i in range(62):
  dx=p.rng.uniform(-6.487,6.487)
  dy=p.rng.uniform(.71,1.63)
  p.ellipsoid(x+dx,y+dy,p.surface(x+dx,y+dy)+.194,.379,.274,.235,p.rng.choice([0x6A7432,0x738C49,0x9F452D]),BLANK,FOLIAGE,N=5,K=3)
 # Small pavilion to the east of the entrance.
 p.section('北入口外侧小亭',BRICKGREY)
 x=-76.7;y=261.43
 z=p.surface(x,y)+.216
 p.stamp(sh.box(x-3.31,y-3.38,x+3.31,y+3.38))
 p.block(x,y,z+1.58,6.62,6.76,4.17,ARCH,CLEAR,SHALE)
 for s in [Side(p,(x-3.31,y+3.38),(x-3.31,y-3.38),p.rng),Side(p,(x+3.31,y+3.38),(x-3.31,y+3.38),p.rng)]:
  s.slab(3.33,.094,z+1.862,5.304,.156,1.825,0x415055,CLEAR,METAL)
  s.front(3.33,.14,z+1.852,5.167,1.68,GLAZE,bulb(AMBER,.719),TRIPLE,True)
 p.block(x,y,z+3.681,8.12,8.181,.239,STEEL,CLEAR,METAL)
 p.block(x-2.63,y,z+4.018,.64,7.39,.805,ARCH,BLANK,SHALE)
 for x in [-121.47,-81.92]:
  for y in [253.54,272.13]:
   lightpost(p,x,y,p.surface(x,y)+.11,4.47)
   p.luminaire(x,y,p.surface(x,y)+4.47,11.6,.596)
 p.gdn.clear(-106,263.16,66.06,22.2)
 p.output(m,'成都东软学院 · 北正门',levels=0,kind='gate',anchor=(-101.3,261.0),remark='北门位置依园路配准。四扇红门、门钉和灰色校名墙依校方实景照片估建。文字采用思源宋体近似。')
def west(m):
 p=College('neusoft')
 p.section('西门校名与铺石转盘',STONE)
 x,y=-335.398,-203.901
 z=p.surface(x,y)
 q=sh.Point(x,y).buffer(8.674,quad_segs=21)
 p.stamp(q)
 drape(p,q,.153,0x818A8E,BLANK,MARBLE)
 coping(p,q,.159,.154,.167,0xB3B7B3,BLANK,BRICKGREY)
 pts=[(x-2.782+.671*sin(t*1.392)+.506*cos(t*.94),y+t)for t in np.linspace(-9,9,82)]
 lawn=q&sh.Polygon(pts+[(x+10,y+9),(x+10,y-9)])
 drape(p,lawn,.239,0x688139,BLANK,LAWN)
 coping(p,lawn,.197,.064,.091,0x8A8576)
 drape(p,q.buffer(.296)-q.buffer(.17),.137,0xD5D5C6,bulb(WHITE,.079),METAL)
 # Raise one continuous plinth just under the baseline. West-facing sign.
 z=p.base((x+.88,y-5.84,x+1.54,y+5.84),.208)
 p.block(x+1.2,y,z-.141,.638,11.17,.292,0x8F917B,BLANK,STONE)
 letters(p,'Neusoft',x+1.628,y,z+1.013,11.069,2.057,0xE0DED2,bulb(WHITE,.127),BRICKGREY,a=-pi/2,thick=.844,spacing=.006,weight=864)
 for v in [-5.945,-3.222,.024,3.239,5.694]:
  X=x-.933;Y=y+v
  H=p.surface(X,Y)+.315
  p.block(X,Y,H,.221,.369,.116,0x2F3838,CLEAR,METAL)
  p.block(X,Y,H+.074,.188,.332,.091,0xd8dac1,bulb(WHITE,1.71),LED)
  p.luminaire(X,Y,H+.09,3.62,.573)
 p.gdn.clear(x,y,25.81,25.81)
 p.output(m,'成都东软学院 · 西门 Neusoft',levels=0,kind='monument',anchor=(x,y),remark='西门转盘沿公开环路定位，校名字体以近似字形排布。')
def fitting(p,x,y,z,w,d,h,col):
 p.block((x+w)/2,(y+d)/2,(z+h)/2,w-x,d-y,h-z,col,BLANK,BRICKGREY)
 p.stamp(sh.box(x,y,w,d))
def library(m):
 p=College('a11')
 x,y=-261.07,196.375
 z=p.surface(x,206.58)+.356
 # South entrance with two taller, pale brick steps behind the three levels.
 p.section('华天图书馆 · 门厅与石灰砖',BRICKGREY)
 fitting(p,x-36.64,y+20,z-.981,x+36.64,y+54,z+15.98,STONE_PALE)
 fitting(p,x-16.17,y+8.28,z-.753,x+16.17,y+20.01,z+12.66,STONE_PALE)
 p.flat((x-36.64,y+20,x+36.64,y+54),z+15.98)
 for q in [-26.15,-10.73,4.812,21.41]:
  hvac(p,x+q,y+37.123,z+16.16,width=3.48,depth=5.776,h=1.29)
 for j in range(3):
  s=Side(p,(x+36.64,y+54),(x-36.64,y+54),p.rng)
  for k in range(17):
   w=k*4.109+3.79
   s.front(w,.031,z+3.21+j*4.146,2.683,2.91,GLAZE,glass_dye(p.rng)[1],TRIPLE,True)
   s.slab(w,.119,z+1.726+j*4.146,2.922,.144,.094,SLIVER,CLEAR,METAL)
 p.section('借阅区 · 红色外遮阳与分格窗',METAL)
 for sign in (-1,1):
  L,R=sorted([x+sign*16.123,x+sign*36.641])
  fitting(p,L,y,z-.826,R,y+20.116,z+12.828,STONE_PALE)
  p.flat((L,y,R,y+20.116),z+12.828)
  sides=[Side(p,(L,y),(R,y),p.rng)]
  ends=[(R,y+.073),(R,y+53.82)] if sign>0 else [(L,y+53.82),(L,y+.073)]
  sides.append(Side(p,*ends,p.rng))
  for i,s in enumerate(sides):
   bays=4 if not i else 10
   unit=(s.L-1.86)/bays
   for k in range(bays):
    a=.93+(k+.5)*unit;w=unit-.656
    for j,(low,ht) in enumerate([(1.031,2.598),(3.846,4.077),(8.212,3.17)]):
     h=z+low
     s.front(a,.019,h+ht/2,w+.156,ht+.187,0x243637,CLEAR,METAL)
     for l in range(3):
      d=a+w*(l-1)/3
      c=scaled(0x234650,p.rng.uniform(.751,1.18));light=glass_dye(p.rng)[1]
      s.front(d,.041,h+ht/2,w/3-.055,ht,c,light,GLASS)
      s.slab(d,.102,h+ht*(.327 if l==2 else .799),w/3+.013,.117,.084,0x465557,CLEAR,METAL)
      if l:s.slab(d-w/6,.103,h+ht*.5,.064,.125,ht+.067,STEEL,CLEAR,METAL)
      if p.rng.random()<.21:
       # Hinged outward sash.
       t=h+ht*(.327 if l==2 else .799)
       left=d-w/6+.061;right=d+w/6-.061
       p.q(s.pt(left,.352,t-.78),s.pt(right,.352,t-.78),s.pt(right,.09,t),s.pt(left,.09,t),0x395568,light,GLASS)
       s.slab(d,.359,t-.784,w/3-.104,.079,.069,STEEL,CLEAR,METAL,back=True)
    if i==0:
     s.awning(a,.034,z+3.953,w+.178,.685,0xBE1029)
     s.box(a,.711,z+3.619,w+.169,.102,.393,0xAC1327,CLEAR,METAL)
   if i:
    for j in range(6):s.front((j+.5)*unit+.91,.052,z+13.817,3.23,1.728,GLAZE,glass_dye(p.rng)[1],TRIPLE,True)
  xx=x+sign*13.899
  p.block(xx,y+6.18,z+6.128,4.612,8.422,13.921,0xAEA792,BLANK,BRICKGREY)
  p.block(xx,y+12.34,z+10.75,4.611,4.912,6.731,STONE_PALE,BLANK,BRICKGREY)
  p.block(x+sign*7.607,y+13.384,z+14.732,3.027,7.012,2.911,STONE_PALE,BLANK,BRICKGREY)
  p.block(x+sign*9.112,y+8.289,z+2.26,.995,.111,2.74,GLAZE,bulb(AMBER,.218),GLASS)
 p.section('折面雨棚与主入口',METAL)
 s=Side(p,(x-12,y+8.28),(x+12,y+8.28),p.rng)
 s.slab(12,.166,z+1.893,5.962,.21,3.897,0x192328,CLEAR,METAL)
 for u in range(6):
  s.front(12+(u-2.5)*.938,.183,z+1.594,.893,3.079,0x20464D,bulb(WHITE,.311),GLASS)
  s.front(12+(u-2.5)*.938,.194,z+3.575,.891,.536,0x29505A,bulb(WHITE,.229),GLASS)
  if u in [2,3]:s.box(12+(u-2.5)*.281,.248,z+1.304,.056,.112,.839,SLIVER,BLANK,METAL)
 s.box(12,.921,z-.167,6.19,1.883,.356,0xADAD9B,CLEAR,STONE)
 s.box(12,.762,z+.021,1.839,1.285,.019,0x9A4131,CLEAR,WEAVE)
 stepflight(p,x,y+5.554,p.surface(x,y+5.554)+.196,0,6.17,.932,z-p.surface(x,y+5.554)-.192,2,c=SLAB,ledge=False,rail=False)
 letters(p,'华天图书馆',x,y+8.185,z+4.62,4.764,.946,0x26211F,bulb(WHITE,.038),METAL,style='serif',weight=874,spacing=.136,thick=.089)
 letters(p,'A',x+13.598,y+1.934,z+9.13,.942,1.114,0x252621,CLEAR,METAL,thick=.08,weight=550)
 letters(p,'11',x+14.516,y+1.934,z+8.91,.946,.691,0x222122,CLEAR,METAL,thick=.08,weight=587)
 for a,b,u in [(-11.85,-6.19,8.86),(-6.19,6.19,11.731),(6.19,11.85,8.86)]:
  def at(v,h,d=0):return (x+v,y-.677+(h-6.36)*1.741,z+h+d)
  for off in [0,.211]:
   p.q(at(a,6.36,off),at(b,6.36,off),at(b,u,off),at(a,u,off),0x587377,BLANK,METAL)
  p.beam(at(a,6.36,.09),at(b,6.36,.09),.165,.264,0x435D6B,CLEAR,METAL)
  for v in np.linspace(a,b,round((b-a)/.529)):
   p.beam(at(v,6.36,.227),at(v,u,.227),.057,.043,0x809699,CLEAR,METAL)
  for end in [a,b]:
   p.q(at(end,6.36),at(end,6.36,.235),at(end,u,.235),at(end,u),0x4F6368,BLANK,METAL)
  if u<10:
   p.block(x+(a+b)/2,y+6.311,z+10.794,b-a,5.372,4.09,STONE_PALE,BLANK,BRICKGREY)
 for dx in [-7.744,-2.952,2.952,7.744]:
  p.block(x+dx,y+2.914,z+8.174,.386,.384,.118,0xEADDAB,bulb(WHITE,1.369),LED)
  p.luminaire(x+dx,y+3.9,z+6.5,11.14,.783)
 p.section('石板铺装、庭灯与树木',MARBLE)
 landing=sh.union_all([sh.Point(x,y-.97).buffer(12.031),sh.Point(x,y-4.65).buffer(9.56),sh.box(x-9.147,y-10,x+9.147,y+8.52)])
 drape(p,landing,.189,0xC3C3B5,CLEAR,MARBLE)
 coping(p,landing,.19,.151,.114,0x9C9C90,CLEAR,STONE)
 p.gdn.clear(x,198.74,92.14,29.76)
 for dx,dy in [(-26.73,-6.73),(-30.37,-1.33),(-22.41,-9.63),(15.63,-8.47),(21.34,-7.32),(27.86,-9.23),(-40.73,7.85),(41.21,7.667)]:
  p.gdn.tree(x+dx,y+dy,p.rng.uniform(9.74,17.81),p.rng.uniform(2.982,5.494),2 if dx<0 else 0)
 for dx,dy in [(-12,-4.69),(12,-4.69),(-10.53,-11.26),(10.53,-11.26)]:
  X,Y=x+dx,y+dy
  h=p.surface(X,Y)+.2
  p.pipe((X,Y,h-.05),(X,Y,h+2.812),.061,PAPER,CLEAR,METAL,N=6)
  for ax in (-.311,0,.311):
   p.pipe((X,Y,h+2.426),(X+ax,Y,h+2.991),.031,PAPER,CLEAR,METAL,N=6)
   p.ellipsoid(X+ax,Y,h+3.047,.113,.113,.165,0xEFF1D7,bulb(WHITE,1.476),LED,N=8,K=5)
  p.luminaire(X,Y,h+3.153,7.921,.74)
 p.output(m,'成都东软学院 · A11 华天图书馆',[6936,6934],4,'library',anchor=(x,221.22),remark='朝南窗墙依校方正面照片分为三层，后部体量按台阶状屋面与参考建筑面积估计为四层。未获全套楼层图。')
def run():
 m=GLB();north(m);west(m);library(m);publish(m,'nsuentry')
if __name__=='__main__':run()
