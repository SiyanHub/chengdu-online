"""Fittings in the free circulation area, interpreted from lobby photographs.
The lift and the flight of stairs are static. No exhibit content or private
areas are represented.
"""
from nature_site import *

INK=0x252A2C
CLOUD=0xE8E4D9
GRILLE=0xADB6B4
SEAT=0xA0724D
BARK=0x604B37
PINES=(0x445838,0x496537,0x547240,0x597545,0x4F6633)
LEAVES=(0x547533,0x648542,0x76924D,0x405D3A,0x74944F)

def plant(p,x,y,z,scale=.86,form=0):
    """Folded blades or a pruned tree in a double-lipped pot."""
    rng=random.Random(round((x+y)*2923))
    s=scale
    def P(u,v,h):return x+s*u,y+s*v,z+s*h
    def rim(low,high,col):
        p.revolve(x,y,[(z+s*h,s*r) for h,r in (low,high)],col,m=CERAMIC,N=11)
    rim((-.01,.198),(.16,.224),DARK)
    rim((.075,.217),(.483,.284),CLOUD)
    rim((.459,.292),(.498,.293),RIM)
    rim((.498,.259),(.503,.26),0x453830)
    if form:
        path=[P(0,0,.499),P(.051,.052,.814),P(-.096,.063,1.083),P(.049,.059,1.337),P(-.056,0,1.581)]
        for k,(a,b) in enumerate(zip(path,path[1:])):
            p.pipe(a,b,s*(.043-.006*k),BARK,m=WOOD,N=6,caps=False)
        for j in range(8):
            ang=2.39996*j
            r=(.42-.039*j)*rng.uniform(.78,1.097)
            tip=P(r*cos(ang),r*sin(ang),.906+j*.101)
            base=path[j//2+1]
            p.pipe(base,tip,.022*s,BARK,m=WOOD,N=5,r2=.016*s,caps=False)
            radius=s*rng.uniform(.23,.324)
            for i in range(4):
                k=2.39996*i
                q=tip if i==0 else shifted(tip,.183*s*cos(k),.153*s*sin(k),s*rng.uniform(-.023,.048))
                w=radius if i==0 else .61*radius
                p.ellipsoid(*q,w,w*.93,w*.52,rng.choice(PINES),m=LEAF,N=6,K=4)
    else:
        for i in range(26):
            a=i*2.39996;u,v=cos(a),sin(a)
            r=rng.uniform(.267,.59);high=rng.uniform(.47,.68)+.47-r
            h=high+.493
            o=P(r*u*.18,r*v*.18,.497)
            t=P(u*r,v*r,h-.086)
            m=P(u*r*.691,v*r*.691,h)
            w=s*rng.uniform(.037,.072)
            for sign in (-1,1):
                p.q(o,shifted(m,v*w*sign,-u*w*sign,-.03*s),t,m,rng.choice(LEAVES),m=LEAF)

def pots(p):
    p.section('入口盆景和指引屏',CERAMIC)
    for x,y,r,t in [(-1.03,-32.2,1.42,1),(16.30,-28.05,1.62,1),
                    (17.22,-29.11,1.02,0),(15.33,-27.82,.883,0),
                    (-7.1,-51.086,.977,0),(-5.84,-51.086,.976,0)]:
        plant(p,x,y,0,r,t)
    # Narrow black display mounted flush to the inclined return. No invented
    # operating times or programme on either of the two public screens.
    a,b=(15.71,-25.651,0.),(19.67,-30.079,0.)
    for offset,w,c in ((.0,.092,STEEL),(-.071,.082,INK)):
        p.beam(shifted(a,offset,offset,3.87),shifted(b,offset,offset,3.87),w,2.608,c,m=METAL)

def desk(p):
    p.section('综合服务台 · 折面石台与信息屏',MARBLE)
    deck(p,-10.421,23.19,.46,8.41,10.14,10.14,WALL,m=MARBLE)
    deck(p,-10.154,23.39,.096,6.987,5.29,3.14,INK)
    deck(p,-10.091,23.39,.061,6.836,5.207,2.975,0x252627)
    deck(p,-10.18,23.24,.122,8.31,.131,.131,STEEL)
    # Dark recessed base and a folded stone face that opens to the lobby.
    a,b,c,d=[h(u,v,.076) for u,v in [(-9.966,19.48),(-7.184,20.35),(-7.363,24.21),(-9.966,24.77)]]
    A,B,C,D=[h(u,v,1.062) for u,v in [(-9.966,19.18),(-6.83,20.12),(-7.041,24.491),(-9.966,25.091)]]
    for j,((v,w),(t,u)) in enumerate(zip(around([a,b,c,d]),around([A,B,C,D]))):
        f=pt(v,t,.601 if j%2==0 else .121)
        g=pt(w,u,.122 if j%2==0 else .601)
        p.q(v,w,g,f,0x39373A,m=METAL)
        p.tri(f,g,t,0xD1CCC3,m=MARBLE)
        p.tri(t,g,u,CLOUD,m=MARBLE)
        p.q(at(v,-.01),at(w,-.01),w,v,DARK,m=METAL)
        p.beam(t,u,.042,.031,RIM,m=METAL)
    p.q(A,B,C,D,WHITE,m=MARBLE)
    plant(p,*h(-9.60,19.777,1.064),.51)
    plant(p,*h(-8.29,24.478,1.064),.43)
    deck(p,-7.41,22.087,.159,.77,1.464,.411,INK)
    deck(p,-7.322,22.087,.035,.79,1.399,.052,STEEL)
    # Standing monitor with the angular shape of the reception counter.
    for i in range(2):
        u,v=-9.491+.721*i,18.613
        deck(p,u,v,.513,.49,.067,.07,STEEL)
        deck(p,u,v,.082,.078,.942,.89,MULL)
        deck(p,u,v,.599,.102,1.242,.49,INK)
        deck(p,u,v-.059,.538,.026,1.216,.43,0x4E6973,m=GLASS)
        for j in range(5):
            deck(p,u-.042,v-.079,.36 if j<4 else .42,.014,.886+j*.053,.016,RIM)
    for v in (20.,20.518,20.989,21.494):
        plant(p,*h(-9.726,v-2.91),.454)
    plant(p,*h(-9.612,26.473),1.15)
    p.luminaire(*h(-7.91,21.165,3.281),5.9,.414)

def glazed_lift(p):
    p.section('中庭立面 · 观光电梯井架',METAL)
    u,v=1.46,39.33
    w,d=3.015,4.61
    def item(dx,dy,z,W,D,H,c,m=METAL,lit=BLANK):
        p.block(*h(u+dx,v+dy,z),W,D,H,c,lit,m,a=HALL)
    for i in (-1,1):
        for j in (-1,1):
            item(w*.5*i,d*.5*j,15.693,.188,.234,31.386,GRILLE)
            item(.936*i,1.728*j,15.624,.079,.093,31.248,STEEL)
        item(i*.361,-.22,16.732,.059,.051,28.61,STEEL)
        for j in (-1,0,1):item(w*.5*i,j*1.13,15.693,.054,.077,31.386,GRILLE)
    for z in (3.34,6.63,9.82,13.,16.24,18.923,22.1,25.27,27.91,31.25):
        for sign in (-1,1):
            item(0.,d*.5*sign,z,w+.03,.153,.213,GRILLE)
            item(w*.5*sign,0.,z,.14,d,.218,GRILLE)
            item(0.,d*.5*sign,z-.146,w,.12,.043,DARK)
        item(0,0,z,w-.59,.163,.137,STEEL)
    for sign in (-1,1):
        x=u+w*.5*sign
        for z in (3.34,9.82,16.24,22.1,27.91):
            p.beam(h(x,v-2.21,z),h(x,v+2.21,z+2.991),.046,.038,GRILLE,m=METAL)
    # The lift car is at rest on the ground level. Door seams and a
    # recessed lintel distinguish it from a passable horizontal opening.
    item(0,0,1.579,w-.042,d-.042,3.158,STEEL)
    for k in (-1,1):
        for j in (-1,1):
            item(.512*j,k*(d*.5+.016),1.261,1.009,.085,2.52,0x879396)
        item(0,k*(d*.5+.018),2.742,2.08,.103,.32,DARK)
        item(.065,k*(d*.5+.08),2.742,.044,.025,.186,WALL,LED,bulb(HONEY,.632))
        item(1.213,k*(d*.5+.025),1.206,.185,.112,.31,PEARL)
        item(1.213,k*(d*.5+.106),1.206,.088,.059,.101,INK)
        item(1.213,k*(d*.5+.139),1.206,.053,.012,.064,RIM,LED,bulb(HONEY,.439))
    for dx,dy in ((-1.076,-2.963),(-.609,-2.946),(1.072,-2.95)):
        plant(p,*h(u+dx,v+dy),.819)
    # Secondary timber seat and greenery at the rear glazing.
    item(-1.23,23.61,.254,7.,1.211,.53,0x847860,STONE)
    for j in range(6):item(-1.23,23.18+j*.107,.569,7.23,.094,.118,SEAT,WOOD)
    for j in range(7):
        plant(p,*h(u-4.11+j*.936,v+23.949,.525),.813+(j%3)*.103)
    for i in range(3):
        plant(p,*h(6.477,23.32+i*.838),.887)
        deck(p,6.716,22.24+i*2.021,.281,1.063,2.504,2.504,0x565347)
    for z in (3.2,10.1,18.7,27.7):p.luminaire(*h(u,v,z),5.7,.183)
