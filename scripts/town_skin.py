"""Zig-zag courtyards, timber joinery, clay roofs and stepped shopfronts."""
from town_base import *
def sline(face):return LineString([face.a,face.b])
def frame_of(g):
 x,y,w,h,a=profile(g)
 return Axis(x,y,a),w,h
def levels(o):
 row=STOCK[o];g=B[o]
 if row['levels']:return row['levels']
 if o in (home(405),home(427),REST,home(344),home(382)):return 2
 if o in (home(423),home(424),home(436),home(404),home(377)):return 1
 x,y,w,d,a=profile(g)
 return 2 if g.area>=106. and min(w,d)>=6.32 and row['height_m']>=9.06 and g.area>=w*d*.668 else 1
def crestline(p,g,z,wall,tile=TILE,angle=None,slope=.346,ridgeCap=1.972,extend=.379,details=False):
 """Bipitched planes clipped against each mapped outline, including re-entrant corners."""
 if g.area<.32:return
 if g.geom_type!='Polygon':
  for poly in pieces(g,.33):crestline(p,poly,z,wall,tile,angle,slope,ridgeCap,extend,details)
  return
 x,y,w,d,a=profile(g)
 ref=Axis(x,y,angle if angle!=None else a+(pi*.5 if d>w else 0.))
 q=ref.inverse(g)
 l,b,r,t=q.bounds
 if min(t-b,r-l)<1.179:
  p.extrude(g,z-.128,z+.098,tile,m=CLAY)
  return
 k=.5*(t+b);half=.5*(t-b)
 rise=max(.489,min(ridgeCap,slope*half))
 def high(v):return z+rise*(1-abs(v-k)/half)
 def xyz(point,h):return (*ref.uv(*point),h)
 for a,b in outlines(q):
  corners=[a,b]
  if (a[1]-k)*(b[1]-k)<-.0001:corners.insert(1,at(a,b,(k-a[1])/(b[1]-a[1])))
  for c,e in zip(corners,corners[1:]):
   p.q(xyz(c,z-.058),xyz(e,z-.058),xyz(e,high(e[1])),xyz(c,high(c[1])),wall,BLANK,BRICK)
 cover=q.buffer(extend,join_style='mitre',mitre_limit=1.636)
 halfplane=box(-1200,-1200,1200,k)
 for i,side in enumerate((cover&halfplane,cover-halfplane)):
  for pts,tri in triangulate(side):
   p.mesh([xyz(pt,high(pt[1])+.122)for pt in pts],tri,tile if i else scaled(tile,.883),BLANK,CLAY)
   p.mesh([xyz(pt,high(pt[1])-.038)for pt in pts],tri[:,::-1],0x553e2b,BLANK,WOOD)
  for u,v in outlines(side):
   if abs(u[1]-k)+abs(v[1]-k)<.002:continue
   ua=high(u[1]);vb=high(v[1])
   p.q(xyz(u,ua-.046),xyz(v,vb-.046),xyz(v,vb+.126),xyz(u,ua+.126),RIM,BLANK,CERAMIC)
   if details and length(u,v)>2.1 and abs(u[1]-v[1])<.79:
    n=max(3,round(length(u,v)/.296))
    for j in range(n):
     s=at(u,v,(j+.11)/n);e=at(u,v,(j+.59)/n)
     p.q(xyz(s,high(s[1])-.071),xyz(e,high(e[1])-.071),xyz(e,high(e[1])+.141),xyz(s,high(s[1])+.141),0x6b7170,BLANK,CERAMIC)
 for seg in sh.get_parts(cover & LineString([(l-1.,k),(r+1.,k)])):
  if seg.geom_type!='LineString'or seg.length<.67:continue
  h=z+rise+.184
  a,b=seg.coords[0],seg.coords[-1]
  p.beam(xyz(a,h),xyz(b,h),.246,.213,RIM,m=CERAMIC)
  if details:
   p.beam(xyz(a,h+.123),xyz(b,h+.123),.151,.081,0x7c7971,m=CERAMIC)
   for start,end in ((a,b),(b,a)):
    f=min(.257,.86/seg.length)
    p.beam(xyz(at(start,end,f),h+.123),xyz(start,h+.321),.131,.118,TILE,m=CLAY)
    p.beam(xyz(start,h+.21),xyz(at(start,end,-.173*f),h+.429),.123,.162,0x686762,m=CERAMIC)
