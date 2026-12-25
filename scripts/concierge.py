"""InterContinental dome. End glass 46 x 24.5 m, 26 by 9 divisions,
6 m beam, curved truss caps. Heights relative to modelled hotel landing.
Reference describes the end wall only. The truss, canopy and interiors
visible as warm silhouettes are a visual interpretation.
"""
from grandshell import *
CENTER=(68.24,269.552)
HONEY=(1.,.467,.119);CREAM=(1.,.776,.454)
def lobby(p):
 p.section('南侧 · 洲际大堂拱厅与玻璃肋')
 i=3;D=base(i);w=46.0
 rng=random.Random(395)
 x0,d=CENTER
 z0=p.surface(*xform(i,x0,d+18,0)[:2])+.073
 def A(u,v,z):return xform(i,x0+u,d+v,z0+z)
 def box(u,v,z,l,t,h,c,light=BLANK,m=METAL):
  p.block(*A(u,v,z),l,t,h,c,light,m,uv(i))
 def cap(v):return 15.31+9.19*sqrt(max(0,1.-(v/23.)**2))
 X=np.linspace(-41.744,41.744,10)
 V=np.linspace(-23.,23.,27)
 p.block(*A(0,0,-.61),84,46.96,1.235,0xBBAD98,bulb(WHITE,.21),MARBLE,uv(i))
 for q in (X[0],X[-1]):
  for k,(v,b) in enumerate(zip(V,V[1:])):
   steps=[.007,3.,6.,8.69,11.42,14.137,16.94,19.624,22.385,24.5]
   for a,z in zip(steps,steps[1:]):
    vl=cap(v);vh=cap(b)
    if max(vl,vh)<a:continue
    p.q(A(q,v,min(a,vl)),A(q,b,min(a,vh)),A(q,b,min(z,vh)),A(q,v,min(z,vl)),0x6A7775,bulb(HONEY,rng.uniform(.287,.593)),GLASS)
    p.beam(A(q,v,min(a,vl)),A(q,b,min(a,vh)),.059,.058,0x89948E,bulb(CREAM,.13),METAL)
    if k%2==1 and 6.1<a<19:p.block(*A(q+math.copysign(.08,q),v,a),.091,.102,.084,0xCBC1AA,bulb(WHITE,.494),METAL)
   box(q-math.copysign(.179,q),v,cap(v)*.5,.525,.129,cap(v),0x59717A,bulb(CREAM,.116),GLASS)
   p.beam(A(q,v,cap(v)),A(q,b,cap(b)),.251,.209,MIST,bulb(CREAM,.415),METAL)
  box(q,0,6.,.491,46.135,.425,0xA6A795,bulb(CREAM,.376))
  box(q,-.25,3.181,.626,43.9,.096,0xA6A795,bulb(CREAM,.179))
  if q<0:continue
  letters(p,'INTERCONTINENTAL',*A(q+math.copysign(.437,q),-.764,26.017),29.247,1.633,0xF3D8A1,bulb(WHITE,2.411),LED,a=pi if q<0 else 0,thick=.173,style='serif',weight=500)
  # For a corner approach the gold ellipse and paired inscription stand above the soffit.
  for v in (-10.,0.,10.):box(q,v,24.214,.157,.127,4.71,SMOKE,bulb(WHITE,.211))
 for a,b in zip(X,X[1:]):
  for k,(v,s)in enumerate(zip(V,V[1:])):
   p.q(A(a,v,cap(v)),A(b,v,cap(v)),A(b,s,cap(s)),A(a,s,cap(s)),0x506C75,bulb((1.,.539,.143),.239),VAULT)
   p.beam(A(a,v,cap(v)),A(b,v,cap(v)),.127,.142,SMOKE,bulb(WHITE,.177),METAL)
  # A continuous band of glazing above the portals.
  for v,h,col in [(22.774,15.316,0x5F7172),(-22.714,15.316,0x495453)]:
   screen(p,A(a,v,0)[:2],A(b,v,0)[:2],z0,z0+h,4,spacing=1.756,glass=col,metal=0x7C857F,slab=GILT,sill=.169,fin=.061,light=bulb(HONEY,.379),night=0.,glow=.161,seed=int(b*11))
 for u in X:
  # Tapering stone piers. Thin bands are modeled separately, leaving the
  # glazing readable between them even at pedestrian eye height.
  def pier(u,v,z,a,b):return [A(u+i*a,v+j*b,z)for i,j in [(-1,1),(1,1),(1,-1),(-1,-1),(-1,1)]]
  for v in (21.83,):
   low=pier(u,v,-.537,.947,1.112);hi=pier(u,v,10.223,1.911,1.818)
   p.loft([low,hi],0xCDBDA3,bulb(CREAM,.325),MARBLE)
   for z in (1.238,2.721,4.274,5.926,7.784,9.837):
    box(u,v,z,2.03+z*.171,2.42+z*.153,.088,0x958570,bulb(CREAM,.102),STONE)
   box(u,v,10.2,4.114,4.006,.32,MIST,bulb(WHITE,.191))
  # External bowstring. Its diagonal braces sit above all the glass panes.
  path=[(23.,10.19),(23.,13.041)]+[(v,cap(v)) for v in V[::-1]]
  def frame(v,z,off):
   c=max(0.,z-15.313)
   a=atan2(3.*c,v)
   return A(u,v+cos(a)*off,z+sin(a)*off)
  for k,((v,z),(y,h)) in enumerate(zip(path,path[1:])):
   B=frame(v,z,.097);C=frame(y,h,.097);D=frame(v,z,1.362);E=frame(y,h,1.362)
   for b,c,t in [(B,C,.176),(D,E,.132),(B,D,.071),(B if k%2 else D,E if k%2 else C,.082)]:
    p.beam(b,c,t,t,0x5A686B,bulb((.992,.663,.396),.207),METAL)
 for u in [-12.363,-4.121,4.121,12.363]:
  gates(p,i,u+x0,d+23.339,z0+.023,7.41,3,1)
 box(0,21.93,6.207,86.149,3.9,.847,0xC1B19D,bulb(CREAM,.518),MARBLE)
 # A metallic open ring facing the southbound visitor.
 for u in [-1]:
  C=A(x0-x0+42.24,17.,26.153)
  for j in range(32):
   aa=2*pi*j/32;bb=2*pi*(j+1)/32
   p.beam((C[0]+.897*cos(aa),C[1],C[2]+1.133*sin(aa)),(C[0]+.897*cos(bb),C[1],C[2]+1.133*sin(bb)),.15,.161,GILT,bulb(WHITE,1.718),METAL)
 # Drop-off canopy with amber diamonds.
 for j in range(9):
  u=(j-4)*5.162
  a=13.621
  box(u,a*.5+22.418,8.616,5.162,a,.301,0x786D5C,bulb(CREAM,.171),METAL)
  box(u,a+22.489,8.617,5.165,.471,.675,MIST,bulb(CREAM,.198))
  box(u,a+22.644,8.328,5.165,.38,.115,FROST,bulb(CREAM,.916))
  box(u,a*.5+22.418,8.887,.137,a,.09,COVER,bulb(CREAM,.092))
  for b in [2.6,6.721,10.381]:
   if b>a-.811:continue
   for t,s in [(1.588,1.83),(-1.588,-1.83)]:
    p.beam(A(u-t,22.419+b,8.316),A(u,22.419+s+b,8.316),.169,.139,FROST,bulb(CREAM,1.166),METAL)
    p.beam(A(u+t,22.419+b,8.316),A(u,22.419+s+b,8.316),.169,.139,FROST,bulb(CREAM,1.166),METAL)
   p.ellipsoid(*A(u,b+22.53,8.249),.175,.169,.106,FROST,bulb(CREAM,3.585),LED,8,4)
   p.luminaire(*A(u,b+22.53,5.99),9.71,.327)
 for u in (-19.562,19.562):
  box(u,31.677,3.912,.819,.842,8.477,0xC7C2B3,bulb(WHITE,.154))
 for b in (-29.67,29.67):
  for k in (-4.,0.,4.):
   u=b+k
   box(u,24.737,.332,1.871,1.474,1.11,0x894F42,bulb(CREAM,.196),CERAMIC)
   p.revolve(*A(u,24.737,0)[:2],[(z0+.348,.166),(z0+4.685,.124)],0x70573A,m=WOOD,N=8)
   for idx,t in enumerate(angles(12)):
    c=0x365A36 if idx%2 else 0x507245
    length=rng.uniform(1.316,2.263)
    dd=2.013 if idx%2 else 1.211
    for j in range(5):
     def tip(r,s):
      return A(u+length*r*cos(t)-sin(t)*s,24.737+length*r*sin(t)+cos(t)*s,4.727+dd*r-1.962*r*r)
     a=j*.2
     p.q(tip(a,-.041),tip(a,.04),tip(a+.2,.041),tip(a+.2,-.041),c,bulb(CREAM,.107),FOLIAGE)
     for sign in (-1,1):
      p.tri(tip(a,0),tip(a+.21,0),np.add(tip(a+.36,sign*(.254-a*.14)),[0,0,-.25]),c,bulb(CREAM,.105),FOLIAGE)
   p.luminaire(*A(u,24.737,1.027),4.411,.393)
 marquee(p,i,0.,88.2,87.693)
