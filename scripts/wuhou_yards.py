"""Stone walks, garden pockets, memorial pavilions and understorey."""
from wuhou_gate import *
from sitework import drape, walkway, sitegrade

def pavers(p,x,y,w,d,span=1.244,depth=.624,c=0x9D998F,lift=.148,rot=0):
    """Staggered slabs and inset pointing following the terrain's actual grade."""
    ca,sa=cos(rot),sin(rot)
    def xy(a,b):
        return (x+a*ca-b*sa,y+a*sa+b*ca)
    pts=[]
    colors=[]
    n=max(1,round(w/span))
    r=max(1,round(d/depth))
    for i in range(r):
        b=(i/r-.5)*d
        cuts=[-w*.5]+[((j-.5*(i%2))/n-.5)*w for j in range(1,n+i%2)]+[w*.5]
        for a,a1 in zip(cuts,cuts[1:]):
            zz=b+d/r
            pts += [xy(a,b),xy(a1,b),xy(a1,zz),xy(a,zz)]
            colors.append(scaled(c,seed.uniform(.882,1.083)))
    v=np.column_stack([pts,sitegrade(p,pts,lift)])
    tris=np.array([(4,5,6),(4,6,7)]+[t for j in range(4) for t in
            [(j,(j+1)%4,4+(j+1)%4),(j,4+(j+1)%4,j+4)]])
    bevel=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*.013
    for i,col in enumerate(colors):
        corners=v[4*i:4*i+4]
        inner=corners.copy()
        inner[:,:2]-=bevel@np.array([[ca,sa],[-sa,ca]])
        corners[:,2]-=.005
        p.mesh(np.vstack([corners,inner]),tris,col,m=STONE)
        p.rgb[-8:-4]=[scaled(col,.717)]*4
    for e in SIDE:
        walkway(p,[xy(e*w*.5,u) for u in np.linspace(-d/2,d/2,5)],.172,lift+.007,0xAFA796,m=STONE)

def shrub(p,x,y,z,size=1,leaf=0x466035):
    # Loose branches with folded leaves soften the silhouette of each bush.
    for i in range(5):
        a=i*2.399
        h=size*(.264+.195*seed.random())
        r=size*(.358+.126*seed.random())
        p.ellipsoid(x+.265*size*cos(a),y+.265*size*sin(a),z+h*.831,r,r*.834,h,scaled(leaf,seed.uniform(.835,1.117)),m=FOLIAGE,N=6,K=4)
    for j in range(58):
        az=j*2.399
        a=seed.uniform(.221,1.571)
        r=size*seed.uniform(.546,.724)*sin(a)
        X=x+r*cos(az)
        Y=y+r*sin(az)
        Z=z+size*(.29+.487*cos(a))
        dx,dy=cos(az)*size,sin(az)*size
        tint=seed.uniform(.826,1.439)
        for k in (-.084,.084):
            t=(X+dx*.138-dy*k,Y+dy*.138+dx*k,Z+size*.045)
            p.tri((X-.122*dx,Y-.122*dy,Z-.144*size),t,(X+.018*dy,Y-.018*dx,Z+.024*size),
                  scaled(leaf,tint if k>0 else tint*.77),m=FOLIAGE)

def pot(p,x,y,z,scale=1,blossoms=False):
    p.revolve(x,y,[(z+a*scale,b*scale) for a,b in [(0,.271),(.091,.294),(.382,.416),(.434,.439),(.512,.433)]],
              0x6C4131,bulb(WARM,.025),CERAMIC,N=9)
    shrub(p,x,y,z+.431*scale,.809*scale)
    if blossoms:
        for i in range(19):
            u=scale*seed.uniform(.07,.469)
            a=2.399*i
            zz=z+scale*1.188-u*.361+seed.uniform(-.073,.072)
            col=seed.choice([0xBF5523,0xF2CC57,0xDB972E,0xDBC342])
            p.ellipsoid(x+u*cos(a),y+u*sin(a),zz,.096*scale,.096*scale,.074*scale,col,m=FOLIAGE,N=5,K=3)

