"""四川广播电视塔. All units are metres. Survey anchor and elevations from
OSM w1346091164 and its constituent features. The tapered sections interpolate
across OSM's separate horizontal slices. Cladding, lighting and truss details
are interpretations, not historical records. See research/339.md."""
from scholar import *
from signs import lettering
from stock import stock
TV=(2752.59,543.03)
ORIENT=-28*pi/180
KEY='1_0';TVID='w1346091164'
MALL='w613857763';OFFICE='w1346504209';HIGH='w1343786442'
CHALK=0xEDEDE9; CLOUD=0xD8DBDC;NICKEL=0xA9ACAC;BOLT=0x4F545B
ENAMEL=0x6D838F;BURNT=0xA13249;NOIR=0x263039
PRISM=33; SHAFT=34; RIPPLE=35; PINK=(1.,.042,.257);IRIS=(.43,.167,1.);AZUR=(.081,.467,1.)
@lru_cache(maxsize=1)
def series():return stock(KEY)[0]
def group(id):
 return [r for r in series() if r[1]==id or r[9].get('_parent')==id]
def rad(a,r,s,z):
 return (r*cos(a)-s*sin(a),r*sin(a)+s*cos(a),z)
def radial(p,a,r,s,z,d,w,h,c,light=BLANK,mat=METAL):
 p.block(*rad(a,r,s,z),d,w,h,c,light,mat,a)
def circle(p,start,z,r,h,c,light=BLANK,m=METAL,n=96):
 p.revolve(0,0,[(start,r-h),(start,r),(z,r),(z,r-h)],c,light,m,n,smooth=False,caps=False)
def led(p,z,r,d=.071,c=CLOUD,l=bulb(WHITE,.513),n=96):
 band(p,0,0,r,z-d*.5,z+d*.5,.058,c,l,LED,n=n)
def guard(p,z,r,h=1.16,N=48,rail=0x8496A1,light=BLANK,glass=False):
 for a in angles(N):
  radial(p,a,r,0,z+.5*h,.073,.064,h,rail,light)
 if glass:band(p,0,0,r-.046,z+.054,z+h-.064,0,0x496973,bulb(BLUE,.067),GLASS,n=N)
 for dz in ([h]if glass else [.371*h,h*.711,h]):
  band(p,0,0,r+.046,z+dz-.035,z+dz+.031,.086,rail,light,METAL,n=N)
def stack(p,a,rows,paint,lit=BLANK,m=STONE):
 # Breakpoint entries are (elevation, inboard, outboard, halfwidth)
 panels=[]
 for z,r0,r1,b in rows:
  panels.append([rad(a,r,t,z) for r,t in [(r0,-b),(r1,-b),(r1,b),(r0,b),(r0,-b)]])
 p.loft(panels,paint,lit,m)
 p.q(*panels[0][3::-1],paint,lit,m);p.q(*panels[-1][:4],paint,lit,m)
def glazed_cone(p,profile,bays,thick=False):
 rng=random.Random(int(profile[0][0]*5))
 for j,((z0,r0),(z1,r1)) in enumerate(zip(profile,profile[1:])):
  slope=(r1-r0)/(z1-z0)
  for k,a in enumerate(angles(bays)):
   b=a+TAU/bays
   def pt(t,z,off=0):return rad(t,r0+slope*(z-z0)+off,0,z)
   glow=bulb(rng.choice([AZUR,(.207,.612,1),(.149,.513,1.0)]),rng.uniform(.083,.174)) if not thick else bulb((1,.487,.29),rng.uniform(.123,.291))
   color=scaled(rng.choice([0xB85669,0xAD5362,0xB25067,0xA54C64,0xC45776]),rng.uniform(.94,1.105))
   dark=scaled(color,.79)
   levels=[(z0,0),(z0+.517,1),(z1-.61,0),(z1,0)]
   for (lo,on),(hi,_) in zip(levels,levels[1:]):
    p.q(pt(a,lo),pt(b,lo),pt(b,hi),pt(a,hi),color if on else dark,bulb(glow,1. if on else .714),PRISM)
   p.beam(pt(a,z0,.029),pt(a,z1,.029),.048,.066,0x8F737C,bulb((.462,.861,1.),.412 if thick else 1.33),METAL)
  for k,dz in enumerate((0,.522,z1-z0-.621)):
   t=z0+dz
   led(p,t,r0+slope*dz+.043,.126 if k==0 else .045,0xD2B4B4,bulb(WHITE if thick else (.407,.849,1.),1.347 if not k else .275),bays)
 led(p,z1,r1+.049,.125,0xD9C8C4,bulb(WHITE,1.198),bays)
