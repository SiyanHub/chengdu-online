"""成都东站. The hall's long axis is local +x from west to east.

All heights here are relative to the western forecourt. Dimensions, the
different entrance levels and the modelling limits are in research/east.md.
"""
from placekit import (BLANK, COPPER, GLASS, LED, MARBLE, METAL, STONE,
                      Place, bulb, pi, sh, np)
from signs import letters

X, N, ANGLE, BASE = 7247., -3169., -22.22*pi/180, 7.
RX, RY = 222.9, 102.
DECK = 10.1
IVORY, CAP, STEEL, LIGHT, TINT = 0xdcd5c7, 0xf3eee2, 0x455960, 0xb7c4c6, 0x42626a
WARM, WHITE, COOL = (1., .72, .42), (1., .95, .84), (.64, .89, 1.)
BLUE, RED = 0x123c63, 0xce282f


def station():
    return Place(X, N, ANGLE, BASE)


def strip(p, points, width, color, lit=BLANK, m=METAL, offsets=(0, 0, 1)):
    """Thin visible strips. Reserve solids for structure and collision."""
    delta = np.asarray(offsets)*(.5*width)
    v = np.asarray(points)
    p.loft([v-delta, v+delta], color, lit, m, smooth=True)


def inscription(p, text, x, y, z, width, height, angle, col=CAP, lit=WHITE, **opts):
    letters(p, text, x, y, z, width, height, col, lit, LED, a=angle,
            thick=0, tol=.006, **opts)


def roof_height(x, y):
    # The terminal lip is almost level, its soffit is bowed.
    return 39.+1.9*(1-(x/RX)**2)*(1-(y/RY)**2)


def soffit(x, y):
    return 34.65+1.94*(y/RY)**2-.75*(1-(x/RX)**2)


def slot_center(x, y):
    return x+np.sign(x)*5.8*(1.-(y/72.)**2)


def slot_half(y):
    return 1.35+3.76*(1.-(y/72.)**2)


