"""Jinli south entrance and the southern end of the mapped pedestrian lane.
The entrance is constrained by w116428407 crossing w837197354. No shop names
or exact shop assignments are inferred from photographs. See research/wuhou.md.
"""
from wuhou_halls import *

# Intersection of street and retail precinct boundary in the common local frame.
DOOR=(58.488,11.465)
TURN=atan2(12.15,18.33)
LANE_X=54.68
LANE_Y=17.21
LANE_T=atan2(2.31,154.70)
TOWN='https://www.cdjinli.com/about/intro'
GATE_PHOTO='https://www.travelofchina.com/wuhou-shrine/'
SHOP_PHOTO='https://dp.pconline.com.cn/dphoto/list_3420902.html'
TEXT='铺面按馆方记载的川西双层铺房比例及公开照片拟制。门窗、商品及招牌为业态示意，不对应实测店址。'
WAX=(1,.489,.148)
MORTAR=0x74716A
CLAY=0xA6A093
WALNUT=0x583828
DRESS=0x81512F
COAL=0x2F2721

def gauze(p,x,y,z,s=1,color=0xE37B36):
    """Six-sided lantern, visible ribs and paper inserts."""
    def at(rad,a,h):
        return (x+rad*s*cos(a),y+rad*s*sin(a),z+h*s)
    p.pipe((x,y,z+s*.24),(x,y,z+s*.67),.016*s,COAL,m=WOOD,N=5)
    for a in np.linspace(0,2*pi,6,endpoint=False):
        b=a+pi/3
        u=at(.225,a,-.228);v=at(.254,a,.178)
        p.q(u,v,at(.254,b,.178),at(.225,b,-.228),color,(2.043,.556,.089),WOOD)
        p.beam(u,v,s*.025,s*.03,BROWN,bulb(WARM,.149),WOOD)
        p.pipe(u,at(.212,a,-.394),.014*s,OXIDE,bulb(WARM,.12),WOOD,N=4,r2=.027*s)
    for h,r in [(-.253,.223),(.212,.267)]:
        p.revolve(x,y,[(z+s*(h-.034),s*r),(z+s*(h+.047),s*(r+.013))],TIMBER,bulb(WARM,.217),WOOD,N=6,smooth=False)
    p.revolve(x,y,[(z+s*.251,s*.341),(z+s*.322,s*.169),(z+s*.384,s*.119)],BRASS,bulb(WARM,.139),COPPER,N=6,smooth=False)
    p.pipe((x,y,z-s*.256),(x,y,z-s*.493),s*.023,RED,bulb(WARM,.39),WOOD,N=6,r2=s*.049)

def gate_cap(p,x,y,z,w,d,rise=.45):
    """Grey masonry courses and a small tiled weather-cap under the parapet."""
    for h,t,g,col in ((.037,.171,.12,SLATE),(.194,.38,.189,MORTAR),(.338,.61,.137,0x918B7C)):
        p.block(x,y,z+h,w+t,d+t,g,col,bulb(WAX,.055),STONE)
    for e in SIDE:
        p.q((x-w*.5-.37,y,z+.478+rise),(x+w*.5+.37,y,z+.478+rise),
            (x+w*.5-.111,y+e*(d*.5+.445),z+.428),(x-w*.5+.11,y+e*(d*.5+.445),z+.428),TILE,bulb(WAX,.075),CERAMIC)
        for a in np.linspace(-w*.5-.08,w*.5+.08,round(w/.187)):
            p.beam((x+a,y,z+.491+rise),(x+a,y+e*(d*.5+.452),z+.443),.07,.073,SPINE,bulb(WAX,.074),CERAMIC)
    p.block(x,y,z+rise+.559,w+.914,.221,.234,SPINE,m=CERAMIC)
    for e in SIDE:
        A=x+e*(w/2+.427)
        p.strip([(A-e*.273,y,z+rise+.594),(A+e*.039,y,z+rise+.668),
                 (A+e*.14,y,z+rise+.856)],.15,.14,SPINE,m=CERAMIC)

