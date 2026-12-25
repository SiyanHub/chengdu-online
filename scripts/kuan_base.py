"""Metric architectural primitives shared by the three alley routes."""
from kuan_data import HERE,FILE,CENTER,ANGLE,NAMES,local,world
from base import read,dump
from placekit import *
from signs import letters,lettering
from shapely import affinity as af
from shapely.geometry import Point,LineString,box,Polygon
from math import floor,atan2
import random
DATA=read(FILE)
STOCK=DATA['buildings']
B={name:local(sh.from_wkt(d['outline']))for name,d in STOCK.items()}
W={name:local(sh.from_wkt(d['line']))for name,d in DATA['walks'].items()}
P={o:local(Point(x,y))for name,x,y,o in DATA['places']}
BROAD,NARROW,WELL='w355848641','w188099179','w306455471'
LINKS=['w188099178','w355848638','w355848640','w355848642','w499270614','w549938394']
STREETS=(BROAD,NARROW,WELL)
ORIGIN=DATA['dem'];MATRIX=np.asarray(ORIGIN['matrix'])
CR,SR=cos(ANGLE),sin(ANGLE)
def en(x,y):
 return CENTER[0]+CR*x-SR*y,CENTER[1]+SR*x+CR*y
def terrain(e,n):
 # The same NW/SE triangle interpolation as the baked ground.
 i,j=(e-ORIGIN['west'])/32,(ORIGIN['north']-n)/32
 x,y=int(i),int(j)
 if x<0 or y<0 or x>=MATRIX.shape[1]-1 or y>=MATRIX.shape[0]-1:raise IndexError((e,n))
 fx,fy=i-x,j-y
 a,b=MATRIX[y,x],MATRIX[y,x+1]
 c,d=MATRIX[y+1,x],MATRIX[y+1,x+1]
 return float(a+(b-a)*fx+(c-a)*fy if fx+fy<=1 else d+(c-d)*(1-fx)+(b-d)*(1-fy))
BASE=terrain(*CENTER)
def grade(x,y):return terrain(*en(x,y))-BASE
def specific(num):return 'w1275912'+str(num)
def lane(o,x):
 pts=list(W[o].coords)
 if pts[-1][0]<pts[0][0]:pts.reverse()
 for (x0,y0),(x1,y1)in zip(pts,pts[1:]):
  if x<=x1:return y0+(y1-y0)*(x-x0)/(x1-x0)
 return y1
BRICK=27;CLAY=28;WALK=30;WINDOW=52
WARM=(1.,.533,.185);TEA=(1.,.762,.437);LAMP=(1.,.136,.028)
RIM=0x374046;TILE=0x515b5f;PINE=0x583c2c;CHESTNUT=0x633e2c;WALNUT=0x392822
SCARLET=0x943327;LACQUER=0x763429;WASH=0xeae5d8;BLUE=0x788084;GLINT=0x4a5c60
BRASS=0xd5a458;GOLD=0xeccb84;SUN=0xf7d9aa;INK=0x202527;CURB=0x9d9b91
LIGHT=0xcfc5ae;SHADE=0x55534b;TEAL=0x295451
LINKS_OSM=['https://www.openstreetmap.org/way/'+name[1:]for name in STREETS]
PLAN='https://www.kchance.com/LandingPage/CityCulture3.html'
MEDIA='https://www.sxdaily.com.cn/2020-12/18/content_8813508.html'
REPORT='https://paper.people.com.cn/rmrbhwb/pc/content/202502/11/content_30055855.html'
HONOR='https://www.gooood.cn/en/honor-flagship-store-by-honor-retail-design-studio.htm'
KAILU='https://cbgc.scol.com.cn/news/7029175'
HISTORY='https://sc.news.cn/20250812/62de168210e446e9bf66fe89ea929761/c.html'
LABELS={BROAD:'宽巷子',NARROW:'窄巷子',WELL:'井巷子'}
def pieces(g,minimum=.02):
 if g.is_empty:return
 if g.geom_type=='Polygon':
  if g.area>=minimum:yield g
 elif hasattr(g,'geoms'):
  for item in g.geoms:yield from pieces(item,minimum)

def outlines(g,holes=True):
 for poly in pieces(sh.orient_polygons(g)):
  for ring in ([poly.exterior,*poly.interiors]if holes else [poly.exterior]):
   for a,b in zip(ring.coords,ring.coords[1:]):
    if hypot(a[0]-b[0],a[1]-b[1])>.005:yield a,b

def length(a,b):return hypot(a[0]-b[0],a[1]-b[1])
def at(a,b,r):return a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r
def center(g):return g.centroid.coords[0]

@lru_cache(maxsize=1)
def terrain_cells():
 cells=[]
 for j in range(MATRIX.shape[0]-1):
  y=ORIGIN['north']-32*j
  for i in range(MATRIX.shape[1]-1):
   x=ORIGIN['west']+32*i
   nw,ne,sw,se=(x,y),(x+32,y),(x,y-32),(x+32,y-32)
   cells.extend([local(Polygon(v))for v in ((nw,ne,sw),(ne,se,sw))])
 return sh.STRtree(cells)
def elevations(g):
 return [grade(x,y)for x,y in sh.get_coordinates(sh.segmentize(g,5.))]
