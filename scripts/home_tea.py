"""Public tea alcoves for play. These are original small set pieces, not
documented businesses or interiors. Populate the existing StreetLife seats.
"""
from home_walk import *

RATTAN=0xBE9455
CANVAS=0xE5D4AE
TIMBER=0x7D5333
ROAST=0x583726
STONEWARE=0x77412F
OCHRE=0xB77744
OLIVE=0x486253
PAVILION=PATH_Z+2.128

def chair(p,x,y,z,back=True):
    # One close-up, curved wooden chair. The occupant faces local +Y.
    seat=z+.458
    for s in SIDE:
        for t in SIDE:
            a=(x+s*.24,y+t*.206,z+.007)
            b=(x+s*.194,y+t*.166,seat-.036)
            p.pipe(a,b,.023,TIMBER,m=WOOD,N=7,r2=.031)
        p.block(x+s*.196,y,seat-.061,.046,.411,.075,ROAST,m=WOOD)
        p.block(x,y+s*.174,seat-.059,.411,.042,.072,TIMBER,m=WOOD)
    for j in range(9):
        p.block(x+(j-4)*.052,y,seat-.019,.049,.411,.038,scaled(RATTAN,1.04-.05*(j%3)),m=WOOD)
    if not back:return
    for s in SIDE:
        p.pipe((x+s*.196,y-.18,seat-.032),(x+s*.224,y-.242,seat+.401),
               .023,TIMBER,m=WOOD,N=8,r2=.026)
        p.pipe((x+s*.211,y+.161,seat-.021),(x+s*.229,y+.168,seat+.201),
               .022,TIMBER,m=WOOD,N=7)
        p.block(x+s*.22,y-.028,seat+.219,.066,.43,.038,RATTAN,m=WOOD)
    for i in range(7):
        a=(i-3)*.052
        p.pipe((x+a,y-.186,seat),(x+a,y-.266+.524*a*a,seat+.367),
               .0085,RATTAN,m=WOOD,N=6,caps=False)
    for j in range(2):
        a=[(x+t,y-.266+.524*t*t,seat+.387-.038*j) for t in np.linspace(-.228,.228,7)]
        p.line(a,.024 if not j else .021,TIMBER,m=WOOD,N=8)

