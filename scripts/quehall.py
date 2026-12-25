"""Four-storey arcade at Sandaoyan. Photo proportions on an OSM footprint."""
from quetile import *
from quearch import *
import random
HALF=[2.064,6.124,10.27,11.503,15.668,19.703,21.212,25.12,29.054,30.732,33.7,36.52]
POSTS=[-v for v in HALF[::-1]]+HALF
POST_FOOT=DECK+.171
SECOND=DECK+4.661
T3=DECK+7.73;T4=DECK+9.92
REDLIT=(1.,.086,.03)
CHEST=0x5A231F
SIDE=7.546
SIL=0xAAA8A0
def post(p,x,y,z,top,r,portal=False,bracket=True):
 # Stone plinth, bell base, vermilion drum, hoops, bearing block and purlin seat.
 x0=r*1.44
 p.block(x,y,z+.072,2.1*x0,2.1*x0,.144,0x777974,bulb(WARM,.054),STONE)
 p.revolve(x,y,[(z+.124,r*1.404),(z+.229,r*1.349),(z+.251,r*1.21),(z+.317,r*1.27),(z+.39,r*1.087)],SIL,bulb(WARM,.081),STONE,12)
 p.revolve(x,y,[(z+.38,r),(top,r*.978)],COLUMN,bulb(REDLIT,.172 if not portal else .293),WOOD,18)
 for h,k in ((z+.418,1.06),(top-.452,1.062),(top-.34,1.06)):
  p.revolve(x,y,[(h-.024,r*k),(h+.032,r*k)],0xCE9046,bulb(WARM,.164),COPPER,12,caps=False)
 if not bracket:return
 for i,(w,d,h,c) in enumerate([(.452,.455,.168,PINE),(.785,.466,.125,PRETTY),(.612,.741,.127,PRETTY),(1.118,.512,.112,COLUMN)]):
  p.block(x,y,top-.22+i*.096,w*r*5,d*r*5,h,c,bulb(REDLIT,.171),WOOD)
 for s in (-1,1):
  p.beam((x+s*r*.68,y,top-r*2.08),(x+s*r*3.476,y,top+.016),r*.732,r*.634,PINE,bulb(WARM,.117),WOOD)
  p.block(x+s*r*2.29,y,top-r*.368,.173,.318,.185,OCHRE,bulb(WARM,.28),COPPER)
def sash(p,x,y,b,h,w,a,rng,bright=False,door=False):
 # Local x across the opening, facade looks along local -y.
 C=cos(a);S=sin(a)
 def base(u,v,z):return(x+C*u+S*v,y+S*u-C*v,b+z)
 def box(u,v,z,width,d,height,col,l=.08,m=WOOD):
  p.block(*base(u,v,z),width,d,height,col,bulb(WARM,l),m,a)
 t=min(.204,h*.123)
 sill=.118 if door else .489
 box(0.,.005,h/2,w,.226,h,FIR,.049)
 bottom=sill+.063
 deep=0x493534 if not bright else 0x79523C
 box(0,.122,(h+bottom-t)*.5,w-.151,.044,h-bottom-t,deep,rng.uniform(.042,.107)if not bright else rng.uniform(.25,.699),52)
 for u in (-1,1):box(u*(w-.077)*.5,.151,h/2,.122,.162,h+.017,PRETTY)
 box(0.,.147,sill*.45,w-.095,.141,sill*.868,0x7A352B,.089)
 for v in (sill,.784*h,h-.08):box(0,.191,v,w+.026,.157,.113,PRETTY)
 n=max(round(w/.688),1)
 for j in range(1,n):box(w*(j/n-.5),.186,(h+sill)*.5,.063,.078,h-sill,PINE)
 # Slim lattice in the upper fixed light. Measured openings stay separated.
 for i in range(n):
  u=w*((i+.5)/n-.5)
  spread=min(.19,.265*w/n)
  for d in (-1.,1.):
   box(u+spread*d,.182,h*.895,.038,.061,h*.19,PRETTY,.131)
   if h>1.91:box(u+.108*d,.178,(h*.784+sill)*.5,.024,.036,.784*h-sill,PRETTY,.145)
  box(u,.183,h*.892,w/n-.042,.039,.033,0xA25239,.182)
 if door:
  for s in (-1,1):box(.081*s,.244,.943,.028,.071,.366,BRONZE,.247,COPPER)
