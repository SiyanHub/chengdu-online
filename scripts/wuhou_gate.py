"""The south gate, its stone guardians and the approach screen wall."""
from wuhou_parts import *

def lion(p,x,y,z,s):
    # 2.7 m overall per museum. Ornament, stone finish and proportions
    # are interpreted from the facade photograph, not a sculptural scan.
    p.section(('东' if s>0 else '西')+'石狮 · 须弥座与卷鬃',STONE)
    stone=0x898778
    old=0x706F62
    moss=0x777862
    bright=0x9B9989
    # local Y increasing away from the street
    def ball(u,v,h,a,b,c,col=stone,n=8,k=5):
        p.ellipsoid(x+u*s,y+v,z+h,a,b,c,col,m=STONE,N=n,K=k)
    def curve(points,r,col=old):
        p.line([(x+u*s,y+v,z+h) for u,v,h in points],r,col,m=STONE,N=5)
    for low,high,a,b,col in [
        (-.135,.17,1.46,1.67,old),(.17,.33,1.39,1.6,stone),(.33,.423,1.49,1.66,bright),
        (.42,.837,1.27,1.48,stone),(.837,.946,1.41,1.55,old),(.945,1.018,1.52,1.62,bright),
        (1.017,1.126,1.435,1.558,stone)]:
        p.block(x,y,z+(low+high)/2,a,b,high-low,col,m=STONE)
    for e in SIDE:
        p.block(x,y+e*.752,z+.625,1.056,.04,.29,old)
        p.block(x+e*.64,y,z+.625,.04,1.237,.308,old)
        for i in range(-2,3):
            ball(i*.186,e*.787,.624,.084,.022,.118,stone,6,3)
            ball(.673*e,i*.222,.625,.036,.094,.123,stone,6,3)
    # Haunches, chest, two bent paws, claws, round collar and ornament.
    ball(.025,.211,1.488,.457,.481,.413,old,10,6)
    ball(0,-.027,1.774,.423,.385,.547,stone,12,7)
    for e in SIDE:
        ball(.339*e,.216,1.397,.191,.318,.297,stone)
        ball(.283*e,-.23,1.49,.154,.148,.411,stone)
        ball(.297*e,-.352,1.221,.194,.236,.115,bright)
        for k in (-1,0,1):
            ball(.297*e+k*.088,-.528,1.206,.057,.079,.075,bright,6,4)
    ball(0,-.512,1.319,.184,.195,.195,moss)
    ball(.014,-.326,1.77,.354,.174,.142,old)
    ball(0,-.468,1.72,.087,.088,.111,bright)
    ball(0,-.104,2.16,.498,.39,.455,stone,14,9)
    for k in range(13):
        a=k*pi*2/13
        u=.433*cos(a);h=2.189+.403*sin(a)
        ball(u,-.248,h,.104,.105,.109,moss if k%2 else old)
        ball(u*.982,-.337,h,.054,.048,.055,bright,6,4)
        if k%2:
            ball(u*.886,.143,h-.076,.126,.136,.131,old)
    for e in SIDE:
        ball(e*.362,-.123,2.43,.141,.093,.152,moss)
        ball(e*.28,-.408,2.18,.164,.121,.165,bright)
        ball(e*.168,-.437,2.274,.115,.079,.096,old)
        ball(e*.171,-.5,2.277,.061,.043,.065,bright)
        ball(e*.17,-.535,2.277,.032,.014,.034,0x534F43,6,4)
        curve([(e*.055,-.519,2.357),(e*.157,-.548,2.396),
               (e*.298,-.457,2.394),(e*.358,-.391,2.321)],.045,bright)
        curve([(e*.094,-.61,2.128),(e*.255,-.56,2.111),(e*.291,-.484,2.025)],.049,stone)
    ball(0,-.443,2.015,.268,.207,.181,0x514C41,10)
    ball(0,-.475,1.924,.233,.221,.086,bright)
    for e in SIDE:
        ball(e*.104,-.538,2.128,.152,.159,.092,bright)
        ball(e*.139,-.645,2.044,.035,.039,.056,PALE,6,4)
        ball(e*.273,-.298,2.014,.128,.16,.125,stone)
    ball(0,-.581,2.191,.131,.139,.086,old)
    for e in SIDE:ball(e*.06,-.706,2.18,.029,.019,.022,0x595647,5,3)
    curve([(.07,.48,1.374),(.32,.552,1.465),(.422,.52,1.671),(.319,.372,1.759)],.093,old)
    ball(.323,.362,1.777,.149,.115,.127,moss)