def roof(p):
    p.section('金属屋面 · 南北向八道弧形采光天窗', METAL)
    slots = np.arange(-147., 148., 42.)
    ys = np.linspace(-72., 72., 25)
    # Each light well cuts through both the outer skin and the suspended ceiling.
    # The reveals, glazing, mullions and return panels share the exact edges.
    cuts = [np.full(len(ys), -RX)]
    for x in slots:
        mid = slot_center(x, ys)
        cuts.extend((mid-slot_half(ys), mid+slot_half(ys)))
    cuts.append(np.full(len(ys), RX))
    for i, (left, right) in enumerate(zip(cuts, cuts[1:])):
        glass = i % 2
        g = np.linspace(0, 1, 3 if glass else 10)
        xs = left[:, None]*(1-g)+right[:, None]*g
        top = [[(x, y, roof_height(x, y)) for x in row] for y, row in zip(ys, xs)]
        low = [[(x, y, soffit(x, y)) for x in row] for y, row in zip(ys, xs)]
        if not glass:
            p.loft(top, 0xb8babc if i % 4 else 0xacaeb0, smooth=True)
            p.loft(low[::-1], 0xc7c7c4, bulb(WHITE,.19), smooth=True)
            for j, (a,b) in enumerate(zip(np.transpose(top,(1,0,2)),np.transpose(low,(1,0,2)))):
                if j in (0,len(g)-1):
                    p.loft([a,b], 0x9ba8a9, bulb(WHITE,.09), smooth=True)
                else:
                    strip(p, a+(0,0,.067), .105, 0x8a969b, offsets=(1,0,0))
                    strip(p, b-(0,0,.04), .14, 0x808e91, offsets=(1,0,0))
            continue
        p.loft(top, 0x537480, bulb(COOL,.47), GLASS, smooth=True)
        for end in (0,-1):
            p.loft([top[end],low[end]], 0xbcc1bb, smooth=True)
        for j in (0,1,-1):
            curve = np.asarray(top)[:,j,:]
            strip(p, curve+(0,0,.088), .32 if j==1 else .81, 0x637177, offsets=(1,0,0))
            if j != 1:
                p.loft([curve,curve+(0,0,.44)],0x667076,smooth=True)
                strip(p,curve+(0,0,.46),.41,0xc7c5bc, offsets=(1,0,0))
                curve = np.asarray(low)[:,j,:]-(0,0,.06)
                strip(p, curve, .29, CAP, bulb(WHITE,1.68), LED,(1,0,0))
        for row in top[1:-1]:
            strip(p, np.asarray(row)+(0,0,.09), .21, LIGHT, offsets=(0,1,0))
    for side in (-1,1):
        xs = np.linspace(-RX,RX,29)
        rows = [[(x,side*y,roof_height(x,y)) for x in xs] for y in (72,75,91,RY)]
        inner = [[(x,side*y,soffit(x,y)) for x in xs] for y in (72,75,91,RY)]
        for i, col in enumerate((0x717d87,0x98a0a2,0xabb1b4)):
            p.loft(rows[i:i+2], col, smooth=True)
            p.loft(inner[i:i+2], IVORY, bulb(WHITE,.19), smooth=True)
        p.loft([rows[-1],inner[-1]], IVORY, bulb(WARM,.32), smooth=True)
        for x in np.arange(-207,213,9):
            strip(p, [(x,side*y,roof_height(x,y)+.06) for y in (72,75,91,RY)],
                  .11, 0x8d989c, offsets=(1,0,0))
        for z in (36.75,38.74):
            strip(p,[(-RX,side*(RY+.04),z),(RX,side*(RY+.04),z)], .21,
                  CAP, bulb(WHITE,.84), LED)
        # Parallel roof maintenance tracks and the banks of pale smoke vents
        # are most visible from the upper city / oblique view.
        for y in (73.2,91.4,100.85):
            strip(p,[(x,side*y,roof_height(x,y)+.18) for x in xs],
                  .68,0x657074,offsets=(0,1,0))
        for x in np.arange(-126.,127.,42.):
            y=side*44.2
            h=roof_height(x,y)+.08
            p.block(x,y,h,14.3,7.9,.31,0x869196)
            for k in (-2,-1,0,1,2):
                p.block(x+2.62*k,y,h+.24,2.31,6.9,.36,0xdadbd4)
        for x in (175.2,202.4,216.9):
            y=np.linspace(-71.85,71.85,16)
            strip(p,[(x*side,t,roof_height(x,t)+.18) for t in y],.76,0x81898b,
                  offsets=(1,0,0))
        for y in np.linspace(-99,99,67):
            p.q((side*195,y,soffit(195,y)-.06),(side*222,y,soffit(222,y)-.06),
                (side*222,y+.071,soffit(222,y)-.06),(side*195,y+.071,soffit(195,y)-.06),
                0x827d74)
    p.section('进站大檐 · 浅浮雕回纹与立体站名', METAL)
    # The entrance elevation is wider at the lip. Two interlocked spirals
    # repeat on the pale fascia; no photograph or raster decal is embedded.
    for d in (-1, 1):
        for y in (-RY,RY):
            p.q((d*RX,y,39),(d*RX,y,soffit(RX,y)),(d*RX,.706*y,soffit(RX,72)),(d*RX,.706*y,39),IVORY)
        yy=np.linspace(-RY,RY,85)
        lip = [(d*(RX+.11),y,39.) for y in yy]
        toe = [(d*(RX+.1),y,soffit(RX,y)) for y in yy]
        p.loft([toe,lip],0xdad3c4, bulb(WHITE,.5), smooth=True)
        for line in (lip,toe):
            v=np.asarray(line)+(d*.17,0,0)
            strip(p,v,.31,CAP,bulb(WARM,1.34),LED)
        for y in np.linspace(-98,98,29):
            low=soffit(RX,y)+.4
            unit=(38.55-low)
            for s in (-1,1):
                seq=[(-.08,.98),(-2.63,.98),(-3.15,.72),(-3.15,.26),(-2.65,.04),
                     (-1.19,.04),(-.74,.26),(-.74,.51),(-1.09,.68),(-2.01,.68),(-2.01,.40),(-1.63,.40)]
                f=[(d*(RX+.22), y+s*x, low+unit*(t if s==1 else 1-t)) for x,t in seq]
                for a,b in zip(f,f[1:]):
                    dy,dz=b[1]-a[1],b[2]-a[2]
                    strip(p,[a,b],.203,0xc0ad93,bulb(WARM,.23),METAL,
                          np.array([0.,dz,-dy])/np.hypot(dy,dz))
        for j,c in enumerate('成都东站'):
            y=d*(j-1.5)*15.55
            for t in (-2.14,2.14):
                p.beam((d*220.6,y+t,39),(d*220.6,y+t,44.8),.21,.22,LIGHT)
                p.beam((d*214.4,y+t,39),(d*220.6,y+t,45.1),.16,.16,LIGHT)
            for z in (41.65,43.85):
                p.block(d*220.61,y,z,.17,6.58,.147,LIGHT)
            letters(p,c,d*220.82,y,44.25,7.41,5.16,0xd92130,(2.94,.079,.045),
                    LED,a=d*pi/2,thick=.43,style='serif',weight=900,tol=.0039)


def smoothed(nodes, r=.98):
    """A short quadratic fillet at the cast-steel branches."""
    points=np.asarray(nodes)
    path=[points[0]]
    for a,b,c in zip(points, points[1:],points[2:]):
        u=b+(a-b)*min(.48,r/np.linalg.norm(b-a))
        v=b+(c-b)*min(.48,r/np.linalg.norm(c-b))
        path.extend((1-t)**2*u+2*t*(1-t)*b+t*t*v for t in np.linspace(0,1,6))
    return path+[points[-1]]


