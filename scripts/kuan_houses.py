"""Footprint-constrained Sichuan courtyard buildings for street-level exploration."""
from kuan_roof import *
from kuan_gate import portal,bracket,plate,lantern,ring
import kuan_interior as k2
ACTIVE=[*range(210,224),*range(226,263),264,265]
# East quarter, west quarter and intermediate commercial courtyards.
UPPER={211,216,221,226,229,236,242,244,248,249,252,254,257,261,264}
OPEN={210,212,214,216,218,220,221,222,223,226,227,229,230,233,235,236,237,238,239,241,242,243,244,245,247,248,251,252,253,254,256,257,260,261,262,264}
OLDGATE={214,226,230,233,235,238,241,242,252,253,260}
TITLES={223:'宽巷子 · 二号院',245:'宽巷子 · 斜门青砖院',241:'宽巷子 · 三只耳院落',
 235:'窄巷子 · 拴马石旁院落',248:'宽巷子 · 东口南院'}
# Generic craft/tea categories are illustrative except for the two POI matches.
SHOPS={211:'衣坊',212:'银饰',214:'天趣',216:'蜀绣',218:'茶馆',220:'竹器',221:'川味',223:'荣耀',
 226:'观花者也',227:'老茶馆',229:'中国红',236:'茶社',238:'小食',241:'三只耳',242:'茶铺',243:'蜀锦',
 247:'茶坊',248:'川茶',251:'竹艺',253:'花间',256:'茶饮',261:'茶馆'}
TEXTURES=(0x7c8181,0x93948b,0x7d807e,0x7e8180,0x9b998f,0x898a84)
HERO={220,221,222,223,241,243,245,248,264}
PORTS=[]

def frontage(f):
 # Associate only outward-facing segments with a main street.
 if abs(f.co)<.79 or f.w<3.23:return None
 best=None
 for o in STREETS:
  if o==WELL and f.x>-36:continue
  dy=lane(o,f.x)-f.y;dist=abs(dy)
  if f.co*dy>=0 or dist>17.4:continue
  if best is None or dist<best[1]:best=(o,dist)
 return best[0]if best else None

def entrances(p,num,edges,courts):
 result={}
 if num not in OPEN:return result
 for q in courts:
  x,y,w,h=q
  if num==245 and x<-46:continue
  side=-1 if y>0 else 1 if y>-33 else -1 if y>-66 else -1 if num in (259,260)else 1
  candidates=[]
  for i,f in enumerate(edges):
   lane_id=frontage(f)
   if not lane_id or f.w<5.321 or side*f.co>0:continue
   delta=(x-f.x)/f.co
   if abs(delta)>f.w*.5-1.879:continue
   o=abs(f.xy(delta)[1]-y)-h*.5
   if o<1.29 or o>14.4:continue
   candidates.append((o,i,delta,lane_id))
  if not candidates:continue
  dist,i,delta,lane_id=min(candidates)
  f=edges[i]
  width=3.064 if num==223 else 2.686 if num in HERO else 2.319 if num%3 else 2.571
  width=min(width,f.w-2*abs(delta)-1.421)
  g=f.span(delta,width)
  left=g.xy(-width/2,.522);right=g.xy(width/2,.522)
  inner=y+side*(.5*h-.423)
  cut=Polygon([left,right,(right[0],inner),(left[0],inner)])
  # Test the centre and the inside edge before opening a door through a
  # concavity that might lead only to an exterior gap or into another wing.
  if not court(q).contains(Point(x,inner)):continue
  if i in result:continue
  result[i]=(g,cut,delta,q,lane_id)
 return result