def core(p):
 p.section('八角筒 · 观光梯与检修格栅')
 g=into(next(r[0] for r in group(TVID) if r[1]=='w459158597'),p)
 p.extrude(g,10.2,242.4,0xA5ADB0,bulb(BLUE,.079),SHAFT)
 for i,a in enumerate(angles(4)):
  lift=i in (1,3)
  dark=0x293D47 if lift else 0x9BAAB0
  radial(p,a,6.088,0,119.46,.153,3.56,160.93,dark,bulb(BLUE,.071),GLASS if lift else METAL)
  for d in (-1,1):
   radial(p,a,6.178,d*1.585,119,.136,.148,162,CLOUD,bulb(AZUR,.061))
   radial(p,a,6.252,d*1.475,119,.064,.063,162,0x627076,bulb(AZUR,.431))
  if lift:
   for j in range(126):
    z=39.07+j*1.27
    radial(p,a,6.341,0,z,.305,3.681,.089,0x455562,bulb(BLUE,.263 if j%3==0 else .083))
   for d in (-1,1):
    radial(p,a,6.54,d*1.741,118.96,.19,.142,161.8,NICKEL,bulb(AZUR,.06))
   hh=115 if i else 67.5
   radial(p,a,6.44,0,hh,.55,2.94,3.64,0x304856,bulb(WHITE,.14),GLASS)
   for z in (hh-1.807,hh+1.807):radial(p,a,6.48,0,z,.765,3.227,.241,CLOUD,bulb(BLUE,.144))
  else:
   for z in np.arange(42,194,3.25):radial(p,a,6.171,0,z,.026,3.48,.032,0x808991)
 p.section('四片钢筋混凝土斜腹支承 · 46.7 至 193.2 米')
 for a in angles(4,pi/4,TAU+pi/4):
  stack(p,a,[(10.2,5.49,10.03,3.0),(46.7,5.49,10.03,3.0),(193.2,5.49,6.169,3.),(200,5.49,6.129,3.)],CHALK,bulb(AZUR,.065),SHAFT)
  def r(z):return 10.03-.026354*(z-46.7)
  for t in [-2.88,2.88]:
   p.beam(rad(a,r(46.7),t,46.7),rad(a,r(193.2),t,193.2),.081,.067,CLOUD,bulb(AZUR,.37))
  for z in np.arange(49.7,192,3.04):
   if round((z-49.7)/3.04)%6==0:
    for t in (-2.82,2.82):
     radial(p,a,r(z)+.063,t,z,.33,.183,.288,0xA1A8AD)
   if round((z-49.7)/3.04)%15==1:
    radial(p,a,r(z)+.086,0,z,.271,.292,.353,0x74777A)
    p.ellipsoid(*rad(a,r(z)+.279,0,z),.155,.155,.178,0xC0544A,(6.5,.017,.006),LED,8,4)
 p.section('放射塔脚 · 下部扶壁')
 for a in angles(4,pi/4,TAU+pi/4):
  rows=[(-1.6,30.81,42.01,1.509),(4.2,30.81,42.01,1.509),(10.2,26.05,37.75,1.724),(19.2,17.11,31.42,2.0),(25.7,14.66,26.54,2.219),(35.6,9.38,19.606,2.537),(41.7,9.46,15.456,2.778),(49.7,9.17,10.03,3.)]
  stack(p,a,rows,CHALK,bulb(AZUR,.109))
  for j in [-1,1]:
   for l,u in zip(rows,rows[1:]):
    p.beam(rad(a,l[2]+.03,j*(l[3]-.09),l[0]),rad(a,u[2]+.03,j*(u[3]-.09),u[0]),.082,.055,CLOUD,bulb(AZUR,.719),METAL)
 p.section('悬挑下塔楼 · 红色斜幕墙')
 p.revolve(0,0,[(10.18,12.4),(21.74,12.4)],0x405564,bulb(WHITE,.146),GLASS,48)
 for a in angles(24):
  radial(p,a,12.45,0,16,.24,.309,11.59,SILVER,bulb(WHITE,.17))
 for z in (10.2,14.3,18.23):band(p,0,0,12.71,z,z+.436,.562,CLOUD,bulb(BLUE,.36),METAL)
 p.revolve(0,0,[(21.65,26.84),(22.56,26.98)],CLOUD,bulb((.977,.811,.492),.192),METAL,96)
 for i,a in enumerate(angles(4)):
  for j in (-1,1):
   for k in range(5):p.revolve(*rad(a+j*.216,14.7+2.27*k,0,0)[:2],[(21.542,.65),(21.657,.67)],0x3B4546,bulb(WHITE,.093),METAL,N=14)
 for a in angles(48):
  p.revolve(*rad(a,25.807,0,0)[:2],[(21.565,.112),(21.661,.12)],0xDEDBBF,bulb(WHITE,2.7),LED,N=7)
 p.revolve(0,0,[(22.54,26.735),(26.91,23.602),(31.39,20.143),(35.9,16.846)],0x744353,bulb(WHITE,.04),m=METAL,N=96)
 glazed_cone(p,[(22.56,26.992),(26.91,23.805),(31.39,20.346),(35.9,17.063)],96,True)
 band(p,0,0,17.097,35.916,36.22,1.8,CLOUD,bulb(AZUR,.32),METAL,n=96)
 guard(p,36.17,16.682,.746,48,light=bulb(IRIS,.474))
 for lo,hi,r in [(40.7,41.7,14.489),(47.7,48.2,10.441)]:
  p.revolve(0,0,[(lo,r-.25),(lo+.092,r),(hi,r)],CLOUD,bulb(BLUE,.118),METAL,72,smooth=False)
  led(p,lo+.17,r+.025,.078,0xD2BEB4,bulb(IRIS,1.72))
  guard(p,hi,r-.31,1.06,36,NICKEL,bulb(IRIS,.471))
 for a in angles(32,pi/32):
  radial(p,a,13.236,0,42.488,.466,.477,1.584,0x373949)
  radial(p,a,13.493,0,42.88,.067,.446,.59,CLOUD,bulb(IRIS,3.672),LED)

