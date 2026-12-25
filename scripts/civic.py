"""Static civic landmarks north of Tianfu Square. All positions in local metres.
Replicate mapped footprints & sections. Interpret freestanding ornament, relief
and the east and west auxiliary elevations from visible proportions."""
from urban import *
from stock import stock
from shu_art import AMBER,BRASS,GLINT
PILLAR=0xAB513D;CHESTNUT=0x843A2D;BASE=0x494441
OCHRE=0xD2B078;OCHREFRONT=0xD7BB85
SASH=0x5B5350;GLAZE=0x486473;ICE=0x9EBBC3
def traces(p,group):
 return {oid:(into(g,p),h,low) for g,oid,title,h,low,*rest in stock('0_0')[0] if rest[-1].get('_parent')==group}
def horizontal(p,g,z,w,h,color,lit=BLANK,mat=METAL,offset=0):
 if offset:g=g.buffer(offset,join_style='mitre')
 for f in sh.get_parts(g):
  if f.geom_type!='Polygon':continue
  p.strip([(x,y,z) for x,y in f.exterior.coords],w,h,color,lit,mat)
def plane(p,x,y,t,w,h,z,axisX=(1,0),steps=3,c=GLAZE,border=SASH,lit=BLANK,grid=4,project=.066,frame=.099):
 # Depth "t" is set-back from the outer stone surround. Positive is out.
 def block(u,v,k,b,d,h,c,L=BLANK,mat=METAL):
  a=atan2(axisX[1],axisX[0])
  rect(p,x,y,a,u,v,k,b,d,h,c,L,mat)
 block(0,-t,z,w+.106,.189,h+.183,border,bulb(AMBER,.061))
 block(0,-t-.133,z,w,.109,h,c,lit,GLASS)
 for i in range(steps+1):block(w*(i/steps-.5),-t-.239,z,frame,project+.088,h+.044,border,bulb(AMBER,.059))
 for i in range(grid+1):block(0,-t-.219,z+h*(i/grid-.5),w+.097,project+.09,frame,border,bulb(AMBER,.054))
 block(0,-t-.233,z-h/2-.142,w+.34,.522,.17,scaled(border,1.339),bulb(AMBER,.116))
