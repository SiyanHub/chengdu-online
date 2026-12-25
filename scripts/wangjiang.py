"""四川大学望江校区体育馆. Detailed *interpretation* of the mapped roof outline.
Front and back high leaves, two low sweeping leaves, transverse lantern and
four glazed pyramids. Elevations from CBMF + visual proportions. Stands, stairs,
piers, granite bands, plantings and floodlight positions are illustrative.
References: https://xcb.scu.edu.cn/info/1018/1435.htm
https://3gs.huashi.sc.cn/info/1411/11959.htm
https://fx.xwapp.moe.gov.cn/article/202307/64c0d2e9d0d9a43a2885353b.html
https://www.sohu.com/a/706389158_117882
"""
from arbor import *
from stock import stock
from conservation import revise
from glb import GLB
from math import acos,asin
ANGLE=-.395994
PEARL=0xDEDFDB;GREY=0xB9BFBE;SEAM=0x888E91;SILL=0x75858C
STONEW=0xBDC1C5;IRON=0x59676F;CLOUD=0xCFD3D6;GLAZE=0x337087;SHADE=0x263D49
PANE=0x23607A
def outline(g):
 return list(sh.orient_polygons(g).exterior.coords)
def zhigh(x,y):
 a=abs(x/48.08);b=abs(y/23.35)
 return 23.74-2.97*a*a-(5.24-2.1*a*a)*b*b-.43*b**4
def xend(y):
 t=abs(y/23.35)
 return 48.08-31.7*(.415*t+.585*t*t)
def yend(x):
 t=abs(x/16.38)
 return 51.1-27.75*(.396*t+.604*t*t)
def zlow(x,y):
 t=(abs(y)-23.35)/27.75
 return zhigh(x,23.35)-t*8.27-5.36*t*t-.67*abs(x/16.38)**2*t
def over(p):
 p.section('01  四叶曲面网壳 · 金属外覆',METAL)
 # Non-degenerate quadrilateral rows, material joints, silver rolled rims.
 def cover(surface,A,B,reverse,outeredges):
  nd,md=len(A),len(B);pts=[[surface(t,v) for v in B]for t in A]
  z1=np.array(pts)
  if reverse:z1=z1[:,::-1].copy()
  p.loft(z1,PEARL,bulb(WHITE,.097),METAL,True)
  p.loft(z1[:,::-1]-[0,0,1.26],0x959CA0,bulb(AMBER,.109),METAL,True)
  raw=np.array(pts)
  for edge in outeredges:
   path=(raw[:,0],raw[:,-1],raw[0],raw[-1])[edge]
   p.loft([path,path-[0,0,1.26]],0xA2ACB4,BLANK,METAL,True)
   p.loft([path-[0,0,.072],path-[0,0,.199]],0x485058,BLANK,METAL,True)
   p.line(path-[0,0,.602],.409,0xd5d6d0,bulb(WHITE,.149),METAL,N=10)
   p.line(path-[0,0,1.095],.051,0xe9dfbf,bulb(WHITE,1.49),LED,N=5)
   p.line(path-[0,0,1.266],.105,SILL,BLANK,METAL,N=6)
  # Riveted standing seams run the length of each petal. Thin strips
  # are biased above the smooth shell. The spacing is estimated.
  for lane in (raw,raw.transpose(1,0,2)):
   for j,path in enumerate(lane[1:-1],1):
    a=(lane[j+1]-lane[j-1])[:,:2]
    b=a/np.maximum(.001,np.linalg.norm(a,axis=1)[:,None])
    w=.026 if j%5==0 else .014
    u=np.c_[b*w,np.zeros(len(a))]
    p.loft([path-u+[0,0,.031],path+u+[0,0,.031]],0xaaadae if j%5 else SEAM,BLANK,METAL,True)
 def main(y,u):
  x=xend(y)*u
  return (x,y,zhigh(x,y))
 cover(main,np.linspace(-23.35,23.35,35),np.linspace(-1,1,49),False,[0,1])
 for sign in (-1,1):
  def side(x,v):
   y=(23.35+v*(yend(x)-23.35))*sign
   return x,y,zlow(x,y)
  cover(side,np.linspace(-16.379,16.379,27),np.linspace(0,1,21),sign>0,[1])
  for u in (-1,1):
   tr=np.array([side(x*u,1) for x in np.linspace(3,15,14)])
   p.line(tr-[0,0,1.367],.086,GREY,bulb(BLUE,.213),METAL,N=6)
 p.section('02  拱形高侧窗与横肋',GLASS)
 for side in (-1,1):
  def section(t,y):
   return (y,13.05*t,25.64-2.94*t*t)
  high=[section(t,side*5.66) for t in np.linspace(-1,1,25)]
  low=[(x,y,zhigh(x,y)-.91)for x,y,z in high]
  p.loft([low,high],0x57798d,bulb(BLUE,.24),GLASS,True)
  for j in np.linspace(.09,.91,6):
   group=[(x*1.018,y,z*j+u[2]*(1-j))for (x,y,z),u in zip(high,low)]
   p.line(group,.047,SILVER,BLANK,METAL,N=5)
  p.line(high,.096,SILVER,bulb(WHITE,.57),METAL,N=6)
 p.loft([[section(t,y) for t in np.linspace(-1,1,29)]for y in (-5.65,5.65)],0xbccfd1,bulb(WHITE,.319),GLASS,True)
 for t in np.linspace(-1,1,9):
  x=13.05*t
  p.line([(-6.35,x,zhigh(6.35,x)),section(t,-5.69),section(t,5.69),(6.35,x,zhigh(6.35,x))],.161,0xf1eee5,bulb(WHITE,.142),METAL,N=6)
