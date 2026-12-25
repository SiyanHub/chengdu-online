"""Garden-facing glass gallery, upper restaurant terrace and the secondary
canopies of Chengdu IFS, reconstructed from the views in research/ifs.md."""
from ifs_front import *
def planarc():
 # The glass curve, eastern winter garden and covered return to the street.
 face=[(-122.87,24.79),(-119.94,46.48),(-110.44,60.932),(-90.17,75.452),(-67.76,79.27),(-45.89,82.793),(-20.351,77.129),(-.91,68.14),(17.303,53.132),(27.644,32.416),(30.283,11.478)]
 walk=LineString(spline(face,False))
 points=np.asarray([walk.interpolate(s).coords[0]for s in np.linspace(0,walk.length,141)])
 gradient=np.gradient(points,axis=0)
 n=gradient[:,::-1]*[-1,1]/np.linalg.norm(gradient,axis=1)[:,None]
 a=points-n*1.611
 b=points+n*8.75
 return points,n,a,b
def arcade(p):
 p.section('弧形玻璃街 · 采光顶、横梁与橱窗',GLASS)
 mid,normal,a,b=planarc()
 N=len(mid)-1
 # Individual sheets and matching radial ribs. Open bays at the two ends.
 for F,wall in [(True,mid),(False,b-normal*.733)]:
  for i in range(N):
   A=wall[i];B=wall[i+1]
   z=Z;h=5.901
   light=bulb(WHITE,.192+(.2 if (i//3)%6 else .374))
   tint=scaled(0x58706e,.793+((i%7)*.032))
   sign=1 if F else -1
   if (i<9 and F) or (F and i>=N-10):continue
   blade(p,A,B,.017*sign,z+.017,z+h,tint,light,GLASS)
   side_line(p,A,B,0,.256,.181,0xabab9c,z+.083,BLANK,MARBLE)
   side_line(p,A,B,.037*sign,.101,.141,0x666d70,z+4.34,bulb(WHITE,.068),METAL)
   p.beam((*A,z),(*A,z+h),.099 if i%4 else .184,.13 if i%4 else .238,0xa4b4b4,bulb(SNOW,.193),METAL)
   if F and i%5==0:
    x,y=A-normal[i]*1.131
    p.luminaire(x,y,Z+4.37,6.746,.544)
 # Fan-folded rooflight with a very shallow rise.
 rows=[]
 for j in range(7):
  row=a+(b-a)*(j/6)
  level=Z+6.132+.29*sin(j*pi/6)
  pts=np.c_[row,np.full(len(a),level)];rows.append(pts)
  p.strip(pts+[0,0,.039],.067 if j not in (0,6) else .157,.074,0xcdd7d3,bulb(ICE,.265),METAL)
  if j in [0,6]:
   p.strip(pts+[0,0,-.189],.171,.397,0x969e9b,bulb(WHITE,.201),METAL)
   p.strip(pts+[0,0,-.465],.156,.121,0xe3e8dc,bulb(SNOW,1.383),LED)
 p.loft(rows,0x9bbfc0,bulb(ICE,.427),OPAQUE,True)
 array=np.array(rows)
 for i in range(N+1):
  p.strip(array[:,i]+[0,0,.047],.17 if i%4==0 else .079,.087,0xb3bfb8,bulb(WHITE,.187),METAL)
  if i%3==0:
   p.beam(array[0,i]-[0,0,.298],array[-1,i]-[0,0,.298],.177,.481,0xdbdcd1,bulb(WHITE,.212),METAL)
   if i<=8 or i>=N-10:p.pipe((*mid[i],Z),(*mid[i],Z+5.967),.137,0xb4bfba,bulb(ICE,.233),METAL,N=8)
 # Slim dark storefront labels and pairs of vestibule doors on the garden side.
 for k,i in enumerate([16,40,64,87,111,126]):
  x,y=mid[i];phi=atan2(normal[i,1],normal[i,0])-pi/2
  for side in [-1,1]:
   rect(p,x,y,phi,side*.741,-.19,Z+1.645,1.463,.081,3.209,0x455755,bulb(WHITE,.213),GLASS)
   rect(p,x,y,phi,side*.124,-.261,Z+1.325,.043,.071,1.515,0xd2b56c,bulb(AMBER,.191),METAL)
   rect(p,x,y,phi,side*1.503,-.24,Z+1.645,.105,.151,3.291,0xb3ae9b,BLANK,METAL)
  rect(p,x,y,phi,0,-.293,Z+3.731,4.043,.158,.782,0x3e483e,bulb(WHITE,.135),METAL)
  rect(p,x,y,phi,0,-.366,Z+4.104,4.118,.486,.071,0xecdab2,bulb(WHITE,.893),LED)
  letters(p,'IFS',x+.446*sin(phi),y-.446*cos(phi),Z+3.743,1.287,.429,0xe6ddca,bulb(WHITE,.711),METAL,phi,thick=.038)

def cafe(p,x,y,base,a,umbrella=False):
 v=base
 p.revolve(x,y,[(v,.409),(v+.07,.397),(v+.113,.088),(v+.714,.079),(v+.746,.588),(v+.809,.581)],0x6a513d,bulb(AMBER,.117),WOOD,N=11)
 for u in [a,a+pi]:
  pt=axis(x,y,u,1.012,0)
  rect(p,*pt,u,0,0,v+.468,.549,.588,.12,0xaa9071,bulb(WHITE,.137),WOOD)
  for j in [-1,1]:
   for s in [-1,1]:rect(p,*pt,u,.218*j,.244*s,v+.198,.047,.047,.414,0x4e4638,BLANK,METAL)
   rect(p,*pt,u,.231,j*.235,v+.719,.052,.064,.547,0x696452,BLANK,METAL)
  for z in [.731,.854,.977]:rect(p,*pt,u,.237,0,v+z,.055,.562,.107,0x946f4b,bulb(AMBER,.094),WOOD)
 if umbrella:
  p.pipe((x,y,v+.81),(x,y,v+3.153),.046,0xa89e91,BLANK,METAL,N=7)
  p.revolve(x,y,[(v+2.428,1.837),(v+2.607,1.826),(v+2.928,.844),(v+3.147,.106)],0xe2ded2,bulb(WHITE,.129),WEAVE,N=8,caps=False,smooth=False)
  for t in angles(8):p.beam((x,y,v+3.089),(*axis(x,y,t,1.836,0),v+2.528),.046,.042,0x9d8268,BLANK,WOOD)
  p.luminaire(x,y,v+2.415,4.656,.482)
def hotel(p,g):
 p.section('上层露台与酒店入口 · 天窗和外摆',MARBLE)
 pts,n,a,b=planarc()
 outline=Polygon([*np.round(b[22:120],3),(42,60.45),(57.577,61.4),(56,119),(-113.8,112),(-116.247,96.1),(-138.39,96.357),(-137,67.4)]).buffer(0)
 outline=(outline&g.buffer(-.51)) - sh.Polygon(np.r_[a,b[::-1]]).buffer(.036)
 p.extrude(outline,Z+.212,Z+5.732,0xb4b2a8,bulb(WHITE,.127),MARBLE)
 # Slight cant to match the rear courtyard frontage.
 shop(p,-36.51,105.05,36.4,22.604,.028,6.07,False,0xd2d5ca,base=Z+5.744)
 shop(p,13.761,99.742,56.874,32.372,.056,6.17,False,0xc7c7be,base=Z+5.744)
 X,Y=13.761,99.742
 for pts0 in [[(-27,13),(-21,13),(26,-9),(26,-14),(21,-14)],[(-9,13),(27,-3),(27,3),(4,13)]]:
  shape=Polygon([axis(X,Y,.056,u,v) for u,v in pts0])
  p.extrude(shape,Z+11.91,Z+12.009,0x414847,bulb(ICE,.038),METAL)
 for u in [-22,-17,13.31]:
  rect(p,X,Y,.056,u,13.91,Z+12.22,3.664,1.967,.463,0x999a92)
  for i in range(8):rect(p,X,Y,.056,u-1.44+i*.411,13.919,Z+12.482,.236,1.731,.076,0x595e5a,BLANK,METAL)
 # Hotel name on the terrace, validated against the aerials.
 p.block(-36.484,93.621,Z+9.151,29.74,.841,5.945,0xd8cfba,bulb(WHITE,.286),MARBLE,a=.028)
 letters(p,'NICCOLO',-36.481,93.114,Z+9.637,12.469,1.143,0x453c2e,bulb((1,.593,.143),1.032),METAL,.028,thick=.138,spacing=.382)
 for x in np.arange(-49.2,-24.74,2.862):rect(p,-36.5,93.6,.028,x+36.5,-.524,Z+7.677,.047,.092,3.674,0xb2a88f)
 # Hotel terrace, green-roofed mezzanine and circular annex.
 deck=Polygon([(-136,70),(-129.117,69.417),(-111.79,76.758),(-93.15,85.167),(-72.786,90.429),(-62.54,93.878),(-61.11,115.08),(-113.727,113.7),(-113.683,99.284),(-136.608,98)])&outline
 p.extrude(deck,Z+5.73,Z+6.664,0xaaaba1,BLANK,MARBLE)
 green=deck.buffer(-1.036)-box(-111,100,-81.973,115)
 p.extrude(green,Z+6.558,Z+6.829,0x5f7a36,bulb(MINT,.052),TURF)
 shop(p,-124.66,87.143,23.286,18.032,.034,5.647,False,0xd8d9d2,base=Z+6.651)
 # Herbaceous edging screens service areas.
 for i in range(10):
  u=-111+i*4.632
  p.block(u,98.124+(u+111)*.025,Z+7.126,4.32,1.21,1.425,0x486334,BLANK,BUSH,.026)
 p.revolve(-70.412,102.478,[(Z+6.357,6.711),(Z+10.236,6.711)],0x56737b,bulb(WHITE,.206),GLASS,N=32,d=.877)
 for t in angles(26):
  u=-70.412+6.783*cos(t);v=102.478+5.938*sin(t)
  p.block(u,v,Z+8.429,.106,.124,4.167,0xc5cbbe,bulb(ICE,.167),METAL,t)
 p.revolve(-70.412,102.478,[(Z+10.213,7.519),(Z+10.568,7.516)],0xd6d6c8,bulb(ICE,.196),MARBLE,N=36,d=.877)
 p.block(-56.652,105.114,Z+10.196,18.634,3.211,.324,0xadbfb9,bulb(ICE,.186),OPAQUE)
 for i in range(13):
  x=-12.5+i*3.989
  y=82.284+.056*(x-13.761)-1.28
  if i in [3,7,9]:continue
  if outline.contains(sh.Point(x,y).buffer(1.876)):cafe(p,x,y,Z+5.732,.056,i in [6,10])
 # Allow both the umbrella and its feet to sit entirely on the terrace.
 for x,y,brolly in [(-36.913,92.025,False),(-32.786,91.516,False),(-28.712,91.354,False),(-24.345,90.828,True)]:
  assert outline.buffer(-.649).contains(LineString([(x-1.307,y-.051),(x+1.307,y+.051)]))
  cafe(p,x,y,Z+5.732,.028,brolly)
 roofwork(p)
 # Glass balustrades with a brushed handrail. Return at the far edge of the shop.
 railpath(p,[(x,y,Z+5.735)for x,y in b[39:111:2]],.056,1.161,0x9ca5a4,2.31,bulb(WHITE,.162),True)
 railpath(p,[(43.1,62.814,Z+5.735),(55.742,63.329,Z+5.735),(55.742,117.742,Z+5.735)],.06,1.141,TRIM,2.282,bulb(WHITE,.123),True)
 # Café outside the gallery curve. Fit along the street-facing tower walls.
 shop(p,40.811,41.539,10.786,32.687,.026,5.493,roof=0x94b2b1)
 for x,y,a0 in [(39.64,15,.11),(40.62,21.32,1.35),(-119,19.2,.181),(-121.611,13.94,.1),(-119.6,10.126,.038),(-101.45,14.63,.381)]:cafe(p,x,y,Z,a0,True)
 for i in [0,1,2]:
  for j in [0,1]:cafe(p,-8.431+i*2.893,3.793+j*3.729,Z,pi/2)
def rest(p):
 p.section('休息座椅与低位庭院灯',WOOD)
 for x,y,phi in [(-93.25,20.348,.03),(-66.948,22.153,.216),(-60.66,69.18,-.86),(-48.293,51.778,.47),(-38.26,54.775,.18),(-23.73,24.061,-.364),(-7.558,22.692,-.104),(4.531,20.801,-.117),(-83.04,53.668,.596),(-112.61,26.52,1.41),(-90.073,47.96,1.235),(-57.022,42.198,-.83),(-17.528,47.021,.78),(22.67,33.172,1.74)]:
  for j in [-1,1]:
   rect(p,x,y,phi,j*1.273,0,Z+.217,.121,.486,.468,0x383c39,BLANK,METAL)
   rect(p,x,y,phi,j*1.273,0,Z+.423,.148,.667,.073,0x383c39,BLANK,METAL)
  for i in range(5):rect(p,x,y,phi,0,(i-2)*.126,Z+.491,3.27,.114,.082,0x79553d,BLANK,WOOD)
  rect(p,x,y,phi,0,-.291,Z+.413,2.764,.047,.054,0xf1c495,bulb(AMBER,.886),LED)
def court(p,g):
 p.section('七层 · 白色石材花园广场',PORCELAIN)
 p.extrude(g,LOW-.611,Z,0xc7c6bb,bulb(WHITE,.105),PORCELAIN)
 arcade(p)
 hotel(p,g)
 east(p)
 dress(p,lawns())
 rest(p)


def roofwork(p):
 # Roof plant is indicative. Keep it low and to the back of the structures.
 p.section('上层屋面 · 设备格栅与泛水',METAL)
 for x,y,w,d,angle,z in [(-124.66,87.143,23.286,18.032,.034,12.32),(-36.51,105.05,36.4,22.604,.028,11.856),(13.761,99.742,56.874,32.372,.056,11.958)]:
  n=max(2,round(w/2.296));m=max(2,round(d/2.432))
  for i in range(1,n):rect(p,x,y,angle,w*(i/n-.5),0,Z+z,.046,d,.047,0x9b9b91,BLANK,METAL)
  for i in range(1,m):rect(p,x,y,angle,0,d*(i/m-.5),Z+z,w,.044,.044,0x9b9b91,BLANK,METAL)
  if x>0:continue
  vv=d*.5-2.312
  for u in [-w*.5+2.452,-w*.5+6.64,w*.5-2.526]:
   hvac(p,*axis(x,y,angle,u,vv),Z+z,angle,3.746,2.961,1.041,N=1)
  for i in range(4):
   rect(p,x,y,angle,.702,1.391*i+vv-4.509,Z+z+.162,5.842,1.182,.278,0x45504b,BLANK,METAL)
   for j in range(9):rect(p,x,y,angle,.702,1.391*i+vv-5.011+.123*j,Z+z+.343,5.714,.062,.08,0x868b85,BLANK,METAL)
  for v in [vv-2.681,vv-2.981]:
   pipepath(p,[(*axis(x,y,angle,u,v),Z+z+.208)for u in [-w*.5+2.5,w*.5-2.614]],.122,0x82817b)
 # Delineate the two skylight fields with narrow cross-bars.
 for w,h,pts in [(51.885,5.7,[(-25.11,12.647),(24.128,-11.173)]),(32.765,5.331,[(-1.207,11.362),(24.383,.931)])]:
  line=LineString([axis(13.761,99.742,.056,u,v)for u,v in pts])
  dx,dy=np.diff(np.asarray(line.coords),axis=0)[0];phi=atan2(dy,dx)
  for f in np.linspace(.053,.931,round(line.length/1.56)):
   u,v=line.interpolate(f,normalized=True).coords[0]
   p.block(u,v,Z+12.037,.121,h,.103,0x98aaa9,BLANK,METAL,phi)
  p.beam(*[(*a,Z+12.066)for a in line.coords],.147,.146,0x8e9998,BLANK,METAL)