def blossom(p):
 p.section('上塔楼 · 分叉支撑与环廊')
 rows=[(193.2,5.814,6.178,2.64),(194.0,5.814,6.48,2.54),(198.4,5.81,8.256,2.227),(203.0,7.16,10.102,1.913),(209.0,9.462,12.528,1.835),(210.2,9.918,13.011,1.797),(214.4,11.64,14.696,1.544),(218.9,13.454,16.508,1.216),(223.4,15.942,18.238,.94)]
 for a in angles(4,pi/4,TAU+pi/4):
  stack(p,a,rows,CHALK,bulb(AZUR,.172),SHAFT)
  for sign in [-1,1]:
   pts=[rad(a,r1+.023,sign*(b-.12),z)for z,r0,r1,b in rows]
   p.strip(pts,.067,.052,0xCED3CF,bulb(BLUE,.47),METAL)
 for z,r,th in ((200.,7.054,.2),(204.4,8.97,.4),(209.,11.377,1.2)):
  p.revolve(0,0,[(z,r-.16),(z+th*.42,r),(z+th,r)],0xE4E3E3,bulb(BLUE,.157),METAL,96,smooth=False)
  led(p,z+.103,r+.034,.113,0x91AFC6,bulb(AZUR,1.31))
  if z<209:
   guard(p,z+th,r-.189,1.182,48,0xA4B5B7,bulb(BLUE,.108))
   for t in angles(36):radial(p,t,r-.58,0,z+th+.29,.522,.411,.533,NOIR,bulb(AZUR,.213))
  for t in angles(24):p.beam(rad(t,5.85,0,z-.226),rad(t,r-.329,0,z-.086),.143,.29,0x8E9496,bulb(BLUE,.064),METAL)
 p.section('上塔楼 · 四带玫瑰玻璃')
 profile=[(210.2,11.395),(214.4,12.732),(218.9,14.478),(223.4,16.232),(228.3,18.066)]
 p.revolve(0,0,[(z,r-.17) for z,r in profile],0x4E2938,BLANK,0,96)
 glazed_cone(p,profile,72)
 for t in angles(72):
  for z,r in profile[:-1]:
   radial(p,t,r+.138,0,z+.112,.177,.169,.081,0xC7B6C2,bulb(AZUR,.593))
 p.revolve(0,0,[(228.255,18.063),(228.55,18.103)],0xD6D2CA,bulb(BLUE,.211),METAL,96)
 guard(p,228.55,17.832,1.282,72,0xA3A7A5,bulb(AZUR,.37))
 led(p,228.502,18.188,.138,0xAAD3D3,bulb((.277,.738,1.),1.97))
 for t in angles(4,pi/4,TAU+pi/4):
  radial(p,t,18.83,0,228.33,2.641,2.84,.147,0x747C7F)
  for h in (.628,1.224):
   radial(p,t,20.129,0,228.36+h,.076,2.84,.075,NICKEL)
   for s in (-1,1):
    radial(p,t,18.898,s*1.377,228.36+h,2.434,.073,.068,NICKEL)
    radial(p,t,20.129,s*1.377,228.97,.075,.074,1.244,NICKEL)
  for s in (-1,1):
   p.beam(rad(t,17.023,s*1.207,225.866),rad(t,20.06,s*1.207,228.3),.116,.144,BOLT,m=METAL)
   radial(p,t,20.045,s*1.354,229.64,.197,.159,.114,0xA43C37,(4.471,.026,.008),LED)
 p.section('观景台顶 · 钢构字牌与护栏')
 p.revolve(0,0,[(228.41,11.021),(235.7,11.021)],0x5D7882,bulb(AZUR,.129),GLASS,60)
 for a in angles(30):
  radial(p,a,11.026,0,232.156,.186,.18,7.441,0xBECCCB,bulb(BLUE,.426))
 p.revolve(0,0,[(235.40,11.136),(235.9,11.136)],CLOUD,bulb(BLUE,.185),METAL,60)
 guard(p,235.9,11.001,1.157,40,light=bulb(AZUR,.319))
 for z in [228.782,229.828,231.71,233.284,234.04]:
  band(p,0,0,16.808,z,z+.074,.104,NICKEL,bulb(AZUR,.077),METAL,n=60)
 for a in angles(60):
  radial(p,a,16.77,0,231.363,.086,.086,5.836,BOLT,bulb(AZUR,.154))
  p.beam(rad(a,16.774,0,229.12),rad(a+TAU/60,16.774,0,234.),.079,.064,NICKEL,bulb(AZUR,.242),METAL)
  if int(round(a*60/TAU))%2==0:p.beam(rad(a,16.682,0,233.99),rad(a,14.329,0,228.453),.116,.113,NICKEL,bulb(AZUR,.081),METAL)
 for i in range(4):
  t=i*pi/2
  for j,char in enumerate('天府熊猫塔'):
   a=t+(j-2)*.262
   # Slim steel back frames carrying pale dimensional glyphs with blue light.
   x,y,z=rad(a,16.943,0,231.777)
   letters(p,char,x,y,z,3.481,3.55,0x94A5B4,bulb((.427,.887,1.),2.571),METAL,a+pi/2,.146,weight=850,tol=.007)
 for a in angles(12):
  if cos(4*a)>.237:continue
  radial(p,a,11.82,0,236.47,2.158,1.131,.684,0xA1A9AD,bulb(AZUR,.32))
  p.beam(rad(a,9.,0,235.739),rad(a,12.505,0,236.171),.132,.229,NICKEL,bulb(AZUR,.41))
