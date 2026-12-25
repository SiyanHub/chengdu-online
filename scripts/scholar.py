"""Modular college and library pieces for the Qingcheng Mountain site.
East-west and north-south wings use a local metre grid. Lintels, stone pilasters,
lanterns, stairs, glazing and roof dormers are three-dimensional.
"""
from windowkit import *
from arbor import Garden
from base import inv,dump,read
from glb import GLB
from stock import stock
CAMP=(-44819,25735)
ROT=-.195
TILEKEY='-11_6'
SHALE=26;YELLOWBRICK=27;SLATE=28;LAWN=29;BRICKGREY=30;LAKE=31
RED=0x7B2B29;CLARET=0x873836;MEROON=0x60212A;REDWOOD=0x74252B
PLASTER=0xE7E7DB;ROCK=0x988473;SLAB=0xB2A78E;RIM=0xBCBCAF;PLINTH=0xACABA0
BLACKTILE=0x313338;PINE=0x32504A;GRANITE=0xC4C6BD
GLAZE=0x385761;FROST=0x8DA2AC;SKY=0x586C7A;SLIVER=0xB5B7B4
SNOW=0xE4E1D8
CLEAR=bulb(WHITE,.07)
def curve(p,xy,z,width=.06,dz=.1,c=RED,light=BLANK,m=METAL):
 pts=[(*pt,z)for pt in xy]
 p.strip(pts,width,dz,c,light,m)