def alley_canopy(f,z,depth=1.122,rise=.371,full=False):
 if full:ribbed(f,z,-.079,depth,rise,TILE,.136)
 else:
  a=f.w*.501;b=depth;t=f.xyz
  p=f.p
  p.q(t(-a,0,z),t(a,0,z),t(a,b,z-rise),t(-a,b,z-rise),TILE,BLANK,CLAY)
  p.q(t(-a,0,z-.106),t(a,0,z-.106),t(a,b,z-rise-.106),t(-a,b,z-rise-.106),CHESTNUT,BLANK,WOOD)
  f.box(0,b,z-rise-.055,f.w+.099,.152,.159,RIM,CERAMIC)
 f.band(z-rise-.186,.077,.074,CHESTNUT,depth-.052,WOOD)
def fret(q,z,h,c,light=.126,dense=False):
 w=q.w
 if w<.517 or h<.619:return
 q.panel(0,.062,z+h*.5,w,h,0x434f50,WINDOW,bulb(TEA,light))
 q.strip(0,.147,z+.032,w+.047,.132,.093,c)
 q.strip(0,.16,z+h-.02,w+.047,.141,.117,c)
 q.panel(0,.117,z+h*.769,w,.062,c)
 n=max(3,min(12,round(w/(.347 if dense else .518))))
 for i in range(n+1):
  u=(i/n-.5)*w
  width=.047 if i%3 else .078
  if dense and i%3==0:q.post(u,.167,z+h*.498,width,.091,h,c)
  else:q.panel(u,.102,z+h*.5,width,h,c)
  if i<n and dense:
   v=u+w/n
   q.blade(u,z+h*.769,v,z+h-.061,.031,.097,c)
   q.blade(u,z+h-.061,v,z+h*.769,.031,.098,c)
 if dense:
  q.panel(0,.114,z+h*.243,w,.054,c)
  q.panel(0,.114,z+h*.302,w,.027,c)
def lattice(q,base,c,door,seed,detail=False):
 w=q.w
 if w<1.214:return
 if door:
  q.panel(0,.049,base+1.168,w,2.349,scaled(c,.764))
  x=.242*w
  for side in (-1,1):
   col=scaled(c,1.221 if side==1 else 1.331)
   q.panel(x*side,.059,base+.631,w*.426,1.054,col)
   q.panel(x*side,.068,base+.634,w*.35,.872,c)
   q.panel(x*side,.074,base+.642,w*.302,.746,scaled(c,1.15))
   if detail:
    ring(q,side*.093,.163,base+1.119,.073,.015,0xb6a16a,COPPER,n=8)
   else:q.panel(.094*side,.142,base+1.063,.028,.274,0xc69b65,COPPER)
  fret(q.span(0,w-.12),base+1.242,1.069,c,.067,detail)
  q.post(0,.146,base+1.202,.074,.082,2.385,c)
 else:
  q.panel(0,.039,base+.471,w,.943,scaled(c,1.239))
  q.panel(0,.071,base+.537,w-.17,.637,c)
  fret(q.span(0,w-.211),base+.997,1.422,c,.147+.022*(seed%4),detail)
  if detail:
   for s in (-1,1):
    q.panel(w*.232*s,.083,base+.551,w*.391,.451,scaled(c,1.137))
   q.strip(0,.248,base+.909,w,.194,.138,c)
 q.band(base+2.414,.214,.147,c,.201)
def column(f,u,v,z,cap,c,width=.152,deluxe=False):
 h=cap-z
 f.box(u,v,av(z,cap),width,width,h,c)
 f.box(u,v,z+.178,width+.096,width+.092,.407,0x827d72,STONE)
 f.box(u,v,cap-.121,width+.201,width+.111,.233,scaled(c,1.193))
 if deluxe:
  f.box(u,v,cap-.336,width+.069,width+.3,.146,c)
  f.box(u,v,cap-.419,width+.033,width+.057,.071,0xbf9556,METAL)
  f.box(u,v,z+.383,width+.077,width+.076,.062,0x65665d,STONE)
def fence(f,z,c):
 f.box(0,0,z+.056,f.w+.069,.217,.169,c)
 f.box(0,0,z+.902,f.w+.047,.13,.108,c)
 f.box(0,0,z+.511,f.w,.078,.055,c)
 n=max(2,round(f.w/.416))
 for j in range(n+1):
  u=(j/n-.5)*f.w
  f.post(u,.044,z+.47,.074,.093,.803,c)
  if j<n:
   f.blade(u,z+.521,u+f.w/n,z+.836,.037,.031,c)
   f.blade(u+f.w/n,z+.521,u,z+.836,.037,.032,c)
