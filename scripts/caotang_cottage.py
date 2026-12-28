"""Five-room house behind Shaoling pavilion.
Public room order and garden counts follow museum page 54. Internal floor
areas, thatch construction, furnishings and objects are interpretations.
"""
from caotang_ground import *
from caotang_roof import *

STRAW=(0x957A48,0xAD8C52,0xB99959,0x907041,0xB29460,0xAF8C56,0x96774F)
CLAY_WALL=0xC8AD78
MUD=0x927452
REED=0xAD975E
SHAFT=0x563820
DUST=0xA28152
TIMBER=0x764C2B
SMOKE=0x544332
BAYS=(-6.417,-3.98,-1.467,1.467,3.98,6.417)
FLOOR=LEVELS[HUT]
BACK=2.593
FACADE=-1.919

def thatch(p,f,z,w,d,rise,finest=True):
    """Overlaid bundles with a small exposed thatch skirt at each course."""
    rng=p.random
    half=.5*w
    def pos(side,r,t,lift=0.):
        # Eaves remain at the fitted outline. The ridge runs short of both
        # ends, exposing a chamfered hay return beyond the gable.
        x=r*(half-min(.39,.18*w)*(1.-t))
        y=side*d*.5*t
        gap=.027*sin(3.83*x+3.31*t+1.26*side)+.017*sin(7.135*x-2.25*t)
        h=z+rise*max(0.,1.-t)**1.13+.069*r*r+gap+lift
        return f(x,y,h)
    for side in SIDES:
        n=5 if finest else 3
        r=np.linspace(-1,1,32 if finest else 11)
        sheets=[[pos(side,x,t) for x in r] for t in np.linspace(.0,1.,n+1)]
        p.loft(sheets,0x7F643C,m=WOOD,smooth=True)
        p.loft([[move(q,z=-.169) for q in row] for row in sheets],0x634A2C,m=WOOD,smooth=True)
        for a,b in pairs(sheets[-1]):
            p.q(a,b,move(b,z=-.167),move(a,z=-.167),0x775631,m=WOOD)
        for j in (0,-1):
            for a,b in pairs(sheets):
                p.q(a[j],b[j],move(b[j],z=-.153),move(a[j],z=-.153),0x795A32,m=WOOD)
        count=round(w/(.049 if finest else .074))
        for row in range(n):
            for i in range(count):
                span=(i+.39+rng.uniform(-.27,.28))/count*2-1
                lo=row/n-.079/n
                end=(row+1)/n+rng.uniform(-.079,.167)/n
                width=1.68/count
                height=.079+.075*(1.-row/n)+rng.uniform(.0,.044)
                slide=rng.uniform(-.046,.046)/w
                col=rng.choice(STRAW)
                pa=pos(side,span-width,lo,height*.29)
                pb=pos(side,span+width,lo,height*.29)
                pc=pos(side,span+slide+width*.856,end,height*.578)
                pd=pos(side,span+slide-width*.91,end,height*.578)
                tip=pos(side,span+slide,end+.008,height*.772)
                p.q(pa,pb,pc,pd,col,m=WOOD)
                p.tri(pa,pd,tip,scaled(col,.873),m=WOOD)
                p.tri(pb,pc,tip,scaled(col,1.127),m=WOOD)
                if row==n-1:
                    down=rng.uniform(.186,.308) if finest else rng.uniform(.139,.20)
                    p.q(pd,pc,move(pc,z=-down),move(pd,z=-down*.94),
                       scaled(col,.739),m=WOOD)
                    if finest:
                        toe=move(tip,z=-down-.017)
                        p.tri(pd,tip,toe,scaled(col,.683),m=WOOD)
                        p.tri(tip,pc,toe,scaled(col,.836),m=WOOD)
        # Woven bamboo battens and pegged rafters under the eaves.
        for j in range(1,5):
            p.line([pos(side,s,j*.212,-.186) for s in np.linspace(-1.,1.,12)],
                   .043 if finest else .03,0x826037,m=WOOD,N=5)
        for x in np.linspace(-.96,.96,26 if finest else 6):
            p.pipe(pos(side,x,.0,-.18),pos(side,x,.984,-.186),.061 if finest else .033,
                   0x583920,m=WOOD,N=6,caps=False)
        for x in np.linspace(-.964,.964,10 if finest else 4):
            p.line([pos(side,x,t,.17) for t in (.017,.37,.72,.952)],.027,0x887343,m=WOOD,N=5)
    # Ridge cap, tightly gathered by loops of split cane.
    k=half-min(.346,.11*w)
    p.pipe(f(-k,0,z+rise+.13),f(k,0,z+rise+.13),.233 if finest else .112,
           0x8E6F3E,m=WOOD,N=10)
    for i in range(round(w/(.542 if finest else .75))):
        x=-k+(i+.5)*k*2/round(w/(.542 if finest else .75))
        r=.239 if finest else .118
        p.line([f(x,r*cos(a),z+rise+.131+r*sin(a)) for a in np.linspace(-.433,pi+.433,8)],
               .017,WALNUT,m=WOOD,N=5)

