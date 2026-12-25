"""Rebuilding a village entrance in metric coordinates from published aerial
and architecture photographs. See research/zhanqi.md before using dimensions.
"""
from sitework import *
from zq_layout import ORIGIN,geo,T,KEY,revised,village
from conservation import revise,proof,component
from base import read,dump,rect
from shapely.geometry import Point,LineString,Polygon,box
from shapely import affinity as af
from shapely.ops import nearest_points
from stock import stock
import sys
A,B,PAV='c1369272','c3648261','zq-east'
TAG='w1537908435'
links=['https://www.gooood.cn/tangchang-zhanqi-core-area-space-construction-by-rel-architecture.htm','https://sichuan.scol.com.cn/ggxw/202607/83279765.html','https://sichuan.scol.com.cn/ggxw/202106/58192689.html','https://www.openstreetmap.org/way/1537908435']
names={A:'战旗村 · 广场西楼',B:'战旗村 · 党群服务中心',PAV:'战旗村 · 东侧展厅'}
explain={A:'广场西侧白墙青瓦两层楼。沿用建筑轮廓，参考村落航拍推估外廊、入口、朝向和高度。',B:'战旗村党群广场改造。沿用原有建筑的平面位置、按改造影像增补前厅和廊檐。门窗、台阶与屋脊高度推估。',PAV:'按相对建筑公布的改造项目影像补建的独立展厅，含石材面板、玻璃山墙和竖向格栅。轮廓、开间和层高均为估算。'}
zmax={A:10.35,B:9.55,PAV:10.65}
def info(oid):
 if oid==A:return Place(*geo(-28.65664,81.05516),T+.420648),35.87,12.66
 if oid==B:return Place(*geo(29.56228,86.44686),T-.14694),23.206,12.66
 if oid==PAV:return Place(*geo(47.885,80.748),T-.14694),9.74,17.795
 raise KeyError(oid)
def plan(oid):
 p,w,d=info(oid)
 g=box(-w/2,-d/2,w/2,d/2)
 if oid==B:g=g.union(box(-13.56,-12.659,4.814,-6.19))
 return p,g
def records():
 changes={'c1507562':dict(key=KEY,omit='displaced',reason='小轮廓位于已改建的党群广场内。航拍与公开设计图片未见该房屋，退出新版显示。')}
 for oid in [A,B,PAV]:
  p,g=plan(oid)
  if oid==PAV:
   component(KEY,PAV,B,p,g,names[oid],zmax[oid],0,'photo','civic',explain[oid],floors=2,tags={'roof:shape':'gabled','building:colour':'#e6e0cd','roof:colour':'#55595b'})
   continue
  v=proof(KEY,'photo',names[oid],zmax[oid],2,explain[oid],kind='civic',links=links,tags={'building:colour':'#f0eee7','roof:colour':'#505455','roof:shape':'gabled'})
  if oid==B:v['ring']=np.round(np.array(outside(g,p).exterior.coords),4).tolist()
  changes[oid]=v
 # The four sides of the forecourt have a continuous white, tile-roofed
 # street frontage in both published aerial views. Change appearance only.
 for row in stock(KEY)[0]:
  g,oid,name,h,base,source,level,kind,pt,t=row
  x,y=Place(*ORIGIN,T).local(*pt)
  if not (abs(x)<105 and -51<y<61 and g.area>27 and h<13 and sh.get_num_coordinates(g)==5):continue
  if not kind.startswith('cb') or oid in (A,B):continue
  changes[oid]=dict(key=KEY,tags={'_mode':1,'_form':18,'roof:shape':'gabled'},reason='广场周边沿街屋顶与墙体按公开航拍作风貌推估。保留原始轮廓、推估高度和用途。',links=links[:2])
 revise(changes)
 print('registered',list(changes),PAV)
if __name__=='__main__' and '--register' in sys.argv:
 records()
 sys.exit()

