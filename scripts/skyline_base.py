"""Three georeferenced skyline overlays. All dimensions in local E/N/Z metres.

The archived source snapshot has the original geometry for every masked ID.
Community or derived measurements are retained separately from project claims.
"""
import math,random
import numpy as np
import shapely as sh
from shapely.geometry import LineString,Polygon,Point,box
from shapely.affinity import translate,rotate
from skyline_scan import load,write,ROOT as CHECKS,load_glb
from placekit import *
from kuan_base import Face,outlines,length,at,center,TEA
DATA=load('source.json')['sites']
OPPO='oppochengdu'
SHIMAO='shimaochengdu'
SHAWAN='shawan'
REFS={OPPO:2850,SHIMAO:2550,SHAWAN:3550}
METAL_LIGHT=0xbac5c5
MID=0x8798a0
DARK=0x25353f
FROST=0xe3e6df
ICE=(.69,.84,1.)
WHITE=(1.,.936,.816)
HONEY=(1.,.522,.201)
CHAMPAGNE=0xe6c094
def shape(name,oid,raw=False):
 src=DATA[name]
 return sh.from_wkt(src['map'][oid]['raw']if raw else src['blocks'][oid]['outline'])
def datum(name,e,n):
 patch=DATA[name]['terrain']
 vals=patch['matrix'];step=patch['step_m']
 i,j=(e-patch['west_m'])/step,(patch['north_m']-n)/step
 x,y=math.floor(i),math.floor(j)
 if x<0 or y<0 or x>=len(vals[0])-1 or y>=len(vals)-1:raise IndexError((name,e,n))
 u,v=i-x,j-y
 a,b=vals[y][x:x+2];c,d=vals[y+1][x:x+2]
 return float(a+(b-a)*u+(c-a)*v if u+v<=1 else d+(c-d)*(1-u)+(b-d)*(1-v))
def singleton(g):
 if g.geom_type=='MultiPolygon':
  assert len(g.geoms)==1
  g=g.geoms[0]
 return sh.orient_polygons(g)
def approach(name):return [name,*DATA[name]['centre'],REFS[name]]
def way(oid):return 'https://www.openstreetmap.org/way/'+oid[1:]
class Tower(Place):
 def __init__(self,name,ids,elev=None):
  self.name=name;self.ids=list(ids);self.src=DATA[name]
  footprint=sh.union_all([shape(name,i)for i in self.ids])
  e,n=center(footprint)
  super().__init__(e,n,0.,datum(name,e,n)if elev is None else elev)
  self.domain=singleton(self.into(footprint))
 def into(self,g):return translate(g,-self.xy[0],-self.xy[1])
 def surface(self,x,y):return datum(self.name,*self.geo(x,y))-self.elev
 def add(self,glb,title,H,basis,detail,links,floors=0,use='office',src='doc',oid=None,**extra):
  self.section('')
  assert abs(max(v[2]for v in self.v)-H)<.002,(title,max(v[2]for v in self.v))
  # One mesh for each selectable real building. Strip only triangles that
  # would become degenerate after the standard glTF float32 conversion.
  v=np.asarray(self.v,dtype='f4').astype('f8');ix=np.asarray(self.f)
  a,b,c=v[ix].transpose(1,0,2)
  keep=(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-8)
  if not keep.all():
   rows=np.r_[0,np.cumsum(keep)]
   self.parts=[[int(rows[k]),tag]for k,tag in self.parts]
   self.f=ix[keep].tolist()
  return self.export(glb,title,span=H,oid=oid or self.ids[0],key=self.src['key'],area=round(self.domain.area,2),
   use=use,floors=floors,source=src,replaces=self.ids,basis=basis,detailText=detail,
   links=[*links,way(oid or self.ids[0])],**extra)
def model(name,build):
 glb=GLB(dict(reference=approach(name),audit='research/skyline.md',measurement='Compiled project information, not a site survey'))
 build(glb)
 staged=CHECKS/(name+'.glb')
 n=glb.write(staged)
 header=load_glb(staged)
 assert len(header['nodes'])==len(header['meshes'])
 assert n<180000,(name,n)
 out=ASSET/(name+'.glb')
 staged.replace(out)
 print(name,n,'triangles',out.stat().st_size,'bytes',len(header['nodes']),'nodes')
def terrace(p,g,top,coat=0xb9bcb5,grate=True):
 """Recess the roof from a surveyed or published silhouette."""
 g=sh.orient_polygons(g)
 p.extrude(g,top,top,coat,m=STONE)
 inside=g.buffer(-.32,join_style='mitre')
 p.extrude(g.difference(inside),top-.04,top+.21,0xb7c2c2,m=METAL)
 if grate:
  for a,b in outlines(inside):
   h=Face(p,a,b)
   if h.w>3:h.box(0,-.46,top+.064,h.w-.27,.161,.125,0x687678,METAL)
def vents(p,x,y,z,w,d,h=.82,rotation=0.):
 """Indicative screened air handling unit with two fan drums."""
 f=Face.axis(p,x,y,w,rotation)
 f.box(0,0,z+h*.5,w,d,h,0x87969a,METAL)
 f.box(0,0,z+h,w+.14,d+.14,.115,0xbbc4c1,METAL)
 for v in (-1,1):
  u=v*w*.245;r=min(w*.183,d*.359)
  a,b=f.xy(u,0)
  p.revolve(a,b,[(z+h+.06,r),(z+h+.135,r)],DARK,m=METAL,N=12)
  p.revolve(a,b,[(z+h+.135,.16*r),(z+h+.175,.16*r)],MID,m=METAL,N=8)
  for j in range(4):
   alpha=pi*j/4+rotation
   p.block(a,b,z+h+.149,1.95*r,.047,.022,0x768688,m=METAL,a=alpha)
