"""Open street shops and a playable pair of dining tables at the mapped restaurant."""
from town_homes import *
def display(q,z,seed,dim=False):
 # Vessels and caddies rather than flat textures. No dishes on interactive tables.
 n=4 if dim else 6
 for j in range(n):
  x,y=q.xy(q.w*((j+.5)/n-.5),.237)
  r=.096+.021*((seed+3*j)%4)
  shade=(0x785037,0xa9a087,0x5b5840,0x3e5c59,0x89643a)[(j+seed)%5]
  if seed%3==0:
   q.box(q.w*((j+.5)/n-.5),.254,z+.194,.287,.23,.387,shade,WEAVE)
   q.panel(q.w*((j+.5)/n-.5),.382,z+.218,.132,.174,0xd2ae79,0)
  else:
   q.p.revolve(x,y,[(z,r*.682),(z+r*1.541,r),(z+r*1.998,r*.427),(z+r*2.256,r*.514)],shade,BLANK,CERAMIC,N=7)
   q.p.pipe((x,y,z+r*2.251),(x,y,z+r*2.458),r*.486,0xb7946c,m=WOOD,N=6)
def wood_counter(f,z,ware=False,seed=0):
 w=f.w
 f.box(0,0,z+.451,w-.074,.621,.867,0x5a3829)
 f.box(0,0,z+.92,w,.817,.096,0xad7950)
 f.panel(0,.313,z+.488,w-.212,.572,0x714d35)
 for u in (-w*.26,0,w*.26):
  f.panel(u,.321,z+.467,w*.211,.491,0x543221)
  f.panel(u,.329,z+.488,w*.188,.383,0x74492d)
 if ware:display(f,z+.97,seed,True)
def dining(f,interactive):
 top=f.foot()+1.014
 c=0x9a6440;w=1.482
 for i in range(7):
  f.box(0,.116*(i-3),top-.042,w,.114,.084,scaled(c,.943+.017*i))
 for side in (-1,1):
  f.box(0,side*.337,top-.147,w-.097,.08,.14,0x614128)
  for u in (-.599,.599):f.box(u,side*.331,top-.468,.081,.081,.882,0x785031)
  x,y=f.xy(.368*side,.853)
  table=f.xy(.368*side,.156)
  seat=grade(x,y)+.237+.463
  q=Face.axis(f.p,x,y,.447,f.angle)
  q.box(0,0,seat-.033,.473,.463,.066,0xa97744)
  q.box(0,0,seat-.091,.421,.428,.06,0x805338)
  for s in (-1,1):
   q.box(0,s*.153,seat-.303,.361,.041,.048,0x694327)
   for t in (-1,1):
    q.box(t*.162,s*.153,seat-.283,.061,.061,.433,0x764723)
  if interactive:TEAS.append(np.round([*en(x,y),BASE+seat,*en(*table),BASE+top,1.],4).tolist())
  else:
   f.p.revolve(*table,[(top,.068),(top+.084,.11),(top+.118,.116)],0xc5c5ad,BLANK,CERAMIC,N=9)
def backwall(p,q,s,seed,food):
 q.panel(0,.062,s+1.671,q.w,3.342,0xc6b79e,0,bulb(TEA,.057))
 for j in (-1,0,1):
  k=q.span(j*q.w*.327,q.w*.308,.104)
  if j==0 and food:
   k.box(0,.1,s+1.853,k.w,.147,1.832,WALNUT)
   k.panel(0,.189,s+1.853,k.w-.128,1.714,0x323934)
   for i,t in enumerate(('凉粉','面片汤','白肉')):
    k.print(t,0,.212,s+2.26-i*.417,.319*len(t),.279,0xe2d7be,bulb(TEA,.331),512,0,'serif',.019)
  else:
   k.box(0,.026,s+1.131,k.w,.317,2.486,0x493328)
   for u in (-.5*k.w,.5*k.w):k.box(u,.21,s+1.151,.11,.417,2.494,0x7e5537)
   for m in range(3):
    z=s+.664+.651*m
    k.box(0,.254,z,k.w,.414,.066,0x895d3f)
    k.panel(0,.471,z-.027,k.w,.032,0xe3bc8d,LED,bulb(TEA,.563))
    if m==1:display(k,z+.033,seed+j,k.w<2.14)
    else:
     for n in range(4):
      col=(0x755740,0xa58c68,0xba9e7b,0x55594e)[(n+j+seed+2*m)%4]
      k.panel((n-1.5)*k.w*.218,.35,z+.272,k.w*.137,.417,col,WEAVE)
  if j:
   x,y=k.xy(0,.847)
   lantern(p,x,y,s+2.543,.166,.923,2,.46)