# Village halls. Plaster, rows of rafters and rounded grey ridge caps are modelled
# independently so a measured envelope can be substituted without repainting.
LIME=0xefece2;LIME2=0xdedacc;TILE=0x4d5150;RIDGE=0x323a3c
BEAM=0x614331;DOOR=0x79352a;SILL=0x8b8b81;STONEC=0xbcb4a5
SHADE=0x363e40;SKY=0x486675;GLINT=0x66818a;FLAG=0xb62a1b;GOLD=0xe5c074
REDGLOW=(1.,.114,.038)
def roof(p,x,y,w,d,z,h,depth=.91,end=.51,cross=False,glass=False,timber=True):
 # z = eaves at the wall, h = ridge rise including crest
 if cross:w,d=d,w
 def at(u,v,l):return (x-v,y+u,l) if cross else (x+u,y+v,l)
 a=w*.5;b=d*.5;A=a+end;B=b+depth
 k=(h-.238)/b
 for i in [-1,1]:
  tone=GLINT if glass else LIME
  p.tri(at(a*i,-b,z-.066),at(a*i,b,z-.066),at(a*i,0,z+h-.289),tone,bulb(WHITE,.109) if glass else BLANK,GLASS if glass else STONE)
  if not timber:
   for j in [-1,1]:
    p.beam(at(i*A,0,z+h-.181),at(i*A,j*B,z-depth*k-.013),.135,.208,SHADE,BLANK,METAL)
   p.q(at(-A,0,z+h-.236),at(A,0,z+h-.236),at(A,B*i,z-depth*k),at(-A,B*i,z-depth*k),0x4e5657,BLANK,METAL)
   p.beam(at(-A,B*i,z-.062-depth*k),at(A,B*i,z-.062-depth*k),.168,.184,0x41484b,BLANK,METAL)
   for j in np.arange(-A+.298,A,.684):
    p.beam(at(j,0,z+h-.215),at(j,B*i,z-depth*k+.018),.037,.039,0x626866,BLANK,METAL)
   continue
  for j in [-1,1]:
   e,f=at(i*A,0,z+h-.198),at(i*A,j*B,z-depth*k+.03)
   p.beam(e,f,.205,.167,RIDGE,BLANK,CERAMIC)
   p.beam(at(i*A,0,z+h-.367),at(i*A,j*B,z-depth*k-.135),.189,.148,BEAM,BLANK,WOOD)
   p.beam(at(i*A,.877*j*B,z+h-.179-.877*k*B),at(i*A,1.018*j*B,z-depth*k+.125),.201,.108,TILE,BLANK,CERAMIC)
  if timber:
   for j in range(-3,4):
    u=j*b/4
    p.beam(at(i*(a+.083),u,z-.024),at(i*(a+.083),u,z+h-.32-k*abs(u)),.137,.137,BEAM,BLANK,WOOD)
   p.beam(at(i*(a+.092),-b-.13,z-.126),at(i*(a+.092),b+.13,z-.126),.206,.283,BEAM,BLANK,WOOD)
   for j in [-1,1]:
    p.beam(at(i*(a+.092),.951*j*b,z),at(i*(a+.092),.333*j*b,z+(h-.29)*.51),.108,.114,BEAM,BLANK,WOOD)
  p.q(at(-A,0,z+h-.238),at(A,0,z+h-.238),at(A,B*i,z-depth*k),at(-A,B*i,z-depth*k),TILE,BLANK,CERAMIC)
  p.beam(at(-A,B*i,z-.083-depth*k),at(A,B*i,z-.083-depth*k),.136,.173,RIDGE,BLANK,CERAMIC)
  p.beam(at(-A,i*(B-.113),z-.231-depth*k),at(A,i*(B-.113),z-.231-depth*k),.116,.112,BEAM,BLANK,WOOD)
  p.beam(at(-A,i*b,z-.165),at(A,i*b,z-.165),.23,.281,BEAM if timber else SHADE,BLANK,WOOD)
  n=max(5,round(A*2/.244))
  for j in range(n):
   u=(j+.5)/n*2*A-A
   p.pipe(at(u,i*B,z-.01-depth*k),at(u,0,z+h-.225),.057,TILE if j%4 else 0x5e6261,BLANK,CERAMIC,N=5,caps=False)
   if j%2==0:
    p.beam(at(u,i*(B-.05),z-.153-depth*k),at(u,i*(b-.003),z-.152),.093,.147,BEAM,BLANK,WOOD)
  if timber:
   p.beam(at(-A,i*(B-.174),z-.314-depth*k),at(A,i*(B-.174),z-.314-depth*k),.058,.052,0xe9ba87,bulb((1,.51,.132),.96),LED)
 if not timber:return
 p.beam(at(-A-.113,0,z+h-.156),at(A+.113,0,z+h-.156),.326,.158,RIDGE,BLANK,CERAMIC)
 p.pipe(at(-A-.138,0,z+h-.073),at(A+.138,0,z+h-.073),.106,TILE,BLANK,CERAMIC,N=8,caps=True)
 for i in [-1,1]:p.beam(at(i*(A-.703),0,z+h-.045),at(i*(A+.216),0,z+h+.159),.251,.099,TILE,BLANK,CERAMIC)