def street_gate(m):
    p=Site(*DOOR,TURN)
    p.garden.clear(0,.19,36.75,17.23)
    p.section('南门 · 青砖门垛与石础',BRICK)
    # Width follows the pedestrian reservation. Other elevations are relative
    # to the visible inscription, lanterns and people in the entrance photographs.
    for e in SIDE:
        for a,z,w,d,h,col,mat in [
            (3.605,3.182,1.667,1.94,6.459,MORTAR,BRICK),
            (3.612,.324,1.802,2.09,.724,0x605F57,STONE),
            (3.604,.757,1.873,2.181,.188,ASH,STONE),
            (2.946,2.65,.306,2.079,3.736,0x938A79,STONE),
            (4.116,2.756,.411,2.198,3.831,0x636354,STONE),
            (4.699,2.781,.841,1.221,5.556,MORTAR,BRICK),
            (5.618,2.326,1.196,1.045,4.84,0x81796F,BRICK)]:
            p.block(e*a,0,z,w,d,h,col,m=mat)
        # Return to the red street-side walls.
        wall(p,e*10.669,.077,9.774,3.924,True)
        p.block(e*10.766,-.206,2.423,8.813,.192,2.647,0x963B26,m=0)
        for a in [7.316,10.663,14.136]:
            p.block(e*a,-.282,2.258,.367,.373,3.714,0x796E60,m=BRICK)
            p.block(e*a,-.29,.502,.507,.577,.741,SPINE,m=STONE)
        gate_cap(p,e*5.488,.017,4.606,1.507,1.038,.221)
        gate_cap(p,e*4.266,.039,5.804,1.554,1.221,.238)
    p.block(0,0,5.427,7.954,1.823,2.59,0x716E64,m=BRICK)
    p.block(0,0,6.89,6.393,1.278,.644,0x8F8878,m=STONE)
    p.block(0,-.664,6.913,5.964,.116,.493,0x675F52,m=STONE)
    p.section('锦里匾额 · 砖雕与层檐',WOOD)
    for e in SIDE:
        p.block(0,e*.963,4.384,6.407,.363,.409,0x664328,bulb(WAX,.07))
        p.block(0,e*1.141,4.448,6.637,.211,.172,DRESS,bulb(WAX,.239))
        p.block(0,e*.929,5.866,7.266,.282,.182,0x958979,bulb(WAX,.147),STONE)
    for xx in np.linspace(-2.992,2.992,19):
        p.block(xx,-1.023,4.43,.134,.691,.289,0x926947,bulb(WAX,.121))
        p.block(xx,-.849,6.153,.215,.421,.251,0x858170,m=STONE)
    for e in SIDE:
        p.block(e*2.371,-1.003,5.235,1.237,.302,.997,0x887F70,m=STONE)
        p.block(e*2.384,-1.178,5.227,1.011,.069,.808,0x5A554C,m=STONE)
        pts=[(e*(2.392+.347*cos(a)),-1.252,5.233+.269*sin(a))for a in np.linspace(0,2*pi,19)]
        p.line(pts,.034,ASH,m=STONE,N=5)
        for j in range(7):
            a=j*pi*2/7
            p.ellipsoid(e*(2.39+.227*cos(a)),-1.253,5.223+.163*sin(a),.086,.055,.092,ASH,m=STONE,N=6,K=4)
        p.block(e*3.437,-1.076,2.714,.721,.186,3.728,0x453126,m=WOOD)
        # Both inscription boards face outward.
        couplet(p,('客聚五洲樂古今' if e<0 else '史標三國輝秦漢'),e*3.437,-1.189,2.711,.571,3.619,0x362419,0xD8A353)
        p.block(e*3.472,-1.201,.876,.816,.255,.137,DRESS,bulb(WAX,.058),STONE)
        p.block(e*3.472,-1.161,4.596,.912,.296,.142,0xA69377,m=STONE)
        # Paired rows of lanterns frame the transition to the street.
        for a in (4.451,5.349,6.454):
            p.block(e*a,-1.102,4.173,.096,1.215,.108,DARK)
            for j in range(2):
                glow(p,e*a,-1.54,3.708-j*.729,1.216,0)
        for a in (8.762,12.41):
            p.block(e*a,-.602,3.926,.131,1.201,.105,DARK)
            festival_lamp(p,e*a,-.971,3.39,.424)
        p.luminaire(e*4.716,-2.144,3.35,5.217,.951,0)
        gauze(p,e*2.386,-1.536,5.128,1.488,0xDE8A3D)
        p.luminaire(e*2.461,-2.168,4.512,3.823,.886,0)
    p.block(0,-1.14,5.279,3.716,.443,1.484,0xA5885B,bulb(WAX,.098),WOOD)
    plaque(p,'錦里',0,-1.374,5.29,3.452,1.311,0x8F602C,0x3A271C)
    # The entrance has a higher central parapet, stepped shoulders and rounded tile ends.
    gate_cap(p,0,0,6.23,8.217,1.647,.339)
    p.block(0,-.107,7.055,5.125,1.432,1.094,0x766E63,m=BRICK)
    for e in SIDE:
        p.block(e*1.153,-.868,7.258,2.112,.132,.52,0x5C554E,m=STONE)
        for j in range(8):
            t=j*.244+.34
            p.ellipsoid(e*t,-.954,7.277+.099*cos(j*1.17),.163,.065,.101,STONE_C,m=STONE,N=7,K=4)
    gate_cap(p,0,-.106,7.507,5.269,1.402,.302)
    p.section('街前青石与门内照明',STONE)
    drape(p,sh.box(-17,-7.668,14.085,5.122),.106,0x938A80,m=MARBLE,seed=912)
    pavers(p,0,.003,6.721,15.396,1.33,.609,0x999388,lift=.152)
    for e in SIDE:
        p.garden.tree(e*11.322,2.071,12.47,4.683,0)
        p.garden.tree(e*6.079,4.951,10.748,3.731,1)
        p.block(e*3.739,.461,4.283,.136,2.941,.141,0x2E211D,m=WOOD)
        p.block(e*2.389,.309,4.151,.049,1.399,.044,BRASS,bulb(WAX,.758),COPPER)
        pot(p,e*6.557,-1.288,.125,1.144)
        pot(p,e*7.41,-.914,.134,.778)
    p.finish(m,'锦里古街 · 南门',['w837197354'],29.7,
             '门位取锦里街区边界与步行街交点，形制与尺寸按公开照片推算。匾联用内置字体，未复刻原迹。',
             extra=(JINLI,TOWN,GATE_PHOTO,'https://www.openstreetmap.org/way/116428407'),road=(0,1.537,28.61,13.13))
