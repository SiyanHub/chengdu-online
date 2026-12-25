"""Sandaoyan Queqiao. Three radial segmental arches on two short stone piers.
The 2018 side elevation controls the spacing of the red colonnade and raised bays.
"""
from queplot import *
from math import asin
SPACING=20.88
R=9.417
LIP=8.393
BASE=DECK-.393
CROWN=DECK-1.219
RISE=4.018
SPRING=CROWN-RISE
MASONRY=51
BLUE=bulb((.032,.191,1.),3.641)
def arch(p,x):
 D=(R*R+RISE*RISE)/(2.*RISE)
 phi=asin(R/D)
 def arc(t,y=0,dr=0.):return (x+(D+dr)*sin(t),y,CROWN-D+(D+dr)*cos(t))
 data0=np.linspace(-phi,phi,65)
 for a,b in zip(data0,data0[1:]):
  p.q(arc(a,-LIP),arc(b,-LIP),arc(b,LIP),arc(a,LIP),0x838077,bulb(INDIGO,.25),MASONRY)
  for e in (-LIP,LIP):
   A,B=arc(a,e),arc(b,e)
   p.q(A,B,(*B[:2],BASE),(*A[:2],BASE),ARCH,bulb(WARM,.075),MASONRY)
 # Independent radial stones. Slightly projecting springers and brick keys.
 for s in (-1.,1.):
  ts=np.linspace(-phi,phi,42)
  for k,(a,b) in enumerate(zip(ts,ts[1:])):
   h=.523 if k==20 else .413
   a+=.0009;b-=.0009
   v=[arc(a,(LIP+.042)*s,.02),arc(b,(LIP+.042)*s,.02),arc(b,(LIP+.042)*s,h),arc(a,(LIP+.042)*s,h)]
   p.q(*v,scaled(0xA19D96,(.911,.956,.981,.924)[k%4]),bulb(WARM,.081),STONE)
   if k==20:
    p.block(x,(LIP+.062)*s,CROWN+.349,.471,.095,.496,BLOCK,bulb(WARM,.073),STONE)
    p.ellipsoid(x,(LIP+.118)*s,CROWN+.308,.168,.058,.155,LIME,bulb(WARM,.209),STONE,9,5)
  p.strip([arc(t,(LIP+.082)*s,.096)for t in data0],.078,.093,0x606579,BLUE,LED)
  p.strip([arc(t,(LIP+.076)*s,.454)for t in data0],.053,.066,0xBDB9AF,bulb(INDIGO,.121),STONE)
  for delta in np.linspace(-phi*.77,phi*.77,5):
   a,b,c=arc(delta,s*LIP)
   p.luminaire(a,b+s*.916,c-.228,4.12,.69,2)
def abutment(p,s):
 x0=SPACING+R;end=40.79
 size=end-x0;x=(end+x0)*.5*s
 low=WATERZ-1.46
 # Dark recesses on both abutment faces. The road sits on the upper slab.
 p.block(x,0,(low+BASE)*.5,size,16.09,BASE-low,0x252927,bulb(INDIGO,.065),STONE)
 p.block(x0*s+s*.088,0,(low+BASE)*.5,.176,LIP*2,BASE-low,ARCH,bulb(INDIGO,.049),MASONRY)
 for e in (-1.,1.):
  y=(LIP-.201)*e
  bounds=sh.box(x0,low,end,BASE)
  for a in [32.27,36.127,39.092]:
   ax=a*s
   if a>38 and s<0:continue
   bounds-=sh.box(a-.679,DECK-3.477,a+.679,DECK-1.968)
   p.block(ax,(LIP+.087)*e,DECK-3.558,1.557,.379,.18,0xA5A396,BLANK,STONE)
   for i in range(5):p.block(ax-.536+.268*i,(LIP-.15)*e,DECK-2.7,.038,.029,1.601,0x414143,bulb(WARM,.064),METAL)
  p.extrude(bounds,-.209,.201,ARCH,bulb(WARM,.076),MASONRY,fn=lambda u,v,w:(u*s,y+e*w,v))
 p.block((end-.018)*s,0,(low+BASE)*.5,.066,LIP*2,BASE-low,ARCH,BLANK,MASONRY)