def window(p,x,y,z,w,h,angle,k,entry=False,grille=False,c=BEAM):
 co=cos(angle);si=sin(angle)
 def part(q,l,u,dx,dy,dz,col,m=WOOD,lit=BLANK):
  p.block(x+q*co+u*si,y+q*si-u*co,l,dx,dy,dz,col,lit,m,angle)
 color=DOOR if entry else c
 part(0,z+h*.5,.011,w+.124,.054,h+.136,SHADE)
 part(0,z+h*.5,.04,w,.043,h,SKY if k%2 else GLINT,GLASS,bulb(PALETTE[k%6],.015 if k%4==0 else .182 if k%5 else .336))
 n=max(1,round(w/.72))
 for j in range(n+1):
  q=w*(j/n-.5)
  part(q,z+h*.5,.094,.105 if j in [0,n]or entry else .052,.117,h+.158,color)
  if entry and j<n:
   part(q+w/n*.5,z+.384,.108,w/n-.047,.082,.753,DOOR)
   part(q+w/n*.5,z+.379,.162,w/n-.194,.035,.581,0x8d4938)
   part(q+.123,z+1.099,.194,.039,.074,.39,GOLD,METAL)
 for level in [z+.015,z+h*.792,z+h]:
  part(0,level,.105,w+.143,.134,.096 if entry else .066,color)
 if grille:
  n=round(w/.224)
  for j in range(n+1):part(w*(j/n-.5),z+h*.897,.128,.028,.041,h*.209,color)
  for j in [-1,1]:
   for q in [-1,1]:part(j*w*.5-.149*j,z+h*.5+q*(h*.5-.161),.152,.254,.046,.061,color)
 if not entry:
  part(0,z-.08,.109,w+.281,.249,.113,SILL,MARBLE)
  part(0,z+h+.116,.118,w+.314,.271,.114,c)
def lantern(p,x,y,z,r):
 p.pipe((x,y,z-.55*r),(x,y,z+r*2.56),.019,SHADE,BLANK,METAL)
 p.revolve(x,y,[(z+r*v,r*d)for v,d in [(-.81,.48),(-.61,.753),(-.344,.962),(0,1),(.344,.962),(.61,.753),(.81,.48)]],0xd52910,bulb(REDGLOW,.634),WEAVE,N=14)
 for i in [-1,1]:
  p.revolve(x,y,[(z+r*(.754*i-.109),r*.507),(z+r*(.754*i+.109),r*.51)],GOLD,bulb(AMBER,.198),METAL,N=10)
 p.revolve(x,y,[(z-r*1.758,r*.149),(z-r*1.036,r*.088),(z-r*.885,r*.161)],FLAG,bulb(REDGLOW,.27),WEAVE,N=8)
def stair(p,x,y,z,w,n,dx=.434,col=STONEC):
 for j in range(n):
  p.block(x,y-(j+.5)*dx,z-.164*j-.24,w+.104*j,dx+.003,.48,col,BLANK,MARBLE)
  p.block(x,y-(j+.952)*dx,z-.164*j-.017,w+.104*j,.116,.048,0xdbcec1,BLANK,MARBLE)
def blockhouse(p,w,d,left):
 z=.63 if left else .742
 e=7.765 if left else 7.161
 a=w/2;b=d/2
 p.section('青砖勒脚 · 底层与二楼',STONE)
 p.block(0,0,(e+z)*.5-.04,w,d,e-z+.22,LIME)
 p.block(0,0,(z-.63)*.5,w+.49,d+.5,z+.63,SILL,BLANK,MARBLE)
 p.block(0,0,z+.364,w+.135,d+.148,.731,0x8b8b83,BLANK,STONE)
 p.block(0,0,z+.786,w+.164,d+.188,.091,0xc0bcae,BLANK,MARBLE)
 p.block(0,0,(z+e)*.5,w+.173,d+.157,.161,0xe3ded3)
 p.section('瓦垄 · 绯色灯笼与挑檐',CERAMIC)
 roof(p,0,0,w,d,e,(zmax[A if left else B]-e),1.16,.634)
 p.section('木窗 · 穿斗檐廊',WOOD)
 for j in range(2):
  h=(e-z)*.5
  for k in range(-1,2):
   for sign in [-1,1]:
    window(p,a*sign,k*3.77,z+j*h+1.112,1.347 if left else .857,h-1.79,sign*pi/2,k+4*j+5,grille=left)
  n=11 if left else 7
  for k in range(n):
   x=w*((k+.5)/n-.5)
   window(p,x,b,z+j*h+.99,1.65,h-1.582,pi,2*k+j)
   if left:
    if not j and 3<=k<=5:continue
    if j and k==4:continue
    window(p,x,-b,z+j*h+.889,2.036,h-1.479,0,k+4*j,grille=True)
   elif j or k>=5:
    window(p,x,-b,z+j*h+1.103,1.42,h-1.812,0,k+4*j,grille=True)
 for x in np.linspace(-a+.364,a-.364,12 if left else 8):
  p.block(x,-b-.17,e-1.596,.19,.29,3.1,BEAM)
  p.beam((x,-b-.218,e-1.003),(x,-b-1.029,e-.366),.131,.126,BEAM)
  p.block(x,-b-.583,e-.528,.218,.966,.131,BEAM)
  if not left:lantern(p,x,-b-.733,e-1.279,.37)
 if left:
  portico(p,-w/11,-b,z)
 else:porch(p,z)