def trade_banner(p,x,y,z,text,index):
    # A two-sided trade flag can be read when approaching from either direction.
    color=(0x723220,0xDFB166,0x344D4A,0x613335,0xAE6539)[index%5]
    textcolor=0x382819 if index%5==1 else 0xEAC486
    p.block(x,y+.133,z+.816,.076,1.46,.069,COAL,m=WOOD)
    p.block(x,y,z,.049,.622,1.386,color,bulb(WAX,.229),WOOD)
    for i in range(3):
        p.block(x,y+(i-1)*.211,z-.742,.038,.182,.137,color,bulb(WAX,.187),WOOD)
    for e in SIDE:
        p.block(x,y+e*.258,z,.058,.018,1.324,BRASS,bulb(WAX,.24),COPPER)
        for j,ch in enumerate(text):
            letters(p,ch,x+.031*e,y,z+.015+(.5-(j+.5)/len(text))*1.166,.392,min(.427,1.076/len(text)),
                    textcolor,bulb(WAX,.516 if index%5!=1 else .036),WOOD,a=e*pi/2,thick=0,style='serif',weight=800,tol=.007)

def porcelain(p,x,y,z):
    # A saucer, cup and loose domed cover with blue underglaze rings.
    white=0xE1DBBF
    blue=0x345578
    p.revolve(x,y,[(z,.047),(z+.011,.058),(z+.026,.097),(z+.032,.096),
                   (z+.023,.046),(z+.073,.061),(z+.117,.081),(z+.121,.079),
                   (z+.127,.061),(z+.144,.016),(z+.158,.019),(z+.163,.026)],white,
              bulb(WAX,.036),CERAMIC,N=16)
    for h,r in ((.029,.098),(.109,.079),(.127,.064),(.16,.028)):
        p.revolve(x,y,[(z+h-.002,r),(z+h+.002,r)],blue,m=CERAMIC,N=16,caps=False)
    for a in np.linspace(pi*.96,pi*2.026,8):
        u=x+.068*cos(a)
        v=y+.068*sin(a)
        p.ellipsoid(u,v,z+.081,.007,.007,.012,blue,m=CERAMIC,N=5,K=3)

