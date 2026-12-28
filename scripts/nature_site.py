"""Shared frame for Chengdu Natural History Museum.

XY is a fitted metre frame. +x points along the forecourt toward the
south-west, +y into the museum. Elevations are above the entrance terrace.
Research and uncertainties are in research/nature.md.
"""
from math import floor, radians, degrees
from functools import lru_cache
import random
from placekit import *
from arbor import Garden
from signs import letters

X,N,Z,A = 7520.,2300.,7.06,radians(-135.246058)
PIXELS = 2.554045805
PIVOT = (1137.987,625.204)
SKIN,ROOF,CASCADE,PAVE,CURTAIN = 118,119,120,121,122
LEAF,TURF,MIRROR = 54,53,50
WHITE = 0xEEEDE6
RIM = 0xDBDAD2
WALL = 0xCECFCB
PEARL = 0xA6ACAA
STEEL = 0x6C7577
DARK = 0x2E373B
BASALT = 0x3B3D40
FLOOR = 0xBFB9B0
COOL = 0x7D9EA4
MULL = 0x363E40
BRASS = 0xAC8860
HONEY = (1,.642,.31)
ICE = (.789,.914,1.)
LINK = 'https://pcparch.com/zh/work/chengdu-museum-of-natural-history'
PLANS = 'https://www.gooood.cn/chengdu-natural-history-museum-by-pelli-clarke-partners-and-cswadi.htm'
VIEWS = 'https://www.archiposition.com/items/20230221020313'
SOURCES = [LINK,PLANS,VIEWS]

# OSM building outlines in Chengdu Online metres. The six polygons
# constrain location, orientation and maximum plan extents. Roof ridges
# and the lower footprint are independent interpretations of the drawings.
OUTLINES = {
 26:[(7436.16,2270.79),(7441.10,2261.39),(7471.62,2246.23),(7476.98,2264.02),(7483.35,2279.68),(7505.20,2305.92),(7480.73,2308.56),(7473.03,2308.17)],
 27:[(7482.38,2246.61),(7490.16,2243.28),(7522.47,2236.15),(7524.93,2244.97),(7535.10,2303.07),(7513.25,2303.73),(7491.30,2276.72),(7485.55,2259.25)],
 28:[(7530.76,2232.54),(7568.52,2238.93),(7575.75,2287.94),(7573.18,2294.42),(7569.93,2302.10),(7563.04,2299.86),(7538.76,2301.19),(7531.33,2243.81)],
 29:[(7529.62,2319.60),(7565.56,2314.67),(7569.34,2315.10),(7571.37,2320.17),(7566.11,2364.31),(7557.83,2364.97),(7551.14,2365.70),(7542.59,2347.27)],
 30:[(7484.94,2329.78),(7485.32,2321.22),(7520.69,2320.19),(7541.43,2364.79),(7527.69,2368.67),(7522.10,2370.28),(7495.58,2348.76),(7491.72,2341.87)],
 31:[(7531.09,2375.58),(7533.05,2373.81),(7558.33,2368.08),(7563.78,2368.69),(7564.86,2376.91),(7564.70,2379.09),(7563.69,2400.51),(7560.77,2404.54),(7554.50,2404.24),(7551.21,2401.37),(7532.98,2382.52)]}
BRIDGE = [(7557.83,2364.97),(7566.11,2364.31),(7571.37,2320.17),
          (7569.34,2315.10),(7565.56,2314.67),(7565.57,2304.11),
          (7569.93,2302.10),(7573.18,2294.42),(7578.19,2295.47),
          (7575.21,2360.07),(7569.94,2376.89),(7564.86,2376.91),
          (7563.78,2368.69),(7558.33,2368.08)]
POOL = [(7565.20,2401.20),(7569.40,2379.30),(7542.50,2382.0),
        (7507.10,2345.90),(7497.10,2350.10),(7496.0,2356.30),(7534.40,2405.)]

def osm(i):return 'r179221'+str(i)

def plan(px,py,z=None):
    """Fitted local coordinates of a control point in the published roof plan."""
    x,y=(px-PIVOT[0])/PIXELS,(PIVOT[1]-py)/PIXELS
    return (x,y) if z is None else (x,y,z)

def pts(arr):return [plan(*p) for p in arr]