def stair(p,side,s):
 x0=35.621
 for i in range(4):
  dz=.15*(i+1)
  p.block((x0+(.5+3-i)*.264)*side,s*6.522,POST_FOOT+dz*.5,.283,1.864,dz,LIME,bulb(WARM,.072),STONE)
 p.block((x0-.337)*side,s*6.485,POST_FOOT+.298,.691,1.921,.596,LIME,bulb(WARM,.07),STONE)
def arcade(p,rng):
 p.section('下层 · 河畔廊柱与穿行车道')
 E=DECK+3.897
 # The soffit centre is recessed from the deep stone lintel. No shop boxes
 # behind the two rows of posts project into the vehicle passage.
 p.block(0,0,DECK+3.834,71.146,14.989,.396,CHEST,bulb(WARM,.093),WOOD)
 p.block(0,0,DECK+4.371,68.499,12.164,.532,CHALK,bulb(WARM,.092),STONE)
 for j,x in enumerate(POSTS):
  p.block(x,0,DECK+3.478,.231,14.964,.33,0x75241B,bulb(REDLIT,.168),WOOD)
  for s in (-1,1):
   post(p,x,s*SIDE,POST_FOOT,E,.187)
   if abs(x)<34.21:
    post(p,x,s*3.295,POST_FOOT,E-.309,.201,False,False)
    p.block(x,s*5.438,DECK+1.975,.254,.384,3.619,0xA3352C,bulb(REDLIT,.211),WOOD)
   if j%2:
    p.block(x,s*1.417,DECK+3.278,.271,.47,.092,0xCEB58E,bulb((1.,.771,.451),1.909),LED)
  if j%3==0:p.luminaire(x,0,DECK+2.61,4.6,.67)
 for s in (-1,1):
  y=SIDE*s
  for z,w,d,c,i in [(E-.107,.269,.298,PRETTY,.154),(E-.236,.293,.041,OCHRE,.36),(E+.081,.231,.079,PINE,.191)]:
   p.block(0,y,z,73.208,w,d,c,bulb(WARM,i),WOOD)
  p.block(0,s*3.258,DECK+3.36,72.343,.277,.366,PRETTY,bulb(REDLIT,.204),WOOD)
  p.block(0,s*4.327,DECK+1.933,69.935,1.894,3.535,CHALK,bulb(WARM,.096),STONE)
  p.block(0,s*3.337,DECK+.448,69.935,.141,.509,BLOCK,bulb(WARM,.065),STONE)
  p.block(0,s*5.27,DECK+.393,69.96,.196,.472,0x828377,bulb(WARM,.09),STONE)
  for j,(x0,x1) in enumerate(zip(POSTS[1:-2],POSTS[2:-1])):
   x=(x0+x1)*.5;w=x1-x0
   if w<2.54:continue
   sash(p,x,s*5.35,POST_FOOT,2.839,w-.269,0 if s<0 else pi,rng,j%4==1,j%3==1)
   p.block(x,s*5.524,DECK+3.233,w-.127,.186,.341,FIR,bulb(WARM,.081),WOOD)
   v=6.833*s
   p.pipe((x,v,DECK+3.219),(x,v,DECK+3.674),.023,PINE,N=5)
   p.revolve(x,v,[(DECK+3.01,.092),(DECK+3.073,.195),(DECK+3.179,.217),(DECK+3.269,.137)],0xE9B98E,bulb((1.,.611,.364),2.148),LED,10)
   p.revolve(x,v,[(DECK+3.255,.163),(DECK+3.312,.153)],PINE,bulb(WARM,.177),WOOD,10)
   if j%2==1:p.luminaire(x,v,DECK+2.35,4.03,.72)
  for x in (-32.114,0,32.114):
   p.block(x,s*3.333,DECK+3.217,3.343,.112,.047,0xE6A370,bulb(WARM,.954),LED)
 p.section('底层 · 中段挑檐与两翼')
 # Three sweeping spans pass over the lower peristyle, with staggered corners.
 wing(p,0,0,DECK+4.207,39.412,18.11,3.783,31.811,1.114,.585,skirt=True)
 for s in (-1.,1.):
  wing(p,s*27.506,0,DECK+4.119,20.07,17.91,3.774,17.5,1.13,.552,skirt=True)

