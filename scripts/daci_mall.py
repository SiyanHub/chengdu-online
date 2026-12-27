"""Low-rise Taikoo Li perimeter. Preserve all mapped shell polygons and levels."""
from daci_court import *
PEDESTRIAN={o:g for o,g in W.items()if DATA['walks'][o]['type']=='pedestrian'and o!='w114379336'}
SPINES=sh.union_all(list(PEDESTRIAN.values()))
STORE=stem(109)
ARCADE=stem(116)
OLD={stem(119),temple(407),temple(409),temple(410)}
SHOP_OIDS=tuple([stem(i)for i in [*range(62,88),*range(96,110),116,118,119,121,122,123,124]]
  +[temple(406),temple(407),temple(409),temple(410),'w662217740'])
# The source points identify a building, not a precise facade or current lease.
NAMES={o:[(t,P[n])for t,x,y,n in DATA['places']if B[o].covers(P[n])] for o in SHOP_OIDS}
APPLE='https://www.apple.com.cn/retail/taikoolichengdu/'
PRESS='https://www.cdrx.net/cdrx/news/2015/11/22/41498_1.shtml'
STREET='https://www.taikooli-chengdu.com/zh-CN/AboutUs/ProjectSummary'
GRAY=0x393d3d
STEEL=0x343434
METAL_MED=0x615d56
SHOWROOM=0x728081
TINT=0x668586
SOFT=(1.,.838,.633)
LEDWHITE=(.911,.928,1.)
BRONZE=0x947551
ALLOY=0xbababa
WARM_FRAME=0x72533c
SLAB=0xbeb9ad
DRIFT=0xc3ac8b
PUBLIC_SECTION='钢柱出檐、廊下灯与橱窗'
STYLES=[
 # Wall, mullion, glass, inset eave, store name.
 (0xbab4a7,0x343635,0x6e8080,0x7f5438,0x282622),
 (0x4c4b47,0x393934,0x687673,0x835a3e,0xe9e6dc),
 (0xc9c9bf,0x55524a,0x829592,0x92603b,0x31312e),
 (0x75573b,0x423734,0x8c8777,0x886344,0xeee2cd),
 (0x353b39,0x2b322f,0x77868a,0x765837,0xf7edda),
 (0xc6baa3,0x7c624a,0x7a8480,0x795337,0x423328)]
def glazing(f,u,v,z,w,h,c,lum,kind=19):
 # The runtime shader uses one UV island per glazed bay. The opening
 # itself and its returns are independent surfaces.
 if min(w,h)<=.03:return
 p=f.p
 if not hasattr(p,'panels'):p.panels=[]
 p.panels.append((len(p.v),0.,1.))
 f.panel(u,v,z,w,h,c,kind,bulb(SOFT,lum))
def arch_levels(oid):
 return STOCK[oid]['levels']or(1 if oid in OLD or oid==stem(85)else 2)
def topplan(g,oid):
 h=4.263 if oid in OLD else 5.148
 if oid in (stem(85),stem(123),stem(124)):h=3.883
 # Flat shared lintel above each individual mapped footprint. A stepped
 # lower plinth follows the DEM and is not a claimed storey height.
 z=max(elevations(g))+.162
 return z+h,z+h+4.233*(arch_levels(oid)-1)
def roofs(p,g,oid,z,c):
 cuts={stem(65):-177.43,stem(86):91.,stem(102):127.53,stem(119):-177.99,temple(407):-56.94}
 if STOCK[oid]['tags'].get('roof:shape')!='gabled':
  p.extrude(g.buffer(.471,join_style='mitre'),z,z+.137,GRAY,m=METAL)
  p.extrude(g-g.buffer(-.21,join_style='mitre'),z+.091,z+.394,METAL_MED,m=METAL)
  return
 if oid in cuts:
  mask=box(-199,-299,299,cuts[oid])
  plain_ridge(p,g&mask,z,.389,c,None)
  plain_ridge(p,g-mask,z,.387,c,None)
 else:plain_ridge(p,g,z,.327,c,None)
