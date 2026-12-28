"""Shared metric frame and terrain beneath Du Fu's cottage, Chengdu.

The five-gate axis points roughly along positive local Y. Horizontal control
comes from OpenStreetMap. Ground units are metres above the game's 500 m
datum. The site does not modify a single terrain or road tile.
"""
from functools import lru_cache
from math import floor,radians,degrees
import random
from placekit import *
from arbor import Garden
from signs import lettering
from caotang_data import X,N,TURN,BUILDINGS,STOCK,WALKS,BOUNDS,GROUND_MM,ORIGIN,SPACING

A=radians(TURN);CO,SI=cos(A),sin(A)
BASE=8.
BRICK=51;SHADE=52;TURF=53;LEAF=54;PAVE=55;POND=50
BLACK=0x252423;SLATE=0x3E4646;RIDGE=0x616563;INK=0x222620
WOODEN=0x68422C;WALNUT=0x482E22;CHEST=0x80533A;TEAK=0x956638
TEA=0xE6C486;GOLD=0xD8A24D;IVORY=0xEEE4CC;CHALK=0xECE9DC
PLASTER=0xD8D0BA;BASEMENT=0x706E62;ROCK=0x928D80;PATH=0xA49C8B
DAN=0x933D31;WINE=0x662D24;BLOOD=0x8C3023;CINNABAR=0xAF4735
BRONZE=0x574436;HONEY=(1.,.53,.186);WARM=(1.,.78,.51)
JADE=0x304E40;PINE=0x424F33;MOSS=0x677047
FOLIAGE_COLS=[0x34472A,0x4B693B,0x405729,0x537035,0x6D8139]
SIGNS=[0xC3A668,0xDDC595,0xF3E2BF]
SIDES=(-1,1)
MAP='https://www.cddfct.cn/go-c23.htm'
ASSEMBLY='https://m.fx361.com/news/2018/1009/4351907.html'
RESTORE='https://cbgc.scol.com.cn/news/4651794'
def museum(k):return f'https://www.cddfct.cn/go-a{k}.htm'
def way(k):return 'https://www.openstreetmap.org/way/'+str(k)
def en(x,y):return X+x*CO-y*SI,N+x*SI+y*CO
def world(x,y,z):return [round(k,4) for k in (*en(x,y),BASE+z)]
def at(v,z):return (v[0],v[1],z)
def move(v,x=0,y=0,z=0):return (v[0]+x,v[1]+y,v[2]+z)
def lerp(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
def pairs(seq):return zip(seq,seq[1:])
def ring(seq):return zip(seq,seq[1:]+seq[:1])
def dist(a,b):return hypot(a[0]-b[0],a[1]-b[1])
def ortho(a,b):
    d=dist(a,b)
    return ((b[0]-a[0])/d,(b[1]-a[1])/d)
def segment(a,b):
    u,v=ortho(a,b)
    return Frame((a[0]+b[0])/2,(a[1]+b[1])/2,dist(a,b),0.,atan2(v,u))

def ground(x,y):
    e,n=en(x,y)
    a,b=(e-ORIGIN[0])/SPACING,(ORIGIN[1]-n)/SPACING
    i,j=floor(a),floor(b)
    assert 0<=i<len(GROUND_MM[0])-1 and 0<=j<len(GROUND_MM)-1,(x,y)
    a-=i;b-=j
    l=GROUND_MM[j];r=GROUND_MM[j+1]
    z=l[i]+(l[i+1]-l[i])*a+(r[i]-l[i])*b if a+b<=1 else (
        r[i+1]+(r[i]-r[i+1])*(1-a)+(l[i+1]-r[i+1])*(1-b))
    return z*.001-BASE

class Frame:
    """Orientation of a measured wall or a gate, with deltas in metres."""
    def __init__(self,x,y,w,d,a=0.):
        self.x=x;self.y=y;self.w=w;self.d=d;self.a=a
        self.c=cos(a);self.s=sin(a)
    def __call__(self,u=0,v=0,z=0):
        return self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,z
    def xy(self,*args):return self(*args)[:2]
    def relative(self,x,y):
        dx=x-self.x;dy=y-self.y
        return dx*self.c+dy*self.s,dy*self.c-dx*self.s
    def polygon(self,extra=.0):
        u=self.w*.5+extra;v=self.d*.5+extra
        return sh.Polygon([self.xy(x,y) for x,y in ((-u,-v),(u,-v),(u,v),(-u,v))])
    def offset(self,u=0.,v=0.,a=0.,w=None,d=None):
        return Frame(*self.xy(u,v),self.w if w is None else w,self.d if d is None else d,self.a+a)
    def plate(self,p,u,v,z,w,d,height,col,m=WOOD,lit=BLANK):
        p.block(*self(u,v,z),w,d,height,col,lit,m,a=self.a)
    def floor(self,p,u,v,z,w,d,depth,col,m=STONE):
        self.plate(p,u,v,z-depth*.5,w,d,depth,col,m)
    def beam(self,p,a,b,width,depth,col,m=WOOD,lit=BLANK):
        p.beam(self(*a),self(*b),width,depth,col,lit,m)
    def plaque(self,p,text,u,v,z,w,t,colour=GOLD,vertical=False,lit=.0,weight=620):
        # Extruded plaques use independent front faces for the lettering.
        def line(s,x,y,width,height):
            ink=lettering(s,width,height,.012,'serif',weight,max(.0023,min(.009,height*.013)))
            for row,faces in triangulate(ink):
                p.mesh([self(x+a,v,y+b) for a,b in row],faces,colour,bulb(HONEY,lit),m=WOOD)
        if vertical:
            gap=t/len(text)
            for i,s in enumerate(text):line(s,u,z+(len(text)*.5-.5-i)*gap,w,gap*.819)
        else:line(text,u,z,w,t)

def fit(poly):
    pts=list(sh.oriented_envelope(poly).exterior.coords)[:4]
    a,b=max(ring(pts),key=lambda item:dist(*item))
    dx,dy=ortho(a,b)
    if dx<0:dx=-dx;dy=-dy
    if abs(dx)<.09 and dy<0:dx=-dx;dy=-dy
    width=dist(a,b)
    return Frame(*np.mean(pts,axis=0),width,sh.oriented_envelope(poly).area/width,atan2(dy,dx))

@lru_cache(maxsize=None)
def frame(k):
    pts=BUILDINGS[k][1] if k in BUILDINGS else STOCK[k]
    return fit(sh.Polygon(pts))

def zbase(f,dz=.38):
    return round(max(ground(*xy) for xy in sh.get_coordinates(sh.segmentize(f.polygon(),5)))+dz,3)

# Building thresholds sit on shallow landscaped plateaux. The upper surface
# is computed everywhere, including beneath bridges, court slabs and grass.
FRONT=486544169;SHADOW=486544217;DAXIE=486536890;SHI=486569631
CHAI=486536181;GONG=486068053;BEI=486538627;HUT=486538736
MAIN=Frame(0,-15.7,38.6,41.6)
MARK=Frame(-1.,42.95,21.,27.5)
HOUSE=frame(HUT)
PAV=frame(BEI)
LEVELS={key:zbase(frame(key)) for key in BUILDINGS}
LEVELS.update({key:zbase(frame(key)) for key in STOCK})
for k in (DAXIE,SHI,486570095,486570449):LEVELS[k]=zbase(MAIN,.411)
for k in (CHAI,GONG,486536701):LEVELS[k]=zbase(MARK,.395)
LEVELS[486573143]=LEVELS[SHI]
LEVELS[BEI]=zbase(PAV,.662)
LEVELS[HUT]=zbase(HOUSE,.582)
PRIMARY={FRONT,SHADOW,DAXIE,SHI,CHAI,GONG,BEI,HUT,486570095,486570449}
# Height blending tapers into the urban surface, preserving absolute floor
# heights and keeping all approaches within the existing walker's step cap.
PADS=[]
def pad(f,z):
    PADS.append((f.x,f.y,f.c,f.s,f.w*.5+.75,f.d*.5+.75,z))
pad(MAIN,LEVELS[SHI]-.162)
pad(MARK,LEVELS[GONG]-.151)
for k in (FRONT,SHADOW,CHAI,BEI,HUT,486536534,486536701,486574317,486572606,486573143):
    pad(frame(k),LEVELS[k]-(.45 if k==BEI else .31 if k==HUT else .16))

@lru_cache(maxsize=44000)
def grade(x,y):
    t=ground(x,y)+.197
    for a,b,c,s,u,v,z in PADS:
        dx=x-a;dy=y-b
        width=max(0.,abs(dx*c+dy*s)-u)
        depth=max(0.,abs(dy*c-dx*s)-v)
        t=max(t,z-.182*hypot(width,depth))
    # Both arms of the entry fork meet the city pavement. Keep a small
    # lip here because the independent walkable district resamples the
    # old road surface lower than the city does at the eastern entrance.
    if x< -5. and y< -87.:
        curb=ground(x,y)+.117+.121*max(.0,x+10.41)+.067*max(.0,y+95.816)
        t=min(t,curb)
    if .0<x<19. and y< -90.:
        edge=max(0.,abs(x-8.665)-3.795)
        curb=ground(x,y)+.066+.077*max(.0,y+95.118)+.101*edge
        t=min(t,curb)
    return t

class PlaceSite(Place):
    def __init__(self,seed=762):
        super().__init__(X,N,A,base=BASE)
        self.garden=Garden(self,seed)
        self.random=random.Random(seed)
    def surface(self,x,y):return grade(x,y)
    def done(self,g,name,keys,links,note,**extras):
        if self.garden.sites or self.garden.bands:extras.update(self.garden.export())
        masks=[('w' if k in BUILDINGS else 'c')+str(k) for k in keys]
        sources=[way(k) for k in keys if k in BUILDINGS]
        return self.export(g,name,291,replaces=masks,sources=[*links,*sources],estimate=note,**extras)