def window(p,f,u,v,z,w,h):
    for side in SIDES:
        f.plate(p,u+side*w*.5,v,z+h*.5,.081,.207,h+.115,SHAFT)
        f.plate(p,u,v,z+(side+1)*.5*h,w+.158,.219,.091,TIMBER)
    for x in np.linspace(u-w*.48,u+w*.48,max(5,round(w/.094))):
        f.plate(p,x,v,z+h*.5,.026,.038,h,0x735537)
    for row in (.091,.255,.733,.924):
        f.plate(p,u,v-.021,z+h*row,w,.036,.023,0x967347)

def clay(p,f,u,v,z,w,h,mat=CLAY_WALL):
    f.plate(p,u,v,z+.5*h,w,.178,h,mat,m=0)
    # Narrow horizontal layers and exposed wattle on a few edges.
    if h>.26:
        for j in range(int(h/.324)):
            f.plate(p,u,v-.09,z+.178+j*.324,w-.02,.009,.011,scaled(mat,.931),m=WOOD)

def house_walls(p):
    f=HOUSE;z=FLOOR
    w=f.w;d=f.d
    p.section('茅屋 · 青石基脚与夯土墙',STONE)
    f.floor(p,0,0,z,w-.61,d-.32,.891,0x938068,BRICK)
    f.floor(p,0,.09,z+.013,w-.892,d-.577,.083,0xB1996D,STONE)
    f.floor(p,0,-3.245,z-.151,3.494,.507,.613,0x918067)
    f.floor(p,0,-3.541,z-.242,3.744,.163,.349,0x716451)
    for a,b in pairs(BAYS):
        m=.5*(a+b);width=b-a
        # Eave side of the cottage. Guest hall remains quite open.
        if abs(m)>1.48:
            win=width*.557
            for s in SIDES:clay(p,f,m+s*(width+win)*.25,FACADE,z,(width-win)*.5,2.968)
            clay(p,f,m,FACADE,z,win,.922)
            clay(p,f,m,FACADE,z+2.051,win,.937)
            window(p,f,m,FACADE,z+.96,win,1.096)
            f.plate(p,m,FACADE-.103,z+.256,width,.082,.497,0x7C6846,m=BRICK)
        # A narrow daylight window in each room on the north side.
        win=width*.42
        for s in SIDES:clay(p,f,m+s*(width+win)*.25,BACK,z,(width-win)*.5,2.602)
        clay(p,f,m,BACK,z,win,1.173)
        clay(p,f,m,BACK,z+2.091,win,.55)
        window(p,f,m,BACK,z+1.196,win,.912)
    for x in BAYS:
        outside=abs(x)>6.39
        # Offset the openings slightly toward the front. All five rooms
        # are connected without walking through any of the display furniture.
        g=f.offset(x,.0,pi/2)
        if outside:
            clay(p,g,.321,0,z,4.786,2.544)
        else:
            clay(p,g,-1.638,0,z,.69,2.674)
            clay(p,g,1.239,0,z,2.736,2.691)
            clay(p,g,-.709,0,z+2.165,1.226,.486)
            for v in (-1.31,-.131):f.plate(p,x,v,z+1.104,.179,.109,2.198,SHAFT)
            f.plate(p,x,-.72,z+2.148,.185,1.271,.123,SHAFT)
        for y in (FACADE,BACK):
            p.pipe(f(x,y,z-.073),f(x,y,z+2.851),.132 if outside else .103,
                   SHAFT,m=WOOD,N=8,r2=.087)
        # Timber bents and clear mud-plastered gables under the loft.
        f.plate(p,x,.163,z+2.562,.118,5.327,.158,TIMBER)
        p.pipe(f(x,.0,z+2.595),f(x,.0,z+4.202),.094,SHAFT,m=WOOD,N=7)
        if outside:
            for i in range(8):
                u,v=-2.662+i*.662,-2.+i*.662
                rise=lambda a:4.318-abs(a)*.612
                p.q(f(x,u,z+2.451),f(x,v,z+2.451),f(x,v,z+rise(v)),f(x,u,z+rise(u)),
                    CLAY_WALL,m=STONE)
        for s in SIDES:
            p.pipe(f(x,s*2.552,z+2.643),f(x,0,z+4.234),.057,TIMBER,m=WOOD,N=6,caps=False)
    p.section('茅屋 · 榫卯木架与廊下竹编',WOOD)
    for u in BAYS:
        x,y=f.xy(u,-2.823)
        p.revolve(x,y,[(z,.142),(z+.231,.133)],0x747161,m=STONE,N=8)
        p.pipe((x,y,z+.198),f(u,-2.823,z+2.496),.098,SHAFT,m=WOOD,N=7,r2=.084)
        for s in SIDES:
            f.beam(p,(u,-2.823,z+1.989),(u+s*.44,-2.823,z+2.427),.064,.082,TIMBER)
    f.plate(p,0,-2.839,z+2.433,w-.594,.127,.152,SHAFT)
    for v,level in ((FACADE,2.762),(.0,4.113),(BACK,2.712)):
        f.plate(p,0,v,z+level,w-.541,.149,.167,TIMBER)
    f.plate(p,0,FACADE,z+2.307,2.968,.158,.171,SHAFT)
    for i in range(21):
        f.plate(p,-1.334+i*.131,FACADE,z+2.538,.046,.062,.301,REED)
    # A pair of rough plank doors, thrown back along the clay returns.
    for s in SIDES:
        for j in range(6):
            f.plate(p,s*1.331,-1.887+j*.148,z+1.083,.089,.14,2.117,
                    scaled(TIMBER,p.random.uniform(.841,1.138)))
        for y in (.214,1.069,1.967):
            f.plate(p,s*1.271,-1.524,z+y,.045,.919,.064,SHAFT)
    p.section('茅屋 · 层叠茅草与压脊',WOOD)
    thatch(p,f,z+2.619,w+.104,d+.254,1.969)
    for u in (-5.173,-2.75,.0,2.7,5.17):
        p.luminaire(*f(u,.353,z+2.349),3.509,.351)


