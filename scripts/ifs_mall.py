"""红星路三段：商业裙楼、转角主入口与露台。Plan in local metres,
origin at the mapped bear label; positive Y points toward the roof garden.
Separate OSM records remain selectable under data layers."""
from ifs_towers import *
from roof_bear import bear
WALL=-5.022;STONEH=LOW+1.584;INK=0x1A1F25
COLD=(.806,.945,1);MOON=(.696,.832,.923);GOLD=(1,.52,.086)
def place():return Place(1427,-271.5,atan2(150.3,96.1)+pi,BASE)
def register_mall():
 # Four elevated light boxes were separated into freestanding buildings in
 # the overhead segmentation. Retain originals as review geometry.
 r={oid:dict(key='0_0',omit='landmark',reason='相应位置为商场前广场或高位商铺盒。按建成照片整合为裙楼外立面，保留原始候选。') for oid in ['c1716527','c1716540','c1716555','c1716575','c4204512','c4204555','c4204839']}
 revise(r)
def lightbox(p,x,w,z,h,name,front=-8.94,depth=14.97,level=False):
 # Frosted-glass outer box with an internal frame and real extrusion.
 p.section('外凸店面 · '+name,GLASS)
 n=max(6,round(w/1.68));dy=h/3;k=w/n
 down=z;back=front+depth
 p.block(x,front+depth/2,z+h*.5,w,depth,h,0x66757C,bulb(MOON,.164),METAL)
 p.block(x,front+depth/2,z+h+.319,w+.518,depth+.424,.645,0xB3BDC0,bulb(COLD,.235),METAL)
 # Upper equipment grate, capping over the precast joints and panelled deck.
 from ifs_front import cap
 cap(p,x,front+depth/2,z+h+.641,w,depth,name,level)
 for j in range(3):
  y0=z+j*dy
  light=((1.347 if j==1 else .752) if level else (1.006 if j==1 else .153 if j==2 else .433))
  for i in range(n):
   col=(0xDAE1DB if level else 0xCCDCD7 if j==1 else 0x8CACA8 if j==0 else 0xB3C6C5)
   p.block(x-w/2+k*(i+.5),front-.125,y0+dy*.5,k-.019,.199,dy-.105,scaled(col,1.-.047*(i%2)),bulb(COLD,light*(1.-.076*(i%3))),LED if level or j<=1 else GLASS)
  for i in range(n+1):
   q=x-w/2+i*k
   p.block(q,front-.267,y0+dy/2,.062,.187,dy,0x789298,bulb(MOON,.225),METAL)
   for u in [.147,.494,.846]:p.block(q,front-.385,y0+dy*u,.183,.094,.126,0x647476,bulb(MOON,.091),METAL)
  for a in [-1,1]:
   gx=x+a*(w*.5+.058)
   p.block(gx,(front+back)*.5,y0+dy*.5,.163,depth+.081,dy-.11,0x91A7AB,bulb(MOON,light*.394),GLASS)
   for sy in np.linspace(front,back,11):p.block(gx+a*.087,sy,y0+dy*.5,.145,.069,dy,0x919E9D,bulb(MOON,.159),METAL)
  for y in [y0,y0+dy]:
   p.block(x,front-.289,y,w+.402,.462,.275,0x65767D,bulb(MOON,.119),METAL)
   for s in (-1,1):p.block(x+s*(w/2+.116),front+depth*.5,y,.192,depth,.231,0x92A6A6,bulb(MOON,.18),METAL)
 for s in (-1,1):p.block(x+s*w/2,front-.176,z+h*.5,.277,.653,h+.218,0xB1BFBF,bulb(MOON,.193),METAL)
 if level:
  # Dark cutout letters on a light box
  letters(p,'IFS',x,front-.49,z+h*.525,8.616,5.078,0x222328,bulb(WHITE,.038),0,thick=.287,weight=900,spacing=-.011)
  letters(p,'国际金融中心',x,front-.492,z+h*.393,8.934,1.063,0x333842,bulb(WHITE,.046),0,thick=.197,weight=830)
 elif name.startswith('优'):
  p.block(x,front-.451,z+h*.503,4.336,.211,4.548,0xC61930,(1.178,.0151,.049),LED)
  for q,label in enumerate(['UNI','QLO']):letters(p,label,x,front-.564,z+h*.503+1.007-1.963*q,3.771,1.603,0xFFFDF3,bulb(WHITE,.915),LED,thick=.057,weight=870)
 elif name=='小米':
  p.block(x,front-.451,z+h*.499,4.182,.211,4.362,0xFA771A,(1.246,.269,.021),LED)
  letters(p,'mi',x,front-.557,z+h*.499,2.993,1.856,0xFBF8F1,bulb(WHITE,1.618),LED,thick=.054,weight=836)
 else:
  p.block(x,front-.451,z+h*.495,4.261,.211,4.243,0x243B56,bulb(BLEU,.056),METAL)
  letters(p,'GAP',x,front-.561,z+h*.495,3.443,2.325,PALE,bulb(WHITE,1.976),LED,thick=.081,style='serif',weight=588)
