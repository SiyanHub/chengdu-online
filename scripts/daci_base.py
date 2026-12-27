"""Shared world frame, source tables and terrain for the Daci precinct."""
from kuan_detail import *
from kuan_base import Site as SharedSite
from kuan_interior import bamboo
from daci_data import HERE,FILE,CENTER,ANGLE,local,world
DATA=read(FILE)
STOCK=DATA['buildings']
B={o:local(sh.from_wkt(t['outline']))for o,t in STOCK.items()}
W={o:local(sh.from_wkt(t['line']))for o,t in DATA['walks'].items()}
LAND={o:local(sh.from_wkt(t['outline']))for o,t in DATA['land'].items()}
P={o:local(Point(x,n))for t,x,n,o in DATA['places']}
N={o:local(Point(x,n))for o,kind,x,n,t in DATA['entries']}
CAMPUS=LAND['w288055435']
SHOPS=LAND['w430133363']
LAKE=LAND['w1160111456']
POOL=LAND['w653870399']
COURT=LAND['r19870910']
EDGE=LAND['w837186671']
ORIGIN=DATA['dem']
MATRIX=np.asarray(ORIGIN['matrix'])
CR,SR=cos(ANGLE),sin(ANGLE)
def en(x,y):return CENTER[0]+CR*x-SR*y,CENTER[1]+SR*x+CR*y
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
def elevations(g):return [grade(x,y)for x,y in sh.get_coordinates(sh.segmentize(g,5.))]
def av(a,b):return (a+b)*.5
def stem(n):return 'w653814'+str(n).zfill(3)
def temple(n):return 'w653870'+str(n)
def osm(oid):return 'https://www.openstreetmap.org/'+('node/'if oid[0]=='n'else 'way/'if oid[0]=='w'else 'relation/')+oid[1:]
SILVER=0xb4ad9e
CHARCOAL=0x282927
GOLDEN=0xd7a444
COPPER_RED=0x92432e
VERMILION=0x922820
DAN=0xaa3b27
LION=0x787e72
OCHRE=0xd69b3f
JET=0x323333
FOREST=0x19574b
MICA=0x3b5256
ASH=0x76776f
LATTE=0xe9dfc8
BUDDHIST='https://www.chengdubuddhism.com/index.php?c=show&id=106'
TEMPLE='https://www.merit-times.com.tw/NewsPage.aspx?unid=893008'
TABLET='https://news.sohu.com/20040925/n222229905.shtml'
CHENGDU='https://www.cdmuseum.com/xinwen/202511/4144.html'
OVAL='https://www.ovalpartnership.com/en/project/Taikoo-Li-Chengdu'
SWIRE='https://www.swireproperties.com/zh-cn/portfolio/current-developments/taikoo-li-chengdu/taikoo-li-chengdu/'
BOOK='https://www.swireproperties.com/-/media/files/swireproperties/publications/cd_brochure_eng.ashx'
LIGHTING='https://www.lighting.co.jp/en/projects/sino-ocean-taikoo-li-chengdu/'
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
def paving(p,g,z,col,mat=WALK,lit=BLANK):
 if g.is_empty:return
 tree=terrain_cells()
 for idx in sorted(tree.query(g)):
  cell=tree.geometries[idx]
  v=g if cell.covers(g)else cell.intersection(g)
  for a,f in triangulate(v):
   p.mesh([(x,y,grade(x,y)+z)for x,y in a],f,col,lit,mat)
def surface_mesh(p,a,b,c,d,colour,h=.2,m=0,lit=BLANK):
 p.q(*[(x,y,grade(x,y)+h)for x,y in (a,b,c,d)],colour,lit,m)
def pathstrip(p,points,w,col,z=.202,m=STONE,lit=BLANK):
 line=LineString(points)
 paving(p,line.buffer(w*.5,cap_style='flat',join_style='mitre'),z,col,m,lit)
class Site(SharedSite):
 def __init__(self):Place.__init__(self,*CENTER,ANGLE,BASE)
 def surface(self,x,y):return grade(x,y)
def profile(g):
 u=sh.get_coordinates(g.minimum_rotated_rectangle)
 a=u[1]-u[0];ang=(atan2(a[1],a[0])+pi*.25)%(pi*.5)-pi*.25
 v=af.rotate(g,-ang,(0,0),use_radians=True)
 x0,y0,x1,y1=v.bounds
 ctr=af.rotate(Point((x0+x1)*.5,(y0+y1)*.5),ang,(0,0),use_radians=True)
 return *ctr.coords[0],x1-x0,y1-y0,ang
def frames(p,g,least=2.34):
 return [Face(p,a,b)for a,b in outlines(g)if length(a,b)>least]
def footprint(g,h=.226):return max(elevations(g))+h
PARTS={}
def finish(p,doc,oid,title,floors,text,links,**extra):
 row=STOCK[oid];g=B[oid]
 assert not row['manual']and row['min_m']==0,(oid,row)
 assert not row['levels']or row['levels']==floors,(oid,row['levels'],floors)
 assert row['source']not in ('doc','tag','photo','osm'),(oid,row['source'])
 assert oid not in PARTS
 link=[osm(oid)]if oid.startswith('w')else ['https://zenodo.org/records/18595960']
 total=p.finish(doc,title,center(g),source='photo',estimated=True,oid=oid,replaces=[oid],use=row['kind'],floors=floors,
      links=link+links,detailText=text,area=round(g.area,2),previous_m=round(row['height_m'],2),**extra)
 maximum=doc.j['nodes'][-1]['extras']['extent']
 PARTS[oid]=dict(name=title,area=round(g.area,2),prior_m=row['height_m'],prior=row['source'],max_m=maximum,
  level_tag=row['levels'],floors=floors,roof=row['tags'].get('roof:shape'),triangles=total)
 return total