def tower(p,x,y):
 p.section('03  铝板角塔与蓝玻璃锥顶',MARBLE)
 z=21.08;w=5.44
 p.block(x,y,z*.5,w,w,z,STONEW,bulb(BLUE,.071),METAL)
 for i in (-1,1):
  for t in np.linspace(-w/2,w/2,5):
   p.block(x+t,y+i*w/2,z/2,.039,.036,z,SEAM,BLANK,METAL)
   p.block(x+i*w/2,y+t,z/2,.036,.039,z,SEAM,BLANK,METAL)
 for h in np.linspace(3.2,z-.59,9):
  p.block(x,y,h,w+.038,w+.038,.04,SEAM,BLANK,METAL)
 p.block(x,y,z,w+.23,w+.23,.244,IRON,BLANK,METAL)
 p.block(x,y,z+.196,w+.36,w+.36,.147,SILVER,bulb(WHITE,.821),LED)
 for ang in angles(4):
  v=np.array([cos(ang),sin(ang)])
  u=np.array([-v[1],v[0]])
  def at(j,d,h):return (x+v[0]*d+u[0]*j,y+v[1]*d+u[1]*j,h)
  def pane(q,h,r):return at(q,r,h)
  if (x*v[0]+y*v[1])>0:
   for side in (-1,1):
    p.block(*at(side*1.17,w/2+.049,15.57),.09,.126,2.81,SILVER,BLANK,METAL,ang)
   p.block(*at(0,w/2+.023,15.57),.081,2.32,2.75,PANE,bulb(BLUE,.375),GLASS,ang)
   for side in (-1,1):
    p.block(*at(0,w/2+.052,15.57+side*1.39),.08,2.44,.087,SILVER,BLANK,METAL,ang)
   # Glazed opening on the stair landing.
   p.block(*at(0,w/2+.031,5.963),.153,2.81,3.56,SHADE,bulb(AMBER,.144),GLASS,ang)
   p.block(*at(0,w/2+.41,7.77),.91,2.999,.09,GREY,bulb(WHITE,.416),METAL,ang)
  apex=at(0,0,z+3.729)
  p.tri(at(-2.32,2.32,z+.334),at(2.32,2.32,z+.334),apex,0x398296,bulb(BLUE,.305),GLASS)
  for t in (-2.32,-1.16,0,1.16):
   p.pipe(at(t,2.32,z+.354),apex,.040,0x4d717b,bulb(BLUE,.291),METAL,N=4,caps=False)
   p.block(*at(t,2.515,z+.511),.174,.123,.45,IRON,BLANK,METAL,ang)
  p.pipe(at(-1.165,1.165,z+2.054),at(1.165,1.165,z+2.054),.055,SILL,BLANK,METAL,N=5)
 p.pipe((x,y,z+3.5),(x,y,z+5.62),.072,IRON,BLANK,METAL,N=6,r2=.023)
 p.ellipsoid(x,y,z+3.82,.162,.162,.167,BRASS,bulb(AMBER,.567),COPPER,N=6,K=4)

