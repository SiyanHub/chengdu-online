"""Courtyard K2. Site-anchored roof, inferred interior and open garden gallery.

Reference: public statement of HONOR Retail Design Studio (see research notes).
All custom patterns, furniture and display vessels are independent interpretations.
"""
from kuan_detail import *

HALL_FLOOR=.804
HALL_CEILING=HALL_FLOOR+5.0
HALL=box(-25.104,24.253,-8.943,33.946)
NECK=box(-18.786,23.663,-15.014,24.37)
REAR=HALL|NECK
STEP_H=.164
STEP_D=.37
STEPS=17
STAIR_X=-23.731
STAIR_Y=26.301
LANDING=STAIR_Y+STEPS*STEP_D
WALKTOUR={
 'gallery-centre':[(-16.9,16.81),(-16.9,24.961),(-16.9,29.522)],
 'gallery-east':[(-16.9,26.25),(-14.101,26.25),(-13.773,29.181),(-13.773,30.481)],
 'gallery-stairs':[(-16.9,25.45),(STAIR_X,25.45),(STAIR_X,33.319),(-21.473,33.319)],
 'gallery-left-garden':[(-16.9,13.314),(-21.129,13.314),(-21.129,21.973),(-16.9,21.973)],
 'gallery-right-garden':[(-16.9,13.314),(-12.676,13.314),(-12.676,21.973),(-16.9,21.973)]}

def bamboo(p,x,y,z,height,seed,n=5,planter=True):
 rng=random.Random(seed)
 if planter:
  p.revolve(x,y,[(z-.043,.26),(z+.067,.284),(z+.51,.385),(z+.59,.41),(z+.63,.364)],
   0x6f716a,BLANK,CERAMIC,N=10)
  p.revolve(x,y,[(z+.612,.339),(z+.663,.312)],0x493426,BLANK,STONE,N=10)
 for j in range(n):
  a=j*2.4+.392
  dx,dy=cos(a),sin(a)
  h=height*rng.uniform(.657,1.163)
  b=(x+.193*dx,y+.193*dy,z+.554 if planter else z)
  t=(x+dx*.447,y+dy*.447,z+h)
  p.pipe(b,t,.023,0x668039,BLANK,FOLIAGE,N=5,r2=.009,caps=False)
  for k in range(3):
   r=.367+.293*k
   v=(b[0]*(1-r)+t[0]*r,b[1]*(1-r)+t[1]*r,b[2]*(1-r)+t[2]*r)
   q=rng.uniform(0,2*pi)
   tip=(v[0]+cos(q)*.326,v[1]+sin(q)*.326,v[2]+rng.uniform(.132,.285))
   p.pipe(v,tip,.009,0x748750,BLANK,FOLIAGE,N=3,r2=.004,caps=False)
   for off in (-1,1):
    base=tip if off==1 else v
    for m in range(5):
     phi=q+(m-2)*.393+off*1.732
     length_=rng.uniform(.211,.399)
     mid=(base[0]+.15*cos(phi),base[1]+.15*sin(phi),base[2]+.064)
     tail=(base[0]+length_*cos(phi),base[1]+length_*sin(phi),base[2]-.103+.043*m)
     ax=.037*sin(phi);ay=-.037*cos(phi)
     c=rng.choice((0x447333,0x6c963e,0x637c35,0x4e752c,0x86a853))
     p.q(base,(mid[0]+ax,mid[1]+ay,mid[2]),tail,(mid[0]-ax,mid[1]-ay,mid[2]-.016),c,bulb(TEA,.033),FOLIAGE)

