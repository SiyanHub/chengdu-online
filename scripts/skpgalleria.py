"""Two basement levels, the open-air gallery and its garden bridges.
Mapped coordinates of stair axes govern circulation, while the landings,
fascias and perforated screens follow built photographs.
"""
from skpbase import *
from skp import sidewall
def flights(p,a,b,z0,z1,w=7.21,stairs=True,shade=TILE,channels=1,glass=True):
 # Fractional landings distribute a flight's run in the image plane. Both
 # endpoints stay exact even for the walkway fans at the west entrance.
 if z0>z1:a,b,z0,z1=b,a,z1,z0
 t,d=step(a,b);r=z1-z0
 def at(u,v,h):return (*axis(*a,t,u,v),h)
 if r<.18:stairs=False
 if not stairs:
  g=sh.Polygon([axis(*a,t,u,v)for u,v in [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]])
  p.extrude(g,-.777,0,shade,bulb(WHITE,.312),MARBLE,fn=lambda x,y,z:(x,y,z+z0+((y-a[1])*cos(t)-(x-a[0])*sin(t))/d*r))
  P=[(0.,z0),(d,z1)]
 else:
  n=max(1,round(r/.158))
  cnt=max(1,ceil(n/15))
  length=min(d*.386/max(cnt,2),1.83)
  start=min(.6,d*.052);foot=d-2*start-length*(cnt-1)
  rise=r/n;run=foot/n
  P=[(0,z0),(start,z0)]
  rect(p,*a,t,0,start*.5,z0-.341,w,start,.683,shade,bulb(WHITE,.38),MARBLE)
  s=start;last=0.
  for j in range(cnt):
   K=round(n*(j+1)/cnt)-int(last)
   v0=last*rise+z0
   for k in range(K):
    z=v0+(k+1)*rise
    E=run*(k+.5)+s
    rect(p,*a,t,0,E,z-.255,w,run+.002,.518,shade,bulb(WHITE,.121),MARBLE)
    if k%4==K%4-1 or k==K-1:
     rect(p,*a,t,0,E-run*.5-.018,z-.043,w,.041,.026,ALABASTER,bulb(TAN,.927),LED)
   last+=K
   h=last*rise+z0
   p.beam(at(0,s,v0-.612),at(0,s+run*K,h-.612),w,.733,0xA28E73,bulb(TAN,.624),METAL)
   P.append((s+run*K,h))
   D=length if j<cnt-1 else start
   rect(p,*a,t,0,s+run*K+D*.5,h-.473,w,D,.956,TILE,bulb(WHITE,.174),MARBLE)
   s+=D+run*K;P.append((s,h))
 if not channels:return
 for j in range(channels+1):
  u=(j/channels-.5)*w
  g=np.array([at(u,v,h)for v,h in P])
  if j in(0,channels):
   # Shallow carved kerb and continuous handrail.
   p.strip(g-[0.,0.,.11],.232,.599,ALABASTER,bulb(WHITE,.42),STONE)
   if glass:p.loft([g+[0,0,.147],g+[0,0,1.063]],0x9FADAE,bulb(TAN,.336),46)
   else:p.strip(g+[0,0,.599],.142,.924,0xC2BAA6,bulb(WHITE,.253),MARBLE)
   p.strip(g+[0,0,1.08],.205,.147,BRONZE,bulb(WHITE,.441),METAL)
   p.strip(g+[0,0,.24],.273,.071,ALABASTER,bulb(TAN,1.735),LED)
   p.strip(g-[0,0,.443],.268,.062,0xF0DDAC,bulb(TAN,.96),LED)
  else:
   p.line(g+[0,0,1.01],.044,0x989287,bulb(TAN,.413),METAL,N=6)
   p.line(g+[0,0,.579],.034,BRONZE,bulb(TAN,.153),METAL,N=6)
   for v in np.linspace(.318,d-.318,max(2,ceil(d/1.93))):
    h=np.interp(v,*np.asarray(P).T)
    p.block(*at(u,v,h+.492),.074,.074,1.082,0x827364,bulb(WHITE,.206),METAL)
  if j in(0,channels):
   for v in np.arange(2,d,7.721):
    p.luminaire(*at(u,v,np.interp(v,*np.asarray(P).T)+.421),6.42,.314)
