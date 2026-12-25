"""Building kit for Wuhou Shrine. Local +Y runs north along the shrine axis.
Dimensions are metres. See research/wuhou.md for provenance and assumptions.
"""
import random
from placekit import *
from arbor import Garden
from signs import letters
from xieshan import roof

AXIS = atan2(-.047, 1)
GATE = Place(-1573.96,-1409.24,AXIS)
REPORT = 'https://wuhouci.net.cn/ycdc_list_Detail?id=665250334087581696'
GUIDE = 'https://wuhouci.net.cn/map'
FACADE = 'https://en.wuhouci.net.cn/about'
JINLI = 'https://www.wuhouci.net.cn/about-events/655678359333769216'
BRICK=51
SHADE=52
TURF=53
LEAF=54
WARM=(1,.414,.108)
BROWN=0x48271D
DARK=0x311F1B
TIMBER=0x69402C
RED=0x9D3C30
OXIDE=0x812A22
LACQUER=0x621E18
GOLD=0xF2C265
BRASS=0xA67B40
BLACK=0x251D17
SLATE=0x4A5052
TILE=0x343A3D
SPINE=0x60625D
ASH=0x8C8980
STONE_C=0x9B988C
PALE=0xBBB5A7
SIDE=(-1,1)
seed=random.Random(85487)

class Site(Place):
    def __init__(self,x=0,y=0,a=0):
        super().__init__(*GATE.geo(x,y),AXIS+a)
        self.garden=Garden(self,round(22153+3*x+43*y))
        self.tea=[]

    def absorb(self,p):
        """Join an accurately oriented wing to the same source footprint."""
        p.section('')
        x,y=self.local(*p.xy)
        a=self.co*p.co+self.si*p.si
        b=self.co*p.si-self.si*p.co
        u,v,z=np.array(p.v).T
        self.section('')
        self.parts.extend([[len(self.f)+n,name] for n,name in p.parts])
        self.f.extend((np.asarray(p.f)+len(self.v)).tolist())
        self.v.extend(np.c_[x+a*u-b*v,y+b*u+a*v,z+p.elev-self.elev])
        self.lights.extend(p.lights)
        self.rgb.extend(p.rgb)
        self.garden.sites.extend(p.garden.sites)
        self.garden.bands.extend(p.garden.bands)
        self.tea.extend(p.tea)
        if getattr(p,'pools',None):self.pools=getattr(self,'pools',[])+p.pools

    def finish(self,m,name,ids,area,note,extra=(),floors=1,road=None):
        urls=[REPORT,GUIDE,*extra] if JINLI not in extra else list(extra)
        urls+=['https://www.openstreetmap.org/way/'+oid[1:] for oid in ids if oid[0]=='w']
        kwargs=self.garden.export()
        if self.tea:kwargs['teaSeats']=self.tea
        if road:
            x,y,w,d=road
            kwargs['roadspace']=[*self.geo(x,y),w/2,d/2,self.co,self.si]
        return self.export(m,name,oid=ids[0],replaces=list(ids),key='0_0',source='photo',
                           area=area,floors=floors,use='public',basis='地图轮廓 · 馆方资料及照片推算',
                           links=urls,detailText=note,**kwargs)

def quad(p,x,y,z,w,h,color,lit=BLANK,mat=WOOD):
    p.q((x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),(x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5),color,lit,mat)

def ink(p,text,x,y,z,w,h,color=GOLD,light=.59,space=.138):
    letters(p,text,x,y,z,w,h,color,bulb(WARM,light),COPPER,thick=0,style='serif',weight=800,spacing=space,tol=.005)

def plaque(p,text,x,y,z,w,h,frame=BRASS,base=BLACK,rtl=True):
    p.block(x,y,z,w,.155,h,frame,bulb(WARM,.125),WOOD)
    p.block(x,y-.082,z,w-.07,.052,h-.072,base,bulb(WARM,.022),WOOD)
    for s in SIDE:
        p.block(x,y-.114,z+s*(h/2-.087),w-.17,.015,.022,frame,bulb(WARM,.19),COPPER)
        p.block(x+s*(w/2-.09),y-.114,z,.02,.016,h-.176,frame,bulb(WARM,.19),COPPER)
    ink(p,text[::-1] if rtl else text,x,y-.12,z,w-.55,h*.73)