def gateway(p,s,rng):
 p.section(('东北'if s>0 else '西南')+'桥门 · 题名与门户')
 A=pi*.5*s
 for side in (-1,1):
  for u in (3.305,5.619):
   post(p,s*37.258,u*side,POST_FOOT,DECK+5.394,.249,True)
  stair(p,s,side)
  sash(p,s*35.028,4.532*side,POST_FOOT,3.176,1.996,A,rng,True,True)
  sash(p,s*35.033,6.549*side,POST_FOOT+.6,2.66,1.971,A,rng,False,True)
  p.block(s*35,6.54*side,DECK+.472,.286,2.097,.623,SIL,BLANK,STONE)
 p.block(s*35.14,0,DECK+4.497,.558,10.933,1.786,CHALK,bulb(WARM,.216),STONE)
 for z,w,h in ((5.302,11.224,.271),(4.046,11.129,.532),(3.137,6.462,.238)):
  p.block(s*35.486,0,DECK+z,.435,w,h,PRETTY,bulb(REDLIT,.343),WOOD)
 p.block(s*35.504,0,DECK+3.508,.265,6.264,.628,PINE,bulb(WARM,.126),WOOD)
 for i in range(-9,10):
  p.block(s*35.665,.317*i,DECK+3.5,.121,.043,.583,0xA88759,bulb(WARM,.226),WOOD)
 for i in (-1,1):
  p.block(s*35.385,i*5.338,DECK+4.754,.656,.29,1.187,PRETTY,bulb(REDLIT,.274),WOOD)
  p.block(s*37.144,4.76*i,DECK+5.298,.36,.211,.572,PRETTY,bulb(WARM,.181),WOOD)
  if i==1:p.block(s*36.16,0.,DECK+5.329,2.632,11.649,.273,PRETTY,bulb(REDLIT,.223),WOOD)
  p.block(s*35.154,i*5.346,DECK+4.341,1.559,.384,2.058,CHALK,bulb(WARM,.243),STONE)
  p.luminaire(s*36.65,i*4.326,DECK+2.749,4.92,.974)
 p.block(s*35.727,0,DECK+4.735,.177,5.232,1.094,0xBC9E83,bulb(WARM,.26),WOOD)
 for k in range(-28,29):
  p.block(s*35.825,.092*k,DECK+4.737,.051,.033,1.069,PRETTY,bulb(REDLIT,.235),WOOD)
 letters(p,'鹊桥',35.864*s,0,DECK+4.609,3.253,1.061,0xF1B642,bulb(WARM,.762),COPPER,A,.119,'serif',800,.612)
 p.block(s*37.345,0,DECK+5.391,.326,12.643,.34,PRETTY,bulb(REDLIT,.255),WOOD)
 p.block(s*36.347,0,DECK+5.649,3.855,11.775,.36,0x5D2620,bulb(WARM,.17),WOOD)
 wing(p,s*35.617,0,DECK+5.728,15.303,6.265,1.594,10.998,1.135,a=A,gable=.27)
 # Raised porch of the second level, set back from the edge of the road.
 p.block(32.198*s,0,DECK+6.332,4.602,8.876,2.449,CHALK,bulb(WARM,.224),STONE)
 for j in (-1,1):
  sash(p,s*34.613,j*2.074,DECK+6.207,1.629,3.849,A,rng,False)
  sash(p,s*32.829,j*4.454,DECK+5.097,2.389,3.871,0 if j<0 else pi,rng,True,False)
  for X in [31.424,34.323]:
   post(p,X*s,j*4.154,DECK+5.283,DECK+8.057,.146)
 p.block(32.052*s,0,DECK+7.724,5.28,9.066,.486,PRETTY,bulb(WARM,.142),WOOD)
 wing(p,32.61*s,0,DECK+8.119,10.98,7.094,1.509,7.76,1.018,a=A,gable=.343)
