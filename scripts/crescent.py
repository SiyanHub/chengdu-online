"""Curved commercial frontage and segmented roofs of Chengdu 339.
The curved curtain grid follows a series of surveyed OSM chords. Upper
grades and the media elevations are reconstructed from public references.
The original screen design is illustrative. No adverts are reproduced."""
from television import *
from math import exp
FINS=36
PLUM=0x6C6375
BLUEBLACK=0x283241
CINEMA=0x5E5661
CONTOUR=0xBBC1BD
HEIGHTS=(15.,36.)
def flood(s):
 return s.rng.choice((bulb(AZUR,2.65),bulb((.084,.725,1.),2.14),bulb((.236,.878,1.),1.736),bulb(IRIS,1.843)))
def gridface(p,a,b,low,roof,pitch,rng,spacing=1.44,c=PLUM,led=.195,heavy=0,edge=.052,base=0,onlylight=False,scale=1.):
 # Array of inset vision panels under a linear raking head with alternate panels
 # propped slightly open. Light bars follow individual jambs. Each pane has true
 # orientation and a separate grading coefficient in the GLB.
 s=Side(p,a,b,rng)
 L=s.L;W=L/max(1,round(L/spacing));n=round(L/W)
 def H(x):return roof(*s.pt(x,0)[:2])
 def pt(x,r,z):
  X,Y,Z=s.pt(x,r,z)
  if onlylight:return (X,Y,Z)
  return X,Y+min(1.,max(0.,(-Y-153)*.075))*max(0.,(36.-z)*.134),z
 a0=H(0);b0=H(L)
 if min(a0,b0)-low<.612:return
 # Visible edges of façade cap and shadow slots at each level
 for i in range(n):
  u=i*W;v=(i+1)*W
  def line(x,t,z,w,d,h,col,lum,mat=METAL):
   p.q(pt(x-.5*w,t,z),pt(x+.5*w,t,z),pt(x+.5*w,t,z+h),pt(x-.5*w,t,z+h),col,lum,mat)
  A=H(u);B=H(v)
  if min(A,B)<low+.16:continue
  diff=rng.uniform(.887,1.078)
  shift=0
  if not onlylight:shift=rng.choice((0.,0.,.717,.817,.611))
  if led>.01:
   mix=rng.random()
   light=flood(s) if mix<led else bulb(PALETTE[5],.113)
  else:light=bulb(BLUE,.048)
  j=0;z=low
  while z<max(A,B)-.04:
   nextz=low+(j+1)*pitch+shift
   h1=min(A,nextz);h2=min(B,nextz);x1=min(z,A);x2=min(z,B)
   if h1-x1<=.013 and h2-x2<=.013:break
   glass=scaled(c,diff*rng.uniform(.913,1.074))
   lit=bulb(rng.choice(PALETTE[:5]),rng.uniform(.14,.425)) if rng.random()<.144 else bulb((.209,.377,.634),rng.uniform(.051,.114))
   if (i+2*j)%12==6:lit=bulb(lit,.177)
   if not onlylight:lit=bulb(lit,.39)
   # Trim trapezoids where a pane hits the sloping roofline
   if h1-x1<.008:
    if B>A:
     cut=u+W*max(0,min(1,(z-A)/(B-A)))
     p.tri(pt(cut,.016,x2),pt(v,.016,x2),pt(v,.016,h2),glass,lit,FINS)
   elif h2-x2<.008:
    if A>B:
     cut=u+W*max(0,min(1,(z-A)/(B-A)))
     p.tri(pt(u,.016,x1),pt(cut,.016,x1),pt(u,.016,h1),glass,lit,FINS)
   else:
    p.q(pt(u,.016,x1),pt(v,.016,x2),pt(v,.016,h2),pt(u,.016,h1),glass,lit,FINS)
   if min(h1,h2)-z>1.2:
    for h,th in ((.064,.063),(.717,.041)):
     p.q(pt(u,.052,z+h),pt(v,.052,z+h),pt(v,.052,z+h+th),pt(u,.052,z+h+th),0x9B9B9F,bulb(AZUR,.046),METAL)
    if rng.random()<.129:
     p.q(pt(u+.055,.154,z+.082),pt(v-.057,.154,z+.082),pt(v-.057,.065,z+.697),pt(u+.055,.065,z+.697),0x394553,bulb(WHITE,.04),FINS)
     p.q(pt(u+.055,.039,z+.082),pt(v-.057,.039,z+.082),pt(v-.057,.156,z+.082),pt(u+.055,.156,z+.082),NOIR,BLANK,0)
   if h1-x1>.489:
    glow=flood(s) if rng.random()<led else light
    if led and rng.random()<.617:
     line(u,.119,x1+.082,.144*scale,.04,h1-x1-.24,0xA3ACAF,glow)
   z=nextz;j+=1
  p.beam(pt(u,.072,low),pt(u,.072,A),edge,.107,0x9B9CA2,bulb(AZUR,.041),METAL)
  if heavy and i%heavy==0:
   p.beam(pt(u,.111,low),pt(u,.111,A),edge*1.452,.157,0xC0C5C4,bulb(AZUR,.172),METAL)
  p.beam(pt(u,.095,A-.039),pt(v,.095,B-.039),.13,.147,NICKEL,bulb(AZUR,.258),METAL)
 p.beam(pt(L,.044,low),pt(L,.044,b0),.083,.122,NICKEL,bulb(AZUR,.122),METAL)
