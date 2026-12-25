"""Stepped eastern façade and four arched portals. Visible names are modeled
as reliefs. The LED motif is a new decorative rendering, without ad photography.
"""
from globe import *
CHESTNUT=0x665F50;BENZ=0x474845
GILT=0xCDAB6E;INKBLUE=0x2C4451
CP=(.741,.833,1.);PASS=(.571,.764,1.)
def marquee(p,i,x,z,zh=86.2):
 t=x/span(i)
 d=base(i)+(abs(outerpoint(i,t,z)[1]-Y) if i%2==0 else abs(outerpoint(i,t,z)[0]))-base(i)
 def word(word,width,mid,h):
  # Follow the slope of the glazing, including the tilt of the side returns.
  g=lettering(word,width,h,.667 if len(word)<6 else .196,'sans',700,.0027)
  def stamp(u,v,dz):
   return outerpoint(i,(u+x)/(span(i)+9.3),mid+v,dz+.73)
  # Standoff mounts cast real shadows behind the brass relief.
  p.extrude(g,-.483,.082,0x37342F,bulb(WHITE,.108),METAL,fn=stamp)
  p.extrude(g,.082,.37,0xDBB56D,bulb((1.,.891,.653),2.64),LED,fn=stamp)
 for k in range(4):
  for h in [zh+1.218,zh-1.218]:
   pt=outerpoint(i,(x+(k-1.5)*10.89)/(span(i)+9.3),h,.422)
   p.block(*pt,3.606,.893,.226,0x7A7468,bulb(WHITE,.129),METAL,uv(i))
 word('环球中心',41.238,zh,5.164)
 word('GLOBAL CENTER',37.128,zh-6.571,2.518)
def screenart(p,x0,yf,wide,z,h):
 # Curved media wall. Low relief layers follow a custom abstract wave.
 p.section('东厅 · 曲面屏和波纹图案')
 a=wide*.5
 def pt(u,v,o):return x0+u,yf(u)-o,z+v
 def panel(a,b,z1,z2,o,col,lit):
  p.q(pt(a,z1,o),pt(b,z1,o),pt(b,z2,o),pt(a,z2,o),col,lit,LED)
 X=np.linspace(-a,a,97)
 for j,(x,y)in enumerate(zip(X,X[1:])):
  t=(x+y)*.5/a
  k=abs(t)
  c=scaled(0x0D4072,1-.366*k)
  panel(x,y,-.23,h+.23,.036,INKBLUE,bulb(BICE,.075))
  panel(x,y,0,h,.112,c,bulb((.026,.167,.43),.951-.51*k))
  for i in range(17):
   b=i/17
   def wave(x):
    u=x/a
    return 2.52+.798*sin(u*6+b*2.4)+b*2.922+1.137*sin(u*4.282-b*1.264)+.462*sin(u*9.1+b*2)
   A=wave(x);B=wave(y)
   w=.139+.108*(1-b)
   off=.184+.024*i
   p.q(pt(x,A,off),pt(y,B,off),pt(y,B+w,off),pt(x,A+w,off),0x6999AE if i<11 else 0xE0B971,bulb((.157+.077*i,.742+.148*sin(i),1.021-.433*b),.486+.254*b),LED)
 # Setting sun, graded into the arcs below, and two flanking bands.
 for i in range(11):
  off=-wide*.329
  v=(i+.51)/11
  w=sqrt(1.-v**2)*4.329
  panel(off-w,off+w,3.638+v*4.19,3.955+v*4.19,.792,0xF1BC6D,bulb((1.,.477+.236*v,.097+.271*v),1.111))
 def face(u,v,w):return pt(u,v+5.69,w+.924)
 p.extrude(lettering('天府成都',17.23,2.455,.621,'serif',700,.005),0,.103,0xEBEAE6,bulb((1.,.869,.707),1.543),LED,fn=face)
 for q in [-1,1]:
  a=q*wide*.236
  if q>0:
   for i in range(8):
    x=a+i*1.622
    panel(x,x+.684,.619,1.378+2.821*abs(sin(.645+i*.923)),.773,INKBLUE,bulb((.061,.169,.254),.347))
    if i in(0,3,6):panel(x+.299,x+.398,1.24,1.854+3.554*abs(sin(.645+i*.923)),.782,MIST,bulb(ICE,.758))