def label_bill(f,label,z,style):
 color,frame,gl,wood,txt=style
 # A neutral printed name at a mapped store. No brand artwork.
 h=.507
 w=sum(.485 if ord(c)>2000 else .329 if c.isupper() else .264 for c in label)
 w=min(max(1.181,w),f.w-.681)
 if w<1.:return
 bright=bulb(SOFT,.753)if txt>0xc00000 else BLANK
 f.print(label,0,.303,z,w,h,txt,bright,510,0,'sans',.013)
def canopies(f,z,depth,frame,wood,rails):
 width=f.w
 f.box(0,depth*.491,z,width+.184,depth,.216,STEEL,METAL)
 f.box(0,depth*.441,z-.141,width+.022,depth*.861,.066,wood,WOOD)
 f.band(z-.169,.113,.223,frame,depth-.051,METAL)
 f.band(z-.221,.076,.036,0xffebc6,depth-.017,LED,bulb(SOFT,.862))
 f.band(z-.168,.041,.047,0xffebbc,depth*.481,LED,bulb(SOFT,.867))
 if rails:
  # Upper gallery at the first-storey soffit with a slim balustrade.
  f.band(z+.25,.069,.147,0x7f8986,depth-.167,METAL)
  f.band(z+1.075,.092,.078,0x565d5a,depth-.144,METAL)
  f.panel(0,depth-.151,z+.753,width,.506,0x81918d,GLASS,bulb(SOFT,.041))
  n=max(1,round(width/2.917))
  for i in range(n+1):
   u=width*(i/n-.5)
   f.post(u,depth-.074,z+.657,.05,.116,1.029,frame,METAL)
def columns(f,z,depth,frame,wood):
 n=max(1,round(f.w/5.711))
 for i in range(n+1):
  u=(f.w-.41)*(i/n-.5);v=depth-.374
  x,y=f.xy(u,v);point=Point(x,y)
  # Leave the centreline, including its turns, clear for a walker.
  if point.distance(SPINES)<1.291:continue
  if any(g.contains(point)for g in BUILDING_INDEX.geometries.take(BUILDING_INDEX.query(point))):continue
  low=f.foot(u,v)+.154
  f.box(u,v,av(low,z)-.067,.172,.211,z-low+.016,frame,METAL)
  f.box(u,v,low+.108,.294,.327,.324,0x706a5c,STONE)
  f.box(u,v,z-.366,.263,.34,.288,frame,METAL)
  f.box(u,v-.504,z-.317,.186,1.478,.213,frame,METAL)
  # Columns carry an inset vertical wooden strip on selected elevations.
  if i%3==0:
   f.panel(u,v+.111,av(low,z),.058,z-low-.711,wood,WOOD)
   x,y=f.xy(u,depth+.3)
   f.p.luminaire(x,y,grade(x,y)+.218,2.873,.178,0)
BUILDING_INDEX=sh.STRtree(list(B.values()))
def showcase_bay(q,low,top,seed,frame):
 # Stone-lined exhibition niche with a raised product plinth. Attributes
 # vary by bay, keeping the repeated structural frame distinct from goods.
 w=q.w;h=top-low
 shadow=(0x373636,0x454342,0x283c3b,0x544337)[seed%4]
 lining=(0x81644e,0x97918a,0x615548,0x3f5558,0x9b7757)[seed%5]
 q.panel(0,.084,av(low,top),w,h,shadow,GLASS,bulb(SOFT,.076))
 q.panel(0,.094,av(low,top),w*.77,h*.828,lining,0,bulb(SOFT,.083))
 if seed%3==2:
  # Suspended panels and shelves in a lit retail window.
  for k in (-1,0,1):
   c=(0x875535,0x4f5b57,0xc0ad84,0xa09e93)[(seed+k)%4]
   q.panel(.221*w*k,.109,low+h*.527,w*.183,h*(.529+.071*k),c,WEAVE,bulb(SOFT,.092))
   q.panel(.221*w*k,.126,low+h*(.792+.035*k),w*.163,.033,0xf2d69c,LED,bulb(SOFT,.813))
 else:
  # Abstract merchandise and silhouettes at two depths behind the frame.
  q.panel(0,.116,low+.452,w*.733,.366,0x978777,STONE)
  q.strip(0,.279,low+.653,w*.739,.163,.061,0xd1bc90,METAL)
  for k in (-1,0,1):
   u=w*.233*k
   l=low+.688+(.193 if k==0 else 0)
   if k==0:q.panel(0,.147,l-.096,.738,.198,0xb5ada4,STONE)
   c=(0x936239,0x333b3c,0xf5d6a6,0xc2895e,0x633931,0x98795b)[(seed+3*k+abs(k))%6]
   size=.511+.025*((seed+k)%5)
   q.post(u,.232,l+.213,size,.076,.409,c,WEAVE)
   q.panel(u,.247,l+.293,size,.077,scaled(c,.731),WOOD)
   q.panel(u,.258,l+.217,.04,.11,0xd8bd7d,COPPER)
   q.blade(u-size*.29,l+.387,u-size*.164,l+.565,.026,.239,c,WOOD)
   q.blade(u-size*.164,l+.565,u+size*.164,l+.565,.026,.239,c,WOOD)
   q.blade(u+size*.164,l+.565,u+size*.29,l+.387,.026,.239,c,WOOD)
  q.panel(0,.119,top-.613,w*.242,.027,0xd7be90,LED,bulb(SOFT,.422))
 for side in (-1,1):
  q.post(w*.406*side,.301,av(low,top),.074,.197,h-.291,frame,METAL)
  q.panel(w*.379*side,.161,av(low,top),.032,h*.837,0xffdec4,LED,bulb(SOFT,.654))
 q.panel(0,.182,top-h*.092,w*.736,.047,0xf9ddbc,LED,bulb(SOFT,1.172))