def land(p,g,t,low,c=TILE,l=.227):
 flat(p,g,t,c,bulb(WHITE,l),MARBLE)
 if low is not None:lift(p,g,low,t,0x9C805D,bulb(TAN,.243),LACE)
 terrace(p,g,t+.025,.144,.298,ALABASTER,bulb(WHITE,.564),MARBLE)
def voids(p,roofs):
 # Opening shape in plan narrows towards the centre and flares out
 # toward the rounded gallery nose.
 wells=[]
 for x in [-161.34,-101.05,-35.73,28.39]:
  for s in [-1,1]:
   if -56<x<-11 and s>0:continue
   dx=14.7 if x<-75 else 11.219
   X=17.5 if x<-75 else 18.444
   y=-723.136+s*25.124
   q=sh.Polygon([(x+s*xx,y+v*s) for xx,v in [(-X,3.57),(-dx,-4.814),(dx,-4.814),(X,3.57)]])
   wells.append(q.buffer(-1.339,quad_segs=2).buffer(1.51,quad_segs=5))
 for x in [-66.,-4.34]:
  wells.append(rnd(x-3.,-743.112,x+3.,-702.46,2.498))
 for j,q in enumerate(wells):
  lift(p,q,L2,L1+.298,0x715746,bulb(TAN,.155),LACE)
  terrace(p,q,L1-.77,.326,.237,0x7F6E55,bulb(WHITE,.369),METAL)
  terrace(p,q,L1-1.055,.188,.106,ALABASTER,bulb(AMBER,1.28),LED)
  for px in np.arange(0,q.exterior.length,1.365):
   xx,yy=q.exterior.interpolate(px).coords[0]
   p.block(xx,yy,L1-.319,.103,.109,1.263,BRONZE,bulb(TAN,.306),METAL)
   if abs(sin(px*.732))>.31:
    p.ellipsoid(xx,yy,L1+.044,.409,.377,.259+.202*cos(px*.732)**2,0x536537,bulb(WHITE,.077),FOLIAGE,6,4)
  for w,h,d,c,l in [(.499,.358,.49,0x746350,.291),(.631,.432,.108,0xC7C1B5,.68),(.728,.219,.07,0xD6C9A8,1.501)]:
   terrace(p,q,L1+h,w,d,c,bulb(TAN,l),METAL)
  sidewalk(p,q.boundary,L1+.312,h=.841)
  # Lower floor band and tilted storefront.
  band=q.buffer(-.264)
  flat(p,band,L2+.04,0x60574D,bulb(TAN,.343),MARBLE)
  flat(p,q-band,L2+.071,0xCCA970,bulb(TAN,1.337),STONE)
  for k in np.arange(0,q.exterior.length,8.152):
   x,y=q.exterior.interpolate(k).coords[0]
   p.luminaire(x,y,L1+.174,4.381,.428)
   p.luminaire(x,y,L2+1.443,6.03,.84)
 return sh.union_all(wells)
def lantern(p,x,y,z,h):
 r=.182
 p.revolve(x,y,[(z,.699),(z+.489,.69),(z+.61,.396),(z+.738,.207),(z+h*.866,r),(z+h,.311)],0xBF9665,bulb(TAN,.419),COPPER,12)
 p.revolve(x,y,[(z+h-.812,.329),(z+h-.122,1.375),(z+h+.113,1.484),(z+h+.221,1.559)],0xB69666,bulb(TAN,.749),METAL,22)
 p.revolve(x,y,[(z+h-.733,.551),(z+h-.266,1.337)],0xF2D791,bulb(TAN,3.066),LED,20)
 for k in angles(9):p.beam(xy(x,y,.433,k,z+h-.961),xy(x,y,1.391,k,z+h-.09),.108,.092,GOLD,bulb(TAN,.432),METAL)
 p.luminaire(x,y,z+1.539,h*1.683,1.13)