def garden(p,x,y,z):
 # Recessed lights in a jointed dark stone walk. Never cover the water.
 for k in range(18):
  b=y-4.218+.496*k
  paving=box(x-1.077,b-.24,x+1.077,b+.24)
  flooring(p,paving,.219,0x918d7f if k%2 else 0x9c9b94,STONE)
  if k%3==0:
   for j in (-1,1):
    a=x+j*.93
    flooring(p,box(a-.082,b-.159,a+.082,b+.159),.233,0x49443e,METAL)
    for d in (-1,0,1):
     flooring(p,box(a-.043,b+.064*d-.009,a+.043,b+.064*d+.009),.247,SUN,LED,bulb(TEA,1.117))
 for k,j in enumerate((-1,1)):
  # An overhead distribution trough feeds sparse, thin water filaments.
  # The centre remains open from the street to the rear exhibition room.
  a=x+j*2.465;b=y+3.268
  h=grade(a,b)+.244
  f=Face.axis(p,a,b,2.276)
  f.box(0,0,z-.393,2.288,.118,.091,0x80765b,METAL)
  f.box(0,.067,z-.422,2.193,.037,.037,0xffe0ac,LED,bulb(TEA,.782))
  rng=random.Random(45+k)
  for i in (-1,1):
   u=1.028*i
   p.pipe(f.xyz(u,0,z-.398),f.xyz(u,-2.935,z-.151),.031,0x826949,BLANK,COPPER,N=5,caps=False)
  for i in range(48):
   u=(i-23.5)*.045
   width=rng.uniform(.003,.017)
   col=rng.choice((0x729799,0x99a9a6,0x6f8b8a))
   f.panel(u,.006,h+(z-.429-h)*.5,width,z-.429-h,col,GLASS,bulb(TEA,.138))
   tt=rng.uniform(.17,.92)
   f.panel(u,.013,h+(z-.429-h)*tt,width*.84,.076,0xe4eddb,LED,bulb(TEA,.191))
  f.box(0,.025,h+.012,2.186,.105,.026,0x7fa09b,WATER)
  # Clumps of green bamboo frame the view of the reflecting water.
  for i,(dx,dy) in enumerate(((4.438,-5.23),(4.404,5.542))):
   u=x+j*dx;v=y+dy
   bamboo(p,u,v,grade(u,v)+.193,2.963+.37*i,179+k*19+i)
  bench(p,x+j*3.197,y+5.448,grade(x+j*3.197,y+5.448)+.191,0,0x8a5639,1.714)
  p.luminaire(a,b,grade(a,b)+.311,2.03,.241,0)

def products(f,z,num):
 # Low bronze queue of display stands and softly backlit product niches.
 # No downloaded screen content or retail graphics.
 w=f.w
 if abs(f.x+16.9)>4.4 and f.y>11.5 and 14.1<f.y<20.7:
  # Quieter timber and brass screens between the glazed bays.
  wood=0x956843
  f.panel(0,.074,z+1.481,w-.15,1.62,0x573d2f,WOOD)
  for k in range(10):
   x=w*((k+.5)/10-.5)
   f.panel(x,.081,z+1.506,.028,1.584,0xb4814a,WOOD)
  for k in range(6):
   x=(k-2.5)*w*.143
   for l in range(3):
    h=z+1.052+l*.429
    ring(f,x,.094,h,.19,.026,wood,COPPER,n=10)
    f.panel(x,.096,h,.073,.074,BRASS,METAL)
  return
 for j in range(3 if w>2.69 else 2):
  u=(j-1)*w*.293 if w>2.69 else (j-.5)*w*.437
  col=(0x77989d,0x846255,0x648878)[(j+num)%3]
  f.post(u,.088,z+1.514,min(.77,w*.238),.05,1.404,0x5a4431)
  f.panel(u,.092,z+1.514,min(.73,w*.216),1.315,col,GLASS,bulb(TEA,.376))
  f.panel(u,.096,z+1.513,min(.564,w*.176),1.196,scaled(col,1.35),LED,bulb(TEA,.312))
  f.panel(u,.103,z+1.498,.308,.682,0x22302e,WINDOW)
  f.panel(u,.106,z+1.498,.286,.631,col,GLASS,bulb(TEA,.182))
  f.panel(u,.107,z+1.449,.21,.388,scaled(col,1.34),LED,bulb(TEA,.413))
  f.panel(u,.111,z+1.751,.236,.031,0xe8ede1,LED,bulb(TEA,.541))
  f.panel(u,.113,z+1.106,.138,.03,GOLD,LED,bulb(TEA,.326))