def dedupe(seq):return list(dict.fromkeys(seq))
def codes(*ids):return [('c378'+str(a)if isinstance(a,int)else a) for a in ids]
def ongrid(g):return list(sh.orient_polygons(g).exterior.coords)
def normalAxis(x,y):return (CAMP[0]+x*cos(ROT)-y*sin(ROT),CAMP[1]+x*sin(ROT)+y*cos(ROT))
@lru_cache(maxsize=1)
def campus_stock():return {r[1]:r for r in stock(TILEKEY)[0]}
class College(Place):
 def __init__(self,code,seed=283):
  super().__init__(*CAMP,ROT)
  self.code=code;self.rng=random.Random(seed+sum(ord(i)for i in code));self.gdn=Garden(self,seed+3)
  self.plans=[];self.pads=[]
 def output(self,m,title,ids=(),levels=0,kind='university',anchor=None,basis='校园图配准与实景比例',remark='',oid=None,groundonly=False,span=0,**kw):
  extent=sh.union_all(self.plans)
  if anchor is None:
   if extent.is_empty:raise ValueError(self.code)
   anchor=extent.centroid.coords[0]
  x,y=anchor
  h=self.surface(x,y)
  center=self.geo(x,y)
  refs=codes(*ids)
  for ident in refs:
   if ident not in campus_stock():raise KeyError(ident)
  if not groundonly:
   if not oid:oid='d:nsu-'+self.code.lower()
   kw.update(oid=oid,floors=levels,use=kind,area=round(extent.area,2),source='photo',basis=basis,
    detailText=remark or '参考学校主校区图与校园实景照片，用附近楼栋和道路校准。高程、楼层、窗格与屋面为估算，未取得施工图。')
  v=np.asarray(self.v,dtype='f8')-[x,y,h]
  self.xy=center;self.elev+=h;self.v=v
  if len(refs):kw['replaces']=refs
  kw.update(**self.gdn.export(),campus='成都东软学院',campusUnit=self.code)
  if not extent.is_empty:
   kw['campusShape']=sh.to_geojson(sh.set_precision(extent,.003))
  if span:kw['span']=span
  return self.export(m,title,key=TILEKEY,**kw)
 def stamp(self,g):
  self.plans.append(g)
  l,b,r,t=g.bounds
  self.gdn.clear((l+r)/2,(b+t)/2,r-l+1,t-b+1)
 def base(self,bounds,rise=.39):
  a,b,c,d=bounds
  samplePts=[(x,y)for x in np.linspace(a,c,5)for y in np.linspace(b,d,5)]
  return np.max(sitegrade(self,np.array(samplePts)))+rise
 def edge(self,x,y,z,l,w,d,c,mat=STONE):
  self.block(x,y,z,l,w,d,c,BLANK,mat)
 def border(self,g,z,c=PLINTH,w=.17,h=.124,m=STONE,b=.025):
  perimeter(self,g,z,w,h,c,bulb(WHITE,b),m)
 def hipped(self,bounds,z,ridge=2.41,eave=.934,color=BLACKTILE,fascia=REDWOOD,glaze=0,shrink=.86,axis=None,pv=False):
  x,y,r,t=bounds;l=r-x;d=t-y
  longX=(l>=d)if axis is None else axis==0
  w=(l if longX else d)+eave*2
  a=(d if longX else l)+eave*2
  m,n=(x+r)/2,(y+t)/2;angle=0 if longX else pi/2
  def at(u,v,h):return (*axispt(m,n,angle,u,v),z+h)
  self.block(m,n,z-.147,w,a,.254,PLASTER,BLANK,METAL,angle)
  self.block(m,n,z-.025,w+.09,a+.09,.159,fascia,CLEAR,METAL,angle)
  W=w/2;D=a/2;top=max(W*.071,W-D*shrink)
  for side in (-1,1):
   self.q(at(-W,side*D,0),at(W,side*D,0),at(top,0,ridge),at(-top,0,ridge),color,BLANK,SLATE)
   self.tri(at(side*W,-D,0),at(side*W,D,0),at(side*top,0,ridge),scaled(color,1.118),BLANK,SLATE)
   for k in (-1,1):
    self.beam(at(k*W,side*D,.051),at(k*top,0,ridge+.067),.176,.125,0x50515A,BLANK,METAL)
   self.beam(at(-W,side*D,-.145),at(W,side*D,-.145),.216,.123,fascia,CLEAR,METAL)
   if glaze and top>1.55:
    for A in np.linspace(-top+.57,top-.57,glaze):
     def lite(u,v,h):return at(A+u,side*v*D,ridge*(1-v)+h)
     for h,w,col,mat in ((.114,1.61,0xA8B2AD,METAL),(.167,1.347,0x6F8996,GLASS)):
      self.q(lite(-w/2,.349,h),lite(w/2,.349,h),lite(w/2,.59,h),lite(-w/2,.59,h),col,bulb(WHITE,.171),mat)
     self.beam(lite(0,.341,.193),lite(0,.6,.193),.043,.041,0xB9C4C7)
   if pv:
    u0=top+.63;step=1.89
    for s in np.arange(-u0,u0-1,step):
     for v in (.138,.506):
      def board(q,f):return at(s+q*step,side*(v+f*.363)*D,ridge*(1-v-.363*f)+.192)
      self.q(board(0,0),board(.983,0),board(.983,.966),board(0,.966),0x254B69,bulb(BLUE,.038),GLASS)
      self.beam(board(0,0),board(.982,0),.036,.039,SILL_GRAY)
  self.beam(at(-top,0,ridge+.074),at(top,0,ridge+.074),.237,.125,scaled(color,1.31),BLANK,METAL)
 def flat(self,bounds,z,hvacUnits=0):
  l,b,r,t=bounds;w,d=r-l,t-b
  x,y=(l+r)/2,(t+b)/2
  self.block(x,y,z,w+.28,d+.28,.235,0xb8b8ad,BLANK,STONE)
  self.block(x,y,z+.123,w-.45,d-.45,.116,0x838682,BLANK,STONE)
  self.border(sh.box(*bounds),z+.366,SILL_GRAY,.217,.441,METAL)
  if hvacUnits:
   for i in range(hvacUnits):
    a=(i+.5)/hvacUnits-.5
    hvac(self,x+.73*w*a,y-d*.21,z+.165,0,2.17,3.44,1.36,2)
 def stonewall(self,g,z0,z1,w=.807,c=ROCK,m=SHALE):
  # Distinct slabs cut through the lower tiled volumes.
  x,y,X,Y=g
  x0,y0=(x+X)/2,(y+Y)/2
  dx,dy=max(w,abs(X-x)),max(w,abs(Y-y))
  self.block(x0,y0,(z0+z1)/2,dx,dy,z1-z0,c,BLANK,m)
  self.block(x0,y0,z1+.039,dx+.168,dy+.168,.132,0xBAB7A9,CLEAR,METAL)
 def entrance(self,s,cx,z,rise,width=5.56,canopy=True,columns=False):
  # z is finished level of lobby.
  s.box(cx,.124,z+1.511,width+.298,.242,3.186,REDWOOD,CLEAR,METAL)
  n=max(2,round(width/1.064))
  for i in range(n):
   x=cx+width*((i+.5)/n-.5)
   s.front(x,.267,z+1.386,width/n-.093,2.732,GLAZE,bulb(WHITE,.381),PANE,True)
   s.box(x+width/n*.312,.309,z+1.091,.032,.081,.559,SILVER,CLEAR,METAL)
  s.box(cx,.252,z+2.987,width+.334,.241,.218,SLAB,CLEAR,METAL)
  if canopy:
   s.box(cx,1.231,z+3.28,width+1.81,2.91,.269,PLASTER,BLANK,METAL)
   s.box(cx,1.343,z+3.462,width+1.917,3.063,.134,REDWOOD,CLEAR,METAL)
   for t in (-1,1):
    if columns:s.box(cx+t*(width/2+.067),2.387,z+1.665,.481,.476,3.329,SLAB,BLANK,BRICKGREY)
    s.box(cx+t*width*.286,1.781,z+3.115,.916,.386,.043,SNOW,bulb(WHITE,1.394),LED)
    self.luminaire(*s.pt(cx+t*width*.29,1.972,z+3.09),4.515,.735)
  x,y,_=s.pt(cx,1.23)
  s.box(cx,1.233,z-.151,width+1.81,2.67,.322,GRANITE,BLANK,STONE)
  q=s.pt(cx,2.419)
  bottom=self.surface(*q[:2])+.071
  ht=max(.145,z-bottom)
  count=max(1,round(ht/.155))
  if ht<.12:return
  length=count*.332
  px,py,_=s.pt(cx,2.49+length)
  h=self.surface(px,py)+.073
  stepflight(self,px,py,h,s.angle,width+1.81,length,max(.13,z-h),count,c=PLINTH,ledge=ht>.86,rail=ht>.93)
 def window(self,s,x,z,w,h,T=0.,red=RED,style=TRIPLE,shade=0,dorm=False):
  col,lit=glass_dye(self.rng)
  if self.rng.random()<.24:col=GLAZE
  if shade:lit=bulb((.243,.385,.53),.016)
  s.front(x,T+.021,z,w+.193,h+.186,red,CLEAR,METAL)
  s.front(x,T+.038,z,w,h,col,lit,style,True)
  s.slab(x,T+.206,z-h*.5-.065,w+.366,.225,.127,red,CLEAR,METAL)
  if dorm:
   s.slab(x,T+.68,z-h*.5-.024,w+.497,.741,.174,STONE_WHITE,BLANK,STONE)
   s.front(x,T+.659,z-h*.5+.524,w+.375,.938,0x546163,CLEAR,SECURE,True)
   s.slab(x,T+.699,z-h*.5+.957,w+.487,.066,.063,0x36484f,CLEAR,METAL)
   s.slab(x-w*.491,T+.35,z-h*.5+.502,.071,.72,.98,STONE_WHITE,BLANK,STONE)
   s.slab(x+w*.49,T+.356,z-h*.5+.496,.074,.72,.98,STONE_WHITE,BLANK,STONE)
 def wing(self,bounds,level=3,floor=3.92,base=None,door=-1,courthouse=False,dorm=False,stoneEnds=True,glassTop=0,pv=False,red=RED,roof=2.83,shrink=.56,wide=False,single=False,shell=False,color=PLASTER,flat=False,boards=()):
  l,b,r,t=bounds;x,y=(l+r)/2,(b+t)/2
  g=sh.box(l,b,r,t)
  self.stamp(g)
  if base is None:base=self.base(bounds)
  z0=min(sitegrade(self,ongrid(g)))-.415
  z1=base+level*floor
  self.block(x,y,(z0+base+.66)/2,r-l,t-b,base+.66-z0,0xABA795,BLANK,BRICKGREY)
  self.block(x,y,(base+z1)/2+.27,r-l,t-b,z1-base-.54,color,CLEAR,22)
  self.border(g,base+.563,SLAB,.267,.169,STONE)
  long=(r-l>=t-b)
  corners=[(l,b),(r,b),(r,t),(l,t),(l,b)]
  for i,(a,c) in enumerate(zip(corners,corners[1:])):
   s=Side(self,a,c,self.rng)
   end=i%2!=(0 if long else 1)
   if end and stoneEnds and i!=door:
    d=(s.L-1)*.5
    s.slab(s.L/2,.54,z0+(z1-z0+1.78)*.5,.85*s.L,.731,z1-z0+1.78,ROCK,BLANK,SHALE)
    s.slab(s.L/2,.61,z1+1.793,.85*s.L+.16,.844,.152,0xb5b098,CLEAR,METAL)
    if i!=door and s.L<17:continue
   if shell:continue
   count=max(2,round(s.L/(3.85 if dorm else 3.62 if wide else 3.047)))
   if end and not stoneEnds:count=max(1,round(s.L/5.72))
   unit=(s.L-1.164)/count
   isdoor=i==door
   for j in range(level):
    z=base+j*floor
    if j>0:
     s.slab(s.L/2,.123,z+.122,s.L+.133,.18,.149 if dorm else .226,red,CLEAR,METAL)
    s.front(s.L/2,.082,z+floor-.551,s.L-.748,.128,red,CLEAR,METAL)
    for q in range(count):
     off=(q+.5)*unit+.582
     if not j and isdoor and abs(off-s.L*.5)<3.35:continue
     if end and stoneEnds and i!=door:continue
     w=min(unit*.72,2.916 if wide or dorm else 1.932)
     h=(.63 if not dorm else .718)*floor
     if end:w=min(w,1.37)
     self.window(s,off,z+floor*.496+.119,w,h,red=red,style=DOUBLE if w<2.11 else TRIPLE,dorm=dorm and not end and j>0)
     if dorm and not end and q%3==1:
      s.slab(off+unit*.388,.473,z+floor*.604,.656,.563,.639,0xACB5B0,BLANK,METAL)
      s.front(off+unit*.388,.48,z+floor*.604,.633,.588,0xc3c9c3,CLEAR,COIL,True)
    if not end:
     for q in range(0,count+1,1 if not wide else 2):
      off=q*unit+.582
      if not j and isdoor and abs(off-s.L/2)<3.327:continue
      thick=.35 if q%3==0 else .113
      s.slab(off,.12,z+floor*.5,thick,.154,floor,red if not dorm else PLASTER,CLEAR,METAL,False,False)
   if isdoor:self.entrance(s,s.L*.5,base,floor,width=min(5.773,s.L*.5),columns=courthouse)
   if i in boards and self.code:
    protrude=1.035 if self.code=='e2' else .816 if dorm else .671
    u=1.826 if self.code=='e2' else 1.146
    s.slab(u,protrude,z1-1.414,1.655,protrude+.12,1.239,STONE_WHITE,BLANK,METAL)
    letters(self,self.code.upper(),*s.pt(u,protrude+.011,z1-1.422),1.308,.697,0x373738,bulb(WHITE,.201),a=s.angle,thick=.055)
  if flat:self.flat(bounds,z1,1 if r-l>18 else 0)
  else:self.hipped(bounds,z1+.062,roof,.922,BLACKTILE,red,glassTop,shrink,pv=pv)
  return z1
def axispt(x,y,a,u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
SILL_GRAY=0x738386;STONE_WHITE=0xd7d7cd
