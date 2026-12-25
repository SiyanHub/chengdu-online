"""Architectural interpretations of three public street facades of housing compounds.
Scale inferred from the adjacent towers, overall layout from available front photographs.
Gate origins are compositional: never used as a navigation node or as a source map edit.
"""
from sitework import *
from stock import stock
from base import read,dump,rect
from signs import letters
from shapely.geometry import box,Polygon,LineString,Point
from random import Random
from yl_furnish import cycle,bench
from yl_lanes import flower
from math import radians
from pathlib import Path
HONEY=(1.,.56,.255)
WAX=(1.,.793,.611)
iron=0x3e3e3b;black=0x303435;cedar=0x4c3429;sand=0xccbda4
gold=0xc09457;blue=0x52707b;granite=0x746d65;linen=0xd5c9af;shell=0xe1dac8
light=0xffdfae
plants=[0x486736,0x3f5b31,0x5a7133,0x5c7637,0x86a346,0x525d25,0x733f35,0x405938]
def dress(p,x,y,b,t,w,d,c,bays=4,belt=True):
 # The plinth and reveals are cut apart rather than drawn as black stripes.
 p.block(x,y,.5*(b+t),w-.03,d-.03,t-b,scaled(c,.58),m=STONE)
 shank=(t-b)/bays
 for i in range(bays):
  z=b+(i+.5)*shank
  p.block(x,y,z,w,d,shank-.014,scaled(c,1.016-((i+2)%5)*.011),m=STONE)
 if belt:
  p.block(x,y,b+.149,w+.12,d+.12,.298,granite,m=STONE)
  p.block(x,y,b+.321,w+.153,d+.153,.063,scaled(granite,1.28),m=STONE)
  p.block(x,y,t-.054,w+.12,d+.12,.113,scaled(c,.92),m=STONE)
def lantern(p,x,y,z,w=.246,h=.607):
 p.block(x,y,z,w*.85,w*.85,h,light,bulb(HONEY,2.788),LED)
 for edge in [-1,1]:
  p.block(x,y,z+edge*h*.498,w,w,.068,cedar,m=METAL)
  for side in [-1,1]:p.block(x+edge*w*.419,y+side*w*.419,z,.027,.029,h,cedar,m=METAL)
 p.block(x,y,z+h*.556,w*1.24,w*1.24,.047,black,m=METAL)
 p.luminaire(x,y-.32,z,3.873,.394)
def fence(p,L,R,y,height=1.919,brick=linen):
 span=R-L
 if span<.6:return
 n=ceil(span/2.86)
 for i,x in enumerate(np.linspace(L,R,n+1)):
  z=p.surface(x,y)
  if i%2==0 or i==n:
   dress(p,x,y,z+.015,z+height+.162,.358,.426,brick,4)
   p.block(x,y,z+height+.204,.577,.59,.092,shell,m=MARBLE)
  else:p.block(x,y,z+.523*height,.096,.123,height,black,m=METAL)
  if i==n:break
  B=x+span/n;z1=p.surface(B,y)
  p.beam((x,y,z+.191),(B,y,z1+.191),.366,.318,grey:=0x807970,m=STONE)
  p.beam((x,y,z+.384),(B,y,z1+.384),.398,.11,scaled(grey,1.318),m=MARBLE)
  for h in [.477,height-.282,height-.148]:p.beam((x,y,z+h),(B,y,z1+h),.069,.059,black,m=METAL)
  for j in range(16):
   a=(j+.5)/16;X=x+a*(B-x)
   h=z+a*(z1-z)
   p.block(X,y,h+.5*(height+.413),.041,.054,height-.436,iron,m=METAL)
   if (i*16+j)%4==2:p.block(X,y,h+height-.146,.079,.085,.113,0x7c6d52,m=METAL)
