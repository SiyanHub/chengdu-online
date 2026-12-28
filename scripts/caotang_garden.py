"""Garden understory and planted canopy.
Trees are artistic placements, except for the recorded numbers of pines
and peaches in the small front court. No game path is narrowed by trees.
"""
from caotang_yard import GARDEN,PINES,HOUSE
from caotang_alley import WEST,EAST,NAMES,PETALS
from caotang_wings import *

PAVERS=[sh.Polygon(v) for title,v in BUILDINGS.values()]
STRUCTURES=sh.union_all(PAVERS+[halls_frame(k).polygon()for k in SERVICE]+
                        [NAMES.polygon(.397),PETALS.polygon(.219),
                         frame(FRONT).offset(w=22.014,d=2.361).polygon(),
                         sh.LineString([(-16.884,27.459),(-.5,28.891),(20.121,31.497)]).buffer(.69)])
WALLS=sh.union_all([sh.LineString([f.xy(-f.w*.5,2.02*s),f.xy(f.w*.5,2.02*s)])
                    for f in (WEST,EAST) for s in SIDES])
# Keep the restoration, nearby verandas and little pond banks out of the
# random placement. They receive individual treatments below instead.
EXCLUDE=sh.union_all([PATHS.buffer(.994,quad_segs=3),STRUCTURES.buffer(1.697,quad_segs=3),
                      WALLS.buffer(1.591,quad_segs=3),HOLES.buffer(1.844,quad_segs=3),
                      GARDEN.polygon(.712),sh.box(-19.,-37.,20.,3.)])
EARTH=GROUND.buffer(-.477).difference(EXCLUDE)
# Only original urban tree stamps within these bands are suppressed.
# OSM edges beyond the detailed area retain the normal city's trees.
BANDS=[(1.,10.,103.,177.),(0.,-80.,47.,26.),(1.,102.,68.,39.),
       (35.,103.,28.,36.),(66.,34.,58.,112.),(88.,68.,55.,68.),
       (118.,58.,47.,87.),(154.,71.,52.,74.),(131.,98.,44.,46.)]
BED_SITES=[(-9.619,-23.236),(9.347,-22.764),(-9.681,-9.131),(9.668,-8.767)]
SHADE_TREE=(0x3F542F,0x536738,0x476130,0x607A3D,0x648146,0x486533)

def canopy(p):
    for xs in BANDS:p.garden.clear(*xs)
    # The spacing is measured between trunks, allowing tall crowns to
    # overlap. Pseudo-random points never enter the navigation margins.
    rng=p.random
    tree_sites=[];cells={}
    def place(x,y,h,r,k):
        tree_sites.append((x,y))
        cells.setdefault((int(floor(x/5)),int(floor(y/5))),[]).append((x,y))
        p.garden.tree(x,y,h,r,k,z=grade(x,y)-.079)
    for s in SIDES:
        for x,y,h,r,k in [(8.714,-69.733,11.94,3.17,0),(6.79,-61.35,13.28,3.737,0),
                           (7.929,-44.57,10.628,3.313,1),(13.02,-41.946,11.86,3.21,1),
                           (7.163,8.308,9.366,2.833,0),(7.45,24.829,9.438,2.96,0),
                           (9.423,54.786,11.855,2.693,3)]:
            xx=x*s-1.835
            if sh.contains_xy(EARTH,xx,y):place(xx,y,h,r,k)
    sh.prepare(EARTH)
    sh.prepare(STRUCTURES)
    for _ in range(9600):
        if len(tree_sites)>=500:break
        x,y=rng.uniform(-52.,182.),rng.uniform(-96.,128.)
        if not sh.contains_xy(EARTH,x,y):continue
        if not any(abs(x-a)<=w*.5 and abs(y-b)<=d*.5 for a,b,w,d in BANDS):continue
        t=floor(x/5);u=floor(y/5)
        spacing=rng.uniform(4.38,5.929)
        near=[v for i in range(t-2,t+3) for j in range(u-2,u+3) for v in cells.get((i,j),())]
        if any((x-v[0])**2+(y-v[1])**2<spacing**2 for v in near):continue
        r=rng.uniform(2.53,4.376)
        h=rng.uniform(8.321,13.722)+.344*r
        garden_like=rng.random()
        kind=3 if garden_like<.167 else 1 if garden_like<.346 else 2 if garden_like<.394 else 0
        if kind==3:r*=.681;h*=1.162
        if kind==2:r*=.733;h*=.827
        if STRUCTURES.distance(sh.Point(x,y))<2.738:h+=1.476;r*=.911
        place(x,y,h,r,kind)
    return tree_sites

