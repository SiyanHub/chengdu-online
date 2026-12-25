"""Buildings framing the station forecourts, in the station's local axes.

Only measured outlines are used as plan control points. Heights marked
'photo' are approximations. The original OSM and CBMF data stay unchanged.
"""
from placekit import (BLANK, COPPER, FOLIAGE, GLASS, LED, METAL, STONE, Place,
                      bulb, scaled, top, sin, cos, pi, sh, np)
from east_station import (X, N, ANGLE, IVORY, CAP, STEEL, LIGHT, TINT, WARM,
                          WHITE, COOL, BLUE, RED, strip, inscription, station)


def site(cx,cy):
    p=Place(X,N,ANGLE,top(*station().geo(cx,cy)))
    p.anchor=(cx,cy)
    return p


def finish(p,g,name,oid,rise,area,more=(),**opts):
    x,y=p.anchor
    p.xy=p.geo(x,y)
    p.v=np.asarray(p.v)-np.array([x,y,0.])
    p.export(g,name,oid=oid,replaces=[oid,*more],span=rise,area=area,key='2_-1',**opts)


def round_box(cx,cy,w,h,r):
    return sh.box(cx-w/2+r,cy-h/2+r,cx+w/2-r,cy+h/2-r).buffer(r,quad_segs=6)


def ring(p,g,lo,hi,col,lit=BLANK,m=METAL,offset=.13):
    # Small outward lip. Omit horizontal return faces for shallow mullions.
    r=g.buffer(offset,join_style='mitre').exterior
    v=np.array(r.coords)
    p.loft([[(x,y,z) for x,y in v] for z in (lo,hi)],col,lit,m,smooth=True)


def verticals(p,g,lo,hi,step,width,col,lit=BLANK,m=METAL,depth=.16):
    q=g.buffer(depth,join_style='mitre').exterior
    for x,y in zip(np.asarray(q.coords),np.asarray(q.coords)[1:]):
        v=y-x
        count=max(1,round(np.linalg.norm(v)/step))
        d=v/max(.001,np.linalg.norm(v))*width/2
        for i in range(count):
            c=x+v*((i+.5)/count)
            p.q((*list(c-d),lo),(*list(c+d),lo),(*list(c+d),hi),(*list(c-d),hi),col,lit,m)


def roof_detail(p,x,y,z,count=5,step=7.7):
    for i in range(count):
        cx=x+step*i
        p.block(cx,y,z+.86,4.75,6.43,1.72,0xa4abad,BLANK,METAL)
        for j in (-1,1):
            p.revolve(cx,y+1.62*j,[(z+1.71,1.29),(z+1.96,1.29)],STEEL,N=9)
            p.revolve(cx,y+1.62*j,[(z+1.96,.48),(z+2.02,.48)],LIGHT,N=7)


