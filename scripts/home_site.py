"""七一城市森林花园, Xindu. Geometry in the project's metric frame.

Footprints from OpenStreetMap contributors, ODbL. Satellite or street images
are not embedded. Public evidence and model assumptions in research/home.md.
"""
import random
from math import floor
from functools import lru_cache
from placekit import *
from arbor import Garden
from signs import letters
from shapely import affinity

X,N,Z = 10240.,18176.,-7.4
# First four towers are in 2_4. The other four are in 3_4.
# OSM rectangles describe envelopes, not individual balcony projections.
BOUNDARY = [
    (10050.72,18154.55),(10063.85,18132.14),(10330.72,18104.09),
    (10418.05,18144.61),(10427.52,18160.12),(10266.28,18282.54),
    (10185.58,18187.61),(10077.50,18183.56)]
FOOTPRINTS = [
    [(10062.79,18145.09),(10086.42,18125.67),(10106.13,18149.40),(10082.51,18168.83)],
    [(10113.55,18144.41),(10131.11,18128.88),(10156.45,18157.25),(10138.89,18172.78)],
    [(10167.48,18132.48),(10195.73,18121.40),(10210.18,18157.89),(10181.93,18168.97)],
    [(10207.79,18197.32),(10232.96,18177.41),(10257.05,18207.55),(10231.86,18227.47)],
    [(10228.91,18125.16),(10256.06,18115.77),(10267.78,18149.35),(10240.63,18158.73)],
    [(10287.39,18140.98),(10303.82,18126.39),(10325.29,18150.35),(10308.88,18164.93)],
    [(10257.81,18235.88),(10281.11,18216.67),(10301.58,18241.27),(10278.29,18260.47)],
    [(10307.34,18194.08),(10329.54,18175.44),(10348.90,18198.28),(10326.68,18216.92)]]
AREAS = (943.86,891.71,1191.15,1238.37,1021.63,706.43,966.14,867.79)
# Align entrances and the retail edge to the existing carriageway rather than
# moving the road to fit the building.
SOUTH = [(10006.39,18121.40),(10231.80,18098.61),(10307.17,18090.13),
         (10325.04,18093.51),(10348.62,18099.79),(10464.80,18155.10)]
EAST = [(10234.40,18327.27),(10417.32,18179.25),(10464.80,18155.10)]
PARCEL = affinity.translate(sh.Polygon(BOUNDARY),-X,-N)
PALMS = [affinity.translate(sh.Polygon(pts),-X,-N) for pts in FOOTPRINTS]
NAMES = ('西端','西侧','南排西侧','中庭西北侧','南排中部','东南侧','北侧','东侧')
EXTRA = ('c1432608','c1432686','c1432722','c1432724','c1432725','c1432738',
         'c1432544','c1432615','c1432625','c1432675','c1432693',
         'c1432717','c1432718','c1432740')
SITE = 'https://www.openstreetmap.org/way/847733348'
ARCH = 'https://www.archiposition.com/items/96de3f39f6'
DRAW = 'https://www.credaward.com/project/178553/'
STUDY = 'https://zjt.hunan.gov.cn/gzdt/202007/t20200716_12837171.html'
RISE = 'https://www.sohu.com/a/244369395_384290'
PRESS = 'https://sc.people.com.cn/n2/2020/0326/c379470-33904145.html'
PHOTO = 'https://m.thepaper.cn/baijiahao_10183007'
GATE = 'https://www.sohu.com/a/336835391_206222'
FRONT = (-22.,-60.75,atan2(-22.79,225.41))
BASE = .986
POD = 8.64
FLOOR = 3.2
ROOF = POD + 28*FLOOR
SIDE = (-1,1)
WARM = (1,.571,.247)
GOLD = (1,.442,.136)
COLD = (.854,.931,1)
LEAF = 54
LAWN = 53
PAVING = 55
PARCHMENT = 0xE9E2D4
DOVE = 0xCDC9C0
WHITE = 0xF5F3EA
PUTTY = 0xACA89F
BEIGE = 0xBEB19E
LAVA = 0x615A52
BRONZE = 0x87654A
SEPIA = 0x694734
DARK = 0x342F2B
GILT = 0xCEA76D
GRAPHITE = 0x35393B
GREEN = 0x5E7641
seed = random.Random(7119)

@lru_cache(maxsize=1)
def grade_data():
    # This small geographic window is sufficient to rebuild the site from
    # the released city. No temporary raster cache or GIS downloads needed.
    import rasterio
    from rasterio.windows import Window
    with rasterio.open('city/Chengdu_ground.tif') as d:
        row,col = d.index(X,N)
        w = Window(col-10,row-8,21,17)
        mat = d.window_transform(w)
        return d.read(1,window=w)-500, mat*(.5,.5), mat.a

