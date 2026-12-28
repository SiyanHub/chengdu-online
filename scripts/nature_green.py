"""Planting, front tree grilles, and the small water gardens by Dongfeng Canal.
The large trees are city canopy instances, with deterministic local placement.
All heights are relative to the entry level. No ground raster is edited.
"""
from nature_plaza import *

# OSM 1195258089 and connected paths. Retain the local centre lines of
# the city's existing path network. Widths and planted edges are inferred.
CANAL=[(-143.5,-19.4),(-102.3,9.8),(-93.9,18.3),(-77.3,49.3),
       (-69.1,61.9),(-61.3,69.4),(-20.4,98.5),(-2.3,83.3)]
INNER=[(-2.3,83.3),(-36.1,60.2),(-67.1,27.8),(-108.9,-9.9)]
WALKS=[
    (CANAL,1.73),(INNER,2.39),
    ([(-203,-35.6),(-108.9,-9.9)],1.65),
    ([(-195.6,-33.6),(-169.6,-11.2),(-158.2,-3.7),(-88.9,28.1)],1.46),
    ([(-155.9,-73.1),(-156.7,-69.1),(-140.7,-39.1),(-108.9,-9.9)],1.65),
    ([(-108.9,-9.9),(-110,-37.9),(-75.1,-88.4)],2.17)]
SERVICE=[(123.6,-67.7),(112.9,-54.9),(110,-21),(65.5,29.5),(48.1,55.8),(19.8,79.1),(7,86.3),(-2.3,83.3)]
ROADS=sh.union_all([sh.LineString(line).buffer(4.18,quad_segs=3) for line in
        [SERVICE,[(48.1,55.8),(64.3,68.6),(70.2,75.6)]]])
BUFFER=sh.union_all([sh.LineString(line).buffer(w,quad_segs=3) for line,w in WALKS])
# OSM and design-plan bounds, trimmed at cycle paths, ancillary buildings
# and the north road. The wider two trunks above are kept clear of trees.
WEST=sh.Polygon([(-180.,-16.),(-177.,-35.),(-159.,-71.),(-145.,-87.),(-80.,-84.7),
                 (-71.,-75.),(-111.,-11.),(-83.,-6.),(-31.,47.5),(17.,79.),
                 (6.,109.),(-6.,122.),(-161.,7.2)])
REAR=sh.Polygon([(-10.4,116.),(14.8,108.),(132.,3.3),(161.,-37.),(127.,-43.8),
                 (121.,-69.7),(74.5,-74.),(81.6,-36.7),(68.,2.4),(43.5,46.8),
                 (10.9,73.6),(-1.,73.2)])
DRIVE=sh.Polygon([(71.6,34.9),(90.2,35.1),(130.,-5.),(114.2,-22.4),(100.,-19.5),(66.,20.8)])
# Water ribbons on the published masterplan. Adapted to the OSM paths.
BASINS=[
 [(717,713),(723,706),(756,698),(798,675),(860,650),(817,697),(800,708),(743,721),(720,721)],
 [(872,650),(881,623),(924,590),(953,550),(971,555),(975,581),(934,602),(912,614)],
 [(951,546),(962,515),(989,478),(1008,474),(1012,494),(993,513),(982,545),(967,551)],
 [(1014,484),(1031,446),(1044,429),(1072,417),(1108,399),(1112,425),(1087,450),(1058,472),(1028,486)]]
GREY=0x8D887F
FOLIAGE=(0x5C733E,0x61783B,0x738547,0x596537,0x7A8746)
PINK=(0xCB8093,0xCF95A0,0xC7858C,0xBA7980)
CREAM=(0xDCD0A4,0xE9DDBA,0xD3C193,0xC3B981)
LAVENDER=(0x9F80B3,0xBB8FD1,0xAA90C8,0x9583AF)

def turf(x,y):return grade(x,y)+.109
def paving_y(x,y):return grade(x,y)+.187