def portico(p,x,y,z):
 p.section('西楼 · 出挑抱厦与匾额',WOOD)
 for i in [-1,0,1]:window(p,x+2.87*i,y,z+.085,2.536,2.897,0,i+2,entry=True)
 p.block(x,y-1.406,z-.416,12.03,3.32,.84,STONEC,BLANK,MARBLE)
 stair(p,x,y-3.067,z,11.945,3)
 for i in [-1,1]:
  X=x+i*5.125
  p.block(X,y-.829,z+2.181,.437,1.817,4.387,LIME,BLANK,STONE)
  for q in [X,x+i*2.067]:
   p.pipe((q,y-2.53,z),(q,y-2.53,z+4.155),.171,BEAM,BLANK,WOOD,N=9)
   p.revolve(q,y-2.53,[(z,.293),(z+.192,.293),(z+.43,.186)],0x827d71,BLANK,STONE,N=8)
 p.block(x,y-1.528,z+3.967,10.764,3.126,.397,LIME)
 p.block(x,y-2.781,z+3.736,10.526,.423,.521,BEAM)
 roof(p,x,y-1.69,10.654,3.676,z+4.116,2.218,.864,.602,cross=True)
 p.block(x,y-3.328,z+3.642,9.726,.148,.963,FLAG)
 for q in [-1,1]:p.block(x,y-3.423,z+3.642+q*.493,9.717,.049,.046,GOLD,bulb(AMBER,.181),METAL)
 letters(p,'战旗村',x,y-3.425,z+3.624,3.15,.636,0xf1d28a,bulb(WHITE,.573),thick=.056,spacing=.331)
 for s in [-1,1]:
  lantern(p,x+4.496*s,y-3.117,z+2.783,.392)
  p.luminaire(x+4.496*s,y-3.567,z+3.317,6.314,.64)
def porch(p,z):
 p.section('东楼 · 前厅、砖石山墙和门斗',STONE)
 x=-4.373;y=-9.494;w=18.374;d=6.33
 p.block(x,y,2.033,w,d,5.409,LIME)
 p.block(x,y,.466,w+.27,d+.247,1.582,0x948d82)
 p.block(x,y,z-.36,w+1.13,d+2.03,.775,STONEC)
 roof(p,x,y,w,d,4.771,1.592,.863,.524)
 Y=y-d/2
 stair(p,x,Y-1.055,z,18.842,4)
 for i in range(5):
  X=x-7.236+i*3.24
  if i==1 or i==2:window(p,X,Y,z+.057,3.013,3.113,0,i,entry=True)
  else:window(p,X,Y,z+1.306,.963,1.453,0,i+1,grille=True)
 for X in [x-8.746,x-5.673,x-.041,x+1.79,x+8.742]:
  p.block(X,Y-.244,z+1.801,.221,.453,3.671,BEAM,BLANK,WOOD)
  p.beam((X,Y-.241,3.519),(X,Y-.746,4.196),.101,.129,BEAM)
 for i in [0,2,4]:lantern(p,x-7.263+i*3.549,Y-.566,z+2.98,.304)
 for j in (0,1):
  X=x+6.808+j*1.43
  p.block(X,Y-.193,z+1.977,.694,.127,2.869,0x86432f,BLANK,WOOD)
  p.block(X,Y-.278,z+1.977,.583,.061,2.665,0xe4cda2,bulb(AMBER,.156),METAL)
  for i,c in enumerate(('党群服务中心','战旗村')[j]):
   letters(p,c,X,Y-.334,z+2.904-.369*i,.266,.273,0x962a1c,bulb(REDGLOW,.127),thick=.032)
 for X in [-9.7,-5.863,2.513]:
  p.luminaire(X,Y-.497,z+3.485,5.923,.691)

