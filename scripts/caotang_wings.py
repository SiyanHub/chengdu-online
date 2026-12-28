"""OSM side wings, water gate and former temple approaches.
The non-core wings are exterior studies. Timbered bays and the heights,
projections and elevations of the rear halls are interpolated.
"""
from caotang_halls import *
from caotang_ground import *
from caotang_returns import UNEVEN,irregular,portico

E_CHAMBER=486572606
W_CHAMBER=486573143
WATER_SILL=486574317
WEST_ARCH=486536701
EAST_ARCH=486536534
SERVICE=(487425,487429,1651682,1652464)
# Two coarse envelopes intrude on the entry and one on a pair of
# landscaped walks. The rest are overlapped by surveyed OSM halls.
REMOVE=(1652000,1652054,1652478,1716856,1728914,1728926)
WINGS=(WATER_SILL,WEST_ARCH,EAST_ARCH,E_CHAMBER,W_CHAMBER)
OTHER_HALLS=sorted(set(BUILDINGS)-set(PRIMARY)-set(WINGS))
TEMPLE=(486069117,486540769,486575714)
BACKS={E_CHAMBER,WEST_ARCH,486575808,486540193,486540561}

def halls_frame(k):
    if k==E_CHAMBER:
        pts=BUILDINGS[k][1]
        f=fit(sh.Polygon(pts[4:]))
    elif k==1652464:
        f=frame(k)
        f=f.offset(-2.259,.0,w=f.w-4.518)
    else:
        f=frame(k)
    if k in BACKS:
        f=f.offset(a=pi)
    return f

def short_post(p,f,x,v,z,h,col):
    f.plate(p,x,v,z+h*.018,.299,.303,.242,0x837F6F,m=STONE)
    p.pipe(f(x,v,z+.153),f(x,v,z+h),.119,col,m=WOOD,N=7,r2=.096,caps=False)

def panels(p,f,v,z,span,h,shade):
    """Dark timber window lights, with raised panelled dados."""
    x0,x1=span
    mid=.5*(x0+x1)
    w=x1-x0-.073
    f.plate(p,mid,v,z+h*.496,w,.173,h,shade)
    f.plate(p,mid,v-.096,z+h*.563,w*.899,.049,h*.572,0x403C31,WOOD,bulb(HONEY,.057))
    for offset in (.212,.279,.843,.892):
        f.plate(p,mid,v-.147,z+h*offset,w,.065,.067,WOODEN)
    for u in np.linspace(x0+.153,x1-.153,5):
        f.plate(p,u,v-.131,z+h*.51,.063,.078,h*.873,0x835337)
    for j in range(4):
        x=mid+(j-1.5)*(w-.231)*.25
        f.plate(p,x,v-.109,z+h*.138,(w-.411)*.186,.071,.119*h,0x734931)
        for i in SIDES:
            f.plate(p,x+i*w*.037,v-.139,z+h*.549,.028,.037,h*.557,0x704732)