def street_wall(f,base,cap,style,idn,labels,levels):
 color,frame,gl,wood,txt=style
 # Retail side facing a mapped public route or the central plaza.
 line=LineString([f.a,f.b])
 dist=line.distance(SPINES)
 if dist<1.14:
  # Narrow western corner. Recess the sill into the masonry without
  # changing the footprint or moving the underlying pedestrian way.
  f=f.span(0,f.w,-.057)
 principal=dist<11.7 or line.distance(COURT)<14.1 or line.distance(EDGE)<5.7
 eave=principal and f.w>6 and dist>1.67
 if principal and f.w>5.34 and eave:
  projection=min(2.327,max(1.215,dist-.565))
  canopies(f,base-.363,projection,frame,wood,levels>=2 and idn%4!=0)
  if projection>1.621 and f.w>8:columns(f,base-.534,projection,frame,wood)
 else:
  f.band(base-.287,.544,.218,STEEL,.493,METAL)
  if principal:f.band(base-.367,.037,.032,0xf1d398,.499,LED,bulb(SOFT,.784))
 f.band(cap-.137,.697,.148,0x373733,.639,METAL)
 f.band(cap-.283,.51,.091,wood,.412,WOOD)
 n=max(1,round(f.w/(4.771 if principal else 6.18)));bw=f.w/n
 for j in range(n):
  u=(j+.5-n*.5)*bw
  z=f.foot(u)+.171
  h=base-z-.963
  if h<1.71:continue
  q=f.span(u,bw-.217)
  c=scaled(gl,.88+((idn+j*13)%17)*.012)
  r=(idn*7+j*19)%29
  # Glass sits behind the metal mullions and commercial fascia.
  f.post(u+bw*.5-.053,.188,av(cap,z)-.018,.13,.21,cap-z+.036,frame,METAL)
  door=j==n//2 or(n>6 and j==n//2-2)
  elev=base-1.581 if labels else base-1.227
  l=z+.114
  if not principal and r%5==1:
   f.panel(u,.071,av(elev,l),bw-.418,elev-l-.066,scaled(color,.868),STONE)
  else:
   showcase=principal and not door and dist>1.314 and r%4!=1 and q.w>3.023
   if showcase:showcase_bay(q,l,elev,r,frame)
   elif principal:
    q.panel(0,.083,av(l,elev),q.w,elev-l,scaled(c,.864),GLASS,bulb(SOFT,.064+r*.0017))
    for sign in (-1,1):
     q.post(sign*q.w*.304,.134,av(l,elev),.048,.053,elev-l,frame,METAL)
    q.panel(0,.154,elev-.651,q.w,.053,frame,METAL)
   else:glazing(q,0,.081,av(l,elev),q.w,elev-l,c,.057+r*.0051,18 if door else 19)
   f.strip(u,.213,l,bw-.141,.198,.226,frame,METAL)
   f.strip(u,.218,elev,bw-.134,.168,.192,frame,METAL)
   if principal:
    gap=elev-l
    q.panel(0,.082,elev-.14,q.w,.031,0xe0c38b,LED,bulb(SOFT,.397))
    if door:
     q.post(0,.158,av(l,elev),.083,.077,gap,frame,METAL)
     for s in (-1,1):
      q.box(.127*s,.161,l+1.218,.029,.051,.811,0xc7bba5,METAL)
      q.panel((q.w*.273)*s,.099,l+1.332,q.w*.436,.023,0xb4b5ab,METAL)
    elif idn%3 and not showcase:
     # Illuminated recessed product ledges, no advertising images.
     q.strip(0,.219,l+.413,q.w*.781,.134,.099,0xaca797,STONE)
     if (idn+3*j)%6==1:
      q.panel(-q.w*.229,.101,l+1.538,q.w*.343,1.722,0xd8c5ac,WEAVE,bulb(SOFT,.18))
      for m in range(3):
       q.panel(-q.w*.229,.113,l+1.792-m*.167,q.w*(.174-m*.033),.034,0x857764,METAL)
  if levels>1:
   for k in range(levels-1):
    upper=base+4.233*k
    if idn%6==3 and j%3==0:
     q.panel(0,.067,upper+2.115,bw-.217,3.342,wood,WOOD)
    else:
     glazing(q,0,.064,upper+2.076,bw-.227,3.431,scaled(c,.897),.079+r*.004,19)
    if principal and ((idn%6==3 and j%3==0)or(idn%4==2 and j%2==1)):
     count=max(4,round(q.w/.425))
     for i in range(count):
      q.post(q.w*((i+.5)/count-.5),.269,upper+2.077,.091,.207,3.684,wood,WOOD)
    else:
     q.panel(0,.108,upper+3.531,bw-.215,.122,frame,METAL)
  if principal and eave:
   f.box(u,.583,base-.579,.081,1.081,.078,wood,WOOD)
 if labels:
  f.panel(0,.218,base-1.05,f.w-.037,.907,color,STONE)
  for j,label in enumerate(labels):
   q=f.span(f.w*((j+.5)/len(labels)-.5),f.w/len(labels)-.311)
   label_bill(q,label,base-1.079,style)