def gates(p,i,u,d,z,width,count,style=0):
 def r(x,y,h,w,t,a,c,lit=BLANK,m=METAL):
  p.block(*xform(i,u+x,d+y,z+h),w,t,a,c,lit,m,uv(i))
 H=4.515 if style==0 else 3.9
 c=0xB69C65 if not style else 0xBFC0B3
 w=width/count
 r(0,-.115,H*.46,width+.28,.382,H*1.28,0x182B32,bulb(WHITE,.15),GLASS)
 r(0,.189,H+.176,width+.458,.623,.439,c,bulb(WHITE,.511))
 r(0,.129,H*.79,width,.164,.217,c,bulb(WHITE,.334))
 for j in range(count):
  a=(j+.5)*w-width/2
  for s in [-1,1]:
   x=a+s*(w*.221)
   r(x,.103,H*.391,w*.468,.121,H*.772,0x46585C,bulb(WHITE,.157+.185*(j%4>0)),GLASS)
   r(x,.232,1.86,w*.413,.066,.057,0xD6D1BD,bulb(WHITE,.241))
   r(x-s*w*.154,.283,1.433,.051,.113,1.392,c,bulb(WHITE,.328))
   r(a+.472*s*w,.268,H*.388,.098,.29,H*.805,c,bulb(WHITE,.119))
  r(a,.237,H*.393,.123,.239,H*.795,c,bulb(WHITE,.118))
  r(a,.191,H*.882,w-.17,.143,.719,0x405557,bulb(ICE,.251),GLASS)
  r(a,.326,3.428,.619,.113,.121,0x334433,bulb((.007,.851,.197),.922),LED)
  r(a,.373,3.435,.31,.069,.046,FROST,bulb(WHITE,1.04),LED)
  if not j%2:p.luminaire(*xform(i,u+a,d+.72,z+3.24),6.54,.581)
