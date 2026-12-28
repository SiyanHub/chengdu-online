"""Two stone crossings on the memorial axis and a wooden crossing to the hut.
Water outlines and spans are interpretations of the museum visitor map.
"""
from caotang_site import *

B1=((-2.231,-59.446),(-2.006,-47.66),3.754)
B2=((- .486,12.846),(-.571,24.06),3.421)
B3=((21.38,59.142),(16.88,71.735),2.743)
CROSSINGS=(B1,B2,B3)
BEDS=(
    [(-21.,-52.2),(-15.,-52.8),(-10.,-52.6),(-4.,-53.8),(3.,-53.3),(7.,-54.7),(10.,-53.2)],
    [(-25.,19.5),(-18.,18.1),(-13.,16.6),(-7.,18.45),(-.7,18.53),(6.2,18.),(9.2,19.2)],
    [(-4.,64.57),(1.,62.8),(9.,65.6),(14.,64.56),(19.6,65.88),(26.,65.2),(30.9,67.82)],
)
RADII=(3.27,3.481,2.774)
SURFACES=(-.113,.236,.446)
POOLS=[]
for path,r,level in zip(BEDS,RADII,SURFACES):
    p=sh.LineString(path).buffer(r,quad_segs=4)
    # Hairline inflections avoid an artificially constant-width channel.
    for j,(x,y) in enumerate(path[1:-1]):
        if j%2==0:p=p.union(sh.Point(x,y+r*.496).buffer(r*.843,quad_segs=5))
    p=p.buffer(.84,quad_segs=3).buffer(-.84,quad_segs=3).simplify(.186)
    POOLS.append(p)
    a,b,c,d=p.bounds
    pad(Frame((a+c)/2,(b+d)/2,c-a,d-b),level+.081)
# A second walk in the outline crosses this stream northwest of the stela.
B4=((10.505,59.036),(9.75,70.72),2.411)
for (a,b,w),z in zip([*CROSSINGS,B4],[*SURFACES,SURFACES[2]]):
    f=segment(a,b);f.d=w+.082
    pad(f,z+.081)
HOLES=sh.union_all([k.buffer(.05,quad_segs=2) for k in POOLS])
SPANS=sh.union_all([sh.LineString([a,b]).buffer(w*.5+.17,cap_style='flat') for a,b,w in [*CROSSINGS,B4]])

def rock(p,x,y,z,r):
    rng=p.random
    n=6
    phase=rng.uniform(0.,2.)
    footprint=[(r*rng.uniform(.82,1.127)*cos(a+phase),r*rng.uniform(.693,.898)*sin(a+phase))
               for a in np.linspace(0,2*pi,n,endpoint=False)]
    rings=[]
    for dx,dy,t,scale in ((.0,.0,-.33,.941),(.04,.04,.231,1.),(.183,.06,.61,.56)):
        rings.append([(x+dx*r+scale*u,y+dy*r+scale*v,z+(t+rng.uniform(-.103,.103))*r)for u,v in footprint])
    c=rng.choice((0x727362,0x777562,0x898573,0x686756,0x575847))
    for low,high in pairs(rings):
        for i in range(n):
            p.q(low[i-1],low[i],high[i],high[i-1],scaled(c,rng.uniform(.917,1.082)),m=STONE)
    for a,b in ring(rings[-1]):p.tri(a,b,(x+.17*r,y+.048*r,z+.659*r),scaled(c,1.119),m=STONE)

def lily(p,x,y,z,r):
    a=p.random.uniform(-pi,pi)
    c=p.random.choice([0x65743C,0x738044,0x637339,0x455F39])
    for i in range(7):
        def rim(j):return x+r*cos(a+j*.82),y+r*.88*sin(a+j*.82),z+.016+.006*cos(j*.85)
        p.tri((x,y,z+.009),rim(i),rim(i+1),scaled(c,1-.043*(i%2)),m=LEAF)
    if p.random.random()<.31:
        p.pipe((x,y,z),(x,y,z+.191),.008,0x617435,m=LEAF,N=4,caps=False)
        for i in range(8):
            t=a+i*pi*.25
            def leaf(q,r,h):return x+r*cos(t+q),y+r*sin(t+q),z+h
            p.q(leaf(0,0,.171),leaf(-.443,.045,.195),leaf(0,.086,.253),leaf(.443,.045,.195),
                0xF3D5BE if i%2==0 else 0xE9A298,m=LEAF)
        p.ellipsoid(x,y,z+.209,.026,.026,.018,0xE6A943,m=LEAF,N=6,K=3)