def shop(doc,oid):
 p=Site();g=B[oid];row=STOCK[oid]
 p.section('原图占地与低层体量')
 levels=arch_levels(oid);base,cap=topplan(g,oid)
 idx=int(oid[-3:]);style=STYLES[(idx*5+3)%len(STYLES)]
 if oid==ARCADE:
  # North-south footway w653814111 is explicitly mapped through the
  # otherwise solid one-storey block. Keep the roof over the path.
  cut=box(134.18,-202.,138.364,-179.7)
  walls=g-cut
  p.extrude(walls,min(elevations(g))-.417,cap,style[0],m=STONE)
  p.extrude(g&cut,cap-.941,cap,STEEL,m=METAL)
 else:
  p.extrude(g,min(elevations(g))-.462,cap,style[0],m=STONE)
  walls=g
 p.section(PUBLIC_SECTION)
 faces=frames(p,walls,2.18)
 labels={}
 for label,point in NAMES[oid]:
  valid=[f for f in faces if f.w>6.18]
  if not valid:continue
  def score(f):
   l=LineString([f.a,f.b])
   return l.distance(point)+l.distance(SPINES)*.887-min(f.w,15)*.267
  f=min(valid,key=score)
  labels.setdefault(f,[]).append(label)
  # A single second text at the side of signed corner buildings.
  if len(NAMES[oid])==1 and f.w>15.4:
   options=[t for t in valid if abs(t.si*f.si+t.co*f.co)<.214 and
     LineString([t.a,t.b]).distance(SPINES)<5.34 and t.w>11.74]
   if options:labels.setdefault(min(options,key=score),[]).append(label)
 for i,f in enumerate(faces):
  if Point(f.xy(0,1.126)).within(walls):continue
  street_wall(f,base,cap,style,idx+7*i,labels.get(f,[]),levels)
 p.section('坡瓦屋顶与山墙'if row['tags'].get('roof:shape')else '平屋盖与女儿墙')
 roofs(p,g,oid,cap,style[0])
 label=' · '.join(t for t,pt in NAMES[oid])
 fallback='穿街廊'if oid==ARCADE else '街巷商舍'
 text='沿用地图占地及已标层数和屋顶类型。缺少标签的层数、檐高、橱窗、廊柱、灯带和门头按项目照片推断。'
 if oid==ARCADE:text+='步道通过楼体处拟作穿廊。'
 if label:text+='商户根据同轮廓内的地图点标注，门面归属和经营现状待核。'
 finish(p,doc,oid,'太古里 · '+(label or fallback),levels,text,[OVAL,BOOK,LIGHTING])

