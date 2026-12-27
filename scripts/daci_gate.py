"""Entrance composition and courtyard altars. Original decorative geometry."""
from daci_roof import *
AMBER=0xb58133
AZUR=0x588384

def doorway(f,z,width,height,w,h,depth,c,base=0.):
 # Segmental brick arch with a real hole through the masonry.
 r=w*.5
 def hole(t):
  c=z+h-r
  return Polygon([(-t,base-.48),(-t,c),*[(t*cos(u),c+t*sin(u))for u in np.linspace(pi,0,27)],(t,base-.48)])
 panel=box(-width*.5,base-.396,width*.5,z+height)
 outside=panel-hole(r)
 f.curve(outside,-depth/2,depth,c,0)
 for i,d in enumerate((.133,.24,.303)):
  q=(hole(r+d)-hole(r+(.0,.133,.24)[i]))&panel
  if q.is_empty:continue
  f.curve(q,depth/2,.059+i*.023,(0x83312b,0xad3b29,0xb6986d)[i],STONE if i==2 else 0)
 return outside

def relief(f,z,w,h,sign):
 # Original geometric relief of a mounted guardian. Local silhouette only.
 p=f.p;v=.577
 def pt(x,y):return (x*w*sign,z+y*h)
 def shape(points,depth,col):
  g=Polygon([pt(x,y)for x,y in points]).buffer(0)
  f.curve(g,v+depth,.016,col,COPPER)
 f.box(0,v-.152,z+h*.5,w+.147,.197,h+.157,0xb6975d,STONE)
 f.box(0,v-.046,z+h*.5,w,.078,h,0x625039,WOOD)
 for i in (-1,1):
  u=i*(w*.5-.074)
  f.box(u,v+.018,z+h*.5,.121,.093,h,0xd1a863,COPPER)
  f.box(0,v+.017,z+h*.5+i*(h*.5-.066),w,.072,.111,0xcea55e,COPPER)
  for k in range(7):
   hh=z+h*(k+1)/8
   ring(f,u-i*.176,v+.037,hh,.143,.039,0x9c783b,COPPER,n=9)
 # A stepped halo, helmet, robe, stave and curled tail.
 ring(f,.04,v+.031,z+.779*h,.712,.066,0xad8b45,COPPER,n=19)
 body=[(-.314,.316),(-.323,.383),(-.221,.439),(-.097,.386),(.065,.398),(.173,.549),
    (.237,.571),(.261,.63),(.299,.544),(.359,.415),(.302,.395),(.246,.449),(.198,.326),
    (.212,.245),(.311,.193),(.277,.096),(.241,.122),(.238,.167),(.137,.221),(.082,.273),
    (-.161,.253),(-.193,.125),(-.136,.098),(-.242,.083),(-.267,.178),(-.235,.25)]
 shape(body,.059,0xb18643)
 shape([(-.231,.383),(-.324,.538),(-.386,.565),(-.315,.501),(-.376,.446),(-.315,.465),(-.268,.353)],.051,0xcdac6b)
 shape([(-.192,.451),(-.137,.567),(-.204,.601),(-.253,.697),(-.161,.651),(-.097,.72),
        (-.025,.762),(.071,.696),(.139,.689),(.234,.591),(.163,.578),(.089,.626),
        (.112,.48),(.045,.393),(-.046,.256),(-.081,.281),(-.037,.445)],.089,0xd2ab5e)
 shape([(-.128,.824),(-.079,.906),(-.021,.884),(.027,.944),(.121,.838),(.093,.729),(-.031,.699),(-.081,.754)],.082,0xc5984f)
 for i in range(3):
  f.blade(sign*(-.338+i*.393),z+.164*h,sign*(-.099+i*.395),z+h*.317,.026,v+.135,0xe5c788,COPPER)
 for i in range(6):
  f.blade(sign*(-.117+i*.058),z+h*.654,sign*(-.25+.046*i),z+h*.48,.029,v+.142,0x885e2b,COPPER)
 f.blade(sign*.287,z+.674,sign*.944,z+h*.867,.051,v+.174,0xe6c685,COPPER)
 ring(f,.024,v+.159,z+.767*h,.178,.033,0x8e622b,COPPER,n=10)
 ring(f,sign*.935,v+.187,z+h*.867,.143,.034,0xd5b36b,COPPER,n=9)
 for i in range(7):
  u=(-.183+.047*i)*w*sign
  for k in range(2):
   v0=z+(.469+.076*k)*h
   f.blade(u-.074*sign,v0+.127,u,v0,.024,v+.161,0x735127,COPPER)
   f.blade(u,v0,u+.089*sign,v0+.114,.029,v+.162,0xe6be70,COPPER)
 for i in range(8):
  a=.36+.05*i
  f.blade(sign*(.879-.068*i),z+h*a,sign*(.749-.071*i),z+h*a+.133,.037,v+.148,0x80602e,COPPER)
 for u,v0,side in ((-1.163,.132,1),(1.269,.71,-1),(-1.18,.877,1),(.398,.133,-1)):
  points=[]
  for theta in np.linspace(0.,pi*2.6,20):
   r=.011+.026*theta
   points.append((sign*(u+r*cos(theta)*side),z+h*v0+r*sin(theta)))
  for a,b in zip(points,points[1:]):f.blade(*a,*b,.033,v+.085,0xa67f44,COPPER)
 for i in (-1,1):
  ring(f,.067*i,v+.184,z+.782*h,.026,.019,0x4d392c,COPPER,n=8)