def lattice(p,z0,z1,N,d,r,col,light):
 # Map to original orthogonal tower-head grid.
 for u in [-1,1]:
  for v in [-1,1]:
   p.block(d*u,d*v,(z0+z1)/2,r*2.53,r*2.53,z1-z0,col,light,METAL)
 for i in range(N):
  lo=z0+(z1-z0)*i/N;hi=z0+(z1-z0)*(i+1)/N
  for t in angles(4):
   for s in (-1,1):p.beam(rad(t,d,-d*s,lo),rad(t,d,d*s,hi),r*1.02,r*1.293,col,bulb(light,.65),METAL)
   radial(p,t,d,0,lo+.013,2*r,d*2,1.238*r,NICKEL,light)
   if N==7:
    radial(p,t,d+.151,1.644,(lo+hi)*.5,.41,.36,(hi-lo)*.98,0xE0DFDB,light)
    radial(p,t,d+.151,-1.644,(lo+hi)*.5,.41,.36,(hi-lo)*.98,0xE0DFDB,light)
    radial(p,t,d+.222,0,lo+.178,.462,.573,.477,ENAMEL,bulb(BLUE,.322))
def aerial(p):
 p.section('天线桅杆 · 242.4 至 339 米')
 guard(p,242.4,5.318,1.011,24,NICKEL,bulb(AZUR,.41))
 p.revolve(0,0,[(242.28,1.407),(266.93,1.241)],0xD9D7D0,bulb(BLUE,.481),METAL,12)
 lattice(p,242.4,267.,7,2.028,.118,CLOUD,bulb(AZUR,.772))
 p.block(0,0,267.105,6.7,6.7,.209,CLOUD,bulb(AZUR,1.46),METAL)
 for t in angles(4):
  for v in np.linspace(-3.31,3.31,6):radial(p,t,3.281,v,267.75,.06,.071,1.12,NICKEL,bulb(BLUE,.33))
  for z in (267.767,268.317):radial(p,t,3.286,0,z,.071,6.653,.078,NICKEL,bulb(BLUE,1.36))
  radial(p,t,3.27,3.28,268.495,.214,.204,.327,0xC14743,(4.33,.025,.002),LED)
 lattice(p,267.2,296.2,13,.824,.069,0xEAE7E1,bulb(AZUR,.659))
 p.revolve(0,0,[(267.196,.594),(296.242,.535)],0xC3C8C8,bulb(AZUR,.364),METAL)
 for z,r,h,c,bulbs in [(296.2,.771,13.0,CHALK,AZUR),(309.2,.657,12.5,0xBB392F,AZUR),(321.7,.571,17.3,0xD5D8D6,BLUE)]:
  p.revolve(0,0,[(z,r),(z+h-min(5.52,h*.32),r),(min(z+h,338.643),r if z<320 else .239)],c,bulb(bulbs,1.083),METAL,12)
  p.revolve(0,0,[(z-.114,r*1.02),(z+.025,r*2.136),(z+.312,r*2.22)],0xD2D6D6,bulb(BLUE,1.127),METAL,20)
  led(p,z+.255,r*2.267,.168,0xD7DCCA,bulb((.335,.779,1.),3.531),24)
  guard(p,z+.312,2.062*r,.769,12,0x979FA4,bulb(BLUE,.279))
  for i in range(1,6):led(p,z+h*i/6,r*1.053,.084,BOLT,bulb(AZUR,.117),16)
 p.revolve(0,0,[(338.643,.266),(338.898,.191),(339.,.083)],0xAE3936,(7.39,.024,.005),LED,12)

