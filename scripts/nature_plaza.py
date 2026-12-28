"""Forecourt inlays, accessible sloping edge and the north reflecting pool."""
from nature_site import *

WATERLINE=-1.074
STEP_H=.147
STEP_DEPTH=.624
TREAD_TOP=-51.4
TREAD_FOOT=TREAD_TOP-8*STEP_DEPTH
COPING=-.807
WINTER=0x262D32
COURT=sh.Polygon([(-109,-8),(-114,-40),(-93,-70),(-73,-87),(-31,-87),(35,-82.9),
                  (85,-76.3),(110,-52.5),(98,-40.7),(80,-33.4),(35,-31.),(-79,-18.)])
POND=sh.Polygon([Site().local(*q) for q in POOL])
LIP=sh.Polygon([(-11.2,-51.4),(34.3,-51.4),(35.8,-36.47),(17.95,-25.),(-14.62,-25.)])
DECK=sh.Polygon([(-11.24,-51.391),(34.29,-51.391),(35.78,-36.475),(17.94,-25.012),(-14.611,-25.012)])

def apron_level(x,y):
    # Blend to grade away from steps, leaving the original road and kerb.
    heel=max(abs(x-10)-27.,abs(y+54.)-3.,0.)
    floor0=grade(x,y)+.147
    if heel>=7:return floor0
    return max(floor0,-1.176-.061*heel)

def pieces(shape,size):
    lo,bot,hi,top=shape.bounds
    for i in range(floor(lo/size),ceil(hi/size)):
        for j in range(floor(bot/size),ceil(top/size)):
            bounds=i*size,j*size,(i+1)*size,(j+1)*size
            try:clip=sh.clip_by_rect(shape,*bounds)
            except sh.errors.GEOSException:clip=shape.intersection(sh.box(*bounds))
            if not clip.is_empty:
                yield clip

def paving(p,surface,height,col=FLOOR,mat=PAVE,scale=3.6):
    for poly in pieces(surface,scale):
        for xy,t in triangulate(poly):
            line=[(x,y,height(x,y)) for x,y in xy]
            if mat!=PAVE:
                p.mesh(line,t,col,m=mat)
                continue
            baseU,baseV=xy.min(axis=0)
            u0=floor(baseU/(84*1.174))*84*1.174
            v0=floor(baseV/(74*.694))*74*.694
            qUV=xy-[u0,v0]
            for tri in t:
                p.tex([line[k] for k in tri],qUV[tri],col,PAVE)

def edgewall(p,shape,top,depth,col):
    for line in sh.get_parts(shape):
        for ring in [line.exterior,*line.interiors]:
            a=list(ring.coords)
            for q,r in zip(a,a[1:]):
                if dist(q,r)<.001:continue
                n=max(1,ceil(dist(q,r)/2.))
                for i in range(n):
                    s,e=pt(q,r,i/n),pt(q,r,(i+1)/n)
                    y,w=top(*s),top(*e)
                    p.q(at(s,y-depth),at(e,w-depth),at(e,w),at(s,y),col,m=STONE)

def band(p,shape,height,c,w=.18,material=STONE,offset=.008):
    for line in sh.get_parts(shape):
        if line.geom_type!='LineString':continue
        for a,b in zip(line.coords,list(line.coords)[1:]):
            count=max(1,ceil(dist(a,b)/1.86))
            start=at(a,height(*a)+offset)
            for j in range(1,count+1):
                q=pt(a,b,j/count)
                end=at(q,height(*q)+offset)
                p.beam(start,end,w,.021,c,m=material)
                start=end

def flight(p):
    p.section('入口台基 · 石阶、引导带与侧坡道',STONE)
    paving(p,DECK,lambda x,y:0,0xBCB7AD,PAVE,9)
    edgewall(p,LIP,lambda x,y:-.016,2.25,0xA49F96)
    p.extrude(LIP,-2.52,-.024,BASALT,m=STONE)
    x0,x1=-11.21,30.97
    length=x1-x0
    for j in range(8):
        y=TREAD_FOOT+j*STEP_DEPTH
        z=(j-7)*STEP_H
        p.block((x0+x1)*.5,y+STEP_DEPTH*.5,z-.759,length,STEP_DEPTH,1.517,0xB7B4AB,m=STONE)
        p.block((x0+x1)*.5,y-.024,z-.045,length,.052,.069,0x817F76,m=METAL)
        for q in range(2):
            p.block((x0+x1)*.5,y+.051+q*.049,z+.002,length,.012,.009,STEEL,m=METAL)
        for i in range(21):
            p.block(x0+(.52+(j%2)*.5+i)*1.938,y+.321,z+.002,.014,.568,.007,STEEL,m=METAL)
        for x in (-10.73,30.61):
            p.block(x,y-.058,z-.062,.38,.055,.032,WHITE,bulb(HONEY,.562),LED)
    # Quiet flush slope off the right edge. It meets the same front court
    # as the eight steps and remains traversable by the ordinary controller.
    for x,w in ((31.16,.38),(32.57,2.44),(34.02,.46)):
        p.q((x-w*.5,-68.4,-1.352),(x+w*.5,-68.4,-1.352),(x+w*.5,TREAD_TOP,0),(x-w*.5,TREAD_TOP,0),
            0xAAA69F if w<1 else 0xC6C2B7,m=STONE)
    for x in (31.15,34.13):
        a,b=(x,-68.4,-1.352),(x,TREAD_TOP,0)
        p.beam(a,b,.194,.183,PEARL,m=METAL)
        p.q(shifted(a,h=-.041),shifted(b,h=-.041),shifted(b,h=-1.78),shifted(a,h=-1.78),0x908D87,m=STONE)
        for i in range(14):
            q=pt(a,b,i/13)
            p.pipe(q,shifted(q,h=.886),.026,STEEL,m=METAL,N=6,caps=False)
        p.pipe(shifted(a,h=.886),shifted(b,h=.886),.034,STEEL,m=METAL,N=8)
    # Drain and narrow tactile guide, clear of both door sets.
    for u in range(8):
        p.block(8.56,-51.08+.043*u,.009,37.9,.022,.011,0x514F4B,m=METAL)
    for u in (-5.,5.2,17.,27.7):
        for j in range(14):
            for k in range(3):
                p.block(u+.143*j,-50.36+.134*k,.013,.084,.074,.014,0xBA9B65,m=METAL)
    for x in (-9.,1.1,11.2,21.2,29.1):
        p.block(x,-38.22,.008,.056,26.203,.014,0x90897D,m=METAL)
    for x in (-10.89,29.94):
        for y in (-51.07,-57.86):p.luminaire(x,y,.173,3.16,.186)

