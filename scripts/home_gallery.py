"""Street edge, real project name, inferred public shopfronts and tea stops.
No merchant name, retail tenancy or interior is asserted by this model.
"""
from home_green import *
from home_retail import shade_details

SIGN = 0xD2B579
LABEL = 0xFFF4CF
TRIM = 0x6F4431
PEARL = 0xEADCC2
INK = 0x3D3130
RED = 0xAB332F
TER = 0x905540
CHROME = 0x9D9280
TILE = 0xD2CBC0
BASE_RED = 0x764031
shops = ('果蔬','书屋','米线','理发','面馆','烘焙','家常菜','鲜花','便利店','小吃',
         '茶铺','书店','早餐','咖啡','汤锅','小面','鲜果','面包','花店','小炒','茶社','甜品')
palette = (0x3B4D48,0x713524,0x37383B,0x89572C,0x334557,0x5B3D2E,0x662C24,0x535747)

def bollard(p,x,y,z,h=.79):
    p.revolve(x,y,[(z,.118),(z+.064,.12),(z+.086,.075),(z+h,.075),(z+h+.036,.049)],
              GRAPHITE,m=METAL,N=8)
    p.revolve(x,y,[(z+h-.149,.076),(z+h-.081,.076)],PEARL,bulb(WARM,.139),METAL,N=8,caps=False)

def lamp(p,x,y,z):
    p.block(x,y,z+.46,.219,.219,.92,LAVA,m=METAL)
    p.block(x,y,z+.759,.228,.228,.244,WHITE,bulb(WARM,1.962),LED)
    p.block(x,y,z+.92,.307,.307,.062,BRONZE,m=COPPER)
    p.luminaire(x,y,z+.738,3.27,.333)

def railing(p,ax,ay,bx,by,z,h=1.075):
    d=hypot(bx-ax,by-ay)
    count=ceil(d/1.254)
    p.beam((ax,ay,z+h),(bx,by,z+h),.068,.061,BRONZE,m=METAL)
    for i in range(count):
        t=i/count;u=(i+1)/count
        a=ax+(bx-ax)*t;b=ay+(by-ay)*t
        x=ax+(bx-ax)*u;y=ay+(by-ay)*u
        if not hasattr(p,'panels'):p.panels=[]
        p.panels.append([len(p.v),0,1])
        p.q((a,b,z+.061),(x,y,z+.061),(x,y,z+h-.03),(a,b,z+h-.03),DARK,m=20)
        p.block(a,b,z+h*.5,.056,.056,h,DARK,m=METAL)
        if i==count-1:p.block(x,y,z+h*.5,.056,.056,h,DARK,m=METAL)

def planter(p,x,y,z,w,d,h=.508,trees=False):
    p.block(x,y,z+h*.5,w,d,h,BEIGE,m=STONE)
    p.block(x,y,z+h-.03,w+.119,d+.119,.116,PEARL,m=MARBLE)
    p.block(x,y,z+h+.031,w-.147,d-.139,.067,0x584435,m=STONE)
    n=round(max(w,d)*1.47)
    for i in range(n):
        u=x+(seed.uniform(-.39,.39) if w<d else ((i+.5)/n-.5))*w
        v=y+(seed.uniform(-.39,.39) if w>d else ((i+.5)/n-.5))*d
        r=seed.uniform(.287,.589)
        crown(p,u,v,z+h+.151,r,r*.928,r*.823,seed.choice(canopy),6,True)
        sprig(p,u,v,z+h+.167,r,r*.928,r*.854,seed.choice(canopy))
        if seed.random()<.48:
            col=seed.choice(red)
            for k in range(6):
                bloom(p,u+seed.uniform(-.238,.238),v+seed.uniform(-.219,.219),
                      z+h+.401+seed.uniform(-.08,.137),.083,.082,.063,col,4)
    if trees:p.garden.tree(x,y,5.71,1.934,1,z+h+.064)

