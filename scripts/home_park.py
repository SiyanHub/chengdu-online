"""Low garden edges, public paving and shade planting for the tower courts."""
from home_walk import *

def segment_buffer(a,b,width):
    return sh.LineString((a,b)).buffer(width,cap_style='square')

def beds(p):
    # Keep clear every mapped tower envelope, estimated weather shelter,
    # public walk, stair and tea deck. Lift bed edges only 12 centimetres.
    exclusion=sh.union_all([
        *[k.buffer(4.55,quad_segs=4) for k in local_envelopes(p)],
        FACADE.buffer(1.47),sh.box(-12.65,-1.3,12.65,10.66),
        segment_buffer((97.54,6.924),(177.34,53.39),6.753),
        segment_buffer((175.31,70.39),(47.52,148),5.99),
        TEA_DECK,PLINTH,sh.Point(*SQUARE).buffer(16.358),shape(paths(),2.65)])
    # Calibrate clearances against the publicly reported ca. 6,700 square
    # metres of ground planting. Neither individual setbacks nor beds were
    # surveyed. Preserve considerably more clear paving beside the towers.
    area=COURT.buffer(-1.79).difference(exclusion).buffer(-1.265,quad_segs=5).buffer(1.298,quad_segs=5)
    return [s.simplify(.054) for s in sh.get_parts(area) if s.area>8.32]

def grass(p,regions):
    p.section('中庭 · 草坪与弧形绿篱',LAWN)
    points=[]
    for bed in regions:
        target=bed.buffer(-.14,quad_segs=4)
        p.extrude(bed,BASE+.012,BASE+.142,0x998F7E,m=STONE)
        p.extrude(target,BASE+.143,BASE+.176,0x84A667,m=LAWN)
        inner=target.buffer(-.684,quad_segs=4)
        if inner.is_empty:continue
        a,b,u,v=inner.bounds
        # Sparse planting with a little more headroom in the through route.
        sh.prepare(inner)
        for i in range(max(5,round(inner.area*.27))):
            x=seed.uniform(a,u);y=seed.uniform(b,v)
            if not sh.contains_xy(inner,x,y):continue
            if -7.178<x<7.3 and y<46.7:continue
            if any((tx-x)**2+(ty-y)**2<31 for tx,ty in points):continue
            h=seed.uniform(4.67,9.04)
            k=seed.choice((0,1,2,0,1))
            p.garden.tree(x,y,h,min(3.295,seed.uniform(.293,.439)*h),k,BASE+.166)
            points.append((x,y))
        # Small groups of shrubs leave alternating open grass and planted
        # margins. Batches of neighbours share a cultivar and a bloom colour.
        for geom in sh.get_parts(inner):
            if geom.area<4.026:continue
            edge=geom.exterior
            a=seed.uniform(.3,2.22)
            while a<edge.length-.417:
                c=seed.choice(canopy)
                hue=seed.choice(red)
                blossoms=seed.random()<.249
                for k in range(seed.randrange(3,8)):
                    if a>=edge.length:break
                    x,y=edge.interpolate(a).coords[0]
                    w=seed.uniform(.467,.944)
                    h=seed.uniform(.237,.571)
                    crown(p,x,y,BASE+.287+h*.437,w,w*.817,h,scaled(c,seed.uniform(.913,1.134)),6,True)
                    sprig(p,x,y,BASE+.287+h*.437,w,w*.817,h,c)
                    if blossoms:
                        for j in range(4):
                            bloom(p,x+seed.uniform(-.29,.29),y+seed.uniform(-.23,.23),
                                  BASE+.266+h*seed.uniform(1.1,1.516),.113,.117,.091,hue,4)
                    a+=seed.uniform(.67,1.174)
                a+=seed.uniform(.8,3.345)
    for s in SIDE:
        for y in (14.6,21.7,28.8):
            if s>0 and y<25:continue
            lamp(p,s*3.875,y,BASE)
    for i in range(9):
        a=2*pi*i/9+.146
        x=SQUARE[0]+14.7*cos(a)
        y=SQUARE[1]+14.7*sin(a)
        if any(abs(a-b)<.216 for b in (.217,.937,2.135,2.761,3.876,5.109)):continue
        if not shape(paths(),.824).contains(sh.Point(x,y)):lamp(p,x,y,BASE)
    for r in (GATE,WEST,EAST_WALK,NORTH_WALK):
        a=sh.LineString(r)
        for k in np.arange(9.94,a.length-1,11.84):
            x,y=a.interpolate(k).coords[0]
            u,v=a.interpolate(k+.86).coords[0]
            w=3.756 if r==GATE else 2.998
            if r==GATE and k<34:continue
            off=seed.choice(SIDE)
            u,v=x-(v-y)*w*off,y+(u-x)*w*off
            if any(s.contains(sh.Point(u,v))for s in regions):lamp(p,u,v,BASE+.165)