def mask(p,d,cy):
    # Separate front and rear steel frames are linked across the overhang.
    p.section('三星堆青铜面具造型钢柱 · 弧形双翼与鎏金纹样', COPPER)
    ribs=[]
    for s in (-1,1):
        for path in [[(.78,DECK),(3.78,21.64),(5.09,25.67),(6.63,26.87),
                      (18.76,30.32),(19.68,31.67),(20.,35.93)],
                     [(3.7,21.2),(5.22,21.75),(17.46,24.61),(18.9,26.2),(19.83,32.38)]]:
            line=smoothed([(s*u,z) for u,z in path],1.55)
            ribs.append(sh.LineString(line).buffer(1.03,cap_style='flat',join_style='round',quad_segs=3))
    cast=sh.orient_polygons(sh.union_all(ribs).simplify(.034))
    def place(u,v,h):
        return d*h, cy+d*u, v
    for x,col in ((205.6,0x17615b),(217.6,0x207b70)):
        p.extrude(cast,x-1.08,x+1.08,col,(.015,.167,.112),METAL,fn=place)
        # Slim rubbed metal at the front of the curved lips.
        if x>210:
            edge=cast.difference(cast.buffer(-.074,join_style='mitre'))
            p.extrude(edge,x+1.092,x+1.092,0x509985,(.016,.38,.264),COPPER,fn=place)
    for y,z in ((.0,11.44),(-4.01,22.),(4.01,22.),(-19.,30.8),(19.,30.8)):
        p.block(d*211.55,cy+y,z,12.1,1.51,1.04,0x1b5d54)
    for x in (206.71,218.75):
        core=sh.Polygon([(-3.55,27.15),(-3.08,26.95),(-1.96,21.36),(1.96,21.36),
                         (3.55,27.15)]).buffer(.23,quad_segs=3)
        p.extrude(core,x-.73,x,0x165850,(.028,.193,.163),COPPER,fn=place)
        gold=0xb29c64
        for s in (-1,1):
            path=[(.11,25.94),(.63,25.94),(.63,25.46),(.3,25.46),(.3,24.86),
                  (1.06,24.86),(1.46,26.69),(2.71,26.69),(2.71,26.12),(2.09,26.12),
                  (2.09,25.64),(2.44,25.64),(2.44,25.1),(1.81,25.1),(1.54,24.18),
                  (1.97,24.18),(1.97,23.62),(1.35,23.62),(1.79,22.09),(.96,22.09),
                  (.96,22.66),(.4,22.66),(.4,23.07),(.01,23.07)]
            trace=sh.LineString([(s*u,v) for u,v in path]).buffer(.073,join_style='mitre')
            p.extrude(trace,x+.053,x+.053,gold,bulb(WARM,.64),COPPER,fn=place)


