"""Reconstruct the sunken block at Jincheng Plaza East.
Coordinates are shared with Global Center. Heights refer to a single local
datum. Extents of pools, paths and the two parks are surveyed independently.
"""
from globe import *
from gardengrade import roundcorner,roundline,fitted,path
from base import data,dump

BOX=(233.,-10124.,577.,-9474.)
PL=1.46;L1=PL-6.54;L2=PL-13.
LL=PL-6.36
LIM=(-294.8,-800.55,264.81,-644.041)
def rnd(x0,y0,x1,y1,r=.04,n=5):
 return sh.box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=n)
CUT=rnd(*LIM,6.41)
TOWER=tuple('w'+str(i)for i in range(1300804096,1300804102))
HEIGHTS=(26,39,39,39,26,26)
BASEPARK='w1242413786';NORTHPARK='w1242432512';NORTH='w1242432484';SOUTH='r19265481'
REFS=['https://sybarite.com/projects/skp-chengdu/','https://www.fieldoperations.net/project/skp-chengdu','https://www.gooood.cn/skp-chengdu-china-by-sybarite.htm','https://m.thepaper.cn/newsDetail_forward_25667442']
ALABASTER=0xDCD9CE;TILE=0xC8C5BC;GRAPHITE=0x313942;BRONZE=0xB4976A;LACE=44;TAN=(1.,.642,.234);PLEIN=45
ROCK=0x625D55;BRICK=0x7F7666;GOLD=0xC49B6A;LAWN=29
def parts(p,g,kind='Polygon'):
 return [q for q in sh.get_parts(g) if q.geom_type==kind and q.length>.007]
def flat(p,g,z,c,l=BLANK,m=MARBLE,h=0):
 if g.is_empty or g.area<.00007:return
 p.extrude(g,z-h,z,c,l,m)
def lift(p,g,z0,z1,c,l=BLANK,m=METAL):
 p.extrude(g,z0,z1,c,l,m,tops=False)
def to_xyz(g,z):
 coords=sh.get_coordinates(g)
 return np.c_[coords,np.full(len(coords),z)]
def centre(p,x,n,base=0.):
 # Move only this model's pivot. World coordinates of planting, pools, etc.
 # have already been computed by the placement helpers.
 p.xy=p.geo(x,n);p.elev+=base;p.v=(np.array(p.v)-np.array([x,n,base])).tolist()
def terrace(p,g,z,w=.159,diam=.698,c=ALABASTER,l=BLANK,m=STONE):
 ring=g.boundary.buffer(w*.5,quad_segs=2)
 flat(p,ring,z,c,l,m,diam)
def sidewalk(p,line,z=PL,cut=None,w=.071,h=1.076):
 if cut is not None:line=line-cut
 for q in sh.get_parts(sh.line_merge(sh.MultiLineString(parts(p,line,'LineString'))) if line.geom_type=='MultiLineString' else line):
  if q.geom_type not in ('LinearRing','LineString')or q.length<.43:continue
  # Thin champagne top rail with an etched balustrade. Dither only glass faces.
  c=sh.get_coordinates(q)
  v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  for t in np.linspace(0,q.length,ceil(q.length/2.281)+1):
   x,y=q.interpolate(t).coords[0]
   p.block(x,y,z+h*.501,w,w,h,GOLD,bulb(TAN,.224),METAL)
  pts=np.c_[c,np.full(len(c),z)]
  p.loft([pts+[0,0,.08],pts+[0,0,h-.038]],0x8B9D9D,bulb(ICE,.172),46)
  for k,d in [(.09,.138),(h,.071)]:p.strip(pts+[0,0,k],w*1.357,d,GOLD,bulb(TAN,.345 if k>.1 else .058),METAL)
def step(a,b):
 return atan2(a[0]-b[0],b[1]-a[1]),hypot(a[0]-b[0],b[1]-a[1])