def gallery_stairs(p):
 # Seventeen accessible treads on the left. Wider shallow steps to the
 # right provide tiered seating facing the court.
 x=STAIR_X;y=STAIR_Y;z=HALL_FLOOR
 rise=STEP_H;run=STEP_D;w=1.666
 p.section('后场 · 左侧楼梯、右侧休憩坐阶')
 for k in range(STEPS):
  b=y+(k+.5)*run
  h=(k+1)*rise
  p.block(x,b,z+h*.5-.023,w,run,h+.026,0xaa9277,m=WOOD)
  p.block(x,b,z+h-.013,w,run+.014,.026,0xc2b29a,m=STONE)
  p.block(x,b-run*.5,z+h-.036,w-.097,.019,.017,SUN,bulb(TEA,.625),LED)
  if k%3==0:
   for j in (-1,1):
    p.block(x+j*(w*.5-.026),b,z+h+.477,.037,.049,.973,0x554636,m=METAL)
 for j in (-1,1):
  a=x+j*(w*.5-.026)
  p.pipe((a,y+.031,z+1.017),(a,LANDING,z+STEPS*rise+1.021),.036,PINE,BLANK,WOOD,N=7)
 for i in range(8):
  u=x+2.072;b=y+(i+.5)*run*2;h=rise*(2*i+2)
  p.block(u,b,z+h*.5-.022,2.397,run*2,h+.041,0x886444,m=WOOD)
  p.block(u,b,z+h-.035,2.425,run*2+.018,.078,0x9d704b,m=WOOD)
  p.block(u,b-run,z+h-.093,2.328,.047,.025,0x513427,m=WOOD)
  if i%2:
   for j in (-1,1):
    p.block(u+.617*j,b-.127,z+h+.032,.727,.376,.064,0x5f6864,m=STONE)
  p.block(u+1.238,b,z+h*.5+.119,.083,run*2,h+.311,0x6a543a,m=WOOD)
 deck=z+STEPS*rise
 front=(LANDING+33.946)*.5
 p.block(-22.763,front,deck-.083,4.64,33.946-LANDING,.165,0xb69d7f,m=WOOD)
 p.block(-20.469,front,deck+.494,.057,33.946-LANDING,.977,0x685b40,m=METAL)
 p.block(-20.469,front,deck+1.023,.08,33.946-LANDING,.087,0x512d1d,m=WOOD)

def north_bar(p,z):
 p.section('后场北端 · 茶咖台与高凳')
 f=Face.axis(p,-15.551,33.917,8.676)
 f.box(0,.063,z+2.215,f.w,.121,4.451,0x9a7757)
 for i in range(30):
  u=(i-14.5)*.286
  f.panel(u,.133,z+2.217,.253,4.221,0x876749 if i%2 else 0x906b4e)
 for j in (-1,1):
  f.box(j*2.626,.166,z+1.797,2.147,.177,1.913,0x4e4232)
  for m in range(4):
   base=z+1.135+m*.429
   f.box(j*2.626,.319,base,2.173,.314,.072,0xb9956f)
   f.box(j*2.626,.409,base-.041,2.102,.085,.033,SUN,LED,bulb(TEA,.831))
   for k in range(4):
    u=j*2.626+(k-1.5)*.413
    x,y=f.xy(u,.321)
    c=[0x864736,0x769281,0xcbbda8,0x344844][(k+m)%4]
    p.revolve(x,y,[(base+.036,.086),(base+.194,.103),(base+.218,.077)],c,BLANK,CERAMIC,N=7)
    p.revolve(x,y,[(base+.218,.071),(base+.241,.067)],0x674830,BLANK,WOOD,N=6,caps=False)
    f.panel(u,.426,base+.137,.068,.069,GOLD,WOOD)
 f.box(0,.201,z+1.864,1.891,.225,1.874,0x4a3b32)
 f.print('茶',0,.334,z+1.864,.868,.853,0xf7dfba,bulb(TEA,.38),730)
 f.box(0,1.689,z+.547,7.367,.842,1.103,0x715238)
 f.box(0,1.684,z+1.114,7.611,.965,.079,0xc8ba9e,STONE)
 f.box(0,2.164,z+.996,7.404,.048,.028,0xfed792,LED,bulb(TEA,.826))
 for k in range(44):
  f.panel((k-21.5)*.164,2.111,z+.532,.136,.779,0x9f7753)
 for i in range(4):
  u=(i-1.5)*1.513
  x,y=f.xy(u,2.768)
  p.revolve(x,y,[(z,.296),(z+.066,.213),(z+.093,.053),(z+.703,.041)],0x675840,BLANK,METAL,N=8)
  p.revolve(x,y,[(z+.668,.221),(z+.719,.236),(z+.751,.189)],0xa6875d,BLANK,WOOD,N=9)
  x,y=f.xy(u,1.804)
  p.revolve(x,y,[(z+1.158,.083),(z+1.223,.126),(z+1.284,.081),(z+1.384,.067)],0x708987,BLANK,CERAMIC,N=10)
  p.pipe((x,y,z+2.851),(x,y,z+4.95),.013,0x423b2c,BLANK,METAL,N=4,caps=False)
  p.revolve(x,y,[(z+2.716,.247),(z+2.847,.153),(z+2.896,.071)],0xc0a57e,BLANK,COPPER,N=9)
  p.revolve(x,y,[(z+2.689,.166),(z+2.718,.216)],0xf0dbac,bulb(TEA,1.71),LED,N=9)
  p.luminaire(x,y,z+.219,2.067,.352,0)

