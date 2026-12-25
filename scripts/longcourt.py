"""长城园 | archival photo interpretation, 12 residential blocks.
Source footprints remain distinct and searchable. Heights from OSM level counts;
unmapped finishes, entry positions, courtyards and roof plant are interpretative.
"""
from stock import stock
from arbor import *
from signs import letters
from conservation import revise
import re
def review():
 notes={}
 def separate(ids,reason):
  for code in ids:notes['c'+str(code)]=dict(key='0_0',omit='garden',reason=reason)
 separate([4192584,4192598,4192551],'小南街或文和路车行范围冲突。长城园楼幢旁的极小识别体块暂列待核。')
 separate([488115,4192459,4192483,4192684],'长城园 12 幢以外的自动识别轮廓与已知楼体贴合或压入楼间树带。根据 SinoLC-1、树冠及小区照片暂列待核，不排除附房。')
 revise(notes)
if __name__=='__main__':review()

from windowkit import *
ROT=-31.5*pi/180
def rowhouse(w,level,H,num,primary,doorbay,facade):
 p=w.p;r=w.rng;h=H/level
 def bow(x,b,style):
  pts=None
  for j in range(level):
   z=h*(j+1)-1.008
   pts=w.bow(x,z,b,h=1.989,d=1.056 if style else .913,fd=h,apron=0xC68F7A if style else 0xCC9581,openbal=(j in (2,4) and r.random()<.118))
  lid=sh.Polygon([w.pt(u,v)[:2] for u,v in pts])
  p.extrude(lid,-.027,.284,0x968477)
  p.extrude(lid,H-.018,H+.193,0xE6D6C6)
  p.extrude(lid,H+.193,H+.212,0xB3AEA1)
 if primary:
  # Paired bows with shorter squared bays at each stair stack.
  count=max(1,round(w.L/10.91))
  for i in range(count):
   width=w.L/count
   flip=(i%2==1)
   x=lambda v:width*(i+(1-v if flip else v))
   wide=width>9.
   for j in range(level):
    z=j*h
    w.boxwindow(x(.133),z+1.844,width*.181,1.842,.344,DOUBLE,j<2)
    if wide:
     w.boxwindow(x(.332),z+1.884,width*.13,1.515,.133,DOUBLE,j<2 and r.random()>.46)
     w.slab(x(.332),.577,z+.331,width*.176,.613,.151,0xC5B9AF)
     for c in (-1,1):
      if r.random()>.75 and c==1:continue
      w.ac(x(.332)+c*width*.041,z+.41,min(.861,width*.077),.074,.344,False)
     w.downpipe(x(.244),z+h,z)
   if wide:
    for a in [.568,.852]:bow(x(a),width*.277,i%2)
   else:bow(x(.645),width*.618,i%2)
 elif doorbay:
  groups=max(1,round(w.L/17.))
  for i in range(groups):
   wid=w.L/groups;origin=wid*(i+.5);d=wid>13.9
   w.slab(origin,.457,H*.496,2.201,.588,H+.309,0xC79E8B,m=FACE)
   w.downpipe(origin+1.232,H)
   for j in range(level):
    z=h*j
    if j:w.front(origin,.476,z+1.392,1.013,1.922,0x566E71,bulb(WHITE,r.uniform(.021,.306)),DOUBLE,True)
    for s in [-1,1]:
     offsets=(.19,.352) if d else (.313,)
     for o in offsets:
      w.boxwindow(origin+s*o*wid,z+1.825,min(1.938,.151*wid),1.668,.301 if o==offsets[-1] else .094,DOUBLE,j<2)
      if o>.3 and r.random()>.209:w.ac(origin+s*(o*wid-.158),z+.272,.823,.108)
   w.door(origin,w.p.surface(*w.pt(origin,1)[:2])+.138,f'{num}栋' if i==0 else None)
 elif w.L>7.1:
  # Plainer fire wall with high vent and narrow opening stack.
  w.downpipe(.71,H)
  for j in range(level):
   if j>0 and j%3!=0:w.front(w.L*.531,.022,j*h+2.104,.491,.391,0x6D7C7C,m=SECURE,film=True)