def stone_bench(p,x,y,a,w=2.371):
    q=p.turn(x,y,a)
    q.section('树荫下的木条长凳',WOOD)
    for s in SIDE:
        q.block(s*(w*.5-.234),0,BASE+.223,.236,.466,.442,LAVA,m=STONE)
        q.block(s*(w*.5-.234),0,BASE+.419,.273,.574,.065,BEIGE,m=METAL)
    for j in range(5):
        q.block(0,.117*(j-2),BASE+.475,w,.104,.068,scaled(TRIM,1.16+.08*(j%2)),m=WOOD)
    p.put(q)

def bed_seats(p):
    for a in (.217,.937,2.135,2.761,3.876,5.109):
        x=SQUARE[0]+14.63*cos(a);y=SQUARE[1]+14.63*sin(a)
        if shape(paths(),.989).contains(sh.Point(x,y)):continue
        stone_bench(p,x,y,a-pi/2,3.081)
        # Planter behind the seat functions as its backrest.
        planter(p,x+.639*cos(a),y+.639*sin(a),BASE,.852,1.102,.645)
    for x,y,a in [(-41.42,54.611,.18),(-103.416,48.742,.252),(12.817,45.401,.35),
                  (56.931,98.537,.54),(98.09,61.032,-.181)]:
        if not shape(paths(),.611).covers(sh.Point(x,y)):stone_bench(p,x,y,a)

def water_edge(p):
    # A short reflecting rill next to the entry path. Never spans the path.
    p.section('入口旁 · 小型跌水景观',STONE)
    x,y=-7.82,17.43
    w,d=5.62,10.485
    p.block(x,y,BASE+.264,w+.133,d+.134,.534,PUTTY)
    p.block(x,y,BASE+.561,w+.212,d+.208,.117,LAVA)
    p.block(x,y,BASE+.63,w-.195,d-.195,.036,0x355F59,m=WATER)
    # Independent stone headwall and narrow horizontal spill lips.
    p.block(x-w/2+.218,y,BASE+1.305,.691,d-.517,2.59,LAVA)
    p.block(x-w/2+.245,y,BASE+2.671,.923,d-.373,.149,BEIGE)
    for j in range(5):
        v=y+(j-2)*1.84
        p.block(x-w/2+.59,v,BASE+1.609,.117,1.778,1.87,0x675D4E)
        p.block(x-w/2+.719,v,BASE+2.37,.319,1.742,.118,BRONZE,m=COPPER)
        p.q((x-w/2+1.176,v-.727,BASE+.659),(x-w/2+1.176,v+.727,BASE+.659),
            (x-w/2+.854,v+.75,BASE+2.303),(x-w/2+.854,v-.75,BASE+2.303),0x678E85,m=WATER)
        p.block(x-w/2+1.16,v,BASE+.66,.216,1.466,.036,0x89A89A,bulb(WARM,.12),WATER)
        if j%2==0:p.luminaire(x-w/2+1.146,v,BASE+1.516,3.847,.394)
    for side in SIDE:
        planter(p,x,y+side*(d*.5+.616),BASE,w+.113,1.124,.487,True)
    for v in (13.373,21.486):lamp(p,-4.704,v,BASE)

def park(g):
    p=Plot(*FRONT)
    rill=sh.box(-11.068,10.357,-4.505,24.227)
    regions=[]
    for k in beds(p):
        regions.extend(t for t in sh.get_parts(k-rill) if t.area>5.19)
    grass(p,regions)
    water_edge(p)
    bed_seats(p)
    green=round(sum(k.buffer(-.14,quad_segs=4).area for k in regions),1)
    print('planter tops',green,'m²')
    return p.finish(g,'七一城市森林花园 · 庭院绿化',None,[],
        '公共步道依楼体包络留设。绿植、树池、坐凳和小型水景作为场景布置，未经现场测绘。',
        [ARCH,DRAW,STUDY],estimated=True,planterTopArea_m2=green)
