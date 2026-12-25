"""Chengdu Museum | W929666443. Metric shell based on map limits and elevation.
Facade pattern, portal, sofit, seams, entrance and roof interpretation based on
public museum and Sutherland Hussey Harris photographs. No scans or imagery.
"""
from curtain import *
W=79.435;D=26.11;H=44.997
TEA=0xC39257;GOLD=0xE1B477;OX=0x705139;TEAL=0x396878;DARK=0x373937
NEON=(1,.637,.277)
# The entrance face folds inward at the apex of the opening. A separate narrower
# opening at the back leaves an uninterrupted pedestrian passage.
L=-44.43;K=-13.293;R=6.97;Z=31.369
cut=[(L,-4),(L,37.67),(K,Z),(R,16.26),(R,-4)]
mask=sh.box(-W,-2,W,H)-sh.Polygon(cut)
arch=sh.Polygon([(-43.56,-5),(-43.56,28.977),(-21.37,23.82),(-21.37,-5)])
rng=random.Random(1264)
def f(x,z,t=0):
 return (x,-D+min((x+W)/(W+K),(W-x)/(W-K),(H-z)/(H-Z))*6.063-t,z)
def edgeparts(g):
 for s in sh.get_parts(g):
  if s.geom_type=='LineString' and s.length>.012:
   yield s.coords[0],s.coords[-1]
def skin(p):
 p.section('东侧 · 透光编织幕与交叉支撑',METAL)
 b=[(-W,-2),(K,Z),(W,-2),(W,H),(-W,H)]
 # exact linear facets separated at the valley lines
 faces=[sh.Polygon([b[0],b[4],b[1],(K,-2)]),sh.Polygon([(K,-2),b[1],b[3],b[2]]),sh.Polygon([b[4],b[3],b[1]])]
 def each(poly):
  for part in faces:
   seg=poly&part
   if not seg.is_empty:yield seg
 def span(a,b,h,w,l,c,lit=BLANK,m=METAL,g=mask):
  for s in each(sh.LineString([a,b])&g):
   for aa,bb in edgeparts(s):
    p.beam(f(*aa,h),f(*bb,h),w,l,c,lit,m)
 for i,shape in enumerate(faces):
  for j in range(6):
   bottom=-1.32+7.721*j;top=bottom+7.721
   for k in range(33):
    x=-W+2*W*k/33
    q=sh.box(x,bottom,x+2*W/33+.002,top)&shape&mask
    if q.is_empty:continue
    c=scaled(0x61584C if i==2 else 0x71675A,rng.uniform(.828,1.048))
    p.extrude(q,-.79,-.79,c,bulb(NEON,rng.uniform(.095,.38)*(.48 if i==2 else 1)),WEAVE,fn=f)
  for j in range(1,6):
   z=-1.32+7.721*j
   for a,b0 in edgeparts(sh.LineString([(-W,z),(W,z)])&shape&mask):
    p.beam(f(*a,-.542),f(*b0,-.542),.38,1.114,0x584637,bulb(NEON,.068))
    p.beam(f(*a,-.317),f(*b0,-.317),.149,.075,TEA,bulb(NEON,.496))
 for j in range(-25,26):
  x=j*10.332-2.932
  for a in [-1,1]:
   span((x,-1.102),(x+a*60,48.738),-.22,.425,.449,0xA1927C,bulb(NEON,.158))
   span((x,-1.102),(x+a*60,48.738),.007,.067,.111,0xDBC8A9,bulb(NEON,.173))
 # Four nested scales of mesh include the individual visible warp cables.
 for i,x in enumerate(np.linspace(-W,W,124)):
  w=.113 if i%3==0 else .041
  span((x,-.452),(x,H),.118,w,w,scaled(0xA28A6D,rng.uniform(.677,1.14)),bulb(NEON,.146))
 for z in np.linspace(1.341,H,18):span((-W,z),(W,z),.076,.051,.045,0x98866A,bulb(NEON,.119))
 for a,b0 in edge_loop(mask):
  span(a,b0,.117,.633,.685,GOLD,bulb(NEON,.35),COPPER,mask.buffer(.02))
  span(a,b0,.46,.093,.122,0xF1BB78,bulb(NEON,.95),LED,mask.buffer(.02))
 for x in (-W,W):
  a,b=f(x,H),f(K,Z)
  p.beam(a,b,.345,.302,OX,bulb(NEON,.146))
  p.beam(f(x,H,.198),f(K,Z,.198),.059,.152,TEA,bulb(NEON,.28))
 platform(p)