def retail(p,x0,x1,title,basecol,scheme=1,front=WALL-.71):
 p.section('街铺 · '+title,STONE)
 w=x1-x0;x=(x0+x1)/2;h=19.121
 p.block(x,front+.481,9.668,w,.998,18.929,0x272728,bulb(WHITE,.085),METAL)
 n=max(2,round(w/2.527));dx=w/n;ground=4.493
 for i in range(n):
  sx=x0+(i+.5)*dx
  c=[0x8B7153,0x5F7072,0x3C4A51,0xB39F7E][(i*7)%4]
  l=bulb(WHITE,.323+.277*((i*3)%7)/6)
  p.block(sx,front-.09,2.372,dx-.098,.143,4.374,c,l,GLASS)
  p.block(sx+dx*.5,front-.288,2.371,.119,.384,4.453,0x31312B,bulb(WHITE,.042),METAL)
  if i%3==1:
   for u in [-.209,.209]:p.block(sx+u,front-.256,1.574,.042,.12,1.222,0xD1BE94,bulb(WHITE,.391),METAL)
  else:
   p.block(sx,front-.18,.554,dx-.342,.09,.691,0xC6AA7D,bulb(WHITE,.168),WOOD)
   p.block(sx,front-.166,1.654,dx*.57,.097,1.477,0x888776,bulb(AMBER,.32),GLASS)
  p.block(sx,front-.39,4.471,dx-.173,.251,.093,0xFFF4CA,bulb(WHITE,2.135),LED)
 p.block(x,front-.586,11.912,w,1.192,14.794,basecol,bulb(WHITE,.104),METAL)
 p.block(x,front-.616,19.597,w,1.512,.344,0x353539,bulb(COLD,.082),METAL)
 y=front-1.209
 if scheme==1:
  # Honeyed translucent screen. Subtle vertical joints, alternating amber strips.
  for k in range(8):
   z=ground+.95+k*1.824
   tint=[0xC98836,0xCE9143,0xDFB160,0xD59C4F,0xA76D2C,0xD7A250,0xEDC475,0xBB8340][k]
   p.block(x,y,z,w,.135,1.822,tint,bulb(GOLD,[.97,1.131,1.458,1.058,.795,1.317,1.512,.911][k]),LED)
   p.block(x,y-.061,z-.88,w,.079,.052,0x876735,bulb(AMBER,.214),METAL)
   for sign in (-1,1):p.block(x+sign*w/2,y+2.396,z,.176,4.822,1.822,tint,bulb(GOLD,.761),LED)
  for u in np.linspace(x0,x1,26):p.block(u,y-.091,11.826,.057,.089,14.714,0x8C723F,bulb(AMBER,.534),METAL)
  letters(p,title,x+.038*w,y-.128,15.32,6.839,1.157,0x292021,bulb(WHITE,.069),0,thick=.175,style='serif',weight=773)
 elif scheme==2:
  # Recessed bronze lattice
  for k in range(20):
   for i in range(19):
    if ((i+k)%2):continue
    u=x0+(i+.5)*w/19;v=4.891+.734*k
    for s in (-1,1):
     p.beam((u-.451,y-.099,v-s*.351),(u+.451,y-.099,v+s*.351),.132,.179,0xA98859,bulb(AMBER,.246 if k%3 else .409),METAL)
  letters(p,title,x,y-.287,15.834,w*.774,1.107,0xF3EEEE,bulb(WHITE,1.831),LED,thick=.161,weight=539)
 elif scheme==3:
  for i in np.arange(.2,14.59,.362):p.block(x,y-.055,4.539+i,w,.113,.053,0x797568,bulb(AMBER,.076))
  for u in np.linspace(x0,x1,7):p.block(u,y-.138,11.916,.059,.129,14.743,0xB1AA96,bulb(WHITE,.293),METAL)
  letters(p,title,x,y-.229,15.644,w*.612,1.154,0xE9D9C5,bulb(WHITE,1.856),LED,thick=.092,style='serif')
 else:
  for k in range(9):
   for i in range(11):
    u=x0+(i+.5)*w/11;v=5.384+k*1.614
    p.block(u,y-.125,v,w/11-.048,.287,1.578,scaled(basecol,.94+.053*((i+2*k)%3)),bulb(WHITE,.133+.197*((k+i)%3)),LED)
  for i in range(4):p.block(x0+w*(i+.5)/4,y-.126,4.247,.135,.383,8.049,0xCCC2B2,bulb(WHITE,.731),METAL)
  letters(p,title,x,y-.324,14.221,w*.363,2.317,0x1A2023,bulb(WHITE,.091),0,thick=.163,style='serif',weight=571)