def counter(p,x,w,typ):
    p.section('沿街小铺 · 木柜和手艺陈列',WOOD)
    p.block(x,.343,.623,w,.601,.851,0x70442B,bulb(WAX,.079))
    p.block(x,.316,1.068,w+.112,.784,.097,0x98613D,bulb(WAX,.113))
    p.block(x,.402,1.232,w-.066,.368,.264,DRESS,bulb(WAX,.04))
    for i in range(3):
        a=x+(i-1)*w/3
        quad(p,a,.036,.646,w*.31,.571,0x462E26,bulb(WAX,.031))
        quad(p,a,.025,.646,w*.287,.513,0x744231,bulb(WAX,.058))
        for j in range(2):
            X=a+w*(j-.5)*.139
            t=typ%6
            if t==0:
                # Round silk fan, split bamboo handle and a gilt edge.
                col=[0xBF563C,0xE0BA72,0x905054,0x449288][(i+j+typ)%4]
                p.pipe((X,.082,1.084),(X,.082,1.39),.018,BRASS,m=WOOD,N=5)
                p.pipe((X,.088,1.492),(X,.116,1.492),.169,BRASS,m=COPPER,N=12)
                p.pipe((X,.078,1.492),(X,.093,1.492),.148,col,bulb(WAX,.16),WOOD,N=12)
                for k in (-1,0,1):
                    p.ellipsoid(X+.052*k,.073,1.482+.035*cos(k*2),.035,.011,.044,0xE3CCA4,
                                bulb(WAX,.085),WOOD,N=5,K=3)
            elif t==1:
                for yy,zz in ((.069,1.106),(.421,1.363)):
                    p.revolve(X,yy,[(zz,.096),(zz+.148,.148),(zz+.168,.135)],0x84572F,bulb(WAX,.14),WOOD,N=8)
                    for k in range(4):
                        p.ellipsoid(X+.081*cos(k*2.3),yy+.054*sin(k*2.3),zz+.154+.018*k,
                                    .074,.062,.066,(0xDE6630,0xDD8D33,0xC2452D)[(i+j)%3],bulb(WAX,.079),WOOD,N=5,K=3)
            elif t==2:
                col=[0xB85435,0xBC913F,0x618078,0x804568][i+j]
                p.pipe((X,.129,1.103),(X,.129,1.53+.193*j),.116,col,bulb(WAX,.101),WOOD,N=8)
                p.pipe((X,.129,1.53+.193*j),(X,.129,1.591+.193*j),.054,BRASS,m=WOOD,N=8)
                for zz in (1.148,1.192,1.427+.193*j):
                    p.pipe((X,.129,zz),(X,.129,zz+.029),.12,BRASS,bulb(WAX,.179),COPPER,N=8,caps=False)
            elif t==3:
                p.revolve(X,.05,[(1.102,.084),(1.163,.093),(1.216,.143),(1.31,.137),(1.378,.071),
                                  (1.451,.069),(1.477,.106)],0x4D4C3D,bulb(WAX,.081),CERAMIC,N=8)
                p.revolve(X,.05,[(1.468,.111),(1.53,.076)],0xB43B2A,bulb(WAX,.109),WOOD,N=7)
            elif t==4:
                porcelain(p,X,.099,1.116)
            elif typ%18==11:
                p.pipe((X,.094,1.11),(X,.094,1.488),.016,BRASS,m=WOOD,N=5)
                for k in range(5):
                    a=2*pi*k/5+.31
                    p.ellipsoid(X+.081*cos(a),.089,1.546+.081*sin(a),.068,.023,.059,
                                0xCC8132,bulb(WAX,.153),WOOD,N=7,K=4)
                p.ellipsoid(X,.072,1.551,.048,.02,.052,0xE3B954,m=WOOD,N=6,K=4)
            else:
                for y in (.024,.136):
                    p.pipe((X,y,1.11),(X,y,1.76),.011,BRASS,m=WOOD,N=4)
                    for j in range(5):
                        col=0xB03922 if typ%18==5 else (0x996B38,0xCA7E4D,0x617137)[j%3]
                        p.ellipsoid(X,y,1.331+j*.105,.057,.057,.062,col,bulb(WAX,.12),CERAMIC,N=6,K=4)

