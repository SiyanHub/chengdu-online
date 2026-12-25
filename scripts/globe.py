"""Chengdu New Century Global Center. The plaza faces Tianfu Avenue, to
the east. Local x points nearly north, local y points nearly west.
Conservation notes, sources and dimensional assumptions in research/global.md.
"""
from scholar import *
from conservation import revise,proof
from functools import lru_cache
import math
from signs import lettering
P=(-294.,-9799.);ROT=91.6*pi/180
KEY='0_-2';GC='r9109042';DOME='r19265450';LINK='r19265451'
DOC=['https://ricem.tongji.edu.cn/65/13/c25184a222483/page.htm','https://www.600496.com/News/detail/id/468',
 'https://www.architechcn.com/news-view-957.htm','https://www.openstreetmap.org/relation/9109042']
Y=-12.007
SHELL=37;SEAM=38;VAULT=39
FROST=0xE3E3DC; COVER=0xD4D5D1;SMOKE=0x5A6A71;MIST=0xAEB6B7
BICE=(.14,.385,1.);SAPPHIRE=(.083,.126,1.);ICE=(.643,.804,1.)
THR=34.026;TOPZ=122.
def survey():
 data={GC:proof(KEY,'doc','新世纪环球中心',122.,18,'同济大学资料采用主体约 100 米，建筑最高点 122 米。层数按地上部分。',kind='commercial',links=DOC),
 DOME:proof(KEY,'doc','环球中心 · 中央游艺区玻璃穹顶',99.9,0,'按海洋乐园穹顶高度。钢构施工高度与建筑标高口径有差异。',links=DOC),
 LINK:proof(KEY,'photo','环球中心 · 中庭拱顶连廊',73.6,0,'卫星图与入口高度比例估算。',links=DOC),
 'w1297696993':proof(KEY,'photo','环球中心 · 正门',76.52,0,'以外轮廓和入口层叠遮阳板照片估算。'),
 'w1300802573':proof(KEY,'doc','环球中心 · 酒店大堂',24.5,0,'拱厅侧幕墙最高约 24.5 米。',links=DOC)}
 revise(data)

@lru_cache(maxsize=1)
def registry():return {r[1]:r for r in stock(KEY)[0]}
class Global(Place):
 def __init__(self):
  super().__init__(*P,ROT,top(*P)-2.457)
  self.gdn=Garden(self)
 def g(self,id):return into(registry()[id][0],self)
def xform(i,x,d,z):
 if i==0:return x,Y-d,z
 if i==1:return d,Y+x,z
 if i==2:return -x,Y+d,z
 return -d,Y-x,z
def span(i):return 243.6 if i%2==0 else 198.6
def base(i):return span(i+1)
def uv(i):return pi*.5*i
def size(i):return 210.54 if i%2==0 else 171.973
def trim(x,lo=0.,hi=1.):return max(lo,min(x,hi))
def mix(a,b,t):return a+t*(b-a)
def easing(t):t=trim(t);return t*t*(3-2*t)
def blendpt(a,b,t):return tuple(mix(x,y,t)for x,y in zip(a,b))
def run(p,pt,color,light=BLANK,m=METAL):
 # Extrude a polyline with an arbitrary cross-section given as a list of rows.
 for a,b in zip(pt,pt[1:]):
  for k in range(len(a)-1):p.q(a[k],b[k],b[k+1],a[k+1],color,light,m)
@lru_cache(maxsize=256000)
def outer(i,t):
 # Control points on the four original outer edges of r9109042.
 if i==0:return (279.29*t+.31,-224.13-16.282*t*t-2.09*sin(pi*t)**2)
 if i==1:return (258.064+20.808*t*t+.732*sin(pi*t)**2,Y+t*228.08-.16)
 if i==2:return (-278.974*t-.845,195.095+18.77*abs(t)**3.12-1.373*t)
 return (-260.97-18.521*t*t-1.811*sin(pi*t)**2,Y-226.55*t-1.906)