def plot(p,x,y,w,d,edge=True):
    bed=sh.box(x-w*.5,y-d*.5,x+w*.5,y+d*.5)
    drape(p,bed,.119,0x637044,m=TURF,seed=729)
    if edge:
        for a,b in zip(bed.exterior.coords,list(bed.exterior.coords)[1:]):
            p.beam((*a,p.surface(*a)+.171),(*b,p.surface(*b)+.171),.181,.154,0x8B8677,m=STONE)
    for i in range(round(w*d/21)):
        xx=x+seed.uniform(-.452,.452)*w
        yy=y+seed.uniform(-.45,.45)*d
        shrub(p,xx,yy,p.surface(xx,yy)+.08,seed.uniform(.544,1.166),seed.choice([0x566D34,0x37572F,0x395434]))

def grove(p,x,y,w,d,count):
    for i in range(count):
        xx=x+(((i*.61803+.45)%1)-.5)*w
        yy=y+(((i+.32)/count)-.5)*d
        p.garden.tree(xx,yy,seed.uniform(10.8,17.6),seed.uniform(2.883,4.866),seed.choice([0,1,1,3]))

def arched_wall(p,x,y,z,w,h,opening,depth,th=.387,c=RED):
    radius=opening/2
    curve=[(radius*cos(t),depth+radius*sin(t)) for t in np.linspace(0,pi,23)]
    plan=sh.Polygon([(-w*.5,0),(-radius,0),*reversed(curve),(radius,0),(w*.5,0),(w*.5,h),(-w*.5,h)])
    p.extrude(plan,0,th,c,bulb(WARM,.036),0,fn=lambda u,v,d:(x+u,y-d,z+v))
    for sign in SIDE:
        xx=x+sign*(w+opening)/4
        p.block(xx,y-th*.5,z+.24,(w-opening)*.5+.026,th+.084,.482,0x6B6A61,m=BRICK)
        p.block(x+sign*(radius+.031),y-th-.008,z+depth*.5,.097,.061,depth,OXIDE,m=WOOD)
    p.strip([(x+u,y-th-.018,z+v) for u,v in curve],.065,.096,OXIDE,m=WOOD)

def stele(p,x,y,z,h=3.67,w=.95,d=.27,detailed=True):
    p.section('碑座、石碑与碑额',STONE)
    p.block(x,y,z+.1,1.942,1.376,.198,SPINE)
    p.block(x,y,z+.289,1.623,.931,.194,ASH)
    p.block(x,y,z+.45,1.423,.733,.127,SLATE)
    base=z+.512
    hi=base+h-w/2
    head=[(w*.5*cos(q),hi+w*.5*sin(q)) for q in np.linspace(0,pi,14)]
    plan=sh.Polygon([(-w*.5,base),(w*.5,base),*head])
    p.extrude(plan,-d/2,d/2,0x44403A,m=STONE,fn=lambda u,v,a:(x+u,y-a,v))
    p.ellipsoid(x,y,hi-.064,w*.5+.068,d*.573,w*.499,0x5A554D,m=STONE,N=10,K=6)
    if detailed:
        for i in range(22):
            u=x+w*(.44-.88*i/21)
            for j in range(8):
                zz=base+(hi-base-.401)*(j+.542)/8
                quad(p,u,y-d/2-.012,zz,.014,.247,scaled(0x847F72,seed.uniform(.716,1.22)),mat=STONE)
        for i in range(2):
            for j in range(6):
                a=i*pi+pi*j/6
                p.ellipsoid(x+.304*cos(a),y-d*.481,hi+.329*sin(a)-.053,.076,.067,.07,ASH,m=STONE,N=5,K=3)