def spray(p,x,y,z,r,colour):
    rng=p.random
    # Each spray is made of sloping single leaves. Leaf backs use the
    # shared two-sided foliage shader.
    for i in range(13):
        a=i*2.391
        d=rng.uniform(.487,1.1)*r
        dx,dy=cos(a),sin(a)
        w=r*rng.uniform(.044,.118)
        h=z+rng.uniform(.351,.924)*r
        q=(x+d*dx*.661,y+d*dy*.661,h)
        k=scaled(colour,rng.uniform(.832,1.195))
        p.q((x,y,z),move(q,-dy*w,dx*w),(x+d*dx,y+d*dy,h-d*.286),
            move(q,dy*w,-dx*w,-w*.059),k,m=LEAF)

def bamboo(p,f,n,lean=1.641):
    rng=p.random
    for i in range(n):
        px,py=f.xy(rng.uniform(-.731,.731),rng.uniform(-.378,.378))
        z=grade(px,py)-.213
        col=rng.choice((0x607644,0x809552,0x697D46,0x788E4C))
        height=rng.uniform(5.6,9.35)
        tu=rng.uniform(-1.63,1.63);tv=lean*rng.uniform(.338,1.519)
        w=rng.uniform(.038,.068)
        def stalk(t):
            a,b=f.xy(t*tu,t*t*tv)
            return (px+a-f.x,py+b-f.y,z+t*height)
        for a,b in ((0,.311),(.311,.621),(.621,1.)):
            p.pipe(stalk(a),stalk(b),w*(1.-a*.616),col,m=LEAF,N=4,r2=w*(1.-b*.616),caps=False)
        for j in range(5):
            t=.415+.111*j
            theta=2.397*j+rng.uniform(-.72,.722)
            d=rng.uniform(1.047,1.798)
            dx,dy=cos(theta),sin(theta)
            a=stalk(t);b=move(a,dx*d,dy*d,rng.uniform(.196,.749))
            p.pipe(a,b,.017,0x6D784A,m=LEAF,N=3,caps=False,r2=.008)
            blade=rng.choice(SHADE_TREE)
            for k in range(6):
                cx,cy,cz=lerp(a,b,.171+k*.141)
                angle=theta+(-1)**k*rng.uniform(.426,1.336)
                u,v=cos(angle),sin(angle)
                l=rng.uniform(.431,.849)
                p.q((cx,cy,cz),(cx+u*.428*l+.072*v,cy+v*.428*l-.072*u,cz+.144),
                    (cx+u*l,cy+v*l,cz-rng.uniform(.024,.218)),
                    (cx+u*.457*l-.071*v,cy+v*.457*l+.071*u,cz+.098),blade,m=LEAF)

def small_flowers(p,x,y,z,col):
    a=p.random.uniform(.0,pi)
    tips=[(x+.079*cos(t+a),y+.079*sin(t+a),z+.042+.026*cos(3*t))for t in np.arange(6)*pi/3]
    for k,(u,v) in enumerate(ring(tips)):
        p.tri((x,y,z),u,v,scaled(col,1.+.16*(k%2)),m=LEAF)

def pot(p,x,y,z,r):
    rng=p.random
    p.revolve(x,y,[(z+h*r,w*r)for h,w in [(0,.723),(.252,.753),(.554,.926),
              (.696,.901),(.802,1.),(.878,1.),(.89,.851)]],0x7D5741,m=CERAMIC,N=11)
    p.revolve(x,y,[(z+r*.879,r*.859),(z+r*.914,r*.863)],0x4F4232,m=STONE,N=11)
    for i in range(10):
        a=i*2.368
        u=x+.643*r*cos(a);v=y+.613*r*sin(a)
        spray(p,u,v,z+r*.859,.478*r,rng.choice(SHADE_TREE))
        if i%2==0:small_flowers(p,u,v,z+r*1.197,rng.choice((0xF8CFBE,0xDDA346,0xAF4651)))
    spray(p,x,y,z+r*.907,r*.821,0x5C7233)

