"""Original scale studies for the public foyer. Exhibit-scale dimensions,
colours and poses are interpretive. No photographs or museum meshes are used.
"""
from nature_site import *
from nature_relief import GRID,STEP,NX,NY,LON,LAT,ATTR
from signs import lettering
from base import ORIGIN

LOBBY='https://sichuan.scol.com.cn/ggxw/202211/58768196.html'
TOUR='https://m.cnr.cn/chanjing/wenhua/20221210/t20221210_526090878.html'
SAND=(.305,24.78)
DINOS=(
    # hall u,v,height, wingspan, heading, bank, pitch, crouch
    (-1.41,10.74,7.43,5.88,151,13,-7,.02),
    (3.89,6.42,13.32,4.16,207,-21,6,-.29),
    (-5.94,15.3,23.54,5.38,46,16,-13,.24),
    (-1.61,23.51,7.58,5.34,217,-11,2,-.21),
    (-3.66,33.65,13.54,6.42,154,13,-10,.12),
    (-3.15,46.73,13.46,4.75,172,-20,-8,-.08))
CHESTNUT=0x784230
BRONZE=0xB28359
LABEL=0xFBF2DA

def caption_on_face(p,title,width,height,anchor,shade=LABEL):
    sign=lettering(title,width,height,.024,'sans',590,.0047)
    for row,t in triangulate(sign):
        p.mesh([anchor(u,z) for u,z in row],t,shade,bulb(HONEY,.39),m=LED)

def screens(p):
    """Interpretive wayfinding. Profile strips are sampled from the relief.
    They never announce events, prices, facility availability or hours.
    """
    p.section('序厅 · 咨询屏与地貌导览',METAL)
    def landscape(frame,w,t):
        for j,(idx,tint) in enumerate(((11,0x99A4A1),(31,0x7E857D),(18,0x485752))):
            row=GRID[idx]
            def pos(i,y):
                return frame((i/(NX-1)-.5)*w,y,.007*j)
            for i,(a,b) in enumerate(zip(row,row[1:])):
                p.q(pos(i,0),pos(i+1,0),pos(i+1,t*(.314-.114*j+.57*b/211)),
                    pos(i,t*(.314-.114*j+.57*a/211)),tint,bulb(ICE,.045),LED)
    # Service counter board, set into the dark frame. The city name is
    # common to the entrance and hall, independent of operating times.
    screen=lambda x,z,d=0:h(-10.047+d,23.39+x,z)
    landscape(lambda x,z,d:screen(x,2.277+z,d),6.746,1.062)
    caption_on_face(p,'成都自然博物馆',4.856,.491,lambda x,z:screen(x,4.28+z))
    caption_on_face(p,'CHENGDU NATURAL HISTORY MUSEUM',4.621,.145,
                    lambda x,z:screen(x,3.754+z))
    p.beam(screen(-2.43,3.443),screen(2.43,3.443),.016,.024,BRONZE,bulb(HONEY,.216),LED)
    plate=lambda x,z:h(-6.955-.048*x,21.946+x,z+.814)
    p.beam(plate(-.62,0),plate(.62,0),.127,.352,0x293336,m=METAL)
    caption_on_face(p,'服务台',.882,.214,lambda x,z:h(-6.884-.048*x,21.946+x,z+.814))
    # Three freestanding information kiosks across from the desk.
    for i,(title,sub) in enumerate((('高原','PLATEAU'),('山地','MOUNTAINS'),('盆地','BASIN'))):
        v=22.24+i*2.021
        deck(p,6.555,v,.071,.94,2.38,1.96,0x202C31)
        deck(p,6.521,v,.041,.891,2.261,1.358,0x334744,m=LED,lit=bulb(ICE,.032))
        col=lambda x,z,d=0:h(6.492-d,v-x,z)
        caption_on_face(p,title,.506,.199,lambda x,z:col(x,1.981+z))
        caption_on_face(p,sub,.597,.061,lambda x,z:col(x,1.739+z))
        landscape(lambda x,z,d:col(x,.925+z,d),.861,.72)
        p.beam(col(-.222,.638),col(.222,.638),.021,.023,WHITE,bulb(HONEY,.36),LED)
        deck(p,6.712,v,.431,1.099,.11,.11,STEEL)

