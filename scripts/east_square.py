"""The two forecourts are on different levels. Blend the perimeter to DEM.

Only then-current overlapping model IDs are replaced, never the ground tiles
or the road and rail network. No underground openings are cut into the DEM.
"""
from east_station import (DECK, IVORY, CAP, STEEL, LIGHT, TINT, WARM,
                          WHITE, COOL, BLUE, strip, inscription)
from placekit import (BLANK, COPPER, FOLIAGE, GLASS, LED, MARBLE, METAL, STONE,
                      bulb, scaled, cos, sin, pi, np)


# Small tree crowns and transfer facilities read as extruded buildings in CBMF.
# Explicit lists keep future changes to the neighbourhood out of the mask.
WEST_OSM = ['w1306728436','w1306728437','w1306728445','w1306728446']
WEST_COVER = [505326,505388,505526,1639175,1639182,1639262,1639283,1639292,
              1639293,1639298,1639328,1639383,1639388,1639394,1639395,1639428,
              1639433,1639437,1639444,1639446,1639468,1639470,1639471,1639514,
              1639526,1639544,1639571,1639578,1639598,1639599,1639629,1639674,
              1639688,1639695,1639716,1639990,1640024]
EAST_COVER = [505760,505894,505895,505940,505956,1638672,1638915,1638935,
              1639077,1639111]
PAVING = 0xbababc
RIM = 0x8f928e
BRASS = 0xbe8d47
JUNIPER = (0x436639,0x436647,0x4e7441,0x73834b,0x5a793d)


def clamp(t):
    return min(max(t,0.),1.)


def forecourt_height(p,x,y):
    west=x<0
    street=p.surface(x,y)+.176
    target=0 if west else DECK
    r=clamp((-x-248)/112 if west else (x-275)/54.)
    edge=clamp((abs(y)-(87 if west else 76))/20)
    return max(street,target+(street-target)*max(edge,r))


def ground(p,west):
    p.section('放坡铺地与无障碍进站中轴', MARBLE)
    # Exclude the raised wings on the east side. On the west side the terrace
    # is one storey above the paved entrance.
    domains = [(-458,-198,-108,108)] if west else [(196.5,225.3,-33.5,33.5),(225.3,329.,-97.,97.)]
    for x0,x1,y0,y1 in domains:
        xx=np.linspace(x0,x1,round((x1-x0)/6.5)+1)
        yy=np.linspace(y0,y1,round((y1-y0)/6.)+1)
        grid=[[(x,y,forecourt_height(p,x,y)) for x in xx] for y in yy]
        p.loft(grid,PAVING,bulb(WHITE,.038),MARBLE,smooth=True)
        for curve in (grid[0],grid[-1],np.asarray(grid)[:,-1],np.asarray(grid)[:,0]):
            p.loft([curve,np.asarray(curve)-(0,0,3.25)],RIM)
    s=-1 if west else 1
    xmax=456 if west else 328
    xs=np.linspace(226,xmax,38)
    for sign in (-1,1):
        for y,w,c in ((19.,.45,0x9a8e83),(21.,1.25,0xaaa19c),(32.,.19,0x747a7a),
                      (55.,1.46,0x8c827d),(55.96,.27,0x5c6360),(88.,.43,0x9b9992)):
            line=[(s*x,y*sign,forecourt_height(p,s*x,y*sign)+.039) for x in xs]
            strip(p,line,w,c,bulb(WHITE,.038),MARBLE,(0,1,0))
        # Tactile running strips continue through the open edge of each gate.
        for shift in (0.,.105,.210):
            y=(6.8+shift)*sign
            line=[(s*x,y,forecourt_height(p,s*x,y)+.051) for x in np.linspace(204,xmax,48)]
            strip(p,line,.067,0xc9a558,bulb(WARM,.055),STONE,(0,1,0))
    for x in np.arange(235,xmax,26.1):
        for sign in (-1,1):
            curve=[(s*x,sign*y,forecourt_height(p,s*x,y*sign)+.042) for y in np.linspace(19.,96.,16)]
            strip(p,curve,.51,0x90908f,bulb(WHITE,.047),MARBLE,(1,0,0))


def medallion(p,x,y,rad):
    p.section('广场同心圆拼花 · 铜色镶边', MARBLE)
    angles=np.linspace(0,2*pi,81)
    def ring(r,h):
        return [(x+r*cos(a),y+r*sin(a),forecourt_height(p,x+r*cos(a),y+r*sin(a))+h) for a in angles]
    for a,b,c,m in ((.49,.521,0x887f74,MARBLE),(.521,.641,0xd9cdc0,MARBLE),
                    (.641,.656,BRASS,COPPER),(.656,.892,0xb8a397,MARBLE),
                    (.892,.906,0x796e68,MARBLE),(.906,.989,0xcecbc3,MARBLE),
                    (.989,1.,0x88766e,MARBLE)):
        p.loft([ring(a*rad,.075),ring(b*rad,.075)],c,bulb(WHITE,.052),m,smooth=True)
    for a in angles[::2]:
        points=[]
        for r in (.656*rad,.891*rad):
            px,py=x+r*cos(a),y+r*sin(a)
            points.append((px,py,forecourt_height(p,px,py)+.114))
        strip(p,points,.146,0xe3d8cb,offsets=(sin(a),-cos(a),0.))