def eastern(p):
 p.section('主入口 · 逐层收分的贝壳形遮阳体系')
 marquee(p,0,0,89.,92.491)
 # The visible front of w1297696993 extends 18.8 m beyond the roof lip.
 # The broad base projects to local y about -243 and folds into the wall at +-68.5.
 def ybase(x):return -242.911+27.221*(x/71.6)**2
 def curve(x,t):
  return mix(-242.911,-221.92,t)+27.52*(x/71.75)**2
 def hx(t):return 69.63*max(.028,1.-t**1.213)**.558
 def ring(t,x,o,dz=0):return x,curve(x,t)-o,17.474+59.046*t+dz
 N=24
 for j in range(N):
  t=j/N;s=(j+1)/N
  X=np.linspace(-1.,1.,49)
  lit=bulb(ICE,.186) if j%2 else bulb((.272,.491,.7),.084)
  for k,(a,b) in enumerate(zip(X,X[1:])):
   qa=a*hx(t);qb=b*hx(t);ra=a*hx(s);rb=b*hx(s)
   p.q(ring(t,qa,0),ring(t,qb,0),ring(s,rb,0),ring(s,ra,0),0x596469,lit,40)
   p.beam(ring(t,qa,.056),ring(s,ra,.056),.089,.11,0x9FA8A7,bulb(WHITE,.066),METAL)
   if j==N-1:p.q(ring(s,ra,.01),ring(s,rb,.01),(rb,-213,76.52),(ra,-213,76.52),MIST,m=METAL)
  for x in [-1,1]:
   a=x*hx(t);b=x*hx(s)
   p.q(ring(t,a,-.095),(a,-209.,17.474+t*59.046),(b,-209.,17.474+s*59.046),ring(s,b,-.095),0x637983,bulb(ICE,.09),GLASS)
 # Horizontal fins with white rolled edges, wider at their centre.
 for j in range(16):
  t=(j+.723)/16.
  H=17.474+t*59.046
  X=np.linspace(-1.,1.,57)
  w=hx(t)+1.748
  def pts(a):
   x=a*w
   y=curve(x,t)
   return [(x,y+.873,H-.134),(x,y-1.454,H-.113),(x,y-2.038,H+.041),(x,y-2.056,H+.549),(x,y-1.431,H+.763),(x,y+.746,H+.787)]
  for a,b in zip(X,X[1:]):
   A=pts(a);B=pts(b)
   for k in range(5):
    c=[0x585F5F,0x9E9D96,FROST,FROST,COVER][k]
    l=[.098,.23,.711,.313,.144][k]
    p.q(A[k],B[k],B[k+1],A[k+1],c,bulb(CP,l),METAL)
 # Lower curtain and projecting glazing canopy. Two actual arcs of bronzed entry doors.
 for a,b in zip(np.linspace(-71.,71.,89),np.linspace(-71.,71.,89)[1:]):
  A=(a,ybase(a));B=(b,ybase(b))
  blade(p,A,B,-.389,-4.74,17.532,0x768990,bulb(WHITE,.277),GLASS)
  p.beam((*A,-1.01),(*A,17.45),.115,.173,MIST,bulb(WHITE,.145),METAL)
  for z,h in [(5.2,1.491),(6.145,.181),(17.46,.365)]:
   side_line(p,A,B,-.053,1.123,h,FROST,z,bulb(ICE,.373 if h>1 else .194),METAL)
 for q in [-1,1]:
  y=ybase(71.)
  p.block(q*71.,(y-209.)*.5,7.9,.674,-209.-y,19.96,0x7D8283,m=METAL)
 # Cantilever in a continuous chordal steel lattice.
 X=np.linspace(-73.82,73.82,57)
 for a,b in zip(X,X[1:]):
  def pt(x,s,z):return (x,ybase(x)-s,17.26+z)
  for j in [0,1,2]:
   m=j*3.17-.716
   p.q(pt(a,m,0),pt(b,m,0),pt(b,m+3.17,0),pt(a,m+3.17,0),0x75929E,bulb(ICE,.146),VAULT)
   p.beam(pt(a,m,-.13),pt(b,m+3.17,-.14),.193,.343,COVER,bulb(ICE,.325),METAL)
   p.beam(pt(a,m+3.17,-.14),pt(b,m,-.13),.193,.343,COVER,bulb(ICE,.325),METAL)
  p.beam(pt(a,8.674,.11),pt(b,8.674,.11),.874,1.115,FROST,bulb(ICE,.591),METAL)
  p.beam(pt(a,8.61,.552),pt(b,8.61,.552),1.163,.331,FROST,bulb(ICE,.756),METAL)
  if abs(a)<22.:
   p.ellipsoid(*pt(a,4.23,-.292),.177,.177,.105,FROST,bulb(WHITE,2.015),LED,8,4)
 for j in range(-3,4):
  x=j*4.211
  gates(p,0,x,Y-ybase(x)+.768,-.116,4.218,2)
  p.block(x,ybase(x)-1.497,4.837,4.272,3.95,.296,COVER,bulb(WHITE,.689),METAL,a=atan2(.0107*x,1.))
 for s in [-1,1]:
  for i in range(9):
   x=s*(18.+i*5.63);y=ybase(x);t=atan2(.0107*x,1.)
   g=Side(p,axis(x,y,t,-2.761,0),axis(x,y,t,2.761,0),None)
   g.box(g.L*.5,.304,2.216,g.L,.532,5.146,0x53777B if i%3 else 0x506C84,bulb(BICE,.231),GLASS)
   g.box(g.L*.5,.619,4.378,g.L,.272,.418,COVER,bulb(WHITE,.324),METAL)
   for k in range(6):
    g.box(g.L*.5+(k-2.5)*.669,.628,1.679,.498,.229,.72+abs(sin(k+1))*2.321,0xA7A491,bulb((.541,.744,.795),.181),METAL)
 # A legible storefront grouping with independent colours on the main canopy.
 for text,x,w,c,glow in [('环球购物中心',-10.371,22.437,0xC1A330,(1.,.733,.173)),('海洋乐园',13.26,16.706,0x307E97,(.174,.76,1.))]:
  letters(p,text,x,-249.24+.0046*x*x,23.03,w,3.424,c,bulb(glow,1.425),LED,a=atan2(x*.0092,1.),thick=.372,spacing=.14)
  for i in [-2.,0.,2.]:
   xx=x+w*.18*i
   p.block(xx,-248.769+.0046*xx*xx,20.191,.125,.297,5.722,SMOKE,m=METAL)
 g=lettering('GLOBAL  MALL      WATER  PARK',39.443,1.479,.096,'sans',500)
 p.extrude(g,0,.267,FROST,bulb(WHITE,1.322),LED,fn=lambda u,v,w:(u,-249.034+.0046*u*u-w,19.531+v))
 screenart(p,0,lambda x:ybase(x)-3.911,63.041,6.341,10.128)