def festival_lamp(p,x,y,z,r=.5):
    # Ribbed, flattened silk lanterns at the front eaves.
    silk=0xD52713
    def pt(a,h,f=1):
        return (x+r*f*cos(a)*cos(h),y+r*f*sin(a)*cos(h),z+r*.883*sin(h))
    v=np.linspace(-1.08,1.08,10)
    for a in np.linspace(0,2*pi,20,endpoint=False):
        p.loft([[pt(a,h,.967),pt(a+pi/20,h),pt(a+pi/10,h,.967)] for h in v],
               silk,(1.51,.088,.011),WOOD,True)
        for h,q in enumerate(v):
            for j in range(3):
                value=(.821 if j!=1 else 1.273)*(.316+.684*cos(q)**2)
                p.lights[3*(h-len(v))+j]=(value,.077*value,.012*value,WOOD)
    for e in SIDE:
        p.revolve(x,y,[(z+e*r*.749,r*.46),(z+e*r*.825,r*.446),(z+e*r*.856,r*.526)],BRASS,(.46,.15,.012),COPPER,N=14)
    p.pipe((x,y,z+r*.82),(x,y,z+r*1.534),.028,DARK,N=6)
    p.pipe((x,y,z-r*.863),(x,y,z-r*1.34),.083,RED,(.8,.07,.01),WOOD,N=6,r2=.121)
    p.pipe((x,y,z-r*1.332),(x,y,z-r*1.492),.111,BRASS,(.46,.175,.032),COPPER,N=7,r2=.122)
    p.luminaire(x,y,z,5.6,.72,0)