def hedge(p,x,y,w,d,ns,ht=.55,c=0x465f2c):
 rx=ns.uniform
 g=box(x-w*.5+.09,y-d*.5+.09,x+w*.5-.09,y+d*.5-.09).buffer(.091,quad_segs=2)
 drape(p,g,.165,0x585139,m=FOLIAGE)
 coping(p,g,.258,.131,.28,0xafa794)
 count=max(6,int(6.1*w*d))
 # Graded masses of clipped evergreen shrubs with a broken, irregular outer edge.
 for j in range(max(3,int(2.33*w))):
  t=x-w*.5+.19+j*(w-.38)/(max(3,int(2.33*w))-1)
  for v in np.linspace(y-d*.267,y+d*.267,max(2,int(d*1.5))):
   high=ht*rx(.855,1.124)
   p.ellipsoid(t,v,p.surface(t,v)+.185+high*.572,.395,min(.562,d*.358),high*.611,scaled(c,rx(.77,1.19)),m=FOLIAGE,N=6,K=4)
 for j in range(count):
  X=x+rx(-.5,.5)*(w-.261);Y=y+rx(-.5,.5)*(d-.218)
  Z=p.surface(X,Y)+.253
  if j%4==3:
   flower(p,X,Y,Z,rx(.121,.244),ns.choice(plants),ns)
  else:
   r=rx(.07,.235)
   col=ns.choice(plants) if Y<y-d*.354 else scaled(c,rx(.831,1.363))
   p.ellipsoid(X,Y,Z+rx(.322,1.)*ht,r,r*.947,r*1.03,col,BLANK,FOLIAGE,N=6,K=3)
   if ns.random()<.13:
    col=ns.choice([0xefce94,0xed9d8b,0xdf7fa7,0xe75a5e])
    for j in range(7):
     a=2.41*j
     p.ellipsoid(X+cos(a)*r,Y+sin(a)*r,Z+.668*ht+.057*cos(a*2),.047,.048,.049,col,BLANK,FOLIAGE,N=4,K=2)
def bright(p,x,y,z,w):
 p.block(x,y,z,w,.07,.048,0xffebcb,bulb(WAX,2.11),LED)
 p.luminaire(x,y-.256,z-.277,5.1,.527)
def cabin(p,x,y,w,d,h,wall=linen):
 z0=p.surface(x,y)
 dress(p,x,y,z0-.066,.996,w,d,wall,3,False)
 p.block(x,y,1.057,w+.195,d+.207,.124,0x7a756f,m=MARBLE)
 p.block(x,y,1.778,w-.213,d-.213,1.37,0x527281,bulb(WAX,.082),GLASS)
 for s in [-1,1]:
  for i in [-1,0,1]:
   p.block(x+w*.43*i,y+s*(d*.5-.091),1.787,.067,.117,1.412,iron,m=METAL)
   p.block(x+s*(w*.5-.101),y+d*.431*i,1.787,.124,.068,1.412,iron,m=METAL)
  for t in [-1,1]:
   p.block(x+(w-.231)*s*.5,y+(d-.239)*t*.5,1.741,.297,.311,1.39,wall,m=STONE)
 for z in [1.167,2.111,2.453]:p.block(x,y,z,w-.107,d-.104,.046,iron,m=METAL)
 dress(p,x,y,2.489,h,w+.07,d+.06,wall,2,False)
 p.block(x,y,h-.079,w+.348,d+.421,.131,iron,m=METAL)
 bright(p,x,y-d*.555,h-.165,w*.719)
def bolt(p,x,y):
 z=p.surface(x,y)
 p.revolve(x,y,[(z+.091,.159),(z+.198,.159),(z+.242,.081),(z+.719,.081),(z+.766,.057)],0x868789,m=METAL,N=11)
 for k in range(2):
  p.revolve(x,y,[(z+.505+.102*k,.082),(z+.554+.102*k,.082)],0xede6c2,bulb(WAX,.14),METAL,N=11)