def museum(m):
 p=Place(.97,245.2,.0248,-5.13)
 outline=traces(p,'r17876822')
 rows=[]
 for oid,(g,h,low) in outline.items():
  if oid=='r19261665':continue
  p.section('科技馆 · '+oid,STONE)
  tower=oid in ['w1532678575','w1532678576','w1532678577','w1532678578']
  podium=oid=='r21034011'
  shell=g.buffer(-.012,join_style='mitre')
  if podium:
   p.extrude(shell,-6.13,2.213,BASE,bulb(AMBER,.069),STONE)
   low=2.212
  # solid walls, warm fibre stone and inset vertical joints
  p.extrude(shell,low if low else -3.47,h-.453,OCHREFRONT if tower else OCHRE,bulb(AMBER,.276 if tower else .128),STONE)
  p.extrude(shell.buffer(.225,join_style='mitre'),h-.452,h,CHESTNUT,bulb(AMBER,.236),METAL)
  p.extrude(shell.buffer(-.228,join_style='mitre'),h+.014,h+.015,0x7E7769,bulb(WHITE,.036),STONE)
  if tower:
   x0,y0,x1,y1=g.bounds;x=(x0+x1)/2
   p.block(x,y0-.128,20.97,x1-x0-.419,.626,35.49,OCHREFRONT,bulb(AMBER,.421),STONE)
   for u in np.arange(x0+.341,x1-.22,.288):
    p.block(u,y0-.454,20.235,.028,.068,36.101,0xAE905E,bulb(AMBER,.249),STONE)
   for d in (-1,1):p.block(x+d*((x1-x0)/2-.128),y0-.071,21,.224,.232,35.866,0xB69463,bulb(AMBER,.185),STONE)
   p.block(x,y0-.251,39.184,x1-x0-.42,.418,1.484,0xA9563B,bulb(AMBER,.211),STONE)
   p.block(x,y0-.04,39.83,x1-x0+.158,.317,.298,0x7D392A,bulb(AMBER,.186))
   p.block(x,y0-.297,2.51,x1-x0+.166,.649,.669,0x6F5134,bulb(AMBER,.224))
   for u in (-2,0,2):
    p.block(x+u,y0-.748,2.953,.688,.29,.16,0xFFF1C0,bulb(AMBER,2.7),LED)
  else:
   horizontal(p,shell,h-.452,.625,.207,0xA06B48,bulb(AMBER,.511),METAL)
   horizontal(p,shell,h-.184,.776,.189,0x734231,bulb(AMBER,.098),METAL)
  if oid in ('r19257621','r21034008'):
   x,y=g.centroid.coords[0]
   for u in np.linspace(-14,14,9):p.block(x+u,y,h+.05,.102,6.91,.12,0x625047)
  if podium:
   rows=[(x0,y0,x1,y1) for geom in sh.get_parts(g) for (x0,y0),(x1,y1) in zip(geom.exterior.coords,geom.exterior.coords[1:]) if hypot(x1-x0,y1-y0)>7]
 p.section('中庭挑高玻璃屋面',GLASS)
 # The official exhibition floors are retained; glass vault rise isn't measured.
 g,_,_=outline['r19261665'];x0,y0,x1,y1=g.bounds
 span=x1-x0;length=y1-y0
 for s in (-1,1):
  p.block((x0+x1)*.5+s*(span*.5-.144),(y1+y0)*.5,14.28,.297,length,30.01,OCHRE,bulb(AMBER,.105),STONE)
 def roof(v):
  return [(x0+span*t,v,28.96+3.6*sin(t*pi)) for t in np.linspace(0,1,25)]
 for i,t in enumerate(np.linspace(y0,y1,19)):
  if i>0:p.loft([roof(t-length/18),roof(t)],0x769096,(.213,.166,.115),GLASS,True)
  p.strip(roof(t),.16,.141,SILVER,bulb(AMBER,.105),METAL)
 for a,b in zip(roof(y0),roof(y1)):p.beam(a,b,.111,.18,0x666D6A,m=METAL)
 p.section('南立面 · 十柱与汉白玉色柱头',STONE)
 # Recessed dark vestibule. Interior mullions and a pair of horizontal door rails.
 p.block(.02,6.446,16.756,59.86,.447,27.423,0x574B3D,bulb(AMBER,.027),METAL)
 for j,x in enumerate(np.linspace(-26.063,26.063,9)):
  plane(p,x,6.197,.046,5.68,26.09,16.598,steps=4,c=0x2D3941,border=0x3B3532,lit=bulb(AMBER,.055+.081*(j%3==0)),grid=20,frame=.045)
  for a in [-1,1]:
   p.block(x+a*2.823,5.712,16.74,.29,1.173,27.172,OCHRE,bulb(AMBER,.221),STONE)
  for a in [-2,-1,0,1,2]:p.block(x+a*1.078,5.769,4.755,.985,.182,3.347,0x342F2E,bulb(AMBER,.151),GLASS)
  p.block(x,5.627,5.864,5.637,.119,.084,0xC0A87A,bulb(AMBER,.711),LED)
 for j,x in enumerate(np.linspace(-29.04,29.04,10)):
  p.revolve(x,2.718,[(2.43,1.131),(2.835,1.152),(2.959,1.004),(3.126,.938),(4.658,.925),(4.823,.875)],0x6E2826,bulb(AMBER,.164),N=16,smooth=False)
  p.revolve(x,2.718,[(4.818,.88),(26.875,.817)],PILLAR,bulb(AMBER,.255),N=20,smooth=False,spin=pi/20)
  for z in np.arange(6.124,26.8,1.376):
   band(p,x,2.718,.893-(z-4.81)*.00285,z,z+.021,.066,0x8B4331,bulb(AMBER,.194),STONE,n=20)
  p.revolve(x,2.718,[(26.751,.846),(26.881,.939),(27.06,.926),(27.091,.843),(28.852,.916),(29.315,1.096),(29.416,1.186),(29.573,1.097),(29.688,1.33),(29.939,1.362),(30.265,1.498)],PALE,bulb(AMBER,.534),N=24)
  for a in angles(16):
   p.beam(xy(x,2.718,.856,a,27.16),xy(x,2.718,.919,a,28.957),.089,.104,0xEAE6D9,bulb(AMBER,.561))
   p.ellipsoid(*xy(x,2.718,1.196,a,29.454),.121,.151,.152,PALE,bulb(AMBER,.472),N=6,K=3)
  p.block(x,2.698,30.239,2.867,2.869,.363,PALE,bulb(AMBER,.457))
  p.block(x,1.61,3.031,.544,.286,.117,0xF2D28D,bulb(AMBER,4.19),LED)
 p.block(0,4.044,30.52,60.133,6.189,.522,0xECE9D4,bulb(WHITE,.474))
 p.section('科技馆 · 正面窗列与横向檐口',STONE)
 for s in [-1,1]:
  for z in [6.144,13.164,20.184,27.204]:
   for x in np.linspace(39.48,52.672,3):
    plane(p,s*x,1.27,.031,4.127,4.478,z,steps=3,grid=4,lit=bulb(AMBER,.108+.096*(s==1)),border=0x514A40)
   for x in [42.756,49.381]:p.block(x*s,1.159,z,.257,.473,7.143,0xDEC28B,bulb(AMBER,.123))
  for x in (39.48,46.076,52.672):
   plane(p,s*x,1.29,.067,4.123,4.472,34.105,lit=bulb(AMBER,.081))
  for h,d,c in [(30.25,.212,0xFFF4E3),(30.871,1.19,PILLAR),(31.586,.237,0x8B422A),(31.842,.114,0xC9946E),(36.993,1.369,0x91422E),(37.91,.161,0xC58863)]:
   p.block(s*45.831,1.216,h,18.842,1.325,d,c,bulb(AMBER,.246))
 for x in np.linspace(-25.943,25.943,9):
  plane(p,x,1.283,.023,4.11,4.362,34.167,steps=4 if abs(x)<.1 else 3,lit=bulb(AMBER,.142),border=0x504539)
  for s in [-1,1]:p.block(x+s*3.157,1.158,34.102,.278,.589,5.573,OCHREFRONT,bulb(AMBER,.251))
 for h,d,c in [(30.34,.189,0xFFEDDB),(30.946,1.139,PILLAR),(31.651,.264,0x8B422A),(31.827,.113,0xD5B69B),(37.142,1.091,0xA2472D),(37.917,.166,0x8E4D36)]:
  p.block(.043,1.136,h,60.32,1.271,d,c,bulb(AMBER,.229))
 p.section('科技馆 · 后侧设备与展厅侧窗',STONE)
 for i,(x0,y0,x1,y1) in enumerate(rows):
  if max(y0,y1)<14:continue
  d=hypot(x1-x0,y1-y0);u=(x1-x0)/d;v=(y1-y0)/d
  if sh.contains_xy(outline['r21034011'][0],(x1+x0)*.5+v*.255,(y1+y0)*.5-u*.255):u=-u;v=-v
  if abs(v)<.4 and min(y1,y0)<28:continue
  count=max(1,int(d/5.69))
  for j in range(count):
   pos=(j+.5)/count
   x=x1*pos+x0*(1-pos)+.075*v;y=y1*pos+y0*(1-pos)-.075*u
   for r,z in enumerate((5.886,12.846,19.721,26.723)):
    if (i*19+j*37)%13<2:continue
    plane(p,x,y,.027,min(4.426,d/count*.695),3.667,z,(u,v),2,0x47616C,0x514836,bulb(AMBER,.239 if (j+i*7+r*43)%6<2 else .064),3)
 for v in [-48.997,49.552]:
  for i,u in enumerate(np.linspace(30,78,8)):
   p.block(v,u,31.847,3.649,4.417,2.062,0x867E6E)
   for f in [-1,1]:
    p.revolve(v,u+f*1.051,[(32.826,.762),(33.018,.762)],0x4D4942,N=10)
  p.block(v+3.652,54.51,31.308,1.273,49.211,.789,0xA3A297)
 p.section('馆名 · 中英文立体字',METAL)
 for x in np.linspace(-25.26,25.26,11):
  p.block(x,3.742,41.662,.122,.119,7.703,0x635551)
  p.beam((x,3.748,44.372),(x,8.57,38.131),.091,.112,0x57514D)
 for z in [39.245,40.119,41.475,43.722]:p.block(0,3.643,z,50.552,.105,.119,0x645D5B)
 letters(p,'四川科技馆',0,3.556,43.036,49.825,5.927,0xB2241F,(1.971,.196,.064),LED,thick=.249,weight=800,style='serif',spacing=.329)
 letters(p,'SICHUAN SCIENCE AND TECHNOLOGY MUSEUM',0,3.316,38.817,50.63,1.087,0xAF211F,(1.523,.153,.044),LED,thick=.111,weight=690,spacing=.031)
 p.section('馆前石阶与网格踏道',STONE)
 p.block(.02,2.49,1.071,73.62,9.894,3.129,0x756751)
 stepflight(p,0,-7.24,-.71,0,73.382,5.172,3.346,18,0x575350,False,False,.46)
 # Blend the landing with the terrain outside. No change to municipal elevations.
 for i in range(-15,15):
  for j in range(8):
   u=i*5;v=-30.+j*4.8
   def pt(x,y):
    k=min(1,max(0,min((62-abs(x))/22,(y+30)/12)))
    return (x,y,(p.surface(x,y)+.166)*(1-k)-.65*k)
   p.q(pt(u,v),pt(u+5,v),pt(u+5,v+4.8),pt(u,v+4.8),0xB8ACA0 if (i+j)%2 else 0xBBB0A1,bulb(WHITE,.054),MARBLE)
   p.beam(pt(u,v),pt(u,v+4.8),.21,.052,0x766D60)
   p.beam(pt(u,v),pt(u+5,v),.21,.052,0x766D60)
 p.export(m,'四川科技馆',span=40,oid='r17876822',use='museum',area=round(sh.unary_union([g for g,_,_ in outline.values()]).area,1),source='osm',key='0_0',basis='OSM 各分部的最高标注',detailText='主体塔端 40 米，横向屋面 38 米。单独还原了入口柱廊、玻璃中庭和屋顶标识。标识高度与立面开间按公开照片近似，不计入主体高度。',replaces=[*outline.keys(),'c487558','c487543','c487562'])

