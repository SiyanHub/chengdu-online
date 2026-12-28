"""The garden of Du Fu's cottage. The local planting arrangements are
scenic studies. Four pines to the left, five peach trees to the right.
"""
from caotang_cottage import *

PINES=[(-10.92,-11.03,9.687,2.068),(-10.38,-6.86,7.521,1.898),
       (-7.81,-7.34,8.216,1.769),(-8.953,.4,10.48,2.193)]
PEACHES=[(5.923,-8.469),(9.56,-7.022),(9.84,-13.91),(11.62,-10.1),(5.71,-5.44)]
GARDEN=HOUSE.offset(-.76,-8.29,w=32.4,d=23.4)
STICKS=HOUSE.offset(*HOUSE.relative(*GATE_HOUSE),w=4.472,d=1.825)
STICK_H=grade(*GATE_HOUSE)+.043

def paling(p,a,b,ht=.923):
    rng=p.random;f=segment(a,b)
    n=max(1,round(f.w/.968))
    def point(t,h=.0,v=.0):
        x,y=f.xy((t-.5)*f.w,v)
        return (x,y,grade(x,y)+h)
    for i in range(n+1):
        t=i/n
        p.pipe(point(t,-.192),point(t,ht+rng.uniform(.025,.243)),.047,SHAFT,m=WOOD,N=5,r2=.034)
        if i==n:continue
        u=(i+1)/n
        for h in (.254,ht-.067):
            p.pipe(point(t,h,.04),point(u,h,.04),.029,TIMBER,m=WOOD,N=5,caps=False)
        for j in range(4):
            t1=t+(u-t)*j*.25;t2=t1+.25*(u-t)
            p.pipe(point(t1,.124),point(t2,ht+rng.uniform(-.023,.143)),.021,0x937044,
                   m=WOOD,N=4,caps=False)
            p.pipe(point(t2,.144,.056),point(t1,ht+rng.uniform(-.037,.151),.056),.023,
                   0xAD8753,m=WOOD,N=4,caps=False)

def gate(p):
    f=STICKS;z=STICK_H
    p.section('草堂院门 · 柴木和篱笆',WOOD)
    for s in SIDES:
        for v in (-.354,.354):
            p.pipe(f(s*1.679,v,z-.561),f(s*1.651,v,z+2.397),.112,SHAFT,m=WOOD,N=8,r2=.088)
        for h in (1.782,2.189):
            p.pipe(f(s*1.659,-.437,z+h),f(s*1.651,.434,z+h),.061,TIMBER,m=WOOD,N=6)
        for j in range(9):
            y=-.287+j*.161
            p.pipe(f(s*1.511,y,z+.119),f(s*1.487,y,z+p.random.uniform(1.181,1.542)),
                   .054,scaled(TIMBER,p.random.uniform(.782,1.247)),m=WOOD,N=6,r2=.041)
        for h in (.323,1.063):
            p.pipe(f(s*1.461,-.345,z+h),f(s*1.449,1.077,z+h),.044,SHAFT,m=WOOD,N=6)
        p.pipe(f(s*1.449,-.291,z+.312),f(s*1.442,1.004,z+1.094),.043,TIMBER,m=WOOD,N=6)
        for j in (-1,1):
            p.pipe(f(s*1.647,j*.383,z+1.757),f(s*1.156,j*.383,z+2.249),.045,
                   TIMBER,m=WOOD,N=6)
    for sign in SIDES:
        p.pipe(f(-2.016,sign*.357,z+2.293),f(2.015,sign*.357,z+2.293),.099,SHAFT,m=WOOD,N=8)
    thatch(p,f,z+2.438,f.w,f.d,.714,False)
    for p1,p2 in [((-10.349,-18.24),(4.218,-18.24)),((8.991,-18.24),(15.499,-18.24)),
                  ((15.499,-18.24),(15.936,2.79)),((15.936,2.79),(9.209,3.841)),
                  ((-10.9,4.53),(-10.771,10.21)),((-10.771,10.21),(4.796,10.134))]:
        paling(p,HOUSE.xy(*p1),HOUSE.xy(*p2))

def herbs(p,f,vegetable=False):
    rng=p.random
    a=f.w*.5;b=f.d*.5
    def at(u,v,h=.0):
        x,y=f.xy(u,v);return x,y,grade(x,y)+h
    for s in SIDES:
        p.beam(at(-a,b*s,.117),at(a,b*s,.117),.083,.169,WALNUT,m=WOOD)
        p.beam(at(a*s,b,.117),at(a*s,-b,.117),.083,.169,WALNUT,m=WOOD)
    p.q(at(-a,-b,.158),at(a,-b,.158),at(a,b,.158),at(-a,b,.158),0x776047,m=STONE)
    for i in range(round(a*4.749)):
        for j in range(round(b*4.279)):
            u=-a+.234+i*.408;v=-b+.256+j*.453
            x,y,z=at(u+rng.uniform(-.041,.067),v+rng.uniform(-.062,.062),.161)
            for t in range(7):
                dx,dy=cos(t*2.418),sin(t*2.418)
                h=rng.uniform(.087,.22) if vegetable else rng.uniform(.246,.478)
                w=rng.uniform(.034,.069) if vegetable else rng.uniform(.023,.04)
                r=rng.uniform(.12,.223)
                col=rng.choice((0x849D52,0x749042,0xA1AF51) if vegetable else (0x416139,0x6B8536,0x718836))
                p.q((x,y,z),(x+dx*r*.523+dy*w,y+dy*r*.523-dx*w,z+h*.591),
                    (x+dx*r,y+dy*r,z+h),(x+dx*r*.577-dy*w,y+dy*r*.577+dx*w,z+h*.758),
                    col,m=LEAF)
            if not vegetable and i%2==0:
                p.pipe((x,y,z),(x,y,z+.438),.006,MOSS,m=LEAF,N=4,caps=False)
                p.ellipsoid(x,y,z+.449,.038,.041,.057,0xD5C6DE,m=LEAF,N=5,K=2)
    for i in range(int(a*4)+1):
        x=i*.496-a
        p.beam(at(x,-b,.187),at(x,b,.187),.077,.084,0x786149,m=STONE)