def hline(i,t):
 # Higher at middle and upturned tips. Gentle trough roughly at 0.65.
 d=abs(t)
 peak=(122.,118.416,117.4,118.331)[i];lo=(98.45,100.622,97.84,99.91)[i]
 rel=.651 if i%2==0 else .588
 if d<=rel:return mix(peak,lo,easing(d/rel))
 rise=trim((d-rel)/(1-rel))
 return mix(lo,116.05,rise*rise*(1.76-.76*rise))
def drop(i,t):return 5.185+9.027*t*t
def intr(i,t,z=0):
 return xform(i,t*size(i),size(i+1),z)
def rpoint(i,t,depth=0.,dz=0.):
 x,y=outer(i,t);X,V,_=intr(i,t)
 return mix(x,X,depth),mix(y,V,depth),hline(i,t)-1.519*depth+dz
def outerpoint(i,t,z,off=0):
 # The top of the glass is inset from the measured eaves. The sharp triangular
 # returns follow the same diagonal as the outer corners.
 xt=t*span(i);H=hline(i,t)-drop(i,t)
 basept=xform(i,xt,base(i),z)
 u=trim((z-THR)/(H-THR))
 roof=rpoint(i,t,.21)
 q=blendpt(basept,roof,u)
 a=uv(i)
 return q[0]+sin(a)*off,q[1]-cos(a)*off,z