def pavilion(p,w,d):
 a,b=w/2,d/2;z=.805
 p.section('下沉门廊 · 浅色石材与方窗',MARBLE)
 p.block(0,0,z-.729,w+.113,d+.13,1.478,0xA89885)
 p.block(-.157,0,2.564,w-.337,d-.041,4.286,LIME2)
 # Random bond courses interrupted by punched windows at the south wall.
 breaks=[(2.123,2.763,1.172)]
 for i in range(7):
  hh=.556
  for j in range(10):
   X=w*((j-.5*(i%2))/9-.5)
   if X>=a-.01:continue
   fragment=box(max(-a,X)+.011,z+i*hh+.01,min(a,X+w/9)-.011,z+(i+1)*hh-.01)
   for x,l,r in breaks:fragment=fragment.difference(box(x-r*.5,l-r*.5,x+r*.5,l+r*.5))
   p.extrude(fragment,.01,.118,scaled(0xe1d7c6,.957+.015*((i+4*j)%6)),fn=lambda x,h,q:(x,-b-q,h))
 for x,l,r in breaks:
  p.block(x,-b-.044,l,r,.07,r,0x394448,BLANK,METAL)
  p.block(x,-b-.091,l,r-.17,.042,r-.17,GLINT,bulb(WHITE,.302),GLASS)
 for side in (-1,1):
  for j in range(9):
   y=d*((j+.5)/9-.5)
   p.block(a*side,y,2.761,.174,d/9-.024,3.899,scaled(0xe7e2d4,.959+.018*(j%4)))
   if side==1 and j%2==1:window(p,a+.081,y,2.7,.624,.642,pi/2,j)
 p.section('二层玻璃山墙 · 通高竖向遮阳板',GLASS)
 for xa,ya,xb,yb in [(-a,-b,a,-b),(a,-b,a,b),(a,b,-a,b),(-a,b,-a,-b)]:
  dx=xb-xa;dy=yb-ya;r=hypot(dx,dy);nx=dy/r;ny=-dx/r;angle=atan2(dy,dx)
  N=round(r/.598)
  for i in range(N):
   u=(i+.5)/N;qx=xa+dx*u;qy=ya+dy*u
   H=3.454
   p.block(qx,qy,4.707+H/2,r/N+.005,.119,H,SKY if i%5==3 else GLINT,bulb(PALETTE[[4,1,5,1][(i//5)%4]],.435 if i%8<6 else .235),GLASS,angle)
   x=xa+dx*i/N;y=ya+dy*i/N
   height=3.577+((1-abs(x/a))*2.098 if not dy else 0)
   p.block(x+.158*nx,y+.158*ny,4.617+height*.5,.064,.347,height,0xa89e8b,bulb(WHITE,.031),METAL,angle)
   p.block(x+.335*nx,y+.335*ny,4.638+height*.5,.078,.063,height,0xdbd1bd,BLANK,METAL,angle)
  for h in [4.764,5.22,7.714]:
   p.beam((xa+nx*.113,ya+ny*.113,h),(xb+nx*.113,yb+ny*.113,h),.085,.053,SHADE,BLANK,METAL)
 p.block(0,0,4.586,w+.338,d+.273,.213,0x96806b,BLANK,METAL)
 roof(p,0,0,w,d,8.164,2.486,.536,.477,True,True,False)
 p.section('连接体 · 西侧入口台阶和雨棚',STONE)
 p.block(-7.845,-5.426,z-.534,6.05,9.97,1.12,0xcdb6a2,BLANK,MARBLE)
 stair(p,-7.845,-10.397,z,6.11,4)
 stair(p,0,-b,z,w+.246,4)
 p.block(-7.59,-2.163,2.604,5.383,3.918,3.871,SKY,bulb(WHITE,.19),GLASS)
 window(p,-7.49,-4.139,z+.11,2.995,3.217,0,1,entry=True,c=SHADE)
 p.block(-7.652,-5.026,4.507,5.721,10.362,.276,0xb8a088,BLANK,METAL)
 p.block(-7.7,-10.28,4.474,5.724,.223,.396,LIME2,BLANK,METAL)
 for j in range(3):
  X=-9.931+j*2.209
  p.block(X,-6.537,4.318,.075,6.66,.064,0xffdaae,bulb(WHITE,1.612),LED)
  p.luminaire(X,-7.153,4.271,4.1,.434)
 for X in [-10.183,-5.496]:
  p.block(X,-8.716,z+1.771,.161,.141,3.612,0x6f6860,BLANK,METAL)
def halls(doc):
 for oid in (A,B,PAV):
  p,w,d=info(oid)
  if oid==PAV:pavilion(p,w,d)
  else:blockhouse(p,w,d,oid==A)
  p.export(doc,names[oid],span=zmax[oid],oid=oid,key=KEY,area=round(plan(oid)[1].area,2),use='civic',source='photo',floors=2,basis='公开照片与航拍比对估算',replaces=[oid],links=links,detailText=explain[oid])

# The stepped fan faces the halls. Each raised tread is a discrete surface. The
# fountain follows a pair of concentric fillets tangent to the arms of the V.
SALMON=0xcd958b;PINK=0xdbb6a7;GRAIN=0xc99186;CARMIN=0xa34237;BEET=0x924237
def span(x,y,z=0):return .302+.0064*y-.00504*x+z
def plane(x,y,z):return (x,y,span(x,y,z))
def stroke(p,g,lo,hi,col,lit=BLANK,m=MARBLE):
 p.extrude(g,lo,hi,col,lit,m,fn=plane)
def stepedge(p,pts,lo,hi,col,lit=BLANK,m=MARBLE):
 p.loft([[plane(x,y,z) for x,y in pts]for z in (lo,hi)],col,lit,m,smooth=True)
def fillet(tip,r,a=1.0,u=62,length=30,cx=2.937):
 m=atan2(a,1)
 L=np.linspace(-pi/2-m,-pi/2+m,length+1)
 arc=[(cx+r*cos(t),tip+r*(1+sin(t)))for t in L]
 q=(u-arc[-1][1])/a+arc[-1][0]-cx
 return [(cx-q,u),*arc,(cx+q,u)]
def curve(points,r=23):
 from scipy.interpolate import CubicSpline
 v=np.asarray(points)
 q=np.cumsum(np.r_[0,np.linalg.norm(np.diff(v,axis=0),axis=1)])
 return CubicSpline(q,v,axis=0)(np.linspace(q[0],q[-1],r))
def ribbon(pts,width):
 n=round(len(pts)*10)
 seq=curve(pts,n)
 normals=np.gradient(seq,axis=0)[:,::-1]*[-1,1]
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 radii=np.interp(np.linspace(0,len(width)-1,n),np.arange(len(width)),width)*.5
 return Polygon(np.r_[seq+normals*radii[:,None],(seq-normals*radii[:,None])[::-1]]).buffer(0)
def linechain(p,pts,z,r,c,lit=BLANK,m=METAL):
 p.strip([plane(x,y,z) for x,y in pts],r,r,c,lit,m)
def court(p,world):
 # Low pedestrian apron follows lane kerbs. Halls sit on the DEM at the north.
 base=Polygon(fillet(9.831,2.482,.985,75,cx=2.644)+[(12,81.75),(-11,82.71)])
 world.backcourt=base
 p.section('广场 · 荥经红石材铺装与飘带')
 stroke(p,base,-.571,0,PINK)
 # Transitions from the paving plane to hall footings.
 seams=[]
 for y in np.arange(10.43,77,2.475):seams.append(LineString([(-65,y),(71,y)]))
 for x in np.arange(-55.31,61,2.475):seams.append(LineString([(x,8),(x,80)]))
 for v in seams:
  inside=v.intersection(base)
  if inside.geom_type=='LineString' and inside.length>.1:
   q=list(inside.coords);q2=[]
   for x,y in q:q2.append((x,y+.016) if q[0][1]==q[1][1] else (x+.016,y))
   p.q(plane(*q[0],.008),plane(*q[-1],.008),plane(*q2[-1],.008),plane(*q2[0],.008),0xa38177,BLANK,STONE)
 main=ribbon([(-18.23,69),(-20.5,62),(-18,54),(-9,49.7),(.1,48.5),(10.5,49.34),(19.34,52.16),(30.66,57.51),(39.3,58.48),(47.3,55.28),(57.16,51.35)],[1.962,5,4.61,2.432,.837,.47,1.49,2.94,4.371,6.31,7.86])
 tail=ribbon([(-7.39,16.54),(-3.18,15.536),(1.82,15.642),(8.2,16.6),(12.626,17.002),(21.182,19.331)],[.215,.73,1.627,4.512,5.728,5.512])
 red=(main|tail)&base
 stroke(p,red,.022,.022,CARMIN)
 linechain(p,base.exterior.coords,.014,.088,0xb07e6b)
 # Thin channel with a taper. Outside curb, dark stone foot and two rows of jets.
 p.section('弧形水池与喷泉 · 玻璃护栏')
 outer=fillet(17.14,12.341,.986,44.75,51)
 backs=fillet(22.389,11.753,.885,44.75,51)
 water=Polygon(outer+backs[::-1])
 assert water.is_valid
 stroke(p,water,.083,.083,0x4e6868,bulb((.5,.685,.727),.043),WATER)
 for h,b,c in [(.147,.197,BEET),(.211,.303,SALMON)]:
  p.strip([plane(x,y,h)for x,y in outer],b,.116,c,BLANK,MARBLE)
 for j in range(2):
  piers=[outer[:2],outer[-2:][::-1]][j]
  inside=[backs[:2],backs[-2:][::-1]][j]
  for l in range(32):
   frac=.264+l*.0218
   x,y=.52*(np.array(piers[0])*frac+np.array(piers[1])*(1-frac))+.48*(np.array(inside[0])*frac+np.array(inside[1])*(1-frac))
   high=.41+.229*sin((l+1)/33*pi)+.094*sin(l*4.863)
   p.pipe(plane(x,y,.083),plane(x,y,high),.036,0xd6e5de,bulb((.74,.91,1),.544),LED,N=4,r2=.012,caps=False)
   p.ellipsoid(*plane(x,y,high+.035),.046,.045,.068,0xedf1eb,bulb(BLUE,.348),LED,N=4,K=3)
   if l%5==3:p.luminaire(x,y,span(x,y,.31),2.795,.455,1)
 for i in [0,-1]:
  linechain(p,[outer[i],backs[i]],.159,.207,GRAIN)
 stepedge(p,backs,0,1.354,BEET)
 linechain(p,backs,.184,.053,0xf4dbb8,bulb(WHITE,1.781),LED)
 linechain(p,backs,1.343,.108,0xb1594b)
 g=LineString(backs)
 for t in np.linspace(0,g.length,57):
  q=g.interpolate(t)
  p.beam(plane(q.x,q.y,1.331),plane(q.x,q.y,2.357),.033,.031,0x7c8786,BLANK,METAL)
 linechain(p,backs,2.343,.046,0xb4b6af)
 linechain(p,backs,1.414,.074,0x75736f)
 # Seating arcs. Narrow walking steps at each end split the 337.5 mm seating riser.
 p.section('扇形看台 · 四道坐阶和分段踏步')
 cx=2.937
 def bow(k): # exact transition at the pool ends
  dx=backs[-1][0]-cx-1.104+k*.205;edge=48.14+2.26*k
  mid=28.33+2.322*k
  t=np.linspace(-1,1,87)
  return [(cx+x*dx,mid+(edge-mid)*(.896*x*x+.104*x**4))for x in t]
 left=backs
 for i in range(4):
  h=(4-i)*1.35/4
  right=bow(i)
  seat=Polygon(left+right[::-1])
  assert seat.is_valid
  stroke(p,seat,h,h,PINK if i%2 else 0xd7ada1)
  stepedge(p,right,h-.3375,h,0xb8756a)
  linechain(p,right,h-.014,.074,0xe1b3a1)
  linechain(p,right,h-.111,.038,0xe6b799,bulb(AMBER,.964),LED)
  for j in [0,-1]:
   u,v=left[j];x,y=right[j]
   stepedge(p,[(u,v),(x,y)],0,h,BEET)
   arc=right[:11] if not j else right[-11:]
   k=1 if not j else -1
   run=Polygon(arc+[(x+.367*k,y+.29)for x,y in arc[::-1]])
   if not run.is_valid:run=run.buffer(0)
   stroke(p,run,0,h-.16875,0xd5a393)
  left=right
 for j in np.linspace(0,1,11):
  x,y=right[int(j*(len(right)-1))]
  p.luminaire(x,y,span(x,y,.612),5.324,.632,0)
 world.red=red
def planter(p,x,y,r,seed,big=True):
 p.section('树池 · 水磨石压顶与种植')
 for a,b,d,z,c in [(r,r-.311,.023,.356,BEET),(r+.103,r-.601,.356,.478,0xcd8d7d),(r-.592,0,.036,.311,0x566239)]:
  outer=Point(x,y).buffer(a,quad_segs=14)
  stroke(p,outer-Point(x,y).buffer(b,quad_segs=14) if b else outer,d,z,c,BLANK,FOLIAGE if b==0 else MARBLE)
 rng=random.Random(seed)
 for j in range(24 if big else 11):
  t=rng.random()*2*pi;R=rng.uniform(.57,r-.842)
  u=x+R*cos(t);v=y+R*sin(t);k=rng.uniform(.33,.6)
  p.ellipsoid(*plane(u,v,.359),k,.733*k,.418*k,scaled(0x526734,rng.uniform(.86,1.37)),BLANK,FOLIAGE,6,4)
 p.luminaire(x-.537,y-.57,span(x,y,.53),r*1.83,.67,0)
 for i in range(9):
  a=2*pi*i/9
  X=x+r*cos(a);Y=y+r*sin(a)
  p.beam(plane(X,Y,.263),plane(x+r*1.039*cos(a),y+r*1.039*sin(a),.269),.294,.087,0xffdb9f,bulb(AMBER,1.941),LED)
  if i%3==0:p.luminaire(X,Y,span(X,Y,.514),4.781,.622,0)

def forest(p,runways=None):
 l,b,r,u=rect(-6,8)
 pt=np.fromfile('city/v2/wood/'+KEY+'.bin','<i2').reshape(-1,6)
 x=l+pt[:,0]*.2-ORIGIN[0];y=u-pt[:,1]*.2-ORIGIN[1]
 xx=x*p.co+y*p.si;yy=-x*p.si+y*p.co
 region=sh.buffer(p.backcourt,1.12)
 blocked=sh.union_all([into(outside(g,q),p)for q,g in [plan(A),plan(B),plan(PAV)]])
 drop=sh.contains_xy(region|blocked.buffer(1),xx,yy)
 known=np.array([xx,yy]).T
 plants=[]
 rng=random.Random(2026)
 for i,(x,y,r,h,R) in enumerate([(18.352,52.41,4.13,13.84,5.447),(-19.856,62.535,2.459,10.33,4.57),(9.321,65.538,2.103,9.34,4.2),(-43.42,56.271,1.223,8.151,3.562),(-35.723,49.489,1.,7.515,2.36),(53.242,61.393,2.157,12.112,4.226)]):
  planter(p,x,y,r,221+i,r>3)
  plants.append([*np.round([*p.geo(x,y),p.elev+span(x,y,.209),h,R],3),i%2,((i+1)*57)%153])
 if runways:drop|=runways(p,plants,known,drop,rng)
 drop=np.flatnonzero(drop&(pt[:,5]//256>2)).tolist()
 print('planting',len(plants),'avoided',len(drop))
 index=Path('viewer/next/landscapes.json')
 out=read(index) if index.is_file() else {}
 out['zhanqi']={KEY:drop};dump(index,out)
 return plants
def crossings(p):
 from zq_lanes import step
 p.section('广场入口 · 过街线与路侧街树')
 from zq_layout import local
 for oid,g,r,w,*other in data('traffic/'+KEY)[0]:
  if oid not in ('w772750672','w1552710855'):continue
  v=into(g,p)
  sign=-1 if r==5 else 1
  foot=v.interpolate(v.project(Point(7.05*sign,7.05)))
  ang=atan2(foot.y,foot.x)
  center=np.asarray([foot.x,foot.y])
  tangent=np.asarray([cos(ang),sin(ang)])
  normal=np.asarray([sin(ang),-cos(ang)])
  for idx in range(-round(w*.44),round(w*.44)+1):
   start=center+idx*.918*normal
   drape(p,step([start-1.397*tangent,start+1.397*tangent],.467),.181,0xe6e3d7,bulb(WHITE,.201),STONE)
  stops=((-1.484,1),(3.227,-1))
  for q,s in stops[1:]:
   start=center+q*tangent
   drape(p,step([start+normal*(.07*s),start+normal*((w*.5-.197)*s)],.169),.178,0xf5eede,BLANK,STONE)
def run():
 p=Place(*ORIGIN,T)
 doc=GLB(dict(source='Zhanqi. Photographic estimates and inferred details. See research/zhanqi.md.'))
 halls(doc)
 court(p,p)
 crossings(p)
 from zq_lanes import lanes
 plants=forest(p,runways=lanes if '--quick' not in sys.argv else None)
 p.export(doc,'战旗村 · 党群广场',groundonly=True,planting=plants,links=links,detailText='四道弧形坐阶总高差依设计说明取 1.35 米。树池、花岗岩拼花、喷泉数量与铺装均据航拍推估。')
 publish(doc,'zhanqi')
if __name__=='__main__':run()
