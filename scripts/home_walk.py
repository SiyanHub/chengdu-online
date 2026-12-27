"""Shared forecourt and public garden paths.

The estate boundary and building obstacles are measured on the OSM plan.
The route through the pocket gardens is a conservative scene design. It
does not represent an address, a right of entry or a surveyed access route.
"""
from home_gallery import *

# Local coordinates follow the mapped frontage along Xintai East Road.
GATE = [(0,.37),(0,30),(.66,35.31),(3.35,40.01),(8.28,44.16),
        (16.47,48.76),(31.91,51.43),(41.19,53.66),(48.44,59.17),
        (51.92,67.55),(52.24,76.61)]
WEST = [(7.983,43.563),(2.087,47.561),(-5.356,51.139),(-15.423,53.128),
        (-35.897,53.807),(-49.18,50.32),(-59.163,47.31),(-68.727,47.26),
        (-80.03,48.331),(-95.55,47.43),(-109.91,44.27),(-125.74,40.79),
        (-134.75,38.94),(-147.82,32.86),(-154.84,26.78)]
EAST_WALK = [(52.24,76.61),(58.36,70.57),(67.07,64.89),(76.39,61.079),
             (91.89,59.437),(109.76,56.23),(129.24,56.23),(165.24,56.23)]
NORTH_WALK = [(52.24,76.61),(51.01,89.102),(47.73,100.561),(43.94,113.49),(42.12,119.68)]
SPURS = [
    [(-129.53,39.843),(-130.41,34.11),(-129.78,27.77)],
    [(-83.92,48.142),(-78.693,45.43),(-75.09,42.28)],
    [(0,24.55),(-14.868,25.751),(-21.78,23.94)],
    [(51.38,70.082),(24.15,72.873),(15.03,82.09)],
    [(35.68,52.298),(31.31,38.86)],
    [(71.18,64.193),(77.728,52.44),(78.73,43.6)],
    [(91.89,59.437),(95.51,70.64),(95.05,82.34)],
    [(10.89,45.612),(10.124,31.257),(11.712,18.784),(11.712,9.39)],
    [(0,16.437),(12.77,16.437)],
    [(49.64,89.38),(58.72,98.638),(73.44,104.586),(85.43,103.04),(99.1,90.045)],
    [(-60.319,47.51),(-61.968,32.45),(-60.213,15.69),(-57.36,8.401)],
    [(42.557,54.79),(52.676,35.13),(56.937,22.193),(58.76,8.92)],
    [(112.16,56.714),(110.221,38.13),(109.235,21.477)]]
SQUARE = (51.923,76.766)
PATH_Z = BASE+.023
RAMP = 164.374,186.68,56.23,2.629
COURT = sh.Polygon([
    (-166.68,23.62),(-150.98,2.97),(-11.524,2.97),(-11.524,.352),
    (11.524,.352),(11.524,2.97),(100.62,2.97),(180.72,49.99),
    (187.27,65.01),(174.1,72.18),(40.11,154.53),(-36.629,68.359),(-145.77,52.997)]
    )-sh.box(RAMP[0],RAMP[2]-RAMP[3],191,RAMP[2]+RAMP[3])
PLINTH = sh.box(114.3,43.71,156.7,67.91)
TEA_DECK = sh.box(4.869,11.41,15.16,21.58)
FACADE = sh.box(-152.16,0,101.41,8.49)

def paths():
    return [(GATE,6.38),(WEST,3.832),(EAST_WALK,4.471),(NORTH_WALK,4.16)]+[(k,2.856) for k in SPURS]

def shape(paths,gap=0):
    return sh.union_all([sh.LineString(route).buffer(.5*w+gap,quad_segs=4)
                         for route,w in paths]).intersection(COURT)

def local_envelopes(p):
    return [sh.Polygon([p.local(x,y)for x,y in pts]) for pts in FOOTPRINTS]

def hardscape(p):
    types=paths()
    # Planar apron instead of a second copy of the terrain. Lower strata
    # have separate face heights so that the approach does not z-fight.
    p.section('公共院落 · 花岗岩铺装与镶边',PAVING)
    p.extrude(COURT,-1.33,BASE,TILE,m=MARBLE)
    edge=shape(types,.242)
    rim=shape(types,.154)
    walk=shape(types)
    p.extrude(edge-rim,PATH_Z,PATH_Z,LAVA,m=STONE)
    p.extrude(rim-walk,PATH_Z,PATH_Z,PEARL,m=STONE)
    p.extrude(walk,PATH_Z,PATH_Z,0xB4AEA1,m=PAVING)
    centre=sh.Point(*SQUARE)
    circles=((14.026,LAVA),(13.68,BEIGE),(11.382,SEPIA),
                (11.233,TILE),(5.781,PUTTY),(4.928,BEIGE),(0,0))
    for i,(r,c) in enumerate(circles[:-1]):
        ring=centre.buffer(r,quad_segs=24)-centre.buffer(circles[i+1][0],quad_segs=24)
        p.extrude(ring,PATH_Z+.014,PATH_Z+.014,c,m=MARBLE if i%2 else STONE)
    for j in range(16):
        a=j*pi/8
        u,v=cos(a),sin(a)
        x,y=SQUARE
        p.q((x+5.78*u+.059*v,y+5.78*v-.059*u,PATH_Z+.023),
            (x+11.241*u+.073*v,y+11.241*v-.073*u,PATH_Z+.023),
            (x+11.241*u-.073*v,y+11.241*v+.073*u,PATH_Z+.023),
            (x+5.78*u-.059*v,y+5.78*v+.059*u,PATH_Z+.023),BEIGE,m=COPPER)
    # Three broad inlaid strips make the axial public path legible from the gate.
    for i in range(13):
        y=9.47+i*1.89
        p.block(0,y,PATH_Z+.004,6.4,.077,.008,LAVA,m=STONE)
        for s in SIDE:
            p.block(s*2.739,y+.936,PATH_Z+.005,.164,1.789,.009,BEIGE,m=MARBLE)
    for x,y,w,d,a in [(0,20,35,56,0),(-73.25,25.14,148,57,0),
                      (81.6,38.11,145,65,.264),(49.21,83.38,114,81,.28),
                      (12.6,98.41,41,136,.606),(157.17,56.01,56,50,-.52),
                      (100.16,97.26,131,71,-.567),(41.236,132.254,55,47,0)]:
        p.garden.clear(x,y,w,d,a)