def display(f,z,h,num,style,wood,inner=False):
 w=f.w
 f.panel(0,.037,z+h*.5,w,h,0x25352e,WINDOW,bulb(WARM,.123))
 if w<1.17:return
 n=max(1,round(w/1.179))
 for j in range(n+1):
  x=-w*.5+j*w/n
  f.post(x,.161,z+h*.5,.067,.151,h+.023,wood)
 f.strip(0,.133,z+.065,w,.15,.11,0x85745d)
 f.strip(0,.154,z+h-.042,w,.154,.083,wood)
 f.panel(0,.066,z+h-.244,w,.041,SUN,LED,bulb(WARM,1.041))
 if num==223:
  # Slatted coin screen above the low display cases.
  k2.products(f,z,num)
  for j in range(max(3,round(w/.366))):
   x=w*((j+.5)/max(3,round(w/.366))-.5)
   ring(f,x,.097,z+h-.281,.156,.023,0x895c39,WOOD,n=10)
   f.panel(x,.101,z+h-.281,.065,.066,0xccaa73,METAL)
  f.panel(0,.066,z+.521,w*.93,.361,0x905841)
  f.panel(0,.069,z+.718,w*.931,.037,GOLD,LED,bulb(TEA,.41))
  for x in (-.31,-.13,.113,.289):
   f.panel(w*x,.076,z+.823,.081,.162,0x81909a,GLASS,bulb(TEA,.136))
   f.panel(w*x,.082,z+.823,.063,.133,0xb9b7b1,LED,bulb(TEA,.346))
 else:
  for t in (.42,.868):f.panel(0,.062,z+t,w*.977,.058,CHESTNUT)
  for j in range(max(2,n*2)):
   u=w*((j+.5)/(n*2)-.5)
   c=(0xbda458,0xdccdab,0xb9502d,0x637a73)[(j+num)%4]
   f.panel(u,.079,z+.567,.218,.213,c,CERAMIC,bulb(TEA,.067))
   f.panel(u,.084,z+.683,.227,.036,WALNUT)
  f.panel(0,.078,z+.239,w,.396,wood)

def bay_run(f,zTop,num,style,upper=False,inner=False,story=False):
 if f.w<1.61:return
 choice=(num+style)%7
 wood=(WALNUT,0x73382b,0x64503c,0x533626,0x733c2b,0x422f27,0x5a3226)[choice]
 glazed=num==223 or num in (227,239,248,254,257)and not inner
 n=max(1,round(f.w/(4.13 if inner else 3.48)))
 step=f.w/n
 if step<1.73:return
 lo=f.foot()+.196
 if upper:
  lo=zTop-2.705;high=zTop-.48
 else:high=zTop-3.406 if story else zTop-.551
 if high-lo<1.79:return
 if upper:
  f.band(lo+.176,.142,.21,wood,.147)
  f.band(lo-.194,.132,.136,0x9d7550,.11)
  f.panel(0,.014,(high+lo)*.5,f.w,high-lo,WASH,STONE)
 if not upper:
  f.band(lo+.232,.179,.395,0x666964,.086,BRICK)
  f.band(lo+.473,.103,.079,CURB,.098,STONE)
 for i in range(n+1):
  u=f.w*(i/n-.5)
  if upper:z=lo
  else:z=f.foot(u)+.186
  height=high-z+.225
  if height<=.41:continue
  dark=scaled(wood,.844) if i%2 else wood
  if not inner or i%2==0:
   f.post(u,.167,z+height*.5,.176,.2,height,dark)
   if not upper:
    f.box(u,.076,z+.177,.283,.299,.449,0x898782,STONE)
    f.post(u,.244,z+.373,.332,.318,.076,0xacaa9d,STONE)
  if not upper and not inner and num in HERO and i<n:bracket(f,u,high-.228,.636,wood)
 for i in range(n):
  u=f.w*((i+.5)/n-.5)
  h0=lo if upper else f.foot(u)+.197
  d=high-h0
  if d<1.53:continue
  g=f.span(u,step-.323)
  if upper:
   timber_window(g,h0+.478,d-.512,style+num,wood,True,.091+.066*((num+i)%3),num in HERO)
   if (num+i)%2 and not inner:
    g.strip(0,.317,h0+.588,g.w,.112,.094,wood)
    for x in np.linspace(-g.w*.432,g.w*.432,9):g.panel(x,.297,h0+.386,.041,.358,wood)
  elif glazed and ((i+choice)%3!=0 or num==223 and inner):display(g,h0+.027,d-.033,num,style,wood)
  elif (i+style)%4==0 and not inner and num not in OLDGATE:
   shutters(g,h0+.026,d-.042,wood,num%4,num in HERO)
  else:
   bottom=.634 if inner else .902 if choice in (1,3,5) else .71
   if d>bottom+.46:timber_window(g,h0+bottom,d-bottom-.04,choice,wood,inner,.086+.061*((num+i)%3),num in HERO and not inner)
   if choice%2 and not inner:
    g.panel(0,.031,h0+.414,g.w-.053,.491,scaled(wood,1.17))
    for t in (-.178,.18):g.panel(0,.034,h0+.415+t,g.w-.162,.044,wood)
 if upper:return
 f.band(high+.155,.19,.293,wood,.146)
 f.band(high+.011,.195,.065,0x916c4b,.166)
 if not inner and num in HERO:f.panel(0,.187,high+.257,f.w-.056,.027,0xffdfac,LED,bulb(TEA,.75))