def mall_edge(p):
 p.section('正立面 · 香槟色石材挂板',STONE)
 w=149.657;x0=-138.295;x1=x0+w;rng=random.Random(139)
 for k in range(8):
  for j in range(30):
   z=20.324+k*(STONEH-20.324)/8
   h=(STONEH-20.324)/8
   col=scaled(0xC9A88C,rng.uniform(.932,1.044))
   p.block(x0+(j+.5)*w/30,WALL-.282,z+h*.5,w/30-.014,.575,h-.059,col,bulb(AMBER,.126+.019*(j%4)),STONE)
  p.block(x0+w*.5,WALL-.517,z,w,.123,.067,0x665446,bulb(WHITE,.069),METAL)
 p.block(x0+w/2,WALL+.174,19.992,w,2.317,.779,0x2A2A29,bulb(WHITE,.039),METAL)
 p.block(x0+w/2,WALL+.193,STONEH,w,1.535,.226,0xB9B5A6,bulb(WHITE,.144),MARBLE)
 # Shop windows facing Hongxing Road. Labels are illustrative identifications.
 for a,b,label,col,kind in [(-137.81,-113.2,'BURBERRY',0xD0C6AE,4),(-113.2,-92.8,'CHANEL',0x322F30,3),(-92.8,-66.9,'Dior',0xDCD7C6,4),(-66.9,-46.19,'Ermenegildo Zegna',0x302F29,3),(-46.19,-25.2,'DOLCE & GABBANA',0x342622,2),(-25.2,10.439,'PRADA',0xAF6F26,1)]:
  retail(p,a,b,label,col,kind)
 from ifs_front import boxes
 boxes(p,lightbox)
 p.section('转角 · 幕墙、电扶梯和雨棚',METAL)
 # Main entrance
 screen(p,(10.621,-5.08),(39.746,-5.08),.05,20.314,3,2.046,0x4E585A,0x928E88,0x605B54,.651,.108,.855,5,seed=8,glow=.829,step=2)
 # Behind the last box the soffit returns at an angle. Pull its corner
 # inside the screen instead of projecting a stripe through the glazing.
 p.block(25.013,-5.079,21.079,29.248,.673,1.823,0x74706E,bulb(WHITE,.073),STONE)
 for i,j in [(10.521,27.049),(35.867,39.991)]:
  p.block((i+j)/2,-5.073,30.584,j-i,.673,17.246,0x80817c,bulb(WHITE,.105),STONE)
  for u in np.arange(i+.192,j,.987):p.block(u,-5.462,30.599,.071,.113,17.221,0xc0c5bc,bulb(WHITE,.239),METAL)
 # Rain lip and light strip underneath the overhanging storey.
 p.block(25.239,-7.905,21.838,29.978,6.349,.303,0x98a4a5,bulb(WHITE,.134),METAL)
 for i in range(16):p.block(11.016+i*1.893,-7.897,21.645,.181,6.272,.105,0xb6c0b7,bulb(WHITE,.406),METAL)
 p.block(25.242,-11.056,21.715,29.991,.156,.129,0xf1e1bf,bulb(WHITE,1.019),LED)
 for x in [13.078,19.813,24.312,33.394,38.678]:
  p.revolve(x,-8.099,[(.117,.693),(.392,.667),(.52,.536),(21.869,.547)],0xC2BBAC,bulb(WHITE,.194),METAL,N=14)
 for u in [12.066,22.97,32.848]:
  p.block(u,-8.251,16.02,13.117,7.35,.431,0x8A9999,bulb(WHITE,.233),METAL,a=-.071)
  for v in [-4,-2,0,2,4]:p.block(u+v,-8.551,15.748,.156,6.614,.088,0xEAD3AD,bulb(WHITE,1.621),LED,a=-.071)
 escalators(p)
 # Two lobby vestibules below the podium and on the upper landing.
 for L,X in [(.143,16.542),(.143,36.152),(10.344,28.603)]:
  w=5.699 if X<30 else 3.643
  for s in [-1,1]:
   p.block(X+s*(w*.5-.054),-5.863,L+1.921,.14,1.628,3.844,0x736650,bulb(WHITE,.281),METAL)
   p.block(X+s*.237*w,-6.316,L+1.81,w*.471,.177,3.622,0x445b62,bulb(WHITE,.504),GLASS)
   p.block(X+s*.18,-6.476,L+1.483,.057,.138,1.237,0xb4a27b,bulb(AMBER,.433),METAL)
  p.block(X,-5.974,L+4.174,w+.027,1.843,.904,0x4f5252,bulb(WHITE,.141),METAL)
  p.block(X,-6.874,L+3.714,w+.124,.482,.085,0xf7cd8c,bulb(WHITE,1.847),LED)
  letters(p,'IFS',X,-6.915,L+4.172,1.317,.508,0xc8cbbc,bulb(WHITE,1.426),LED,thick=.09)
  p.luminaire(X,-7.23,L+3.542,6.971,.734)
 for i in [-1,1]:
  p.block(i*7.481,-5.535,39.382,2.326,.366,.336,0xFFCA8A,bulb(WHITE,1.841),LED)
 bear(p,-.181,-5.676,STONEH+.134)