def paving(p,idx,x0,x1,front,S,N=19):
 rng=Random(175*idx)
 tiles=88+(idx-1)*3
 # Drape the edge and all transverse bands on the same elevation triangles as the stream.
 road='w337846678' if idx==3 else 'w863844280'
 line=next(into(g,p)for oid,g,*_ in data('traffic/'+p.key)[0] if oid==road and g.distance(Point(*p.xy))<25)
 lane=line.buffer(7.002 if idx==3 else 3.613,quad_segs=2,cap_style=2,join_style=2)
 region=sh.set_precision(box(x0,front-2.41,x1,1.41)-lane,.001)
 border=region.boundary.intersection(box(x0+.021,front-2.35,x1-.021,front+1.75))
 for part in sh.get_parts(border-box(-S-.216,-26,S+.216,-4)):
  if part.geom_type!='LineString':continue
  path=np.asarray(sh.segmentize(part,2.52).coords)
  for (ax,ay),(bx,by) in zip(path,path[1:]):
   p.beam((ax,ay,p.surface(ax,ay)+.119),(bx,by,p.surface(bx,by)+.119),.188,.108,0xa29f98,m=STONE)
 drape(p,region,.137,0xb9b2a6,m=tiles)
 for x in np.arange(x0+4,x1,6):
  drape(p,box(x-.081,front,x+.081,1.441)&region,.147,0x8d877e,m=STONE)
 for y in [front+.133,front+.43,-.767]:
  drape(p,box(x0,y-.067,x1,y+.093)&region,.152,0x878784,m=STONE)
 for s in [-1,1]:
  l,r=(x0,-S-.021) if s<0 else (S+.016,x1)
  if r-l<.5:continue
  for d in [0,.319]:
   drape(p,box(l,front+1.29+d,r,front+1.601+d),.155,0xc69959,m=tiles+1)
  edge=r if s<0 else l
  drape(p,box(edge-.331,front+1.204,edge+.313,front+2.04),.164,0xdeb571,m=tiles+2)
  
 center=box(-S,front-1.19,S,N)-lane
 drape(p,center,.181,0x948c7e,m=MARBLE)
 for s in [-1,1]:
  for j in [0,.41]:
   X=s*(S-j)
   drape(p,box(X-.086,front-1.19,X+.086,N)-lane,.194,0xd2cdc0,m=MARBLE)
  for j in range(3):
   bolt(p,s*(S+.378+j*1.21),front+.704)
 for i in range(8):
  X=rng.uniform(4.,14.)*(-1 if i%2 else 1)
  Y=rng.uniform(front+2.88,-2.181)
  z=p.surface(X,Y)
  p.revolve(X,Y,[(z+.145,.261),(z+.161,.256)],0x666360,m=METAL,N=16)
  for j in range(5):p.block(X+.072*(j-2),Y,p.surface(X,Y)+.168,.024,.321,.012,iron,m=METAL)
def add_tree(p,u,v,H,R,kind,seed):
 p.plants.append([*np.round([*p.geo(u,v),p.elev+p.surface(u,v)+.112,H,R],3),kind,seed%220])