def tea_counter(p,x):
    p.section('街边茶席 · 木凳与茶托',WOOD)
    top=.958
    p.block(x,-.356,top-.046,1.524,.727,.092,0x966139,bulb(WAX,.112))
    p.block(x,-.12,.581,1.282,.227,.711,COAL,bulb(WAX,.042))
    for e in SIDE:
        p.block(x+e*.652,-.593,.513,.113,.107,.845,0x73432A,bulb(WAX,.054))
        p.beam((x+e*.651,-.608,.692),(x+e*.65,-.181,.913),.08,.091,0x784833)
    p.block(x,-.369,top+.017,.494,.312,.029,0x654327,bulb(WAX,.043))
    for j in range(-8,9):
        p.block(x+.025*j,-.365,top+.034,.019,.259,.008,0xA57347,bulb(WAX,.118),WOOD)
    # Tea caddy, coaster and the nearby wooden stool. The loose bowl is
    # supplied by StreetLife so it can be lifted and replaced.
    p.revolve(x-.448,-.287,[(top,.07),(top+.187,.076),(top+.213,.083)],0x325748,bulb(WAX,.051),CERAMIC,N=9)
    p.revolve(x-.448,-.287,[(top+.207,.087),(top+.239,.081)],BRASS,bulb(WAX,.108),COPPER,N=9)
    for h in (.019,.179):
        p.revolve(x-.448,-.287,[(top+h,.078),(top+h+.004,.078)],BRASS,bulb(WAX,.143),COPPER,N=12,caps=False)
    ink(p,'茶',x-.448,-.367,top+.102,.077,.077,0xE5C67B,.105)
    # A clay teapot stays at the right edge of the table.
    xx=x+.491
    yy=-.317
    p.revolve(xx,yy,[(top,.056),(top+.019,.083),(top+.054,.098),(top+.09,.097),
                       (top+.129,.078),(top+.141,.06),(top+.153,.069),(top+.171,.031),
                       (top+.177,.011),(top+.19,.016),(top+.198,.006)],0x89462C,bulb(WAX,.051),CERAMIC,N=16)
    for h,r in ((.015,.085),(.143,.068)):
        p.revolve(xx,yy,[(top+h,r),(top+h+.004,r)],0x552A1D,m=WOOD,N=16,caps=False)
    p.line([(xx+.079+.077*cos(t),yy,top+.092+.063*sin(t)) for t in np.linspace(-1.535,1.866,12)],
           .011,0x83442B,m=WOOD,N=6)
    p.pipe((xx-.067,yy,top+.077),(xx-.142,yy,top+.101),.029,0x864B31,m=WOOD,N=9,r2=.018)
    p.pipe((xx-.14,yy,top+.094),(xx-.169,yy,top+.16),.018,0x82442B,m=WOOD,N=9,r2=.015)
    y=-1.087
    seat=p.surface(x,y)+.598
    for e in SIDE:
        for a in SIDE:
            p.beam((x+e*.177,y+a*.172,seat-.516),(x+e*.133,y+a*.128,seat-.051),.058,.057,TIMBER)
        p.block(x+.143*e,y,seat-.313,.037,.316,.044,DRESS)
        p.block(x,y+.138*e,seat-.214,.313,.049,.042,DRESS)
    p.revolve(x,y,[(seat-.066,.231),(seat-.021,.237),(seat,.221)],0x955E37,bulb(WAX,.098),WOOD,N=16)
    p.tea.append([round(float(v),4) for v in (*p.geo(x,y),p.elev+seat,*p.geo(x,-.365),p.elev+top+.038,1)])