def entry(p):
 p.section('拱门 · 青色折板与穿堂',GLASS)
 # Carve a broad eastern portal and a narrower opening to the west.
 a=(L,-19,37.67);b=(K,-19,Z);c=(R,-19,16.26)
 for x,xx,z,zz in [(L,K,37.67,Z),(K,R,Z,16.26)]:
  vv=[f(x,z),f(xx,zz),(xx,-14.91,zz-.702),(x,-14.91,z-.702)]
  p.q(*vv,0x3F888A,(.023,.226,.208))
  for t in np.linspace(0,1,ceil((xx-x)/2.33)+1):
   u=np.array(vv)
   p.beam(u[0]*(1-t)+u[1]*t,u[-1]*(1-t)+u[2]*t,.076,.098,0x387779,(.061,.208,.202),METAL)
 for x,z in [(L,37.67),(R,16.26)]:
  u=f(x,3.074);v=f(x,z)
  p.q(u,(x,-14.6,3.074),(x,-14.6,z),v,0x356176,(.041,.161,.192))
  for j in np.linspace(3.121,z,ceil((z-3)/1.52)):
   p.beam(f(x,j),(x,-14.69,j),.043,.082,0x86ABAF)
 # back of portal and its continuous taper
 ceiling=[(-43.56,-15.17,36.777),(-21.37,-15.17,32.199),(-21.37,25.7,23.82),(-43.56,25.7,28.977)]
 p.q(*ceiling,0x4A8884,(.048,.192,.204))
 for x,z0,z1,other in [(-43.56,36.777,28.977,-1),(-21.37,32.199,23.82,1)]:
  p.q((x-other*.061,-15.17,1),(x-other*.061,25.7,1),(x-other*.061,25.7,z1),(x-other*.061,-15.17,z0),0x305361,(.065,.152,.18))
  for i in range(21):
   y=-15.17+i*40.87/20
   p.block(x-other*.126,y,2.96+(z0+(z1-z0)*i/20-2.96)/2,.243,.125,z0+(z1-z0)*i/20-2.96,0x74A5AC,(.084,.203,.255),METAL)
  for z in np.arange(3.2,z1,1.315):p.block(x-other*.194,5.21,z,.113,40.8,.078,0x7AA4A6,(.103,.189,.209),METAL)
 p.block(-44.074,5.248,18.69,.91,40.85,37.36,0x475552,bulb(AMBER,.08),METAL)
 # exposed steel ties up high
 for y in [-3.17,6.87,16.411,23.97]:
  z=34.254-(y+15.2)*.207
  for x,s in [(-43.219,1),(-21.70,-1)]:p.block(x,y,(z+s*2.454)*.5+.682,.743,.765,z+s*2.454-2.167,0x679597,(.047,.135,.168),METAL)
  for h in [z-1.33,z-4.118]:p.beam((-43.61,y,h+2.454),(-21.32,y,h-2.454),.319,.511,0x568592,bulb(BLUE,.18),METAL)
  for i in range(6):
   x=-43.61+22.29/6*i;h=z-1.33+2.454-4.908/6*i
   p.beam((x,y,h-2.788*(i%2)),(x+3.715,y,h-.818-2.788*(1-i%2)),.29,.273,0x78A8B1,bulb(BLUE,.12),METAL)
 # foyer face under eastern overhang
 p.section('通高幕墙 · 大厅玻璃与入口',GLASS)
 shell=sh.Polygon([(-21.37,2.74),(R,2.74),(R,16.26),(K,Z),(-21.37,32.991)])
 def panel(x,z,t):return x,-15.179-t,z
 p.extrude(shell,-.133,0,0x355967,(.084,.173,.209),GLASS,panel)
 for j in range(23):
  z=3.51+1.371*j
  for a0,b0 in edgeparts(sh.LineString([(-22,z),(7,z)])&shell):
   p.beam(panel(*a0,.218),panel(*b0,.218),.203,.098,0x7DABA9,(.146,.299,.314),METAL)
 for i,x in enumerate(np.linspace(-21.37,R,17)):
  for a0,b0 in edgeparts(sh.LineString([(x,0),(x,38)])&shell):
   p.beam(panel(*a0,.162),panel(*b0,.162),.133,.155,0x64929C,(.104,.239,.246),METAL)
 for z in [5.331,12.76,18.11,23.46,28.81]:
  for a0,b0 in edgeparts(sh.LineString([(-22,z),(7,z)])&shell):
   if z>6:p.beam(panel(*a0,.018),panel(*b0,.018),.153,.482,0x313D3D,(.122,.107,.094),GLASS)
 for x in [-18.76,-13.98,-9.18,-4.38,.42]:
  p.block(x,-15.57,4.745,4.647,.572,3.391,0x373E3D,bulb(WHITE,.071),GLASS)
  for i in (-1,1):
   p.block(x+i*.936,-15.885,4.823,1.724,.231,3.457,0x224957,bulb(NEON,.47),GLASS)
   p.block(x+i*.312,-16.019,4.561,.064,.079,.786,SILVER,bulb(WHITE,.22),METAL)
 p.block(-8.119,-16.593,7.51,26.249,3.011,.69,0x434748,bulb(AMBER,.091),METAL)
 p.block(-8.119,-18.09,7.192,26.277,.074,.069,0xFFDEAA,bulb(WHITE,2.62),LED)
 letters(p,'成都博物馆',-8.211,-18.139,7.638,4.856,.612,PALE,bulb(WHITE,1.331),LED,thick=.05,style='serif',weight=752)