def rail(p,x,y,z,w,d=.116,h=.941,a=0):
 C=cos(a);S=sin(a)
 def beam(t,Z,width,D,H,c=SIL):
  p.block(x+C*t,y+S*t,z+Z,width,D,H,c,bulb(WARM,.149),STONE,a)
 k=max(2,round(w/2.15))
 for i in range(k+1):
  t=(i/k-.5)*w
  beam(t,h*.503,d*1.153,d*1.184,h)
  beam(t,h,d*1.457,d*1.478,.076,CHALK)
 for H in (.202,.697,.858):beam(0,h*H,w,.105,.077,CHALK)
 for i in range(k*3):beam(((i+.5)/(k*3)-.5)*w,h*.43,.049,.071,h*.45)
def storey(p,rng):
 p.section('二层 · 回廊和临水望栏')
 p.block(0,0,SECOND-.161,65.147,11.66,.377,PINE,bulb(WARM,.113),WOOD)
 p.block(0,0,SECOND+.053,65.287,11.75,.134,0xB2AFA4,bulb(WARM,.167),STONE)
 E=DECK+7.527
 for s in (-1,1):
  Y=5.319*s
  rail(p,0,Y,SECOND+.103,62.22)
  p.block(0,Y,E-.214,61.805,.302,.267,PRETTY,bulb(REDLIT,.199),WOOD)
  p.block(0,Y,E-.402,61.783,.291,.105,OCHRE,bulb(WARM,.188),WOOD)
  p.block(0,Y,E-.523,61.673,.154,.159,PRETTY,bulb(REDLIT,.118),WOOD)
  for j,x in enumerate(POSTS[3:-3]):
   post(p,x,Y,SECOND+.115,E-.225,.149)
   if j%3==0:p.luminaire(x,Y,SECOND+1.41,4.61,.528)
 # Rear rooms and open span over the middle arch.
 p.block(0,0,E-.05,62.266,10.796,.309,PINE,bulb(WARM,.143),WOOD)
 for e in (-1,1):
  p.block(e*20.771,0,SECOND+1.385,21.185,7.348,2.674,CHALK,bulb(WARM,.167),STONE)
  for s in (-1,1):
   for i in range(5):
    sash(p,e*(12.27+i*4.153),s*3.753,SECOND+.122,2.243,3.764,0 if s<0 else pi,rng,i%3!=1,False)
   for t in np.linspace(10.38,31.17,6):
    p.block(e*t,s*3.807,SECOND+1.361,.272,.364,2.562,PRETTY,bulb(REDLIT,.251),WOOD)
  for i in (-1,1):
   sash(p,e*10.12,i*1.826,SECOND+.119,2.543,3.297,-pi*.5*e,rng,False,True)
  for j in (1,2,3):
   X=j*2.77*e
   p.block(X,0,DECK+7.163,.176,10.941,.217,PRETTY,bulb(REDLIT,.144),WOOD)
  p.block(e*10.394,0,T3-.168,.186,11.719,.401,COLUMN,bulb(REDLIT,.182),WOOD)
 wing(p,0,0,DECK+7.576,22.452,12.836,1.959,17.941,.798,gable=.325)
 for e in (-1,1):
  wing(p,e*20.172,0,DECK+7.716,21.673,13.078,2.342,17.363,1.126,cut=.53)