def pocket(p,rng,x,y,scale,hues,hgt=turf):
    # A clump with leaf blades and nodding seed panicles. Their roots
    # extend slightly into the grade. Light geometry for near views only.
    z=hgt(x,y)-.022
    H=rng.uniform(.56,.92)*scale
    for j in range(12):
        a=2.39996*j+H
        u=cos(a);v=sin(a)
        r=scale*rng.uniform(.13,.362)
        s=x+u*r*.19,y+v*r*.19
        k=H*rng.uniform(.63,1.03)
        p.tri((s[0]-v*.036,s[1]+u*.036,z),(s[0]+v*.039,s[1]-u*.039,z),
              (x+u*r,y+v*r,z+k*.88),rng.choice(FOLIAGE),m=LEAF)
        if j%2:continue
        root=(s[0],s[1],z)
        mid=(s[0]+u*r*.39,s[1]+v*r*.39,z+k*.76)
        tip=(x+u*r+.05,y+v*r,z+k*1.24)
        shoulder=pt(mid,tip,.377)
        w=scale*rng.uniform(.031,.061)
        p.tri(root,shifted(root,-v*.022,u*.022),pt(mid,shoulder,.16),0x879255,m=LEAF)
        p.q(mid,shifted(shoulder,-w*v,w*u),tip,shifted(shoulder,w*v,-w*u),rng.choice(hues),m=LEAF)

def meadow(p,rng,shape,n=218):
    bounds=shape.buffer(-.34,quad_segs=2)
    sh.prepare(bounds)
    lines=[((-152.,-23.),(-129.,-12.)),((-127.,-20.),(-112.,-10.)),
           ((-103.,3.),(-93.,13.)),((-87.,7.),(-69.,27.)),
           ((-89.,22.),(-81.,40.)),((-75.,30.),(-62.,57.)),
           ((-63.,61.),(-48.,73.)),((-48.,56.),(-23.,72.)),
           ((-48.,72.),(-24.,92.)),((-15.,80.),(-11.,86.))]
    for i,(a,b) in enumerate(lines):
        hues=[LAVENDER,CREAM,PINK][i%3]
        count=0
        for j in range(118):
            x,y=pt(a,b,rng.random())
            x+=rng.uniform(-3.2,3.2);y+=rng.uniform(-3.8,3.8)
            if sh.contains_xy(bounds,x,y):
                pocket(p,rng,x,y,(.76 if hues==LAVENDER else 1.22)*rng.uniform(.71,1.38),hues)
                count+=1
            if count>n//len(lines):break

def bollard(p,x,y,z):
    p.block(x,y,z+.353,.225,.194,.761,0x4F5351,m=METAL)
    p.block(x,y,z+.727,.236,.199,.093,RIM,bulb(HONEY,1.36),LED)
    p.block(x,y,z+.799,.263,.234,.059,DARK,m=METAL)
    p.luminaire(x,y,z+.724,3.76,.342)

def seat(p,x,y,a,z,width=3.64):
    def b(u,v,h,w,d,k,c,m):
        p.block(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+h,w,d,k,c,m=m,a=a)
    for u in (-.386*width,.386*width):
        b(u,0,.148,.226,.481,.503,GREY,STONE)
    for i in range(6):
        b(0,(i-2.5)*.105,.427,width,.096,.076,0x926C4E,WOOD)
    for v in (-.221,.221):
        b(0,v,.352,width-.096,.088,.074,DARK,METAL)
    for j in (-1,1):
        b((width*.5-.01)*j,0,.393,.042,.628,.13,STEEL,METAL)