def entry(p,d):
    z0=DECK if d==1 else 0
    a=d*pi/2
    p.section('东进站口' if d==1 else '西进站口',STONE)
    for s in (-1,1):
        # Staggered pale screens reveal a recessed darker glass wall. The
        # diminishing return at each outside corner matches the sloping gable.
        p.block(d*192.85,s*62.5,(29.6+z0)/2,6.6,58.,29.6-z0,TINT,
                (.047,.065,.071),GLASS)
        p.block(d*194.,s*33.1,(29.6+z0)/2,7.2,1.2,29.6-z0,IVORY)
        p.block(d*192.3,s*82.35,(DECK-5.)/2,7.,17.8,DECK+5.,0xa39e92)
        for i in range(19):
            z=1.15+1.51*i
            if z<z0-.22:continue
            end=94.-.128*z
            p.block(d*197.02,s*(end+33.)*.5,z,1.47,end-33.,.765,IVORY,
                    bulb(WARM,.137),STONE)
            p.block(d*193.43,s*(end-.36),z,5.84,.75,.76,0xcfc8bc)
            for j in range(7):
                y=34.25+8.38*j+4.19*(i%2)
                if y>end-1.:continue
                p.block(d*196.91,s*y,z+.73,1.32,1.03,.825,0xb9b3a7,
                        bulb(WARM,.106),METAL)
        p.block(d*196.65,s*61.83,29.41,2.85,58.25,1.04,IVORY)
        # The west entrance passes under the raised side terraces. The east
        # plaza is at hall level, hence the feet of the columns remain visible.
        p.block(d*208.1,s*68.1,DECK-.58,34.4,69.2,1.16,0xc7b5a4,bulb(WARM,.15))
        p.block(d*208.1,s*68.1,DECK+.09,34.4,69.2,.18,0xbfbebb,BLANK,MARBLE)
        for y in (34.7,51.1,74.6,99.5):
            for x in (202.,222.4):
                p.beam((d*(x+1.89),s*y,-3.25),(d*x,s*y,DECK-.41),
                       1.65,2.55,0xc5b6a5)
        if d==-1:
            p.block(d*224.87,s*53.04,8.15,1.17,37.,3.32,0xd2bdab,bulb(WARM,.145))
            p.block(d*225.56,s*53.04,8.05,.167,32.4,2.62,0x842830,
                    (.25,.022,.014),METAL)
            inscription(p, '成都东站' if s==1 else '西广场进站口',
                        d*225.68,s*53.04,8.03,13.5 if s==1 else 19.1,1.55,a)
        else:
            p.block(d*211.,s*68.,5.,27.,67.,10.,0xaaa394)
    p.section('单索幕墙与双语站名',GLASS)
    p.block(d*195.48,0,32.76,.31,166.,6.18,0x335460,bulb(WARM,.27))
    for j in range(8):
        p.block(d*195.87,0,29.91+.628*j,.64,166.2,.175,LIGHT,bulb(WARM,.18),METAL)
    p.block(d*196.44,0,29.27,1.42,65.85,1.17,IVORY,bulb(WARM,.135),STONE)
    z1=z0+5.51
    p.block(d*196.11,0,(28.72+z1)/2,.23,65.2,28.72-z1,0x264956,
            (.092,.178,.224))
    for y in np.arange(-32.5,32.6,2.5):
        p.block(d*196.31,y,(z1+28.7)/2,.094,.095,28.7-z1,STEEL,BLANK,METAL)
    for z in np.arange(z1,28.7,1.72):
        p.block(d*196.303,0,z,.089,65.,.077,STEEL,BLANK,METAL)
    for i,y in enumerate(np.arange(-30.,31.,5.)):
        if i%2:continue
        for z in np.arange(z1,28.6,3.44):
            p.q((d*196.41,y-.101,z),(d*196.41,y,z+.101),(d*196.41,y+.101,z),
                (d*196.41,y,z-.101),LIGHT,BLANK,METAL)
    p.block(d*197.05,0,23.88,.23,50.,.145,STEEL,BLANK,METAL)
    letters(p,'CHENGDUDONG RAILWAY STATION',d*197.29,0,24.45,47.8,2.19,RED,
            (2.43,.069,.042),LED,a=a,thick=.099,weight=760,tol=.006)
    p.block(d*197.2,0,z0+4.64,2.19,65.3,1.81,0x163853,(.023,.085,.147),METAL)
    for j in range(-3,4):
        y=j*9.32
        # Alternating open portals and inset panes. Keep the middle path clear.
        if abs(j)%2:
            p.block(d*196.53,y,z0+1.89,.1,9.28,3.78,TINT,bulb(COOL,.29))
            for i in (-3.1,-1.55,0,1.55,3.1):
                p.block(d*196.66,y+i,z0+1.89,.12,.087,3.78,LIGHT,BLANK,METAL)
            p.block(d*196.75,y,z0+1.18,.08,9.2,.117,0xb1bbb9,BLANK,METAL)
        else:
            for k in (-1,1):
                p.block(d*197.1,y+k*4.42,z0+1.94,2.25,.49,3.88,IVORY,bulb(WHITE,.25),METAL)
                p.block(d*197.77,y+k*3.73,z0+1.81,.09,1.19,3.62,0x556c78,bulb(WHITE,.22))
            p.block(d*197.02,y,z0+3.78,2.57,9.27,.139,CAP,bulb(WARM,1.42),LED)
            inscription(p, '东进站口' if d==1 else '西进站口',d*198.35,y,z0+4.67,5.72,.81,a)
    for y in (-49.,49.):
        mask(p,d,y)
    p.section('门楣 · 导向牌与不锈钢门斗', METAL)
    for y in (-26.,26.):
        p.block(d*201.,y,z0+2.66,.34,9.,2.38,STEEL)
        p.block(d*201.21,y,z0+2.65,.1,8.74,2.15,0x132a36,(.018,.065,.116))
        for k in range(3):
            p.block(d*201.3,y,z0+2.05+k*.4,.035,7.7-k,.095,0xd79b54,
                    bulb(WARM,.41),LED)
        inscription(p, '进站  ENTRANCE',d*201.39,y,z0+3.35,6.6,.431,a,CAP,WARM)
        for s in (-1,1):
            p.block(d*201.,y+4.*s,z0+.95,.32,.24,1.9,LIGHT)
    for y in np.arange(-31.5,31.6,3.):
        if abs(y)<4. or 17.<abs(y)<21.:continue
        p.revolve(d*207.6,y,[(z0,.215),(z0+.09,.215),(z0+.16,.151),
                             (z0+.79,.151),(z0+.87,.121)],LIGHT,N=9)
        p.revolve(d*207.6,y,[(z0+.52,.155),(z0+.62,.155)],0xb33332,N=9,caps=False)
    for y in (-19.,0.,19.):
        p.luminaire(d*203.,y,z0+.04,12.,.78,1)