def jar(p,f,u,v,z,h,colour=0x795341,pattern=False):
    x,y=f.xy(u,v)
    profile=((.0,.233),(.09,.269),(.34,.365),(.65,.361),(.788,.272),
             (.85,.165),(.925,.149),(.98,.216),(1.,.198))
    p.revolve(x,y,[(z+a*h,b*h) for a,b in profile],colour,m=CERAMIC,N=10)
    p.revolve(x,y,[(z+.99*h,.153*h),(z+1.005*h,.153*h)],INK,m=WOOD,N=9)
    if pattern:
        for i in (.453,.54,.596):
            p.revolve(x,y,[(z+i*h,.372*h),(z+(i+.023)*h,.372*h)],TEA,m=CERAMIC,N=10,caps=False)

def table(p,f,u,v,z,w,d,h,c=TIMBER):
    f.floor(p,u,v,z+h,w,d,.062,c,WOOD)
    for s in SIDES:
        for t in SIDES:
            f.plate(p,u+s*w*.395,v+t*d*.374,z+h*.5,.063,.056,h,SHAFT)
        f.plate(p,u,v+s*d*.394,z+h-.094,w*.921,.042,.088,c)
        f.plate(p,u+s*w*.394,v,z+h-.134,.042,d*.846,.143,c)
        f.plate(p,u+s*w*.394,v,z+.16,.037,d*.782,.037,c)
    f.plate(p,u,v,z+.139,w*.781,.036,.036,c)