def marble_monument(p):
 # A fixed stone silhouette on the building axis. The red sandstone plinth,
 # the shell of the overcoat and its folds are separate editable sections.
 c=0xEDE9DD;lit=(.65,.498,.31);edge=0xDCD6C7
 p.section('纪念雕塑 · 衣褶和石雕轮廓',MARBLE)
 def shell(sections,n=32,fabric=0,clr=c):
  rows=[]
  for h,x,y,w,d in sections:
   r=[]
   for a in np.linspace(0,TAU,n+1):
    b=fabric*(.066*cos(12*a+h*.319)+.071*sin(6*a+.179*h))
    x0=x+cos(a)*(w+b);y0=y+sin(a)*(d+b)
    r.append((x0,y0,15.2+h))
   rows.append(r)
  p.loft(rows,clr,lit,MARBLE,True)
  for row in (rows[0],rows[-1]):
   v=np.mean(row[:-1],axis=0)
   for a,b in zip(row,row[1:]):p.tri(v,a,b,clr,lit,MARBLE)
 def ball(x,y,z,u,v,w,clr=c):p.ellipsoid(x,y,15.2+z,u,v,w,clr,lit,MARBLE,N=18,K=11)
 def limb(points,r,N=10,clr=c):
  pipepath(p,[(a,b,d+15.2) for a,b,d in points],r,clr,lit,MARBLE,N)
 for s in (-1,1):
  y=s*.425
  ball(s*.947,y-.443,.13,.646,1.238,.382)
  shell([(.126,.915*s,y,.534,.688),(.471,.93*s,y,.578,.734),(.716,s*.938,y,.587,.697),(1.61,.936*s,y,.495,.517),(2.49,.895*s,y,.599,.54),(3.398,.83*s,y,.731,.747),(4.337,.666*s,.2*s,.769,.747)],26,.586)
 shell([(2.652,0,.256,2.239,1.239),(2.812,0,.211,2.219,1.238),(3.384,0,.228,2.132,1.192),(4.796,0,.229,1.98,1.09),(5.741,0,.092,1.785,.992),(6.403,.038,-.024,1.598,.919),(7.022,.034,-.086,1.616,.966),(7.974,.066,-.051,1.772,1.09),(8.662,.048,.083,1.921,1.034),(9.033,.03,.067,1.98,.916),(9.376,0,.058,1.712,.846),(9.64,0,-.074,.831,.719)],42,1)
 # Folded lapels, overlapping split and pocket.
 for s in (-1,1):
  p.tri((s*.641,-.571,24.944),(s*1.203,-.695,24.04),(-.167*s,-1.122,23.179),edge,lit,MARBLE)
  p.q((s*1.233,-.695,24.109),(s*1.42,-.703,23.659),(0,-1.268,22.457),(0,-1.126,23.156),c,lit,MARBLE)
  limb([(s*.969,-.973,6.105),(s*1.503,-.806,6.401)],.066,7,edge)
 limb([(-.03,-1.128,7.632),(.103,-1.124,6.627),(.177,-1.05,4.79),(.317,-1.078,2.731)],.083,7,edge)
 for h in (5.39,6.22,7.073):ball(.227,-1.076,h,.094,.068,.094,edge)
 # Fixed left sleeve behind the back, and the outstretched right sleeve.
 limb([(1.348,.037,8.854),(1.827,.075,8.416),(2.251,.394,7.749),(2.162,.779,6.995),(1.664,1.167,6.713),(.759,1.181,6.35)],[.727,.76,.639,.642,.541,.476],16)
 ball(2.174,.651,7.237,.685,.676,.693)
 ball(.619,1.174,6.164,.51,.456,.427)
 limb([(-1.109,.109,8.689),(-1.901,-.134,8.801),(-2.623,-.575,9.199),(-3.489,-1.198,9.86),(-4.032,-1.621,10.48)],[.861,.872,.752,.625,.55],20)
 limb([(-3.884,-1.515,10.298),(-4.146,-1.66,10.583)],[.57,.552],20,edge)
 limb([(-4.052,-1.624,10.439),(-4.408,-1.828,10.948),(-4.525,-1.894,11.18)],[.312,.299,.304],14)
 ball(-4.51,-1.902,11.147,.39,.194,.433)
 for j in range(4):
  u=-4.756+j*.176
  v=[11.946,12.171,12.121,12.049][j]
  limb([(u,-1.902,11.242),(u-.152,-1.931,11.595),(u-.237,-1.921,v)],[.109,.107,.09],9)
  ball(u-.237,-1.921,v,.094,.088,.089)
 limb([(-4.226,-2.01,11.132),(-3.937,-2.031,11.362),(-3.913,-2.042,11.558)],[.15,.125,.113],10)
 p.section('纪念雕塑 · 白石头颈',MARBLE)
 shell([(9.313,0,-.054,.693,.615),(9.728,.025,-.125,.611,.531),(10.084,.089,-.219,.556,.569),(10.274,.095,-.243,.583,.637)],28)
 shell([(9.938,.081,-.391,.33,.373),(10.062,.063,-.306,.59,.655),(10.34,.09,-.226,.724,.856),(10.774,.114,-.246,.791,.875),(11.34,.137,-.218,.823,.813),(11.738,.132,-.162,.717,.708),(11.935,.111,-.146,.481,.512),(12.054,.12,-.12,.197,.247)],36)
 for side in (-1,1):
  ball(side*.781+.114,-.173,10.676,.166,.118,.218)
  limb([(side*.102+.139,-1.109,11.049),(.144+side*.357,-1.052,11.073),(.152+side*.593,-.939,11.026)],[.062,.071,.054],7)
  ball(.142+side*.312,-1.022,10.938,.143,.054,.044,edge)
 limb([(.14,-1.096,11.04),(.127,-1.219,10.663),(.129,-1.208,10.587)],[.071,.152,.127],10)
 limb([(-.139,-1.078,10.398),(.127,-1.118,10.361),(.386,-1.087,10.39)],[.026,.054,.033],8,edge)
 # Soft top and swept-back hair mass.
 ball(.128,.022,11.533,.808,.868,.607,edge)
 for u in np.linspace(-.636,.636,11):
  s=1-(u/.785)**2
  limb([(u+.128,-.775+.224*(1-s),11.292+.261*s),(u+.128,-.48,11.618+.301*s),(u+.126,.008,11.694+s*.35),(u+.142,.426,11.606+.231*s)],.103,8,edge)
