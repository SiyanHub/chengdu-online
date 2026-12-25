"""Queqiao at Sandaoyan, over the Baitiao River.
x northeast along the OSM canopy, y upstream. Visual model, not a survey.
The cuts let the river sit below the bridge rather than at regional DSM level.
"""
from scholar import *
from base import data,save,dump
from foundation import outside,find_in,into
from signs import letters
from conservation import revise
from xieshan import lantern
import sys
XY=(-13622.15824323437,22409.54757421439);AZ=.88018628418365
TID='-3_5';BUILDING='w1149685190';ROAD='w1149685189'
DECK=2.063;WATERZ=DECK-7.724
PRETTY=0x84251E;COLUMN=0xAC3429;PINE=0x5D2B20;FIR=0x412522;CHALK=0xD7D1C4
TILE=0x343B41;CAP=0x56626C;FAWN=0xAE7840;WARM=(1.,.527,.118);HONEY=(1.,.437,.079)
OCHRE=0xC89F53;BRONZE=0xB68F51;LEDGE=0x878581;BLOCK=0x696764
LIME=0xBDBBAE;MORTAR=0x756F6B;ARCH=0x868783;INDIGO=(.025,.119,1.)
REFERENCES=['https://m.thepaper.cn/newsDetail_forward_18134974','https://www.openstreetmap.org/way/1149685190','https://www.openstreetmap.org/way/1149685189','https://www.huitu.com/photo/show/20180124/135643399060.html','https://www.huitu.com/photo/show/20240801/092424245200.html']
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def tex(c,a=0):return c,bulb(WARM,a),WOOD
class Qiao(Place):
 def __init__(self):
  super().__init__(*XY,AZ)
  self.gdn=Garden(self,3131)
  self.boundary=outside(sh.box(-132,-149,126,147),self)
  rivers=find_in('water',self.boundary.bounds)
  self.water=into(sh.union_all([rivers[i] for i in ('w1300691143','w1300691146')]),self)&sh.box(-240,-121,166,129)
  self.water=max(sh.get_parts(self.water),key=lambda v:v.area)
  # Areas classified as dry bank on the east side remain dry shore beneath the final arch.
  beach=sh.Polygon([(15,-39),(25,-36),(34.12,-20),(34.12,19),(20,32),(4,39),(0,28)])
  beachL=sh.Polygon([(-22,-39),(-30,-35),(-32.37,-23),(-33.97,24),(-25,30)])
  self.cut=sh.set_precision(self.water|beach|beachL,.0001)
  self.lines={oid:into(g,self)for oid,g,*_ in data('traffic/'+TID)[0]if oid in (ROAD,'w1149685187','w1149685188')}
  self.mirror=[]
 def river_h(self,x,y):
  edge=129 if y>0 else 121
  if abs(y)<=55:return WATERZ
  return WATERZ+(self.surface(x,y)+.015-WATERZ)*smooth((abs(y)-55)/(edge-55))
 def save_clip(self):
  g=outside(self.cut,self)
  assert g.bounds[3]<22528 and g.bounds[0]>-14336 and g.is_valid
  dump('cache/queqiao.json',sh.to_geojson(g))
  print('Queqiao',g.bounds)
 def cap(self):
  self.gdn.clear(0.,0.,117.,22.7)
  self.section('柏条河 · 河槽与平镜水面')
  for b in np.arange(-121.,129.,2.5):
   q=self.water.intersection(sh.box(-240,b,166,b+2.5))
   if q.is_empty:continue
   for a,t in triangulate(q):
    self.mesh([(*v,self.river_h(*v))for v in a],t,0x35514A,BLANK,50)
  for y in np.arange(-55,56,11):
   pieces=sh.LineString([(-100,y),(90,y)]).intersection(self.water)
   m,b,w,u=pieces.bounds
   for X in np.linspace(m+2,w-2,5):
    x,n=self.geo(X,y);self.mirror.append([x,-n,self.elev+WATERZ])
  self.section('低水位露滩与石砌河堤')
  shore=self.cut-self.water
  for q in sh.get_parts(shore):
   if q.area<.9:continue
   line=q.intersection(self.cut.boundary)
   def height(x,y):
    return self.river_h(x,y)+.042+min(.869,line.distance(sh.Point(x,y))*.095)
   # A low gravel shoal. Triangulate interior vertices rather than a stretched single quad.
   for g in sh.get_parts(sh.intersection(q,sh.box(np.arange(-40,40,3),-46,np.arange(-37,43,3),47))):
    for v,t in triangulate(g):
     self.mesh([(*a,height(*a))for a in v],t,0xB7A588,BLANK,STONE)
  # Move down the abutment walls in one continuous profile at both banks.
  for g in sh.get_parts(self.cut):
   v=sh.get_coordinates(g.exterior.segmentize(2.4))
   def level(r,z=0.):
    return [(*t,self.river_h(*t)*(1-r)+self.surface(*t)*r+z)for t in v]
   self.loft([level(0,-.412),level(.267),level(.318)],0x565852,BLANK,51)
   self.loft([level(.318),level(1,.092)],0x948D80,BLANK,51)
  self.revetment()
 def revetment(self):
  # Trim upper bank paths before they cross the approaching carriageway.
  left=sh.box(-160,-98,100,103)-sh.box(-104,-11.1,104,11.1)
  for side in (-1,1):
   for line in sh.get_parts(sh.line_merge(self.cut.boundary&left)):
    if line.geom_type!='LineString' or line.length<5:continue
    p=sh.get_coordinates(line);avg=p[:,0].mean()
    if (avg>0)!=(side>0):continue
    path=(line.buffer(2.362,join_style='round',cap_style='flat')-self.cut)&left
    drape(self,path,.045,0xB0A99D,BLANK,MARBLE)
    cap=(line.buffer(.321,join_style='round',cap_style='flat')-self.cut)&left
    drape(self,cap,.135,0xCBC2AC,BLANK,STONE)
    # Roadside plinths and knee rail. Dark parapets are split around the bridge base.
    V=list(line.interpolate(u).coords[0]for u in np.linspace(0,line.length,ceil(line.length/2.224)+1))
    V=np.asarray(V);Z=sitegrade(self,V)
    for j,(t,z)in enumerate(zip(V,Z)):
     x,y=t
     self.block(x,y,z+.505,.159,.164,1.148,LEDGE,BLANK,STONE)
     self.block(x,y,z+1.112,.209,.209,.077,LIME,BLANK,STONE)
    for h,u in ((.514,.092),(.93,.103)):
     self.strip(np.c_[V,Z+h],.127,u,0x797870,bulb(WARM,.157 if h>.6 else .02),STONE)
if __name__=='__main__':
 Qiao().save_clip()