def angular(p,i,rng):
 n=172 if i%2==0 else 140
 tt=np.linspace(-1.,1.,n+1)
 bl=.55
 p.section(['东面 · 波浪挑檐','北面 · 波浪挑檐','西面 · 波浪挑檐','南面 · 波浪挑檐'][i],SEAM)
 for j,(a,b) in enumerate(zip(tt,tt[1:])):
  mid=(a+b)*.5
  def pt(v,u=0,dz=0.):return rpoint(i,v,u,dz)
  H=drop(i,mid)
  for k in range(4):
   u=k/4;v=(k+1)/4
   skylight=i==3 and -.18<mid<.342 and k!=0
   p.q(pt(a,u),pt(b,u),pt(b,v),pt(a,v),scaled(FROST,.989+rng.random()*.026) if not skylight else 0x697E86,bulb(ICE,.128 if skylight else .024),VAULT if skylight else SEAM)
  def val(t,w,z):return pt(t,w,-drop(i,t)*z)
  p.q(val(a,.21,1.014),val(b,.21,1.014),val(b,0,1),val(a,0,1),0xB0B1AC,bulb(ICE,.309),MARBLE)
  p.q(val(a,0,1),val(b,0,1),pt(b),pt(a),0x252E32,bulb(SAPPHIRE,.229),METAL)
  # 5 bright metal lips, with an exposed luminous recess between courses.
  for k in range(5):
   v0=(k+.014)/5;v1=(k+.722+.232*(k==4))/5
   c=0xE2E1DA if k%2==0 else 0xDBDBD6
   front=-.0059-k*.00126
   p.q(val(a,front,v1),val(b,front,v1),val(b,front,v0),val(a,front,v0),c,bulb(ICE,.253+.083*(k%2)),METAL)
   p.q(val(a,.005,v1),val(b,.005,v1),val(b,front,v1),val(a,front,v1),0x858B8B,bulb(ICE,.063),METAL)
   p.q(val(a,front,v0),val(b,front,v0),val(b,.004,v0),val(a,.004,v0),COVER,bulb(WHITE,.157),METAL)
   if k!=4:p.q(val(a,-.002,v1+.055),val(b,-.002,v1+.055),val(b,-.002,v1),val(a,-.002,v1),0x334464,bulb(SAPPHIRE if k in(0,3)else BICE,2.05),LED)
  h1=hline(i,a);h2=hline(i,b)
  p.q(pt(a,1,-.03),pt(b,1,-.03),pt(b,1,-1.831),pt(a,1,-1.831),MIST,bulb(ICE,.127),METAL)
  p.q(pt(a,1,-1.5),pt(b,1,-1.5),intr(i,b,-3),intr(i,a,-3),0x597481,bulb(ICE,.051),SHELL)
  for z in np.arange(14.11,min(h1,h2)-2.35,8.21):
   p.q(intr(i,a,z),intr(i,b,z),xform(i,size(i)*b,size(i+1)-.09,z+.27),xform(i,size(i)*a,size(i+1)-.09,z+.27),0x829199,bulb(WHITE,.09),METAL)
  # Additional raised seam at the transverse movement joint.
  if j%8==1:p.beam(pt(a,.011,.034),pt(a,.975,.034),.189,.146,COVER,bulb(WHITE,.073),METAL)
 p.section(['东立面','北立面','西立面','南立面'][i]+' · 外倾单元玻璃墙与开启扇')
 for j,(a,b) in enumerate(zip(tt,tt[1:])):
  A=hline(i,a)-drop(i,a);B=hline(i,b)-drop(i,b)
  def at(t,z,off=0):return outerpoint(i,t,z,off)
  h=3.939
  tmid=(a+b)*.5
  s=0
  for z in np.arange(THR-.018,max(A,B),h):
   a0=min(z,A);b0=min(z,B);a1=min(z+h,A);b1=min(z+h,B)
   if min(a1-a0,b1-b0)<.00001:
    if a1>a0+.00001:p.tri(at(a,a0),at(b,b0),at(a,a1),0x668992,bulb(BICE,.064),SHELL)
    if b1>b0+.00001:p.tri(at(a,a0),at(b,b0),at(b,b1),0x668992,bulb(BICE,.064),SHELL)
    continue
   # Deep blue outer triangular returns and a lighter centre. Credible colour
   # noise is on the glass panes, glazing divisions are independent of rooms.
   wing=(abs(tmid)-.454)*114.1>max(0.,z-THR)
   shade=rng.uniform(.944,1.056)
   lit=bulb(rng.choice(PALETTE),rng.uniform(.039,.335)) if rng.random()<.101 else bulb(ICE,.029)
   col=scaled(0x6B8D93,shade)
   corners=[at(a,a0),at(b,b0),at(b,b1),at(a,a1)]
   panel(p,*corners,col,lit,SHELL,(j%10)*.1,(j%10+1)*.1)
   s+=1
   if min(a1-a0,b1-b0)>.508:
    # Horizontal shadow reveal projects from the wall.
    p.q(at(a,z,.201),at(b,z,.201),at(b,z+.325,.201),at(a,z+.325,.201),0x293840,bulb(BLUE,.026),METAL)
    p.q(at(a,z+.321,.201),at(b,z+.321,.201),at(b,z+.323,-.017),at(a,z+.323,-.017),MIST,bulb(BICE,.312),METAL)
    if min(a1-a0,b1-b0)>2.78 and rng.random()<(.191 if wing else .152):
     u=mix(a,b,.052 if (j+s)%2==0 else .549)
     w=u+(b-a)*.385
     p.q(at(u,z+1.036,.458),at(w,z+1.036,.458),at(w,z+1.938,.062),at(u,z+1.938,.062),0x495C60,bulb(ICE,.026),GLASS)
     p.q(at(u,z+1.036,.01),at(w,z+1.036,.01),at(w,z+1.036,.458),at(u,z+1.036,.458),0x122731,m=0)
     for t in [u,w]:p.tri(at(t,z+1.036,.455),at(t,z+1.036,.006),at(t,z+1.937,.046),SMOKE,bulb(ICE,.053),METAL)
  if j%4==0:p.beam(at(a,THR,.075),at(a,A,.035),.119,.156,0x748991,bulb(ICE,.052),METAL)