def courtyard(p):
    rng=p.random
    for i,(x,y) in enumerate(BED_SITES):
        z=grade(x,y)+.034;f=Frame(x,y,4.887,4.919,.041)
        f.floor(p,0,0,z+.156,f.w,f.d,.158,0x6E7064,BRICK)
        f.floor(p,0,0,z+.173,f.w-.311,f.d-.311,.031,0x697246,TURF)
        for s in SIDES:
            f.floor(p,0,s*2.374,z+.221,f.w,.167,.128,ROCK)
            f.floor(p,s*2.371,0,z+.221,.166,f.d,.129,ROCK)
        p.garden.tree(x,y,8.228 if i>1 else 9.769,2.853 if i>1 else 3.128,
                      1 if i%2==0 else 0,z=z+.109)
        for j in range(38):
            u=rng.uniform(-2.08,2.08);v=rng.uniform(-2.01,2.01)
            a,b=f.xy(u,v)
            if j<4:rock(p,a,b,z+.169,rng.uniform(.328,.609))
            spray(p,a,b,z+.157,rng.uniform(.331,.698),rng.choice(SHADE_TREE))
            if j%3==0:small_flowers(p,a,b,z+rng.uniform(.421,.529),0xF7D493 if j%2 else 0xBC4A4F)
    for k in (FRONT,DAXIE,SHI,CHAI,GONG):
        f=frame(k)
        for sign in SIDES:
            u=sign*(f.w*.5-1.257);v=-f.d*.5-.433
            x,y=f.xy(u,v)
            pot(p,x,y,grade(x,y)+.026,.455 if k==FRONT else .397)

def garden(g):
    p=PlaceSite(765)
    canopy(p)
    p.section('林下 · 花叶与竹丛',LEAF)
    for f in (WEST,EAST):
        for j in range(5):
            x=(j-2)*f.w*.164
            for s in SIDES:
                grove=f.offset(x,2.821*s)
                if STRUCTURES.distance(sh.Point(*grove.xy()))>1.16:bamboo(p,grove,5,-2.61*s)
    for x,y,n,a in [(-10.5,-76.105,5,2.89),(7.5,-77.06,6,-1.61),
                    (10.267,-51.,7,.5),(-9.66,-49.1,6,.291),(-3.774,12.74,6,1.359),
                    (4.619,14.08,5,-.581),(29.414,56.381,7,1.034),(27.557,52.471,6,-1.038),
                    (12.618,57.541,5,.212),(7.173,70.691,5,2.886),(36.633,87.036,6,-1.347),
                    (6.978,99.978,7,1.978),(24.861,103.91,5,-.833)]:
        bamboo(p,Frame(x,y,1,1,a),n)
    p.section('庭院 · 石砌花坛和盆栽',LEAF)
    courtyard(p)
    p.section('路边 · 林下小径与灌木',LEAF)
    rng=p.random
    strip=PATHS.buffer(1.994,quad_segs=2).difference(PATHS.buffer(.326))
    strip=strip.intersection(GROUND).difference(STRUCTURES.buffer(.548))
    strip=strip.difference(WALLS.buffer(.336)).difference(GARDEN.polygon())
    sh.prepare(strip)
    count=0
    for _ in range(7100):
        if count>=509:break
        x=rng.uniform(-49.,124.);y=rng.uniform(-91.,119.)
        if not sh.contains_xy(strip,x,y):continue
        z=grade(x,y)
        spray(p,x,y,z-.026,rng.uniform(.317,.827),rng.choice(SHADE_TREE))
        if count%6==0:rock(p,x,y,z-.023,rng.uniform(.219,.514))
        count+=1
    p.done(g,'草堂园林 · 松柏、竹影与庭花',[],[museum(54),museum(55),MAP],
           '辅助植被依据建筑、园路与水线避让布置，不代表树木普查。盆栽、庭院树池与花期为美术推定')