def flooring(p,g,z,c,m=STONE,lit=BLANK):
 # Conform every vertex and crossing with a 32 m terrain diagonal.
 tree=terrain_cells()
 if g.is_empty:return
 for i in sorted(tree.query(g)):
  slab=tree.geometries[i]
  v=g if slab.covers(g)else slab.intersection(g)
  for points,tri in triangulate(v):
   p.mesh([(x,y,grade(x,y)+z)for x,y in points],tri,c,lit,m)

class Site(Place):
 def __init__(self):super().__init__(*CENTER,ANGLE,BASE)
 def surface(self,x,y):return grade(x,y)
 def finish(self,doc,name,pivot,**extra):
  # Working coordinates are shared across buildings. Store a distinct local
  # pivot for selecting the corresponding OSM footprint from street height.
  x,y=pivot
  base=self.surface(x,y)
  verts=np.asarray(self.v,dtype='f8')
  fs=np.asarray(self.f,dtype='i4').reshape(-1,3)
  a,b,c=verts[fs].transpose(1,0,2)
  area2=np.linalg.norm(np.cross(b-a,c-a),axis=1)
  ok=area2>2.e-8
  if not np.all(ok):
   idx=np.r_[0,np.cumsum(ok)]
   if self.current:self.section('')
   self.parts=[[int(idx[n]),tag]for n,tag in self.parts]
   self.f=fs[ok].tolist()
  self.xy=self.geo(x,y);self.elev+=base
  self.v=(verts-(x,y,base)).astype('f4')
  return self.export(doc,name,**extra)

class Face:
 # u runs from left to right when seen from the street, v points outwards.
 def __init__(self,p,a,b):
  self.p=p;self.a=a;self.b=b;self.w=length(a,b)
  self.x,self.y=at(a,b,.5)
  self.co=(b[0]-a[0])/self.w;self.si=(b[1]-a[1])/self.w
  self.angle=atan2(self.si,self.co)
 @classmethod
 def axis(cls,p,x,y,w,theta=0):
  a,b=cos(theta)*w/2,sin(theta)*w/2
  return cls(p,(x-a,y-b),(x+a,y+b))
 def span(self,u,w,off=0.):return Face(self.p,self.xy(u-w*.5,off),self.xy(u+w*.5,off))
 def xy(self,u=0.,v=0.):
  return self.x+self.co*u+self.si*v,self.y+self.si*u-self.co*v
 def xyz(self,u,v,z):return (*self.xy(u,v),z)
 def foot(self,u=0.,v=0.):return self.p.surface(*self.xy(u,v))
 def panel(self,u,v,z,w,h,c,m=WOOD,lit=BLANK):
  if w<.003 or h<.003:return
  t=self.xyz;l=u-.5*w;r=u+.5*w;a=z-.5*h;b=z+.5*h
  self.p.q(t(l,v,a),t(r,v,a),t(r,v,b),t(l,v,b),c,lit,m)
 def box(self,u,v,z,w,d,h,c,m=WOOD,lit=BLANK):
  self.p.block(*self.xy(u,v),z,w,d,h,c,lit,m,self.angle)
 def strip(self,u,v,z,w,d,h,c,m=WOOD,lit=BLANK):
  # Three-sided projecting stringcourse. The back is against the wall.
  if w<=0:return
  l=u-.5*w;r=u+.5*w;a=z-.5*h;b=z+.5*h;t=self.xyz
  self.panel(u,v,z,w,h,c,m,lit)
  for level in (a,b):
   self.p.q(t(l,v-d,level),t(r,v-d,level),t(r,v,level),t(l,v,level),scaled(c,.76 if level==a else 1.08),lit,m)
 def band(self,z,w,h,c,off=.02,m=WOOD,lit=BLANK):
  self.strip(0,off,z,self.w,w,h,c,m,lit)
 def post(self,u,v,z,w,d,h,c,m=WOOD,lit=BLANK):
  # A projecting pilaster with an exposed face and two side returns.
  l=u-.5*w;r=u+.5*w;a=z-.5*h;b=z+.5*h;t=self.xyz
  self.panel(u,v,z,w,h,c,m,lit)
  for x in (l,r):
   self.p.q(t(x,v-d,a),t(x,v,a),t(x,v,b),t(x,v-d,b),scaled(c,.84),lit,m)
 def blade(self,u1,z1,u2,z2,w,v,c,m=WOOD,lit=BLANK):
  L=hypot(u1-u2,z1-z2)
  if L<.001:return
  x=(z1-z2)/L*w*.5;y=(u2-u1)/L*w*.5;t=self.xyz
  self.p.q(t(u1-x,v,z1-y),t(u1+x,v,z1+y),t(u2+x,v,z2+y),t(u2-x,v,z2-y),c,lit,m)
 def print(self,text,u,v,z,w,h,c=GOLD,lit=BLANK,weight=660,depth=0,style='serif',tol=.008):
  letters(self.p,text,*self.xy(u,v),z,w,h,c,lit,LED if lit!=BLANK else METAL,a=self.angle,thick=depth,style=style,weight=weight,spacing=.09,tol=tol)
 def curve(self,g,v,d,c,m=STONE,lit=BLANK):
  self.p.extrude(g,v,v+d,c,lit,m,fn=lambda u,z,w:self.xyz(u,w,z))
def footbox(p,x,y,z,w,d,h,c,m=STONE,a=0,lit=BLANK):
 p.block(x,y,grade(x,y)+z,w,d,h,c,lit,m,a)