def gallery(p):
 z=HALL_FLOOR
 p.section('后场 · 五米高展厅推演')
 p.extrude(REAR,.246,z,0xc2b49c,m=WALK)
 # A carved wood threshold, with a slot of recessed indirect light.
 f=Face.axis(p,-16.9,23.783,3.772)
 for j in (-1,1):
  f.box(j*1.804,-.217,z+1.445,.163,.621,2.927,0x6c462f)
  f.box(j*1.747,.077,z+1.384,.057,.027,2.673,0xe4c073,LED,bulb(TEA,.795))
 f.box(0,-.197,z+2.81,3.676,.679,.194,0x785833)
 f.box(0,-.182,z+2.716,2.871,.183,.032,SUN,LED,bulb(TEA,.824))
 f.box(0,-.198,z+3.195,3.877,.716,.626,0x644733)
 for i in range(11):
  u=(i-5)*.319
  ring(f,u,.183,z+3.214,.149,.029,BRASS,n=12)
  f.panel(u,.186,z+3.214,.082,.082,GOLD,METAL)
 # Slender roof members and linear lights over a warm stone floor.
 for i in range(8):
  y=24.793+i*1.202
  p.block(-17.021,y,HALL_CEILING-.076,16.126,.176,.155,0x73513c,m=WOOD)
  if i%2:
   p.block(-16.985,y,HALL_CEILING-.162,14.447,.051,.028,0xffdaa2,bulb(TEA,.894),LED)
 for x in (-23.82,-19.836,-14.474,-10.246):
  for y in (25.144,29.714,32.86):
   p.block(x,y,HALL_CEILING-.047,.14,.148,.083,0x4d4539,m=METAL)
   p.block(x,y,HALL_CEILING-.103,.077,.079,.047,0xffddad,bulb(TEA,1.499),LED)
   p.luminaire(x,y,z+.017,3.2,.187,0)
 # Carved stepped bleachers and upper gallery on the left.
 gallery_stairs(p)
 # Framed coloured ceramic panels along the lateral wall and narrow plinths.
 for side,x in ((1,-8.954),(-1,-25.084)):
  f=Face.axis(p,x,29.118,9.619,-side*pi*.5)
  f.band(z+.177,.081,.296,0x635345,.082)
  f.band(z+4.736,.151,.209,0x7a5a3d,.118)
  for i in range(4):
   u=2.247*(i-1.5)
   h=z+2.268 if side>0 else z+3.082
   f.box(u,.077,h,1.945,.123,2.948,0x756143)
   f.panel(u,.142,h,1.772,2.811,0xa69985,STONE)
   f.panel(u,.157,h,1.627,2.618,0xe0d4b9,LED,bulb(TEA,.182))
   # Concentric copper circles and angled strokes are original ornament.
   ring(f,u,.169,h,.72,.024,BRASS,COPPER,n=20)
   ring(f,u,.17,h,.657,.016,0x845c3b,COPPER,n=20)
   for k in range((7,15,9,18)[i]):
    col=(0x34565b,0x99673b,0x846c54,0x4f7062)[(k+i)%4]
    a=(k+i*4)*pi*2/(7,15,9,18)[i]
    r=(.091,.42,.319,.505)[i]
    t=(.916,1.64,.612,2.876)[i]
    f.blade(u+.554*cos(a),h+.554*sin(a),u+r*cos(a+t),h+r*sin(a+t),.029,.181+k*.0008,col,COPPER)
   f.panel(u,.17,h-.928,.376,.05,0x7c7457,METAL)
 # Turned vases are independent abstractions, not copies of retail artwork.
 for i,(x,y)in enumerate(((-10.967,26.873),(-11.119,29.134),(-18.927,28.037))):
  p.revolve(x,y,[(z,.393),(z+.742,.383),(z+.782,.356)],0x9e9886,BLANK,STONE,N=10)
  p.revolve(x,y,[(z+.778,.295),(z+.823,.314)],0x68472e,BLANK,WOOD,N=10)
  p.revolve(x,y,[(z+.821,.174),(z+.997,.244),(z+1.232,.187),(z+1.41,.087),(z+1.46,.168)],
   (0x7f6b40,0x507777,0x91543d)[i],BLANK,COPPER,N=12)
  for h in (1.003,1.051,1.115):
   r=.249-(h-1.)*.25
   p.revolve(x,y,[(z+h,r),(z+h+.019,r)],0xdabd73,BLANK,COPPER,N=12,caps=False)
 north_bar(p,z)
 for a,b in ((-19.724,32.891),(-10.351,32.767)):
  bamboo(p,a,b,z+.01,2.985,777+round(a),4)