def couch(p,f,u,v,z,w,d,adult):
    table(p,f,u,v,z,w,d,.473)
    blanket=0x56706B if adult else 0x996440
    for sign in SIDES:
        f.plate(p,u,v+sign*(d*.5-.019),z+.607,w,.063,.352,SHAFT)
        for t in SIDES:
            x=u+sign*(w*.5-.032)
            f.plate(p,x,v+t*(d*.5-.024),z+.668,.074,.071,.409,TIMBER)
        f.plate(p,u+sign*(w*.5-.024),v,z+.522,.06,d,.107,SHAFT)
    f.plate(p,u,v,z+.539,w-.115,d-.114,.136,0xCFB979,m=WEAVE)
    f.plate(p,u,v-d*.069,z+.628,w-.119,d*.417,.062,blanket,m=WEAVE)
    for j in range(5):
        h=v-d*.151+j*.061
        f.plate(p,u,h,z+.666,w-.119,.035 if j==1 else .012,.021,0xB4AB89,m=WEAVE)
    p.pipe(f(u-w*.364,v+d*.295,z+.674),f(u+w*.364,v+d*.295,z+.674),.094,
           0x9D794B,m=WEAVE,N=9)
    for sign in SIDES:
        x=u+sign*.222*w
        p.pipe(f(x,v+d*.295,z+.674),f(x+.025,v+d*.295,z+.674),.099,
               0xC9AE6E,m=WEAVE,N=9)

def study(p,f,z):
    table(p,f,-2.738,1.613,z,1.863,.864,.819)
    table(p,f,-3.146,.532,z,.536,.393,.403,0x845737)
    # Book rolls on a slatted side rack.
    for x in (-3.761,-3.476):
        for y in (.117,1.073):
            f.plate(p,x,y,z+.88,.053,.055,1.76,SHAFT)
    for j in range(4):
        h=z+.374+j*.413
        f.floor(p,-3.617,.595,h,.404,1.071,.063,TIMBER,WOOD)
        if j==3:continue
        for y in (.272,.398,.539,.732,.858):
            c=p.random.choice([0xE5C58F,0xA28C60,0xCAA671])
            p.pipe(f(-3.823,y,h+.062),f(-3.438,y,h+.062),.062,c,m=WEAVE,N=7)
            p.pipe(f(-3.509,y,h+.062),f(-3.483,y,h+.062),.066,SHAFT,m=WOOD,N=7)
    jar(p,f,-3.613,.512,z+1.613,.347,0x577267,True)
    h=z+.821
    for j in range(3):
        pn=f.offset(-2.739,1.501,.104-j*.093)
        pn.floor(p,0,0,h+j*.006+.006,.567,.419,.004,0xE7D398,WOOD)
    # Scattered ink strokes, ink stone and bamboo brushes.
    for i in range(4):
        for j in range(7-i):
            if i==3 and j>2:continue
            pn.plate(p,.183-.087*i,-.133+.042*j,h+.023,.046,.013,.007,0x5C5039)
    for side in SIDES:
        x,y=-2.256+side*.067,1.876
        p.pipe(f(x,y-.164,h+.049),f(x,y+.19,h+.049),.053,IVORY,m=WOOD,N=9)
        p.pipe(f(x,y-.037,h+.049),f(x,y+.009,h+.049),.057,0x98764B,m=WOOD,N=9)
    f.plate(p,-2.266,1.389,h+.027,.179,.128,.048,0x363530,STONE)
    x,y=f.xy(-3.24,1.669)
    p.revolve(x,y,[(h,.066),(h+.189,.073)],0x674D2E,m=WOOD,N=9)
    for i in range(6):
        a=i*2.399
        top=(x+.107*cos(a),y+.089*sin(a),h+p.random.uniform(.294,.37))
        p.pipe((x,y,h+.029),top,.01,0xC6934C,m=WOOD,N=5,caps=False)
        p.pipe(top,move(top,.013*cos(a),.009*sin(a),.068),.013,INK,m=WEAVE,N=5,r2=.002)
    jar(p,f,-2.023,1.721,h,.196,0x534C42,True)
    f.floor(p,-2.434,.679,z+.015,.924,.673,.014,0x846937,WEAVE)