def longemont(g):
    p=site(243.9,232.7)
    # The OSM way wraps a rounded forward blade and two rear wings. The
    # continuous rear floorplate and the lower flared plinth follow the photos.
    p.section('嘉陵江路 · 曲面裙楼与门廊',GLASS)
    plinth=sh.Polygon([(206.,191.),(216.,174.),(227.,166.),(246.,163.),
                       (270.,171.),(298.,189.),(296.,255.),(282.,271.),
                       (219.,271.),(204.,257.)]).buffer(-10.).buffer(10.,quad_segs=6)
    p.extrude(plinth,-3.8,24.,0x466974,(.195,.159,.117),GLASS)
    ring(p,plinth,0,1.4,0x7e7b70)
    verticals(p,plinth,1.,23.,2.88,.181,0x94a9ab,bulb(COOL,.2))
    for z in (5.,10.,15.,20.,23.):
        ring(p,plinth,z,z+.48,0xc0996c,bulb(WARM,.72),COPPER,.21)
    ring(p,plinth,21.5,24.33,0xb58e65,bulb(WARM,.59),COPPER,.31)
    p.extrude(plinth.buffer(-1.1),24.,24.17,0x6c7451,BLANK,FOLIAGE)
    p.extrude(plinth.buffer(-5.),24.19,24.22,0x998a77,BLANK,STONE)
    for y in (191.,209.,227.):
        p.block(280.,y,24.65,21.,11.,.82,0x687447,BLANK,FOLIAGE)
        for x in (273.,280.,287.):
            p.ellipsoid(x,y,25.95,2.65,2.31,1.66,0x466742,BLANK,FOLIAGE,N=9,K=5)
    for x in np.linspace(217.,264.,8):
        p.ellipsoid(x,182.8,25.54,2.31,2.1,1.41,0x48653a,BLANK,FOLIAGE,N=8,K=4)
    for s in (-1,1):
        p.block(242.+s*16.,179.,11.97,5.,25.,24.3,0xb3966c,bulb(WARM,.22),STONE,a=-.44*s)
        p.block(241.8+s*9.71,169.,4.23,1.31,3.1,8.46,0xb9a184,BLANK,STONE)
    p.revolve(242.,166.,[(5.22,17.2),(6.1,17.4),(8.54,13.06),(11.9,11.61),
                         (16.,11.8),(21.,12.3),(24.1,13.56)],0x3e565e,bulb(COOL,.11),GLASS,
              N=28,d=.5)
    for z in np.arange(5.8,24.,1.14):
        r=12.1+.034*(z-15.)**2+max(0,9.-z)*.94
        p.revolve(242.,166.,[(z,r),(z+.32,r)],0xcab18e,bulb(WARM,.53),METAL,N=28,d=.5,caps=False)
    p.block(242.,158.,5.03,23.4,7.94,.52,LIGHT,bulb(WARM,.73),METAL)
    inscription(p,'成都龙之梦大酒店',242.,157.46,4.57,18.,1.62,0,CAP,bulb(WARM,1.65))
    p.section('龙之梦大酒店 · 玻璃圆端与竖向灯幕',GLASS)
    # The hotel confirms dining on 42F. Roof and crown heights are rounded
    # community estimates, not inferred from the guest-facing floor count.
    blade=round_box(241.12,216.9,35.6,55.,17.56)
    p.extrude(blade,24.,187.,0x22495d,(.021,.071,.121),GLASS)
    verticals(p,blade,24.1,189.5,1.62,.23,0x455c65,bulb(COOL,.24),METAL,.135)
    ring(p,blade,187.,190.41,0x475862,bulb(COOL,.155),METAL,.05)
    ring(p,blade,190.42,191.,0x8b9494,bulb(WHITE,.76))
    for z in np.linspace(25,183.,16):
        ring(p,blade,z,z+.71,0x2c424f,bulb(COOL,.1),offset=.26)
    # Cool colour gradients through the vertical fins only light after dusk.
    edge=blade.buffer(.186).exterior
    for i,t in enumerate(np.linspace(0,edge.length,88,endpoint=False)):
        a=edge.interpolate(t); b=edge.interpolate(t+.26)
        for j in range(10):
            z=25.+j*16.
            phase=cos(i*.19-j*.916)
            col=(.12+.196*(phase+1),.46+.291*(1.-phase),1.38)
            p.q((a.x,a.y,z),(b.x,b.y,z),(b.x,b.y,z+15.75),(a.x,a.y,z+15.75),
                0x77898b,col,METAL)
    for s in (-1,1):
        inscription(p,'Longemont',241.12+s*18.38,216.9,185.32,23.,4.84,
                    s*pi/2,CAP,bulb(WHITE,2.4),style='serif')
    p.extrude(blade.buffer(-.2),187.01,187.39,0x909998,BLANK,METAL)
    p.block(241.,216.,188.5,14.,18.,2.6,0x738386)
    roof_detail(p,232.,203.,187.4,3,7.2)
    p.section('北翼 · 银灰色弧墙和水平窗带',METAL)
    wing=sh.LineString([(219.,261.),(235.,245.),(250.,245.),(274.,261.)]).buffer(9.5,quad_segs=7)
    p.extrude(wing,24.,158.,0x607f8b,(.095,.106,.094),GLASS)
    for z in np.linspace(24.4,156.4,39):
        ring(p,wing,z,z+1.68,0xc1c2bf,bulb(WARM,.14),offset=.19)
        ring(p,wing,z+1.689,z+1.89,0x9d9685,bulb(WARM,.71),offset=.24)
    verticals(p,wing,24.,157.,2.05,.196,0x808e92,bulb(WHITE,.082),depth=.12)
    p.extrude(wing.buffer(-.17),158.,158.33,0x838e92)
    ring(p,wing,158.,160.8,0x506169,bulb(COOL,.14))
    for s in (-1,1):
        x=246.5+s*37.51
        p.block(x,260.,159.5,.43,15.6,2.86,STEEL)
        inscription(p,'瑞峰酒店',x+s*.28,260.,159.5,14.4,2.23,s*pi/2,RED,(2.3,.161,.079))
    p.section('东广场北侧 · 酒店前庭', STONE)
    p.block(221.,160.,-1.03,29.,15.,1.55,0x9c9c8f)
    for x in np.arange(208.,233.,5.2):
        z=p.surface(x,154.)
        p.revolve(x,154.,[(z,.8),(z+.72,1.03)],0xaa9778,N=8)
        p.ellipsoid(x,154.,z+1.03,1.18,1.22,.96,0x5d724a,BLANK,FOLIAGE,N=8,K=5)
    # A thin 60 m CBMF spike stands in the entrance apron in this tile.
    # The other fragments are embedded in the new shared plinth.
    finish(p,g,'成都龙之梦大酒店', 'w653532345',191.,2922.67,
           ['c1714682','c505491','c1639476','c1639528','c1639551','c1639573','c1639579','c1639618'],
           source='photo',basis='高楼迷社区索引与建筑外观估计',use='hotel',
           detailText='主楼和附翼分别按约 191 米与 161 米建模，来源为社区索引，未核到竣工图。酒店资料仅确认餐吧位于 42 楼。裙楼、灯光与绿化按照片推演。',
           links=['https://www.longemonthotels-chengdu.com/about/3',
                  'https://gaoloumi.cc/forum.php?mod=viewthread&tid=3279867',
                  'https://www.canny-elevator.com/cases/show-508.html'])
    p=site(239.,329.)
    p.section('嘉陵江路 · 酒店公寓裙楼与圆角塔楼', METAL)
    podium=round_box(239.,328.6,72.,73.,7.3)
    p.extrude(podium,-3.,17.1,0x486874,bulb(WARM,.16),GLASS)
    p.extrude(podium,17.11,17.32,0xa29e96,BLANK,STONE)
    for z in (4.7,8.9,13.,16.6):
        ring(p,podium,z,z+1.02,0xc3aaa0,bulb(WARM,.42))
    rear=round_box(239.,329.,59.,58.,21.)
    p.extrude(rear,17.,100.,0x314755,(.072,.089,.099),GLASS)
    p.extrude(rear,100.,100.08,0x919696,BLANK,METAL)
    for z in np.arange(17.,99.7,3.55):
        ring(p,rear,z,z+.99,0x515f64,bulb(WARM,.43))
    verticals(p,rear,17.,100.,2.26,.179,0x65777d,depth=.114)
    p.block(241.,329.,101.,26.,21.,2.,0x7e8c92)
    roof_detail(p,228.,316.,100.,4)
    finish(p,g,'成都龙之梦瑞峰公寓酒店','w1357151800',100.,5238.29,source='photo',
           basis='地图轮廓与酒店群外景估计',use='hotel',
           detailText='按已标轮廓定位，塔楼高度、圆角与分层灯带参考街区外景。')