def ribbon(p,rng):
    p.section('沿渠花园 · 两道游径和水岸',PAVE)
    inset=WEST.difference(ROADS).difference(COURT.buffer(.06))
    paths=BUFFER.intersection(inset)
    soft=inset.difference(paths)
    basins=[];mirrors=[]
    for row in BASINS:
        # Permit a low stone rim so the DEM need not be depressed.
        poly=sh.Polygon(pts(row)).buffer(1.38,quad_segs=2).buffer(-1.38,quad_segs=2)
        for g in sh.get_parts(poly.intersection(soft.buffer(-.728,quad_segs=2))):
            if g.area<21.:continue
            water=g.simplify(.211).buffer(-.18,quad_segs=2)
            raised=water.buffer(.281,quad_segs=2,join_style='mitre')
            level=max(turf(x,y) for x,y in water.exterior.coords)+.016
            p.extrude(water,level,level,0x3C5759,m=MIRROR)
            p.extrude(raised.difference(water),level-2.,level+.114,0x817F75,m=STONE)
            basins.append(raised)
            mirrors.append(p.reflection(water.centroid.x,water.centroid.y,level))
    soft=soft.difference(sh.union_all(basins))
    paving(p,soft,turf,0x7C854E,TURF,6.41)
    paving(p,paths,paving_y,0xC3BBAA,PAVE,4.99)
    edgewall(p,paths,paving_y,.419,GREY)
    band(p,paths.boundary,paving_y,0x9D9586,.217)
    p.section('花境 · 芒草、低花与林间坐凳',LEAF)
    meadow(p,rng,soft)
    obstructions=[]
    for line,side in ((CANAL,-1.),(INNER,-1.)):
        lane=sh.LineString(line)
        for i,t in enumerate(np.arange(7.31,lane.length-5.,11.61)):
            a,b=[lane.interpolate(t+r).coords[0] for r in [-.96,.96]]
            d,ang,q=edges(a,b)
            for w in ((1.25,-1.25) if line==CANAL else (2.14,-2.14)):
                x,y,_=q(d*.5,w*side,0)
                spot=sh.Point(x,y)
                if not paths.contains(spot):continue
                if i%4!=1:
                    bollard(p,x,y,paving_y(x,y))
                    obstructions.append(spot.buffer(.36,quad_segs=2))
                else:
                    seat(p,x,y,ang,paving_y(x,y))
                    obstructions.append(spot.buffer(2.11,quad_segs=2))
                break
    return soft.difference(sh.union_all(obstructions)),mirrors

def parking(p):
    # Bay markings on the servicing side. The original road and junction
    # run through the site uninterrupted, as they do in the base network.
    p.section('配套区 · 标线和树带',STONE)
    shape=DRIVE.difference(ROADS.buffer(.052))
    paving(p,shape,turf,0x797775,STONE,4.11)
    a,b=(81.89,32.51),(117.4,-4.77)
    d,ang,q=edges(a,b)
    for i in range(15):
        x=i*3.07
        line=sh.LineString([q(x,0,0)[:2],q(x+4.,-9.76,0)[:2]]).intersection(shape)
        band(p,line,turf,0xDAD7C1,.129,offset=.021)
    band(p,sh.LineString([a,b]).intersection(shape),turf,0xDAD7C1,.12,offset=.021)
    green=REAR.difference(sh.union_all([DRIVE,ROADS,COURT,WEST])).buffer(-.07)
    paving(p,green,turf,0x7B824C,TURF,6.41)
    return green

def woods(p,rng,green):
    # The old procedural trees give way only within strips around the
    # terrace, the building volumes, and the explicitly replanted bank.
    for x,y,w,d,a in [(1.,-21.,192.,117.,0),(-110.,-34.,79.,101.,0),
                      (-39.,34.,166.,42.,.658),(44.,38.,131.,83.,-.695),
                      (-134.,-29.,94.,39.,.639),(116.,-28.,57.,69.,0)]:
        p.garden.clear(x,y,w,d,a)
    keep=green.buffer(-1.47,quad_segs=2)
    sh.prepare(keep)
    sites=[]
    def plant(x,y,kind=None):
        if not sh.contains_xy(keep,x,y):return
        if any((x-u)**2+(y-v)**2<4.95**2 for u,v in sites):return
        r=rng.uniform(1.31,3.3)
        p.garden.tree(x,y,rng.uniform(4.8,7.77)+r,r,kind=kind,z=turf(x,y)-.09)
        sites.append((x,y))
    # Street-side and canal-side rows.
    for j in range(25):plant(-170+6.85*j,-2.2+5.04*j,0)
    for i in range(1092):
        if i%4==1:plant(rng.uniform(14,156),rng.uniform(-69.,99.))
        else:plant(rng.uniform(-172,7),rng.uniform(-86.,114.))
        if len(sites)>=167:break