def forecourt(p,x1,x2,y=0,facade=True):
    # Follow the existing 32 m triangle surface, including the grade change
    # on the west side. The shopfront and carriageway are never moved.
    p.section('新泰东路 · 人行道与路缘压顶',MARBLE)
    n=ceil((x2-x1)/2.5)
    Xs=np.linspace(x1,x2,n+1)
    def at(x,v,d):
        return (x,v+y,p.surface(x,v+y)+d)
    for j in range(n):
        a,b=Xs[j:j+2]
        for u,v,z,c in [(-8.437,-8.123,.174,PUTTY),(-8.123,-6.86,.171,BEIGE),
                        (-6.86,-6.619,.172,LAVA),(-6.619,-3.338,.168,TILE),
                        (-3.338,-3.182,.17,BEIGE),(-3.182,1.27,.17,DOVE)]:
            p.q(at(a,u,z),at(b,u,z),at(b,v,z),at(a,v,z),c,m=MARBLE)
        v=-8.437
        p.q(at(a,v,-.11),at(b,v,-.11),at(b,v,.174),at(a,v,.174),BEIGE)
    if not facade:return
    for x in (-129.81,-101.823,-73.595,-44.284,-22.162,23.924,43.384,65.208,89.891):
        a=p.surface(x,-6.941)+.162
        planter(p,x,-6.914,a,2.916,1.289,trees=True)
        bollard(p,x+2.172,-7.442,a)
        bollard(p,x-2.17,-7.442,a)
    for s in SIDE:
        for dx in (5.42,7.46,9.52):
            bollard(p,s*dx,-7.13,p.surface(s*dx,-7.13)+.166)
    # Tactile strip along the entrance edge. Raised studs on the landing.
    for s in SIDE:
        for j in range(5):
            x=s*(2.739+.036*j)
            p.block(x,-4.969,p.surface(x,-4.969)+.18,.021,4.914,.016,0xCBB080,m=STONE)

def join(p,a,b,c,d):
    p.q(*[(x,y,p.surface(x,y)+.166) for x,y in (a,b,c,d)],TILE,m=MARBLE)

def walk_corner(p):
    # Continue the footway around the bend, maintaining the height of the
    # existing terrain at both ends. These two edges follow the shop wings.
    q=p.turn(100.14,1.534,atan2(47.3,86.7))
    forecourt(q,0,91.8,facade=False)
    p.put(q)
    q=p.turn(175.5,75.34,pi-atan2(106.2,173.))
    forecourt(q,0,147.117,facade=False)
    p.put(q)
    join(p,(99.565,-8.4),(104.214,-5.843),(100.128,1.58),(99.547,1.26))
    p.section('东侧转角 · 连接人行道的缓坡',MARBLE)
    # The east side of the plinth steps down about 1.5 m to the public
    # pavement. Use an open slope. No model of a private gate or lock.
    a,b,y,r=RAMP
    for j in range(5):
        u=45.47+j*5.953
        v=u+5.953
        l=lambda y:180.74-.176*(y-45.47)
        d=lambda y:194.31+.11*(y-45.47)
        join(p,(l(u),u),(d(u),u),(d(v),v),(l(v),v))
    join(p,(184.749,38.09),(194.31,45.47),(180.74,45.47),(182.736,41.8))
    join(p,(175.464,75.235),(197.58,75.235),(179.91,82.463),(177.65,78.99))
    low=p.surface(b,y)+.165
    p.q((a,y-r,BASE),(b,y-r,low),(b,y+r,low),(a,y+r,BASE),0xCEBEA9,m=MARBLE)
    for s in SIDE:
        v=y+r*s
        p.q((a,v,BASE),(b,v,low),(b,v,-1.18),(a,v,-1.18),PUTTY)
        p.beam((a,v,BASE+.102),(b,v,low+.102),.217,.224,PUTTY)
        p.beam((a,v,BASE+.972),(b,v,low+.972),.065,.077,BRONZE,m=METAL)
        for t in np.linspace(0,1,12):
            x=a+(b-a)*t
            z=BASE+(low-BASE)*t
            p.block(x,v,z+.511,.062,.062,.944,DARK,m=METAL)
    for x,y in ((190.6,48.761),(191.274,64.4),(187.711,72.818)):
        planter(p,x,y,p.surface(x,y)+.17,1.911,2.919,.57,True)

def grounds(g):
    p=Plot(*FRONT)
    hardscape(p)
    forecourt(p,-151.69,99.58)
    walk_corner(p)
    return p.finish(g,'七一城市森林花园 · 公共庭院',None,[],
        '地块和街线对应开源地图。按楼间可用宽度设置人行铺装及公共活动区。实际动线、植被和铺地未测绘。',
        [SITE,ARCH],estimated=True)
