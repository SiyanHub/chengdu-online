"""Anshun Bridge, a georeferenced exterior model. Section and lighting from proportions.
Reference photographs and CDMEDI project notes are documented in SOURCES.md.
The cross passages and main deck use different spans. No restaurant interior is surveyed.
"""
from placekit import *
from xieshan import roof,lantern
import random
random.seed(327)
rock=0xB3AEA0;pale=0xD1CABC;ash=0x817C71;gold=0xBF995A
red=0x882918;darkred=0x531D18;wood=0x512314;bronze=0x694B31
cyan=0x2C5158;tile=0x394240
amber=(1,.344,.054);sun=(1.,.78,.469)
axis=atan2(sqrt(1-.2975**2),.2975)
def bridge():
 p=Place(1926.35,-1732.16,axis)
 p.section('01 · 青石拱券与两个透孔',STONE)
 # Profile in the elevation plane. Pier ends have small round flood openings.
 deck=[(-40.5,7.54),(-23.7,7.54),(-21.5,8.64),(-20,8.64),(-17,10.14),(17,10.14),(20,8.64),(21.5,8.64),(23.7,7.54),(40.5,7.54)]
 section=sh.Polygon([(-40.5,-3),*deck,(40.5,-3)])
 ledge=8.55
 profiles=[]
 for x,r,rise in [(-28.6,9.94,6.85),(0,14.18,9.39),(28.6,9.94,6.85)]:
  def anchor(a):
   u=abs(a);return x+a*r,rise*(1-.31*u-.69*u**2.58)-.10
  curve=[anchor(u) for u in np.linspace(-1,1,53)]
  profiles.append(curve)
  hole=sh.Polygon([(x-r,-6),*curve,(x+r,-6)])
  section=section.difference(hole)
  for a,b in zip(curve,curve[1:]):
   def q(t,d):return (t[0],d,t[1]-.025)
   for y0,y1,power in [(-ledge+.02,-ledge+1.39,1.16),(-ledge+1.39,-4,.29),(-4,4,.078),(4,ledge-1.39,.29),(ledge-1.39,ledge-.02,1.16)]:
    p.q(q(a,y0),q(b,y0),q(b,y1),q(a,y1),ash,bulb(amber,power))
  for s in [-1,1]:
   # Arch stones with hairline mortar gaps and inner grazing light.
   for i,(a,b) in enumerate(zip(curve,curve[1:])):
    dx=b[0]-a[0];dy=b[1]-a[1];le=hypot(dx,dy)
    def v(q,f,t):return (q[0]+f*dx-t*dy/le,s*(ledge+.039),q[1]+f*dy+t*dx/le)
    f=.008/le
    p.q(v(a,f,0),v(b,-f,0),v(b,-f,.457),v(a,f,.457),scaled(ash,1+random.uniform(-.07,.1)),bulb(sun,.115))
    p.q(v(a,0,.457),v(b,0,.457),v(b,0,.522),v(a,0,.522),pale,bulb(sun,1.845))
    p.q(v(a,0,0),v(b,0,0),v(b,0,.042),v(a,0,.042),pale,bulb(amber,1.35))
   p.ellipsoid(x,s*(ledge+.107),rise+.073,.37,.155,.295,bronze,bulb(amber,.066),N=10,K=6)
 for x in (-16.28,16.28):
  cy=4.54;r=2.72
  section=section.difference(sh.Point(x,cy).buffer(r,quad_segs=15))
  for s in (-1,1):
   def rim(r,d):return [(a,s*d,b) for a,b in circular(x,cy,r,n=60)]
   p.loft([rim(r-.022,ledge-.02),rim(r-.022,ledge-1.23),rim(r-.022,ledge-1.25)],ash,bulb(amber,.776),STONE,True)
   p.loft([rim(r-.021,ledge-1.245),rim(r-.021,ledge-3.21)],ash,bulb(amber,.15),STONE,True)
   p.loft([rim(r-.021,ledge-3.211),rim(r-.021,0)],ash,bulb(amber,.04),STONE,True)
   p.loft([rim(r,ledge+.01),rim(r+.198,ledge+.026)],ash,bulb(sun,.15),STONE,True)
   p.loft([rim(r+.198,ledge+.026),rim(r+.26,ledge+.035)],pale,bulb(sun,2.4),STONE,True)
 # Support body. Portal surrounds and facade joints are modelled separately.
 transform=lambda x,z,b:(x,b,z)
 p.extrude(section,-ledge,ledge,ash,bulb(sun,.18),STONE,transform)
 for k in range(32):
  z=k*.337-.666;shift=(k%2)*.604
  row=section.intersection(sh.box(-41,z,41,z+.322))
  for seg in sh.get_parts(row):
   if seg.geom_type!='Polygon':continue
   lo,_,hi,_=seg.bounds
   for jj in range(int(np.floor((lo-shift)/1.17)),int(np.ceil((hi-shift)/1.17))):
    x=jj*1.17+shift
    t=seg.intersection(sh.box(x+.008,z-.055,x+1.159,z+.38))
    if t.area<.0002:continue
    tint=scaled(rock,random.uniform(.815,1.09))
    h=np.interp(x+.6,[q[0] for q in deck],[q[1] for q in deck]);dy=h-z
    amp=(.081+.013*z+2.35*np.exp(-1.08*max(0,dy-.64)))*random.uniform(.7,1.13)
    for s in (-1,1):
     f=s*(ledge+random.uniform(.002,.027))
     p.extrude(t,f,f,tint,bulb(sun,amp),STONE,transform)
 p.section('02 · 桥面石阶与桥头踏步',STONE)
 for (a,z),(b,z2) in zip(deck,deck[1:]):
  n=1 if z==z2 else round(abs(z2-z)/.15)
  for i in range(n):
   z0=z+(z2-z)*(i+int(z2>z))/n
   p.block(a+(b-a)*(i+.5)/n,0,z0+.039,(b-a)/n+.002,17.34,.241,pale,bulb(sun,.24))
  for s in (-1,1):
   for dh,w,r,hue,amt in [(-.07,.33,.22,rock,.46),(-.192,.235,.052,pale,4.5),(.105,.409,.11,rock,.13)]:
    p.beam((a,8.59*s,z+dh),(b,8.59*s,z2+dh),w,r,hue,bulb(sun,amt))
 for side in (-1,1):
  x=40.5*side
  for y in [-5.3,5.3]:
   base=p.surface(x+side*8,y)*.42
   p.block(x+side*8.59,y,base-1.193,1.003,3.73,2.39,ash,bulb(sun,.037))
   each=(7.699-base)/32
   for k in range(32):
    z=7.7-(k+1)*each
    p.block(x+side*(k+.5)*.258,y,z-1.291,.26,3.7,2.59,pale,bulb(sun,.077))
    if k%4==3:
     for sign in [-1,1]:p.block(x+side*(k+.5)*.258,y+sign*1.69,z+.44,.176,.176,.948,rock)
   for sign in (-1,1):
    p.beam((x,y+sign*1.69,8.46),(x+side*8.23,y+sign*1.69,base+.883),.212,.181,pale,bulb(sun,.492))
    p.beam((x,y+sign*1.697,7.824),(x+side*8.23,y+sign*1.697,base+.18),.197,.272,rock,bulb(sun,.117))
  for s in (-1,1):
   x=side*16.28
   p.section('03 · 水兽与桥墩',STONE)
   p.revolve(x,s*8.89,[(-2.8,1.294),(.92,1.294),(1.04,1.44),(1.23,1.44),(1.34,1.24),(1.445,1.24)],ash,bulb(sun,.071),N=24,d=1.28,smooth=False)
   p.revolve(x,s*9.34,[(1.43,.673),(1.88,.673),(2.07,.423)],ash,bulb(sun,.115),N=10)
   p.ellipsoid(x,s*9.23,2.27,.687,.921,.543,0x564F40,bulb(sun,.051),N=12,K=6)
   p.ellipsoid(x,s*9.95,2.423,.485,.412,.459,0x696150,bulb(sun,.112),N=10,K=6)
   p.ellipsoid(x,s*10.212,2.275,.544,.359,.183,0x5C523F,bulb(sun,.09),N=9,K=6)
   for k in (-1,1):
    p.pipe((x+k*.298,s*9.98,2.67),(x+k*.49,s*9.696,3.076),.086,bronze,bulb(sun,.142),N=7,r2=.027)
    p.ellipsoid(x+k*.236,s*10.277,2.546,.076,.038,.076,gold,bulb(sun,.23),N=9,K=5)
    p.ellipsoid(x+k*.574,s*9.84,1.992,.16,.364,.218,0x75695A,bulb(sun,.07),N=8,K=6)
 # Galleries are open along their long axis, with recessed lattice screens.
 def rail(x1,x2,y,z,z2,tall,stone=True):
  n=max(2,round((x2-x1)/1.433));a=rock if stone else red;b=pale if stone else gold
  def f(x):return z+(x-x1)/(x2-x1)*(z2-z)
  for h,w,d,m,amp in [(.063,.186,.11,a,.036),(.76,.126,.094,b,.11),(.651,.072,.064,a,.065)]:
   p.beam((x1,y,z+tall*h),(x2,y,z2+tall*h),w,d,m,bulb(sun,amp))
  for i in range(n+1):
   x=x1+(x2-x1)*i/n
   p.block(x,y,f(x)+tall*.456,.162,.159,tall*.927,a,bulb(sun,.132))
   p.block(x,y,f(x)+tall*.923,.211,.202,.104,b,bulb(sun,.278))
   if i==n:break
   dx=(x2-x1)/n
   if stone and abs(z-z2)<.01:
    p.block(x+dx*.5,y,f(x)+tall*.357,dx-.154,.102,tall*.48,a,bulb(sun,.064))
    p.block(x+dx*.5,y,f(x)+tall*.356,dx-.36,.124,tall*.332,ash,bulb(sun,.051))
   if not stone:
    for j in range(1,5):
     u=x+dx*j/5;p.block(u,y,f(u)+tall*.367,.048,.07,tall*.618,red,bulb(amber,.123))
 def canopy(x,z,w,deep,h,n,up):
  # Column spacing controls placement of the timber joints, spandrels and lanterns.
  p.block(x,0,z+.044,w+.21,deep*2+.263,.148,wood,bulb(amber,.07))
  for s in [-1,1]:
   y=deep*s;run=w/n
   p.block(x,y,z+h-.23,w+.46,.322,.377,red,bulb(amber,.166))
   p.block(x,y+.17*s,z+h-.27,w+.41,.044,.044,gold,bulb(amber,.721))
   p.block(x,y,z+h-.55,w+.16,.19,.19,wood,bulb(amber,.107))
   for i in range(n+1):
    xx=x-w/2+run*i
    p.revolve(xx,y,[(z,.27),(z+.12,.276),(z+.216,.211),(z+.34,.183)],ash,bulb(sun,.237),N=8)
    p.revolve(xx,y,[(z+.32,.153),(z+h-.21,.128)],red,bulb(amber,.287),WOOD,N=10)
    for dz,dw,dh,a,amp in [(.35,.6,.129,wood,.061),(.25,1.07,.124,red,.189),(.106,1.345,.078,gold,.294),(.637,.478,.088,gold,.33)]:
     p.block(xx,y,z+h-dz,dw,.472,dh,a,bulb(amber,amp))
    if i<n:
     for u in [-1,1]:
      a=xx+(run if u==1 else 0)
      p.beam((a,y,z+h-.943),(a-u*.809,y,z+h-.379),.098,.14,wood,bulb(amber,.289))
    if i and i<n:lantern(p,xx,y+s*.334,z+h-.852,.946 if not up else .841)
  p.block(x,0,z+h-.091,w+.614,2*deep+.6,.26,darkred,bulb(amber,.045))
 def lattice(x,y,z,w,h,n):
  p.block(x,0,z+h*.5,w,y*2,h,wood,bulb(amber,.069))
  for s in [-1,1]:
   for i in range(n):
    width=w/n;a=x-w*.5+(i+.5)*width
    amp=random.choice([.073,.092,.142,.26,.51,1.55,1.98,2.53])
    p.block(a,y*s,z+h*.53,width-.124,.116,h*.807,cyan,bulb((1.,.549,.192),amp),GLASS)
    for k in (-1,0,1):p.block(a+k*width*.324,(y+.078)*s,z+h*.53,.044,.116,h*.815,wood,bulb(amber,.065))
    for k in range(4):p.block(a,(y+.118)*s,z+h*(.757+.042*k),width-.107,.033,.036,darkred,bulb(amber,.114))
   for dz in [.277,.703,.948]:p.block(x,(y+.128)*s,z+h*dz,w+.061,.184,.101,darkred,bulb(amber,.116))
  for s in (-1,1):
   for u in np.linspace(-y,y,10):p.block(x+w*.5*s,u,z+h*.5,.143,.132,h,red,bulb(amber,.135))
 p.section('04 · 青石栏板与沿廊',STONE)
 for s in [-1,1]:
  for (a,z),(b,z2) in zip(deck,deck[1:]):rail(a,b,8.261*s,z+.148,z2+.148,.95)
 p.section('05 · 木柱斗拱和窗棂',WOOD)
 for x in [-30.44,30.44]:
  canopy(x,7.705,17.28,5.924,3.83,6,False)
  lattice(x,3.336,7.77,17.02,3.714,16)
 canopy(0,10.296,32.67,5.96,4.04,10,False)
 lattice(0,3.319,10.34,32.513,3.887,30)
 canopy(0,14.894,27.221,4.976,3.639,8,True)
 lattice(0,3.767,14.91,27.159,3.567,26)
 for s in [-1,1]:
  rail(-14.4,14.4,5.817*s,15.19,15.19,.921,False)
  for x in (-30.44,30.44):
   rail(x-8.4,x+8.4,5.192*s,12.25,12.25,1.022,True)
 for s in [-1,1]:
  for x in (-18.69,18.69):
   for yy in [-4.5,4.5]:
    p.block(x+s*1.328,yy,11.39,.247,.251,4.971,red,bulb(amber,.235))
 p.section('06 · 筒瓦、翼角和正脊',CERAMIC)
 # Wide lower eave, hipped centre and two pyramidal kiosks.
 roof(p,0,0,14.258,34.228,14.21,1.75,27.788,.75,.92)
 roof(p,0,0,18.39,28.73,12.87,3.474,22.375,1.03,1.18)
 for s in (-1,1):
  x=30.44*s
  roof(p,x,0,11.37,20.13,14.03,1.32,15.92,.718,.9)
  p.block(x,0,12.601,17.96,10.52,.365,rock,bulb(amber,.13))
  for a in [-1,1]:
   for b in [-1,1]:p.revolve(x+2.985*a,b*3.159,[(12.76,.155),(15.911,.127)],red,bulb(amber,.26),WOOD,N=10)
   p.block(x,a*3.16,15.418,6.674,.36,.379,darkred,bulb(amber,.159))
  roof(p,x,0,15.427,9.28,9.26,2.67,0,1.026,1.14)
  roof(p,19.136*s,0,13.36,5.435,11.597,1.64,2.95,.61,.78)
  # Raised ridge corridor, stepped down between main hall and end pavilions.
  for xx,b,h in [(17.418,7.072,17.386),(23.63,5.27,15.796)]:
   for j in [-1,1]:
    p.block(s*xx,j*2.377,(h+11.894)*.5,b,.218,h-11.894,0x604332,bulb(amber,.064),WOOD)
    for u in np.linspace(-b/2,b/2,4):p.block(s*xx+u,j*2.546,(h+11.894)*.5,.169,.217,h-11.738,red,bulb(amber,.16),WOOD)
   roof(p,s*xx,0,h,b+.485,6.555,1.468,b-.37,.494,.83)
 return p
if __name__=='__main__':
 m=GLB();b=bridge()
 b.export(m,'安顺廊桥',oid='w842690147',use='bridge',floors=2,area=1429.6,detailText='桥长 81 米。按正面照片估计三跨、两个圆孔及上层楼阁比例，基础和照明为模拟。',key='0_0')
 publish(m,'anshun')