def stall(p,x,w,typ,shop):
    p.section('川西铺门 · 槽板、横额和挑幌',WOOD)
    # 0.22–0.28 m planks run vertically in timber rails. Front leaves are
    # partly drawn aside, exposing a short retail bay lit from within.
    p.block(x,1.493,1.901,w,.209,3.541,0x482B20,bulb(WAX,.067))
    p.block(x,1.281,2.062,w-.162,.132,2.144,0x472E22,bulb(WAX,.177))
    for j in range(3):
        p.block(x,1.124,1.144+.683*j,w-.31,.339,.071,0x795136,bulb(WAX,.117))
        n=max(3,round(w/.36))
        for i in range(n):
            X=x+(i+.5-n/2)*(w-.576)/n
            h=seed.uniform(.198,.426)
            col=seed.choice([0x984E2D,0xC79051,0xC5AE81,0x587576,0x834E35,0x855944])
            if typ%6 in (3,4):
                zz=1.181+.683*j
                p.revolve(X,1.065,[(zz,.071),(zz+h*.581,.115),(zz+h*.76,.074),(zz+h,.047)],col,bulb(WAX,.092),CERAMIC,N=6)
            elif typ%6==2:
                p.pipe((X,1.092,1.184+.683*j),(X,1.092,1.708+.683*j),.11,col,bulb(WAX,.144),WOOD,N=6)
                p.pipe((X,1.092,1.241+.683*j),(X,1.092,1.28+.683*j),.112,BRASS,bulb(WAX,.147),WOOD,N=6,caps=False)
            else:
                p.block(X,1.069,1.181+.683*j+h/2,(w-.743)/n*.809,.192,h,col,bulb(WAX,.131))
                if i%2==0:quad(p,X,.963,1.181+.683*j+h/2,.083,h*.639,0xF6D9A4,bulb(WAX,.18))
    for e in SIDE:
        p.block(x+e*(w/2-.105),.723,1.908,.197,1.632,3.422,TIMBER,bulb(WAX,.083))
        for i in range(2 if w>4 else 1):
            p.block(x+e*(w/2-.351-i*.247),.104,1.792,.232,.113,3.104,scaled(WALNUT,.93+.18*(i%2)),bulb(WAX,.053))
        gauze(p,x+e*(w/2-.574),.558,2.623,.793,0xDD8743)
    p.block(x,.261,3.107,w-.117,.354,.356,BROWN,bulb(WAX,.04))
    p.block(x,.479,3.266,w-.256,.044,.032,0xECA453,bulb(WAX,.659),LED)
    # Product categories only. No storefront names or specific tenants.
    if typ%3!=1:
        plaque(p,shop,x,-.135,3.105,min(w*.667,2.266),.619,0x8A5B35,0x381F18 if typ%2 else 0x293A33,rtl=False)
    else:
        trade_banner(p,x-w*.5+.467,-.629,2.878,shop,typ)
    if shop!='灯彩':counter(p,x,w*.622,typ)
    else:
        p.block(x,.877,.686,w*.489,.52,.92,WALNUT)
        p.block(x,.83,1.141,w*.58,.719,.101,DRESS,bulb(WAX,.084))
        for j in range(3):gauze(p,x+(j-1)*.488,.598,1.784,1.096-j*.137,0xC86836 if j%2 else 0xDBA452)
    p.luminaire(x,-.543,2.329,4.829,.548,0)
    if shop in ('盖碗茶','花茶'):
        _,north=GATE.local(*p.geo(x,0))
        if 24<north<34 or 46<north<80:tea_counter(p,x)

GOODS=['团扇','川味','蜀锦','老酒','盖碗茶','糖葫芦','竹扇','麻辣','蜀绣','花酿','花茶','糖画',
       '灯彩','芙蓉糕','蜀绢','果酒','茶器','串串']