def cap(p,g,H,low,shift=lambda x,y,z:(x,y,z),topcolor=0x9B9D98,grid=7,curb=True):
 # Close the mesh along the original multipart projected outline, then lay
 # pitched roof pieces in short strips. Camera motion never changes this mesh.
 g=sh.orient_polygons(g)
 p.extrude(g,low,low,0xB4B5AF,bulb(WHITE,.128),METAL,fn=shift)
 for a,b in edge_loop(g):
  p.q(shift(*a,low),shift(*b,low),shift(*b,H(*b)-.074),shift(*a,H(*a)-.074),BLUEBLACK,BLANK,0)
  if curb:
   p.beam(shift(*a,H(*a)-.121),shift(*b,H(*b)-.121),.376,.273,0xCBC8C1,bulb(AZUR,.192),METAL)
 l,b,r,t=g.bounds
 for x in np.arange(l-1,r,grid):
  for y in np.arange(b-1,t,grid):
   clip=g&sh.box(x,y,x+grid,y+grid)
   if clip.area<.1:continue
   p.extrude(clip,0,0,topcolor,m=STONE,fn=lambda X,Y,_:shift(X,Y,H(X,Y)-.066))
def shiftmall(x,y,z):return x,y+min(1.,max(0.,(-y-153)*.075))*max(0.,(36.-z)*.134),z
def Hmall(x,y):
 return 36.-11.87*min(1.,max(0,(y+143.)/111.))**1.65