def blossoms(p,a,col,r=.246):
    x,y,z=a
    rng=p.random
    # A spray of overlapping flat blossom clusters at each twig.
    for j in range(5):
        angle=rng.uniform(0,pi*2)
        dx=cos(angle)*r;dy=sin(angle)*r
        dx*=rng.uniform(.321,.772);dy*=rng.uniform(.154,.72)
        cx=x+dx;cy=y+dy
        h=z+rng.uniform(-r*.373,r*.446)
        def tip(i):
            s=angle+i*pi*.4
            return cx+.37*r*cos(s),cy+.357*r*sin(s),h+rng.uniform(.017,.053)
        edge=[tip(k) for k in range(5)]
        for b,c in ring(edge):
            p.tri((cx,cy,h-.028),b,c,scaled(col,rng.uniform(.848,1.06)),m=LEAF)
        p.tri((cx,cy,h),(cx+.84*dx-.04,cy+.859*dy,h+.067),
              (cx+1.53*dx,cy+1.713*dy,h+.029),0x658641,m=LEAF)

def peach(p,x,y,z):
    rng=p.random;scale=rng.uniform(.851,1.127)
    p.pipe((x,y,z-.207),(x+.23,y-.08,z+.947*scale),.142,0x644936,m=WOOD,N=7,r2=.101)
    for i in range(6):
        a=i*2.39+rng.uniform(-.44,.44)
        t=rng.uniform(.71,1.22)*scale
        base=(x+.191,y-.063,z+scale*(.731+i*.037))
        joint=(x+t*.583*cos(a),y+t*.583*sin(a),z+scale*rng.uniform(1.1,1.479))
        head=(x+t*cos(a),y+t*sin(a),z+scale*rng.uniform(2.051,2.564))
        p.pipe(base,joint,.077,0x59432C,m=WOOD,N=6,r2=.056)
        p.pipe(joint,head,.057,0x604434,m=WOOD,N=5,r2=.042)
        for j in range(4):
            q=a+(j-1.5)*1.368
            b=lerp(joint,head,.371+.21*j)
            def point(k,h):return b[0]+k*cos(q),b[1]+k*sin(q),b[2]+h
            c=point(.606,rng.uniform(.373,.872))
            p.pipe(b,c,.023,0x724D37,m=WOOD,N=4,r2=.011)
            for u in (.299,.697,.971):
                node=lerp(b,c,u)
                blossoms(p,node,rng.choice((0xE3929A,0xF2BBC0,0xED9997,0xF3C6B9)))
    p.pipe((x+.227,y-.093,z+.836*scale),(x+.348,y+.116,z+2.329*scale),.093,
           0x5C4131,m=WOOD,N=7,r2=.045)
    for i in range(6):
        d=i*2.399
        end=x+.71*cos(d),y+.729*sin(d),z+rng.uniform(2.611,3.261)*scale
        p.pipe((x+.343,y+.111,z+2.241*scale),end,.026,0x674331,m=WOOD,N=5,r2=.01)
        blossoms(p,end,0xF4C6B9,.34)

def cottage(g):
    p=PlaceSite(759)
    house_walls(p);furniture(p)
    gate(p)
    p.section('草堂院落 · 四松五桃与药圃菜畦',LEAF)
    for u,v,h,r in PINES:
        x,y=HOUSE.xy(u,v)
        p.garden.tree(x,y,h,r,3,z=grade(x,y)-.069)
    for u,v in PEACHES:
        x,y=HOUSE.xy(u,v)
        peach(p,x,y,grade(x,y))
    for y in (-16.837,-14.884):
        herbs(p,HOUSE.offset(-2.363,y,w=5.521,d=1.315))
        herbs(p,HOUSE.offset(12.345,y,w=4.273,d=1.074),True)
    p.done(g,'茅屋故居 · 四松五桃',[HUT],[museum(54),RESTORE],
           '五室次序、木架黄泥墙、四松五桃与左前院门参照馆方资料。茅草编束、陈设、院墙与作物为推定',
           pines=len(PINES),peaches=len(PEACHES),
           rooms=['孩子卧室','书房','客厅','卧室','厨房'])