def pavilion(m,e):
    tang=e==1
    p=Site(21.24 if tang else -18.82,34.48 if tang else 36.09,-e*pi*.5)
    base=.316
    ids=['w1203841549'] if tang else ['w1203841550','c1645576']
    p.section('碑亭 · 红墙拱券与覆瓦',STONE)
    p.block(0,0,base-.235,6.128,5.681,.47,ASH)
    p.block(0,-2.979,.207,4.237,.461,.172,STONE_C)
    arched_wall(p,0,-2.082,base,5.87,4.797,2.835,2.129)
    for sign in SIDE:
        p.block(sign*2.743,-.03,base+2.386,.386,4.795,4.792,RED,bulb(WARM,.026),0)
        p.block(sign*2.751,-.055,base+.267,.443,4.833,.535,SPINE,m=BRICK)
    p.block(0,2.16,base+2.376,5.719,.337,4.757,OXIDE,m=0)
    p.block(0,-.024,base+4.61,5.859,4.677,.239,BROWN,m=WOOD)
    pitched(p,0,-.042,5.286,6.329,5.984,1.291,1,RED)
    p.luminaire(0,-1.21,3.3,3.87,.345,0)
    stele(p,0,.162,base,3.67 if tang else 3.415,.95 if tang else 1.086)
    # The survey locates three tablet shelters on each side but gives no precise
    # stationing of the two smaller ones. Leave access along the cross path.
    for sign in SIDE:
        x=sign*6.934
        p.block(x,0,.112,4.048,3.776,.333,STONE_C,m=STONE)
        arched_wall(p,x,-1.326,.271,3.758,3.828,2.036,1.662,.317)
        for h in SIDE:p.block(x+h*1.71,0,2.115,.341,3.292,3.817,OXIDE,m=0)
        p.block(x,1.474,2.115,3.514,.344,3.819,RED,m=0)
        pitched(p,x,0,4.238,4.164,4.151,.909,0,OXIDE)
        stele(p,x,.114,.279,2.674,.809,.219,False)
    p.finish(m,'武侯祠 · '+('唐碑' if tang else '明碑')+'及'+('东' if tang else '西')+'侧碑亭',
             ids,29.9 if tang else 35.4,'主碑亭按地图定位，碑亭形制参考唐碑照片。两翼小碑亭按馆方记载的数量示意排列，碑文纹理省略。',extra=('https://scsqw.cn/whzh/slzc1/content_37443',))

def outer_yard(m):
    p=Site()
    p.section('大门外广场与青石板道',STONE)
    p.garden.clear(0,18.34,60,80)
    p.garden.clear(0,120.17,61,131.2)
    # Follow the edge of the central pavement without spilling onto the street.
    plaza=sh.Polygon([(-28.45,-1.242),(-29.4,-11),(-12.47,-13.478),(-10.227,-22.6),
                      (10.08,-21.947),(23.89,-15.082),(36,-9.15),(48.82,-2.719),
                      (47.81,4.743),(28.802,2),(-5.62,3.963)])
    drape(p,plaza,.11,0x98938B,m=MARBLE,seed=128)
    pavers(p,0,-12.625,16.716,17.486,1.398,.687,c=0xAAA394,lift=.156)
    pavers(p,-.348,30.754,5.671,53.42,1.443,.72,lift=.157)
    for e in SIDE:
        pavers(p,8.083*e-.341,35.527,10.1,3.468,1.22,.569,lift=.166)
        pavers(p,17.19*e,35.694,8.226,3.577,1.035,.587,lift=.174)
    pavers(p,-10.124,53.742,38.965,3.561,1.234,.677,lift=.172)
    for e in SIDE:
        for yy,leny in ((19.499,27.503),(44.748,13.827)):
            plot(p,e*8.618-.348,yy,10.539,leny)
            for j in range(1+int(leny/7)):
                x=e*(4.506+seed.uniform(.31,1.58))-.348
                y=yy-leny*.5+2.3+j*6.718
                p.garden.tree(x,y,seed.uniform(12.41,18.2),seed.uniform(2.212,3.153),3 if j%3 else 1)
            grove(p,e*10.967,yy,4.7,leny,3 if leny>20 else 2)
        # Mature banyans framing the outer screen.
        p.garden.tree(e*8.827,-20.099,15.84 if e>0 else 14.086,5.92,0)
        p.garden.tree(e*13.721,4.318,12.18,4.844,0)
        pot(p,e*6.174,-4.872,.114,.994,True)
        pot(p,e*6.969,-4.231,.115,.868,True)
    grove(p,20.926,11.804,9.544,17.7,8)
    grove(p,34.208,8.886,7.836,8.998,4)
    grove(p,28.71,37.374,1.211,25.231,3)
    p.section('前院红墙 · 灰瓦压顶',WOOD)
    wall(p,17.329,.122,21.592,3.74)
    # The west opening follows the return path w1203841521.
    wall(p,-7.808,.021,2.475,3.754)
    wall(p,-14.402,.021,4.969,3.754)
    screen(m)
    p.section('西侧沿墙房 · 地图轮廓',BRICK)
    for x,y,w,d,h in [(-21.14,-.153,7.582,2.21,3.044),(-28.422,4.03,5.38,8.793,3.59),(-28.391,14.388,5.655,10.52,3.478)]:
        p.block(x,y,h*.5,w,d,h,0x817D6E)
        grille(p,x,y-d*.5-.088,.29,w-.515,2.474,.094,False)
        pitched(p,x,y,h+.143,w+.377,d+.774,min(1.638,d*.291),0,ASH)
    inner_gardens(p)
    p.finish(m,'武侯祠 · 石板路与院落',['w1203841541','w1203841542','w1203841543'],124,
             '院内石板道依据实有步道，红墙范围、榕树及柏树位置、纹饰和照明为示意。',road=(0,86,59,183))
    for e in SIDE:pavilion(m,e)