def perennial(g):
    # Owner describes two interconnected buildings with six floors above
    # ground. The original 25-storey tag on the east one is kept in source mode.
    links=['https://www.perennialholdings.com/cn/properties/china/ch-perennial-international-health-medical-hub.html',
           'https://www.prlmyg.com/h-nd-144.html']
    for right in (False,True):
        x,y,w,h=(-254.,237.8,83.,186.8) if right else (-390.4,239.1,96.1,179.8)
        p=site(x,y)
        p.section('健康城 · 六层连廊式医疗综合体',GLASS)
        body=round_box(x,y,w,h,10.4)
        if not right:
            body=body.difference(sh.box(-394.1,202.7,-358.9,255.3))
        p.extrude(body,-3.,26.4,0x3b5962,(.089,.12,.13))
        verticals(p,body,.1,26.5,2.75,.151,0x627780,depth=.12)
        for j,z in enumerate((.1,5.2,9.44,13.68,17.92,22.16,26.4)):
            ring(p,body,z-.4,z+.44,0x6c777a,bulb(WHITE,.036),METAL,.19)
            if j>0:ring(p,body,z+.12,z+.39,0xba9575,bulb(WARM,.174),COPPER,.31)
        ring(p,body,25.9,27.,0xb9b8ac,bulb(WARM,.22),METAL,.56)
        p.extrude(body.buffer(.51),26.51,26.63,0xb9b8b4,BLANK,STONE)
        p.section('香槟金飘带与通高门厅',COPPER)
        y0=y-h/2
        for sign in (-1,1):
            cx=x+sign*(w*.5-.26)
            for i in range(3):
                z=7.8+4.1*i
                y1=y0+18.+i*8.
                y2=y+h/2-18.-i*9.
                p.block(cx+sign*.78,(y1+y2)*.5,z,1.28,y2-y1,1.18,0xb38b64,bulb(WARM,.23))
        p.block(x-5.,y0-.5,13.43,w*.72,1.7,2.36,0xb79269,bulb(WARM,.24))
        p.block(x+6.,y0-.5,18.98,w*.72,1.7,2.31,0xb79269,bulb(WARM,.24))
        p.block(x-w*.32,y0-.5,8.84,2.,1.7,9.43,0xb79269,bulb(WARM,.24))
        p.block(x+w*.32,y0-.5,17.,2.,1.7,5.97,0xb79269,bulb(WARM,.24))
        p.block(x+1.,y0-1.96,5.36,w*.49,6.,.56,0x929899,bulb(WHITE,.25),METAL)
        p.block(x+1.,y0-.92,2.54,w*.44,.68,5.07,0x375361,bulb(COOL,.3),GLASS)
        for cx in np.linspace(x-w*.19,x+w*.19,8):
            p.block(cx,y0-1.38,2.56,.213,.32,5.12,LIGHT,BLANK,METAL)
        sign='鹏瑞利医疗健康中心'
        inscription(p,sign,x,y0-1.44,13.4,w*.49,1.53,0,CAP,bulb(WARM,.9))
        p.block(x,y0+2.,27.91,w*.61,.52,2.41,0x596266,BLANK,METAL)
        inscription(p,'鹏瑞利健康城',x,y0+1.62,27.92,30.,2.17,0,
                    0xebf0dc,bulb(WHITE,1.44))
        p.section('屋面设备与两楼间的架空连廊', METAL)
        for yy in (y-55.,y+42.):
            roof_detail(p,x-23.,yy,26.41,6)
        p.block(x-16.,y,27.91,19.,42.,3.,0xb1b5b2)
        for k in range(5):
            p.block(x-16.,y+8.1*(k-2),29.52,14.,.29,.252,LIGHT)
        if right:
            for yy in (184.,282.):
                p.block(-318.97,yy,13.65,47.38,10.,5.61,TINT,bulb(WHITE,.24),GLASS)
                for z in (10.82,16.45):
                    p.block(-318.98,yy,z,47.63,10.65,.53,0xcfcac5,bulb(WARM,.23))
                for xx in np.linspace(-340.,-298.,17):
                    p.block(xx,yy,13.64,.135,10.21,5.61,LIGHT)
        ident='w776174896' if right else 'r10750250'
        finish(p,g,'鹏瑞利国际医疗健康中心 · '+('东楼' if right else '西楼'),ident,27.,
               15165.91 if right else 15203.7,source='photo',floors=6,basis='开发商公开层数与外观估计',
               use='hospital',detailText='鹏瑞利集团披露 A 地块两座相连建筑地上 6 层、地下 3 层。按公开层数和约 4.5 米层高估计，连廊、机房、色彩按外景示意。',links=links)