def couplet(p,text,x,y,z,w,h,bg=BLACK,col=GOLD):
    p.block(x,y,z,w,.087,h,bg,bulb(WARM,.042),WOOD)
    a=min(w*.735,h/(len(text)+.4)*.84)
    for i,ch in enumerate(text):
        ink(p,ch,x,y-.06,z+h*.468*(1-(2*i+1)/len(text)),a,a,col,.325 if rgb(col)[0]>132 else .015)

def step(p,x,y,z1,z2,width,s=-1,n=4,length=.435):
    """Outside stair from ground z1 to z2 at platform edge y. Risers under 0.2 m."""
    assert z2>z1 and (z2-z1)/n<.2
    for i in range(n):
        top=z2-(z2-z1)*(i+1)/(n+1)
        yy=y+s*length*(i+.5)
        p.block(x,yy,(z1-.28+top)/2,width,length+.004,top-z1+.28,ASH,m=STONE)
        p.block(x,yy,top-.041,width+.036,length+.046,.083,scaled(STONE_C,1.04-i*.013),m=STONE)
    for e in SIDE:
        a=x+e*(width*.5+.165)
        p.beam((a,y,z2+.105),(a,y+s*n*length,z1+.123),.32,.23,STONE_C,m=STONE)

def post(p,x,y,z,h,r=.205,c=BROWN,simple=False):
    if simple:
        p.block(x,y,z+.16,r*2.5,r*2.5,.32,ASH,m=STONE)
        p.pipe((x,y,z+.295),(x,y,z+h),r,c,bulb(WARM,.02),WOOD,N=8,caps=False)
    else:
        p.block(x,y,z+.087,r*3.1,r*3.1,.174,STONE_C,m=STONE)
        p.revolve(x,y,[(z+.17,r*1.4),(z+.22,r*1.4),(z+.254,r*1.19),(z+.32,r*1.34),
                       (z+.41,r*1.1),(z+.445,r*1.08)],ASH,m=STONE,N=10,caps=False)
        p.pipe((x,y,z+.415),(x,y,z+h),r,c,bulb(WARM,.025),WOOD,N=12,r2=r*.923,caps=False)
        for a in (.46,h-.33):
            p.pipe((x,y,z+a),(x,y,z+a+.053),r*1.05,LACQUER,m=WOOD,N=10,caps=False)

def brace(p,x,y,z,s=-1,w=.78):
    # Stacked corbels, a diagonal knee and curved ends of the transverse members.
    p.block(x,y,z-.124,.48,.51,.29,BROWN,m=WOOD)
    p.block(x,y+s*.1,z+.066,1.02,.76,.14,TIMBER,bulb(WARM,.055),WOOD)
    p.block(x,y+s*w*.375,z+.219,.27,w+.55,.18,DARK,m=WOOD)
    p.beam((x,y,z-.65),(x,y+s*w,z+.142),.145,.18,TIMBER,m=WOOD)
    for e in SIDE:
        p.beam((x+e*.192,y,z-.33),(x+e*.733,y,z+.043),.167,.167,BROWN,m=WOOD)
        p.block(x+e*.67,y,z+.071,.31,.28,.113,TIMBER,m=WOOD)

def grille(p,x,y,z,w,h,warmlight=.123,detail=True,wood=BROWN):
    """Bay of timber doors. Flat fine rails keep walk-collision costs down."""
    p.block(x,y,z+h/2,w,.12,h,wood,bulb(WARM,.025),WOOD)
    n=max(1,round(w/.84))
    d=w/n
    for k in range(n):
        xx=x-w*.5+(k+.5)*d
        quad(p,xx,y-.066,z+h*.213,d-.096,h*.303,DARK,bulb(WARM,.015))
        quad(p,xx,y-.077,z+h*.212,d-.163,h*.266,TIMBER,bulb(WARM,.036))
        quad(p,xx,y-.079,z+h*.69,d-.10,h*.531,0x423733,bulb(WARM,warmlight),SHADE)
        if detail:
            for i in (-.244,0,.244):quad(p,xx+d*i,y-.091,z+h*.69,.028,h*.536,wood)
            for i in range(1,7):quad(p,xx,y-.096,z+h*(.424+.532*i/7),d-.097,.032,wood)
            for i in (.456,.927):
                quad(p,xx,y-.101,z+h*i,d-.099,.038,TIMBER)
    for i in (.04,.39,.982):
        p.block(x,y-.075,z+h*i,w,.084,.077,wood,bulb(WARM,.024),WOOD)

