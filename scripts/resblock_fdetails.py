"""Garden courtyards. Reusable relief, roof, lantern and porch geometry.

All widths and heights in local metres. Porch placements use the visible
free space in the game, without claiming actual entrance positions.
"""
from resblock_fbase import *
from shapely.ops import nearest_points

FRONTS_F={1:3,2:2,3:6,4:0,5:0,6:0,7:2,8:2,9:2,10:2,11:3,12:3,13:3,14:1,15:1,
          16:2,17:2,18:2,19:2,20:6,21:6,22:23,23:6,24:8}
WALKS=sh.union_all(list(LANES.values()))
TREES=sh.MultiPoint([(e,n)for _,e,n in ESTATE['trees']])
STATIC=sh.union_all([shape(TWO,i)for i in ESTATE['blocks']if i not in GHOSTS and i not in FRAGMENTS])

def bounds_f(f,left,right,a,b):
 return Polygon([f.p.geo(*f.xy(u,v))for u,v in ((left,a),(right,a),(right,b),(left,b))])

def doorway(f):
 # Leave the existing stems and sidewalks outside the projecting porch.
 # Tie-break toward the middle of the wall and a clear line to a path.
 candidates=[]
 for u in np.arange(-int((f.w/2-3.4)/.4),int((f.w/2-3.4)/.4)+1)*.4:
  zone=bounds_f(f,u-2.43,u+2.43,.04,2.23)
  pos=Point(f.p.geo(*f.xy(u,2.34)))
  hit=nearest_points(pos,WALKS)[1]
  course=LineString([pos,hit])
  if zone.intersects(STATIC)or course.intersects(STATIC):continue
  gap=zone.distance(TREES)
  clear=course.distance(TREES)
  if gap<.71 or clear<.49:continue
  value=min(clear,2.64)+min(gap,1.55)-.18*abs(u)-.1*course.length
  candidates.append((value,float(u),course))
 assert candidates,(f.p.no,f.w)
 _,u,course=max(candidates)
 return u,course
def lantern(f,u,v,z,lamp=True):
 p=f.p
 x,y=f.xy(u,v)
 f.box(u,v-.125,z+.013,.131,.238,.119,BRONZE,METAL)
 p.revolve(x,y,[(z-.24,.086),(z-.18,.147),(z-.141,.147)],BRONZE,m=METAL,N=6)
 p.revolve(x,y,[(z-.143,.107),(z+.141,.139)],0xffd997,bulb(TEA,1.57),LED,N=6)
 p.revolve(x,y,[(z+.135,.178),(z+.191,.17),(z+.271,.045),(z+.337,.026)],BRONZE,m=METAL,N=6)
 for i in range(6):
  a=i*pi/3
  p.q((x+.112*cos(a),y+.112*sin(a),z-.144),(x+.112*cos(a+.17),y+.112*sin(a+.17),z-.144),
      (x+.142*cos(a+.17),y+.142*sin(a+.17),z+.147),(x+.142*cos(a),y+.142*sin(a),z+.147),BRONZE,BLANK,METAL)
 if lamp:p.luminaire(x,y,z,3.871,.638,0)