def entry(m,p):
 # The square oculus is an OSM multipolygon, including the inner well.
 q=max(sh.get_parts(p.g(SOUTH)),key=lambda g:g.area)
 o=Place(*P,ROT,p.elev)
 o.section('中庭 · 方井与中空顶篷')
 g=sh.Polygon(q.exterior);hole=sh.Polygon(q.interiors[0])
 x,y=g.centroid.coords[0];z=L1+5.481
 for u in [-10.472,10.472]:
  for v in [-10.472,10.472]:
   o.block(x+u,y+v,(z+L1)*.5,.435,.459,z-L1,GOLD,bulb(TAN,.586),METAL)
   o.block(x+u,y+v,L1+.325,.645,.662,.661,ALABASTER,bulb(WHITE,.581),MARBLE)
 for E in [-1,1]:
  o.block(x,y+E*9.05,L1+2.74,19.423,.249,5.57,ALABASTER,bulb(TAN,.66),STONE)
  o.block(x,y+E*9.19,L1+2.138,15.6,.061,3.91,BRONZE,bulb(TAN,.123),LACE)
  screen(o,(x+E*10.14,y+E*10.53),(x-E*10.14,y+E*10.53),L1,z,1,spacing=1.5,glass=0x41555E,night=.068,glow=.173,sill=.117,rib=.08)
  # Falling water panel inside the dark frame facing the approach.
  a0=(x-5.842*E,y+E*10.919);b0=(x+5.843*E,y+E*10.919)
  panel(o,(*a0,L1+.01),(*b0,L1+.01),(*b0,z-.244),(*a0,z-.244),0x38565B,bulb(ICE,.27),48)
  for s in [-1,1]:
   o.block(x+s*5.9,y+E*10.93,L1+2.482,.193,.327,5.078,0x6D5A44,bulb(TAN,.391),METAL)
  o.block(x,y+E*11.226,L1+.193,12.181,.948,.386,0x45494A,bulb(WHITE,.118),STONE)
  o.block(x,y+E*11.35,L1+.405,11.867,.932,.099,0x567485,bulb(ICE,.41),WATER)
  o.block(x,y+E*10.701,z-.346,20.618,.312,.698,BRONZE,bulb(TAN,.241),METAL)
  o.block(x,y+E*10.735,z-.748,20.625,.291,.067,ALABASTER,bulb(TAN,1.061),LED)
  letters(o,'成都 SKP',x,y+E*10.89,z-.348,3.494,.465,ALABASTER,bulb(WHITE,1.392),METAL,pi if E==1 else 0,.085)
 lift(o,g,z-.332,z+.18,0x735F45,bulb(AMBER,.587),METAL)
 flat(o,q,z-.311,0xDCC8A3,bulb(TAN,.817),METAL)
 outer=sh.get_coordinates(g)[:-1];inner=sh.get_coordinates(hole)[:-1]
 # Map every corner by its quadrant to the nearest corner in the other ring.
 inner=np.stack([inner[np.argmin(np.linalg.norm(inner-t,axis=1))]for t in outer])
 for k in range(4):
  A=outer[k];B=outer[(k+1)%4];U=inner[k];V=inner[(k+1)%4]
  for j in range(9):
   t=j/9;v=(j+1)/9
   def at(t,d):return (*blendpt(blendpt(A,B,t),blendpt(U,V,t),d),z+.186-1.362*d)
   o.q(at(t,0),at(v,0),at(v,1),at(t,1),0xC8B4A3,bulb(WHITE,.428),METAL)
   o.beam(at(t,0),at(t,1),.066,.051,0x927C6E,bulb(TAN,.261),METAL)
  o.beam((*U,z-1.2),(*V,z-1.2),.262,.482,BRONZE,bulb(TAN,.54),METAL)
 lift(o,hole,z-1.212,z-.301,0x917B5E,bulb(TAN,.583),METAL)
 o.section('中庭 · 穿层自动扶梯')
 for side in [-1,1]:
  A=(x-5.,y+side*1.337);B=(x+5.,y+side*1.337)
  flights(o,A,B,L2,L1,2.196,True,0x8A8A81)
  for e in [-1.,1.]:
   o.beam((A[0],A[1]+e*1.092,L2+1.121),(B[0],B[1]+e*1.092,L1+1.121),.236,.159,GRAPHITE,bulb(ICE,.083),METAL)
  o.luminaire(x,y+side*5.94,L1+1.539,7.36,1.17)
 flat(o,hole-sh.box(x-5.02,y-2.719,x+5.02,y+2.719),L1+.038,GRAPHITE,bulb(TAN,.174),MARBLE)
 for v in (-3.907,3.907):
  o.block(x,y+v,L1+.647,10.34,.193,1.277,BRONZE,bulb(TAN,.343),METAL)
 centre(o,x,y,L1)
 o.export(m,'成都 SKP · G 大道中庭',span=5.667,area=round(q.area,1),oid=SOUTH,key=KEY,replaces=[SOUTH],source='photo',use='commercial',basis='地图轮廓 · 位置与高度按照片推算',links=REFS,
  detailText='方形中庭使用地图的外圈和内圈。檐口高度相对于下沉广场计算，自动扶梯仅示意上下空间的连通关系。')
 return hole