def escalators(p):
 # Static escalators, 54 treads of 18.7cm with both landing plates at grade.
 y=-24.919;end=-7.26;N=54;d=(end-y)/N;b=.237;t=10.344;dz=(t-b)/N
 for x in [27.071,30.137]:
  p.block(x,y-.985,b-.179,3.013,1.981,.358,0x7b8182,BLANK,METAL)
  p.block(x,(end-5.102)/2,t-.186,3.013,-5.102-end+.061,.372,0x656c6a,BLANK,METAL)
  p.beam((x,y-.08,b-.563),(x,end+.235,t-.457),2.982,.813,0x363f41,bulb(WHITE,.068),METAL)
  for k in range(N):
   h=b+(k+1)*dz;v=y+k*d
   p.block(x,v+d*.5,h-.127,2.301,d+.019,.254,0x686f70,bulb(ICE,.077),METAL)
   p.block(x,v+.017,h+.004,2.257,.041,.016,0xaa9857,bulb(AMBER,.318),METAL)
   for s in [-1,1]:p.block(x+s*1.118,v+d/2,h+.006,.044,d,.022,0xd1b458,bulb(AMBER,.711),METAL)
  for s in [-1,1]:
   q=x+s*1.308
   path=[(q,y-1.537,b),(q,y-.406,b),(q,y+.561,b+.386),(q,end-.566,t-.215),(q,end+.326,t),(q,-5.89,t)]
   for rise,width,height,c,em,mat in [(-.143,.417,.683,0x646967,.137,METAL),(.511,.108,.976,0x5a727c,.137,GLASS),(.193,.247,.118,0xc2b698,.457,METAL),(.911,.197,.047,0xfbf3db,1.815,LED),(1.034,.179,.142,0x343636,.067,METAL)]:
    p.strip([(a,u,h+rise) for a,u,h in path],width,height,c,bulb(WHITE,em),mat)
   for i,j in [(path[0],-1),(path[-1],1)]:
    u=i[1];z=i[2]
    p.strip([(q,u+j*.411*sin(a),z+.618+.416*cos(a))for a in np.linspace(0,pi,13)],.179,.14,0x262c2b,BLANK,METAL)
    p.block(q,u,z+.52,.153,.127,.832,0x778686,BLANK,METAL)
   p.block(q,y-1.586,b+.32,.359,.183,.381,0x202a31,BLANK,METAL)
   p.block(q,y-1.688,b+.351,.131,.033,.098,0xc53722 if x>28 else 0x66d343,(1.389,.029,.013) if x>28 else (.133,1.425,.061),LED)
  p.luminaire(x,y-.985,b+1.144,4.997,.551)