def wall_front(f,z,num,idx,story,door,road):
 p=f.p;w=f.w;style=(num*71+idx*13)%7
 front=z-2.84 if story else z
 hero=num in HERO
 extent=.75 if hero else .619
 wood_eave(f,front-.026,extent,style,hero)
 if story:
  wood_eave(f,z-.059,.57,style,False)
  bay_run(f,z,num,style,True,False,True)
  ribbed(f,front+.357,.065,.904,.286,TILE,0.,face=False)
 if door:
  g,cut,delta,q,lane_id,floor,h=door
  tag=SHOPS.get(num)
  if len(YARDS.get(num,[]))>1 and q!=YARDS[num][0]:tag=None
  cutWidth=g.w+1.316
  if num in OLDGATE:cutWidth+=.6
  ranges=[(-w/2+.166,delta-cutWidth*.5),(delta+cutWidth*.5,w*.5-.166)]
  portal(g,floor,h,num,tag,style=2 if num in OLDGATE else 1 if num==223 else style)
 else:ranges=[(-w*.5+.186,w*.5-.186)]
 for j,(l,r)in enumerate(ranges):
  span=r-l
  if span<.972:continue
  field=f.span((r+l)*.5,span)
  if num in OLDGATE or (not story and not hero and (num+idx+j)%5==2):
   field.band(f.foot()+.421,.236,.551,0x575e5e,.109,STONE)
   field.band(f.foot()+.736,.205,.097,0x979587,.117,STONE)
   field.band(front-.722,.164,.091,0x62635c,.119,STONE)
   n=max(1,int(span/5.12))
   for k in range(n):
    u=span*((k+.5)/n-.5)
    if span/n<2.012:continue
    if ((num*3+idx+k)%4==1)or num in (233,235,253):
     # Decorative circular leak window with timber infill.
     v=field.foot(u)+1.927
     field.curve(Point(u,v).buffer(.563,quad_segs=6),.015,0,0x2e3937,WINDOW,bulb(TEA,.103))
     ring(field,u,.072,v,.638,.111,0x5f6565,STONE,n=22)
     for m in np.linspace(-.411,.411,5):field.panel(u+m,.078,v,.031,2*sqrt(.51**2-m*m),BRASS)
     for m in (-.181,.181):field.panel(u,.081,v+m,.986,.031,BRASS)
    elif k%2==0 or num==241:
     x=field.span(u,min(span/n*.744,2.457))
     timber_window(x,x.foot()+1.372,1.234,style,WALNUT,False,.081,hero)
  else:bay_run(field,z,num,style,story=story)
 if not door and w>7.8 and num%3==1:
  k=f.span(.132*w,1.952);gate=k.foot()+.191
  wicket(k,gate,min(front-gate-.714,2.48),1.556)
 if not door and w>15 and road!=WELL and style%3:
  for j in (-1,1):
   u=w*.36*j
   lantern(p,*f.xy(u,.617),front-.884,.201,1.01,style%3,.29)
 if door or hero:
  for j in (-1,1):
   u=(w*.5-.292)*j
   z0=f.foot(u)+.184
   if front-z0>2.71 and w>7.:
    f.box(u,.151,z0+.217,.473,.404,.536,0x7f7f74,STONE)
    if hero:pot(p,*f.xy(u-j*.562,.49),f.foot(u)+.171,.207,False)
 if not door and w>5 and (num+style)%3==1:
  c=0x952e21 if num%2 else 0x385759
  e=front-.633
  f.box(-w*.37,.548,e+.018,.093,.883,.093,PINE)
  f.panel(-w*.37,.854,e-.309,.413,.685,c)
  f.print('茶',-w*.37,.865,e-.278,.289,.297,GOLD,bulb(TEA,.31),730)