def attic(p,e,rng):
 x=e*20.156
 p.section(('东北'if e>0 else '西南')+'阁楼 · 重檐与十字脊')
 p.block(x,0,T3-.117,16.916,9.783,.589,PRETTY,bulb(REDLIT,.246),WOOD)
 p.block(x,0,T3+1.112,13.382,8.535,2.065,CHALK,bulb(WARM,.217),STONE)
 for s in (-1,1):
  for i in range(4):
   A=x+(i-1.5)*3.132
   sash(p,A,s*4.301,T3+.468,1.428,2.937,.0 if s<0 else pi,rng,i%3!=0)
  p.block(x,4.41*s,T3+1.796,13.855,.164,.197,CHEST,bulb(WARM,.119),WOOD)
  p.block(x,4.397*s,T3+1.895,13.877,.191,.052,OCHRE,bulb(WARM,.229),COPPER)
  for t in (-6.421,-3.347,0,3.347,6.421):
   post(p,x+t,4.508*s,T3+.193,T4-.219,.147,False,False)
  for i in [-1,1]:
   sash(p,x+s*6.737,i*1.67,T3+.374,1.629,3.161,pi*.5*s,rng,i==-1)
   post(p,x+s*6.789,3.501*i,T3+.132,T4-.227,.144)
  p.block(x+s*6.762,0,T3+1.83,.302,8.842,.227,PRETTY,bulb(REDLIT,.172),WOOD)
 p.block(x,0,T4-.119,13.594,9.126,.356,PRETTY,bulb(REDLIT,.186),WOOD)
 wing(p,x,0,DECK+9.901,14.98,10.591,1.881,10.495,.987,gable=.365,density=.91)
 # Raised cross-bay with white gables in both elevations.
 p.block(x,0,T4+1.173,5.416,7.525,2.39,CHALK,bulb(WARM,.201),STONE)
 for s in [-1,1]:
  q=3.874*s
  p.block(x,q,T4+1.347,5.531,.279,1.925,FIR,bulb(WARM,.082),WOOD)
  for t in [-1,1]:
   sash(p,x+t*1.197,q,T4+.251,1.667,2.09,0 if s<0 else pi,rng,False)
   post(p,x+t*2.251,s*4.103,T4+.041,T4+1.847,.16)
  p.block(x,4.176*s,T4+1.708,5.917,.263,.244,PRETTY,bulb(REDLIT,.186),WOOD)
  p.block(x,4.165*s,T4+1.524,5.901,.284,.069,OCHRE,bulb(WARM,.332),COPPER)
  sash(p,x+s*2.781,0,T4+.487,1.61,4.411,pi*.5*s,rng,False)
  p.block(x+s*2.855,0,T4+1.757,.242,7.915,.254,PRETTY,bulb(REDLIT,.142),WOOD)
  p.luminaire(x,4.643*s,T4+.832,4.461,.457)
 p.block(x,0,T4+1.974,5.878,8.416,.331,PRETTY,bulb(REDLIT,.179),WOOD)
 wing(p,x,0,DECK+11.974,10.366,7.763,1.906,7.38,1.187,gable=.589,a=pi*.5)
 wing(p,x,0,DECK+11.921,7.827,6.382,1.897,5.72,1.017,gable=.526)
 p.revolve(x,0,[(DECK+14.056,.132),(DECK+14.255,.112),(DECK+14.428,.043),(DECK+15.31,.018)],0x656A69,BLANK,METAL,7)
def hall(p):
 rng=random.Random(633)
 arcade(p,rng)
 storey(p,rng)
 for s in (-1,1):
  gateway(p,s,rng);attic(p,s,rng)