def paving_scroll(p,x,y,d):
    # Stylised brass inlay, traced as tapered arcs on the gently sloping plaza.
    p.section('广场两翼 · 金色卷草镶饰', COPPER)
    for j in range(6):
        scale=1.-j*.119
        curve=[]
        for t in np.linspace(0.,1.,19):
            a=(.59-1.61*t)*pi
            r=scale*(9.51-5.93*t)
            px,py=x+r*cos(a)+j*2.13,y+d*(r*sin(a)+j*.77)
            w=.13+1.03*sin(pi*t)**.78
            curve.append([(px+s*w*cos(a),py+s*d*w*sin(a),forecourt_height(p,px,py)+.11+.013*j)
                          for s in (-1,1)])
        p.loft(curve,scaled(BRASS,1-.045*j),bulb(WARM,.155),smooth=True)


def canopy(p,x,y,w,h,z,side=1):
    p.section('玻璃顶棚 · 换乘出入口', METAL)
    roof=z+h
    p.block(x,y,z+.135,9.26,w+.43,.27,RIM,bulb(WARM,.086),STONE)
    p.block(x,y,roof-.14,9.58,w+.8,.31,0x83a39f,(.125,.223,.206),GLASS)
    for s in (-1,1):
        p.block(x,y+s*w*.5,z+h*.5,8.84,.19,h,TINT,bulb(COOL,.28),GLASS)
        p.block(x,y+s*w*.5,roof,9.61,.41,.37,IVORY,bulb(WHITE,.39))
        for dx in np.linspace(-4.33,4.33,5):
            p.block(x+dx,y+s*w*.5,z+h*.5,.21,.36,h,LIGHT,bulb(WHITE,.28))
        p.block(x+s*4.48,y,roof-.46,.63,w+.72,.91,IVORY,bulb(WARM,.38))
        p.block(x+s*4.87,y,roof-.49,.16,w-.19,.72,BLUE,bulb(COOL,.083))
    p.block(x+side*4.29,y,z+h*.5,.19,w,h,0x41535b,(.028,.088,.157),GLASS)
    for yy in np.linspace(-w*.5,w*.5,max(4,round(w/1.8))):
        p.block(x,y+yy,roof+.055,9.65,.139,.17,LIGHT,bulb(WHITE,.22))
    arrow='↓  地铁' if h<5. else '↓  到达'
    inscription(p,arrow,x-side*4.978,y,roof-.483,min(w*.72,4.3),.447,-side*pi/2)
    p.luminaire(x-side*4.59,y,z+.38,5.,.68,1)


def court(p,x,y,w,h):
    """Low glazed perimeter of a transfer light well, represented at grade."""
    z=forecourt_height(p,x,y)
    p.section('换乘采光井与扶栏 · 地面轮廓', METAL)
    p.block(x,y,z+.06,w,h,.21,0x344b50,(.026,.061,.07),GLASS)
    for s in (-1,1):
        for dx,dy,wx,wy in ((w/2,0,.126,h),(0,h/2,w,.126)):
            p.block(x+dx*s,y+dy*s,z+.53,wx,wy,1.12,0x6f9394,bulb(COOL,.145),GLASS)
            p.block(x+dx*s,y+dy*s,z+1.16,wx+.051,wy+.051,.124,LIGHT,bulb(WHITE,.25))
            p.block(x+dx*s,y+dy*s,z+.124,wx+.46,wy+.46,.26,IVORY,bulb(WARM,.132),STONE)
    for xx in np.linspace(x-w/2,x+w/2,max(4,round(w/2.3))):
        p.block(xx,y,z+.221,.142,h,.16,LIGHT,bulb(WARM,.16))
    for dx in (-w/2,w/2):
        for dy in (-h/2,h/2):
            p.block(x+dx,y+dy,z+.61,.19,.19,1.22,IVORY)


def lamp(p,x,y,tall=False):
    z=forecourt_height(p,x,y)
    if tall:
        p.section('广场灯塔与青铜灯冠', METAL)
        p.revolve(x,y,[(z,.85),(z+.31,.85),(z+.51,.56),(z+6.25,.42),
                       (z+6.61,.61),(z+6.92,.95)],IVORY,bulb(WARM,.39),STONE,N=8,smooth=False)
        p.revolve(x,y,[(z+6.92,.96),(z+7.4,1.09)],CAP,bulb(WARM,2.5),LED,N=8)
        p.revolve(x,y,[(z+7.37,1.11),(z+7.61,1.19),(z+7.81,.41)],STEEL,N=8)
        p.luminaire(x,y,z+.13,9.,.68,1)
        return
    p.revolve(x,y,[(z,.204),(z+.21,.203),(z+.56,.106),(z+4.55,.083),
                   (z+4.92,.366)],0x355452,N=7,caps=False)
    p.revolve(x,y,[(z+4.91,.37),(z+5.22,.55)],CAP,bulb(WARM,3.2),LED,N=7)
    p.revolve(x,y,[(z+5.21,.58),(z+5.36,.43)],STEEL,N=7)
    p.luminaire(x,y,z+.05,7.,.42,1)