def rolling(p,g,rng):
 p.section('斜切弧顶 · 紫褐玻璃与发光竖梃')
 g=sh.segmentize(g.simplify(.126),5.3)
 cap(p,g,Hmall,15.018,shiftmall)
 for a,b in edge_loop(g):
  x,y=np.mean([a,b],axis=0)
  if y<-161.2 and abs(b[0]-a[0])>abs(b[1]-a[1]):continue
  gridface(p,a,b,15.012,Hmall,3.398,rng,spacing=1.472,c=0x756672,led=.39,heavy=5)
 # Overhang at the south end. Its base is set back 2.8 m relative to the lip.
 a,b=min(edge_loop(g.simplify(.339)),key=lambda pair:np.mean(pair,axis=0)[1])
 # Use the two actual extremities of the sign, excluding any intermediate points.
 v=sh.get_coordinates(g)
 a=tuple(v[np.argmin(v[:,1]+.22*v[:,0])]);b=tuple(v[np.argmin(v[:,1])])
 s=Side(p,a,b,rng)
 def pt(t,o,z):return shiftmall(*s.pt(t,o,z))
 p.q(pt(0,.167,15.),pt(s.L,.167,15.),pt(s.L,.167,36.),pt(0,.167,36.),0x25313B,BLANK,METAL)
 for t in [0,s.L]:
  p.beam(pt(t,.147,15.),pt(t,.147,35.97),.421,.463,0xC6BFAE,bulb(WHITE,.205),METAL)
  for h in np.arange(15.37,35.83,.659):
   p.beam(pt(t,.376,h),pt(t,.376,h+.293),.206,.074,0x474853,bulb(WHITE,.946),LED)
 for z in [15.124,35.892]:p.beam(pt(0,.213,z),pt(s.L,.213,z),.453,.334,0xB8B6AD,bulb(WHITE,.52),METAL)
 # Custom river-and-hills illustration for the billboard. No advertising.
 def fx(x,y,z):return pt(s.L*x, .308+.126*z,15.56+19.948*y)
 canvas=sh.box(0,0,1,1)
 def fill(g,i,color,c,q):
  p.extrude(g&canvas,i,i,color,bulb(c,q),LED,fn=fx)
 fill(canvas,0,0x183344,(.018,.213,.294),.57)
 fill(disk(.699,.623,.229,76),1,0xFFA465,(1.,.296,.074),1.43)
 for i,color in enumerate([0x337D87,0x17546E,0x0E3449]):
  k=(.52,.37,.268)[i]
  f=[(x,k+.056*sin(14*x+i)+.097*sin(x*8.36+i*.913)+.018*sin(41*x+i)) for x in np.linspace(-.04,1.04,75)]
  fill(sh.Polygon([*f,(1.04,0),(-.04,0)]),2+i,color,(.058,.426,.527),.69-.187*i)
 for j in range(6):
  f=[(x,.14+.016*j+.048*sin(7*x+j*.341)+.023*sin(11*x-1)) for x in np.linspace(0,1,42)]
  fill(sh.LineString(f).buffer(.0032),6,0xDCC595,(1.,.647,.326),.94)
 for tt,xx,y,w,h in [('成 都',.273,.693,.344,.226),('C H E N G D U',.274,.508,.331,.062)]:
  fill(affinity.translate(lettering(tt,w,h,.196,style='serif',weight=800,tol=.004),xx,y),8,0xFFE1AD,(1.,.847,.594),1.76)
 # Raised lettering is interpreted in regular script.
 for x,y,a in [(14.361,-139.6,88*pi/180),(-16.371,-145.2,-91*pi/180)]:
  letters(p,'成都 339',x,y,32.93,13.22,2.406,0xF5F1DE,bulb(WHITE,2.326),METAL,a,.263,spacing=.071)
def shoprow(p,a,b,top,rng,awning=True,depth=.453):
 s=Side(p,a,b,rng);l=s.L
 minZ=min(p.surface(*a),p.surface(*b))-.474
 n=max(1,round(l/1.616));w=l/n
 hues=[0x627881,0x3B5661,0x435767,0x4B626B]
 c=rng.choice(hues);m=rng.choice([NOIR,0x636967,0x554C44])
 for i in range(n):
  q=(i+.5)*w
  color=scaled(c,rng.uniform(.751,1.218))
  light=bulb(rng.choice(PALETTE),rng.uniform(.133,.536))
  z0=minZ
  s.front(q,.052,(z0+top)/2,w+.011,top-z0,color,light,GLASS)
  s.box(q,.073,top-1.141,w,.142,.111,m,bulb(AZUR,.057),METAL)
  s.box(i*w,.091,(z0+top)*.5,.089,.173,top-z0,m,bulb(WHITE,.114),METAL)
  if i%5 in [1,2]:
   s.box(q,.102,top-2.677,.513,.081,.067,0xC7B59B,bulb(WHITE,.571),METAL)
 if l>2.66:
  s.box(l*.5,.066,top+.413,l+.048,.341,.851,m,bulb(BLUE,.061),METAL)
  if awning:
   s.box(l*.5,depth*.5,top-.109,l+.082,depth+.219,.157,0x6E7779,bulb(WHITE,.147),METAL)
   s.box(l*.5,depth+.137,top-.143,l+.102,.082,.063,0xD5C4A6,bulb(WHITE,1.128),LED)
   for i in range(max(1,round(l/5.))):
    u=l*(i+.5)/max(1,round(l/5.))
    z=s.pt(u,.271+depth,top-.283)
    p.luminaire(*z,5.696,.434)
  if l>5.6:
   step=l/round(l/7.86)
   for i in range(round(l/step)):
    x=(i+.161)*step
    s.box(x,.274,top+.397,step*.124,.12,.381,0x97865E,bulb(rng.choice(PALETTE),1.527),LED)
    for j in range(4):s.box(x+(.135+.051*j)*step,.252,top+.414,.037*step,.085,.243,0xC4C1BC,bulb(WHITE,.875),LED)