def pods(p):
 # Round a pair of shop windows along the northern end, with visible
 # canopy seams and metallic ribs, as in opening photographs.
 for x,y,w,d,H in [(23.58,-717.16,14.852,15.91,5.322),(23.622,-733.59,14.877,11.373,5.297),(3.73,-723.171,4.72,3.804,3.669)]:
  if x<8:continue
  g=rnd(x-w/2,y-d/2,x+w/2,y+d/2,min(w,d)*.401)
  for r,h,c,l in [(.652,.188,TILE,.241),(.461,.376,0xBFB1A0,.49),(.056,H-.262,0x958A73,.623),(.317,H-.101,ALABASTER,.381),(.592,H+.113,0xD8D6CE,.418)]:
   q=g.buffer(r,quad_segs=2);flat(p,q,L1+h,c,bulb(TAN,l),MARBLE)
  lift(p,g,L1+.211,L1+H-.147,0x657880,bulb(TAN,.169),GLASS)
  for k in np.arange(0,g.exterior.length,1.136):
   X,Y=g.exterior.interpolate(k).coords[0]
   p.block(X,Y,L1+H*.5,.109,.122,H-.237,ALABASTER,bulb(WHITE,.464),METAL)
  for t in np.arange(.34,H+.11,.817):
   terrace(p,g,L1+t,.188,.089,ALABASTER,bulb(WHITE,.513),METAL)
  terrace(p,g.buffer(.571,quad_segs=2),L1+H+.157,.192,.349,0xDBD2BB,bulb(TAN,1.056),METAL)
  p.luminaire(x,y,L1+1.823,13.,1.061)
def overhead(p):
 # Green roof split by the transverse bridge at the south end of G Avenue.
 for j,(x0,x1)in enumerate([(-184.9,-134.28),(-127.74,-77.048)]):
  q=rnd(x0,-744.08,x1,-702.183,1.031)
  t=PL+.277
  for y in (-740.16,-706.25):
   for x in np.linspace(x0+2.4,x1-2.4,6):
    p.revolve(x,y,[(L1,.365),(t-.34,.316)],0xAE895C,bulb(TAN,.412),METAL,9)
    p.luminaire(x,y,L1+2.8,9.14,.946)
   for z,d,w,c,e in [(t-.58,.358,46,TILE,.385),(t-.924,.22,45.,0xEAC894,1.027)]:
    p.block((x0+x1)*.5,y,z,w,.762,d,c,bulb(TAN,e),METAL)
  # Two lantern bands run through the covered shopping street.
  for i in range(9):
   x=x0+1.88+(x1-x0-3.76)*i/8
   p.block(x,-723.144,t-1.083,.731,36.02,.286,ALABASTER,bulb(TAN,.733),METAL)
   if i%2:p.block(x,-723.145,t-1.253,.162,35.13,.117,ALABASTER,bulb(TAN,2.325),LED)
  flat(p,q,t,0xBBA89D,bulb(WHITE,.488),METAL,h=.848)
  turf=q.buffer(-3.459)
  flat(p,turf,t+.079,0x4F6238,bulb(WHITE,.062),LAWN)
  # Curved planting bands follow the green roof visible from the west steps.
  for a0,y0,k,ink in [(.111,-729.,.43,0x6B7431),(.893,-715.33,.691,0x4C5931),(.946,-714.68,.891,0x71733B)]:
   line=sh.LineString([(x0+x*1.16,y0+sin(x*.141+a0*8.)*5.92+cos(x*.883)*.157)for x in range(46)])
   flat(p,line.buffer(1.473*k)&turf,t+.091+a0*.009,ink,bulb(WHITE,.071),LAWN)
  for s,r,c in [(0,.286,GOLD),(-.43,.081,0x746156),(-3.38,.239,0xD1CBB5)]:
   terrace(p,q.buffer(s),t+.17,r,.284,c,bulb(TAN,.428),METAL)
  for x in range(1,12):
   for v in [-1,1]:
    p.block(x0+x*(x1-x0)/12,-723.131+v*19.364,t+.009,.051,2.803,.035,0x887769,bulb(TAN,.177),METAL)
  p.block((x0+x1)*.5,-722.94,t+.456,3.914,1.119,.922,MIST,bulb(WHITE,.197),METAL)
  p.block((x0+x1)*.5,-722.94,t+.959,4.02,1.331,.107,ALABASTER,bulb(WHITE,.271),STONE)
  for i in [-1,1]:
   for y in (-723.18,-735.345,-710.957):
    p.block((x0+x1)*.5+21.3*i,y,t+.164,.881,.842,.212,0xBBBEB1,bulb(TAN,.337),METAL)
 flights(p,(-134.31,-723.11),(-127.735,-723.11),PL+.277,PL+.277,41.82,False,channels=0)