def platform(p):
 p.section('东平台 · 台阶与沿街照明',MARBLE)
 p.extrude(sh.Polygon([(-W+.34,-26.76),(W-.34,-26.76),(W-.34,-18),(W-10,25.5),(-W+10,25.5),(-W+.34,-18)]),-1.177,3.031,0x93918A,bulb(NEON,.079))
 stepflight(p,-32.514,31.59,-.08,pi,21.561,6.203,3.11,19,0xA39D93,True,True,.69)
 for y in np.arange(-11.749,23.821,4.137):
  for x in (-42.305,-22.672):
   p.block(x,y,3.059,.18,1.597,.027,0xFFBE76,bulb(NEON,1.913),LED)
   p.block(x,y,3.034,2.512,4.179,.006,0x777671,bulb(NEON,.103),MARBLE)
 p.block(-.04,-23.827,2.996,W*2-.963,6.31,.223,0xB4B3AE,bulb(WHITE,.094))
 for x,w in [(-32.34,22.23),(-9.372,22.222),(12.46,20.387),(33.196,20.31)]:
  stepflight(p,x,-33.324,-.504,0,w,6.54,3.61,21,0xB1AFA6,True,True,1.141)
  for t in [-.5,.5]:
   for k in range(3):
    v=-32.2+2.17*k;h=.204+1.154*k
    for j in range(4):
     p.ellipsoid(x+t*w,v+j*.471,h+.24*j+.563,.357,.383,.319,0x435D35,bulb(AMBER,.049),FOLIAGE,N=7,K=4)
 for a,b in [(-77.47,-44.13),(43.86,78.19)]:
  p.block((a+b)/2,-27.728,1.019,b-a,2.293,4.18,0x8A8782,bulb(NEON,.058))
  p.block((a+b)/2,-28.891,3.178,b-a,.403,.179,0xDAD6D1,bulb(WHITE,.21))
  for x in np.linspace(a+.922,b-.922,12):
   h=p.surface(x,-29.41)
   p.revolve(x,-29.41,[(h-.098,.215),(h+.031,.217),(h+.97,.124)],0xA09B8B,N=8)
   p.revolve(x,-29.41,[(h+.88,.146),(h+1.027,.149)],0xFFCB83,bulb(NEON,1.91),LED,N=8)
   p.revolve(x,-29.41,[(h+1.034,.164),(h+1.112,.144)],0x585B57,N=8)
 # low spot lighting emphasises portal sides
 for x in np.arange(-74,75,3.172):
  p.block(x,-26.474,3.126,.265,.327,.041,0xFFC586,bulb(AMBER,1.556),LED)