def courtyard(p,g):
 from ifs_walk import court
 court(p,g)
 z=PLAZA
 # Low safety rail around the viewing aperture
 for side in [-1,1]:
  p.block(side*7.883,-.211,z+.784,1.345,8.616,1.672,0x5D737B,bulb(MOON,.164),GLASS)
  p.block(side*7.899,-.211,z+1.618,1.413,8.946,.092,SILVER,bulb(WHITE,.336),METAL)
 p.block(-.223,-1.554,z+.667,15.664,5.815,1.335,0xB7B0A6,bulb(WHITE,.154),MARBLE)
 p.block(-.223,-1.554,z+1.342,15.971,5.929,.066,0xCFC5AB,bulb(WHITE,.369),STONE)
 for t in np.linspace(-6.91,6.526,9):
  p.block(t,2.323,z+.461,.093,.092,.909,0x344041,bulb(WHITE,.068),METAL)
  p.revolve(t,2.323,[(z+.012,.22),(z+.091,.221),(z+.105,.112)],0x444F52,bulb(WHITE,.054),METAL,N=8)
 p.block(-.21,2.321,z+.814,13.521,.026,.065,0x822421,bulb(AMBER,.162),0)
def apron(p):
 p.section('红星路 · 石材广场与沿街树阵',MARBLE)
 # Explicit joint pattern and shop light falloff on paving.
 stops=[(-175,-137.955,WHITE),(-137.955,-90.88,WHITE),(-90.88,-66.675,WHITE),(-66.675,-46.34,(.298,.251,.18)),(-46.34,-25.2,(.741,.465,.279)),(-25.2,10.266,GOLD),(10.266,37.1,COLD),(37.1,95.167,WHITE)]
 def height(x,y):return p.surface(x,y)+.136
 for a,b,tone in stops:
  for x0,x1 in zip(np.linspace(a,b,max(2,ceil((b-a)/4.5))+1)[:-1],np.linspace(a,b,max(2,ceil((b-a)/4.5))+1)[1:]):
   for i in range(13):
    v=-5.239-2.511*i;pts=[(x0,v),(x1,v),(x1,v-2.519),(x0,v-2.519)]
    power=(.309 if tone==GOLD else .178)*(.848**i)
    p.q(*[(x,y,height(x,y)) for x,y in pts],0xA3A09B,bulb(tone,power),MARBLE)
 for x in np.arange(-174.546,95,6.711):
  p.beam((x,-5.261,height(x,-5.261)+.02),(x+.773,-37.721,height(x+.773,-37.721)+.024),.616,.029,0xDCDAD3,bulb(COLD,.144))
 for x in np.arange(-172,96,2.207):
  if 25<x<38:continue
  z=p.surface(x,-36.441)+.147
  p.revolve(x,-36.441,[(z-.22,.172),(z+.043,.164),(z+.135,.116),(z+.689,.113),(z+.728,.077)],0x999C9B,bulb(WHITE,.139),METAL,N=7)
 for i,x in enumerate([-166.551,-152.75,-133.214,-111.501,-92.423,-77.117,-63.152,-49.053,76.244,89.567]):
  y=-30.168
  z=p.surface(x,y)+.137
  p.block(x,y,z,3.24,3.37,.045,0x56504A,bulb(AMBER,.082),METAL)
  tree(p,x,y,z,7.592+.11*i,2.938+i*.04,3411+i,0x4C6A38)
 for x in [-155.121,-124.214,-87.417,-51.428,-21.96,13.669,60.513,84.628]:
  y=-34.61;z=height(x,y)
  lightpost(p,x,y,z,8.816,pi/2)
  p.block(x-.481,y,z+5.27,.813,.115,3.345,0x8C3735,bulb(AMBER,.461),METAL)
 for x in [-113,-71,-22,1,26.792]:
  p.block(x,-34.242,height(x,-34)+.383,3.318,1.247,.738,0x635A51,bulb(WHITE,.119),STONE)
  for j in range(6):p.ellipsoid(x-1.387+.522*j,-34.24,height(x,-34)+.886,.42,.491,.357,0x72913D,bulb(WHITE,.072),FOLIAGE,N=8,K=4)