def preserved_house(doc,oid):
 p=Site();g=B[oid]
 p.section('传统院落、木作花格与瓦檐')
 z,h=topplan(g,oid)
 p.extrude(g,min(elevations(g))-.461,h,0xd9d3c4,m=BRICK)
 roofs(p,g,oid,h,0xc5c0af)
 fronts=[]
 for i,f in enumerate(frames(p,g,3.228)):
  if Point(f.xy(0,.873)).within(g):continue
  low=f.foot()
  f.band(low+.512,.191,.773,0x67665e,.157,STONE)
  f.band(h-.688,.363,.247,0x4d3428,.324)
  f.band(h-.269,.691,.184,0x593a2e,.644)
  f.band(h-.181,.841,.077,0x4d514c,.787,CERAMIC)
  f.band(h-.429,.633,.047,0xf6d7a7,.536,LED,bulb(SOFT,.53))
  n=max(1,round(f.w/3.44));bw=f.w/n
  for j in range(n):
   u=(j+.5-n*.5)*bw
   q=f.span(u,bw-.424,.021)
   if q.w<1.311:continue
   z=q.foot()+.221
   f.post(u+.466*bw,.241,av(z,h),.178,.264,h-z+.177,0x493329)
   if j==n//2 and f.w>7.06:
    wicket(q,z,2.782,min(2.101,q.w),True)
    fronts.append((LineString([f.a,f.b]).distance(SPINES),q))
    if i%2==0:lantern(p,*q.xy(.417*q.w,.587),h-.963,.188,.916,2,.214)
   else:
    timber_window(q,z+.63,2.121,1 if i%3 else 3,0x603d2b,True,.362)
 if oid==temple(407):
  for x,y in ((111.967,-59.721),(115.873,-66.615)):
   bamboo(p,x,y,grade(x,y)+.231,3.617,int(178+x+y),n=6)
 name=STOCK[oid]['name']or('谧寻茶室'if oid==temple(409)else '院落厢房')
 if fronts and oid!=temple(410):
  q=min(fronts,key=lambda pair:pair[0])[1]
  plate(q,name,h-.994,min(q.w+.463,2.99),.688,.427,0x322d29,GOLD,.408)
 finish(p,doc,oid,'太古里 · '+name,1,
  '地图占地与坡顶保留。历史建筑尺度、格门、挂灯及院内绿植据街区风貌推断。店名不代表当前租户。',[SWIRE,STREET,BOOK])
def retail_table(f,height,seed):
 # A visitor can walk around all four sides. Original miniature display
 # props have no logos or copied imagery.
 f.box(0,0,height-.052,3.594,1.418,.104,0xc69d6a,WOOD)
 for sign in (-1,1):
  f.box(sign*1.667,0,height-.54,.124,1.321,.911,0xb89260,WOOD)
  for j in range(3):
   u=(j-1)*1.058;side=sign*.394
   c=(0x467984,0xb67962,0x688750,0xc69e61,0x9b8887)[(seed+sign*3+j)%5]
   q=f.span(u,.377,side)
   if sign<0:q=Face(f.p,q.b,q.a)
   if seed%3==0:
    q.box(0,.027,height+.016,.374,.247,.021,0x959999,METAL)
    q.box(0,-.098,height+.141,.367,.023,.227,0x4b5052,METAL)
    q.panel(0,-.081,height+.141,.352,.208,c,LED,bulb(LEDWHITE,.314))
    for k in range(4):q.panel(0,.013,height+.026,.291,.003,0x565c5a,0)
   else:
    q.box(0,-.02,height+.031,.124,.128,.048,0xe1dfd9,METAL)
    q.box(0,0,height+.123,.097,.02,.178,0x393d42,METAL)
    q.panel(0,.012,height+.124,.085,.157,c,LED,bulb(LEDWHITE,.426))
