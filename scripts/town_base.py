"""Metric scene coordinates and non-destructive edits for Luodai."""
from kuan_detail import *
from kuan_base import Site as CommonSite
from kuan_interior import bamboo
from daci_base import profile,frames,av
from daci_roof import hall_roof,corbel,pillar,spanning
from daci_gate import doorway
from town_source import HERE,FILE,CENTER,KEYS,MAIN,SIDES,local,world
from shapely.ops import substring,nearest_points
from math import radians,degrees
DATA=read(FILE)
STOCK=DATA['buildings']
B={o:local(sh.from_wkt(t['outline']))for o,t in STOCK.items()}
W={o:local(sh.from_wkt(t['line']))for o,t in DATA['walks'].items()}
LAND={o:local(sh.from_wkt(t['outline']))for o,t in DATA['land'].items()}
P={o:local(Point(x,n))for t,x,n,o in DATA['places']}
N={o:local(Point(x,n))for o,kind,x,n,t in DATA['nodes']}
ORIGIN=DATA['dem'];MATRIX=np.asarray(ORIGIN['matrix']);ANGLE=0.
def en(x,y):return CENTER[0]+x,CENTER[1]+y
def terrain(e,n):
 i,j=(e-ORIGIN['west'])/32,(ORIGIN['north']-n)/32
 x,y=int(i),int(j)
 if x<0 or y<0 or x>=MATRIX.shape[1]-1 or y>=MATRIX.shape[0]-1:raise IndexError((e,n))
 fx,fy=i-x,j-y
 a,b=MATRIX[y,x],MATRIX[y,x+1]
 c,d=MATRIX[y+1,x],MATRIX[y+1,x+1]
 return float(a+(b-a)*fx+(c-a)*fy if fx+fy<=1 else d+(c-d)*(1-fx)+(b-d)*(1-fy))
BASE=terrain(*CENTER)
def grade(x,y):return terrain(*en(x,y))-BASE
def elevations(g):return [grade(x,y)for x,y in sh.get_coordinates(sh.segmentize(g,3.97))]
def top_grade(g):return max(elevations(g))+.216
def origin_grade(g):return grade(*center(g))+.226
@lru_cache(maxsize=1)
def cells():
 out=[]
 for j in range(MATRIX.shape[0]-1):
  y=ORIGIN['north']-32*j-CENTER[1]
  for i in range(MATRIX.shape[1]-1):
   x=ORIGIN['west']+32*i-CENTER[0]
   nw,ne,sw,se=(x,y),(x+32,y),(x,y-32),(x+32,y-32)
   out.extend([Polygon(v)for v in ((nw,ne,sw),(ne,se,sw))])
 return sh.STRtree(out)
def paving(p,g,h,col,m=WALK,lit=BLANK):
 if g.is_empty:return
 tree=cells()
 for idx in sorted(tree.query(g)):
  cell=tree.geometries[idx]
  v=g if cell.covers(g)else cell.intersection(g)
  for a,f in triangulate(v):
   p.mesh([(x,y,grade(x,y)+h)for x,y in a],f,col,lit,m)
def quad(p,a,b,c,d,z,col,m=0,lit=BLANK):
 p.q(*[(x,y,grade(x,y)+z)for x,y in (a,b,c,d)],col,lit,m)
def strip(p,pts,w,h,col,m=STONE,lit=BLANK):
 paving(p,LineString(pts).buffer(w*.5,cap_style='flat',join_style='mitre'),h,col,m,lit)
class Site(CommonSite):
 def __init__(self):Place.__init__(self,*CENTER,ANGLE,BASE)
 def surface(self,x,y):return grade(x,y)
class Axis:
 """Local coordinates, u along an elevation and v toward the far wall."""
 def __init__(self,x,y,a):
  self.x=x;self.y=y;self.a=a;self.co=cos(a);self.si=sin(a)
 def uv(self,u=0.,v=0.):return self.x+self.co*u-self.si*v,self.y+self.si*u+self.co*v
 def move(self,g):
  return af.translate(af.rotate(g,self.a,(0,0),use_radians=True),self.x,self.y)
 def rect(self,l,b,r,t):return self.move(box(l,b,r,t))
 def inverse(self,g):
  return af.rotate(af.translate(g,-self.x,-self.y),-self.a,(0,0),use_radians=True)
 def face(self,p,u,v,w,a=0.):return Face.axis(p,*self.uv(u,v),w,self.a+a)
 def points(self,*pts):return [self.uv(u,v)for u,v in pts]
 def z(self,u=0.,v=0.):return grade(*self.uv(u,v))