def greenery(p,x,y,w,h,n,rng):
    z=forecourt_height(p,x,y)
    p.block(x,y,z-.034,w,h,.91,0xb9afa4,bulb(WHITE,.085),STONE)
    p.block(x,y,z+.426,w-.47,h-.47,.16,0x4f723c,BLANK,FOLIAGE)
    for j in range(n):
        u=x+(j-(n-1)*.5)*w/n
        v=y+rng.uniform(-.16,.16)*h
        r=min(h*.56,w/n*.56)
        if r<2.84:
            p.ellipsoid(u,v,z+.62,r*.84,r*.76,min(1.21,r*.7),
                        rng.choice(JUNIPER),BLANK,FOLIAGE,N=7,K=4)
            continue
        r=min(r,4.55)
        height=z+2.87+.63*r
        p.pipe((u,v,z+.38),(u,v,height+.61),.189,0x594b3d,BLANK,STONE,N=6,r2=.096,caps=False)
        for k in range(3):
            a=2*pi/3*k+rng.uniform(-.48,.48)
            c=rng.choice(JUNIPER)
            p.ellipsoid(u+r*.43*cos(a),v+r*.43*sin(a),height+k*.76,
                        r*.84,r*.72,r*.65,c,BLANK,FOLIAGE,N=7,K=4)


def west(p):
    rng=np.random.default_rng(1426)
    ground(p,True)
    medallion(p,-329.,.5,34.4)
    for s in (-1,1):
        paving_scroll(p,-398.,s*8.6,s)
        paving_scroll(p,-263.,s*9.65,s)
        for x,y,w,h in ((-370.,37.,24.,14.),(-329.,49.,23.,17.),(-281.,39.,21.,13.)):
            court(p,x,s*y,w,h)
        for x,y,w,h,n in [(-332,91,148,13,14),(-389,63,56,11,7),
                          (-407,34,27,7,7),(-423,79,21,17,3),(-303,67,33,6,7),
                          (-265,57,18,4,5),(-242,39,17,5,5),(-357,66,21,5,6)]:
            greenery(p,x,s*y,w,h,n,rng)
        for x,y in ((-424,21),(-380,22),(-353,38),(-305,38),(-265,44),(-241,24)):
            lamp(p,x,s*y,True)
        for x in (-447,-403,-373,-348,-322,-296,-266,-231):
            lamp(p,x,s*76.)
        for x in (-440.,-395.,-368.,-289.,-257.,-233.):
            lamp(p,x,s*(13.6 if x==-289. else 17.4))
    # Four roof centroids and opening widths are based on OSM ways.
    for x,y,w,h in ((-238.7,-78.4,10.39,5.294),(-252.7,-72.7,15.51,4.346),
                    (-238.2,92.6,14.69,5.229),(-252.8,84.9,16.34,4.233)):
        canopy(p,x,y,w,h,forecourt_height(p,x,y))
    p.section('西广场前沿 · 石球与车挡',STONE)
    for y in np.arange(-66,69,3.8):
        if abs(y)<6.: continue
        z=forecourt_height(p,-451.,y)
        p.ellipsoid(-451.,y,z+.285,.366,.366,.355,0x85817e,N=8,K=4)


def east(p):
    rng=np.random.default_rng(5142)
    ground(p,False)
    medallion(p,269.,0.,20.4)
    for s in (-1,1):
        for x,y,w,h,n in ((262,83,57,13,7),(308,71,22,11,3),(313,39,18,8,4),
                          (275,49,16,5,4),(259,49,8,5,2),(239,65,13,7,3)):
            greenery(p,x,s*y,w,h,n,rng)
        court(p,291.,s*33.4,18.,9.)
        for x,y in ((254.,39.),(309.,59.)):
            canopy(p,x,y*s,6.7,4.15,forecourt_height(p,x,s*y),-1)
        for x in (230.,256.,281.,308.,324.):
            lamp(p,x,s*19.2)
            lamp(p,x,s*57.4)
        for x in (235.,294.,318.):
            lamp(p,x,s*30.35,True)
        # Rows of low rectangular planters leave the long sightline clear.
        for x in (238.,291.,303.):
            greenery(p,x,s*26.,8.,2.88,5,rng)
    for y in np.arange(-53.,54.,3.2):
        if abs(y)<5.5:continue
        z=forecourt_height(p,325.,y)
        p.ellipsoid(325.,y,z+.368,.42,.42,.405,0x8a8884,BLANK,STONE,N=8,K=4)