def shop_room(doc,oid):
 p=Site();g,f,A,width,depth,start=entry_frame(oid,p)
 seed=int(oid[-3:]);name=SIGNS[seed];ls=levels(oid)
 restaurant=oid==REST
 floor=top_grade(g)
 eave=floor+3.675+(ls-1)*2.952
 plateZ=floor+3.464
 room_w=min(width-1.214,10.748 if restaurant else 7.233)
 room_d=min(depth-.711,8.395 if restaurant else 6.147)
 door=min(4.277 if restaurant else 3.429,room_w*.61)
 interior=A.rect(-room_w*.5,.45,room_w*.5,room_d)
 opening=A.rect(-door*.5,-.454,door*.5,.715)
 cut=interior|opening
 wall=TONES[(seed+2)%6]
 p.section('可进店堂、高窗与木制排门')
 p.extrude(g-cut,min(elevations(g))-.218,eave,wall,m=0)
 p.extrude(g&cut,plateZ-.319,eave,0x754c33,m=WOOD)
 crestline(p,g,eave,wall,angle=A.a,extend=.414,details=True)
 paving(p,g,.233,0x8a806e if seed%2 else 0xa9a194,WALK)
 if restaurant:paving(p,g&cut,.24,0xb6ac98,STONE)
 timber_front(f,f.foot()+.246,plateZ,eave,seed,ls,True,door,name)
 display_goods(f,seed,door)
 for side in (-1,1):
  q=A.face(p,room_w*.5*side,.5*(room_d+.447),room_d-.491,-side*pi/2)
  q.band(q.foot()+.411,.192,.383,0x6e4e39,.097)
  for j in range(2):
   k=q.span((j-.5)*q.w*.512,q.w*.417)
   fret(k,q.foot()+1.316,1.437,WALNUT,.129,restaurant)
   q.post((j-1)*.493*q.w,.083,av(plateZ,q.foot()),.176,.141,plateZ-q.foot(),0x674028)
  for j in range(3):
   u=(door*.5-.108+j*.146)*side
   f.box(u,-.27,f.foot(u)+1.583,.112,.684,2.715,scaled(CHESTNUT,.882+.08*j))
  f.box(side*(door*.5+.318),.026,plateZ-.556,.116,.687,.106,0x7d492c)
 for i in range(4):
  v=(i+.61)*room_d/4
  f.box(0,-v,plateZ-.432,room_w+.191,.216,.311,0x583426)
 p.section('木柜、货架、竹器与桌凳')
 back=A.face(p,0,room_d,room_w-.163)
 backwall(p,back,back.foot()+.246,seed,restaurant)
 if restaurant:
  for sign in (-1,1):
   q=A.face(p,sign*2.474,3.574,1.473)
   dining(q,True)
   x,y=q.xy(0,.034);p.luminaire(x,y,grade(x,y)+.261,3.147,.31,0)
   tx,ty=A.uv(sign*4.277,5.3)
   bamboo(p,tx,ty,grade(tx,ty)+.231,1.866,seed+sign,3)
   x,y=A.uv(sign*2.48,3.87)
   lantern(p,x,y,plateZ-.99,.204,.89,2,.347)
  counter=A.face(p,0,room_d-1.742,4.743)
  wood_counter(counter,counter.foot()+.251,False,seed)
  for i in range(3):
   x,y=counter.xy(.458*(i-1),-.135)
   p.revolve(x,y,[(counter.foot()+1.221,.144),(counter.foot()+1.359,.144)],0xb6834f,BLANK,WEAVE,N=10)
 else:
  counter=A.face(p,-.822,room_d-1.535,3.697)
  wood_counter(counter,counter.foot()+.24,True,seed)
  if name in ('茶铺','盖碗茶','豆花','小吃'):
   dining(A.face(p,1.973,2.313,1.469),False)
  else:
   b=A.face(p,2.61,room_d*.511,room_d*.593,-pi*.5)
   wood_counter(b,b.foot()+.223,True,seed+2)
 x,y=A.uv(0,1.869)
 p.luminaire(x,y,grade(x,y)+.278,3.177,.371,0)
 end=room_d-2.783
 trace(oid+'-shop',[start,A.uv(0,-.64),A.uv(0,.898),A.uv(0,end)])
 SPLITS[oid]=dict(title=name,entry=list(f.xy()),detected=restaurant,depth_m=round(room_d,3),width_m=round(room_w,3),portal_m=round(door,3))
 for edge in frames(p,g,3.):
  if abs(f.x-edge.x)+abs(f.y-edge.y)<1.03:continue
  if Point(edge.xy(0,.887)).distance(ALL)<.24 or sline(edge).distance(ROADS)<.968:continue
  edge.band(edge.foot()+.587,.128,.887,0x756e63,.114,STONE)
  edge.band(eave-.231,.231,.153,CHESTNUT,.186)
  n=max(1,round(edge.w/5.176))
  for j in range(n):
   q=edge.span(edge.w*((j+.5)/n-.5),min(2.13,edge.w/n*.594))
   fret(q,q.foot()+1.523,1.391,CHESTNUT,.096)
   if ls>1:fret(q,eave-2.201,1.371,CHESTNUT,.062)
 if restaurant:
  finish(p,doc,oid,'洛带 · 供销社饭店',ls,'按同轮廓内的地图店名点定位。展柜、室内、茶桌和四个茶座是可玩布置，无法据此推断现时经营或实际陈设。',[osm('n4711969617'),GOOSE,DINER,PAPER],teaSeats=list(TEAS))
 else:finish(p,doc,oid,'洛带 · '+name,ls,'沿用居民建筑轮廓并设置可步入的前店。铺面题材、房间及器物为体验性设计，未核实商户身份。',[PAPER,FORM,SANDAL])
def residential(doc):
 for o in IDS:
  if o in HOUSES:courtyard_home(doc,o)
  elif o in ROOMS:shop_room(doc,o)
  elif o not in SPECIAL:normal(Site(),doc,o)
 print('Dwellings',len(PARTS),'triangles',sum(q['triangles']for q in PARTS.values()),flush=True)