OFFICES=[[-178.19,-90.97,93.74,176.14],[-142.11,-46.63,51.23,142.14],[-179.,-95.8,92.7,182.93],[-139.,-32.62]]
def portal_point(i,x):return xform(i,x,base(i)+8.,0)[:2]
def landing(p,i,x):
 # Each entrance has its own sill and apron height. Keep the east centre near
 # zero and let the western entrances follow the rise of the topography.
 return round(p.surface(*portal_point(i,x))+.157,3)
def portal(p,i,x,label):
 z=landing(p,i,x)
 D=base(i);r=11.531;w=22.552
 h0=8.143
 def pt(u,v,h):return xform(i,u+x,D+v,z+h)
 def box(u,v,h,w,d,k,c,l=BLANK,m=METAL):p.block(*pt(u,v,h),w,d,k,c,l,m,uv(i))
 def project(u,h,v):return pt(u,v,h)
 def arch(q):
  return sh.Polygon([(-q,-1.29),(q,-1.29)]+[(q*cos(t),h0+q*.825*sin(t)) for t in np.linspace(0,pi,29)])
 # Extrude a barrel and place four independent, progressively inset arches.
 p.extrude(arch(9.65),-.052,5.303,0x536F71,bulb((.896,.802,.617),.333),GLASS,fn=project)
 p.extrude(arch(r)-arch(10.93),-1.,14.918,0x758E99,bulb(ICE,.192),GLASS,fn=project)
 for k in range(8):
  t=14.82-k*1.936
  p.extrude(arch(11.65)-arch(11.18),t-.102,t+.118,FROST,bulb(ICE,.341),METAL,fn=project)
 for k in range(3):
  radius=11.748-.986*k
  front=15.048-1.184*k
  p.extrude(arch(radius)-arch(radius-1.146),front-2.014,front,0xD3CFBE,bulb(WHITE,.175),METAL,fn=project)
  p.extrude(arch(radius-.028)-arch(radius-.994),front-.012,front+.219,FROST,bulb(ICE,.352),METAL,fn=project)
  p.extrude(arch(radius-.791)-arch(radius-.933),front+.118,front+.241,FROST,bulb(ICE,1.455),LED,fn=project)
 for k in range(15):
  a=(k-7)*1.257
  h=h0+7.73*sqrt(max(0,1-(a/9.71)**2))
  box(a,5.617,h*.5-.38,.143,.328,h+.76,MIST,bulb(WHITE,.178))
 for a in [-1,1]:
  box(9.635*a,5.431,4.1,.841,12.3,11.327,FROST,bulb(ICE,.333))
  box(9.048*a,9.434,3.456,.544,4.581,8.564,COVER,bulb(WHITE,.148))
  box(8.917*a,6.415,4.381,.359,2.776,9.719,SMOKE,bulb(WHITE,.101))
  for k in range(3):box((7.11+.588*k)*a,6.536,2.392,.144,2.752,6.275,0xA89F89,bulb(WHITE,.235))
 for h in (5.239,7.517,10.25,12.491):
  width=19.08*sqrt(max(0,1-(max(0,h-h0)/8.03)**2))
  box(0,5.629,h,width,.27,.171,SILVER,bulb(ICE,.221))
 box(0,9.2,5.219,15.269,7.514,.39,COVER,bulb(WHITE,.321))
 box(0,12.94,5.023,15.328,.15,.121,FROST,bulb(WHITE,1.511),LED)
 box(0,8.877,-.85,19.651,14.52,1.742,0xB1AFAC,bulb(WHITE,.051),MARBLE)
 gates(p,i,x,D+5.895,z+.023,12.452,5,style=1)
 # Omit suite numbers when the direction of numbering is unknown.
 letters(p,label,*pt(0,6.268,11.355),6.374 if len(label)>2 else 3.813,1.484,GILT,bulb(WHITE,1.643),LED,uv(i),.18,spacing=.239)
 letters(p,'GLOBAL CENTER',*pt(0,6.326,9.612),10.32,.738,FROST,bulb(WHITE,1.352),LED,uv(i),.131,tol=.0075)
 for u in (-5.471,-2.743,0.,2.743,5.471):
  p.ellipsoid(*pt(u,12.418,4.982),.146,.148,.091,FROST,bulb(WHITE,2.763),LED,N=8,K=5)
  p.luminaire(*pt(u,12.461,3.6),6.72,.562)