def cooking(p,f,z):
    # Two hob stove with a black pan, fitted lid, chimney and stoking hole.
    f.plate(p,5.212,1.925,z+.374,1.948,.932,.729,0xA58254,BRICK)
    f.plate(p,5.212,1.918,z+.766,2.026,1.002,.091,0x887458,STONE)
    f.plate(p,6.032,2.291,z+1.926,.372,.326,2.438,0x805C3E,BRICK)
    for x in (4.742,5.623):
        f.plate(p,x,1.449,z+.321,.439,.047,.294,0x2E221E,WOOD)
        for i in range(3):
            p.pipe(f(x-.163+i*.133,1.213,z+.084),f(x-.079+i*.089,1.489,z+.202),
                   .064,TIMBER,m=WOOD,N=6)
        u,v=f.xy(x,1.897)
        p.revolve(u,v,[(z+.784,.254),(z+.923,.329),(z+.979,.328),
                       (z+.988,.295),(z+.952,.286)],0x433C32,m=WOOD,N=12)
        for side in SIDES:
            f.beam(p,(x+side*.22,1.897,z+.938),(x+side*.381,1.897,z+1.049),
                   .048,.046,INK)
    p.revolve(u,v,[(z+.986,.291),(z+1.057,.178),(z+1.087,.055)],REED,m=WOOD,N=13)
    f.plate(p,5.623,1.897,z+1.11,.126,.053,.047,TIMBER)
    jar(p,f,4.485,.838,z,.846,0x75533B,True)
    jar(p,f,4.885,.532,z,.468,0x7F5335)
    f.floor(p,5.012,2.279,z+1.728,1.421,.307,.049,SHAFT,WOOD)
    for i in range(4):
        jar(p,f,4.501+i*.281,2.256,z+1.731,.216+i*.031,0x776145)
    for sign in SIDES:
        f.beam(p,(5.021+sign*.536,2.415,z+1.422),(5.021+sign*.536,2.145,z+1.71),
               .054,.042,TIMBER)
    # Woven baskets at the end of the work surface.
    for x,y,r in ((6.08,.584,.216),(5.982,1.055,.147)):
        u,v=f.xy(x,y)
        p.revolve(u,v,[(z,.81*r),(z+.38,r),(z+.391,r*.891),(z+.32,r*.897)],
                   REED,m=WEAVE,N=10)
        for ht in (.087,.209,.317):
            p.revolve(u,v,[(z+ht,r*(.854+ht*.501)),(z+ht+.032,r*(.873+ht*.501))],
                       DUST,m=WEAVE,N=10,caps=False)
        p.line([f(x+r*cos(a),y,z+.37+.277*sin(a))for a in np.linspace(0,pi,9)],
               .019,DUST,m=WEAVE,N=5)

def furniture(p):
    f=HOUSE;z=FLOOR+.013
    p.section('茅屋 · 客厅和书房',WOOD)
    table(p,f,.029,1.543,z,1.211,.711,.806)
    for s in SIDES:
        table(p,f,.945*s,1.367,z,.403,.816,.415)
        f.plate(p,.945*s,1.367,z+.441,.362,.572,.043,REED,m=WEAVE)
        jar(p,f,-.334*s,1.473,z+.808,.109,0x8A975F)
        jar(p,f,1.172*s,2.218,z,.536,0x73513D if s<0 else 0x486552,True)
    jar(p,f,-.131,1.62,z+.811,.339,0x648172,True)
    p.pipe(f(-.02,1.63,z+.942),f(.125,1.68,z+1.081),.048,0x637B70,m=CERAMIC,N=7,r2=.026)
    p.line([f(-.24-.136*sin(t),1.621,z+.999+.093*cos(t)) for t in np.linspace(0,pi,8)],
           .018,0x647666,m=CERAMIC,N=6)
    f.floor(p,0,.513,z+.017,1.214,.788,.016,0x9F7941,WEAVE)
    study(p,f,z)
    p.section('茅屋 · 东西卧房和灶间',WOOD)
    couch(p,f,-5.619,1.423,z,1.193,1.794,False)
    couch(p,f,2.478,1.32,z,1.537,2.064,True)
    for x in (-4.488,3.547):
        table(p,f,x,1.844,z,.487,.593,.552)
        jar(p,f,x,1.845,z+.553,.257,0x657C59 if x<0 else 0x925438,True)
        f.plate(p,x,.673,z+.237,.414,.779,.417,CHEST)
        f.plate(p,x,.673,z+.467,.453,.84,.083,TIMBER)
        for s in SIDES:f.plate(p,x,.663+s*.302,z+.363,.463,.042,.331,SHAFT)
    cooking(p,f,z)