def entry(m):
    p=Site()
    p.section('三开间山门 · 青石阶脚',STONE)
    base=.714
    p.block(0,0,base-.568,13.55,8.062,1.136,ASH,m=BRICK)
    p.block(0,0,base-.071,13.657,8.128,.145,PALE)
    for e in SIDE:step(p,0,4.058*e,.14,base,7.46,e,3,.419)
    for e in SIDE:
        lion(p,e*4.802,-5.173,.134,e)
    p.section('朱墙与中柱 · 对开门扇',WOOD)
    H=5.35
    p.block(0,-.48,4.61,13.45,.813,1.616,RED,bulb(WARM,.037))
    for e in SIDE:
        p.block(e*4.617,-.48,2.243,4.246,.814,3.128,RED,bulb(WARM,.043))
        p.block(e*4.61,-.49,base+.171,4.3,.942,.342,0x67665E,m=BRICK)
        p.block(e*6.469,0,(base+H)/2,.535,7.677,H-base,OXIDE,bulb(WARM,.042))
        p.block(e*6.469,0,base+.206,.598,7.7,.408,ASH,m=BRICK)
        p.block(e*2.461,-.495,2.419,.298,.982,3.456,LACQUER)
        # Swing leaves open inward to leave the centre of the tunnel passable.
        p.block(e*2.344,.995,2.258,.145,2.314,3.078,OXIDE)
        for i in range(4):
            p.block(e*2.248,.991,1.039+i*.806,.087,2.323,.101,LACQUER)
        for i in range(6):
            p.block(e*2.266,.01+i*.388,2.276,.025,.031,3.049,LACQUER)
        p.pipe((e*2.25,1.75,2.312),(e*2.182,1.75,2.312),.129,BRASS,m=COPPER,N=10)
        for a in (2.635,6.31):
            for b in (-2.755,2.74):
                xx=e*a
                p.block(xx,b,base+.274,.486,.502,.547,STONE_C,m=STONE)
                p.block(xx,b,(base+H+.53)/2,.399,.416,H-base-.521,OXIDE,bulb(WARM,.054))
                p.block(xx,b,base+.551,.449,.462,.088,PALE,m=STONE)
                brace(p,xx,b,H-.562,1 if b>0 else -1)
        p.block(e*2.631,0,H-.396,.325,7.216,.36,BROWN)
        p.block(e*4.493,2.697,base+.198,3.795,.327,.376,STONE_C,m=STONE)
        grille(p,e*4.476,2.753,base+.386,3.314,3.466,.055)
    p.section('檐枋与汉昭烈庙匾额',WOOD)
    for e in SIDE:
        for yy,z,w,h,cc in [(2.757,4.312,.471,.352,LACQUER),(2.781,4.605,.388,.284,OXIDE),
                           (2.733,5.023,.54,.529,DARK),(3.365,5.122,.193,.217,BROWN)]:
            p.block(0,e*yy,z,13.247,w,h,cc,bulb(WARM,.055))
        p.block(0,e*3.021,4.366,13.067,.09,.078,TIMBER,bulb(WARM,.074))
        festival_lamp(p,e*4.677,-3.489,4.169,.588)
    # The front plaque reads from right to left; the external signboards use modern text.
    plaque(p,'漢昭烈廟',0,-3.167,4.494,4.641,1.181,0x853323,0x682419)
    for e,t in [(-1,'全国三国文化研究中心'),(1,'成都武侯祠博物馆')]:
        couplet(p,t,2.635*e,-2.997,2.466,.357,2.659,0xE6E2D2,0x2B231A)
    p.block(0,0,5.426,13.378,5.992,.243,DARK,bulb(WARM,.032))
    # Exposed transverse roof ties under the two planes.
    for i in range(-4,5):
        p.block(i*1.514,0,5.274,.145,6.813,.13,TIMBER,bulb(WARM,.03))
    p.section('青灰筒瓦 · 硬山正脊',CERAMIC)
    pitched(p,0,0,5.5,13.995,8.55,2.265,2,RED)
    p.finish(m,'武侯祠 · 汉昭烈庙大门',['w1203841522'],84,
        '原图定位，馆方调查记载面宽 13.5 米、进深 8 米、高 8.5 米，石狮高 2.7 米。门扇、石狮、木构和匾额字形依照片概括。',extra=(FACADE,))

def wall(p,x,y,w,h=3.65,grey=False):
    """A capped run of wall. The true wall width is less than its tile weathering."""
    z=p.surface(x,y)
    p.block(x,y,z+.18,w,.54,1.14,0x656361,m=BRICK)
    p.block(x,y,z+(h+.49)/2,w,.434,h-.49,0x77746C if grey else RED,bulb(WARM,.013),BRICK if grey else 0)
    for zz,d,height,color in [(.68,.607,.124,ASH),(h-.134,.55,.135,LACQUER if not grey else TILE),
                              (h+.024,.729,.194,TILE),(h+.16,.475,.148,SLATE),(h+.267,.276,.093,SPINE)]:
        p.block(x,y,z+zz,w+.028,d,height,color,m=CERAMIC if zz>1 else STONE)
    n=max(1,round(w/.198))
    for i in range(n):
        xx=x+w*((i+.5)/n-.5)
        for e in SIDE:
            p.q((xx-.062,y,z+h+.27),(xx-.068,y+e*.425,z+h+.119),
                (xx+.066,y+e*.425,z+h+.119),(xx+.056,y,z+h+.27),scaled(SPINE,.78+.2*seed.random()),m=CERAMIC)