def lotus(p,x,y,z,r,c=GOLDEN,n=13):
 for i in range(n):
  q=2*pi*i/n
  def pt(t,a,h):return x+r*t*cos(q+a),y+r*t*sin(q+a),z+r*h
  a=pt(.646,0,0);b=pt(.945,-.229,.156);k=pt(1.03,0,.343);d=pt(.945,.229,.156);e=pt(.964,0,.189)
  p.q(a,b,k,e,c,BLANK,COPPER);p.q(a,e,k,d,scaled(c,.814),BLANK,COPPER)

def seated(p,x,y,z,size=1.):
 # A small original gilded laughing Maitreya figure. All dimensions below
 # are approximate. A gathered robe covers the seated figure.
 s=size
 gold=0xcd9232;warm=0xe1aa4d;dark=0x552a14;lit=bulb((1.,.51,.127),.26)
 def point(a,b,h):return x+a*s,y+b*s,z+h*s
 def ball(a,b,h,u,v,w,c=gold,n=13,l=lit):
  p.ellipsoid(*point(a,b,h),u*s,v*s,w*s,c,l,COPPER,N=n,K=9)
 def rope(seq,r,c=gold):
  p.line([point(*q)for q in seq],r*s,c,lit,COPPER,N=7)
 p.block(x,y,z+.318*s,3.445*s,2.181*s,.703*s,0x642e22,m=WOOD)
 p.block(x,y,z+.674*s,3.562*s,2.304*s,.114*s,0xe8b650,m=COPPER)
 p.revolve(x,y,[(z+.684*s,1.491*s),(z+.91*s,1.416*s),(z+1.092*s,1.297*s)],0xa27232,lit,COPPER,N=19,d=.73)
 lotus(p,x,y,z+.679*s,1.427*s,0xbe9142,17)
 ball(0,.056,1.423,1.653,.901,.541,gold,18)
 for j in (-1,1):
  ball(j*1.107,-.154,1.459,.682,.684,.496,warm)
  ball(j*.674,-.643,1.299,.742,.41,.263,0xb56e1d)
  ball(j*.879,.056,2.194,.386,.584,.729,0xb76d21)
  ball(j*.614,.107,2.527,.496,.427,.494)
  rope([(j*1.02,-.171,2.339),(j*1.233,-.355,2.046),(j*1.001,-.688,1.898)],.237,0xc18e32)
  ball(j*.915,-.743,1.918,.248,.211,.212,warm)
  for i in range(3):
   rope([(j*(.695+.071*i),-.392,2.673),(j*(.917+.078*i),-.602,2.341),(j*(.969+.061*i),-.711,2.169)],.037,warm)
 ball(0,.08,2.058,1.031,.778,.992,gold,17)
 ball(0,-.309,2.111,.87,.613,.761,warm,18)
 for i in range(19):
  a=i*pi/18
  ball(.569*cos(a),-.568-.317*sin(a),2.806-.559*sin(a),.058,.058,.058,0x7d3a1b,7)
 ball(0,0,2.864,.499,.477,.398,warm)
 ball(0,-.093,3.331,.657,.58,.659,warm,21)
 ball(0,-.346,3.069,.49,.382,.308,gold,17)
 for j in (-1,1):
  ball(j*.622,-.084,3.242,.109,.194,.281,warm)
  ball(j*.588,-.139,3.041,.136,.131,.174,gold)
  ball(j*.339,-.557,3.242,.168,.123,.162,warm,13)
  rope([(j*.124,-.671,3.416),(j*.239,-.674,3.441),(j*.349,-.634,3.404)],.018,0x65351d)
  rope([(j*.091,-.644,3.491),(j*.229,-.623,3.545),(j*.386,-.54,3.512)],.023,0x8a551f)
 ball(0,-.646,3.31,.116,.129,.119,warm)
 ball(0,-.703,3.103,.201,.031,.058,0x6a2b0e)
 rope([(-.248,-.678,3.181),(-.148,-.729,3.116),(0,-.736,3.097),(.148,-.729,3.116),(.248,-.678,3.181)],.019,0x70351c)
 ball(0,-.633,3.594,.028,.024,.029,0x963721,8)
 # Circular aureole, behind the head.
 f=Face.axis(p,x,y+.787,2.826*s)
 for r,c in ((1.193,0xbc8a3d),(1.083,0xd7a844),(.972,0x96743a)):
  ring(f,0,.016,z+3.081*s,r*s,.044*s,c,COPPER,lit,n=28)