def hall(p):
 p.section('04  主馆外墙 · 斜撑入口与高窗',METAL)
 plan=[(-32.82,-10.25),(-29.2,-15.32),(-15.46,-21.41),(-11.68,-30.37),(-8.32,-37),(8.32,-37),(12.25,-28.33),(15.55,-21.41),(29.2,-15.32),(32.82,-10.25)]
 base=sh.Polygon(plan+[(x,-y) for x,y in plan[::-1]])
 p.extrude(base,-1.113,4.325,0x667275,BLANK,STONE)
 for a,b in edge_loop(base):
  screen(p,a,b,.29,3.98,1,1.72,0x487182,0x949DA2,0x7A8482,.51,fin=.08,night=.4,glow=.4)
 p.extrude(sh.box(-15.78,-22.1,15.78,22.1),3.52,15.861,SILL,BLANK,METAL)
 for side in (-1,1):
  # Main facades are mirror images for lack of a full elevation on the field side.
  def trans(x,y,h):return (side*x,y,h)
  def row(d,z):return [trans(x+d,y,z)for x,y in [(17,-21.56),(29.93,-16.26),(34.29,-12.48),(34.29,12.48),(29.93,16.26),(17,21.56)]]
  def wallskin(d,z,d2,z2,c,lit=BLANK,m=METAL):
   p.loft([row(d,z),row(d2,z2)],c,lit,m)
  wallskin(-1.98,4.3,0,11.19,CLOUD)
  wallskin(0,11.19,2.44,13.91,STONEW,bulb(WHITE,.04))
  wallskin(2.44,13.91,2.72,15.9,0x276782,bulb(BLUE,.275),GLASS)
  wallskin(2.72,15.9,2.12,16.88,SHADE)
  wallskin(2.12,16.88,.79,17.432,SILL)
  front_low=[trans(32.44,u,4.197)for u in (-9,9)]
  front_high=[trans(34.341,u,11.25)for u in (-9,9)]
  p.loft([front_low,front_high],0x325568,bulb(BLUE,.206),GLASS)
  def slope(z):return 32.47+(z-4.21)*.2695
  for y in np.linspace(-9,9,19):
   p.beam(trans(slope(4.21),y,4.21),trans(slope(11.25),y,11.25),.054,.12,SILL,bulb(WHITE,.047),METAL)
  for z in (4.39,6.78,7.27,9.06,11.156):
   p.block(*trans(slope(z),0,z),.17,18,.106,IRON,BLANK,METAL)
  for y in (-9.41,-3.14,3.14,9.41):
   p.beam(trans(32.88,y,4.11),trans(34.95,y,11.72),.747,.729,PEARL,bulb(WHITE,.082),METAL)
   p.block(*trans(32.99,y,4.313),.98,1.13,.318,STONEW,BLANK,STONE)
   p.luminaire(*trans(34.64,y,4.75),4.76,.62,0)
  for y in (-6.29,0,6.29):
   for j in range(4):
    p.block(*trans(33.17,y+(j-1.5)*1.215,5.571),.105,1.155,2.55,0x587882,bulb(WHITE,.25),GLASS)
   p.block(*trans(33.27,y,6.9),.27,5.245,.23,STONEW,bulb(AMBER,.206),METAL)
  for z in [8.1,10.2,12.52,13.87]:p.strip(row((z-4.29)*.282-1.936 if z<11 else (z-11.13)*.89+.066,z),.043,.029,SEAM,BLANK,METAL)
  for a,b in zip(row(0,0),row(0,0)[1:]):
   for t in np.linspace(0,1,round(hypot(b[0]-a[0],b[1]-a[1])/1.42)+1)[:-1]:
    u=np.array(a)+(np.array(b)-np.array(a))*t
    p.beam(u+[-side*1.91,0,4.41],u+[side*.046,0,11.2],.029,.034,SEAM)
    p.beam(u+[side*2.47,0,13.91],u+[side*2.767,0,16.96],.044,.051,SILL)
  for h in (15.996,16.31,16.64,16.974,17.26):
   p.strip(row(2.951,h),.375,.102,PEARL,bulb(WHITE,.153 if h<17 else .62),METAL)
  for y in np.linspace(-10,10,12):
   p.block(*trans(37.03,y,16.514),.142,.11,1.725,IRON)
  # Dark inner vault and radial steel ties below the broad high petal.
  fringe=[trans(xend(y),y,zhigh(xend(y),y)-1.243)for y in np.linspace(-23.33,23.33,27)]
  for x,y,z in fringe[1::2]:
   p.pipe((x,y,z),(side*min(abs(x)-.18,36.24),y*.869,16.52),.106,IRON,BLANK,METAL,N=6)
  p.loft([row(2.083,16.813),[trans(x,u,zhigh(x,u)-1.164)for x,u in [(17,-20.05),(29.53,-15.34),(36.73,-12.06),(36.73,12.06),(29.53,15.34),(17,20.05)]]],0x33434B)
  # Two annexes under the low leaves.
  for x in (-10.94,10.94):
   screen(p,(x,side*21.83),(x,side*33.61),4.19,11.71,2,1.47,GLAZE,0xa4b1b4,0x798586,.87)
   p.block(x*.916,side*27.1,8.02,1.98,12.64,7.91,STONEW,BLANK,METAL)
  for label,t in enumerate(np.linspace(-10.48,10.48,7)):
   z=zlow(t,33.678)-1.45
   p.pipe((t,side*33.68,3.91),(t,side*33.68,z),.239,GREY,BLANK,METAL,N=8)
   if label<6:
    p.q((t,side*33.36,3.913),(t+3.49,side*33.36,3.913),(t+3.49,side*33.36,z),(t,side*33.36,z),SHADE,bulb(BLUE,.082),GLASS)
  for x in (-5.2,5.2):
   p.pipe((x,side*42.9,0),(x,side*42.9,zlow(x,42.9)-1.37),.38,GREY,BLANK,METAL,N=8)
   p.beam((x,side*42.9,4.36),(0,side*49,3.8),.51,.424,CLOUD)
  p.block(0,side*48.82,1.871,1.598,2.064,4.612,IRON)
 p.section('05  外廊 · 分流阶梯与栏板',MARBLE)
 slab=affinity.scale(disk(0,0,43.55,128),xfact=1,yfact=1.008)
 slab=slab.union(sh.union_all([sh.box(-40.37,y-4.61,-29.36,y+4.61) for y in (18.96,-18.96)]))
 p.extrude(slab,3.669,4.24,0xC8C8BF,bulb(WHITE,.07),MARBLE)
 perimeter(p,slab,3.618,.286,.212,0x9b9e9d,bulb(AMBER,.12),METAL)
 for angle in angles(25):
  x,y=40.25*cos(angle),40.25*sin(angle)
  if x<-35 and abs(y)>14:continue
  p.pipe((x,y,-.89),(x,y,3.77),.337,GREY,BLANK,METAL,N=9)
  p.block(x,y,3.339,1.181,1.384,.673,STONEW,BLANK,METAL,angle)
 for i in (-1,1):
  for j in (-1,1):
   xs=-49.52 if i<0 else 46.564
   ys=j*(18.96 if i<0 else 27.67)
   L=9.23;w=8.997 if i<0 else 3.56
   if i>0:
    xs=41.942;L=9.495
    p.block(32.54,ys,3.894,3.766,4.23,.69,0xc6c4be,BLANK,MARBLE)
   else:p.block(-40.152,ys,3.921,.914,9.47,.63,0xc6c4be,BLANK,MARBLE)
   foot=p.surface(xs,ys)+.072
   stepflight(p,xs,ys,foot,i*pi*.5,w,L,4.235-foot,26,c=0xC1C2C1,glow=.251)
   p.luminaire(xs,ys,foot+.381,4.57,.24)
  for j in (-1,1):
   ang=pi/2*i+j*.707
   path=[(43.48*cos(t),43.847*sin(t),4.24)for t in np.linspace(ang-.245,ang+.245,13)]
   railpath(p,path,.052,1.04,0x8f999b,1.88,bulb(WHITE,.113),True)
 path=[(-43.5*cos(t),43.87*sin(t),4.24)for t in np.linspace(-.332,.332,17)]
 railpath(p,path,.071,.99,0x7e888e,1.86,bulb(WHITE,.166),True)