def pleat(p,a,b,z0,z1,rng):
 s=Side(p,a,b,rng);l=s.L;n=max(1,round(l/2.398));step=l/n
 for i in range(n):
  q=step*i
  x0=q+.094;x1=q+step-.031;mid=(x0+x1)*.5
  s.front(q+.5*step,.038,(z0+z1)/2,step,z1-z0,0x20282D,BLANK,0)
  h=z1-rng.uniform(.026,.582)
  flip=(i%2==0)
  color=scaled(0xD6D8D7,rng.uniform(.84,1.075))
  for k in range(4):
   lo=z0+k*(h-z0)/4;hi=lo+(h-z0)/4
   def wide(t):return .393+.31*sin(9.672*t+q*.183)
   u=wide(k/4);v=wide((k+1)/4)
   if flip:u,v=.841-u,.842-v
   pts=[s.pt(x0,u+.161,lo),s.pt(x1,1.-u,lo),s.pt(x1,1.-v,hi),s.pt(x0,v+.161,hi)]
   p.q(*pts,color,bulb(BLUE,.036),METAL)
   p.q(pts[1],s.pt(x1,.021,lo),s.pt(x1,.021,hi),pts[2],0x36414A,bulb(BLUE,.045),METAL)
   p.q(s.pt(x0,.021,lo),pts[0],pts[3],s.pt(x0,.021,hi),0x728184,bulb(AZUR,.148),METAL)
   if k%2:p.beam(pts[0],pts[2],.043,.056,0x42505A,bulb(AZUR,.075),METAL)
   else:p.beam(pts[3],pts[1],.043,.048,0x374252,bulb(AZUR,.066),METAL)
   p.beam(pts[0],pts[1],.029,.045,0x48525D,bulb(AZUR,.09),METAL)
  p.beam(s.pt(x0,.082,z0),s.pt(x0,.082,h),.118,.114,0xA2A4A9,bulb(AZUR,.597),METAL)
  p.q(s.pt(x0,.018,h),pts[3],pts[2],s.pt(x1,.018,h),CONTOUR,bulb(WHITE,.073),METAL)