def growth(p,idx,extent,cross,S,span):
 rng=Random(idx*491)
 for s in [-1,1]:
  # Continuous planted strips separated by pavement and a street-side colonnade.
  for j in range(1+int((extent-span-1.2)//6.24)):
   pos=span+2.96+6.24*j
   if pos>extent-2.27:continue
   hedge(p,s*pos,-1.685,5.965,1.857,rng,.701)
   add_tree(p,s*pos,-1.514,rng.uniform(6.2,9.001),rng.uniform(1.946,2.409),int(j%3>0),rng.randrange(230))
   if s<0 and j%3==1:bench(p,s*pos,-3.576)
  for j in range(4):
   x=s*(14.477+7.356*j)+(.468 if s>0 else -.677)
   if abs(x)>extent-1.045 or (idx==3 and s>0 and j==0):continue
   y=cross+2.891
   hedge(p,x,y,2.561,1.419,rng,.35,0x77843b)
   add_tree(p,x,y,rng.uniform(6.41,8.59),rng.uniform(2.15,2.716),int(j%2==0),rng.randrange(191))
  for j in range(4):
   x=s*(9.511+.876*j);y=cross+2.72+.118*(j%2)
   if idx==3 and s==1:continue
   cycle(p,x,y,radians(57+j*7),j%5)
def jinjiang2(p):
 rng=Random(69)
 p.section('二期 · 楼前铺装与沿街绿化',MARBLE)
 paving(p,1,-43.,43.,-10.92,3.87,25.68)
 growth(p,1,43.,-10.92,3.9,9.1)
 # Blue pedestrian strip on the side of the hardscape.
 drape(p,box(-3.744,-10.92,-2.268,23.724),.201,0x427689,m=MARBLE)
 for x in [-3.696,-2.376]:drape(p,box(x-.032,-10.911,x+.032,23.71),.207,0xd2dfdf,m=MARBLE)
 for j in range(9):
  v=-10.36+j*.807
  drape(p,box(-1.863,v,1.819,v+.405),.212,0xdddacf,m=STONE)
 for a,b in [(-41,-8.447),(8.447,41)]:fence(p,a,b,.361,1.827)
 for s in [-1,1]:
  hedge(p,8.03*s,-2.88,2.907,1.111,rng,.532)
  hedge(p,6.642*s,3.742,4.05,1.671,rng,.761)
  # Raised entrance planting.
  add_tree(p,7.51*s,3.948,5.71,1.834,0,95+s)
  for i in range(2):bolt(p,(2.148+i*.016)*s,-2.096+i*3.833)
 p=p.frame
 p.section('米色双亭 · 柱脚与分缝石材',STONE)
 for s in [-1,1]:
  cabin(p,s*6.428,.532,3.456,3.215,3.764,shell)
  for d in [-1,1]:
   x=(4.454 if d<0 else 8.333)*s
   for y in [-1.183,1.984]:
    dress(p,x,y,-.247,4.537,.789,.845,shell,9)
    p.block(x,y,4.354,1.028,1.014,.188,granite,m=METAL)
    p.block(x,y,4.558,1.119,1.084,.24,linen,m=MARBLE)
    if y<0:
     lantern(p,x,-1.694,2.234,.206,.713)
     p.block(x,y-.397,1.456,.579,.083,.102,sand,m=STONE)
  for y in [-1.27,1.947]:
   p.block(s*6.433,y,3.317,3.374,.173,.414,scaled(linen,1.01),m=STONE)
   for j in range(11):
    p.block(s*(4.94+j*.30),y-.132,3.305,.076,.135,.243,cedar,m=WOOD)
 p.section('锦江城市花园 · 挑檐格栅与立体题字',WOOD)
 for y in [-1.837,-.55,.69,2.301]:
  p.block(0,y,4.499,18.608,.222,.328,cedar,m=WOOD)
 for x in np.linspace(-8.945,8.945,27):
  p.block(x,.098,4.826,.227,6.38,.354,0x453930,m=WOOD)
  p.block(x,-3.055,4.827,.245,.154,.357,0x292d2d,m=METAL)
  p.block(x,.172,4.588,.123,5.522,.189,0x4e3932,m=WOOD)
 p.block(0,.058,4.958,17.943,4.388,.091,0x465457,m=METAL)
 for y in [-2.117,2.353]:
  p.block(0,y,4.586,18.87,.23,.257,0x35302d,m=METAL)
  p.block(0,y,5.081,18.812,.311,.137,0x45362f,m=METAL)
 # Individually separated pale glyphs on dark uprights.
 for x in np.linspace(-6.207,6.207,17):
  p.block(x,-2.379,5.567,.052,.071,1.04,iron,m=METAL)
 for z in [5.211,5.87]:p.block(0,-2.456,z,12.806,.113,.087,iron,m=METAL)
 letters(p,'锦江城市花园',-1.28,-2.516,5.64,9.782,1.104,0xf9f3e5,bulb(WAX,1.317),LED,thick=.137,weight=820,spacing=.319)
 letters(p,'2 期',5.108,-2.538,5.598,1.936,.896,0xf9f4e6,bulb(WAX,1.19),LED,thick=.125,weight=790,spacing=.156)
 for x in [-5.93,-2.604,0,2.604,5.93]:bright(p,x,-1.83,4.298,1.692)
def jinjiang3(p):
 rng=Random(3628)
 p.section('三期 · 门前树池与步道',STONE)
 paving(p,2,-41.35,41.35,-14.609,2.167,24.717)
 growth(p,2,41.35,-14.609,2.167,10.048)
 for x in [-4.866,5.491]:
  hedge(p,x,-2.06,5.141,1.892,rng,.681)
  add_tree(p,x,2.252,5.918,1.72,1,178 if x<0 else 79)
 for x in [-7.613,8.947]:add_tree(p,x,1.711,6.286,2.614,0,103 if x<0 else 134)
 for x in [-3.726,4.134]:
  hedge(p,x,2.476,2.41,2.612,rng,.78)
 for x in [-2.132,2.132]:
  for j in range(6):bolt(p,x,-8.411+j*1.171)
 for a,b in [(-40.,-6.714),(10.348,40.)]:fence(p,a,b,.19,1.915,shell)
 fence(p,-6.723,-2.053,.194,1.95,linen)
 p=p.frame
 p.section('浅色门柱与深色格栅',STONE)
 for s in [-1,1]:
  x=s*1.899
  dress(p,x,.09,-.124,3.628,.832,1.671,linen,8)
  p.block(x,.089,3.675,1.011,1.86,.134,scaled(linen,.85),m=STONE)
  p.block(x,.082,3.814,1.087,2.01,.133,shell,m=STONE)
  lantern(p,x,-.864,2.272,.278,.737)
  p.block(x,-.781,.645,.988,.161,.22,granite,m=STONE)
 for v in [-.594,.703]:
  p.block(0,v,3.068,5.321,.363,.416,cedar,m=WOOD)
  p.block(0,v,3.314,5.844,.224,.091,0x362822,m=WOOD)
  bright(p,0,v,2.813,2.667)
 for j in range(17):
  x=.324*(j-8)
  p.block(x,.032,3.453,.146,2.895,.216,0x513932,m=WOOD)
  p.block(x,-1.397,3.453,.151,.112,.218,black,m=METAL)
 p.block(0,.011,3.547,5.287,2.111,.073,0x3e443d,m=METAL)
 p.section('三期 · 园名景墙',STONE)
 dress(p,6.343,.09,-.194,2.362,8.107,.771,linen,6)
 for j in range(10):
  X=2.681+j*.816
  p.block(X,-.307,1.276,.803,.114,1.935,scaled(shell,rng.uniform(.938,1.025)),m=MARBLE)
  p.block(X,-.381,2.181,.799,.077,.114,sand,m=STONE)
 dress(p,10.481,.044,-.185,2.624,.524,1.01,linen,6)
 p.block(6.397,.014,2.32,8.417,1.072,.174,0xbfae93,m=MARBLE)
 letters(p,'锦江·城市花园',5.498,-.371,1.604,5.352,.661,0x49342e,bulb(WAX,.094),COPPER,thick=.084,style='serif',weight=790,spacing=.092)
 letters(p,'3期',9.132,-.371,1.617,1.184,.578,0x46352e,bulb(WAX,.09),COPPER,thick=.084,weight=765)
 for X in (3.844,6.221,8.213):bright(p,X,-.45,2.194,1.471)
def poly(p):
 rng=Random(341)
 p.section('上府 · 入口铺地及绿化',STONE)
 paving(p,3,-39.,37.,-9.358,5.277,23.47)
 growth(p,3,36.9,-9.358,5.277,11.85)
 for a,b in [(-38.7,-11.063),(10.761,36.9)]:fence(p,a,b,.288,2.133,sand)
 for s in [-1,1]:
  hedge(p,s*9.39,-3.31,6.072,2.128,rng,.854,0x41572e)
  hedge(p,s*9.646,5.675,4.001,4.887,rng,1.149,0x3c5427)
  hedge(p,s*7.052,11.833,2.726,5.77,rng,1.098,0x55682e)
  for j in range(3):
   add_tree(p,(9.047+j*.631)*s,4.973+j*4.811,8.142+j*.691,2.416+j*.084,int(j%2),27+32*j+s)
  for j in range(3):bolt(p,s*(5.994+j*.927),-4.864)
 p=p.frame
 p.section('深浅分色基座和暖色壁灯',STONE)
 for x,w in [(-10.413,1.226),(-5.92,1.357),(2.682,1.386),(6.39,1.147),(10.103,1.522)]:
  for y in [-1.014,1.931]:
   dress(p,x,y,-.144,5.103,w,1.512,sand,10)
   p.block(x,y,1.944,w+.155,1.66,.192,0x776044,m=STONE)
   p.block(x,y,.746,w+.254,1.776,1.165,0x8b745b,m=STONE)
   for z in [1.317,1.531,4.589]:
    p.block(x,y,z,w+.143,1.648,.105,0xb19a72,m=MARBLE)
   if y<0:
    p.block(x,-1.881,2.849,.552,.238,1.54,0x705637,m=COPPER)
    lantern(p,x,-2.114,2.846,.358,1.343)
 p.section('上府 · 门廊及层叠檐口',MARBLE)
 for L,R,z,c in [(-11.603,-5.622,5.071,sand),(-6.536,3.112,5.881,0xd2bc99),(2.244,7.12,5.172,sand)]:
  x=(L+R)*.5;w=R-L
  dress(p,x,.369,z-.815,z+.284,w,4.093,c,3,False)
  for dz,d,h,w0,col in [(-.842,4.348,.169,.191,0xa18e6f),(.281,4.277,.121,.141,linen),(.403,4.515,.11,.292,granite),(.551,4.651,.163,.45,shell)]:
   p.block(x,.369,z+dz,w+w0,d,h,col,m=MARBLE)
  for j in range(3):bright(p,x,.666-j*.833,z-.953,w*.661)
 p.section('石材题壁与金属字',STONE)
 dress(p,8.29,.454,1.193,7.451,4.874,3.964,0xbea27d,12)
 cap=Polygon([(5.88,7.39),(10.731,7.39),(10.731,8.762),(7.654,8.762)])
 p.extrude(cap,-1.492,2.413,scaled(sand,.91),m=STONE,fn=lambda X,Z,w:(X,.921-w,Z))
 for v in [-1.464,2.431]:
  p.beam((5.859,v,7.43),(7.652,v,8.773),.111,.141,linen,m=MARBLE)
  p.block(9.197,v,8.781,3.218,.13,.14,linen,m=MARBLE)
 for j in range(4):
  x=6.278+j*1.293
  p.block(x,-1.824,5.027,1.278,.394,4.77,scaled(0xdbc9a6,.95+.031*(j%3)),m=MARBLE)
  p.block(x,-1.887,7.414,1.286,.587,.144,shell,m=MARBLE)
 p.block(8.249,-1.719,6.66,5.092,.621,.086,0xab8958,m=COPPER)
 letters(p,'保利心语',8.323,-2.054,6.0,3.579,.739,0x694623,bulb(HONEY,.096),COPPER,thick=.114,style='serif',weight=823)
 letters(p,'上府',8.293,-2.047,4.286,2.505,1.143,0x5a381e,bulb(HONEY,.098),COPPER,thick=.109,style='serif',weight=809,spacing=.216)
 for j in range(7):
  x=-10.721+j*.876
  p.block(x,.431,2.273,.153,3.153,4.437,0x513c32,m=WOOD)
 p.block(-8.193,.362,1.854,3.594,2.626,3.491,0x4d5b5c,bulb(HONEY,.104),GLASS)
 for x in [-5.97,2.729,6.333,10.099]:
  p.block(x,-2.327,1.416,1.561,.365,.179,linen,m=MARBLE)
  p.luminaire(x,-2.444,2.663,6.519,.461)
 for s in [-1,1]:p.block(s*4.132-1.57,.398,4.85,1.246,4.163,.523,linen,m=MARBLE)

def run():
 layouts=[
   (1,'garden2','锦江城市花园二期 · 喜树街',952,'2_-2',7691.77436,-6910.68594,55.47,jinjiang2,44,-11.7,5.41,3.77,26.,['https://www.amap.com/place/B001C8MQUF']),
   (2,'garden3','锦江城市花园三期 · 喜树街',6427,'2_-2',7812.50116,-6724.83715,56.22,jinjiang3,42,-15.2,5.47,3.55,25.,['https://www.amap.com/place/B001C8OFBP']),
   (3,'shangfu','保利心语上府 · 富华南路',643,'-1_-3',-2290.21219,-12617.5842,-69.94,poly,39,-9.77,2.4,11.17,23.71,['https://www.polywuye.com/City/iteminfo/67/208'])]
 stats={}
 index=Path('viewer/next/landscapes.json')
 out=read(index) if index.is_file() else {}
 for idx,name,label,z,k,x,n,a,design,D,F,V,S,N,links in layouts:
  p=Place(x,n,radians(a))
  p.plants=[];p.key=k;p.frame=Place(x,n,radians(a))
  design(p)
  i,j=map(int,k.split('_'));l,b,r,u=rect(i,j)
  src=np.fromfile('city/v2/wood/'+k+'.bin','<i2').reshape(-1,6)
  X,Y=p.local(l+src[:,0]*.2,u-src[:,1]*.2)
  drop=((np.abs(X)<D)&(Y>=F)&(Y<V) | (np.abs(X)<S)&(Y<N)&(Y>=V))&(src[:,5]//256>2)
  out[name]={k:np.flatnonzero(drop).tolist()}
  crop=box(-D,F,D,V)|box(-S,V,S,N)
  nearby=outside(crop.envelope.buffer(3),p)
  rows=[into(g,p) for g,*r in stock(k)[0] if g.intersects(nearby) and r[3]<1.77]
  mask=sh.union_all(rows)
  pts=np.asarray(p.v+p.frame.v)
  ht=pts[:,2]-sitegrade(p,pts[:,:2])
  check=sh.contains_xy(mask.buffer(-.026),pts[:,0],pts[:,1])&(ht>.264)
  hit=int(check.sum())
  if hit:print(label,'contacts',hit, np.round([pts[check].min(axis=0),pts[check].max(axis=0)],1).tolist())
  names=['入口位置、窗格、铺装和门楼构件均由公开图片及周边住宅间距估算，非实测值。','门楼与景墙按街面照片及周边住宅间距推估，未核实所在的具体开口。','门楼构件参考街面照片。沿富华南路的摆放位置、材质、灯光和植被均为推估。']
  doc=GLB(dict(source='See research/houses.md. Architectural interpretation, not a surveyed entrance.'))
  topview=np.asarray(p.frame.v)[:,:2][np.asarray(p.frame.f)]
  g2=sh.polygons(topview)
  g2=sh.set_precision(g2[sh.area(g2)>.00001],.0001)
  area=round(sh.union_all(g2).area,2)
  p.export(doc,label+' · 铺地及绿化',groundonly=True,planting=p.plants)
  p.frame.export(doc,label,links=links,detailText=names[idx-1],estimate=True,community=z,oid='d:'+name,key=k,area=area,source='photo',use='gateway',basis='街面照片与楼间距推估')
  tri=publish(doc,name)
  stats[name]=dict(triangles=tri,contactVertices=hit,trim=int(drop.sum()),planting=len(p.plants),maxHeight=round(float(ht.max()),3))
 dump(index,out)
 dump('checks/v2/estate-gates.json',stats,True)
if __name__=='__main__':run()