def canopy(f,z,width,depth=5.5,style=0):
 accent=(ICE,TEA,WHITE)[style]
 v=depth/2-.028
 f.box(0,v,z,width,depth,.261,0x45545b,METAL)
 f.box(0,v,z+.129,width+.072,depth+.069,.061,0x9dacb2,METAL)
 f.box(0,depth-.057,z-.029,width-.032,.095,.123,0xb9c4ca,METAL)
 f.box(0,depth-.042,z-.114,width-.19,.071,.048,FROST,LED,bulb(accent,.841))
 n=max(6,round(width/1.443));dw=(width-.44)/n
 for i in range(n):
  u=(i+.5-n/2)*dw
  f.box(u,v,z-.157,dw-.044,depth-.309,.055,0xd5d7ce,METAL,bulb(accent,.102))
  for t in (.27,.74):
   p=f.p
   p.revolve(*f.xy(u,depth*t),[(z-.205,.062),(z-.179,.063)],FROST,bulb(WHITE,1.8),LED,N=6)
  if i%3==0:f.p.luminaire(*f.xy(u,v),z-.225,7.25,.575,0)
def entrance(f,w,z=0.,zH=3.55,letters='',style=0):
 """Double revolving glazed drums, fixed flank lights and paired pull doors."""
 sun=[ICE,TEA,WHITE][style]
 f.panel(0,.076,z+zH/2,w,zH,DARK,GLASS,bulb(sun,.045))
 f.box(0,.22,z+zH+.051,w+.1,.421,.182,MID,METAL)
 f.box(0,.427,z+zH+.051,w-.06,.056,.041,FROST,LED,bulb(sun,.542))
 if letters:f.box(0,.308,z+zH+.934,min(w*.938,len(letters)*.55+.492),.383,.749,0x233847,METAL)
 if letters:f.print(letters,0,.523,z+zH+.934,min(w*.837,len(letters)*.55),.413,FROST,bulb(WHITE,.997),675,.014,'sans')
 r=min(w*.145,1.635)
 for side in (-1,1):
  u=(r+.215)*side
  for k in range(12):
   t,s=pi*k/12,pi*(k+1)/12
   a=f.xy(u+cos(t)*r,.106+sin(t)*r)
   b=f.xy(u+cos(s)*r,.106+sin(s)*r)
   g=Face(f.p,b,a)
   g.panel(0,0,z+zH*.5,g.w,zH,0x34535e if k%5 else 0x29424b,GLASS,bulb(sun,.089 if k%3 else .136))
   g.band(z+.157,.05,.22,METAL_LIGHT,.032,METAL)
   g.band(z+1.282,.044,.037,0xb4c4c5,.031,METAL)
   if not k%2:g.post(-g.w/2,.046,z+zH/2,.061,.055,zH,MID,METAL)
  f.p.revolve(*f.xy(u,.129),[(z+zH-.26,r+.066),(z+zH-.073,r+.066)],MID,m=METAL,N=24)
  f.p.revolve(*f.xy(u,.129),[(z+zH-.267,r+.069),(z+zH-.247,r+.069)],FROST,bulb(sun,.826),LED,N=24,caps=False)
  width=(w/2-2*r-.517);mid=side*(w/2-width/2-.049)
  if width>1.:
   for j in (-1,1):
    f.panel(mid+j*width/4,.123,z+zH*.5,width*.5-.064,zH-.117,0x43606c,GLASS,bulb(TEA,.109))
    f.post(mid+j*width*.5,.25,z+zH*.5,.084,.132,zH+.143,MID,METAL)
    f.box(mid+j*.152,.276,z+1.293,.041,.081,1.072,METAL_LIGHT,METAL)
def flagstones(f,width,depth):
 """A small, grade-tracked forecourt, no change to collision or terrain."""
 n=round(width/1.625);k=round(depth/1.045);p=f.p
 dw=width/n;dd=depth/k
 for i in range(n):
  for j in range(k):
   def q(x,y):
    u=(i+x-n*.5)*dw;v=(j+y)*dd
    return f.xyz(u,v,f.foot(u,v)+.071)
   stone=0xaeb0ab if i in (1,n-2)else [0xbcbeb9,0xc2c4bd,0xbabbb7][(i*1327+j*514+i*j*491)%3]
   p.q(q(.003,.005),q(.997,.005),q(.997,.995),q(.003,.995),stone,BLANK,STONE)
 for side in (-1,1):
  for j in range(3):
   u=side*(width/2-1.9*j-.8);v=depth-.966;x,y=f.xy(u,v)
   z=f.foot(u,v)
   p.revolve(x,y,[(z,.117),(z+.08,.102),(z+.68,.086),(z+.757,.072)],MID,m=METAL,N=10)
   p.revolve(x,y,[(z+.58,.092),(z+.63,.092)],FROST,bulb(WHITE,.52),LED,N=10,caps=False)