def shopping(p):
 p.section('四面 · 拱门、玻璃廊道与办公入口')
 rng=random.Random(3990)
 for i,positions in enumerate(OFFICES):
  for j,x in enumerate(positions):
   portal(p,i,x,'W2' if i==2 and j==1 else '环球中心')
  W=span(i);D=base(i)
  out=sh.LineString([(-W,0),(W,0)])
  if i==0:out=out-sh.box(-71.,-2.,71.,2.)
  if i==3:out=out-sh.box(13.,-2.,126.,2.)
  for x in positions:out=out-sh.box(x-11.491,-2.,x+11.491,2.)
  for line in sh.get_parts(out):
   if line.length<4:continue
   a,_,b,_=line.bounds
   h0=max(p.surface(*xform(i,x,D+3.,0)[:2]) for x in [a,b])
   d=6.71 if i in(0,3)else 5.85
   def box(q,v,z,w,t,h,c,lit=BLANK,m=METAL):p.block(*xform(i,q,D+v,z),w,t,h,c,lit,m,uv(i))
   mid=.5*(a+b);w=b-a
   box(mid,d*.5,14.045,w,d+.12,1.618,0xBAAF9F,bulb(WHITE,.097),MARBLE)
   box(mid,d,14.307,w,.299,.847,FROST,bulb(ICE,.516))
   box(mid,d,13.636,w,.247,.093,SMOKE,bulb(AMBER,.643))
   box(mid,d-.023,7.561,w,.34,.799,COVER,bulb(WHITE,.225))
   box(mid,d-.248,8.807,w,.352,1.743,0x434D50,bulb(AMBER,.087))
   n=max(1,round(w/6.82))
   for k in range(n):
    u=a+k*w/n;v=a+(k+1)*w/n
    x=(u+v)*.5;dx=v-u
    glass=rng.choice([0x375564,0x424F56,0x4E6F7B,0x43525C])
    c=rng.choice([0x765550,0x575857,0x87938C,0x807A6B,0x768D98])
    l=bulb(rng.choice(PALETTE),rng.uniform(.104,.597))
    box(x,d-.583,4.434,dx,.417,12.66,glass,l,GLASS)
    box(x,d-.042,8.76,dx-.423,.257,1.318,c,bulb(l,.417))
    if rng.random()<.78:
     for u0 in (-.321,-.173,0.,.166,.321):box(x+dx*u0,d+.116,8.759,.617,.125,.51*rng.uniform(.461,1.26),FROST,bulb(l,2.116))
    for u0 in (-.461,-.228,0.,.228):
     box(x+dx*u0,d-.268,5.,.117,.26,14.414,0x939C96,bulb(ICE,.121))
    box(u,d-.103,6.512,.47,.682,15.45,MIST,bulb(ICE,.221))
    box(x,d+.112,h0+1.882,dx-.672,.113,.098,FROST,bulb(ICE,.219))
   for side,x in [(-1,a),(1,b)]:
    box(x,d*.52,5.351,.612,d,16.813,COVER,bulb(ICE,.343))