def court_layout(p,num,q,z,story,seed):
 x,y,w,h=q;g=court(q)
 for i,(a,b)in enumerate(outlines(g)):
  # The exterior of the surrounding wings faces into the open courtyard.
  f=Face(p,b,a)
  if abs(f.si)<.7:continue
  if num==245 and y>-30 and f.x<x:
   # Stop the lattice where the diagonal walk from Kai Lu enters the court.
   f=Face(p,(f.x,y-.213),(f.x,y-h*.5+.039))
  if w<6.4 and num%2:continue
  if story:bay_run(f,z,num,seed+i,True,True,True)
  bay_run(f,z,num,seed+i,False,True,story)
  f.band(z-.257,.154,.177,WALNUT,.18)
  if f.w>7.7:
   for j in (-1,1):
    u=f.w*.37*j
    f.post(u,.186,(f.foot(u)+z)*.5,.162,.197,z-f.foot(u),CHESTNUT)
    if seed%3==0:lantern(p,*f.xy(u,.449),min(z-.722,f.foot(u)+2.794),.168,1.,seed%3,.137)
 # Inner stone flags and edge channels.
 flooring(p,g.buffer(-.176).difference(g.buffer(-.329)),.196,0x706d66,STONE)
 if num==223:
  # A pair of shallow, dark reflecting pools flanking the clear centre aisle.
  k2.garden(p,x,y,z)
  for i in (-1,1):
   a,b=x+i*2.465,y+.53
   pool=box(a-1.17,b-3.595,a+1.17,b+3.306)
   flooring(p,pool,.224,0x53696b,WATER)
   flooring(p,pool.buffer(.125,join_style='mitre')-pool,.269,0x6c6a5d,STONE)
   flooring(p,pool.buffer(.163,join_style='mitre')-pool.buffer(.128,join_style='mitre'),.244,0xffde94,LED,bulb(TEA,1.166))
   p.luminaire(a,b,grade(a,b)+.26,3.224,.163,0)
 elif num==241:
  a=x+w*.206;b=y-.72
  pool=Point(a,b).buffer(1.706,quad_segs=8)
  flooring(p,pool,.21,0x295752,WATER)
  flooring(p,pool.buffer(.147)-pool,.276,0x534f47,STONE)
  tea_table(p,x-w*.241,y+1.713,grade(x-w*.241,y+1.713)+.19,pi*.5)
 elif num in OPEN and min(w,h)>5.9:
  for j in ((-1,1)if w>9.6 and h>9 else (1,)):
   a=x+w*.286*j;b=y+h*.214*j
   if num in (210,218,221,226,235,237,243,244,248,251,260):
    tea_table(p,a,b,grade(a,b)+.191,pi*.5,num)
   else:bench(p,a,b,grade(a,b)+.193,pi*.5)
  a,b=x-w*.345,y+h*.368
  if num==245:a=x+w*.344
  pot(p,a,b,grade(a,b)+.191,.361)
 elif num%2==0:
  a,b=x+w*.232,y-h*.2
  pot(p,a,b,grade(a,b)+.191,.334)
 if min(w,h)>8.2 and num not in (223,241,245)and (seed%3):
  a,b=x-w*.264,y+h*.193
  p.plants.append([*np.round(en(a,b),3),round(grade(a,b)+BASE+.189,3),6.6+seed%4*.714,2.1+.127*(seed%4),num%2,(num*29+seed)%148])