def folded(p,region,fn,cols,rows):
 # Diamond-fold formed from opposing facets over a shaded reveal. Generate the
 # diagonal lips explicitly, preserving the shadows at roof and corner.
 minx,_,maxx,_=region.bounds;w=(maxx-minx)/cols;h=H/rows
 p.extrude(region,-.721,-.377,0x5F4937,bulb(NEON,.05),METAL,fn)
 for j in range(rows):
  for i in range(cols):
   x=minx+w*i;y=j*h
   s=(1 if (j//3+i//7)%2==0 else -1)
   # Vary the protruding corner independently by band and wing.
   crest=.739+.822*(.51+.49*sin(i*.732+j*.423))
   lo=-.257
   pts=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
   flip=1 if (i+j*2)%13<7 else -1
   if flip<0:pts=pts[1:]+[pts[0]]
   for k,tri in enumerate([[0,1,2],[2,3,0]]):
    poly=sh.Polygon([pts[n] for n in tri])
    cell=poly.intersection(region)
    if cell.area<.01:continue
    # offset slopes along the diagonal. The reverse lip opens a deep slit.
    heights=np.array([crest if k else lo,.16,crest if k else lo])
    if (j+i*3)%13==5:heights*=.356
    coeff=np.linalg.solve([[*pts[n],1] for n in tri],heights)
    tint=scaled(0xAD7F47 if k==0 else 0xD29D58,rng.uniform(.83,1.09))
    def pt(x1,y1,v):
     dx=coeff[0]*x1+coeff[1]*y1+coeff[2]
     return fn(x1,y1,dx+v)
    p.extrude(cell,-.057,0,tint,bulb(NEON,.197+(.063 if k else .024)),COPPER,pt)
    for a1,b1 in edge_loop(cell):
     p.q(pt(*a1,-.044),pt(*b1,-.044),fn(*b1,-.408),fn(*a1,-.408),0x6B492F,bulb(AMBER,.053),COPPER)
    for u in np.linspace(x,x+w,8,endpoint=False):
     for a1,b1 in edgeparts(cell&sh.LineString([(u,y),(u,y+h)])):
      p.beam(pt(*a1,.008),pt(*b1,.008),.018,.026,0x816547,bulb(AMBER,.092),COPPER)
def gold(p):
 p.section('南北两端 · 折叠铜铝合金面板',COPPER)
 end=sh.Polygon([(-D,-1),(-D,H),(D,H),(D,12.84),(-16.681,-1)])
 for s in [-1,1]:
  fn=lambda y,z,v:(s*(W-.761+v),y,z)
  folded(p,end,fn,6,10)
  # blue inclined glazing of the cantilever cutback
  for i in range(16):
   y=-16.681+i*(D+16.681)/16;y2=y+(D+16.681)/16
   z=-1+i*13.84/16;z2=z+13.84/16
   a=(s*W,y,z);b=(s*W,y2,z2);c=(s*(W-9.142),y2,1.718);d=(s*(W-9.142),y,1.718)
   p.q(a,b,c,d,0x3D5C60,(.092,.132,.142),GLASS)
   p.beam(a,d,.142,.136,0x526C6E,(.062,.107,.114),METAL)
  p.block(s*(W-.266),-D+.11,22.511,.681,.736,44.99,GOLD,bulb(NEON,.429))
 p.section('西立面 · 高架洞口',COPPER)
 back=sh.Polygon([(-W,12.84),(-W+9,0),(W-9,0),(W,12.84),(W,H),(-W,H)])-arch
 folded(p,back,lambda x,z,v:(x,D-.62+v,z),19,10)
 for x,z in [(-43.56,28.977),(-21.37,23.82)]:
  p.block(x,25.493,z/2,.486,1.199,z+.1,TEA,bulb(NEON,.32))
 p.beam((-43.83,25.369,28.99),(-21.21,25.369,23.76),1.11,.591,GOLD,bulb(NEON,.346))
 p.section('屋面 · 金属折线天窗',COPPER)
 p.block(0,0,H-.197,2*W-.135,2*D-.046,.392,0x776652,bulb(AMBER,.055))
 for i in range(5):
  for j in range(5):
   x=-W+2*W*i/5;y=-D+2*D*j/5
   A=np.array((x,y,H));B=A+[2*W/5,0,0];C=B+[0,2*D/5,0];D0=C-[2*W/5,0,0]
   U=A+[W/5,D/5,1.883]
   for k,(a,b) in enumerate([(A,B),(B,C),(C,D0),(D0,A)]):
    glaze=k==2 and (i+j)%3 in [0,1]
    p.tri(a,b,U,0x3F6471 if glaze else scaled(0xA58055,rng.uniform(.785,1.119)),bulb(NEON,.146 if glaze else .091),GLASS if glaze else COPPER)
    p.beam(a,U,.119,.121,GOLD,bulb(NEON,.237))
    p.beam(a,b,.092,.063,0xCFAD78,bulb(NEON,.159))
    for q in np.linspace(0,1,16)[1:-1]:p.beam(a+(b-a)*q,U,.051,.043,0xB69872,bulb(NEON,.126))
def body(p):
 p.section('展厅体量',STONE)
 # Primary solid behind the pierced east facade. Corner cutbacks expose teal glass.
 for a,b in [(-W+.916,-43.56),(-21.37,W-.916)]:
  u=max(-W+9.143,a);v=min(W-9.143,b)
  p.block((u+v)*.5,4.773,(H-2)/2,v-u,39.63,H+1,0x605545)
  p.block((a+b)*.5,4.773,(H+14)/2,b-a,39.632,H-14.222,0x6C5943)
  for x in (a,b):
   if abs(x)>75:
    p.block(x,-19.937,21.119,.664,11.717,H-1.18,0x805A3E)
    p.q((x,-15.23,-1),(x,25.33,12.52),(x,25.33,16),(x,-15.23,16),0x706056)
   else:
    p.block(x+(-.365 if x<L+2 else .365),4.721,33,.51,38.92,23.19,0x535350)
 p.block(-32.473,4.688,41.062,22.849,39.152,7.614,0x584C42)
 p.q((-43.57,25.444,28.926),(-21.31,25.444,23.68),(-21.31,25.444,43.797),(-43.57,25.444,43.797),0x84694D)
if __name__=='__main__':
 p=Place(-208.199,-14.19,pi/2+.0096);m=GLB()
 body(p);skin(p);entry(p);gold(p)
 p.export(m,'成都博物馆',oid='w929666443',key='0_0',use='museum',area=8297,span=46.88,source='osm',replaces=['w929666443','c1650699','c1651072'],basis='地图标注 · 46.88 米',detailText='保留地图外轮廓与总高。东面折叠幕墙、斜切通廊、两端铜板和屋顶按设计方与馆方公开照片解读。台阶、灯光、构件尺寸为估计。')
 publish(m,'citymuseum')