def pool(p):
    p.section('北侧 · 浅水倒影池与斜收池沿',MIRROR)
    p.extrude(POND,WATERLINE,WATERLINE,0x26343D,m=MIRROR)
    # The inclined coping projects above the pavement on both ends.
    # It also forms a continuous low collision boundary at walking height.
    outer=POND.buffer(.491,join_style='mitre')
    inner=POND.buffer(-.646,join_style='mitre')
    p.extrude(outer.difference(POND),-2.98,COPING,0x494D4E,m=STONE)
    if len(POND.exterior.coords)==len(inner.exterior.coords):
        for a,b in around(list(POND.exterior.coords)[:-1]):
            d=dist(a,b)
            if d<.001:continue
            n=max(1,round(d/1.42))
            u,v=(b[0]-a[0])/d,(b[1]-a[1])/d
            f=1 if sh.is_ccw(POND.exterior) else -1
            for j in range(n):
                s,r=pt(a,b,j/n),pt(a,b,(j+1)/n)
                t=lambda q:(q[0]-v*f*.678,q[1]+u*f*.678,WATERLINE-.011)
                p.q(at(s,COPING),at(r,COPING),t(r),t(s),0x929DA1 if j%3 else 0x898E94,m=METAL)
                p.beam(at(s,COPING+.002),t(s),.019,.016,BASALT,m=METAL)
    p.section('北侧悬岩 · 水帘与落水纹',CASCADE)
    # Recess the heads into the underside of the cantilever.
    a,b=(-87.71,-44.46,7.421),(-82.24,-34.11,7.271)
    p.beam(a,b,.29,.182,STEEL,m=METAL)
    d=dist(a,b)
    z=WATERLINE
    for j in range(65):
        if j%23 in (0,1,22):continue
        x,r=pt(a,b,(j+.113)/65),pt(a,b,(j+.837)/65)
        low1=shifted(at(x,z),x=-.17,y=.091)
        low2=shifted(at(r,z),x=-.17,y=.091)
        ux,ur=d*j/65,d*(j+1)/65
        p.tex((low1,low2,r,x),[(ux,0),(ur,0),(ur,r[2]-z),(ux,x[2]-z)],0x4B696F,CASCADE)
        if j%4==1:
            line=circular(low1[0],low1[1],.337+(j%7)*.083,n=11,ry=.384)
            p.line([at(q,z+.018) for q in line],.018,0x789697,bulb(ICE,.114),METAL,N=4)
    for i in range(4):
        x,y,_=pt(a,b,(.5+i)/4)
        p.luminaire(x-.7,y+.24,-.95,4.1,.236,1)
    for rail in (1.125,2.96):
        a,b=(-103.-rail,-42.9),(-85.1-rail,-66.6)
        band(p,sh.LineString([a,b]),apron_level,0x887F76,.12)

def terrace(g):
    p=Site()
    p.section('展前广场 · 斜向嵌带和临街缓坡',PAVE)
    walk=COURT.difference(POND.buffer(.21,join_style='mitre'))
    paving(p,walk,apron_level)
    edgewall(p,walk,apron_level,.81,0x918B80)
    for i in range(-11,16):
        x=7.451*i
        track=sh.LineString([(x,-97.),(x-48.25,-31.04)])
        target=walk.intersection(track).difference(LIP.buffer(.31))
        band(p,target,apron_level,0x948D80,.315)
        band(p,walk.intersection(sh.LineString([(x+.401,-97.),(x-47.849,-31.04)])),apron_level,0xACA599,.097)
    flight(p)
    pool(p)
    p.submit(g,'十里店路 · 展前广场和北侧水庭',
             mirror=[p.reflection(*q,WATERLINE) for q in ((-88,-43),(-77,-59),(-61,-52),(-32,-51))],
             sources=[PLANS,VIEWS,
             'https://www.openstreetmap.org/way/1257157026'],estimate='池沿、溢流、台阶级数及侧坡按模型高差和照片拟合')