def build_one(doc,num,report):
 oid=specific(num)
 g=B[oid]
 db=STOCK[oid];assert not db['protected'],('Explicit record',oid)
 p=Site();p.plants=[]
 anchor=center(g);seed=91*num+383
 yards=YARDS.get(num,[])
 voids=sh.union_all([court(q)for q in yards])
 assert g.covers(voids)or voids.is_empty
 level=2 if num in UPPER else 1
 ground=elevations(g)
 height=max(grade(*anchor)+3.746+.061*(num%6),max(ground)+3.317)+2.846*(level-1)
 color=TEXTURES[num%len(TEXTURES)]
 if num in (212,229,239,242,254,259,261):color=0xd9d2c1
 material=BRICK if color!=0xd9d2c1 else STONE
 edges=[Face(p,a,b) for a,b in outlines(g)]
 doors=entrances(p,num,edges,yards)
 openings={};tunnels=[]
 for i,(f,cut,u,q,road)in doors.items():
  floor=f.foot()+.189
  h=min(height-floor-.397,2.873 if num==223 else 2.691 if num%3 else 2.578)
  if h<2.322:continue
  door=(cut&g)-voids
  if door.area<1.:continue
  tunnels.append(door)
  openings[i]=(f,cut,u,q,road,floor,h)
  PORTS.append(dict(oid=oid,road=road,centre=np.round(f.xy(),3).tolist(),width=round(f.w,3),headroom=round(h,3),
    entry=np.round(f.xy(0,1.845),3).tolist(),inside=[q[0],q[1]]))
 p.section('外墙与敞厅')
 # Subtract the original overhanging cutters. Cutting with the clipped
 # intersections a second time leaves micrometre slivers on the thresholds.
 cutters=[item[1]for item in openings.values()]
 if num==245:
  # Facing the re-entrant corner is a second, oblique entrance. The first
  # segment runs at right angles to the brick arch, then turns into the court.
  centre=(-50.233,-7.6115);end=(-38.87,-18.804);entry=(-51.766,-6.089)
  way=LineString([entry,centre,end]).buffer(1.146,cap_style='flat')
  passage=(way&g)-voids
  cutters.append(way)
  z=max(elevations(passage))+.191
  p.extrude(passage,z+2.697,height,color,m=material)
  PORTS.append(dict(oid=oid,road=BROAD,centre=centre,width=2.292,headroom=2.697,
     entry=entry,inside=end,approach=[-54.697,lane(BROAD,-54.697)]))
 shell=g-voids;allcuts=sh.union_all(cutters)
 if num==223:
  assert g.covers(k2.REAR)
  allcuts=allcuts|k2.REAR
 holes=allcuts&shell
 p.extrude(shell-allcuts,min(ground)-.296,height,color,m=material)
 for door,info in zip(tunnels,openings.values()):
  p.extrude(door,info[-2]+info[-1],height,color,m=material)
  f,cut,u,q,road,floor,h=info
  # Glazed room fronts and recessed lantern light within the passage.
  length_=abs(f.y-q[1])-.5*q[3]
  for sign in (-1,1):
   # The cutter is parallel to the court axis even when the brick wall
   # is skew. Attach the lattice to that actual edge to avoid clipping.
   edge=cut.exterior.coords[0 if sign<0 else 1][0]
   left=(edge,f.xy(sign*f.w*.5,-.093)[1])
   right=(edge,f.y+np.sign(q[1]-f.y)*(length_-.079))
   if sign>0:left,right=right,left
   side=Face(p,left,right)
   if side.w<.15:continue
   side.panel(0,.012,floor+h*.498,side.w,h-.023,0x746357,BRICK)
   if side.w>2.36:
    if num==223:
     for j in (-1,1):
      part=side.span(side.w*.214*j,side.w*.39)
      display(part,floor+.124,h-.443,num,2,CHESTNUT,True)
    else:timber_window(side.span(0,side.w*.835),floor+.793,min(1.51,h-.95),num,WALNUT,True,.27)
   side.band(floor+h-.163,.064,.108,0x735945,.087)
  for off in np.linspace(-length_+.161,-.321,4):
   f.box(0,off,floor+h-.094,f.w,.168,.189,0x482e20)
   f.box(0,off,floor+h-.196,f.w*.578,.041,.027,0xfee0bb,LED,bulb(TEA,.829))
 # Grade-aligned paving in open courts and thresholds only.
 if yards:
  p.section('天井、排水与厢房')
  flooring(p,voids.union(holes).buffer(.018),.187,0xbdb5a6,WALK)
  for i,q in enumerate(yards):court_layout(p,num,q,height,level==2,num+i)
 p.section('屋脊与青瓦')
 if num==223:
  # Retain a lower front hall and a two-storey rear exhibition wing.
  low=box(-900,-900,900,23.79);high=g-low
  roofline(p,g&low,yards,height,seed,color)
  p.extrude(high-k2.HALL,height-.041,height+2.786,0x817d70,m=BRICK)
  p.extrude(k2.HALL,k2.HALL_CEILING,height+2.786,0xb0a38c,m=STONE)
  ridge(p,high,height+2.787,.344,color,0)
  f=Face(p,(-24.694,23.78),(-9.231,23.78))
  bay_run(f,height+2.786,num,3,True,False,True)
  for a,b in ((-24.694,-18.871),(-14.911,-9.231)):
   bay_run(Face(p,(a,23.78),(b,23.78)),height,num,3,False,False,False)
  k2.gallery(p)
 else:roofline(p,g,yards,height,seed,color)
 p.section('沿街檐廊、过街门房与木格窗')
 frontage_records=[]
 for i,f in enumerate(edges):
  o=frontage(f)
  if not o:continue
  if num==245 and -11.34<f.y<-10.12:continue
  # Limit street detailing to walls overlooking the open lane.
  line=LineString([f.xy(0,.213),(f.x,lane(o,f.x))])
  if line.intersection(g).length>.95:continue
  wall_front(f,height,num,i,level==2,openings.get(i),o)
  frontage_records.append([o,round(f.w,2)])
  if i in openings:openings[i]=None
 # An infrequent jog can conceal its own approach but must not close the passage.
 for i,v in openings.items():
  if v:wall_front(edges[i],height,num,i,level==2,v,v[4])
 # Exposed returns next to side alleys are part of the pedestrian route.
 for index,f in enumerate(edges):
  if abs(f.co)>.38 or f.w<5.:continue
  if num not in (223,248,264,265) and min(W[o].distance(Point(f.x,f.y))for o in LINKS)>5.34:continue
  step=2.846 if level==2 else 0.
  if num==223 and f.si<0 or num==248 and f.si<0:continue
  if f.w>6.:
   top=height-step
   f.band(top-.461,.214,.191,CHESTNUT,.137)
   f.band(top-.257,.19,.096,0x80705c,.19)
   for j in range(max(1,int(f.w/4.5))):
    q=f.span(f.w*((j+.5)/max(1,int(f.w/4.5))-.5),2.31,-.037 if num==248 and f.x>-3 else 0.)
    timber_window(q,q.foot()+1.384,1.42,num%4,WALNUT,False,.132)
    if level==2:timber_window(q,height-2.29,1.64,(num+1)%4,PINE,True,.094)
 lane_id=frontage_records[0][0]if frontage_records else BROAD if anchor[1]>-29 else NARROW if anchor[1]>-90 else WELL
 description='沿用地图外框。原高度缺楼层标注，依据街区资料推估一至两层。天井、檐口、门窗、室内和灯饰均为形态推演。'
 links=['https://www.openstreetmap.org/way/'+oid[1:],MEDIA,PLAN]
 if num==223:
  description='宽巷子二号院。地图门店点和设计方说明支持玻璃橱窗、前低后高、中轴镜水、竹景、水帘、五米展厅、坐阶和北端茶咖区。具体分隔、展品和楼梯均为推演。'
  links+=[HONOR,'https://www.honor.com/cn/retail/store015/']
 if num==241:
  description='参考三只耳地图点和报道所述的院落、青砖、鱼池与门头。用地图外轮廓推估内部配置，现状未经现场确认。'
  links+=['https://www.openstreetmap.org/node/3579524742']
 if num==245:
  description='参考恺庐青砖斜门和宽巷子 11 号的报道。斜门位置依门牌顺序和地图轮廓转折推算，建筑归属与尺寸仍待核对。'
  links+=[KAILU]
 title=TITLES.get(num,LABELS[lane_id]+' · '+('二层木廊院'if level==2 else '青瓦院落'if yards else '沿街厢房'))
 floors=2 if num==223 else level
 pts=p.finish(doc,title,anchor,source='photo',floors=floors,oid=oid,replaces=[oid],area=round(g.area,2),use=db['kind'],
    links=links,planting=p.plants,detailText=description,estimated=True,previous_m=round(db['height_m'],2))
 report[oid]=dict(original_h=db['height_m'],maximum_m=doc.j['nodes'][-1]['extras']['extent'],floors=floors,area_m2=round(g.area,2),
   courts=len(yards),court_area_m2=round(voids.area,2),portals=len(cutters),fronts=frontage_records,triangles=pts)
 return pts