def main_gate(p):
    p.section('新泰东路 · 住宅门楼与宽阶',MARBLE)
    # The public approach spans the gap between the southern tower outlines.
    p.garden.clear(0,0,34,19)
    bottom=.038
    width=13.64
    y=step(p,0,-1.882,bottom,BASE,width,6,.372)
    p.block(0,y+4.27,BASE-.09,width+.12,8.54,.192,TILE)
    for s in SIDE:
        # Narrow stone cheeks mark the sides of the stair.
        p.block(s*7.102,-.819,.42,.44,2.695,1.467,PUTTY)
        p.block(s*7.102,-.819,1.127,.535,2.781,.128,PEARL)
        for i in range(6):p.block(s*6.513,-1.851+.372*i,.303+i*.158,.331,.054,.019,LAVA)
        # The canopy sign is a long warm frame between paired pale stone uprights.
        for yy in (1.48,6.3):
            x=s*8.77
            p.block(x,yy,4.282,2.74,2.27,9.618,BEIGE)
            p.block(x,yy,1.371,2.872,2.418,.842,LAVA)
            p.block(x,yy,8.139,3.136,2.746,.642,PEARL)
            for j in range(5):
                p.block(x,yy,2.199+j*1.248,2.764,2.283,.035,LAVA)
            # Lighted recess on the entry face and uprights at each edge.
            for side in SIDE:
                p.block(x+side*1.159,yy-1.169,4.717,.214,.094,5.923,PEARL)
                p.block(x+side*.922,yy-1.172,4.717,.052,.091,5.93,SIGN,m=COPPER)
            p.block(x,yy-1.18,4.671,.316,.167,3.582,SEPIA,m=COPPER)
            p.block(x,yy-1.277,4.671,.142,.063,3.213,LABEL,bulb(WARM,1.38),LED)
        planter(p,s*8.93,-.84,bottom,3.071,1.723,.823)
        for j in (2.338,5.899):bollard(p,s*(.625+j),1.14,BASE)
        for i in (1,2):
            x=s*(3.779+.193*i)
            p.block(x,3.691,BASE+.542,.184,1.118,1.082,LAVA,m=METAL)
            p.block(x,3.688,BASE+1.1,.19,1.114,.064,BRONZE,m=COPPER)
            p.block(x,3.321,BASE+1.14,.125,.161,.031,0x85D0A2,bulb((.18,1,.67),.712),LED)
        # Side bays and pillars provide a sense of depth past the door frame.
        p.block(s*10.183,4.146,4.226,.355,5.73,7.523,DARK,m=METAL)
        for j in range(14):
            p.block(s*9.881,2.029+.351*j,4.22,.491,.121,6.284,BRONZE,m=COPPER)
    p.block(0,3.82,8.783,24.3,9.474,1.513,PEARL)
    p.block(0,3.819,9.557,24.757,9.943,.24,BRONZE,m=METAL)
    p.block(0,3.818,9.839,24.92,10.193,.398,BASE_RED,m=METAL)
    p.block(0,3.818,10.083,25.118,10.327,.184,SIGN,m=METAL)
    for q in (p,p.turn(0,7.64,pi)):
        q.block(0,-.982,8.772,23.894,.091,1.254,0x996441,m=COPPER)
        face(q,0,-1.034,8.767,23.746,1.137,0x89593E,bulb(GOLD,.079),COPPER)
        for k in SIDE:
            q.block(0,-1.043,8.759+k*.595,23.927,.039,.041,SIGN,bulb(WARM,.316),COPPER)
            for j in range(15):q.block(k*(7.521+j*.24),-1.047,8.771,.057,.076,.918,SIGN,m=COPPER)
        ink(q,'七一城市森林花园',0,-1.101,8.759,13.411,1.021,LABEL,1.49,False,.052)
        if q is not p:p.put(q)
    for i in range(22):
        p.block(0,-.698+.433*i,7.963,15.74,.303,.165,SEPIA,m=WOOD)
    for s in SIDE:
        p.block(s*5.806,3.79,7.864,.124,8.813,.066,LABEL,bulb(WARM,1.762),LED)
        p.luminaire(s*4.198,1.709,7.739,10.81,.78)
        p.luminaire(s*4.69,6.236,7.739,10.275,.613)
    p.luminaire(0,-1.993,7.66,12.131,.984)