def inner_gardens(p):
    p.section('前殿院落 · 青石板与苍柏',STONE)
    drape(p,sh.box(-19.43,65.039,19.61,106.126),.083,0x8B877B,m=MARBLE,seed=207)
    pavers(p,-.186,84.641,5.725,38.201,1.406,.668,lift=.153)
    pavers(p,.101,68.671,36.918,3.178,1.243,.647,lift=.166)
    pavers(p,.164,100.327,36.997,3.24,1.236,.655,lift=.167)
    pavers(p,.105,103.185,13.555,3.86,1.379,.657,lift=.171)
    for e in SIDE:
        pavers(p,16.713*e,84.473,2.413,28.825,1.216,.636,lift=.134)
        plot(p,9.314*e-.16,84.542,11.916,27.591)
        for j in range(4):
            xx=e*(5.052+seed.uniform(-.42,.73))
            yy=73.695+j*6.964+seed.uniform(-.705,.412)
            p.garden.tree(xx,yy,seed.uniform(12.661,19.212),seed.uniform(2.381,3.294),3 if j!=1 else 1)
            p.garden.tree(e*seed.uniform(10.55,12.773),yy+.94,seed.uniform(9.353,15.722),seed.uniform(2.756,4.222),1 if j%2 else 3)
        for xx in (e*3.601,e*6.228):pot(p,xx,101.062,p.surface(xx,101.062)+.166,.913)
    p.section('后殿天井 · 石板路与园圃',STONE)
    drape(p,sh.box(-19.221,117.728,19.261,158.338),.089,0x8B857C,m=MARBLE,seed=331)
    pavers(p,.271,128.436,13.881,8.445,1.229,.62,lift=.149)
    pavers(p,.367,152.154,5.648,19.602,1.392,.668,lift=.156)
    pavers(p,.479,145.075,36.796,2.851,1.237,.602,lift=.162)
    pavers(p,-2.778,159.81,36.95,3.294,1.281,.603,lift=.167)
    pavers(p,-.191,162.188,13.563,2.193,1.279,.579,lift=.158)
    for e in SIDE:
        plot(p,10.591*e+.358,152.212,14.038,10.791)
        p.garden.tree(6.2*e,150.379,12.232,2.659,3)
        p.garden.tree(12.876*e,150.924,15.312,3.663,0)
        p.garden.tree(11.966*e,156.171,8.387,2.563,1)
        p.garden.tree(8.467*e,129.512,11.277,3.124,0)
        for i in range(5):
            u=e*(9.06+i*1.457)
            pot(p,u,163.423,p.surface(u,163.423)+.089,.913)
    grove(p,20.727,170.659,4.051,20.78,5)
    grove(p,-20.727,170.659,3.551,20.78,4)
    grove(p,1.767,182.66,28.373,5.681,5)