class Field(Global):
 def __init__(self):
  super().__init__()
  self.poolsXY={k:into(g,self) for k,g in find_in('water',BOX).items() if k.startswith('w12424')}
  self.gardens={k:into(g,self) for k,g in find_in('park',BOX).items() if k.startswith('w12424')}
  self.paths={int(k[-5:]):into(g,self)for k,g in find_in('road',BOX).items()if k.startswith('w12424')}
  self.mirrors=[];self.stems=[];self.used=set();self.slots=[]
 def pond(self,g,z,ink=0x263738,mat=43):
  flat(self,g,z,ink,BLANK,mat)
  lift(self,g,z-.319,z+.056,0x737467,bulb(AMBER,.153),STONE)
  for p in sh.get_parts(g):
   for t in np.arange(0,p.exterior.length,14.6):
    x,y=p.exterior.interpolate(t).coords[0]
    e,n=self.geo(x,y)
    self.mirrors.append([round(e,3),round(-n,3),round(z+self.elev,4)])
 def path(self,k):
  g=self.paths[k];self.used.add(k)
  return g
 def footprint(self,key):
  return self.g(key).centroid.coords[0]
 def bed(self,shape,z,trees=True,seed=619,coverage=.035,lights=True,clr=0x53653A,h=1.,edge=1.,flowers=True):
  # Only plant where a trunk can be safely clear of paths and apertures.
  if shape.area<.28:return
  rng=random.Random(seed)
  flat(self,shape,z,clr,bulb(WHITE,.047),LAWN)
  for q in parts(self,shape):
   if q.area<2:continue
   if edge:flat(self,q.boundary.buffer(.096*edge,quad_segs=2),z+.091*edge,0x9D9382,bulb(TAN,.157),STONE,.123*edge)
   g=q.buffer(-.42,quad_segs=3)
   if g.area<2.:continue
   if lights:
    for ring in parts(self,g):
     curve=ring.exterior
     if curve.length<6.:continue
     for t in np.arange(1.33,curve.length,9.392):
      x,y=curve.interpolate(t).coords[0]
      if any(hypot(x-X,y-Y)<4.43 for X,Y,*r in self.stems):continue
      self.stems.append((x,y,.25))
      self.block(x,y,z+.21,.119,.104,.49,GRAPHITE,bulb(TAN,.083),METAL)
      self.ellipsoid(x,y,z+.515,.113,.113,.089,ALABASTER,bulb(TAN,3.9),LED,6,4)
      self.luminaire(x,y,z+.472,3.93,.861)
   if not trees:continue
   l,b,r,u=g.bounds
   sh.prepare(g)
   slots=0;target=int(coverage*g.area)
   V=np.column_stack([np.random.default_rng(seed+abs(int(76*l))).uniform(l,r,1800),np.random.default_rng(seed+abs(int(138*b))).uniform(b,u,1800)])
   for x,y in V[sh.contains_xy(g,*V.T)]:
    if slots>=target:break
    d=rng.uniform(1.23,2.19)*h
    if any(abs(x-X)<(d+D) and abs(y-Y)<(d+D) and (x-X)**2+(y-Y)**2<(d+D)**2 for X,Y,D in self.stems):continue
    self.gdn.tree(x,y,rng.uniform(3.45,7.161)*h,d*1.302,rng.choice((0,0,1,1,2,3)),z-.073)
    self.stems.append((x,y,d));slots+=1
   if not flowers:continue
   for a in parts(self,g):
    if a.area<2.7:continue
    curve=a.exterior
    for t in np.arange(.231,curve.length,1.201):
     if sin(t*.626+seed)+.75*sin(t*1.06)<.011:continue
     x,y=curve.interpolate(t).coords[0]
     if any(d<.49 and (x-X)**2+(y-Y)**2<.98 for X,Y,d in self.stems[-190:]):continue
     shade=rng.choice((0x5D772F,0x52682D,0x546C35,0x607239,0x7E7C3C,0x858541,0x6D5D45))
     self.ellipsoid(x,y,z+.074,rng.uniform(.791,1.07),rng.uniform(.827,1.134),rng.uniform(.317,.64),shade,bulb(WHITE,.063),FOLIAGE,7,4)
 def prelim(self):
  dump('cache/skp.json',sh.to_geojson(outside(CUT,self)))
  info={}
  for i,id in enumerate(TOWER):
   H=HEIGHTS[i]
   info[id]=proof(KEY,'photo','成都 SKP · 生机之塔 '+str(i+1),H,0,'设计方给出 26 和 39 米两个高度组，按航拍位置与表面半径推断每支水柱分组。',kind='tower',links=REFS)
  info[SOUTH]=proof(KEY,'photo','成都 SKP · G 大道中庭',3.2,1,'平面中庭洞口取地图。屋面从下沉平台起算，精细层另计。',links=REFS)
  info[NORTH]=proof(KEY,'photo','成都 SKP · 北馆',3.2,1,'地图柱廊轮廓。精细层的中央通道、屋顶花园和下沉开口按照片估计。',links=REFS)
  revise(info)
  print('SKP',len(self.paths),'ways',len(self.poolsXY),'pools',self.elev)
if __name__=='__main__':Field().prelim()