def threshold_screen(p):
    # A second inset on the entrance return, facing across the porch.
    a,b=(15.71,-25.651),(19.67,-30.079)
    length=dist(a,b)
    cx,cy=pt(a,b,.5)
    def plane(x,z):return cx-.119+(b[0]-a[0])*x/length,cy-.119+(b[1]-a[1])*x/length,z
    caption_on_face(p,'成都自然博物馆',4.438,.513,lambda x,z:plane(x,4.138+z))
    caption_on_face(p,'CHENGDU NATURAL HISTORY MUSEUM',4.231,.142,
                    lambda x,z:plane(x,3.623+z))
    p.beam(plane(-2.22,3.272),plane(2.22,3.272),.011,.027,LABEL,bulb(HONEY,.45),LED)

def chart(p):
    """Hypsometric colours on a triangulated reproduction of the region."""
    p.section('序厅 · 四川地形沙盘与数字望远镜',METAL)
    u,v=SAND
    w,d=5.448,4.612
    def q(x,y,z):return h(u+x,v+y,z)
    def tier(x,y,b,t,col,mat,lit=BLANK):
        deck(p,u,v,w+x,d+y,t,t-b,col,m=mat,lit=lit)
    # Recessed reveal, soft luminous reveal, satin sides, dark mitred lip.
    for b,t,dw,col,mat,lit in (
        (-.018,.129,-.261,DARK,METAL,BLANK),
        (.118,.151,-.131,LABEL,LED,bulb(HONEY,.56)),
        (.143,.677,.182,0x454D4A,METAL,BLANK),
        (.668,.699,.216,BRONZE,COPPER,BLANK),
        (.697,.756,.183,0x282E2F,METAL,BLANK),
        (.756,.777,.184,LABEL,LED,bulb(HONEY,.38)),
        (.777,.791,.085,DARK,METAL,BLANK)):
        tier(dw,dw,b,t,col,mat,lit)
    ramp=[(0,0x426A52),(450,0x6A9762),(1050,0xB1BD76),(1900,0xD7B779),
          (3000,0xB0835E),(3850,0xBDA38A),(4780,0xE2D9C5),(5450,0xFDF8ED)]
    def shade(e):
        for (l,col),(k,tint) in zip(ramp,ramp[1:]):
            if e<=k:return tuple(round(x) for x in pt(rgb(col),rgb(tint),(e-l)/(k-l)))
        return LABEL
    def level(z):return .798+z*.000112
    assert len(GRID)==NY and all(len(row)==NX for row in GRID)
    start=len(p.v)
    for j,row in enumerate(GRID):
        for i,n in enumerate(row):
            color=shade(n*STEP)
            pos=q((i/(NX-1)-.5)*w,(j/(NY-1)-.5)*d,level(n*STEP))
            p.extend([pos],color,tuple(.0004*c for c in color),m=CERAMIC)
    for j in range(NY-1):
        for i in range(NX-1):
            a=start+i+j*NX;b=a+1;c=b+NX;r=c-1
            # Use the shorter 3-D diagonal to limit facets across a valley.
            if abs(p.v[a][2]-p.v[c][2])<abs(p.v[b][2]-p.v[r][2]):
                p.f.extend(((a,b,c),(a,c,r)))
            else:p.f.extend(((a,b,r),(r,b,c)))
    outer=[*range(NX),*range(2*NX-1,NX*NY,NX),
           *range(NX*NY-2,NX*(NY-1)-1,-1),*range(NX*(NY-2),0,-NX)]
    for i,j in around(outer):
        a,b=p.v[start+i],p.v[start+j]
        p.q(at(a,.79),at(b,.79),b,a,0x847462,m=STONE)
    # A small illuminated pin, under 60 mm above the sampled Chengdu plain.
    east=(ORIGIN[0]-LON[0])/(LON[1]-LON[0])
    north=(ORIGIN[1]-LAT[0])/(LAT[1]-LAT[0])
    rx,ry=q((east-.5)*w,(north-.5)*d,0)[:2]
    top=level(GRID[round(north*(NY-1))][round(east*(NX-1))]*STEP)+.053
    p.revolve(rx,ry,[(.797,.012),(top,.012)],RIM,m=METAL,N=8)
    p.ellipsoid(rx,ry,top,.031,.031,.031,0xFFB643,bulb((1.,.232,.023),1.21),m=LED,N=8,K=5)
    caption_on_face(p,'四川地形',1.05,.219,lambda x,z:q(x,-d*.5-.094,z+.414))
    caption_on_face(p,'SICHUAN',.99,.119,lambda x,z:q(-x,d*.5+.094,z+.422))
    for side in (-1,1):
        for i,c in enumerate((0x6A9762,0xB1BD76,0xD7B779,0xB0835E,0xBDA38A,0xE2D9C5)):
            deck(p,u+side*(w*.5+.095),v-.674+i*.251,.015,.255,.471,.084,c,m=CERAMIC)
    # Swivelling viewers are static in this version. Two ports flank the
    # centre line, so the map and the labels can be approached directly.
    for side in (-1,1):
        dx=1.726*side
        dy=-d*.5-.512
        x,y=q(dx,dy,0)[:2]
        p.revolve(x,y,[(-.012,.271),(.036,.271),(.088,.172),(.108,.091),(.984,.076),(1.039,.102)],
                  STEEL,m=METAL,N=10)
        p.revolve(x,y,[(.941,.085),(.964,.085)],WHITE,bulb(HONEY,.51),m=LED,N=10)
        p.pipe(q(dx-.136,dy,1.041),q(dx+.136,dy,1.041),.089,DARK,m=METAL,N=9)
        for i in (-1,1):
            key=dx+i*.128
            p.pipe(q(key,dy,1.042),q(key,dy+.037,1.279),.036,PEARL,m=METAL,N=7)
            p.pipe(q(key,dy+.067,1.278),q(key,dy-.067,1.431),.031,DARK,m=METAL,N=7)
            key=dx+.054*i
            p.pipe(q(key,dy-.151,1.326),q(key,dy+.155,1.245),.057,STEEL,m=METAL,N=9,r2=.073)
            p.pipe(q(key,dy-.174,1.332),q(key,dy-.125,1.319),.054,0x1B2525,m=METAL,N=9)
            p.pipe(q(key,dy-.181,1.334),q(key,dy-.176,1.333),.028,0x405D61,m=GLASS,N=8)
    p.luminaire(*q(0,0,3.75),3.93,.52)