def showcase(doc):
 p=Site();g=B[STORE]
 p.section('双层独栋店、无柱大厅')
 z=grade(*center(g))+.208
 lo=min(elevations(g))-.211;mid=z+5.127;cap=z+9.968
 paving(p,g,.228,0xc7c6bd,STONE)
 p.extrude(g,cap,cap+.241,0xb8b8b6,m=METAL)
 p.extrude(g,cap-.043,cap,0xe6e2d8,bulb(LEDWHITE,.459),0)
 p.extrude(g,mid,mid+.284,0xadafb0,m=METAL)
 p.extrude(g,mid-.179,mid,0xf2eee4,bulb(LEDWHITE,.192),0)
 for i,f in enumerate(frames(p,g)):
  north=f.co<-.97
  south=f.co>.97
  if south:
   f.box(0,0,av(lo,cap),f.w,.339,cap-lo+.207,0xa5a8a8,METAL)
   continue
  panes=13 if north else 9
  for j in range(panes):
   u=f.w*((j+.5)/panes-.5)
   bw=f.w/panes
   q=f.span(u,bw)
   # The renderer is opaque. Thin reveals and highlights frame an open
   # optical field. A sill around the flanks confines access to the door.
   if not north or abs(u)>2.448:
    q.box(0,0,av(lo,z+.69),bw,.176,z+.69-lo,0x889b9e,GLASS)
    q.box(0,0,z+.689,bw,.194,.053,0xbbc6c9,METAL)
    q.panel(0,.027,mid-.386,bw,.322,0x91a7ad,GLASS)
    q.panel(0,.038,z+1.349,bw,.028,0x819498,GLASS)
    q.box(.5*bw,0,av(z+.63,mid),.038,.192,mid-z-.607,0xb8c7ca,GLASS)
   elif abs(u)>1.:
    q.box(u*.193,0,av(lo,mid),.089,.179,mid-lo,0xb9bec0,METAL)
   q.panel(0,.043,mid+2.567,bw-.041,4.629,0x94a9ab,GLASS,bulb(SOFT,.183))
   q.post(.5*bw,.059,mid+2.6,.064,.149,4.777,0xabc1c0,GLASS)
  f.band(cap-.197,.32,.496,0xb7b5ae,.257,METAL)
  f.band(cap-.415,.178,.057,0xfbfbf4,.19,LED,bulb(LEDWHITE,.861))
  f.band(mid+.023,.221,.562,0xa8afaf,.153,METAL)
  f.band(mid+.281,.171,.058,0x677e82,.126,GLASS)
  if north:
   f.print('Apple',0,.143,mid+2.411,3.228,1.138,0xeff1eb,bulb(LEDWHITE,1.279),561,.057,'sans')
   for sign in (-1,1):f.box(2.557*sign,.044,av(mid,z+.243),.096,.21,mid-z-.243,0x9aabad,GLASS)
   f.box(0,.437,z+3.884,5.231,1.092,.066,0x929a9b,METAL)
   f.panel(0,.084,av(mid,z+3.991),5.111,mid-z-3.991,0x9faeab,GLASS)
 p.section('陈列桌、货架和顶灯')
 f=Face.axis(p,109.894,-172.89,30.363,pi)
 f.panel(0,.122,av(z,mid),f.w,5.141,0xe4e0d8,0,bulb(SOFT,.138))
 for i in range(7):
  x=(i-3)*4.124
  if i==3:
   f.box(x,.249,z+2.908,4.007,.17,2.411,0x33383d,METAL)
   f.panel(x,.341,z+2.908,3.891,2.312,0x7f9da2,LED,bulb(LEDWHITE,.479))
   f.print('成都',0,.377,z+2.886,1.219,.562,0xf6f5ea,bulb(LEDWHITE,.817),472,0,'sans')
   continue
  f.box(x,.231,z+2.138,3.542,.286,3.134,0xbeb6a7,WOOD)
  for k in range(4):
   t=z+1.004+k*.621
   f.box(x,.419,t,3.372,.345,.067,0xc9b89f,WOOD)
   f.panel(x,.608,t-.041,3.272,.034,0xffefd9,LED,bulb(SOFT,.709))
   for l in range(8):
    col=(0xd0cab9,0x3e4648,0xb2afa3,0x8b6f56)[(i+k+l)%4]
    f.panel(x+(l-3.5)*.386,.394,t+.257,.268,.371,col,STONE)
 for j in range(9):
  f.box((j-4)*3.217,9.784,mid-.19,.297,18.864,.046,0xf8f9f1,LED,bulb(LEDWHITE,.987))
 for i in range(4):
  x=99.611+i*6.864
  for j in range(3):
   y=-157.162-j*4.751
   f=Face.axis(p,x,y,3.618)
   retail_table(f,grade(x,y)+1.117,i+j)
 for x in (100.437,109.945,119.133):p.luminaire(x,-158.737,grade(x,-158.737)+.303,5.421,.377,2)
 finish(p,doc,STORE,'太古里 · Apple 成都太古里',2,
  '双层独栋和无柱底层参考开业报道。地图定位和轮廓不动。玻璃用细框留空表现，桌椅、展机和灯带为可步入情景推演。',[APPLE,PRESS])