def entrance(p,parts):
 rng=random.Random(339)
 p.section('塔座 · 石材平台')
 foot=sh.orient_polygons(into(next(r[0]for r in parts if r[1]=='w459158599'),p))


 p.extrude(foot,-.84,9.84,0xBBB6A9,bulb(WHITE,.131),MARBLE)
 p.extrude(foot,9.84,10.2,0xD1CEC5,bulb(WHITE,.146),MARBLE)
 for a,b in edge_loop(foot):
  s=Side(p,a,b,rng);L=s.L
  if max(a[0],b[0])>30 and min(abs(a[1]),abs(b[1]))>7 and min(a[0],b[0])>33.:continue
  front=max(a[0],b[0])>32 and min(abs(a[1]),abs(b[1]))<7
  if not front and L>5.:
   s.front(L*.5,.029,5.,L-.446,6.158,0x4F6062,bulb(WHITE,.136),GLASS)
   for i in range(1,round(L/2)):
    s.box(i*L/round(L/2),.054,4.976,.086,.134,6.32,NICKEL,bulb(WHITE,.12),METAL)
   s.box(L/2,.084,5.,L,.211,.32,CLOUD)
   s.box(L/2,.228,8.,L,.498,.366,0xB8BCBB,bulb(WHITE,.132))
  if front:s.front(L/2,.054,8.233,L,2.97,0x514638,bulb((1.,.547,.117),.522),STONE)
  for i in range(max(1,ceil(L/1.6))):s.box(i*L/max(1,ceil(L/1.6)),-.164,10.785,.062,.078,1.204,0x98A2A2,m=METAL)
  s.front(L/2,-.146,10.798,L,1.136,0x5B757A,bulb(BLUE,.067),GLASS)
  s.box(L/2,-.141,11.364,L,.094,.081,0xA9AEAA,bulb(WHITE,.21),METAL)
 p.section('广场 · 踏步与扶梯')
 for r in parts:
  if r[3]in [11.45,8.7,5.95]:
   g=into(r[0],p)
   p.extrude(g,-1.02,r[3],0xE2DDD2,bulb(WHITE,.178),MARBLE)
   for a,b in edge_loop(g):
    if hypot(a[0]-b[0],a[1]-b[1])<1:continue
    side_line(p,a,b,.043,.08,.083,NICKEL,r[3]-.049,bulb(WHITE,.48))
    for z in np.arange(2.4,r[3]-.135,1.371):blade(p,a,b,.024,z,z+.028,0x827B6E)
 # Plaza threshold. First flight meets the sampled ground, keeping the upper landing at 10.2 m
 y0=.071;h0=1.48
 p.block(56.635,y0,.207,4.303,34.467,2.547,0xB7B6AF,m=MARBLE)
 for i in range(6):
  p.block(58.944+i*.336,y0,.459,.349,34.474,1.778-.274*i,0xB6B2A9,m=MARBLE)
 for side in (-1,1):
  y=y0+side*10.793
  for i in range(50):
   z=10.2-(10.2-h0)*i/50
   p.block(36.14+(i+.5)*.388,y,z*.5-.427,.393,5.062,z+.852,0xD9D5CB,bulb(WHITE,.097),MARBLE)
   p.block(36.14+(i+.94)*.388,y,z-.021,.081,5.064,.043,0x948E86,bulb(WHITE,.062),METAL)
   if i%3==1:
    xx=36.14+(i+1.054)*.388
    p.block(xx,y,z-.094,.061,4.855,.048,0xDEC8A4,bulb(WHITE,.962),LED)
    if i%6==1:
     for off in (-1.21,1.21):p.luminaire(xx+.057,y+off,z-.017,2.158,.232)
  def post(y,a,b,h0,h1):
   for i in range(12):
    u=i/11;x=a+u*(b-a);z=h0+(h1-h0)*u
    p.block(x,y,z+.372,.067,.093,1.273,NICKEL,m=METAL)
   p.beam((a,y,h0+1),(b,y,h1+1),.098,.097,SILVER,bulb(WHITE,.265),METAL)
  post(y+side*2.32,36.2,55.49,10.2,h0)
  y=y0+side*7.445
  g=sh.Polygon([(40.195,-.628),(55.737,-.628),(55.737,h0),(40.195,10.252)])
  p.extrude(g,-.916,.89,0x8D8A80,m=METAL,fn=lambda x,z,v:(x,y+v,z))
  p.beam((40.181,y,10.19),(55.747,y,h0-.015),1.218,.17,NOIR,bulb(BLUE,.057),METAL)
  for i in range(51):
   s=i/51
   p.block(40.31+s*15.487,y,10.217+s*(h0-10.2),.307,1.122,.13,0x565855,bulb(WHITE,.081),METAL)
  for off in [-.701,.701]:
   sy=y+off
   p.beam((40.15,sy,10.505),(55.72,sy,h0+.235),.357,1.173,0xCBD0CB,bulb(WHITE,.297),METAL)
   path=[(39.14,sy,10.21),(39.14,sy,10.89),(39.47,sy,11.19),(40.104,sy,11.19),(55.983,sy,h0+.91),(56.708,sy,h0+.91),(56.927,sy,h0+.635),(56.94,sy,h0)]
   p.strip(path,.105,.085,0x242C2C,bulb(WHITE,.052),0)
   p.beam((40.104,sy,11.111),(55.983,sy,h0+.826),.137,.058,0xD8D6CF,bulb(WHITE,1.245),LED)
 p.section('叠水 · 天府熊猫塔')
 # Central weir. The still water is represented with separate wet faces, lip and foam.
 p.block(47.917,y0,.169,16.082,13.185,2.472,0x73695D,m=STONE)
 low=sh.box(40.22,-6.528,55.712,6.7)-foot
 p.extrude(low,-.74,1.587,0x345054,m=RIPPLE)
 for j in range(23):
  t=j/23;h=7.21-(7.21-1.566)*t;x=44.18+(11.394/23)*(j+1)
  top=sh.box(40.22,-6.549,x,6.704)-foot
  p.extrude(top,h-.373,h,0x243335,bulb((.113,.364,.911),.472),RIPPLE)
  p.block(x+.017,y0,h-.032,.062,13.24,.063,0x45606A,bulb((.311,.482,1.),.812),RIPPLE)
 # A projecting crest creates two sloping channels under the parapet.
 for s in (-1,1):
  q=(51.301,y0,4.29);t=(44.57,y0,9.871);k=(47.217,y0,7.22)
  q1=(44.794,s*3.79+y0,7.22);t1=(40.377,s*4.148+y0,9.871)
  p.tri(q1,(40.378,s*4.148+y0,7.22),t1,0x594C3F,bulb((1.,.53,.154),.349),STONE)
  lamp=bulb((1.,.56,.219),.443)
  p.q(k,q1,t1,t,0x51493F,lamp,STONE)
  p.tri(q,q1,k,0x51493F,lamp,STONE)
  for i in range(1,13):
   frac=i/13
   if frac<.475:
    a=frac/.475
    T=np.add(t,np.multiply(np.subtract(k,t),a));B=np.add(t1,np.multiply(np.subtract(q1,t1),a))
   else:
    a=(frac-.475)/.525
    T=np.add(k,np.multiply(np.subtract(q,k),a));B=np.add(q1,np.multiply(np.subtract(q,q1),a))
   p.beam(np.add(T,(.028,.0,.013)),np.add(B,(.025,.0,.017)),.027,.032,0x403932,bulb(AMBER,.227),CERAMIC)
 p.block(55.842,y0,1.579,1.41,12.274,.261,0x484B47,bulb(BLUE,.115),CERAMIC)
 letters(p,'天府熊猫塔',56.41,y0,2.56,9.467,1.488,CHALK,bulb((1.,.903,.676),1.921),METAL,a=pi/2,thick=.233,spacing=.285)
 for i in range(18):
  y=y0+(i-8.5)*.615
  p.block(56.835,y,1.583,.28,.28,.162,0x464847,m=METAL)
  p.luminaire(56.835,y,1.89,1.987,.388)
 for side in [-1,1]:
  for j in range(5):
   x=53.77-j*3.443;y=y0+side*12.733;h=10.2-(x-36.14)/19.4*(10.2-h0)
   p.revolve(x,y,[(h-.443,.366),(h,.387),(h+.612,.591)],0x75594D,bulb(WHITE,.11),CERAMIC,10)
   p.revolve(x,y,[(h+.527,.076),(h+1.501,.047)],0x5B4C3F,m=WOOD,N=7)
   for k in range(3):p.ellipsoid(x,y,h+.868+k*.433,.681-.125*k,.588-.112*k,.334,0x42613C,bulb(WHITE,.037),FOLIAGE,11,6)
 return sh.union_all([into(r[0],p)for r in parts if r[4]==0])
def tower():
 m=GLB();p=Place(*TV,ORIENT)
 parts=group(TVID)
 assert len(parts)==149
 footprint=entrance(p,parts);core(p);blossom(p);aerial(p)
 garden=Garden(p)
 garden.clear(8,0,107,72)
 p.export(m,'天府熊猫塔',oid=TVID,span=339.,area=round(footprint.area,2),key=KEY,use='tower',source='osm',basis='分段标注与实景比例',
  replaces=[r[1] for r in parts],links=['https://www.openstreetmap.org/way/1346091164','https://wap.alighting.cn/case/20200228/44880.htm','https://www.thepaper.cn/newsDetail_forward_12826444'],
  detailText='以四川广播电视塔的地图标注与 149 个构件为依据，斜撑与锥形外墙按各段轮廓连续放样。339 米含天线。外装、入口、灯色和字牌根据公开照片推定。',**garden.export())
 publish(m,'tower339')
if __name__=='__main__':tower()