def banks(p,shape,height):
    rng=p.random
    p.extrude(shape,height,height,0x354D42,bulb((.154,.318,.236),.035),m=POND)
    edge=list(shape.exterior.coords)[:-1]
    for a,b in ring(edge):
        p.q(at(a,height-.459),at(b,height-.459),at(b,height+.109),at(a,height+.109),0x737468,m=STONE)
        n=max(1,round(dist(a,b)/.752))
        for j in range(n):
            x,y=lerp(a,b,(j+.5)/n)
            if SPANS.distance(sh.Point(x,y))>.671:
                rock(p,x,y,height+.054,rng.uniform(.36,.633))
                if j%2==0:
                    p.ellipsoid(x,y,height+.284,.31,.243,.107,0x586037,m=LEAF,N=6,K=3)
    rim=shape.buffer(.178,quad_segs=3).difference(shape)
    p.extrude(rim,height-.2,height+.109,0x665F52,m=STONE)
    left,bot,right,top=shape.bounds
    for j in range(121):
        x=rng.uniform(left,right);y=rng.uniform(bot,top)
        pt=sh.Point(x,y)
        if not shape.contains(pt) or SPANS.distance(pt)<1.6 or shape.boundary.distance(pt)<.423:continue
        if sin(x*1.42)*cos(y*1.203)<.041:continue
        lily(p,x,y,height,rng.uniform(.137,.274))

def crossing(p,link,z,wood=False,small=False):
    a,b,w=link;f=segment(a,b)
    length=f.w
    # The plinth follows the walk surface at both ends. The deck is a
    # continuous face beneath independent stone or timber joints.
    h0=grade(*a)+.025;h1=grade(*b)+.025
    def edge(t,d=0.,h=0.):
        crown=(.139 if wood else .403 if not small else .233)*sin(t*pi)**1.41
        return f((t-.5)*length,d,h0*(1-t)+h1*t+crown+h)
    stone=0xA39B8A;muted=0x6E6A5E
    kind=WOOD if wood else STONE
    count=round(length/(.224 if wood else .722))
    depth=.185 if wood else .254
    width=w*.5
    for i in range(count):
        t=i/count;s=(i+1)/count
        col=scaled(0x8B5B39 if wood else stone,p.random.uniform(.924,1.058))
        p.q(edge(t,-width),edge(s,-width),edge(s,width),edge(t,width),col,m=kind)
        for j in SIDES:
            d=j*width
            p.q(edge(t,d),edge(s,d),edge(s,d,-depth),edge(t,d,-depth),col,m=kind)
        p.beam(edge(t,-width,.002),edge(t,width,.002),.013 if wood else .011,.006,
               WALNUT if wood else muted,m=kind)
    for j in SIDES:
        d=j*(width-.127)
        pieces=max(5,round(length/(1.319 if not wood else 1.511)))
        for i in range(pieces+1):
            t=i/pieces
            k=edge(t,d)
            u=(t-.5)*length
            z0=k[2]
            for h,ww,dh in [(.087,.223,.192),(.532,.139,.948),(.989,.199,.069)]:
                f.plate(p,u,d,z0+h,ww,ww,dh,CHEST if wood else stone,kind)
            if not wood:
                x,y=k[:2]
                p.revolve(x,y,[(z0+1.01,.086),(z0+1.062,.104),(z0+1.146,.078),(z0+1.206,.026)],
                          stone,m=STONE,N=7)
            if i==pieces:continue
            s=(i+1)/pieces
            for h,ww,dh in [(.089,.191,.105),(.491,.103,.067),(.911,.13,.119)]:
                p.beam(edge(t,d,h),edge(s,d,h),ww,dh,WALNUT if wood else stone,m=kind)
            if wood:
                for k in range(1,5):
                    v=t+(s-t)*k/5
                    p.beam(edge(v,d,.115),edge(v,d,.857),.041,.045,CHEST,m=WOOD)
                p.beam(edge(t,d,-.183),edge(s,d,-.183),.176,.237,WALNUT,m=WOOD)
                if i%2==1:
                    x,y,zz=edge(t,d,-.171)
                    p.pipe((x,y,z-.32),(x,y,zz),.121,WALNUT,m=WOOD,N=7)
            else:
                p.beam(edge(t,d,.312),edge(s,d,.312),.097,.317,0x8A8476,m=STONE)
                for v in (.38,.62):
                    a0=t+(s-t)*v
                    p.beam(edge(a0,d,.527),edge(a0,d,.874),.077,.084,stone,m=STONE)
    for i in (0,1):
        u=(i-.5)*length
        f.floor(p,u,0,edge(i)[2]-.027,.407,w+.137,.914,WALNUT if wood else muted,kind)

def water(g):
    p=PlaceSite(7741)
    p.section('两座石桥 · 进门水池与柴门前池',STONE)
    mirrors=[]
    for i,(link,z,shape) in enumerate(zip(CROSSINGS,SURFACES,POOLS)):
        if i==2:p.section('碑亭北侧 · 木桥与溪岸',WOOD)
        banks(p,shape,z)
        crossing(p,link,z,wood=i==2)
        c=shape.centroid
        e,n,h=world(c.x,c.y,z)
        mirrors.append([e,-n,h])
    crossing(p,B4,SURFACES[2],small=True)
    p.done(g,'两重池院与茅屋木桥',[],[museum(54),ASSEMBLY,MAP],
           '石桥与木桥依据场馆说明，水线、驳岸和西支桥位置为景观推定',mirror=mirrors)