def canopy(doc,oid,report):
 # These two low confidence fragments obstruct mapped circulation. Keep
 # each original trace overhead as an open work shelter, not a solid room.
 g=B[oid];db=STOCK[oid];assert not db['protected']
 p=Site();mid=center(g)
 high=max(elevations(g))+3.286
 p.section('沿街开敞木廊')
 p.extrude(g,high-.169,high,0x624231,m=WOOD)
 p.extrude(g.buffer(.148,join_style='mitre'),high,high+.214,TILE,m=CERAMIC)
 p.extrude(g.buffer(-.25,join_style='mitre'),high+.214,high+.332,RIM,m=CERAMIC)
 posts=[(-169.981,-96.358),(-169.904,-102.047),(-163.324,-98.124),(-164.793,-103.427)] if oid=='c4194944' else [(-217.84,-64.091),(-214.509,-63.474)]
 for x,y in posts:
  low=grade(x,y)+.097
  assert g.covers(Point(x,y))
  p.block(x,y,(low+high)/2,.19,.19,high-low,CHESTNUT,m=WOOD)
  p.block(x,y,low+.196,.29,.29,.42,0x787668,m=STONE)
  p.block(x,y,high-.238,.318,.303,.159,PINE,m=WOOD)
  p.block(x,y,high-.367,.238,.229,.107,WALNUT,m=WOOD)
 for a,b in outlines(g):
  f=Face(p,a,b)
  if f.w<1.48:continue
  f.band(high-.27,.174,.189,PINE,.069)
  for u in np.arange(-f.w/2+.266,f.w/2-.22,.378):
   f.box(u,.028,high-.094,.082,.227,.086,0x976c46)
  if f.w>3.669:
   lantern(p,*f.xy(0,-.14),high-.746,.169,1.,2,.165)
 pts=p.finish(doc,'宽窄巷子 · 巷边木廊',mid,source='photo',floors=1,oid=oid,replaces=[oid],area=round(g.area,2),
    links=['https://zenodo.org/records/18595960',LINKS_OSM[1],'https://www.openstreetmap.org/way/355848638'],use=db['kind'],
    detailText='遥感小轮廓和通行空间重叠。保留原平面轮廓作为敞廊顶，木柱、净高和开敞方式均为推演，待实地核对。',
    estimated=True,previous_m=round(db['height_m'],2))
 report[oid]=dict(original_h=db['height_m'],maximum_m=doc.j['nodes'][-1]['extras']['extent'],floors=1,area_m2=round(g.area,2),
   courts=0,court_area_m2=0,portals=0,fronts=[],triangles=pts)

def houses(doc):
 PORTS.clear()
 report={}
 for num in ACTIVE:build_one(doc,num,report)
 for oid in ('c4194944','c1603139'):canopy(doc,oid,report)
 print('Courtyards',len(report),'wells',sum(r['courts']for r in report.values()),'openings',len(PORTS),
       'triangles',sum(r['triangles']for r in report.values()),'MB',round(len(doc.bin)*1e-6,2),flush=True)
 return report
if __name__=='__main__':
 doc=GLB();book=houses(doc)
 print('estimates',np.percentile([a['maximum_m']for a in book.values()],[0,20,50,90,100]))
 print('ports',[(v['oid'][-3:],v['road'][-3:])for v in PORTS])