def wing(p,k,close):
    f=halls_frame(k)
    z=max(LEVELS[k],round(grade(f.x,f.y)+.137,3))
    w,d=f.w,f.d
    large=k in TEMPLE
    h=min(5.744,2.107+.213*d) if large else min(4.521,2.237+.181*d)
    if k==486540769:h+=1.108
    seat=0x94392C if large else 0x683F2B
    plinth=0x817B70
    # A continuous foundation even on the sloping southern edge.
    f.floor(p,0.,0.,z-.103,w-.703,d-.667,3.136,plinth,BRICK)
    f.floor(p,0.,0.,z,w-.471,d-.478,.121,0xA29A88,PAVE)
    side0=.5*w-.694;inside=.5*d-.591
    front=-inside+min(1.581,d*.196)
    v=(front+inside)*.5;dep=inside-front
    plaster=0xDBD3BD if k not in TEMPLE else 0x882E21
    f.plate(p,0,v,z+.501*h,2*side0,dep,h,plaster,m=STONE)
    f.plate(p,0,v,z+.334,2*side0+.063,dep+.073,.687,0x777366,m=BRICK)
    for s in SIDES:
        f.plate(p,s*side0,v,z+h-.291,.164,dep+.243,.327,WALNUT)
        f.plate(p,s*side0,v,z+.716,.126,dep+.141,.077,plinth,m=STONE)
        e=f.offset(s*side0,v,s*pi*.5)
        for i in SIDES:
            if dep<2.3 and i==1:continue
            m=i*.237*dep if dep>2.3 else .0
            dx=min(1.373,dep*.321)
            e.plate(p,m,-.063,z+h*.51,dx,.117,h*.351,0x40392E)
            for u in np.linspace(m-dx*.46,m+dx*.46,6):
                e.plate(p,u,-.129,z+h*.51,.035,.042,h*.349,0x785032)
    bays=3 if w<13.412 else 5 if w<22.114 else 7
    xs=np.linspace(-side0,side0,bays+1)
    # The open eave passage remains outside the infilled wall.
    for x in xs:
        if close:post(p,f,x,-inside,z,h,.128,seat)
        else:short_post(p,f,x,-inside,z,h,seat)
        f.plate(p,x,inside,z+h*.491,.175,.166,h*.985,seat)
        if close:bracket(p,f,x,-inside,z+h-.494,-1,.847,0x6E3926)
    for n,x in enumerate(pairs(xs)):
        a,b=x;mid=(a+b)*.5
        if close or n==bays//2:
            panels(p,f,front-.087,z+.022,x,h-.546,seat)
        else:
            f.plate(p,mid,front-.067,z+h*.495,(b-a)*.784,.123,h*.648,seat)
            f.plate(p,mid,front-.132,z+h*.522,(b-a)*.678,.044,h*.449,0x3F3A31)
            for u in np.linspace(mid-(b-a)*.294,mid+(b-a)*.294,5):
                f.plate(p,u,front-.176,z+h*.521,.048,.029,h*.448,0x8A583E)
        f.plate(p,mid,inside+.035,z+h*.538,(b-a)*.693,.103,h*.381,0x524539)
        for u in np.linspace(mid-(b-a)*.293,mid+(b-a)*.293,6):
            f.plate(p,u,inside+.093,z+h*.534,.048,.048,h*.366,0x88573D)
    for s in SIDES:
        f.plate(p,0,s*inside,z+h-.292,w-.762,.209,.377,seat)
        f.plate(p,0,s*inside,z+h-.064,w-.658,.332,.167,WALNUT)
    if close or large:
        for s in SIDES:
            lantern(p,f,s*side0*.391,-inside,z+h-.501,.155,.273)
        name=BUILDINGS[k][0]
        if k==486575714:name='大雄宝殿'
        if k==486540769:name='藏经阁'
        if name:
            plaque(p,f,-inside-.218,z+h-.617,1.736+.157*len(name),.827,name)
        p.luminaire(*f(.0,-inside,z+h-.852),4.437,.333)
    rise=max(1.,min(3.241,.212*d+.129))
    if large:rise+=.496
    hip=.191*d if large else .0
    coursed(p,f,z+h,w+.095,d+.104,rise,.414 if large else .279,hip,0)
    # Indicate each tile row on the visible edge without a full second
    # mesh of tiles on these more distant structures.
    if close:
        for s in SIDES:
            for u in np.linspace(-w*.429,w*.429,max(12,round(w/.294))):
                v=s*(d*.5+.059)
                p.pipe(f(u,v,z+h-.061),f(u,v+s*.121,z+h-.061),.058,0x515B58,m=CERAMIC,N=5)

def riverside(p):
    f=frame(WATER_SILL)
    z=grade(*f.xy())+.196
    w,d=f.w,f.d;h=3.358
    platform(p,f,z)
    for s in SIDES:
        y=s*(d*.5-.799)
        for u in np.linspace(-w*.5+.793,w*.5-.793,4):
            post(p,f,u,y,z,h,.147,0x6F3322)
            bracket(p,f,u,y,z+h-.577,s,.811)
        f.plate(p,0,y,z+h-.316,w-.755,.195,.343,0x683522)
        for h0 in (.436,.884):
            f.plate(p,0,y,z+h0,w-1.732,.182,.138,0x733D29)
        for i in range(24):
            f.plate(p,(i-11.5)*(w-1.639)/24,y,z+.647,.053,.068,.384,CHEST)
    plaque(p,f,-d*.5+.512,z+h-.572,1.674,.711,'水槛')
    coursed(p,f,z+h,w+.131,d+.213,1.217,.359,.893,1)
    p.luminaire(*f(0,0,z+2.869),4.331,.401)

def wings(g):
    p=PlaceSite()
    p.section('水槛与两侧配殿',WOOD)
    riverside(p)
    for key in WINGS[1:]:wing(p,key,True)
    portico(p,E_CHAMBER)
    p.done(g,'水槛及中轴两翼',list(WINGS),[MAP,ASSEMBLY],
           '主屋顶外缘据地图拟合。配殿只补廊檐和门窗，水槛保持贯通')
    p=PlaceSite()
    p.section('花径北与原草堂寺组群',WOOD)
    for key in OTHER_HALLS:
        if key in UNEVEN:irregular(p,key)
        else:wing(p,key,False)
    p.done(g,'浣花祠及原草堂寺周边',OTHER_HALLS,[MAP,museum(55),museum(57)],
           '依地图建筑外缘绘制瓦顶体量，侧院与原草堂寺未展开室内')
    p=PlaceSite()
    p.section('园墙外缘及附房',WOOD)
    for key in SERVICE:wing(p,key,False)
    p.done(g,'园内外辅助体量',list(SERVICE+REMOVE),[MAP],
           '依据城市底图体量配置四处补景。清除与院墙、登记建筑和园路冲突的通用楼块')