def retail_bay(p,x,y,w,i):
    color=palette[i%len(palette)]
    label=shops[i%len(shops)]
    h=p.surface(x,y)+.257
    # A continuous plinth retains sufficient pavement for a passing walker.
    front(p,x,y+.144,h-.18,w-.04,.492,.397,PUTTY)
    for side in SIDE:
        x1=x+side*(w/2-.203)
        p.block(x1,y-.176,3.514,.379,.57,8.062,PEARL,m=STONE)
        p.block(x1,y-.176,h+.348,.425,.62,.783,LAVA,m=MARBLE)
        p.block(x1,y-.472,2.233,.071,.041,1.122,0xA88762,bulb(GOLD,.49),METAL)
    light=seed.choice((WARM,WARM,GOLD,COLD))
    phase=seed.uniform(.076,.369)
    # Street-facing glass and metal thresholds. This is a closed frontage.
    pillar=round((w-.77)/1.173)
    panel=(w-.741)/pillar
    for j in range(pillar):
        u=x+panel*(j+.5-pillar/2)
        face(p,u,y-.028,h+1.529,panel-.017,3.034,
             seed.choice((0x43606A,0x496269,0x5B6061)),bulb(light,phase),GLASS)
        p.block(u-panel*.5,y-.075,h+1.542,.051,.144,3.061,GRAPHITE,m=METAL)
        p.block(u,y-.094,h+.13,panel,.062,.134,BRONZE,m=METAL)
        if j not in (pillar//2-1,pillar//2):
            p.block(u,y-.087,h+1.107,panel-.049,.082,.223,color,m=METAL)
        else:
            s=1 if j==pillar//2 else -1
            p.block(u-s*(panel/2-.127),y-.198,h+1.171,.032,.122,.662,SIGN,m=METAL)
        # The common upper windows sit behind thick sills and slim posts.
        face(p,u,y-.055,5.659,panel-.056,2.621,0x4D5C5F,bulb(light,phase*.45),GLASS)
        p.block(u-panel*.5,y-.084,5.654,.057,.087,2.688,DARK,m=METAL)
    p.block(x,y-.06,2.54,w-.716,.102,.081,GRAPHITE,m=METAL)
    p.block(x,y-.09,6.341,w-.74,.105,.073,DARK,m=METAL)
    front(p,x,y,3.918,w,.531,.764,BASE_RED,m=STONE)
    front(p,x,y-.05,3.401,w-.821,.432,.874,color,m=METAL)
    front(p,x,y,4.203,w+.017,.622,.137,TILE,m=STONE)
    if i%6!=2:
        face(p,x,y-.49,3.403,w-1.23,.75,color,bulb(light,.021),METAL)
        ink(p,label,x,y-.507,3.399,min(3.17,.72*len(label)+.526),.571,LABEL,.931)
    front(p,x,y,7.273,w,.221,.627,SEPIA,m=STONE)
    front(p,x,y,7.664,w+.01,.373,.211,PEARL,m=MARBLE)
    if i%5 in (0,1,2):
        c=seed.choice((0x783B34,0x39574C,0x745344,0x5C6E60))
        d=y-1.816
        p.q((x-w/2+.37,d,2.643),(x+w/2-.37,d,2.643),(x+w/2-.37,y-.09,2.995),
            (x-w/2+.37,y-.09,2.995),c,m=WEAVE)
        face(p,x,d,2.548,w-.731,.205,c,m=WEAVE)
        for s in SIDE:
            u=x+s*(w/2-.508)
            p.beam((u,d,2.618),(u,y-.081,2.097),.041,.048,DARK,m=METAL)
        for j in range(4):
            u=x+(j+.5-2)*(w-.731)/4
            face(p,u,d-.006,2.516,.07,.126,LABEL,m=WEAVE)
    if i%2==0:p.luminaire(x,y-1.402,3.326,7.121,.484)
    shade_details(p,x,y,w,h,i,label,color)

def row(p,x1,x2,y,depth,n,start,labels=True):
    p.section('临街裙房 · 窗格、门头与遮阳棚',STONE)
    x=(x1+x2)/2;w=x2-x1
    p.block(x,y+depth/2,3.213,w,depth,8.653,BEIGE)
    p.block(x,y+depth/2,7.529,w+.053,depth+.08,.293,DOVE)
    for i in range(n):
        xx=x1+(i+.5)*w/n
        if labels:retail_bay(p,xx,y,w/n,start+i)
        # Offset privacy screens cover the inboard faces of the retail run.
        face(p,xx,y+depth+.021,4.128,w/n-.41,4.95,0x465354,bulb(WARM,.059),GLASS)
        for k in range(4):
            p.block(xx+w/n*((k+.5)/4-.5),y+depth+.087,4.123,.098,.169,5.061,BRONZE,m=COPPER)
        p.block(xx,y+depth+.089,4.359,w/n,.171,.17,BEIGE,m=MARBLE)
    for loc in (y+.41,y+depth-.216):p.block(x,loc,7.968,w,.314,.675,PUTTY)
    for xx in (x1+.19,x2-.19):p.block(xx,y+depth/2,7.947,.238,depth,.649,BEIGE)
    for i in range(ceil(w/14)):
        xx=x1+((i+.5)/ceil(w/14))*w
        p.block(xx,y+depth*.632,7.986,2.529,1.212,.707,PUTTY,m=METAL)
        p.block(xx,y+depth*.632,8.371,2.591,1.261,.104,DOVE,m=METAL)
    # Planting follows the setback at the roof rim, away from the front signs.
    for j in range(ceil(w/2.173)):
        xx=x1+j*2.173+.738
        crown(p,xx,y+1.503,8.087,seed.uniform(1.04,1.658),1.131,seed.uniform(.48,.83),seed.choice(canopy),6,True)

def shopfront(g):
    p=Plot(*FRONT)
    main_gate(p)
    row(p,-151.69,-11.368,.54,7.436,20,3)
    row(p,11.368,99.62,.54,7.436,13,16)
    s=p.turn(100.14,1.534,atan2(47.3,86.7))
    row(s,0,91.8,.12,8.529,13,5)
    p.put(s)
    # A short shop wing facing the primary road. Its position is constrained
    # by the NE frontage of the same land parcel.
    t=p.turn(175.5,75.34,pi-atan2(106.2,173.))
    row(t,0,147.117,.21,6.324,21,10)
    p.put(t)
    return p.finish(g,'七一城市森林花园 · 新泰东路入口','w847733348',EXTRA,
        '依据住宅地块、公开照片和路网估计门楼与沿街商业。商铺类别、招牌、灯光和步行入口位置为场景演绎。'+
        '高细节显示时折叠地块内可能重影的自动楼块，退出后恢复原始数据。',
        [SITE,ARCH,DRAW,GATE],use='retail',levels=2,estimated=True,
        roadspace=[*p.geo(0,-1),13,6.005,p.co,p.si])