def corners(p,i):
 k=(i+1)%4
 ha=hline(i,1)-drop(i,1);hb=hline(k,-1)-drop(k,-1)
 A=rpoint(i,1,.21,-drop(i,1));B=rpoint(k,-1,.21,-drop(k,-1))
 e=outerpoint(i,1,THR)
 # Close the small survey misclosures at the corners explicitly.
 p.tri(e,(*A[:2],ha),(*B[:2],hb),0x42626D,bulb(ICE,.11),GLASS)
 for t,s,id in [(0.,.21,0),(.21,1.,1)]:
  p.q(rpoint(i,1,t),rpoint(k,-1,t),rpoint(k,-1,s),rpoint(i,1,s),FROST,bulb(WHITE,.08),SEAM)
 p.q(rpoint(i,1,0),rpoint(k,-1,0),rpoint(k,-1,0,-drop(k,-1)),rpoint(i,1,0,-drop(i,1)),FROST,bulb(ICE,.283),METAL)
 p.q((*A[:2],ha),(*B[:2],hb),rpoint(k,-1,0,-drop(k,-1)),rpoint(i,1,0,-drop(i,1)),MIST,bulb(ICE,.21),METAL)
def envelope(p):
 rng=random.Random(160607)
 for i in range(4):angular(p,i,rng);corners(p,i)
 p.section('商业与办公基座 · 玻璃横窗和白色铝板')
 for i in range(4):
  # Continuous fourth band merges with the cantilever.
  W=span(i);D=base(i)
  def beam(z,r,h,c,l):p.block(*xform(i,0,D+.34,z),2*W+1.19,r,h,c,l,METAL,uv(i))
  for j,(z0,z1)in enumerate([(-5.75,6.64),(6.64,14.74),(14.74,21.17),(21.17,27.56),(27.56,THR)]):
   first=j<2
   for k in range(14):
    a=xform(i,W*(k/7-1),D,0)[:2];b=xform(i,W*((k+1)/7-1),D,0)[:2]
    screen(p,a,b,z0,z1,1,spacing=1.72,glass=0x315463 if not first else 0x536D72,sill=0,fin=.096 if first else .064,metal=0x87A1A8 if not first else MIST,night=.427 if first else .229,glow=.678 if first else .284,seed=i*1000+j*200+k,step=5)
   beam(z1-.818 if j else z1-.25,1.067,1.688 if j else .562,FROST,bulb(WHITE,.386 if j else .158))
   beam(z1-.013,1.427,.19,COVER,bulb(ICE,.75))
   beam(z1-1.836 if j else z1-.589,1.159,.167,SMOKE,bulb(WHITE,.092))
   if j:beam(z1-1.614,1.344,.156,FROST,bulb((.743,.897,1.),.766))
def identify(p):
 keys=[GC,DOME,LINK,'w795476485','w795476487','w1297695452','w1297695453','w1297695454','w1297695455','w1297696993','w1300802573']
 return keys+[o for o,r in registry().items() if o.startswith('c') and abs(r[8][0]-P[0])<310 and abs(r[8][1]-P[1])<303 and sh.box(-243.6,Y-198.6,243.6,Y+198.6).contains(into(r[0],p).centroid)]
def save(p):
 m=GLB()
 ids=identify(p)
 p.gdn.clear(0,Y,491,400);p.gdn.clear(-266,-77,55,94)
 p.export(m,'新世纪环球中心',span=122.,oid=GC,key=KEY,area=round(487.2*397.2),use='commercial',source='doc',floors=18,
  basis='资料 · 最高点 122 米',links=DOC,replaces=ids,
  detailText='按同济大学资料采用建筑最高点 122 米、地上 18 层，主体约 100 米，海洋乐园穹顶 99.9 米。拱厅最高约 24.5 米。结合正射影像、地图与照片估计各波峰、斜墙、开窗与出入口位置。面积是基座近似投影，装饰、照明及设备为示意。',**p.gdn.export())
 print('replaced',len(ids),np.round(np.ptp(p.v,axis=0),2),'vertices',len(p.v))
 publish(m,'globalcenter')
def build():
 survey()
 p=Global();envelope(p)
 from arcade import bowl
 bowl(p)
 from grandshell import eastern,shopping
 eastern(p);shopping(p)
 from concierge import lobby
 lobby(p)
 save(p)
if __name__=='__main__':build()