def pt(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def at(p,h):return (p[0],p[1],h)

def shifted(p,x=0,y=0,h=0):return (p[0]+x,p[1]+y,p[2]+h)

def around(line):return zip(line,line[1:]+line[:1])

def dist(a,b):return hypot(a[0]-b[0],a[1]-b[1])

def edges(a,b):
    n=dist(a,b)
    co,si=(b[0]-a[0])/n,(b[1]-a[1])/n
    def q(u,v,h):return (a[0]+co*u-si*v,a[1]+si*u+co*v,h)
    return n,atan2(si,co),q

@lru_cache(maxsize=1)
def terrain():
    import rasterio
    from rasterio.windows import Window
    # Same vertices and triangle split as the city's near ground. Keep the
    # rebuild self-contained even without the intermediate raster caches.
    with rasterio.open('city/Chengdu_ground.tif') as r:
        j,i=r.index(X,N)
        area=Window(i-14,j-14,29,29)
        mat=r.window_transform(area)
        return r.read(1,window=area)-500,mat*(.5,.5),mat.a

def grade(u,v):
    x=X+u*cos(A)-v*sin(A)
    y=N+u*sin(A)+v*cos(A)
    grid,(x0,y0),step=terrain()
    a,b=(x-x0)/step,(y0-y)/step
    i,j=floor(a),floor(b)
    assert 0<=i<grid.shape[1]-1 and 0<=j<grid.shape[0]-1,(u,v)
    a-=i;b-=j
    l,r=grid[j:j+2,i:i+2]
    p=l[0]+(l[1]-l[0])*a+(r[0]-l[0])*b if a+b<=1 else (
        r[1]+(r[0]-r[1])*(1-a)+(l[1]-r[1])*(1-b))
    return float(p-Z)

class Site(Place):
    def __init__(self):
        super().__init__(X,N,A,base=Z)
        self.film=[]
        self.garden=Garden(self,91981)

    def surface(self,x,y):return grade(x,y)
    def reflection(self,x,y,z):
        east,north=self.geo(x,y)
        return [round(east,3),round(-north,3),round(self.elev+z,4)]

    def tex(self,points,uv,col,mat,params=None):
        assert len(uv)==len(points) and len(points) in (3,4)
        start=self.extend(points,col,BLANK,mat)
        for j,(u,v) in enumerate(uv):
            assert 0<=u<=128 and 0<=v<=64,(u,v,mat)
            self.film.append((start+j,round(u/128*65535),round(v/64*65535)))
            if params:
                a,b,c=params[j]
                assert 0<=a<=1 and 0<=b<=1 and 0<=c<=1
                self.lights[start+j]=(8*a*a,8*b*b,8*c*c,mat)
        self.f.append((start,start+1,start+2))
        if len(uv)==4:self.f.append((start,start+2,start+3))

    def submit(self,g,name,span=255,**kwargs):
        assert len(self.v)==len(self.rgb)==len(self.lights)
        if self.garden.sites or self.garden.bands:kwargs.update(self.garden.export())
        count=self.export(g,name,span,**kwargs)
        if self.film:
            uv=np.zeros((len(self.v),2),'u2')
            seq=np.asarray(self.film)
            uv[seq[:,0]]=seq[:,1:]
            attr=g.j['meshes'][-1]['primitives'][0]['attributes']
            assert 'TEXCOORD_0' not in attr
            attr['TEXCOORD_0']=g.acc(uv,norm=True)
        return count

    def glass(self,a,b,c,d,pitch=1.62,shade=COOL,light=.063,thick=.095,fins=False,
              rows=(),vertical=True,frame=STEEL,seed=1,mat=GLASS):
        """Glazed bay from two sills a,b and respective headers d,c."""
        n=max(1,round((dist(a,b)+dist(c,d))*.5/pitch))
        rng=random.Random(seed+n)
        posts=[(pt(a,b,i/n),pt(d,c,i/n)) for i in range(n+1)]
        levels=[0,*rows,1]
        for i,((p,P),(q,Q)) in enumerate(zip(posts,posts[1:])):
            e=rng.uniform(.89,1.1)
            for lo,hi in zip(levels,levels[1:]):
                self.q(pt(p,P,lo),pt(q,Q,lo),pt(q,Q,hi),pt(p,P,hi),
                       scaled(shade,e),bulb(HONEY,light*e),mat)
        if fins:
            normal=unit(np.array([b[1]-a[1],a[0]-b[0],0]))*.295
        for i,(s,t) in enumerate(posts):
            if vertical:
                self.beam(s,t,thick*(1.6 if i in (0,n) else 1),thick*1.23,frame,m=METAL)
            if fins:
                self.q(s,t,t+normal,s+normal,PEARL,bulb(ICE,.013),METAL)
                self.beam(s+normal,t+normal,.039,.041,DARK,m=METAL)
        for f in levels:
            self.beam(pt(a,d,f),pt(b,c,f),thick*1.3,thick,frame,m=METAL)

# The axial public hall is oblique to the forecourt.
HALL=atan2(.65,.76)
def h(u,v,z=0):
    return 4+u*cos(HALL)-v*sin(HALL),-25+u*sin(HALL)+v*cos(HALL),z

def deck(p,u,v,w,d,level,thick,col,m=METAL,lit=BLANK):
    p.block(*h(u,v,level-thick/2),w,d,thick,col,lit,m,a=HALL)
