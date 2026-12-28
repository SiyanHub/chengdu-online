"""Pidu garden homes and perimeter apartment buildings.

Reuse the city window and grille shaders. Include the main balcony decks,
parapets, porch roofs, pilasters, gutters and ridges in the actual mesh.
"""
from resblock_fstone import *

def balcony_f(f,u,z,w,detail=False,arch_top=False):
 p=f.p
 edge=w*.5-.132
 film(f,u,.114,z+1.342,w-.636,2.297,p.rng.choice(GLAZES),19,lamps(p.rng))
 f.strip(u,1.198,z+.012,w+.047,1.221,.193,SILL,STONE)
 f.panel(u,1.213,z-.023,w-.113,.073,0x936447,STONE)
 film(f,u,1.102,z+.611,w-.318,1.057,RAIL,20)
 f.panel(u,1.128,z+1.147,w-.204,.082,0x4c3f31,METAL)
 if detail:
  f.strip(u,1.162,z+1.154,w-.232,.106,.084,RAIL,METAL)
  for sign in (-1.,1.):
   x=u+sign*(edge-.017)
   f.panel(x,1.137,z+.628,.084,1.036,RAIL,METAL)
   side=Face(p,f.xy(x,.296),f.xy(x,1.112))
   film(side,0,0,z+.61,.811,1.019,RAIL,20)
   side.strip(0,.046,z+1.137,.917,.086,.069,RAIL,METAL)
  if p.rng.random()<.29:
   c=u+(.371*w-.63)*(1 if p.rng.random()<.5 else -1)
   f.box(c,.931,z+1.024,.842,.263,.362,CLAY,CERAMIC)
   f.box(c,.937,z+1.207,.886,.308,.079,0xc98458,CERAMIC)
   film(f,c,1.107,z+1.396,.889,.427,0x577746,23)
   f.panel(c,1.092,z+1.255,.852,.047,LEAF,FOLIAGE)
 if arch_top:
  rx=.5*w-.153
  arch(f,u,1.187,z+1.869,rx,.638,.156,.211,9)
  f.strip(u,1.241,z+2.702,w+.226,1.254,.202,DUNE,STONE)
def casement(f,u,z,w,pitch,detail=False,project=False,shutters=False):
 p=f.p;w0=min(w*(.779 if project else .667),3.167 if project else 2.479)
 h0=1.884 if project else 1.738
 c=.483 if project else .101
 lo=z+(.616 if project else .668)
 if project:
  f.post(u,c,lo+h0*.5,w0+.209,c+.017,h0+.148,0x715c49,STONE)
  f.strip(u,c+.125,lo-.118,w0+.331,c+.14,.177,SILL,STONE)
 elif detail:
  f.post(u,c+.041,lo+h0*.5,w0+.164,c+.07,h0+.151,BRONZE,WOOD)
  f.strip(u,c+.195,lo-.133,w0+.424,c+.217,.173,SILL,STONE)
 else:
  f.panel(u,c-.047,lo+h0*.5,w0+.124,h0+.151,BRONZE,WOOD)
  f.panel(u,c+.061,lo-.121,w0+.326,.143,SILL,STONE)
 film(f,u,c+(.071 if detail else .026),lo+h0*.5,w0,h0,p.rng.choice(GLAZES),19 if project else 18,lamps(p.rng))
 if detail:
  f.strip(u,c+.117,lo+h0+.119,w0+.287,c+.137,.122,DUNE,STONE)
  if shutters:
   sw=min(.291,(w-w0-.326)*.5)
   if sw>.12:
    for s in (-1.,1.):
     x=u+s*(.5*w0+.113+sw/2)
     f.panel(x,.142,lo+h0*.5,sw,h0,CANAL,WOOD)
     for k in (0,1,2):
      f.panel(x,.168,lo+(.07+.43*k)*h0,sw,.052,0x446a5b,WOOD)