def grade(x,y):
    block,(left,upper),step = grade_data()
    a,b = (x+X-left)/step,(upper-y-N)/step
    i,j = floor(a),floor(b)
    assert 0<=i<block.shape[1]-1 and 0<=j<block.shape[0]-1,(x,y)
    lo,hi = block[j:j+2,i:i+2]
    u,v = a-i,b-j
    val = lo[0]+(lo[1]-lo[0])*u+(hi[0]-lo[0])*v if u+v<=1 else (
        hi[1]+(hi[0]-hi[1])*(1-u)+(lo[1]-hi[1])*(1-v))
    return float(val-Z)

def frame(i):
    """Fit the mean of opposing sides, preserving the outlined envelope."""
    pts=FOOTPRINTS[i]
    x,y=PALMS[i].centroid.coords[0]
    v,w=np.diff(np.asarray(pts+[pts[0]]),axis=0).reshape(2,2,2)
    across,long=(v-w)*.5
    length,depth=np.linalg.norm(long),np.linalg.norm(across)
    return x,y,atan2(long[1],long[0]),float(length),float(depth)

class Plot(Place):
    def __init__(self,x=0,y=0,a=0):
        super().__init__(X+x,N+y,a,base=Z)
        self.tea=[]
        self.garden=Garden(self,round(100000+x*11+y*101))

    def ref(self,x,y):
        x,y=self.geo(x,y)
        return x-X,y-N

    def surface(self,x,y):
        return grade(*self.ref(x,y))

    def turn(self,x=0,y=0,a=0):
        return Plot(*self.ref(x,y),a+atan2(self.si,self.co))

    def put(self,p):
        """Join smaller local frames. UVs are per opening, not per wall."""
        p.section('')
        if not p.v:return
        self.section('')
        x,y=self.local(*p.xy)
        c=self.co*p.co+self.si*p.si
        s=self.co*p.si-self.si*p.co
        u,v,z=np.asarray(p.v,dtype='f8').T
        if getattr(p,'panels',None):
            if not hasattr(self,'panels'):self.panels=[]
            self.panels.extend([[len(self.v)+n,a,b] for n,a,b in p.panels])
        self.parts.extend([[len(self.f)+n,name]for n,name in p.parts])
        self.f.extend((np.asarray(p.f)+len(self.v)).tolist())
        self.v.extend(np.c_[x+c*u-s*v,y+s*u+c*v,z])
        self.lights.extend(p.lights)
        self.rgb.extend(p.rgb)
        self.garden.sites.extend(p.garden.sites)
        self.garden.bands.extend(p.garden.bands)
        self.tea.extend(p.tea)
        if getattr(p,'pools',None):self.pools=getattr(self,'pools',[])+p.pools

    def finish(self,g,name,oid,ids,note,links,area=0,levels=0,use='public',key=None,**kwargs):
        if self.tea:kwargs.update(teaSeats=self.tea)
        if key is None:key='2_4' if self.xy[0]<X else '3_4'
        return self.export(g,name,oid=oid,replaces=list(ids),key=key,
                           source='photo',area=area,floors=levels,use=use,
                           basis='OSM 轮廓 · 建筑设计资料与外观照片推算',
                           links=links,detailText=note,**kwargs,**self.garden.export())

def face(p,x,y,z,w,h,c,lit=BLANK,m=STONE,uv=False):
    if uv:
        if not hasattr(p,'panels'):p.panels=[]
        p.panels.append((len(p.v),0.,1.))
    p.q((x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),
        (x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5),c,lit,m)

def front(p,x,y,z,w,d,h,c,lit=BLANK,m=MARBLE):
    """Projecting edge profile, wall closes its back."""
    l,r=x-w/2,x+w/2
    u,v=z-h/2,z+h/2
    t=y-d
    p.q((l,t,u),(r,t,u),(r,t,v),(l,t,v),c,lit,m)
    p.q((l,t,v),(r,t,v),(r,y,v),(l,y,v),scaled(c,1.055),lit,m)
    p.q((r,t,u),(l,t,u),(l,y,u),(r,y,u),scaled(c,.772),lit,m)
    for a in (l,r):p.q((a,y,u),(a,t,u),(a,t,v),(a,y,v),scaled(c,.917),lit,m)

def ink(p,text,x,y,z,w,h,color=GILT,light=.35,serif=False,thick=0):
    letters(p,text,x,y,z,w,h,color,bulb(WARM,light),COPPER,thick=thick,
            style='serif' if serif else 'sans',weight=800,spacing=.131,tol=.006)

def step(p,x,y,z1,z2,width,count,run=.353):
    """Ascending along +Y. Return the far edge. All rises below 18.5 cm."""
    rise=(z2-z1)/count
    assert 0<rise<.185
    for i in range(count):
        z=z1+rise*(i+1)
        p.block(x,y+(i+.5)*run,z-(z-z1+.19)/2,width,run+.001,z-z1+.19,PUTTY,m=STONE)
        p.block(x,y+(i+.5)*run-.01,z-.021,width+.035,run+.02,.048,BEIGE,m=MARBLE)
        p.block(x,y+i*run+.025,z+.004,width-.025,.016,.004,LAVA,m=METAL)
    return y+count*run