def glider(p,number,pose):
    """A banked, long-beaked flyer. Each flexible membrane is skinned from
    shoulder, elbow, wrist and wing finger to the trailing edge at the ankle.
    """
    u,v,z,span,yaw,bank,pitch,bend=pose
    p.section('序厅 · 悬挂翼龙 '+str(number+1),CERAMIC)
    colors=[(0xC88F62,0xAD573D,0x503833),(0xAB927A,0x806A56,0x4C4237),
            (0xB88160,0x773A2D,0x3F2C27),(0xAF835C,0x793E2C,0x41342F),
            (0xCDA579,0x9E6549,0x553E31),(0x9D8172,0x784638,0x4C332E)]
    leather,rust,bone=colors[number]
    ca,sa=cos(radians(yaw)),sin(radians(yaw))
    cb,sb=cos(radians(bank)),sin(radians(bank))
    ct,st=cos(radians(pitch)),sin(radians(pitch))
    def q(x,y,t):
        x,t=cb*x-sb*t,sb*x+cb*t
        y,t=ct*y-st*t,st*y+ct*t
        return h(u+(ca*x-sa*y)*span/2,v+(sa*x+ca*y)*span/2,z+t*span/2)
    def tube(a,b,r,t,c,n=6):
        p.pipe(q(*a),q(*b),r*span*.5,c,r2=t*span*.5,m=CERAMIC,N=n,caps=False)
    # Tapering breast, neck, skull and both mandibles use elliptical
    # sections perpendicular to the body, following a rising jaw line.
    def body(rows,c,N=9):
        rings=[[q(w*cos(t),y,z0+depth*sin(t)) for t in np.linspace(0,2*pi,N+1)]
               for y,z0,w,depth in rows]
        p.loft(rings,c,m=CERAMIC,smooth=True)
        for row,sign in [(rings[0],-1),(rings[-1],1)]:
            for i in range(1,N-1):
                a,b=row[i:i+2]
                p.tri(row[0],a if sign<0 else b,b if sign<0 else a,c,m=CERAMIC)
    body([(-.235,-.022,.009,.008),(-.158,-.018,.042,.041),
          (-.079,-.013,.073,.062),(.018,.002,.076,.082),
          (.063,.015,.055,.066),(.118,.063,.04,.047),
          (.19,.129,.023,.032),(.268,.139,.024,.026)],leather)
    body([(.182,.182,.009,.015),(.237,.166,.027,.038),
          (.28,.149,.039,.047),(.327,.135,.031,.033),(.351,.133,.02,.023)],rust)
    body([(.296,.139,.034,.024),(.364,.135,.024,.019),
          (.475,.119,.014,.012),(.551,.099,.0018,.0031)],bone,7)
    body([(.295,.11,.025,.012),(.372,.109,.021,.01),
          (.477,.099,.01,.006),(.543,.091,.002,.003)],0xC39768,7)
    # Single swept crest rising from the brow, modelled as two folded
    # surfaces with thickness at the nape.
    for side in (-1,1):
        a=q(.016*side,.285,.179);b=q(.017*side,.211,.151)
        c=q(0,.074,.236);e=q(0,.163,.243)
        p.q(a,b,c,e,rust,m=CERAMIC)
        p.tri(a,e,q(0,.262,.215),0xC2764B,m=CERAMIC)
        p.ellipsoid(*q(.034*side,.295,.161),*[span*.0048]*3,0x221918,N=6,K=4)
        # Knee and two trailing toes, left clear of the wing roots.
        tube((.026*side,-.092,-.019),(.086*side,-.147,-.048),.022,.014,leather)
        tube((.086*side,-.147,-.048),(.076*side,-.23,-.026),.014,.007,bone)
        for j in (-1,1):
            tube((.076*side,-.226,-.026),((.077+.009*j)*side,-.265,-.023),.006,.0015,bone,4)
        def rib(r,forward,aft,rost,camber):
            t=r*r*bend+.021*r*side
            return [q(r*side,forward+(aft-forward)*k,rost+t+camber*sin(pi*k)-.016*k)
                    for k in (0,.103,.34,.65,.868,1)]
        bones=[(.047,.066,-.141,.018,.054),(.091,.071,-.231,.019,.04),
               (.208,.016,-.21,.05,.038),(.368,.117,-.153,.059,.038),
               (.478,.105,-.13,.047,.041),(.652,.061,-.121,.029,.028),
               (.793,.019,-.113,.032,.016),(.913,-.052,-.117,.051,.011),
               (1.,-.132,-.1325,.067,.003)]
        rings=[rib(*row) for row in bones]
        for i,(s,t) in enumerate(zip(rings,rings[1:])):
            for j,(a,b,c,d) in enumerate(zip(s,s[1:],t,t[1:])):
                color=bone if j==0 else rust if i>=6 or j==4 else scaled(leather,.875+.097*(j%2))
                # Double-sided material. Use the same winding on both wings.
                p.q(*((a,b,d,c) if side>0 else (a,c,d,b)),color,m=CERAMIC)
            p.pipe(s[0],t[0],(.022-.0026*i)*span*.5,rust,
                   r2=(.0198-.0026*i)*span*.5,m=CERAMIC,N=5,caps=False)
        for i in (2,3):
            p.ellipsoid(*rings[i][0],*[.011*span]*3,rust,m=CERAMIC,N=5,K=3)
        # Wing fingers project forward at the wrist.
        for j in (0,1):
            wr=rings[3][0]
            tip=q(side*(.37+.031*j),.165-.017*j,.061+.132*bend)
            p.pipe(wr,tip,.0041*span,bone,r2=.0011*span,m=CERAMIC,N=4,caps=False)
        # Thin hangers run to the roof glazing, behind the wing spars.
        attach=rings[3][2]
        x,y,height=attach
        vv=-(x-4)*sin(HALL)+(y+25)*cos(HALL)
        target=at(attach,30.19+vv*.043)
        p.pipe(attach,target,.0041,STEEL,m=METAL,N=4,caps=False)

def foyer(p):
    chart(p)
    screens(p)
    for i,dino in enumerate(DINOS):glider(p,i,dino)