def market(x,y,a,w,d,idx,n=3,public=True):
    """Row facing local -Y, with the front column line at y=0.
    A shallow row represents a market frontage where only the street and
    district boundary are mapped, leaving everything outside them unchanged.
    """
    p=Site(x,y,a)
    top=6.881+(idx%4)*.247
    level=3.615 if idx%3 else 3.841
    step_h=.234
    light=bulb(WAX,.044)
    p.section('街屋 · 板壁、楼枋与灰砖山墙',WOOD)
    p.block(0,d*.5,step_h-.229,w,d+.256,.458,SPINE,m=BRICK)
    p.block(0,d*.5,step_h-.055,w+.073,d+.517,.118,ASH,m=STONE)
    p.block(0,d-.104,top/2,w,.237,top,MORTAR,m=BRICK)
    p.block(0,d*.5,level,w,d+.957,.235,WALNUT,light)
    p.block(0,d*.5,top-.119,w,d+.642,.242,DARK,light)
    plaster=(CLAY,0xBEB49B,0x887767,0xC5BDA9)[idx%4]
    for e in SIDE:
        p.block(e*(w*.5-.092),d*.5,top*.5,.19,d+.067,top,plaster if idx%3==1 else MORTAR,m=BRICK)
        p.block(e*(w*.5-.099),d*.5,top+.183,.218,d+.218,.405,SPINE,m=BRICK)
    p.block(0,.637,(level+top)/2,w-.287,.261,top-level,plaster,m=STONE)
    p.block(0,-.021,level+.464,w-.086,.268,.896,WALNUT,light)
    p.block(0,-.262,level-.021,w+.279,.234,.213,COAL,light)
    p.block(0,-.356,level+.231,w+.235,.278,.104,DRESS,bulb(WAX,.129))
    p.block(0,-.35,top-.426,w+.214,.266,.328,WALNUT,light)
    p.block(0,-.391,top-.597,w+.202,.297,.061,DRESS,bulb(WAX,.113))
    edges=np.linspace(-w/2+.194,w/2-.194,n+1)
    for i,u in enumerate(edges):
        p.block(u,-.019,step_h+.248,.324,.331,.516,ASH,m=STONE)
        p.block(u,-.032,top*.5+.229,.239,.285,top-.421,COAL,light)
        p.block(u,-.106,level-.276,.323,.429,.213,TIMBER,light)
        p.block(u,-.107,level-.136,.516,.488,.117,DRESS,light)
        brace(p,u,-.027,top-.843,-1,.944)
        p.block(u,.213,top-.421,.228,1.615,.11,TIMBER,light)
        if 0<i<n:
            # Lantern groups hang beneath both the eaves and the balcony.
            for j in range(2):
                glow(p,u,-.641,top-.957-j*.69,1.144,0)
            if idx%2:glow(p,u,-.631,level-.759,.978,0)
    for i,(left,right) in enumerate(zip(edges,edges[1:])):
        u=(left+right)/2
        width=right-left
        typ=idx+i
        if public:stall(p,u,width-.113,typ,GOODS[typ%len(GOODS)])
        else:grille(p,u,.178,.254,width-.152,level-.31,.1,False)
        p.section('二层临街花窗与挑廊',WOOD)
        grille(p,u,.447,level+.583,width-.276,top-level-1.204,.143+(typ%4)*.083,True,
               wood=BROWN if typ%2 else COAL)
        p.block(u,.067,level+.621,width-.16,.191,.129,DRESS,bulb(WAX,.111))
        if idx%3==0:
            rail(p,left+.061,right-.061,-.444,level+.131)
        else:
            for xx in np.linspace(left+.309,right-.309,7):quad(p,xx,-.156,level+.43,.132,.691,DRESS,bulb(WAX,.092))
        if typ%4==2:
            glow(p,u,-.598,top-.975,1.117,4.237)
        if idx%2==0:
            for a in (left+.37,right-.37):
                p.beam((a,-.017,level-.827),(a,-.674,level+.087),.104,.137,TIMBER,light)
    if idx%2==0:
        p.block(0,-.475,level+.144,w+.112,.937,.129,BROWN,light)
        for e in SIDE:p.block(0,-.785,level+.251+e*.089,w+.185,.296,.096,TILE,bulb(WAX,.069),CERAMIC)
        for xx in np.linspace(-w/2,w/2,round(w/.231)):
            p.beam((xx,.074,level+.611),(xx,-.989,level+.343),.19,.081,SPINE,bulb(WAX,.13),CERAMIC)
    p.section('川西小青瓦坡屋面',CERAMIC)
    pitched(p,0,d*.5-.184,top+.165,w+.373,d+1.582,max(1.122,min(2.659,d*.277)),1,plaster)
    return p
def corner(m):
    # Western frontage of the entrance bend. The CBMF proxy intersects
    # the street turning radius. Retain its western corner and pull the shop
    # line back to the documented road width.
    x,y=DOOR
    px=x-6.014*cos(TURN)-8.147*sin(TURN)
    py=y-6.014*sin(TURN)+8.147*cos(TURN)
    p=market(px,py,TURN,6.954,6.688,4,2)
    p.absorb(market(50.685,27.444,pi*.5,11.8,7.298,2,3))
    p.absorb(market(51.367,40.761,pi*.5,13.474,3.091,8,3))
    p.absorb(market(43.279,35.943,pi*.5,27.114,8.102,3,6,False))
    p.finish(m,'锦里古街 · 南口西街屋',['w1348418691','c1715742'],356.58,
             '两处轮廓按街道内侧转折拟合，临近行人道的底层有所退让。'+TEXT,extra=(JINLI,TOWN,SHOP_PHOTO),floors=2)