def tribune(p):
 p.section('06  东看台 · 退台与上层顶棚',STONE)
 # Facing the track. The cyan wing canopies are visible in the Games photograph.
 left,right=-65,62
 p.block(35.43,-1.5,2.733,18.95,124,7.04,0xBABEBA,BLANK,STONE)
 for y in (left+.35,right-.35):
  p.block(36,y,2.524,19.82,1.183,7.28,CLOUD,BLANK,METAL)
 for n in range(14):
  x=57.86-n*.89
  z=.818+n*.427
  p.block(x,-1.5,z*.5-.71,.891,127,z+1.42,0xB6B3AC,BLANK,STONE)
  p.block(x+.423,-1.5,z-.029,.067,126.963,.086,0xe9e4dc,bulb(AMBER,.064),STONE)
  positions=np.linspace(-63.64,60.64,224)
  for i,y in enumerate(positions):
   if i%28 in (0,1,26,27) or abs(y+1.5)<4.48 and n>4:continue
   c=0x559DAD if n%5==0 else 0x347292 if (i//28)%2 else 0x2D86A1
   p.block(x-.075,y,z+.224,.368,.505,.223,c,BLANK,METAL)
   p.block(x-.237,y,z+.463,.098,.493,.353,c,BLANK,METAL)
  for y in np.linspace(-64.48,61.48,9):
   p.block(x-.209,y,z+.104,.41,1.215,.21,0xCCC8B9,BLANK,STONE)
 railpath(p,[(58.45,left,.818),(58.45,right,.818)],.062,1.065,0x676e6f,1.979,bulb(WHITE,.156))
 for side in (-1,1):
  y=side*45.614-1.5
  p.block(35.531,y,6.285,21.97,37.53,.831,STONEW,BLANK,METAL)
  p.block(35.531,y,6.739,21.4,36.831,.108,0x47B2B9,bulb(BLUE,.057),METAL)
  for xx in (24.48,46.56):
   railpath(p,[(xx,y-18.22,6.731),(xx,y+18.22,6.731)],.047,.828,0x798989,1.695)
  for j in range(8):
   t=y+4.97*(j-3.5)
   p.block(24.516,t,3.346,.315,.325,7.315,CLOUD)
   p.block(24.37,t,1.063,.083,.133,1.86,0xEEE5D3,bulb(WHITE,.241),LED)
  p.block(24.327,y,3.87,.166,36.73,3.137,GLAZE,bulb(BLUE,.176),GLASS)
  for j in range(3):
   sy=y+side*(j-1)*10.68
   # Plain geometric figures on the roof. Shapes approximate the silhouettes.
   def path(*pts):
    v=[(35.49+b,sy-a,6.828)for a,b in pts]
    p.strip(v,.449,.04,PEARL,bulb(WHITE,.101),METAL)
   x0=(-.5,.44,0)[j]
   p.extrude(disk(35.49+3.77,sy-.73-x0,.624,14),6.81,6.884,PEARL,bulb(WHITE,.109),METAL)
   path((.63+x0,2.715),(-.57,-.22),(-.52,-1.32),(-2.685,-4.38))
   path((-.57,-.22),(1.675,-1.12),(2.53,-3.33))
   path((-2.81,1.04),(-1.83,2.69),(.33+x0,1.86),(1.62,1.035),(3.35,2.39 if j!=1 else .53))
   if j==1:
    for cy in [-2.42,2.42]:band(p,35.49-2.916,sy+cy,1.751,6.817,6.863,.294,PEARL,bulb(WHITE,.044),METAL,n=18)
  for r in np.linspace(0,12,5):
   p.pipe((43.79+r,side*63.04-1.5,.4),(43.79+r,side*63.04-1.5,7.348),.094,PEARL,BLANK,METAL,N=6)
  groups=[[(x,y+side*15.43+e,7.34+1.783*(1-((x-49.79)/6.4)**2))for x in np.linspace(43.45,56.12,15)] for e in (-2.913,2.915)]
  p.loft(groups,CLOUD,bulb(WHITE,.061),METAL,True)
  for group in groups:p.line(group,.122,PEARL,bulb(WHITE,.264),METAL,N=6)
 p.block(49.353,-1.5,5.54,8.97,9.796,1.27,0xBBB5A8,BLANK,MARBLE)
 p.block(48.063,-1.5,7.41,4.93,8.576,2.675,SILL,BLANK,METAL)
 p.block(50.777,-1.5,7.487,.585,8.54,2.25,GLAZE,bulb(WHITE,.283),GLASS)
 p.block(49.061,-1.5,8.91,7.13,9.984,.331,PEARL,BLANK,METAL)
 for y in np.linspace(-5.48,2.48,6):p.block(51.136,y,7.555,.118,.116,2.19,GREY)
def plaza(p,gdn):
 p.section('07  弘毅路广场与两侧草坡',MARBLE)
 shape=sh.Polygon([(-92,-34),(-62,-34),(-21,-62),(30,-73),(62,-73),(62,71),(11,70),(-52,27),(-92,27)])
 bounds=outside(shape,p)
 curb=roadclip(p,'0_-1',bounds,2,.44)
 shape=shape.difference(curb)
 gardens=[]
 rng=random.Random(473)
 gdn.clear(-10,0,95,66)
 for side in (-1,1):
  y=side
  def poly(pts):return sh.Polygon([(x,b*y)for x,b in pts]).buffer(-.98).buffer(.98)
  shapes=[
   poly([(-52,27),(-41,26),(-46,30.7)]),
   poly([(-38,29),(-30,29),(-18.8,40),(-6,45),(-6,53),(-20,54),(-41,35)]),
   poly([(-3,58),(8,56),(20,54),(20,64),(12,66)]),
   poly([(-53,7),(-44,4),(-45,12),(-51,13)])]
  for j,patch in enumerate(shapes):
   planting=patch.intersection(shape).difference(curb.buffer(.3))
   gardens.append(planting)
   drape(p,planting,.219,0x728647,bulb(COOLGREEN,.036),FOLIAGE)
   coping(p,planting,.19,.179,.23,0xB3AD9C,BLANK,STONE)
   if j==1:
    for x,b in [(-36,32),(-29.2,38.5),(-24,45),(-12.3,48)]:
     if not planting.contains(sh.Point(x,b*side)):continue
     gdn.tree(x,b*side,rng.uniform(7.44,10.21),rng.uniform(3.49,5.091),0)
     gdn.tree(x+1.783,(b+.62)*side,2.21,1.427,1)
   for group in sh.get_parts(planting):
    if group.geom_type!='Polygon':continue
    for pt in sh.line_interpolate_point(group.exterior,np.arange(0,group.length,.96)):
     if rng.random()>.469:continue
     a,b=pt.coords[0]
     p.ellipsoid(a,b,p.surface(a,b)+.402,.52,.505,.487,0x526837,BLANK,FOLIAGE,N=6,K=4)
  gdn.tree(-43.086,y*28.734,6.14,3.476,1)
  for x,b in ((-72,25),(-53,23),(-17.2,53.915),(17.87,42),(51.62,66)):
   z=p.surface(x,b*y)
   lightpost(p,x,b*y,z,5.754)
   p.luminaire(x,b*y,z+5.63,9.85,.558,1)
  for i in range(5):
   x=-61-i*5.73;b=y*19.9
   if shape.covers(sh.Point(x,b)):p.pipe((x,b,p.surface(x,b)),(x,b,p.surface(x,b)+.705),.169,SILL,BLANK,METAL,N=8)
 paving=shape-sh.union_all(gardens)
 drape(p,paving,.097,0xC3C1B7,bulb(WHITE,.065),MARBLE)
 for x in np.arange(-90,-45.7,7.2):
  drape(p,sh.box(x,-35,x+.44,35).intersection(paving),.117,0x989791,BLANK,STONE)
 for y in np.arange(-29,30,7.2):
  drape(p,sh.box(-92,y-.21,-47,y+.21).intersection(paving),.123,0xA1A29C,BLANK,STONE)
 for x in (-69,-58.5):
  for y in (-23,23):
   for dy in (-2.34,0,2.34):
    z=p.surface(x,y+dy)
    p.block(x,y+dy,z+.337,1.137,2.06,.464,GREY,BLANK,STONE)
    p.block(x,y+dy,z+.572,1.28,2.18,.112,0xAC7854,BLANK,WOOD)

def apron(p,gdn):
 p.section('08  田径场外沿与照明',METAL)
 axis=sh.LineString([(111.03,-43.467),(111.03,40.923)])
 road=roadclip(p,'0_-1',outside(axis.buffer(57),p),2,.27)
 ring=axis.buffer(49.525,quad_segs=39).difference(axis.buffer(46.397,quad_segs=39)).difference(road)
 drape(p,ring,.091,0x468a7c,BLANK,STONE)
 # A sprint extension beside the stand and two planted sectors at the south curve.
 for x in (74.53,):
  drape(p,sh.box(x-9.76,-63.692,x,-43.467),.108,0x9b5149,BLANK,STONE)
  for j in range(9):walkway(p,[(x-j*1.22,-63.63),(x-j*1.22,-43.467)],.065,.155,0xf5f2ea)
  for y in (-63.445,-53.672):walkway(p,[(x-9.76,y),(x,y)],.084,.16,0xf5f2ea)
  for side in (-1,1):
   patch=sh.Polygon([(111.02+side*d,y) for d,y in ((5.67,-57.72),(28.54,-57.43),(15.6,-72.845))])
   drape(p,patch.buffer(-.59).buffer(.61),.113,0x788C46,bulb(COOLGREEN,.03),FOLIAGE)
  # Preserve the original roads outside the athletics precinct.
  outer=axis.buffer(53.662,quad_segs=38)
  border=outer.difference(axis.buffer(49.63,quad_segs=38)).difference(road).difference(sh.box(-100,-100,62,110))
  drape(p,border,.122,0xa6a493,BLANK,MARBLE)
  for j in range(14):
   x=166.417+sin(j*.391)*.84;y=4.403*j-37.34
   if road.distance(sh.Point(x,y))>.89:gdn.tree(x,y,6.755+(j%3),2.346+.135*(j%6))
  for a in (-2.6,-2.44,-2.28,-2.09,-1.83,-1.36,-1.17,-1.,-.8,-.64,-.46):
   x,y=111.033+56.65*cos(a),-43.46+56.65*sin(a)
   if road.distance(sh.Point(x,y))>1.286:gdn.tree(x,y,7.11+1.785*sin(3*a),3.51+sin(6.*a))
 for pos in (-71,66):
  for sign in (-1,1):
   x=111.03+sign*43.37
   z=p.surface(x,pos)
   p.pipe((x,pos,z-.16),(x,pos,z+17.66),.314,IRON,BLANK,METAL,N=10,r2=.128)
   for i in (-1,1):
    p.block(x,pos,z+17.73+i*.415,.292,3.79,.134,0x657073)
    for j in np.linspace(-1.53,1.53,6):
     p.block(x,pos+j,z+17.73+i*.42,.291,.544,.58,IRON)
     p.block(x-sign*.167,pos+j,z+17.73+i*.42,.067,.496,.546,PEARL,bulb(WHITE,2.15),LED)
   p.luminaire(x-sign*5,pos,z+16,29.15,1.07,1)
def make():
 m=GLB()
 p=Place(1717.214,-3187.948,ANGLE)
 gdn=Garden(p,1729)
 over(p)
 for x in (-16.383,16.383):
  for y in (-23.35,23.35):tower(p,x,y)
 hall(p);tribune(p);plaza(p,gdn);apron(p,gdn)
 oid='w707966156'
 g=next(row[0] for row in stock('0_-1')[0]if row[1]==oid)
 hidden=['c491728','c491747','c491748','c1639121','c1639306','c4197321']
 p.export(m,'四川大学望江体育馆',oid=oid,area=round(g.area,2),floors=3,use='stadium',source='photo',
  basis='地图轮廓、遥感估高与实景比例',
  detailText='主馆三层。参照川大校方近摄和大运会场地航拍图，重建四叶屋盖、角塔、门廊和东侧看台。尖顶标高、翼面曲率和看台排布为估算。',key='0_-1',replaces=[oid,*hidden],**gdn.export())
 publish(m,'wangjiang')
if __name__=='__main__':make()