def highrise(w,level,H,num,primary,doorbay,facade):
 # The repeating stacks are inferred from the visible apartment blocks.
 # Keep alternating aprons, a pale gable and tall, unglazed stair risers.
 p=w.p;L=w.L;r=w.rng;h=H/level
 if L<3.414:return
 door=doorbay and L>10.7
 n=max(1,round(L/3.811))
 W=L/n;stone=0xD0A093
 for j in range(n):
  q=W*(j+.5);x=lambda t:q+(t-.5)*W;wider=W>3.2
  step=abs(j-(n-1)*.5)
  stair=(door and j==n//2) or (not primary and n>=6 and step<.21)
  outside=j in (0,n-1)
  balcony=not stair and wider and not outside and (primary and j%3==1 or (not primary and step>1.22 and j%3==2))
  if stair:
   w.slab(q,.403,H*.5,W*.93,.546,H+.312,stone,m=FACE)
   for side in (-1,1):
    w.box(q+side*.455*W,.478,H*.5,.243,.224,H+.694,0xD9C7B8)
    w.downpipe(q+side*.335*W,H,d=.54)
   for j0 in range(1,level):
    w.front(q,.422,j0*h+1.143,W*.519,1.77,0x485E66,bulb(WHITE,r.uniform(.021,.186)),DOUBLE,True)
    w.slab(q,.673,j0*h+.211,.581*W,.311,.138,0xDBCFC4)
   if door:w.door(q,w.p.surface(*w.pt(q,1)[:2])+.19,f'{num}栋',True)
   continue
  outerwall=(outside and n>3)
  if outerwall:
   w.slab(q,.182,H*.5,W-.136,.227,H+.063,facade,m=FACE)
   w.downpipe(x(.946 if j else .062),H,d=.287)
   if n>=4 and not primary:continue
  if balcony:
   w.slab(q,1.114,.234,W-.286,1.211,.705,stone,m=FACE)
   for side in [-1,1]:
    w.box(q+side*(W*.5-.183),.488,H*.5,.241,1.076,H+.613,0xE2D4C3)
  elif (j+num)%3==1:
   w.slab(q,.138,H*.496,W-.099,.147,H+.214,stone,m=FACE)
  elif n>2 and not outside:
   w.downpipe(x(.031),H,d=.166)
  for row in range(level):
   z=h*row
   if balcony:
    c,lit=glass_dye(r)
    w.slab(q,1.312,z+.041,W-.293,1.416,.219,0xEEE6D7)
    w.slab(q,1.267,z+.449,W-.372,.16,.564,stone,m=FACE,back=True)
    w.slab(q,1.306,z+.714,W-.345,.179,.135,0xEFE2CD,m=METAL,back=True)
    if r.random()<.762:
     w.front(q,1.041,z+1.84,W-.578,2.085,c,lit,TRIPLE,True)
    else:
     w.front(q,.058,z+1.45,W-.678,2.554,c,lit,TRIPLE,True)
     w.front(q,1.258,z+1.026,W-.587,.54,0x879799,m=SECURE,film=True)
     if r.random()<.673:
      w.box(x(.62),.993,z+.445,.817,.26,.34,0x946654)
      p.ellipsoid(*w.pt(x(.638),.991,z+.814),.441,.338,.392,0x457140,m=FOLIAGE,N=6,K=3)
   else:
    # Outdoor units stand on a ledge below the glazing. They do not float in it.
    ww=min(2.411,W*.634) if primary else min(1.952,W*.54)
    light,t=glass_dye(r)
    w.front(q,.238,z+1.886,ww,1.793,light,t,TRIPLE if ww>1.974 else DOUBLE,True)
    for side in (-1,1):
     u=q+side*ww*.5
     w.p.q(w.pt(u,.014,z+.986),w.pt(u,.24,z+.986),w.pt(u,.24,z+2.783),w.pt(u,.014,z+2.783),0xAAABA2)
    w.slab(q,.413,z+.948,ww+.188,.449,.121,0xE5DBD1)
    w.slab(q,.33,z+2.837,ww+.193,.379,.107,0xDBD0C9)
    if not outside and r.random()<.786:
     w.ac(q+(ww/2-.548)*(1 if j%2 else -1),z+.228,.775,.172,.336)
    if row<2:w.front(q,.313,z+1.593,ww,1.118,0xA8AEA9,m=SECURE,film=True)
  if balcony:
   w.slab(q,1.403,H+.126,W-.196,1.558,.271,0xE3D6C5)
def canopy_roof(p,shape,num,H,rng,green):
 deck=shape.buffer(-.199,join_style='mitre')
 p.extrude(deck,H+.006,H+.006,0x878B83,m=MARBLE)
 perimeter(p,shape,H+.25,.211,.539,0xD2C7B8,m=FACE,offset=-.055)
 perimeter(p,shape,H+.541,.274,.081,0xE5DFCF,m=STONE,offset=-.055)
 perimeter(p,shape,H-.091,.29,.166,0xE1D6C9,m=CAP)
 p.section('楼梯间 · 透气帽 · 设备平台',CAP)
 hi=num>=8 or num==4
 a=shape.minimum_rotated_rectangle
 dirs=[(hypot(x-u,y-v),atan2(v-y,u-x)) for (x,y),(u,v) in edge_loop(a)]
 ang=max(dirs)[1]
 wr,dr=(6.41,5.766) if hi else (4.26,3.389)
 loc=affinity.rotate(deck,-ang,origin=(0,0),use_radians=True)
 s,t,e,f=loc.bounds
 count=max(1,round((e-s)/(29 if hi else 19.4)))
 placed=[]
 for j in range(count):
  x=s+(e-s)/count*(j+.5)
  q=loc.intersection(sh.LineString([(x,t-1),(x,f+1)]))
  if q.is_empty:continue
  y=q.centroid.y
  if not loc.contains(sh.box(x-wr*.58,y-dr*.557,x+wr*.58,y+dr*.557)):
   pole=sh.maximum_inscribed_circle(loc,tolerance=.22)
   x,y=pole.coords[0]
   if pole.length<wr*.763:continue
  if any(hypot(x-u,y-v)<wr*1.2 for u,v in placed):continue
  placed.append((x,y))
  a,b=axis(0,0,ang,x,y);z=3.072 if hi else 2.463
  def block(u,v,k,w,d,h,c,m=STONE):rect(p,a,b,ang,u,v,H+k,w,d,h,c,BLANK,m)
  block(0,0,z/2,wr,dr,z,0xCDBBAB)
  block(0,0,z+.013,wr+.576,dr+.482,.217,0xDFD6C6)
  block(0,0,z+.141,wr-.236,dr-.235,.065,0x929389)
  block(wr*.196,-dr*.5-.027,1.121,1.069,.071,2.142,0x6D7470,METAL)
  block(-wr*.205,-dr*.5-.026,1.791,wr*.267,.073,.657,0x384348,METAL)
  for k in range(5):block(-wr*.205,-dr*.5-.084,1.575+.121*k,wr*.267,.09,.059,0xB6B7AE,METAL)
  if hi:
   block(0,0,z+.948,wr*.594,dr*.76,1.829,0xB8ACA0)
   block(0,0,z+1.83,wr*.644,dr*.823,.173,0xDACDC3)
   for u in [-1,1]:
    for v in [-1,1]:block(wr*.449*u,dr*.445*v,z+1.076,.227,.221,2.146,0xD3C6B8)
    block(wr*.449*u,0,z+2.166,.29,dr+.233,.226,0xE3DCCB)
    block(0,dr*.445*u,z+2.166,wr+.297,.317,.223,0xE2DBCA)
   if j==count//2:
    p.pipe((a,b,H+z+1.89),(a,b,H+z+4.633),.048,0x777B79,N=5)
    p.ellipsoid(a,b,H+z+4.71,.117,.116,.165,0xB64534,(1.5,.026,.009),LED,N=6,K=4)
  p.section('设备间 · 屋顶风井与管线',CAP)
  for k in range(4):
   x1=x+(-1 if k%2 else 1)*(wr*.5+1.11)
   y1=y+(-1 if k<2 else 1)*min(3.1,dr*.63)
   if not loc.contains(sh.box(x1-.518,y1-.525,x1+.52,y1+.52)) or any(abs(x1-u)<wr*.5+.67 and abs(y1-v)<dr*.5+.649 for u,v in placed):continue
   offset=x1-x; py=y1-y
   block(.5*offset,.0,.147,abs(offset)+.08,.132,.133,0x9B9C95,METAL)
   block(offset,.5*py,.147,.137,abs(py)+.149,.128,0xA9A698,METAL)
   block(offset,py,.059,.999,1.095,.153,0x696E6B,METAL)
   block(x1-x,y1-y,.431,.694,.858,.793,0xB8B5A8)
   block(x1-x,y1-y,.856,.592,.738,.213,0x505453)
   block(x1-x,y1-y,.996,.873,1.062,.139,0xC6C1B2)
   block(offset,py,1.071,.723,.914,.034,0x97988C,METAL)
   for dk in (-1,1):block(offset,py+.437*dk,.537,.581,.061,.424,0xA8A399)
  if hi or (j+num)%3==1:
   # Water pipes and two raised manifolds, along the access rather than scattered boxes
   for dy in [-.136,.136]:
    length=min(8.61,(e-s)/count*.452)
    for sign in [-1,1]:
     aa,bb=axis(a,b,ang,sign*length,dy+dr*.704)
     if not deck.contains(sh.Point(aa,bb).buffer(.287)):continue
     start=(*axis(a,b,ang,-.08,dy+dr*.704),H+.316)
     p.pipe(start,(aa,bb,H+.316),.073,0xAAAAA2,m=METAL,N=6)
     block(sign*length,dy+dr*.704,.227,.253,.261,.341,0x666A6A)
     for D in (.14,.54,.894):block(sign*length*D,dy+dr*.704,.152,.154,.238,.276,0x79776E)
     block(.0,dy+dr*.576,.292,.143,dr*.294,.134,0xB0B1A7,METAL)
  for i in range(3):
   block(-wr*.508,.0,.541+i*.27,.044,dr*.815,.026,0xB5A499)
  for sign in (-1,1):block(sign*wr*.51,dr*.247,z*.536,.082,.105,z*.97,0xA59C93)
 p.section('顶层露台种植 · 挂藤示意',FOLIAGE)
 for a,b in edge_loop(deck):
  w=Side(p,a,b,rng);L=w.L
  if L<6 or (hi and rng.random()<.415):continue
  for i in range(round(L/3.42)):
   if rng.random()<(.535 if hi else .224):continue
   t1=i*3.42;t2=min(L,t1+rng.uniform(2.23,4.012));wid=t2-t1
   if wid<.4:continue
   w.slab((t1+t2)*.5,.014,H+.316,wid,.569,.583,0x967366,m=CAP,back=True)
   tone=rng.choice((0x3F6236,0x486236,0x425A2D,0x536C32,0x486740))
   if not hi:panel(p,w.pt(t1,.431,H-1.087),w.pt(t2,.435,H-1.12),w.pt(t2,.326,H+.786),w.pt(t1,.352,H+.675),tone,BLANK,GREEN)
   for j in range(3):
    u=t1+wid*(j+.5)/3;d=rng.uniform(.385,.782)
    xx,yy,zh=w.pt(u,-.331,H+.471)
    green.tree(xx,yy,rng.uniform(.828,1.443),d,kind=(0 if rng.random()>.284 else 1),z=zh-.27)
    # Anchor woody mass below the higher detail city canopy.
    p.ellipsoid(xx,yy,zh+.167,d*.869,d*.741,d*.49,scaled(tone,rng.uniform(.789,1.095)),BLANK,FOLIAGE,N=5,K=3)
def building(m,r):
 g,oid,title,H,mn,source,level,kind,pt,t=r
 num=int(re.findall('[0-9]+',title)[0])
 rng=random.Random(10002+num)
 p=Place(*pt,ROT);G=into(g,p);hi=level>7
 p.section('外墙面砖 · 基座',FACE)
 col=0xE5D8CD if hi else 0xDCD4C9
 p.extrude(G,-1.39,H,col)
 p.extrude(G.buffer(.075,join_style='mitre'),-1.397,.352,0xA48D7F,m=STONE)
 p.section('单元立面 · 门洞 · 机位 · 窗扇',FACE)
 for k,(a,b) in enumerate(edge_loop(G)):
  w=Side(p,a,b,rng)
  primary=w.u>.479 or num==3 and w.v>.701 and w.L>26 or num==4 and w.v>.827
  doorbay=(w.u<-.789 and w.L>10.69) if not hi else (w.v<-.537 and w.L>10.69) if num!=12 else w.u>.791 and w.L>15.
  (highrise if hi else rowhouse)(w,level,H,num,primary,doorbay,col)
 p.section('屋面 · 女儿墙 · 压顶',STONE)
 green=Garden(p,60000+num);canopy_roof(p,G,num,H,rng,green)
 p.export(m,title,span=H,oid=oid,area=round(g.area,2),floors=level,use='apartments',source='floor',basis='OSM 楼层 × 3.05 米',detailText='小南街 69 号。沿用楼栋轮廓和楼层，参照小区实景推定外墙、窗型、空调与屋顶。门厅、亮灯和绿化为示意。',key='0_0',replaces=[oid],**green.export())
 print(num,len(p.v),len(p.f))
def assemble():
 houses=[r for r in stock('0_0')[0] if re.fullmatch('长城园[0-9]+幢',r[2])]
 assert len(houses)==12
 m=GLB()
 for r in houses:building(m,r)
 publish(m,'longcourt')
if __name__=='__main__':assemble()