def piers(p):
 for j in [-1,0,1]:arch(p,j*SPACING)
 for e in [-1.,1.]:
  abutment(p,e)
  x=e*SPACING*.5;w=SPACING-2*R
  p.block(x,0,(WATERZ+BASE-.923)*.5,w,2.*LIP,BASE-WATERZ+.923,ARCH,BLANK,MASONRY)
  p.block(x,0,(WATERZ+SPRING-.653)*.5,w+.096,2*LIP+.086,SPRING-WATERZ+.653,0xA7A191,bulb(INDIGO,.076),STONE)
  for s in [-1,1]:
   p.revolve(x,(LIP-.336)*s,[(WATERZ-.43,1.242),(WATERZ+.772,1.225),(WATERZ+1.451,1.133),(SPRING-.122,1.069)],0xA4A093,bulb(INDIGO,.091),STONE,16)
   p.revolve(x,(LIP-.341)*s,[(SPRING-.24,1.177),(SPRING-.137,1.183),(SPRING,1.029)],0x908E82,bulb(INDIGO,.14),STONE,16)
   p.beam((x-w*.5,s*(LIP+.083),SPRING+.1),(x+w*.5,s*(LIP+.083),SPRING+.1),.091,.102,0x4A6383,BLUE,LED)
def fence(p,points,color=0xA59F91,w=.201,h=1.056,scale=1.0):
 arr=np.asarray(points)
 for j,(x,y,z)in enumerate(arr):
  p.block(x,y,z+h*.5,w,w,h+.093,color,bulb(WARM,.083),STONE)
  p.block(x,y,z+.123,w*1.51,w*1.51,.289,0x908D82,bulb(WARM,.072),STONE)
  p.block(x,y,z+h+.036,w*1.142,w*1.142,.146,0xB7B3A7,bulb(WARM,.113),STONE)
 for dz,f in [(.623,.097),(.895,.145)]:
  p.strip(arr+[0,0,h*dz],w*.821,f*scale,color,bulb(WARM,.117),STONE)
def mainspan(p):
 p.section('三孔石拱 · 拱圈与分水墩')
 piers(p)
 p.section('石栏、挑台与通车孔')
 p.block(0,0,DECK-.212,81.58,LIP*2,.402,0x797570,bulb(WARM,.061),STONE)
 p.block(0,0,DECK-.024,81.58,6.22,.048,0x606263,BLANK,49)
 for e in (-1.,1.):
  p.block(0,5.868*e,DECK+.077,81.615,5.565,.189,0xB7B1A6,bulb(WARM,.108),MARBLE)
  p.block(0,e*3.18,DECK+.125,81.59,.222,.169,LIME,bulb(WARM,.171),STONE)
  p.block(0,e*8.494,DECK-.074,81.645,.412,.389,0xBEB7A7,bulb(WARM,.081),STONE)
  p.block(0,8.715*e,DECK-.206,81.621,.099,.088,0xC7A978,bulb(WARM,2.543),LED)
  fence(p,[(x,e*8.403,DECK+.174)for x in np.linspace(-40.76,40.76,43)])
  p.luminaire(0,8.893*e,DECK+.35,11,.597)
def approaches(p):
 # Ease both road profiles from the regional DEM to the raised horizontal hall.
 for s in (-1,1):
  p.section('临河引道与条石护栏')
  far=67.2 if s>0 else 72.6
  line=p.lines['w1149685187' if s>0 else 'w1149685188']
  def pt(x,j,dy=0):
   y0=sh.intersection(sh.LineString([(x*s,-18),(x*s,18)]),line)
   r=smooth((x-40.79)/(far-40.79))
   v=float(y0.y)if not y0.is_empty else 0.
   origin=v*r
   wd=(3.128+(5.548-3.128)*r)
   out=8.646+(6.967-8.646)*r
   y=origin+(-out,-wd,wd,out)[j]
   z=DECK*(1-r)+(p.surface(s*x,y)+.124)*r
   return x*s,y,z+dy
  a=np.linspace(40.79,far,22)
  back=[]
  for j in (0,1,2):
   offset=.0 if j==1 else .174
   left=np.array([pt(x,j,offset)for x in a])
   right=np.array([pt(x,j+1,offset)for x in a])
   if j==1:
    p.loft([left,right],0x656567,BLANK,49)
    for q in (left,right):p.loft([q,q+[0,0,.174]],0xA19684,BLANK,STONE)
   else:
    p.loft([left,right],0xB5AA99,bulb(WARM,.092),MARBLE)
    q=left if not j else right
    Z=sitegrade(p,q[:,:2],-.25)
    p.loft([q,np.c_[q[:,:2],Z]],ARCH,BLANK,MASONRY)
    p.strip(q-[0,0,.265],.109,.091,0xB6A984,bulb(WARM,1.734),LED)
    fence(p,q[:18:2],w=.182)
    for k in (4,12):
     x,y,z=q[k]
     p.luminaire(x,y,z+.4,8.19,.434)
 p.gdn.clear(0,0,146,19.468)