def administration(g):
    p=site(-331.,-200.)
    p.section('综合楼 · 退台与玻璃内院',GLASS)
    footprint=sh.Polygon([(-439.,-239.),(-328.7,-238.3),(-328.8,-194.6),(-276.9,-194.3),
                          (-276.9,-213.3),(-223.7,-213.),(-223.8,-161.9),(-360.6,-162.9),
                          (-360.5,-207.3),(-439.1,-207.9)])
    p.extrude(footprint,-2.,17.68,0x455c61,(.085,.108,.096))
    p.extrude(footprint.buffer(.39,join_style='mitre'),17.68,17.76,0xb4ada8,BLANK,STONE)
    verticals(p,footprint,.05,17.,2.35,.124,LIGHT,BLANK,METAL,.16)
    for z in (4.2,7.45,10.7,13.95,17.2):
        ring(p,footprint,z,z+.28,0x96958c,bulb(WHITE,.051),offset=.17)
    ring(p,footprint,15.65,17.85,IVORY,bulb(WHITE,.19),STONE,.42)
    for x in np.arange(-356.,-226.,7.3):
        p.block(x,-162.3+(x+360.)*.007,8.24,1.06,2.16,16.36,
                IVORY if int(abs(x))%3==1 else 0x7b4941,bulb(WARM,.147),STONE)
    for x,y in ((-412.,-223.),(-253.,-185.),(-320.,-177.)):
        roof_detail(p,x-9.,y,17.68,4,6.2)
        p.block(x,y+8.,18.62,23.,6.54,1.91,0xabadac,BLANK,METAL)
    p.block(-291.,-157.8,4.15,27.,10.3,.48,0xcac9c9,bulb(WARM,.22),METAL)
    finish(p,g,'成都火车东站综合楼','w503095760',17.68,9243.72,source='grid',
           use='office',basis='原图层高度与航拍轮廓',detailText='按原图层估高，体块按 OSM 轮廓，门廊、立柱和设备间参照西广场航拍。')