def serving(p,z):
    p.section('盖碗茶 · 竹席与紫砂小壶',WOOD)
    # Keep the active stool backless. The player's sight line and approach
    # from the aisle must clear the actual walker collision grid.
    chair(p,0,0,z,False)
    y=.867
    # A narrow slatted tabletop with a removable cup added by the viewer.
    top=z+.763
    for s in SIDE:
        for t in SIDE:
            p.block(s*.484,y+t*.321,z+.384,.06,.056,.756,ROAST)
        p.block(s*.489,y,top-.089,.067,.746,.123,TIMBER)
        p.block(0,y+s*.339,top-.079,1.109,.066,.103,TIMBER)
    for j in range(9):
        p.block(0,y+(j-4)*.086,top-.023,1.187,.084,.046,scaled(TIMBER,.92+.042*(j%4)))
    p.block(.032,.738,top+.008,.526,.358,.016,RATTAN,m=WEAVE)
    p.block(.019,.739,top+.021,.465,.274,.012,SEPIA)
    # Do not bake a second cup into the geometry. The same bowl leaves and
    # returns to this exact point when the player picks it up.
    p.tea.append([round(float(r),5)for r in
                 (*p.geo(0,0),p.elev+z+.458,*p.geo(0,.723),p.elev+top+.028,1.04)])
    x=.342;y=1.021
    p.revolve(x,y,[(top,.046),(top+.028,.083),(top+.058,.097),(top+.081,.09),
                 (top+.113,.071),(top+.118,.058),(top+.127,.068),
                 (top+.142,.023),(top+.159,.014),(top+.171,.019)],
              STONEWARE,m=CERAMIC,N=16)
    p.pipe((x-.058,y,top+.048),(x-.145,y-.028,top+.139),.032,STONEWARE,m=CERAMIC,N=10,r2=.014)
    p.line([(x+.083+.049*sin(k),y,top+.059+.052*cos(k)) for k in np.linspace(0,pi,11)],
           .011,STONEWARE,m=CERAMIC,N=8)
    p.revolve(-.347,1.046,[(top,.041),(top+.158,.049),(top+.166,.044)],OLIVE,m=CERAMIC,N=12)
    p.revolve(-.347,1.046,[(top+.158,.049),(top+.183,.047)],GILT,m=COPPER,N=12)
    for i in range(3):
        u=-.322+.064*(i%2);v=.661+.096*(i//2)
        p.revolve(u,v,[(top,.029),(top+.023,.031),(top+.029,.028)],OCHRE,m=CERAMIC,N=10)
    opposite=p.turn(0,1.681,pi)
    chair(opposite,0,0,z)
    p.put(opposite)

def pergola(p,x,y,z,w,d,climbing=False):
    p.section('休憩廊 · 木格栅与檐下照明',WOOD)
    for side in SIDE:
        a=x+side*w/2
        for sy in SIDE:
            b=y+sy*d/2
            p.block(a,b,z+1.64,.201,.198,3.282,TIMBER)
            p.block(a,b,z+.235,.279,.27,.469,LAVA,m=MARBLE)
            p.block(a,b,z+.521,.222,.233,.074,BRONZE,m=COPPER)
            p.block(a,b,z+2.71,.218,.214,.391,RATTAN)
        p.block(a,y,z+3.071,.273,d+.977,.244,ROAST)
        p.block(x,y+side*d/2,z+3.247,w+1.137,.219,.21,ROAST)
        for k in SIDE:
            b=y+k*d/2
            p.beam((a,b,z+2.476),(a,b-k*.617,z+3.036),.114,.121,ROAST)
    n=round(w/.294)
    for i in range(n+3):
        u=x+(i-1)*w/n-w/2
        p.block(u,y,z+3.402,.139,d+1.48,.134,scaled(TIMBER,1.14+.093*(i%2)))
    if climbing:
        for side in SIDE:
            for i in range(11):
                u=x+seed.uniform(-w*.543,w*.543)
                v=y+side*(d*.5+.385)
                hue=seed.choice(canopy)
                crown(p,u,v,z+3.511,.779,.689,.441,hue,6,True)
                tassel(p,u,v+side*.224,z+3.494,.529,seed.uniform(.354,1.043),hue,True)
    else:
        p.block(x,y,z+3.49,w+.927,d+1.217,.077,CANVAS,m=WEAVE)
    for s in SIDE:
        a=x+s*w*.24
        p.pipe((a,y,z+3.249),(a,y,z+2.86),.012,GRAPHITE,m=METAL,N=7)
        p.revolve(a,y,[(z+2.554,.183),(z+2.769,.124),(z+2.822,.074),
                       (z+2.879,.061)],CANVAS,bulb(WARM,1.153),WEAVE,N=12)
        p.revolve(a,y,[(z+2.532,.188),(z+2.566,.188)],BRONZE,m=METAL,N=12)
        p.luminaire(a,y,z+2.504,6.321,.544)

def lower_tea(p):
    p.section('入口 · 茶歇廊',WOOD)
    x,y=8.815,16.315
    p.block(x,y,BASE+.041,6.22,7.463,.091,PUTTY,m=STONE)
    for k in range(33):
        p.block(x,y+(k-16)*.222,BASE+.093,6.13,.215,.025,scaled(TIMBER,.959+.023*(k%6)))
    z=BASE+.106
    pergola(p,x+.093,y,z,4.976,5.816,True)
    q=p.turn(8.924,16.081,1.031)
    serving(q,z)
    p.put(q)
    planter(p,11.54,16.032,z,.627,4.317,.563)
    # A second table on the public square faces the central planting.
    q=p.turn(67.181,77.19,1.531)
    serving(q,BASE)
    p.put(q)
    ox,oy=68.528,76.335
    p.block(ox,oy,BASE+1.375,.077,.084,2.748,TIMBER)
    p.revolve(ox,oy,[(BASE+2.401,2.536),(BASE+2.438,2.536),
               (BASE+2.818,.272),(BASE+2.89,.153)],OLIVE,m=WEAVE,N=10)
    p.luminaire(67.744,77.364,BASE+2.347,5.861,.471)
    for j in range(10):
        a=2*pi*j/10
        p.pipe((ox,oy,BASE+2.768),(ox+2.544*cos(a),oy+2.544*sin(a),BASE+2.423),
              .018,RATTAN,m=WOOD,N=5,caps=False)

def handrail(p,x,y,z,t,h):
    for a,b in ((y,z),(t,h)):
        p.pipe((x,a,b),(x,a,b+1.053),.042,GRAPHITE,m=METAL,N=7)
    for height in (.659,1.039):
        p.pipe((x,y,z+height),(x,t,h+height),.039,TIMBER,m=WOOD,N=8)
    p.beam((x,y,z+.154),(x,t,h+.154),.134,.376,LAVA,m=MARBLE)

def upper_tea(p):
    # Designed public play space by the returning shop wing. Neither the
    # deck nor its location is a measurement of any resident-only space.
    q=p.turn(116.38,56.23,-pi/2)
    q.section('花园东侧 · 两跑台阶及架高茶台',MARBLE)
    mid=(PATH_Z+PAVILION)/2
    w=4.651
    a=step(q,0,0,PATH_Z,mid,w,7,.379)
    b=a+1.708
    q.block(0,(a+b)/2,(mid+BASE)/2,w,b-a,mid-BASE,TILE)
    c=step(q,0,b,mid,PAVILION,w,7,.379)
    q.block(0,(b+c)/2,(mid+BASE)/2,w,c-b,mid-BASE,TILE)
    for s in SIDE:
        x=s*(w*.5-.085)
        handrail(q,x,0,PATH_Z,a,mid)
        handrail(q,x,a,mid,b,mid)
        handrail(q,x,b,mid,c,PAVILION)
        lamp(q,s*2.94,.284,BASE)
    # Stone pedestal, narrow timber deck, protective railing.
    w=14.36
    end=c+18.66
    q.block(0,(c+end)/2,(PAVILION+BASE-.058)*.5,w,end-c,PAVILION-BASE-.058,BEIGE)
    q.block(0,(c+end)/2,PAVILION-.08,w+.132,end-c+.054,.078,LAVA)
    for j in range(72):
        q.block(0,c+(j+.5)*(end-c)/72,PAVILION-.021,w+.078,(end-c)/72-.006,.044,
                scaled(TIMBER,1.094-.036*(j%4)),m=WOOD)
    for s in SIDE:
        railing(q,s*2.227,c,s*7.093,c,PAVILION)
        railing(q,s*7.093,c,s*7.093,end-.087,PAVILION)
        planter(q,s*6.432,c+8.314,PAVILION,1.063,9.214,.536)
        for i in (1.417,14.723):
            planter(q,s*5.834,c+i,PAVILION,1.514,1.345,.625,True)
    railing(q,-7.093,end-.075,7.093,end-.075,PAVILION)
    pergola(q,0,c+9.139,PAVILION,9.927,8.123)
    for i in range(2):
        u=q.turn((-1 if i==0 else 1)*2.604,c+8.621,pi+(.2 if i else -.2))
        serving(u,PAVILION+.003)
        q.put(u)
    planter(q,0,end-.773,PAVILION,10.512,1.124,.486)
    p.put(q)

def teahouse(g):
    p=Plot(*FRONT)
    lower_tea(p)
    upper_tea(p)
    return p.finish(g,'七一城市森林花园 · 公共茶歇',None,[],
        '供游戏休憩的茶座、廊架和二段台阶。是场景布置，未确认现场存在对应设施。',
        [SITE],estimated=True)