def daylight(f,height,style,right=False):
 # Hanging silk lights attached to a short shadow beam.
 xf=f.w*(.352 if right else -.352);c=TIMBER[style%5]
 f.box(xf,.471,height+.091,.074,.925,.079,c)
 lantern(f.p,*f.xy(xf,.812),height-.412,.192,.97,0 if style%5 else 2,.332)
 if style%2:
  x,y=f.xy(xf,1.133)
  f.p.luminaire(x,y,grade(x,y)+.205,2.639,.293,0)
def timber_front(f,low,plateZ,top,seed,levels=1,dense=False,open_width=0.,sign=None):
 # A single nonrepeating frontage. Recess window frames where an
 # alignment gives the pedestrian aisle very little spare room.
 if f.w<1.395:return
 road=sline(f).distance(ROADS)
 c=TIMBER[seed%len(TIMBER)]
 if road<1.03:f=f.span(0,f.w,-.051)
 if open_width>0:
  side=(f.w-open_width)*.5
  for i in (-1,1):
   if side<1.41:continue
   q=f.span(i*(f.w-side)*.5,side-.041)
   count=max(1,round(q.w/3.211))
   for j in range(count):
    node=q.span(q.w*((j+.5)/count-.5),q.w/count-.259)
    lattice(node,node.foot()+.212,c,False,seed+j,dense)
    q.post(i*(q.w*(j/count-.5)),.127,av(low,plateZ),.174,.157,plateZ-low,c)
   f.post(i*(open_width*.5+.088),.143,av(low,plateZ),.157,.192,plateZ-low,c)
 else:
  count=max(1,round(f.w/3.526))
  for j in range(count):
   u=f.w*((j+.5)/count-.5)
   q=f.span(u,f.w/count-.217)
   z=q.foot()+.227
   lattice(q,z,c,(j+seed)%3==1 or count==1,seed+j,dense)
   f.post(u+f.w/count*.478,.137,av(z,plateZ),.153,.143,plateZ-z+.132,c)
 f.band(plateZ-.253,.206,.218,c,.166,WOOD)
 if levels==2:
  f.band(plateZ+.153,.377,.203,TIMBER[(seed+2)%5],.313,WOOD)
  n=max(1,round(f.w/3.908))
  for i in range(n):
   u=f.w*((i+.5)/n-.5)
   q=f.span(u,f.w/n*(.692 if seed%4 else .838))
   if seed%4 or i%3!=0:
    fret(q,plateZ+.747,min(1.571,top-plateZ-1.003),c,.087+.023*((i+seed)%3),dense)
   f.post(u-.497*f.w/n,.145,av(top,plateZ),.119,.158,top-plateZ,c)
  if dense and seed%2 and f.w>5.11:
   f.box(0,.587,plateZ+.255,f.w+.213,1.311,.219,c)
   fence(f.span(0,f.w-.051,1.123),plateZ+.331,c)
 f.band(top-.126,.386,.195,scaled(c,.837),.319)
 awning=max(.714,min(1.783,road-.614))
 if f.w>3.7:
  alley_canopy(f,plateZ+.331,awning,.423,dense and f.w<19.)
  n=max(1,round(f.w/3.916))
  for j in range(n+1):
   u=(f.w-.39)*(j/n-.5)
   f.box(u,awning*.437,plateZ-.259,.152,awning*.923,.153,c)
   if not dense or awning<1.087:continue
   point=Point(f.xy(u,awning-.247))
   if point.distance(ROADS)<1.248 or point.distance(ALL)<.252:continue
   if open_width and abs(u)<open_width*.5+.381:continue
   column(f,u,awning-.247,f.foot(u,awning-.247)+.159,plateZ-.183,c,.143,dense)
 if f.w>=5.53 and road>1.933:
  daylight(f,plateZ-.273,seed)
  if dense and f.w>9.16:daylight(f,plateZ-.273,seed,True)
 if sign and f.w>4.317 and road>1.289:
  plate(f,sign,plateZ-.637,min(len(sign)*.616+.541,f.w*.51),.747,.287,0x372d24 if seed%3 else 0x793321,0xe2be75,.437)