def coaches(g):
    p=site(253.,-238.)
    p.section('汽车客运站 · 斜向门厅与悬挑白檐',GLASS)
    outline=sh.Polygon([(208.4,-279.2),(300.4,-279.2),(301.5,-260.),
                        (300.5,-226.4),(207.9,-190.5)])
    p.extrude(outline,-3.,15.21,0x294953,(.068,.145,.156))
    verticals(p,outline,0.,15.4,2.17,.138,LIGHT,bulb(WHITE,.08))
    for z in (4.9,9.6,14.53):
        ring(p,outline,z,z+.47,LIGHT,bulb(WARM,.25))
    p.extrude(outline.buffer(3.,join_style='mitre'),14.84,16.,IVORY,bulb(WHITE,.37),METAL)
    ang=-.37
    def point(u,v,z):return (254.2+cos(ang)*u-sin(ang)*v,-208.45+sin(ang)*u+cos(ang)*v,z)
    p.block(*point(0,8.6,14.98),96.,14.,.78,CAP,bulb(WHITE,.32),METAL,a=ang)
    p.block(*point(0,1.58,5.39),45.,6.,.83,LIGHT,bulb(WARM,.33),METAL,a=ang)
    for u in range(-43,46,11):
        p.beam(point(u,8.,-1.),point(u,12.5,14.7),.91,1.3,IVORY,bulb(WHITE,.25),STONE)
    p.block(*point(0,1.,10.44),58.,1.,5.86,0xeeece4,bulb(WHITE,.29),METAL,a=ang)
    inscription(p,'成都东站汽车客运站',*point(0,1.6,11.22),51.,2.72,ang+pi,RED,(2.1,.027,.031))
    inscription(p,'LONG DISTANCE BUS TERMINAL',*point(0,1.6,8.75),35.,.97,ang+pi,RED,(1.69,.055,.04))
    roof_detail(p,225.,-256.,16.,7)
    finish(p,g,'成都东站汽车客运站','r17923624',16.,6546.91,source='osm',floors=4,
           basis='OSM 建筑高度与外景照片',use='transportation',
           detailText='按地图斜切轮廓、16 米高度建模。顶棚、斜柱和双语入口按客运站外景表现。',
           links=['https://www.openstreetmap.org/relation/17923624','https://travel.ifeng.com/c/8MO3sK7RMjC'])


def neighbours(g):
    longemont(g)
    perennial(g)
    administration(g)
    coaches(g)