def pitched(p,x,y,z,w,d,rise,detail=1,wall=None,tone=TILE):
    """Straight hard-gable eaves with curved tile courses and a separate ridge.
    z is the drip edge, not the roof plate.
    """
    n=7 if detail else 4
    ts=np.linspace(0,1,n+1)
    for s in SIDE:
        def pt(u,t,add=0):
            return (x+u,y+s*d*.5*t,z+rise*max(0,1-t)**1.49+add)
        for a,b in zip(ts,ts[1:]):
            p.q(pt(-w/2,a),pt(w/2,a),pt(w/2,b),pt(-w/2,b),tone,bulb(WARM,.025+.066*b**4),CERAMIC)
            p.q(pt(-w/2,a,-.183),pt(w/2,a,-.183),pt(w/2,b,-.183),pt(-w/2,b,-.183),DARK,bulb(WARM,.045),WOOD)
            for e in SIDE:
                u=e*w/2
                p.q(pt(u,a),pt(u,b),pt(u,b,-.2),pt(u,a,-.2),SLATE,m=CERAMIC)
                if wall:
                    u-=e*.26
                    p.q(pt(u,a,-.15),pt(u,b,-.15),(x+u,y+s*d*.5*b,z-.4),(x+u,y+s*d*.5*a,z-.4),wall,m=BRICK)
        count=round(w/(.213 if detail>1 else .261 if detail else .452))
        for i,u in enumerate(np.linspace(-w/2+.09,w/2-.09,count)):
            col=scaled(SPINE,seed.uniform(.81,1.08))
            a=np.array([[pt(u-.063,t,.005),pt(u,t,.061),pt(u+.063,t,.005)] for t in ts])
            p.loft(a,col,bulb(WARM,.037),CERAMIC,True)
            if detail:
                if i%2==0:
                    p.beam(pt(u,.682,-.232),pt(u,1.011,-.23),.115,.124,TIMBER,bulb(WARM,.048),WOOD)
                X,Y,Z=pt(u,1.01)
                if detail>1:
                    p.pipe((X,Y-s*.111,Z),(X,Y+s*.042,Z),.086,SLATE,bulb(WARM,.106),CERAMIC,N=7)
        yy=y+s*d*.5
        p.block(x,yy,z-.085,w+.037,.123,.194,SLATE,bulb(WARM,.071),CERAMIC)
        p.block(x,yy-s*.074,z-.277,w+.053,.166,.143,BROWN,bulb(WARM,.064),WOOD)
        if detail:
            p.block(x,yy-s*.127,z-.354,w+.055,.184,.041,TIMBER,bulb(WARM,.159),WOOD)
            for e in SIDE:p.strip([pt(e*(w/2-.033),t,.065) for t in ts],.182,.144,SPINE,m=CERAMIC)
    p.block(x,y,z+rise+.121,w+.17,.346,.366,SLATE,bulb(WARM,.035),BRICK)
    p.block(x,y,z+rise+.334,w+.25,.493,.108,SPINE,bulb(WARM,.073),CERAMIC)
    for e in SIDE:
        u=x+e*w*.5
        p.strip([(u-e*.732,y,z+rise+.347),(u,y,z+rise+.427),(u+e*.234,y,z+rise+.658)],.342,.152,SPINE,bulb(WARM,.075),CERAMIC)

def glow(p,x,y,z,s=1,rad=4):
    # Individual ribs are darker than the centre of the silk shade.
    p.pipe((x,y,z+.201*s),(x,y,z+.59*s),.015*s,DARK,m=WOOD,N=5)
    n=14
    profile=[(-.239,.12),(-.158,.223),(0,.266),(.158,.223),(.239,.12)]
    p.revolve(x,y,[(z+s*h,r*s)for h,r in profile],0xBC291C,BLANK,WOOD,N=n,caps=False)
    for i,(h,r) in enumerate(profile):
        for j in range(n+1):
            pos=(i-len(profile))*(n+1)+j
            power=(.374 if j%2 else .631)+.666*(1-(h/.239)**2)
            p.lights[pos]=(power,.071*power,.012*power,WOOD)
    for e in SIDE:
        p.revolve(x,y,[(z+s*e*.22,.132*s),(z+s*e*.277,.141*s)],BRASS,(.321,.096,.012),COPPER,N=8)
    p.pipe((x,y,z-.257*s),(x,y,z-.492*s),.036*s,0xB17829,(.324,.093,.01),WOOD,N=5,r2=.056*s)
    if rad:p.luminaire(x,y,z,rad,.51*s,0)