def concourse_sides(p):
    # Upper entrance terraces meet the *rendered* bridge edge. The bridge's
    # approach slope is steeper than the photo, so make the adjustment within
    # this 24 m apron and leave existing street and track elevations untouched.
    p.section('南北高架落客平台 · 幕墙与收分柱廊', GLASS)
    for s,points in ((-1,[(-150,3.52),(-101,3.),(-73,1.52),(-59,2.35),(-46,2.39),
                          (-32,2.25),(-18,2.44),(-4,2.56),(10,2.74),(23,2.89),(37,2.64),
                          (51,2.93),(65,3.30),(79,4.31),(92,5.11),(106,5.51),(134,5.08),(160,4.88)]),
                     (1,[(-150,3.41),(-119,3.35),(-99,3.15),(-85,3.10),(-71,2.99),
                         (-57,2.89),(-43,2.82),(-29,2.84),(-15,2.87),(-1,2.94),(13,3.1),
                         (27,3.19),(41,3.43),(55,3.67),(69,4.08),(83,4.5),(97,4.87),
                         (111,4.89),(125,4.48),(139,4.14),(151,3.93),(164,3.7)])):
        lower=[];upper=[]
        for x,h in points:
            y=99.08-.002*x
            if x < -100:y+=min((-100-x)*.2,5.4)
            if x > 135:y+=(x-135)*.16
            lower.append((x,s*(y+.15),h+.075))
            upper.append((x,74.7*s,DECK))
        p.loft([upper,lower],0xb6b6b0,bulb(WHITE,.114),MARBLE)
        p.loft([lower,np.asarray(lower)-(0,0,.62)],IVORY,BLANK,STONE)
        for t in (.19,.57,.87):
            line=np.asarray(upper)*(1-t)+np.asarray(lower)*t+(0,0,.036)
            strip(p,line,.23,0x838583,offsets=(0,1,0))
        p.block(0,s*75.,22.8,380.,.24,15.4,TINT,bulb(WHITE,.25))
        p.block(0,s*75.,32.1,380.,.43,3.25,0x344658,bulb(WHITE,.16))
        for sign in (-1,1):
            p.block(sign*98.75,s*75.,12.6,182.5,.21,5.12,TINT,bulb(WARM,.22))
        for i in range(-58,59):
            x=i*3.25
            floor=15.18 if abs(x)<7.5 else DECK
            p.block(x,s*75.16,(33.9+floor)*.5,.154,.32,33.9-floor,
                    0x889497,bulb(WHITE,.08),METAL)
        for z in np.linspace(15.3,33.7,10):
            p.block(0,s*75.2,z,380.,.17,.162,LIGHT,BLANK,METAL)
        for x in np.arange(-178.5,179,21.):
            floor=DECK if x<-150 or x>150 else np.interp(x,*zip(*points))+2.29
            cx=x+np.sign(x)*1.1
            foot=(cx,s*84.75,floor)
            p.beam(foot,(x,s*89.4,35.92),2.92,2.56,IVORY,bulb(WARM,.21),STONE)
            strip(p,[(cx-.98,s*86.1,floor+.1),(x-.98,s*90.72,35.69)],.127,
                  CAP,bulb(WARM,.79),LED,(1,0,0))
        p.block(0,76.*s,15.6,21.,2.8,2.22,BLUE,bulb(COOL,.09),METAL)
        p.block(0,77.9*s,16.9,22.,7.,.42,LIGHT,bulb(WHITE,.22),METAL)
        inscription(p,'北进站口' if s==1 else '南进站口',0,s*77.46,15.6,9.,1.03,
                    pi if s==1 else 0)
        for x in (-7.4,-3.7,3.7,7.4):
            p.block(x,s*75.26,12.4,.42,1.03,4.6,IVORY,BLANK,METAL)
        for end in (-1,1):
            p.block(190.2*end,53.7*s,17.8,.4,43.5,35.6,TINT,bulb(WHITE,.22))
            p.block(193.16*end,75.*s,32.67,6.6,.17,6.54,STEEL,BLANK,METAL)
            p.block(193.3*end,75.*s,22.5,6.7,.26,25.2,TINT,bulb(WHITE,.18))