def gatefold(p,x,y,sgn,desk=46.9):
 # The centre of the bronze facade dips to a suspended, curved media wall.
 # Plane the top edge but let both underside rails trace the same S-curve.
 def Q(u,v,z):return x+sgn*v,y+sgn*u,z
 def curve(t):return easing((abs(t)-.381)/.432)
 n=90
 def frame(t,d):
  r=curve(t)
  return Q(t*desk,1.719+d,PL-5.614+4.093*r),Q(t*desk,1.719+d,PL-.932),r
 p.section('南北端景 · 曲线灯箱与发光檐口')
 for j in range(n):
  t=j*2/n-1.;f=t+2/n
  A,B,left=frame(t,0);C,D,right=frame(f,0)
  z0=PL-.036;z1=PL-.928
  c=0xC6C5B9
  def v(r,z,off=1.886):return Q(r*desk,off,z)
  p.q(v(t,z0),v(f,z0),v(f,z1),v(t,z1),c,bulb(WHITE,.728),MARBLE)
  p.q(v(t,z0),v(f,z0),v(f,z0,.01),v(t,z0,.01),TILE,bulb(WHITE,.453),MARBLE)
  if abs((t+f)*.5)<.624:
   panel(p,A,C,D,B,ALABASTER,bulb(WHITE,.541),PLEIN,(t+.624)/1.248,(f+.624)/1.248)
  else:
   p.q(A,C,D,B,0x4E4545,bulb(WHITE,.217),LACE)
  p.q(v(t,A[2]),v(f,C[2]),v(f,C[2]-1.012),v(t,A[2]-1.012),ALABASTER,bulb(WHITE,.973),METAL)
  p.q(v(t,A[2]-1.012),v(f,C[2]-1.012),v(f,C[2]-1.012,.015),v(t,A[2]-1.012,.015),GOLD,bulb(TAN,.322),METAL)
  p.beam(A,C,.411,.204,0x795B49,bulb(TAN,.415),METAL)
  p.beam(v(t,A[2]-.947),v(f,C[2]-.947),.249,.107,ALABASTER,bulb(WHITE,1.704),LED)
  # Curved jambs of the colonnade at the base.
  h1=PL-7.113-4.491*easing((abs(t)-.388)/.201)+4.416*easing((abs(t)-.768)/.176)
  h2=PL-7.113-4.491*easing((abs(f)-.388)/.201)+4.416*easing((abs(f)-.768)/.176)
  p.beam(v(t,h1,1.143),v(f,h2,1.143),.487,.371,TILE,bulb(WHITE,.673),METAL)
  p.beam(v(t,h1+.231,1.117),v(f,h2+.231,1.117),.232,.096,GOLD,bulb(AMBER,1.389),LED)
  p.q(v(t,L2,.989),v(f,L2,.989),v(f,h2,.989),v(t,h1,.989),0x565F61,bulb(TAN,.29),GLASS)
  p.q(v(t,h1,.97),v(f,h2,.97),v(f,C[2]-1.002,.97),v(t,A[2]-1.002,.97),0x634C41,bulb(TAN,.268),LACE)
  if j%7==0:p.luminaire(*Q(t*desk,2.91,L2+1.551),8.11,.741)