def annex(x,y,w,d,h):
    p=Site(x,y)
    p.section('西街屋后院 · 砖墙与灰瓦',BRICK)
    p.block(0,0,h*.5-.111,w,d,h+.222,0x8C8374)
    for level in (.33,3.897):
        for xx in np.linspace(-w*.5+1.647,w*.5-1.647,3):
            grille(p,xx,-d*.5-.092,level+.644,1.948,1.712,.119,False)
    for e in SIDE:
        for a in (3.419,h-.211):p.block(0,e*d*.5,a,w+.146,.209,.287,COAL,m=WOOD)
        p.block(e*(w*.5-.13),0,h*.5,.31,d+.269,h,TIMBER,m=WOOD)
    pitched(p,0,0,h+.197,w+.639,d+1.172,1.857,0,0x817969)
    return p

def west(m):
    # w1348418690 has three west-facing returns. Keep the courtyards
    # between those wings open and slope down from the principal roof.
    p=Site(42.274,83.263)
    bounds=(56.697,69.658,82.947,96.934,109.883)
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        y=(a+b)*.5
        x=48.174+(y-56.697)*.0097
        p.absorb(market(x+1.138,y,pi*.5-.0097,b-a-.038,x-39.608,1+3*i))
    p.absorb(annex(35.632,67.164,10.817,7.017,6.309))
    p.absorb(annex(35.727,84.721,10.129,6.716,6.188))
    p.absorb(annex(36.162,106.119,9.41,7.687,6.528))
    p.garden.tree(-7.618,-6.27,9.158,3.268,1)
    p.garden.tree(-6.971,12.288,11.428,3.117,0)
    p.finish(m,'锦里古街 · 西排街屋',['w1348418690'],626.69,
             '按地图保留西侧三处后院横屋及临街长排，檐廊略向街面外挑。'+TEXT,extra=(JINLI,TOWN,SHOP_PHOTO),floors=2)

def lane_center(y):
    return LANE_X-(y-LANE_Y)*2.31/154.70

def east(m):
    p=Site(lane_center(63.453),63.453,LANE_T)
    p.section('街巷青石板与路缘',STONE)
    p.garden.clear(0,-.367,21.918,95.222)
    p.garden.clear(-15.896,0,10.166,94.869)
    drape(p,sh.box(-7.382,-46.192,4.43,46.393),.115,0x837D6D,m=MARBLE,seed=339)
    pavers(p,0,-.214,5.683,93.324,1.217,.506,0x999485,.167)
    for e in SIDE:
        walkway(p,[(3.137*e,t)for t in np.linspace(-46,46,21)],.454,.137,0x69675D,m=STONE)
    # East buildings only have two small proxy footprints and the surveyed
    # public street reservation. A shallow shopfront sits between these and
    # the precinct edge. Do not close the lane with the old centroid proxies.
    boundaries=[18.687,31.528,44.818,57.568,70.351,82.961,96.081,108.946]
    for i,(a,b) in enumerate(zip(boundaries,boundaries[1:])):
        y=(a+b)*.5
        x=lane_center(y)+(3.146 if i not in (1,5) else 3.356)
        depth=(60.663 if y<36 else 59.609-(y-36.12)*.0216)-x
        p.absorb(market(x,y,-pi*.5+LANE_T,b-a-.089,max(1.974,depth),(14,11,3,15,12,2,6)[i]))
    # Set back from both corners so that the six-metre public right of way
    # remains continuous through the bend.
    gl,gb=DOOR
    ab=market(gl+3.371*cos(TURN)-4.716*sin(TURN),gb+3.371*sin(TURN)+4.716*cos(TURN),
              TURN-pi*.5,7.644,5.238,6,2)
    p.absorb(ab)
    for i,y in enumerate([-40.9,-27.5,-13.77,1.077,13.073,32.811,46.293]):
        # Keep the trunks outside the buildings.
        p.garden.tree(7.473,y,12.945+(i%3)*.915,3.31,0 if i%2 else 1)
    # Preserve the visible break between the west building footprints.
    p.garden.tree(-5.625,-11.219,10.061,3.082,1)
    p.finish(m,'锦里古街 · 南段步行街与东侧铺面',['w116428407','c4188388','c4188432'],44.55,
             '沿地图步行街复原南段约 90 米，东侧缺完整建筑轮廓。两处压住行人道的推算轮廓按街宽退让，沿街只补示意铺面。'+TEXT,
             extra=(JINLI,TOWN,SHOP_PHOTO),floors=2,road=(0,0,14.5,94.749))

def jinli(m):
    street_gate(m)
    corner(m)
    west(m)
    east(m)