def steps(p):
    # The centre run and flanking flights use actual risers. A 0.37 m tread
    # fits the walking collider both uphill and downhill frame by frame.
    p.section('西入口 · 分层前厅与三道踏步', MARBLE)
    p.block(-177.,0.,-.67,42.,150.,1.34,0xc5c3bc,bulb(WHITE,.19))
    count=60
    x0,x1=-178.8,-156.
    for i in range(count):
        start=x0+(x1-x0)*i/count
        stop=x0+(x1-x0)*(i+1)/count
        z=DECK*(i+1)/count
        p.block((start+stop)/2,0,z*.5,stop-start,26.,z,0xc1bbb1,bulb(WHITE,.27))
        p.q((start,-13,z+.012),(start+.09,-13,z+.012),(start+.09,13,z+.012),
            (start,13,z+.012),0x807d72,bulb(WARM,.11),METAL)
    for s in (-1,1):
        p.block(-169.,s*44.,DECK*.5,26.,62.,DECK,0x967f69,bulb(WARM,.17),STONE)
        p.block(-169.,s*44.,DECK+.035,26.,62.,.07,0xb9b6af,bulb(WHITE,.21))
        for y in (s*4.25,s*12.95):
            p.beam((x0-.45,y,.93),(x1+.33,y,DECK+1.04),.24,.19,0x34434c,BLANK,METAL)
            p.beam((x0,y,.53),(x1,y,DECK+.53),.15,.88,TINT,bulb(WHITE,.25),GLASS)
            p.beam((x0,y,.13),(x1,y,DECK+.13),.37,.16,0xc7bcb0,bulb(WARM,1.57),LED)
        for y in np.arange(18,74,6.7):
            p.block(-182.17,s*y,3.8,.33,6.,6.6,TINT,bulb(WHITE,.16),GLASS)
            p.block(-182.67,s*y,7.32,1.36,6.7,.42,CAP,bulb(WARM,.84),METAL)
        p.block(-188.,s*47.,12.52,.25,55.,24.91,TINT,bulb(WHITE,.085),GLASS)
        for y in (-16.,16.):
            p.block(-183.,s*46+y,DECK+.67,.19,22.,1.31,TINT,bulb(WHITE,.13),GLASS)
        p.luminaire(-188.,s*9.,.02,10.,1.,1)
    p.block(-180.7,0.,10.72,.57,17.,2.09,BLUE,bulb(COOL,.109),METAL)
    inscription(p,'候车大厅  ↑',-181.01,0,10.83,10.2,1.08,-pi/2)
    for y in (-7.8,7.8):
        p.block(-180.7,y,22.75,.19,.19,22.1,STEEL,BLANK,METAL)


def chairs(p,x,y):
    # Folded sheet seats and backrest. Shared cross-section saves individual
    # chair boxes while the arms and steel frame retain a readable cadence.
    z=DECK
    for d in (-1,1):
        u=[(.02,.99),(.161,.54),(.23,.456),(.646,.443),(.694,.38)]
        p.loft([[(x+w,y+d*a,z+h) for a,h in u] for w in (-3.3,3.3)],
               0x37749d,bulb(COOL,.077),METAL)
    for w in (-2.51,2.51):
        p.block(x+w,y,z+.21,.155,.65,.42,STEEL,BLANK,METAL)
    for w in np.linspace(-3.3,3.3,11):
        p.q((x+w-.028,y-.634,z+.555),(x+w+.028,y-.634,z+.555),
            (x+w+.028,y+.634,z+.555),(x+w-.028,y+.634,z+.555),
            LIGHT,bulb(WHITE,.11),METAL)


def hall(p):
    p.section('高架候车厅 · 浅色板材与中轴导向', MARBLE)
    p.block(20.25,0.,DECK-.77,352.5,150.,1.54,0xc8c7c3,bulb(WHITE,.21))
    for s in (-1,1):
        for y,w,c in ((8.53,.27,0x8b8d8d),(9.05,.36,0x6d7376),(17.95,.41,0xaeaca3),
                      (21.43,.15,0xdfb458),(44.57,.29,0x676f72),(61.51,.17,0x828489)):
            p.q((-156,y*s,DECK+.026),(193.,y*s,DECK+.026),(193.,(y+w)*s,DECK+.026),
                (-156,(y+w)*s,DECK+.026),c,bulb(WHITE,.1))
        for j in range(-7,10):
            x=j*21.
            p.q((x-.079,9.12*s,DECK+.039),(x+.079,9.12*s,DECK+.039),
                (x+.079,74.8*s,DECK+.039),(x-.079,74.8*s,DECK+.039),0x9e9d99)
            if j%2:continue
            for y in (11.3,62.7):
                p.block(x,s*y,DECK+11.5,1.51,1.51,23.1,0xd4d1cb,bulb(WHITE,.24),STONE)
                p.block(x,s*y,DECK+1.08,1.67,1.67,2.16,0x8a8680,BLANK,METAL)
                p.block(x,s*y,32.71,2.,2.,2.9,IVORY,bulb(WARM,.17),METAL)
                p.block(x,s*y,30.9,1.74,1.74,.29,CAP,bulb(WARM,1.81),LED)
                for m in (-1,1):
                    p.beam((x,s*y,29.61),(x+m*6.1,s*y,34.83),.38,.37,IVORY,bulb(WHITE,.31),METAL)
        for x in (-118.,-20.,79.,169.):
            p.luminaire(x,s*8.,DECK+.02,20.,.43,1)
    for y in np.arange(-69.,70.,6.):
        z=soffit(0.,y)-.28
        p.block(0.,y,z,385.,.32,.44,LIGHT,bulb(WHITE,.25),METAL)
        for x in np.arange(-179,180,11.3):
            p.q((x-1.,y-.18,z-.26),(x+1.,y-.18,z-.26),(x+1.,y+.18,z-.26),
                (x-1.,y+.18,z-.26),0xfff5e5,bulb(WHITE,2.21),LED)
    p.section('A、B 检票区 · 成对编号、座席与闸机', METAL)
    for s in (-1,1):
        letter='A' if s==1 else 'B'
        for j in range(12):
            x=-99.+21.5*j
            y=49.1*s
            p.block(x,y,DECK+4.8,12.76,.47,2.44,0x163757,(.006,.061,.143))
            p.block(x,y,DECK+6.06,13.2,.57,.121,CAP,bulb(COOL,1.42),LED)
            for n in (0,1):
                cx=x+(2*n-1)*3.14*s
                inscription(p,letter+str(2*j+2+n),cx,y-s*.26,DECK+4.84,3.81,1.6,
                            0 if s==1 else pi)
                p.block(x+(2*n-1)*6.19,y,DECK+1.88,.31,.36,3.76,LIGHT)
            p.block(x,y+s*5.1,DECK+1.24,12.21,.21,2.48,0x506372,bulb(COOL,.21),GLASS)
            for k in (-2,-1,0,1,2):
                p.block(x+k*2.09,y,DECK+.47,.49,2.22,.94,0x91a6ad)
                p.block(x+k*2.09,y-s*.87,DECK+.968,.41,.29,.051,0x68dfba,(.019,2.39,1.13),LED)
            for sign in (-1,1):
                for dist in (25.,29.,33.,37.,41.):
                    if abs(x+sign*4.1)<9.5:continue
                    chairs(p,x+sign*4.1,s*dist)
    for x in (-115.,-32.,52.,136.):
        p.block(x,0,DECK+6.61,.5,17.42,2.66,BLUE,(.025,.092,.149))
        for s in (-1,1):
            p.block(x,s*7.98,25.82,.116,.116,17.25,LIGHT)
            inscription(p, 'A 区   ↑   B 区' if s==-1 else 'B 区   ↑   A 区',
                        x+.26*s,0,DECK+7.04,11.92,1.21,s*pi/2)
            inscription(p,'A  GATES    |    B  GATES' if s==-1 else 'B  GATES    |    A  GATES',
                        x+.26*s,0,DECK+5.91,10.32,.44,s*pi/2,CAP,bulb(WHITE,.819))