def grille(p,rng,x,y):
    z=apron_level(x,y)+.049
    # Flush cast iron tree grille, in a square reveal in the plaza.
    p.block(x,y,z-.073,1.88,1.88,.143,0x525750,m=METAL)
    p.block(x,y,z-.004,1.63,1.63,.043,0x544C42,m=STONE)
    for j in range(11):
        if j in (4,5,6):continue
        p.block(x+(j-5)*.145,y,z+.027,.089,1.725,.031,STEEL,m=METAL)
    p.garden.tree(x,y,rng.uniform(5.,7.28),rng.uniform(1.53,2.03),0,z-.129)

def hedge(p,rng,seq,surface,depth=.68):
    body=sh.Polygon(seq)
    top=lambda x,y:surface(x,y)+depth
    paving(p,body,top,0x727D45,LEAF,2.23)
    edgewall(p,body,top,2.34,0x576538)
    band(p,body.boundary,surface,0x8C887B,.26,offset=.089)
    keep=body.buffer(-.126,quad_segs=2)
    sh.prepare(keep)
    for _ in range(round(body.area*1.82)):
        x0,y0,x1,y1=body.bounds
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
        if not sh.contains_xy(keep,x,y):continue
        H=top(x,y)+rng.uniform(-.117,.093)
        p.ellipsoid(x,y,H,.641,.551,rng.uniform(.15,.285),
                    rng.choice(FOLIAGE),m=LEAF,N=5,K=3)
        if rng.random()<.098:pocket(p,rng,x,y,.483,LAVENDER,top)

def apron(p,rng):
    p.section('展体退台 · 矮篱和树池',LEAF)
    for i in range(4):
        for j in range(3):
            grille(p,rng,-64.+i*6.438,-68.92-j*6.684+.042*i)
            grille(p,rng,76.+i*5.279,-50.07-j*5.238+.15*i)
    hedge(p,rng,[(-11.02,-50.93),(-1.23,-46.47),(-.52,-44.40),(-11.,-47.62)],lambda x,y:0,.59)
    hedge(p,rng,[(36.11,-38.14),(51.6,-38.41),(80.83,-36.18),(81.94,-40.2),
                 (58.6,-42.06),(36.26,-40.82)],apron_level,.72)
    for x,y in [(-37.7,-81.3),(70.1,-66.8),(-101.,-48.1)]:
        if not COURT.contains(sh.Point(x,y)):continue
        seat(p,x,y,0,apron_level(x,y))

def landscape(g):
    p=Site();rng=random.Random(0x773B)
    gardens,mirrors=ribbon(p,rng)
    green=parking(p)
    woods(p,rng,sh.union_all([gardens,green]))
    apron(p,rng)
    # These local stock prisms overlap the garden paths, terrace and
    # servicing area. Suppression is reversible when the detail unloads.
    p.submit(g,'东风渠 · 园路、浅水花园和树池',
             replaces=['c4127516','c4127519','c4127521','c4127541','c4127543','c1612744'],
             mirror=mirrors,sources=[LINK,PLANS,VIEWS,
                'https://www.openstreetmap.org/way/1195258089',
                'https://www.openstreetmap.org/relation/14370658'],
             estimate='园路中线据 OSM，宽度、浅池、植物种类和配置、座凳及停车线为示意')