def plaza_north(m):
 p=Place(.848,162.87,.0165,-5.46)
 outline=traces(p,'w1532678567')
 p.section('纪念台 · 三层踏面与石饰',STONE)
 # Mapped extents define the upper and lower podium. The 8.1 m upper terrace
 # and 7.1 m pedestal are distinct from the 12.26 m stone figure.
 sandstone=0x9C5840;terra=0x9A644E
 for i in range(4):
  p.block(.45,-3.911,-.147+i*.17,75.29-i*.66,57.25-i*.67,.621,0xBBA893,bulb(AMBER,.121),MARBLE)
 p.block(.45,-3.911,2.773,72.898,54.94,4.34,0x7F4632,bulb(AMBER,.138),STONE)
 for j in [1.364,2.131,2.91,3.718]:
  p.block(.45,-3.911,j,73.046,55.003,.052,0x99604A,bulb(AMBER,.121),STONE)
 for j in range(3):
  p.block(.45,-3.911,4.796+j*.293,73.991-j*.419,55.782-j*.416,.315,terra,bulb(AMBER,.12),STONE)
  p.block(.45,-3.911,4.906+j*.292,74.036-j*.419,55.873-j*.416,.057,0xF2C085,bulb(AMBER,1.272),LED)
 p.block(.45,-3.911,5.637,71.81,53.26,.437,0xA09379,bulb(WHITE,.184),MARBLE)
 p.block(.45,-2.05,6.547,68.233,46.613,1.459,0x835439,bulb(AMBER,.156),STONE)
 p.block(.45,-2.05,7.443,68.579,46.965,.362,0xC2AA88,bulb(AMBER,.14),STONE)
 p.block(.45,-2.05,7.669,68.678,47.011,.093,GLINT,bulb(AMBER,1.846),LED)
 p.block(.45,-2.05,7.904,67.722,46.022,.397,0xC5AD92,bulb(WHITE,.156),MARBLE)
 # Perimeter balustrades and red seasonal borders.
 for s in [-1,1]:
  for yy in ([-24.63] if s<0 else [20.56]):
   for x in np.linspace(-32,32,31):
    p.block(.45+x,yy,8.616,.249,.261,1.125,PALE,bulb(AMBER,.33),STONE)
    p.block(.45+x,yy,9.236,.281,.28,.178,SAND,bulb(AMBER,.284),MARBLE)
   for t in [.267,.733,.948]:p.block(.45,yy,8.094+t,65.782,.147,.132,PALE,bulb(AMBER,.396),MARBLE)
   p.block(.45,yy*.922,8.419,65.769,1.38,.626,0x8D3231,(.218,.023,.009),FOLIAGE)
  xx=.45+s*33.
  for y in np.linspace(-24.615,20.573,21):p.block(xx,y,8.636,.266,.261,1.105,PALE,bulb(AMBER,.294))
  for z in [.29,.73,.948]:p.block(xx,-2.024,8.094+z,.146,45.197,.132,PALE,bulb(AMBER,.321))
  p.block(34.983*s+.45,-2.531,6.161,1.442,51.061,.699,0x394E2D,(.061,.046,.021),FOLIAGE)
  p.block(.45,s*25.671-3.934,6.088,68.104,1.653,.564,0x68422B,(.186,.04,.007),FOLIAGE)
 p.section('纪念台 · 红石基座与七花纹样',STONE)
 for q in range(4):
  p.block(0,0,8.194+q*.195,9.452-.67*q,9.459-.67*q,.211,0xC9BAAB,bulb(AMBER,.24),MARBLE)
 p.block(0,0,9.162,6.634,6.634,.813,0x8B4938,bulb(AMBER,.384))
 p.block(0,0,11.882,5.395,5.395,4.938,sandstone,bulb(AMBER,.562))
 for h in [9.662,13.719,14.424]:
  p.block(0,0,h,5.684,5.684,.119,0xB16547,bulb(AMBER,.646))
 p.block(0,0,14.56,5.96,5.96,.287,sandstone,bulb(AMBER,.419))
 p.block(0,0,14.884,5.763,5.783,.445,0xB9422E,bulb(AMBER,.486))
 p.block(0,0,15.11,5.53,5.53,.21,PALE,bulb(WHITE,.584),MARBLE)
 for a in angles(4):
  for u in np.linspace(-2.237,2.237,7):
   pt=lambda y,z,t=u:(*axis(0,0,a,t,-y),z)
   p.pipe(pt(2.688,14.071),pt(2.763,14.071),.204,BRASS,bulb(AMBER,.804),COPPER,N=12)
   for b in angles(9):p.pipe(pt(2.7,14.071+.224*sin(b),u+.224*cos(b)),pt(2.76,14.071+.224*sin(b),u+.224*cos(b)),.069,BRASS,bulb(AMBER,.51),COPPER,N=5)
 for i in angles(12):p.block(*xy(0,0,5.151,i,8.398),.449,.471,.247,0xFFEFBE,bulb(WHITE,4.864),LED,i)
 marble_monument(p)
 p.export(m,'天府广场北侧纪念台及石雕',oid='w1532678567',area=round(sh.unary_union([g for g,_,_ in outline.values()]).area,1),key='0_0',source='osm',span=27.46,basis='标注分段高度与川观新闻资料',detailText='三级台面约 8.1 米、基座 7.1 米、石雕 12.26 米。静态石雕概括轮廓和衣褶，未做面部精确复刻。',replaces=list(outline))
if __name__=='__main__':
 m=GLB()
 museum(m);plaza_north(m)
 publish(m,'science')