def gallery(p):
    # The retail gallery is indicative. No store identity, timetable or claim
    # of current ticket availability is attached to the scene.
    p.section('候车厅商业夹层 · 灯带与玻璃护栏',METAL)
    for s in (-1,1):
        for sign in (-1,1):
            x=91.*sign
            p.block(x,s*67.,17.63,137.,15.79,1.25,0xc9c5b6,bulb(WHITE,.34),STONE)
            p.block(x,s*59.,17.78,137.,.38,.79,0x9e876a,bulb(WARM,.37))
            p.block(x,s*58.79,17.16,137.,.09,.124,CAP,bulb(WARM,1.31),LED)
            p.block(x,s*59.2,18.83,137.,.131,1.3,TINT,bulb(COOL,.15),GLASS)
            p.block(x,s*59.17,19.5,137.,.21,.109,LIGHT,bulb(WHITE,.31))
            for cx in np.linspace(x-68.35,x+68.35,45):
                p.block(cx,s*59.13,18.84,.087,.24,1.26,LIGHT)
            p.block(x,s*70.,24.2,137.,9.34,.45,0xc8c4bb,bulb(WHITE,.33),STONE)
            for i in range(10):
                u=x+(i-4.5)*13.7
                color=(0x73583e,0x84453d,0x486e62,0x4f5253,0xbd9353)[i%5]
                p.block(u,s*71.19,21.03,13.53,5.96,5.56,0x44575d,bulb(WARM,.28),GLASS)
                p.block(u,s*67.88,23.17,13.44,1.04,1.76,color,bulb(WARM,.128))
                p.block(u,s*67.55,22.25,12.93,1.61,.12,IVORY,bulb(WARM,1.11),LED)
                for t in (-5.91,-2.16,2.16,5.91):
                    p.block(u+t,s*68.16,20.22,.12,.54,3.98,STEEL)
                if i%3==1:
                    word=('餐饮','便利店','茶饮')[i//3]
                    inscription(p,word,u,s*67.32,23.09,5.32,.97,0 if s==1 else pi,
                                CAP,bulb(WARM,1.68))
                p.block(u,s*70.9,12.86,13.57,6.62,5.51,0x44616d,bulb(COOL,.14),GLASS)
                p.block(u,s*67.31,15.61,13.49,.91,.87,0x305168,bulb(COOL,.144))
        # Bring the glazing fasteners to the inside as well. This avoids a
        # single continuous mirror behind the waiting seats.
        for x in np.arange(-188.,191.,4.2):
            p.block(x,s*74.84,24.7,.122,.142,18.21,STEEL)
        for z in np.arange(15.1,34.,2.16):
            p.block(0.,s*74.81,z,379.,.124,.124,0x839396)
    p.section('候车区服务台与导向灯箱',METAL)
    for x,y in ((-55.,17.4),(92.,-17.4)):
        p.revolve(x,y,[(DECK,3.63),(DECK+.36,3.77),(DECK+1.03,3.61)],
                  0xdbd5c5,bulb(WHITE,.23),STONE,N=24,d=.69)
        p.revolve(x,y,[(DECK+1.03,3.84),(DECK+1.18,3.91)],0x31526a,
                  bulb(COOL,.38),METAL,N=24,d=.69)
        p.block(x,y,DECK+2.48,1.72,.88,3.4,LIGHT)
        p.block(x,y,DECK+4.2,6.18,1.11,1.26,BLUE,bulb(COOL,.132))
        for s in (-1,1):
            inscription(p,'服务台',x,y+s*.59,DECK+4.21,3.57,.73,pi if s==1 else 0)
        for dx in (-1.61,1.61):
            p.block(x+dx,y,DECK+1.58,1.02,.21,.62,STEEL)
            p.block(x+dx,y,DECK+1.27,.21,.23,.23,LIGHT)
        p.luminaire(x,y,DECK+.08,7.92,.61,1)


def rail_cover(p):
    # Track centre offsets at local y=0, sampled from the 26 OSM polylines.
    # Do not paint a second set of tracks over the live street mesh.
    rails=np.array([-113.7,-107.2,-91.3,-85.,-70.1,-64.7,-47.7,-42.4,-27.8,-21.9,
                    -6.,.1,15.1,21.5,36.1,42.2,57.5,63.8,80.9,86.8,101.6,108.,122.8,
                    129.9,143.8,151.1])
    platforms=[(-122.,11.)]+[((a+b)/2,b-a-5.8) for a,b in zip(rails[1::2],rails[2::2])]+[(159.,10.)]
    assert len(platforms)==14
    p.section('14 座站台 · 按股道中心线内插的警戒线与站台面',STONE)
    ys=np.r_[-226.,np.arange(-210,211,15),226.]
    for i,(x,w) in enumerate(platforms):
        rows=[]
        for y in ys:
            h=max(p.surface(x-w/2,y),p.surface(x+w/2,y))+1.17
            h=min(h,6.41) if abs(y)<95 else h
            rows.append([(x+a,y,h+z) for a,z in ((-w/2,-1.53),(-w/2,0),(w/2,0),(w/2,-1.53))])
        p.loft(rows,0xbbb9b3,bulb(WHITE,.11))
        for k,s in enumerate((-1,1)):
            if i==0 and k==0 or i==13 and k==1:continue
            strip(p,np.asarray(rows)[:,k+1,:]+(-.64*s,0,.04),.173,
                  0xd9af54,offsets=(1,0,0))
        for y in (-207.,-155.,155.,207.):
            z=p.surface(x,y)+1.17
            p.block(x,y,z+2.2,.27,.32,4.4,LIGHT,BLANK,METAL)
            p.block(x,y,z+3.85,4.35,.25,.98,BLUE,bulb(COOL,.145),METAL)
    p.section('无站台柱雨棚 · 灰铝板分缝与三角钢桁架',METAL)
    for side in (-1,1):
        # Panel bays stop short of the drop-off bridge. There is no centre
        # column in the 105 metre roofing span.
        for i in range(14):
            x=-140.01+21.79*i
            h=13.+.034*max(0,x-40.)
            for u,v,a,b,col in ((0.,9.8,0.,1.04,0xb2b9b9),(9.8,11.9,1.04,1.04,0x829398),
                                (11.9,21.79,1.04,0.,0xbfc4c4)):
                y1,y2=119.*side,227.*side
                p.q((x+u,y1,h+a),(x+v,y1,h+b),(x+v,y2,h+b),(x+u,y2,h+a),col,
                    bulb(COOL,.18) if u==9.8 else BLANK)
                p.beam((x+u,y2,h+a),(x+v,y2,h+b),.36,.38,IVORY)
            for y in (120.,155.,191.,226.):
                p.beam((x,y*side,h-.18),(x+21.75,y*side,h-.18),.29,.31,0xe1ddd4)
            for y in (121.,225.):
                xx=x+10.85
                z=p.surface(xx,side*y)-.1
                p.pipe((xx,y*side,z),(xx,y*side,h-5.),.47,LIGHT,N=8,caps=False)
                for t in (-1,1):
                    p.beam((xx,y*side,h-6.1),(xx+t*6.9,y*side,h-.2),.39,.44,IVORY)
                    p.beam((xx,y*side,h-6.1),(xx+t*2.1,y*side,h-.2),.27,.33,IVORY)
            p.beam((x,119.*side,h-.14),(x,227.*side,h-.14),.88,.57,IVORY)
            strip(p,[(x+10.85,119.*side,h-.19),(x+10.85,227.*side,h-.19)],
                  .39,CAP,bulb(WHITE,1.41),LED,(1,0,0))