def base_relief(f):
 p=f.p
 f.band(.594,.201,.112,0x997051,.207,STONE)
 for sign in (-1.,1.):
  x=sign*(f.w/2-.284)
  f.post(x,.227,2.761,.562,.251,5.921,STONEWALL,STONE)
  for i in range(13):
   w=.55 if i%2 else .788
   f.panel(sign*(f.w/2-w*.5),.253,.338+i*.419,w,.391,(0xc5a580,0xad8869,0xa38366)[(i+p.no)%3],STONE)
  f.post(x,.174,(p.eave+5.579)*.5,.347,.187,p.eave-5.583,DUNE,STONE)
  f.post(x-sign*.289,.234,(p.eave+5.684)*.5,.095,.128,p.eave-5.784,0x734d3e,METAL)
 f.band(p.pitch*2-.046,.323,.226,0xe2c8a4,.34,STONE)
 f.band(p.pitch*2-.198,.269,.079,0x855742,.291,STONE)
 f.band(p.eave-.351,.449,.239,SILL,.481,STONE)
 f.band(p.eave-.567,.293,.112,0xc9946c,.326,STONE)
def low_wall(f,i,gate):
 p=f.p;w=f.w
 ground_storey(f,gate)
 if w<3.2:return
 base_relief(f)
 n=max(1,round((w-1.006)/4.061))
 if n>=6 and not n%2:n+=1
 span=(w-1.059)/n
 for k in range(n):
  u=(k+.5-.5*n)*span
  deck=(n>4 and (k==1 or k==n-2 or n>10 and k==n//2))or(n==3 and k==1 and gate is None)
  over=gate is not None and abs(u-gate)<span*.5+2.47
  if n>=5 and k==n//2 and (gate is not None or i%2==p.no%2):
   stair_tower(f,u,span,over)
   continue
  project=not deck and n>4 and k%5==2
  feature=deck or project or (i+p.no+k*5)%9<2
  if feature:
   tone=(0xc3805d if deck else p.relief)
   f.panel(u,.023,.5*(p.eave+2*p.pitch),span,p.eave-2*p.pitch,tone,STUCCO)
  if deck:
   start=p.pitch*(2 if over else 1)
   for s in (-1.,1.):
    x=u+s*(span*.5-.077)
    f.post(x,1.174,(p.eave+start-.443)*.5,.196,1.197,p.eave-start-.443,p.relief,STUCCO)
    f.panel(x,1.193,(p.eave+start-.443)*.5,.068,p.eave-start-.443,DUNE,STONE)
   if n>=5 and k in (1,n-2):stone_wing(f,u,span,start)
   else:f.strip(u,1.341,p.eave-.167,span+.472,1.356,.187,REDTILE,CERAMIC)
  for r in range(1,p.levels):
   if over and r==1:continue
   h=p.lobby+(r-1)*p.pitch
   if deck:balcony_f(f,u,h,span,r<4, r==p.levels-1 or r==2)
   else:casement(f,u,h,span,p.pitch,r<3 or r==7,project,not feature and k%3==0)
   if feature and r in(3,6)and not deck:
    f.strip(u,.23,h-.021,span,.24,.183,SILL,STONE)
 if gate is not None:
  f.panel(gate,.091,p.lobby+1.947,1.302,.549,BRONZE,WOOD)
  for k in range(4):
   f.panel(gate,.13,p.lobby+1.759+k*.123,1.269,.046,DUNE,WOOD)
def low_roof(p):
 g=p.domain
 end=p.maximum
 p.extrude(g,p.eave-.113,p.eave-.058,0x86664d,m=CERAMIC)
 if p.no==3:
  # Long wing meets a chamfered return. Keep a flat patch over the
  # diagonal and run a short parapet around the transition.
  edge=g.difference(g.buffer(-.178,join_style='mitre'))
  p.extrude(edge,p.eave-.076,p.eave+.143,SILL,m=STONE)
  a=Face(p,*list(outlines(g))[1])
  clay_roof(a.span(0,a.w,-6.813),a.w+.783,14.551,p.eave,end)
  b=Face(p,*list(outlines(g))[3])
  clay_roof(b.span(0,b.w,-5.377),b.w+.639,11.459,p.eave+.117,end-.032)
  return
 rect=g.minimum_rotated_rectangle
 (a,b)=max(outlines(rect),key=lambda ab:length(*ab))
 w=max(length(*ab)for ab in outlines(rect))
 d=min(length(*ab)for ab in outlines(rect))
 angle=math.atan2(b[1]-a[1],b[0]-a[0])
 f=Face.axis(p,*rect.centroid.coords[0],w,angle)
 if p.no%3 or w>38:rooftop(f,w,d)
 else:clay_roof(f,w+.876,d+.878,p.eave,end)
 # Vented chimney stacks on the outer part of the slope.
 for sign in (-1.,1.):
  for u in ([-.353*w,.353*w]if w>38 else [.335*w*sign]):
   v=sign*d*.29
   f.box(u,v,end-.911,1.064,.783,1.771,p.relief,STUCCO)
   f.box(u,v,end-.221,1.208,.884,.132,DUNE,STONE)
   f.box(u,v,end-.071,1.242,.926,.141,REDTILE,CERAMIC)
   for s in (-1,1):
    for i in range(3):
     f.panel(u+(i-1)*.27,v+s*.415,end-.411,.178,.228,BRONZE,METAL)
def high_wall(f,i,gate):
 p=f.p;w=f.w
 ground_storey(f,gate)
 if w<2.:return
 n=max(1,round((w-.746)/3.97));span=(w-.746)/n
 outset=(p.no in (20,23)and i in(2,6,10,16,20,24))or(p.no==22 and i in(5,9,13,19,23,27))or(
  p.no==21 and i in(2,6,12,16))or(p.no==24 and i in(0,1,4,8))
 high,first=p.eave,p.lobby;mid=(first+high)*.5
 f.band(first-.067,.443,.279,SILL,.451,STONE)
 f.band(high-.203,.399,.311,DUNE,.423,STONE)
 f.panel(0,.464,high-.262,w,.077,SILL,LED,bulb(TEA,.302))
 for k in range(n):
  u=(k+.5-n/2)*span
  deck=outset and n>2 and (k==(1 if i%4==0 else n-2)or n>6 and k==n-2)
  wide=outset and not deck and k%4==0
  accent=deck or (not outset and k==0 and i%2==0)
  over=gate is not None and abs(u-gate)<span*.5+2.46
  if accent:f.panel(u,.019,mid,span,high-first,p.relief,STUCCO)
  if deck:
   start=first+(p.pitch if over else 0)
   for sign in (-1.,1.):
    x=u+sign*(span*.5-.075)
    f.post(x,1.181,(high+start)*.5,.204,1.213,high-start,p.relief,STUCCO)
   f.strip(u,1.331,high-.067,span+.12,1.339,.191,DUNE,STONE)
  for floor in range(p.levels-1):
   if over and floor==0:continue
   z=first+floor*p.pitch
   if deck:
    balcony_f(f,u,z,span,floor<3,floor==p.levels-2)
   elif wide or floor<2:
    casement(f,u,z,span,p.pitch,floor<2,wide)
   else:
    # No hidden full boxes behind thousands of upper windows.
    size=min(2.477,span*(.663 if outset else .586))
    f.panel(u,.065,z+1.561,size+.167,1.944,0x846b5b,STONE)
    film(f,u,.116,z+1.573,size,1.796,p.rng.choice(GLAZES),18,lamps(p.rng))
    f.panel(u,.147,z+.511,size+.278,.112,DUNE,STONE)
    if not outset and k==0 and i%3==0 and floor%3!=1:
     ux=u+span*.162
     f.post(ux,.313,z+.214,.797,.331,.536,0xc4b5a0,METAL)
     film(f,ux,.337,z+.218,.793,.511,0xbfbab1,16)
     f.strip(ux,.371,z-.102,.913,.398,.077,DUNE,STONE)
 for s in (-1.,1.):
  x=s*(w*.5-.193)
  f.post(x,.257,mid,.429,.269,high-first,SILL,STONE)
  if outset:
   f.panel(x,.304,high-6.416,.086,12.107,DUNE,LED,bulb(WARM,.418))
   f.post(x+s*.077,.342,high-1.138,.227,.173,3.54,0xd4b18a,STONE)
 for k in (1,4,p.levels-5,p.levels-2):
  z=first+k*p.pitch
  f.band(z-.046,.281,.224,SILL,.295,STONE)
  f.band(z-.193,.223,.102,0xb08062,.246,STONE)
 if i=={20:4,21:4,22:7,23:4,24:7}[p.no]:
  f.post(0,.331,high-9.771,2.397,.342,3.216,0xb27b58,STONE)
  f.print(str(p.no),0,.357,high-9.771,1.582,1.567,SILL,BLANK,670,0,'sans',.042)
def high_roof(p):
 g=p.domain;h=p.eave
 terrace(p,g,h,0xb8b3a5,False)
 edge=g.difference(g.buffer(-.243,join_style='mitre'))
 p.extrude(edge,h+.036,h+.985,SILL,m=STONE)
 p.extrude(edge.buffer(.054,join_style='mitre'),h+.985,h+1.118,0x9f7055,m=STONE)
 # Centred on the broadest portions of the plate. Each roof stack must fit
 # the recesses and maintain an allowance for the parapet.
 ids=({20:[2,6,10],21:[2,6],22:[5,9,13],23:[2,6,10],24:[0,1]})[p.no]
 for i in ids:
  f=Face(p,*list(outlines(g))[i])
  if p.no==24:
   f=f.span(-13.41 if i==0 else 13.87,8.64)
   off=6.9
  else:off=12.91
  cap=f.span(0,9.927,-off)
  region=bounds_f(cap,-4.779,4.779,-2.711,2.711)
  assert HOMES[p.no].buffer(-.511).covers(region),(p.no,i)
  cap.box(0,0,h+1.056,8.683,4.518,2.136,p.relief,STUCCO)
  for sign in (-1.,1.):
   cap.panel(0,2.301*sign,h+1.379,6.997,1.316,BRONZE,METAL)
   for k in range(5):
    cap.panel(0,2.358*sign,h+.876+.188*k,6.881,.083,DUNE,METAL)
  cap.box(0,0,h+1.998,9.003,4.921,.197,SILL,STONE)
  clay_roof(cap,9.515,5.346,h+2.277,p.maximum,False)
  sub=f.span(0,3.561,-off+4.826)
  check=bounds_f(sub,-1.926,1.926,-1.274,1.274)
  if HOMES[p.no].buffer(-.374).covers(check):vents(p,sub.x,sub.y,h+.039,3.438,1.989,.976,sub.angle)
def walls(p):
 p.section('原始轮廓 · 估算层高')
 g=p.domain
 p.extrude(g,-1.252,p.lobby-.027,STONEWALL,m=STONE)
 p.extrude(g,p.lobby-.063,p.eave-.068,p.shade,m=STUCCO)
 p.section('花园洋房 · 拱廊及露台推演' if p.low else '高层公寓 · 窗台及阳台推演')
 for i,(a,b) in enumerate(outlines(g)):
  f=Face(p,a,b);gate=None
  if i==FRONTS_F[p.no]:
   gate,p.path=doorway(f)
   p.porch=f.span(gate,5.7)
  (low_wall if p.low else high_wall)(f,i,gate)
 p.section('坡瓦屋面及通风构件推演' if p.low else '女儿墙及机房推演')
 (low_roof if p.low else high_roof)(p)
 assert max(v[2] for v in p.v)<=p.maximum+.001,p.no
if __name__=='__main__':
 for j in NUMBER_F:
  p=GardenHome(j)
  walls(p)
  print(j,len(p.f),round(p.path.length,1))