def undercroft(p,base,top,rng):
 p.section('临街店铺 · 玻璃廊道及折板')
 base=base.simplify(.242)
 p.extrude(base,-2.228,14.286,0xC1B9A3,bulb(WHITE,.086),MARBLE)
 p.extrude(base,14.286,14.91,0xA6A59D,bulb(WHITE,.059),STONE)
 g=base
 for a,b in edge_loop(g):
  x,y=np.mean([a,b],axis=0)
  if min(a[0],b[0])<-14 and max(a[0],b[0])>-39 and max(a[1],b[1])<-87 and abs(b[1]-a[1])>abs(b[0]-a[0]) and (x<-16):continue
  river=x<-46
  plaza=(x>0 and y>-77)or x>42
  s=Side(p,a,b,rng);l=s.L
  if l<1.4:continue
  h=4.089
  shoprow(p,a,b,h,rng,True,1.224 if river else .797)
  if plaza:
   pleat(p,a,b,h+.811,15.618,rng)
  elif y<-148 and x>-17 and x<31:
   # Tilted sandstone sheet below the cantilever.
   s.front(l*.5,.168,9.771,l,9.844,0xD0C5B1,bulb(WHITE,.159),MARBLE)
   p.tri(s.pt(l*.481,.228,4.88),s.pt(l,.228,4.88),s.pt(l,.228,14.48),0x798992,bulb(WHITE,.078),FINS)
   for j in range(12):
    u=l*(1-.041*j);z=14.21-j*.744
    s.box(u,.323,(4.837+z)*.5,.198,.202,z-4.831,0xD0D1CB,bulb(BLUE,.304),METAL)
   p.beam(s.pt(l*.466,.318,4.847),s.pt(l,.318,14.658),.396,.342,0xD8D1C3,bulb(WHITE,.466),MARBLE)
   letters(p,'成都 339',*s.pt(l*.394,.214,9.16),12.891,2.173,0x785444,bulb(WHITE,.984),METAL,s.angle,.286)
   s.box(l*.5,.216,13.79,l,.203,.132,0xDDCEBB,bulb(WHITE,.195),METAL)
  else:
   screen(p,a,b,h+.83,14.46,2,spacing=1.642,glass=0x55727F,slab=0xABA48E,metal=0x918E87,sill=.617,fin=.062,night=.221,edge=(.067,.086,.107),rib=8)
   d=max(1,round(l/8.661));step=l/d
   for j in range(d):
    s.box((j+.5)*step,.142,9.617,step*.989,.314,1.366,0xB6A997,bulb(WHITE,.133),MARBLE)
    s.box((j+.281)*step,.164,9.767,min(1.084,step*.089),.411,9.822,BLUEBLACK,bulb(AZUR,.048),METAL)
  if -151<y<-140 and river and l>12.3:
   letters(p,'339 电影城',*s.pt(l*.5,.484,14.983),10.813,.89,0xC1412F,bulb((1.,.077,.051),1.838),METAL,s.angle,.125)
  s.box(l/2,.13,14.862,l+.024,.636,.897,0xC1B49B,bulb(WHITE,.21),MARBLE)
  s.box(l/2,.429,14.543,l+.077,.086,.062,0xE8DCBE,bulb(WHITE,.967),LED)
 # Mechanical ventilation and glazed skylights on the podium.
 for x,y in [(-53.7,-75.),(-53.,-102.),(-55.,-62.),(27.,-125.),(22.,-66.),(41.,-107.),(37.,-93.),(30.,-82.)]:
  if not (base-top.buffer(.732)).contains(sh.box(x-4,y-7,x+4,y+7)):continue
  p.block(x,y,15.092,7.932,11.465,.474,0x8D908E)
  for u in [-1.932,1.932]:hvac(p,x+u,y,15.307,width=3.36,depth=7.428,h=2.01)
 for x,y in [(-55,-48),(-54.,-128),(30.,-113.),(40.4,-134.3)]:
  if not (base-top).contains(sh.box(x-6,y-10,x+6,y+10)):continue
  p.block(x,y,15.377,10.378,18.477,1.009,0x587480,bulb((.831,.737,.634),.149),GLASS)
  for j in range(8):p.block(x+(j-3.5)*1.47,y,15.901,.13,18.56,.139,CONTOUR,m=METAL)
def recenter(p,g):
 p.section('')
 x,y=g.centroid.coords[0];p.v=(np.array(p.v)-[x,y,0.])
 p.xy=p.geo(x,y)
def save(p,m,key,g,oid,name,height,floors,use,base,basis,remark,links,**options):
 rows=group(oid)
 assert len(rows)>0
 if base is None:base=sh.union_all([into(r[0],p)for r in rows if r[4]<.01])
 recenter(p,g)
 p.export(m,name,oid=oid,use=use,key=KEY,area=round(base.area,2),span=height,floors=floors,source='photo' if not floors else 'floors',basis=basis,
   detailText=remark,replaces=[r[1]for r in rows],links=['https://www.openstreetmap.org/way/'+oid[1:],*links],**options)
 if key:publish(m,key)
def mall():
 m=GLB();p=Place(*TV,ORIENT)
 base,upper=sorted([into(r[0],p)for r in group(MALL)],key=lambda q:-q.area)
 rng=random.Random(33599)
 undercroft(p,base,upper,rng);rolling(p,upper,rng)
 from roof339 import Adeck
 Adeck(p,base,upper,Hmall)
 save(p,m,'mall339',base,MALL,'成都339 · 购物中心',36.,0,'retail',base,'地图估值与街景比例','地图将裙楼与上部拆为两段估高。以 15 米裙楼和约 36 米的最高点拟合悬挑与斜屋面，较低一端、幕墙分格及灯饰为推定。屏幕图案为示意。',['https://www.cabep.com.cn/2200/11366/198863','https://www.txlsfgjds.cn/'])
if __name__=='__main__':mall()