def bridges(doc):
 p=Site();p.section('二层跨巷连廊')
 # Each deck starts and ends inside the adjacent mapped footprint.
 # The two landing levels may differ slightly because of the DEM.
 spans=[(73,72,(-1.424,-136.949),(8.566,-136.949),2.918),
        (72,75,(25.61,-122.98),(25.61,-110.424),3.187),
        (67,66,(7.41,-164.499),(-1.441,-164.499),2.786),
        (98,99,(86.87,-1.914),(86.87,-7.834),3.216),
        (97,106,(100.213,32.367),(114.889,32.367),2.96),
        (100,104,(98.967,104.127),(115.35,104.127),2.968)]
 for i,(ia,ib,a,b,width)in enumerate(spans):
  ga,gb=B[stem(ia)],B[stem(ib)]
  if not ga.covers(Point(a))or not gb.covers(Point(b)):continue
  f=Face(p,a,b)
  z1=topplan(ga,stem(ia))[0]-.283;z2=topplan(gb,stem(ib))[0]-.283
  def pt(t,v,h):return f.xyz(f.w*(t-.5),v,z1+(z2-z1)*t+h)
  def beam(v,h,w,d,c,m=METAL,lit=BLANK):
   p.beam(pt(0,v,h),pt(1,v,h),w,d,c,m=m,lit=lit)
  beam(0,-.172,width,.329,STEEL)
  beam(0,-.348,width-.18,.095,0x855939,WOOD)
  for side in (-1,1):
   v=side*width*.497
   beam(v,-.196,.164,.382,0x343632)
   beam(v*1.071,-.158,.064,.044,0xfbe8c2,LED,bulb(SOFT,.821))
   beam(v,1.051,.071,.082,0x656763)
   count=max(2,round(f.w/1.863))
   for j in range(count):
    s=(j+.025)/count;t=(j+.975)/count
    p.q(pt(s,v,.107),pt(t,v,.107),pt(t,v,1.013),pt(s,v,1.013),0x778f92,BLANK,GLASS)
    p.beam(pt(j/count,v,-.032),pt(j/count,v,1.073),.06,.096,0x656764,m=METAL)
  for j in (-1,1):
   beam(j*.49,-.417,.057,.044,0xffe8bc,LED,bulb(SOFT,.756))
  x,y=at(a,b,.5)
  p.luminaire(x,y,grade(x,y)+.187,4.126,.323,0)
 p.finish(doc,'太古里 · 跨街连廊',(3.38,-136.961),source='photo',estimated=True,oid='dc-link',use='landmark',
  links=[BOOK,OVAL],detailText='二层跨街连廊按项目照片和现有相邻轮廓推演，数量、跨位、桥宽与高程待核。')
def mall(doc):
 for oid in SHOP_OIDS:
  if oid==STORE:showcase(doc)
  elif oid in OLD:preserved_house(doc,oid)
  else:shop(doc,oid)
 bridges(doc)
 print('Taikoo Li',len(SHOP_OIDS),'buildings',sum(PARTS[o]['triangles']for o in SHOP_OIDS),'triangles',flush=True)