def entrance(doc):
 oid=temple(400);g=B[oid];p=Site()
 p.section('山门 · 朱墙三拱与石匾')
 f=max([f for f in frames(p,g)if f.y<-30 and f.co>.8],key=lambda q:q.w)
 # The captured south elevation is the wider front bar of a U-shaped hall.
 z=f.foot()+.257;low=min(elevations(g))-.301
 h=7.621;span=14.059
 doorway(f,z,span,h,4.564,5.033,.785,DAN,low)
 for j in (-1,1):
  w=(f.w-span)*.5
  q=f.span(j*(span+w)*.5,w)
  doorway(q,z,w,5.136,2.339,3.426,.735,DAN,low)
  q.box(0,0,z+5.112,w+.19,.966,.327,0x7b7972,BRICK)
  ribbed(q,z+5.93,-.497,.882,.598,0x444a49,.204)
  a=f.span(j*4.651,3.567)
  relief(a,z+1.398,3.723,3.808,-j)
  a.box(0,.416,z+.806,3.797,.317,.678,0x776947,BRICK)
  a.box(0,.476,z+1.152,4.037,.361,.134,0xae8c57,COPPER)
  for k in range(9):
   a.panel((k-4)*.387,.588,z+.813,.178,.482,0xb09a6a,COPPER)
  a.box(0,.467,z+5.451,4.184,.437,.157,0xb39869,COPPER)
  for u in (2.736,6.616):
   t=j*u;hh=z-f.foot(t)+6.878
   f.box(t,.386,z+3.404,.283,.139,6.381,0x922b1e)
   f.box(t,.439,z+.413,.582,.592,.867,0x706d60,STONE)
  f.box(j*4.673,.434,z+6.134,3.801,.29,.862,0xa03120)
  for i in range(4):
   x,y=f.xy(j*(3.148+i*.942),.287)
   pillar(p,x,y,z+h+.121,.673,.097,0x776954,n=7)
   p.ellipsoid(x,y,z+h+.989,.205,.164,.224,0x8a7d5d,BLANK,CERAMIC,N=7,K=4)
  for u in (2.937,6.255):
   x,y=f.xy(j*u,1.116)
   base=grade(x,y)+.207
   p.revolve(x,y,[(base-.087,.371),(base+.371,.434),(base+.563,.615),(base+.72,.578)],0x9b907a,BLANK,STONE,N=11)
   bamboo(p,x,y,base+.489,1.209,452+round(u*j),4,False)
  # Pair of red timber gate leaves folded against the returns.
  f.box(2.223*j,-1.451,z+1.862,.124,2.671,4.061,0x792a20)
  for k in range(5):f.box(2.161*j,-1.451,z+.266+.694*k,.098,2.663,.08,0x5b3525)
 f.box(0,.038,z+h-.31,span+.084,1.147,.387,0x594f42,BRICK)
 f.box(0,.051,z+h-.069,span+.324,1.264,.176,0xb48e4d,COPPER)
 f.box(0,.12,z+h+.051,span+.515,1.234,.109,0x414e4d,CERAMIC)
 f.box(0,.426,z+6.121,5.497,.252,1.384,0x813126,STONE)
 f.box(0,.561,z+6.121,5.173,.056,1.147,0x5f2922,STONE)
 f.print('古大聖慈寺',0,.613,z+6.119,4.793,.872,0xefc46e,bulb(TEA,.691),798,.027,tol=.0048)
 for i in (-1,1):
  f.box(0,.56,z+6.121+i*.596,5.281,.129,.044,0xe0b260,COPPER)
  f.box(i*2.644,.56,z+6.121,.074,.129,1.263,0xe0b260,COPPER)
  # Coiling guardian ornament, freely modelled without a traced carving.
  z1=z+h+.46
  p.line([f.xyz(i*(.535+j*.14),-.052,z1+.436*sin(j*.251)+.177)for j in range(45)],.133,0x866f3c,BLANK,COPPER,N=7)
  for j in range(11):
   u=i*(.645+j*.548);t=z1+.436*sin(j*1.01)+.231
   p.beam(f.xyz(u,-.041,t),f.xyz(u+.148*i,-.064,t+.287),.089,.14,0xaa935d,m=COPPER)
 for j in (-1,1):
  ridge_tip(p,f,j*(span*.5-.131),z+h+.291,j)
 p.ellipsoid(f.x,f.y,z+h+1.154,.363,.364,.387,GOLDEN,bulb(TEA,.176),COPPER,N=12,K=6)
 p.section('前殿 · 木构、弥勒像和门内通道')
 q=Face.axis(p,-1.149,-27.969,23.884,f.angle)
 hall_roof(p,q.x,q.y,25.69,12.109,q.angle,z+7.463,z+10.283,0.,True,False)
 # Keep the central view clear of posts. Entrance paths pass either side
 # of the gilded statue, into the courtyard framed by the two short wings.
 for u in (-11.106,-7.073,-3.094,3.094,7.073,11.106):
  a,b=q.xy(u,-4.669)
  h=grade(a,b)+.207
  pillar(p,a,b,h,z+7.243-h,.248)
  corbel(q.span(u,1.218,-4.669),0,z+6.841,.953,False)
 q.box(0,-.308,z+7.232,23.492,10.319,.323,0x5b382c)
 for u in (-10.76,-7.069,-3.324,0,3.324,7.069,10.76):
  q.box(u,0,z+6.921,.334,10.694,.422,0x643d23)
 for t in (-4.743,1.21,3.49):q.box(0,t,z+6.668,23.478,.347,.152,0x754134)
 q.box(0,-4.817,z+3.463,5.381,.368,6.805,0x5e2c24)
 q.box(0,-4.593,z+3.673,4.641,.168,5.897,0x895136)
 u,v=q.xy(0,-2.21)
 seated(p,u,v,grade(u,v)+.247,1.073)
 for j in (-1,1):
  q.box(j*2.239,-4.334,z+3.712,.186,.378,5.978,0xb98b45,COPPER)
  for k in range(3):
   a,b=q.xy(j*2.235,-1.347+k*1.531)
   lantern(p,a,b,z+5.321,.334,.997,1,.992)
  facing=Face.axis(p,*q.xy(j*7.472,-4.884),5.836,q.angle)
  spanning(facing,z+6.313,True)
  a,b=q.xy(j*10.03,4.846)
  p.luminaire(a,b,grade(a,b)+.19,3.859,.396,0)
 p.luminaire(u,v,grade(u,v)+.414,4.533,.791,0)
 p.luminaire(f.x,f.y,z+.111,4.076,.504,0)
 # Retain the irregular wing footprints at either side of the front bar.
 for j in (-1,1):
  part=g&(box(-18.4,-25.911,-12.794,-9.)if j<0 else box(12.036,-26.622,17.181,-9.))
  p.extrude(part,low,z+5.921,0x923425,m=BRICK)
  plain_ridge(p,part,z+5.921,.461,0xc06634,1)
  for side in frames(p,part,5.1):
   if abs(side.co)>.43:continue
   side.band(z+4.843,.146,.303,CHESTNUT,.131)
   for u in (-.293,0,.293):
    w=side.span(u*side.w,min(3.1,side.w*.263))
    timber_window(w,w.foot()+1.411,2.122,3,0x703523,False,.194,True)
 return finish(p,doc,oid,'大慈寺 · 山门与弥勒殿',1,
    '沿用弥勒殿外框和宗教场所入口方位。山门、侧拱、朱墙和寺额参考公开图文。弥勒坐像、浮雕和内部空间按比例另行推演。',[BUDDHIST,CHENGDU,TEMPLE])