def galleries(p,deck,well):
 # Two promenades at B1 with freestanding glass bays, stairs and commercial signage.
 p.section('G 大道 · 玻璃店面与格栅')
 for score,side in enumerate([-1,1]):
  for j in range(4):
   b=-163.397+63.43*j
   x0,x1=b-27.3,b+27.3
   y=-755.01 if side==-1 else -691.024
   if j==2 and side==1:continue
   for panelNo in range(4):
    x=x0+(panelNo+.5)*13.65
    y0=y-side*.098
    a=(x-side*6.56,y0);b1=(x+side*6.56,y0)
    p.block(x,y,L1+2.98,13.61,.504,5.969,BRICK,bulb(TAN,.367),LACE)
    a=(a[0],y-side*.29);b1=(b1[0],y-side*.29)
    screen(p,a,b1,L1+.086,PL-1.043,1,spacing=1.856,glass=0x515B65,night=.321,glow=.499,seed=112*j+panelNo+score*89,sill=.326)
    p.block(x,y-side*.349,PL-1.061,13.4,.468,.725,0x47382E,bulb(TAN,.246),METAL)
    p.block(x,y-side*.546,PL-1.392,13.349,.183,.073,ALABASTER,bulb(WHITE,1.311),LED)
    p.luminaire(x,y-side*1.51,L1+2.375,8.88,.788)
    # Simple aluminium bracket at the front corner of each shop.
    for s in (-1,1):
     p.block(x+s*6.573,y-side*.511,L1+2.791,.165,.687,5.61,BRONZE,bulb(TAN,.573),METAL)
   p.block((x0+x1)*.5,y-side*.451,PL-.42,x1-x0+.264,1.533,.831,TILE,bulb(WHITE,.499),MARBLE)
   p.block((x0+x1)*.5,y-side*1.19,PL-.769,x1-x0+.246,.212,.182,0x8E6E55,bulb(TAN,.357),METAL)
   letters(p,'G AVENUE',(x0+x1)*.5,y-side*1.256,PL-.362,4.169,.536,0x6D5442,bulb(WHITE,1.072),METAL,0 if side>0 else pi,.077,tol=.009)