def arch(f,u,v,z,rx,ry,t=.18,depth=.13,n=11,fill=None):
 """Extrados, soffit and wedge-shaped ashlar with a deeper keystone."""
 p=f.p
 for i in range(n):
  a,b=pi*i/n,pi*(i+1)/n
  lead=.038 if i==n//2 else 0.
  def q(a,t,d):return f.xyz(u+(rx+t)*cos(a),d,z+(ry+t)*sin(a))
  p.q(q(a,0,v-depth),q(b,0,v-depth),q(b,0,v+lead),q(a,0,v+lead),STONEWALL,BLANK,STONE)
  p.q(q(a-.001,t,v-.012),q(b+.001,t,v-.012),q(b+.001,0,v-.012),q(a-.001,0,v-.012),BRONZE,BLANK,STONE)
  c=(SILL,0xe3ceac,0xd2b491,0xf1dcbc)[(i*i+i*7+n//2)%4] if not lead else CREAM
  p.q(q(a+.006,t+lead,v+lead),q(b-.006,t+lead,v+lead),q(b-.006,0,v+lead),q(a+.006,0,v+lead),c,BLANK,STONE)
  if fill:
   p.tri(f.xyz(u,v-depth+.019,z),q(a,0,v-depth+.019),q(b,0,v-depth+.019),fill,bulb(TEA,.148),GLASS)
   if i and i%2:f.blade(u,z,u+rx*cos(a),z+ry*sin(a),.048,v-depth+.043,BRONZE,METAL)
def rough_stone(f,u,v,z,w,h,rows,cols):
 # Individually varied blocks provide shallow relief at eye level.
 rng=f.p.rng
 f.panel(u,v,z,w,h,0x705640,STONE)
 for j in range(rows):
  start=u-w*.5
  for i in range(cols):
   end=(u+w*.5 if i==cols-1 else u-w*.5+(i+1+rng.uniform(-.309,.309))*w/cols)
   tone=rng.choice((0xbb9b7b,0xb08a67,0xc1a585,0xa18466,0xb49d7f,0xa1795a))
   f.panel(.5*(start+end),v+rng.uniform(.022,.057),z+((j+.5)/rows-.5)*h,end-start-.025,h/rows-.022,tone,STONE)
   start=end
def clay_roof(f,width,depth,eave,top,detail=True):
 """Hipped clay roof. Model the main courses and hip rolls in 3D."""
 p=f.p;half=width*.5;d=depth*.5
 rise=top-eave
 crest=half-min(.79*d,.488*half)
 cap=min(.113,rise*.147)
 roof=top-cap
 assert roof>eave and crest>0
 a=f.xyz(-crest,0,roof);b=f.xyz(crest,0,roof)
 p.pipe(a,b,cap,0xc76a47,m=CERAMIC,N=8)
 for side in (-1,1):
  q=f.xyz
  # Parallel overlaps following the roof pitch. A few restrained colour
  # changes keep the red tiling legible at both dusk and rooftop distance.
  def row(t,s):
   return q(s*((1.-t)*half+t*crest),side*d*(1.-t),eave+(roof-eave)*t)
  k=max(3,round(d/(.392 if detail else .57)))
  for n in range(k):
   tone=(0xad5137,0xab4f36,0xb2573a,0xb15b40)[(n*n+3*n+p.no)%4]
   p.q(row(n/k,-1),row(n/k,1),row((n+1)/k,1),row((n+1)/k,-1),tone,BLANK,CERAMIC)
   if not detail or n==0:continue
   left,right=row(n/k,-1),row(n/k,1)
   p.q(left,right,(*right[:2],right[2]+.027),(*left[:2],left[2]+.027),0x713a2f,BLANK,CERAMIC)
  if detail:
   # Slim channel rolls terminate at the hip lines.
   count=max(4,round(width/.318))
   for j in range(1,count):
    x=(j/count-.5)*width
    t=min(.991,(half-abs(x))/(half-crest))-.009
    if t<.04:continue
    def rib(y,ds):return q(x+ds,side*d*(1-y),eave+(roof-eave)*y+.018)
    p.q(rib(0,-.027),rib(0,.027),rib(t,.027),rib(t,-.027),0xc36a48,BLANK,CERAMIC)
  extreme=q(side*crest,0,roof)
  p.tri(extreme,q(side*half,-d,eave),q(side*half,d,eave),0x9f4d35,BLANK,CERAMIC)
  for s in (-1,1):p.pipe(q(side*half,s*d,eave),extreme,cap*.71,0xbf6442,m=CERAMIC,N=6)
 f.box(0,0,eave-.095,width-.032,depth-.032,.186,DARKWOOD,WOOD)
 f.box(0,0,eave-.192,width-.382,depth-.363,.107,SILL,STONE)
def porch(f):
 p=f.p;z=f.foot()+.101
 for sign in (-1.,1.):
  u=sign*1.953
  f.box(u,.429,z+1.609,.816,.983,3.913,STONEWALL,STONE)
  rough_stone(f,u,.94,z+1.555,.811,2.91,11,2)
  f.box(u,.476,z+.056,1.019,1.083,.492,BRONZE,STONE)
  f.box(u,.462,z+2.6,.932,1.224,.219,DUNE,STONE)
  f.box(u,.462,z+3.173,.964,1.181,.276,SILL,STONE)
  lantern(f,u,1.237,z+1.952)
  f.panel(sign*.61,.153,z+1.231,1.221,2.482,0x385356,GLASS,bulb(TEA,.186))
  f.post(sign*1.34,.36,z+1.201,.328,.381,2.614,BRONZE,WOOD)
  f.panel(sign*.61,.187,z+.324,1.122,.444,DARKWOOD,WOOD)
  for x in (sign*.026,sign*.321,sign*.924,sign*1.176):
   f.box(x,.219,z+1.249,.046,.061,2.472,BRONZE,WOOD)
  for h in (.601,1.756,2.028):f.box(sign*.61,.235,z+h,1.197,.048,.053,BRONZE,WOOD)
  f.box(sign*.162,.318,z+1.271,.036,.052,.742,BRASS,METAL)
  for h in (.947,1.621):f.box(sign*.162,.265,z+h,.039,.155,.042,BRASS,METAL)
 f.box(0,.196,z+2.407,2.685,.182,.138,BRONZE,WOOD)
 arch(f,0,.461,z+2.462,1.209,.567,.175,.322,13,0x3f6169)
 f.box(0,.231,z+3.239,3.638,.392,.394,SAND,STONE)
 f.box(0,.931,z+3.337,4.926,2.025,.222,BRONZE,WOOD)
 f.box(0,.774,z-.331,4.618,1.644,.682,STONEWALL,STONE)
 f.box(0,1.563,z-.182,4.561,.579,.254,DUNE,STONE)
 clay_roof(f.span(0,4.985,.99),5.176,2.319,z+3.624,z+4.348,False)
 f.box(0,2.079,z+3.297,1.749,.131,.634,CANAL,CERAMIC)
 for h in (3.013,3.581):f.panel(0,2.157,z+h,1.628,.055,BRASS,METAL)
 f.print(str(p.no)+'幢',0,2.169,z+3.282,1.028,.322,CREAM,bulb(WARM,.83),643,.0,'serif',.015)
 for x in (-1.58,1.58):
  f.box(x,1.729,z+3.089,.129,.47,.495,DARKWOOD,WOOD)
  f.p.beam(f.xyz(x,.831,z+2.4),f.xyz(x,1.683,z+3.166),.104,.13,DARKWOOD,m=WOOD)
 p.luminaire(*f.xy(0,1.392),z+2.632,4.616,.712,0)
def lamps(rng):
 return bulb(rng.choice((WARM,TEA,NIGHT,WHITE,ICE)),rng.uniform(.082,.271)if rng.random()<.328 else rng.uniform(.002,.019))

def fanlight(f,u,z,w,v,light):
 film(f,u,v,z+1.467,w*.705,1.934,f.p.rng.choice(GLAZES),18,light)
 f.strip(u,v+.14,z+.437,w*.813,v+.16,.122,SILL,STONE)
 for s in (-1,1):
  f.post(u+s*w*.371,v+.061,z+1.476,w*.063,.14,2.066,BRONZE,WOOD)
 f.strip(u,v+.194,z+2.508,w*.86,v+.212,.148,DUNE,STONE)
def ground_storey(f,gate):
 p=f.p;t=p.lobby
 f.band(.221,.197,.426,0x765344,.206,STONE)
 f.band(t-.017,.261,.195,SILL,.273,STONE)
 n=max(1,round(f.w/3.927))
 for j in range(n):
  w=(f.w-.352)/n;u=(j+.5-n*.5)*w
  if gate is not None and abs(u-gate)<2.767+.469*w:continue
  if w<2:continue
  fanlight(f,u,max(-.424,min(f.foot(u,0)*.616,.147)),w,.143,bulb(TEA,.073 if j%3 else .139))
  if j%3==0 and w>3.3:
   x=u+.462*w
   f.post(x,.246,1.481,.321,.253,2.699,STONEWALL,STONE)
   f.panel(x,.271,1.689,.144,.671,SILL,CERAMIC)
   for y in (1.438,1.892):f.panel(x,.279,y,.131,.047,CANAL,CERAMIC)
 if gate is not None:porch(f.span(gate,5.42))