def make():
 p=place();m=GLB();g=into(footprints()[MALL],p)
 p.section('七层商业裙楼 · 底图轮廓',STONE)
 p.extrude(g,-2.53,21.96,0x737B79,bulb(WHITE,.046),STONE)
 seat=g-sh.Polygon([(27.235,-8),(35.767,-8),(35.767,-1.945),(27.235,-4.976)])
 p.extrude(seat,21.958,LOW,0x737B79,bulb(WHITE,.046),STONE)
 for a,b in edge_loop(g):
  if a[1]<-4.9 and b[1]<-4.9:continue
  screen(p,a,b,.024,LOW-.279,6,2.072,0x476672,0x7B8D95,0x817F77,1.645,.131,.414,5,seed=int(abs(a[0])),glow=.627,step=4)
  side_line(p,a,b,.136,.61,2.054,0xAB9F87,LOW-1.093,bulb(WHITE,.149),MARBLE)
  side_line(p,a,b,.287,.874,.177,0xCFC6AA,20.829,bulb(WHITE,.863),LED)
  side_line(p,a,b,.304,.867,.251,0xCFC6BC,LOW-.164,bulb(WHITE,.879),METAL)
  if hypot(a[0]-b[0],a[1]-b[1])>3:railpath(p,[(*a,PLAZA),(*b,PLAZA)],.063,1.238,TRIM,2.221,bulb(WHITE,.258),True)
 mall_edge(p);courtyard(p,seat);apron(p)
 p.export(m,'成都 IFS · 裙楼与空中花园',oid=MALL,use='retail',span=LOW,key='0_0',floors=7,area=round(g.area,2),source='photo',basis='照片与装置比例估算',detailText='38.86 米为估计平台高度，原始地图估计 21 米。商铺外凸体、露台、天窗和 15 米攀墙熊猫按多时期照片建模，店招仅用于辨识，灯光与花园布置为示意。',replaces=[MALL],planting=p.trees,links=['https://www.benoy.com/projects/chengdu-ifs','https://wadeandleta.com/works/stop-listen-look','https://sichuan.scol.com.cn/ggxw/202108/58244395.html'])
 publish(m,'ifsmall')
 print('panda on frontage',p.geo(-.181,-5.676),'rooftop',p.geo(.221,.781))
if __name__=='__main__':
 register_mall();make()