def canyon(p):
 p.section('下沉庭院 · 四组空中花园与过街步道')
 # The east and west walks sit on narrower planted parallel roofs. The main
 # west stair leads from the avenue down through one of these slots.
 gardens=[]
 for east in [True,False]:
  A,B=(-788.931,-755.111) if east else (-690.914,-651.119)
  for j,k in enumerate([32442,32443,32446,32447]):
   x=(-161.177,-101.159,-36.644,28.527)[j]
   # Middle bridge centre directions run to opposite edge.
   if j==2 and not east:
    from skpfold import lawnfan
    lawnfan(p)
    p.used.update([32434,32435,32455,32457])
    continue
   # Resolve the actual grid stations first, to avoid overlap at bridge ends.
   xL,xR=[(-186.222,-135.991),(-126.118,-72.733),(-63.607,-10.679),(-1.146,49.863)][j]
   g=rnd(xL,A,xR,B,2.973)
   land(p,g,PL,None,0x9E948A)
   sidewall(p,g,doors=True)
   if east:
    walk=path(p.path(k).coords,2.741)
    h=32451-j
    u,v=p.path(h).coords[0],p.path(h).coords[-1]
    z0=PL
    # Join to exactly the rounded perimeter.
    stop=(v[0],-800.791)
    flights(p,(u[0],A+.116),stop,z0,PL,6.392,False)
    root=sh.box(x-3.27,A-1,x+3.27,A+8.056)
   else:
    links=(32452,32454,None,32467)
    h=links[j];u,v=p.path(h).coords[0],p.path(h).coords[-1]
    root=sh.box(x-3.182,A-2,x+3.183,A+11.495)
    walk=path([(xL+3.47,A+3.56),(xL+6.7,B-8.374),(x-5.,B-4),(xR-5.11,B-6.01),(xR-3.74,A+5.03),(x,A+7.),(xL+3.47,A+3.56)],3.261)
    if j==3:
     walk=walk|path(p.path(32465).coords,2.431)|path(p.path(32466).coords,2.329)
   # Short curved bridge over the promenade, with flowing eaves.
   xcross=x
   y0=B if east else A;y1=(-743.32 if east else -702.432) if j<2 else (-749.737 if east else -696.83)
   stop=PL+.266 if j<2 else PL-.23
   flights(p,(xcross,y0-.128 if east else y0+.128),(xcross,y1),PL,stop,6.296,False)
   if j>=2:
    # Close the balcony return above the shop window. Handrails meet the edge.
    sidewalk(p,sh.LineString([(xcross-3.117,y1),(xcross+3.117,y1)]),stop)
    p.block(xcross,y1,stop-.468,6.461,.193,.926,TILE,bulb(WHITE,.419),METAL)
    p.block(xcross,y1,stop-.857,6.473,.221,.123,GOLD,bulb(TAN,1.32),LED)
   if j>=2:
    # Canopies projecting above the gallery.
    y0,y1=(y1,y0)if y1<y0 else(y0,y1)
    for e in [-1,1]:
     p.block(xcross+e*2.776,(y1+y0)*.5,PL-.181,.24,y1-y0,.448,GOLD,bulb(TAN,.311),METAL)
     p.block(xcross+e*2.81,y0+.91 if east else y1-.91,L1+3.05,.423,.403,6.124,BRONZE,bulb(TAN,.451),METAL)
   belt=g.buffer(-2.443,quad_segs=4)
   beds=((belt-walk)-root).buffer(-.719,quad_segs=3).buffer(.72,quad_segs=3)
   beds=sh.union_all([q for q in sh.get_parts(beds) if q.area>11.2])
   p.bed(beds,PL+.121,seed=700+j+31*east,h=.848,coverage=.024,clr=0x536638)
   openings=sh.union_all([root,sh.box(x-3.336,B-2.,x+3.331,B+2.)])
   sidewalk(p,g.boundary,PL,cut=openings)
   # Coping and warm light wash along the garden path.
   if not east:
    flights(p,(x,B-.228),(x,-643.742),PL,PL,7.203,False)
   walk=(walk&g)-beds
   flat(p,walk,PL+.061,0xD1CBBF,bulb(WHITE,.398),MARBLE)
   gardens.append(g)
 # Mark underpasses using real cross-street stations. The east and west cuts
 # meet the ends of G Avenue at the lower level.
 for x,kk in [(-195.614,[32406,32409,32411,32413]),(57.843,[32461,32469,32471,32473])]:
  a,b,c,d=[p.path(k)for k in kk];ycenter=(b.coords[-1][1]+c.coords[0][1])*.5
  for s in [-1,1]:
   v0=ycenter+s*4.471;v2=ycenter+s*22.45
   flights(p,(x,v0),(x,v2),L2,L1,10.263,True,TILE,2)
   y3=-756.01 if s<0 else -691.164
   flights(p,(x,v2),(x,y3),L1,L1,10.256,False,channels=0)
   y4=-800.641 if s<0 else -643.646
   flights(p,(x,y3),(x,y4),L1,PL,10.264,True,0xBAAEA0,2)
def court(m,p):
 p.section('G 大道 · 天井和深灰分格铺地')
 opening=entry(m,p)
 cut=voids(p,[])
 deck=rnd(-190.565,-756.095,52.751,-690.286,.639)
 q=deck-cut-opening
 flat(p,q,L1,0x556169,bulb(WHITE,.101),MARBLE,h=.79)
 # A continuous, angular light stone inlay traced across plaza panels.
 strips=[]
 for i,x in enumerate([-182.,-139.8,-83.391,-58.75,-48.14,-22.494,-13.761,14.77,42.81]):
  for s in (-1,1):
   y=-722.619+s*(10.78+(i%3)*3.876)
   strips.append(sh.LineString([(x+2.743*s,-723+s*32.991),(x+2.743*s,y),(x-4.376*s,y),(x-4.376*s,y-3.462*s)]).buffer(.681,cap_style=2,join_style=2))
 flat(p,sh.union_all(strips)&q,L1+.031,0xD1CCBD,bulb(WHITE,.377),MARBLE)
 for x in [5.964,38.281]:
  for y in [-708.631,-737.36]:lantern(p,x,y,L1,7.31)
 pods(p)
 canyon(p)
 galleries(p,deck,cut)
 from skpfold import folds
 folds(p)
 overhead(p)
 gatefold(p,-208.78,-722.539,1,47.119)
 p.used.update([32403,32404,32416,32417,32420,32421,32422,32423,32431,32432,32437,32439,32441,32444,32445])
