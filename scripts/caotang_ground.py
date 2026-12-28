"""The site's garden surface, original local paths and play connections."""
from caotang_water import *

PARK=sh.Polygon(BOUNDS[299409723])
QUARTER=sh.Polygon([(-22.,-101.),(16.,-100.),(35.,-89.),(62.,-66.),(82.,-34.),
                     (107.,-15.),(125.,4.),(177.,32.),(187.,63.),(154.,128.),
                     (107.,127.),(84.,104.),(50.,97.),(44.,127.),(-16.,129.),
                     (-33.,108.),(-46.2,77.),(-52.,24.),(-53.,-26.),(-44.,-68.)])
GROUND=QUARTER.intersection(PARK).difference(HOLES)
FLOWERS=WALKS[486564029]
OLD_PATHS={k:sh.LineString(p) for k,p in WALKS.items()}
PRIMARY_KEYS={1374953357,1374953358,1374953359,1374953360,1374953361,
              1374953362,1374953363,486545721}
# The public path visibly joins the front aisle at the right of each statue.
# Additional approach forks are confined to courtyards or thresholds.
GATE_HOUSE=(9.67,77.16)
NEW_PATHS=[
    ([(-.8,-6.7),(.8,-4.4),(1.62,-3.7),(1.62,4.68),(-.4,7.05)],1.137),
    ([(-2.,-42.),(-1.,-38.1),(2.51,-35.7),(2.34,-27.),(-.79,-23.41)],1.134),
    ([(-.99,40.52),(-1.398,46.93),(-1.746,48.22)],2.022),
    ([(-31.5,38.5),(-23.86,43.88),(-12.72,42.68)],1.222),
    ([(21.49,52.91),(21.36,58.62),B3[0],B3[1],(13.92,74.433),
      GATE_HOUSE,(11.955,82.52),(16.524,86.94),(18.391,90.843),HOUSE.xy(0,-3.041)],1.314),
    ([B4[0],B4[1],(9.573,73.037),GATE_HOUSE],1.149),
    ([(19.67,92.094),(18.637,95.871)],1.04),
    ([(21.74,76.1),(18.44,73.07),B3[1]],1.108),
    ([(38.,41.08),(57.1,34.113),(65.347,34.816),(72.87,43.292),(81.,49.85)],1.222),
    ([(97.6,50.5),(117.,31.4),(128.53,19.25),(142.74,12.82),(158.3,28.82),
      (162.1,36.6)],1.587),
    ([(95.11,48.22),(88.45,42.98),(83.31,40.42)],1.119),
    ([(5.6,90.7),(6.51,80.7),(9.67,77.16)],1.196)]
def walking():
    allpaths=[line.buffer(1.931 if k in PRIMARY_KEYS else 1.846 if k==486564029 else 1.316,
                   quad_segs=3,join_style='mitre') for k,line in OLD_PATHS.items()]
    allpaths.extend(sh.LineString(path).buffer(r,quad_segs=3,join_style='mitre') for path,r in NEW_PATHS)
    for k in (FRONT,CHAI,GONG,SHI,DAXIE):
        f=frame(k)
        allpaths.append(f.polygon(1.132))
    allpaths.extend([PAV.polygon(1.24),HOUSE.polygon(.671),sh.box(-16.89,-31.27,17.623,-1.193),
                     sh.box(-4.37,-78.61,3.774,-70.4),sh.box(-10.17,-88.69,5.61,-79.002),
                     sh.box(-10.44,31.64,8.01,47.23),sh.box(90.1,42.27,101.8,54.7)])
    # Extend to the planks. The recessed strips beneath each approach remain
    # the ordinary terrain at a slightly lower elevation.
    return sh.union_all(allpaths,grid_size=.001).intersection(GROUND)
PATHS=walking()
PLAIN=Frame(0.,0.,1.,1.)
def pieces(shape,h):
    if shape.is_empty:return
    a,b,c,d=shape.bounds
    # One sample on every shared grid corner. Tiny clipped polygon fragments
    # have no impact on movement and can be omitted.
    for i in range(floor(a/h),ceil(c/h)):
        for j in range(floor(b/h),ceil(d/h)):
            try:part=sh.clip_by_rect(shape,i*h,j*h,(i+1)*h,(j+1)*h)
            except sh.GEOSException:part=shape.intersection(sh.box(i*h,j*h,(i+1)*h,(j+1)*h))
            if part.area>.000011:yield part

def land(p,shape,colour,kind,h=2.19,lift=.044):
    for poly in pieces(shape,h):
        for vs,ix in triangulate(poly):
            pts=[(x,y,grade(x,y)+lift) for x,y in vs]
            p.mesh(pts,ix,colour,m=kind)

def trim(p,g,upper,depth,colour,kind):
    for part in sh.get_parts(g):
        if part.geom_type!='Polygon':continue
        for line in [part.exterior,*part.interiors]:
            points=sh.get_coordinates(sh.segmentize(line,1.231))
            for a,b in pairs(points):
                if dist(a,b)<.001:continue
                q=upper+grade(*a);s=upper+grade(*b)
                p.q(at(a,q-depth),at(b,s-depth),at(b,s),at(a,q),colour,m=kind)

def ground_plane(g):
    p=PlaceSite()
    p.section('青石园路和院坝',PAVE)
    bank=PATHS.buffer(.169,quad_segs=2).intersection(GROUND).difference(PATHS)
    # The path mesh and garden are adjacent patches, separated horizontally
    # to avoid dark, flickering bands where the terrain is not perfectly flat.
    land(p,PATHS,0xA19B8B,PAVE,h=1.887,lift=.034)
    land(p,bank,0x77766B,STONE,h=2.301,lift=.028)
    trim(p,PATHS,.034,.148,BASEMENT,STONE)
    p.section('林下苔地和岸线',TURF)
    turf=GROUND.difference(PATHS.buffer(.112,quad_segs=2))
    land(p,turf,0x72824C,TURF,h=2.829,lift=.001)
    trim(p,GROUND,.0,2.661,0x594D41,STONE)
    p.done(g,'杜甫草堂 · 游径和院坝',[],[MAP,way(299409723),*[way(n) for n in WALKS]],
           '保留地图园路中线，庭院补径、地坪、坡度及步道宽度按游玩尺度推定')