def medallion(p,x,y,z,s):
    """Low relief. Paired sinuous contours suggest dragons and phoenix tails."""
    def pt(u,h,a=.0):return (x+u,y+s*a,z+h)
    colors=(0x97937E,0xACAA92,0x686B5E)
    for r,hh,col in ((2.28,.021,SPINE),(2.163,.059,ASH),(2.085,.082,0x62665E),(1.939,.108,0x777868)):
        p.q(pt(0,-r,hh),pt(r*1.246,0,hh),pt(0,r,hh),pt(-r*1.246,0,hh),col,m=STONE)
    p.ellipsoid(*pt(0,.34,.145),.204,.136,.204,0xB59F83,m=STONE,N=10,K=6)
    for e in SIDE:
        if s>0:
            line=[(.271,.198),(.476,.17),(.714,.367),(.511,.65),(.537,.959),(.851,.877),
                  (1.199,.556),(1.161,.233),(1.461,-.097),(1.38,-.393),(.947,-.546),
                  (.661,-.414),(.773,-.151),(.939,-.249)]
            for a,b in zip(line,line[1:]):
                p.pipe(pt(e*a[0],a[1],.137),pt(e*b[0],b[1],.137),.086,colors[0],m=STONE,N=6,caps=False)
            p.ellipsoid(*pt(e*.456,.182,.184),.217,.106,.161,colors[1],m=STONE,N=7,K=4)
            p.ellipsoid(*pt(e*.42,.246,.277),.058,.045,.045,colors[2],m=STONE,N=7,K=4)
            for t in range(5):
                k=.07*t
                p.line([pt(e*.492,k+.155,.15),pt(e*(.682+k),k+.169,.159),
                        pt(e*(.817+k),k+.371,.157)],.037,colors[1],m=STONE,N=4)
        else:
            for i in range(7):
                span=1-.11*i
                p.line([pt(e*xx,h,.177) for xx,h in [
                  (.22,.22),(.519,.551),(.744,.26),(1.15*span+.337,.64*span),(.94*span+.642,.168),
                  (1.32*span,-.542*span),(.19,-.62-.112*i)]],.042,colors[i%2],m=STONE,N=5)
            p.ellipsoid(*pt(e*.488,.413,.18),.139,.105,.142,colors[1],m=STONE,N=8,K=4)
        for a in (-1,1):
            for k in (.16,.316,.49):
                p.line([pt(e*(4.77+k*cos(t)),a*(1.541+k*sin(t)),.149) for t in np.linspace(.01,4.18,11)],
                       .045,colors[0],m=STONE,N=4)
    for k in range(-2,3):
        p.line([pt(k*.086,.525,.147),pt(k*.093-.102,.752,.144),pt(k*.063+.086,.927,.154),
                pt(k*.12-.062,1.224-.076*abs(k),.133)],.045,colors[1],m=STONE,N=5)

def screen(m):
    # The mapped centre is 18.84 m south of the original gate's front edge.
    p=Site(-.509,-21.298,atan2(.393,13.17))
    p.section('照壁与双面菱形石刻',STONE)
    y=0
    z=.129
    p.block(0,y,z+3.146,12,.8,6.322,0x72726B,m=BRICK)
    for e in SIDE:
        p.block(0,y+e*.428,z+3.51,11.177,.08,4.958,0x766E60,m=BRICK)
        for t in SIDE:
            p.block(t*5.767,y+e*.461,z+3.452,.462,.246,5.334,SPINE,m=BRICK)
            p.block(t*5.521,y+e*.481,z+3.452,.064,.176,5.334,STONE_C,m=STONE)
        medallion(p,0,y+e*.475,z+3.504,e)
    for a,b,c,d,col in [(.022,12.21,1.476,.366,SLATE),(.469,12.121,1.164,.574,SPINE),(.85,12.242,1.31,.228,ASH),
                        (6.006,12.215,1.209,.161,ASH),(6.179,12.389,1.413,.213,SPINE),(6.365,12.53,1.604,.184,TILE)]:
        p.block(0,y,z+a,b,c,d,col,m=STONE)
    pitched(p,0,y,z+6.465,12.74,1.886,.377,1)
    p.finish(m,'武侯祠 · 照壁',['w1203841532'],9.6,
             '照壁依地图中心与朝向定位。馆方调查记录长 12 米、厚 0.8 米、通高 7.6 米，浮雕按记载简化。')