def home(i):return 'w482829'+str(i).zfill(3)
def osm(o):return 'https://www.openstreetmap.org/'+{'r':'relation/','w':'way/','n':'node/'}[o[0]]+o[1:]
PAPER='https://m.cgl.org.cn/auto/dbfile/file?db=171029&fid=3b94c&fname=%E5%9B%9B%E5%B7%9D%E6%B4%9B%E5%B8%A6%E5%AE%A2%E5%AE%B6%E4%BC%A0%E7%BB%9F%E8%81%9A%E8%90%BD%E4%B8%8E%E5%BB%BA%E7%AD%91%E7%A0%94%E7%A9%B6&rid=244044'
FORM='https://ycqksei.com/index.php/lbd-2-11-714'
LANES='https://mobile.chengdu.cn/show/id/68f603feb29e666c20b4ea52'
LOCAL='https://www.cdrx.net/cdrx/news/2014/11/12/29084_2.shtml'
SCOL='https://sichuan.scol.com.cn/m/ggxw/202307/58934924.html'
GD_SOURCE='https://sichuan.scol.com.cn/ggxw/202007/57853751.html'
JX_SOURCE='https://cdxwgl.com/newsinfo/5966590.html'
MUSEUM='https://www.thepaper.cn/newsDetail_forward_20538586'
DINER='https://gs.ctrip.com/html5/you/foods/fooddetail/1445178/338254.html'
ENTRY='https://www.bijingdi.com/gonglue/122.html'
TONES=(0xe0d8c7,0xc6b69e,0x908776,0xded6c1,0xb4aca0,0xe7dfcd)
TIMBER=(0x56372a,0x69402a,0x473226,0x65412d,0x453029)
OCHRE=0xb18044;ASH=0x74746c;ECRU=0xe4dcc8;TERRA=0x8e3828;RUST=0x934228
CHAR=0x373937;INDIGO=0x314551;VINE=0x3b583e
GD='r20691354';JX=home(383);REST=home(402);TULOU='r17939342';INNER='w1307949710'
GD_EXTRA='c529881';GD_GATE='n4713180569'
LOWER,UPPER=MAIN;FENG,CHAI,JIANG,BEI,ZHONG,SAN=SIDES
PATHS={k:W[k]for k in (*MAIN,*SIDES)}
# Preserve the named old streets. Only the southern end of the anonymous
# way aligns with the historic lane, the northern street is longer in OSM.
PATHS[JIANG]=substring(W[JIANG],0,127)
PATHS[BEI]=substring(W[BEI],0,86.5)
PATHS['w478058858']=W['w478058858']
ROADS=sh.union_all(list(PATHS.values()))
OLD=sh.union_all([W[o]for o in MAIN])
PARCEL=LAND['r20706127']
INDEX=sh.STRtree(list(B.values()))
SPECIAL={GD,JX,home(384),home(433),REST,TULOU,INNER,GD_EXTRA,'c1642762'}
def chosen(o):
 g=B[o];row=STOCK[o]
 if o in SPECIAL:return True
 if row['manual']or row['levels']or row['min_m']or row['source']in ('osm','tag','doc','photo'):return False
 if not PARCEL.buffer(2.).covers(g.centroid):return False
 if g.intersection(LAND['w478058869']).area>g.area*.43:return False
 if g.area>1560 or not g.is_valid:return False
 return g.distance(OLD)<25.6 or g.distance(ROADS)<10.19 or g.distance(B[GD])<1.31
IDS=tuple(o for o in B if chosen(o))
ALL=sh.union_all(list(B.values()))
PARTS={};TEAS=[];ROUTES={};VOIDS={};SPLITS={};COVERED=[];HALLS={}
def trace(name,points):
 assert name not in ROUTES
 ROUTES[name]=[[round(x,4),round(y,4)]for x,y in points]
def finish(p,doc,oid,title,floors,text,links=None,**extra):
 row=STOCK[oid];g=B[oid]
 assert not row['manual']and row['min_m']==0,(oid,row)
 assert not row['levels']or row['levels']==floors,(oid,row['levels'],floors)
 assert row['source']not in ('doc','tag','photo','osm'),(oid,row['source'])
 assert oid not in PARTS
 src=osm(oid)if oid[0]!='c'else 'https://zenodo.org/records/18595960'
 total=p.finish(doc,title,center(g),source='photo',estimated=True,oid=oid,replaces=[oid],use=row['kind'],floors=floors,
   links=[src,*(links or [PAPER,FORM])],detailText=text,area=round(g.area,2),previous_m=round(row['height_m'],2),**extra)
 maximum=doc.j['nodes'][-1]['extras']['extent']
 PARTS[oid]=dict(name=title,area=round(g.area,2),old_m=row['height_m'],prior=row['source'],peak_m=maximum,
  levels=row['levels'],floors=floors,triangles=total,tile=row['key'])
 return total
