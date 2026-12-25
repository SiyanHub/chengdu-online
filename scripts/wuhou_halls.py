"""Timber thresholds, gallery walks and hall reconstructions. All architectural
joins use the same local basis; bearings on either side face the actual court.
"""
from wuhou_yards import *

PEACOCK=0x355849
VERDIGRIS=0x447168
CINNABAR=0x983524
STONEPOST=0x55483E
CLAY=0xB5744F

def trim(p,x,y,z,w,rich=False):
    """Ornamental spar between principal uprights. Local plane faces south."""
    p.block(x,y,z,w,.254,.364,BROWN,bulb(WARM,.048),WOOD)
    for e in SIDE:
        p.block(x,y-.098,z+e*.176,w,.108,.055,BRASS if rich else TIMBER,bulb(WARM,.074),WOOD)
        if rich:
            for j in range(3):
                a=x+e*(w*.5-.18-j*.2)
                p.block(a,y-.144,z,.171,.072,.269,(PEACOCK,CINNABAR,VERDIGRIS)[j],bulb(WARM,.038),WOOD)
                quad(p,a,y-.191,z,.051,.17,BRASS,bulb(WARM,.146),COPPER)
    if rich:
        quad(p,x,y-.136,z,w-1.6,.244,PEACOCK)
        for a in np.linspace(x-w*.5+.92,x+w*.5-.92,9):
            p.q((a-.096,y-.153,z),(a,y-.153,z-.073),(a+.096,y-.153,z),(a,y-.153,z+.073),
                BRASS,bulb(WARM,.162),COPPER)

def colored_brace(p,x,y,z):
    """Carved pendants below the beam, gilded cheek blocks and a painted knee."""
    brace(p,x,y,z,-1,1.37)
    for i,col in enumerate((CINNABAR,PEACOCK,CINNABAR)):
        b=.27+.31*i
        p.block(x,y-b,z+.225,.399,.24,.255,col,bulb(WARM,.053),WOOD)
        p.block(x,y-b,z+.289,.428,.272,.047,BRASS,bulb(WARM,.132),COPPER)
    for e in SIDE:
        p.beam((x+e*.118,y-.168,z-.844),(x+e*.118,y-1.353,z+.12),.123,.18,PEACOCK,m=WOOD)
        p.line([(x+e*.175,y-a,z+h) for a,h in [(.198,-.856),(.732,-.457),(1.247,-.037),(1.398,.122)]],
               .028,BRASS,bulb(WARM,.171),COPPER,N=5)
    for a,h,r in ((.344,-.624,.128),(.79,-.333,.116),(1.259,.009,.138)):
        p.ellipsoid(x,y-a,z+h,r*1.37,r,r,BRASS,bulb(WARM,.19),COPPER,N=7,K=4)

def crossing(m,inner=False):
    """The open three-bay second gate and the threshold to Zhuge Liang's court."""
    if inner:
        p=Site(.812,137.568)
        ids=['w653532216']
        w,d,bay,plate=13.378,9.811,5.054,5.768
        title='武侯祠'
        pairs=('一對足千秋','兩表酬三顧')
        area=132.55
    else:
        p=Site(-.659,61.32)
        ids=['w1203841548']
        w,d,bay,plate=12.164,8.569,4.751,5.374
        title='明良千古'
        pairs=('歷齊楚幽燕越吳秦蜀艱難留廟祀一堂上下共千秋','合祖孫父子兄弟君臣輔翼在人綱百代存亡爭正統')
        area=96
    p.section('三开间穿堂 · 石阶与柱础',STONE)
    base=.664 if inner else .583
    p.block(0,0,base-.391,w,d,.782,ASH,m=BRICK)
    p.block(0,0,base-.057,w+.177,d+.172,.118,STONE_C,m=MARBLE)
    for e in SIDE:step(p,0,e*(d*.5+.064),.144,base,8.33,e,3)
    p.section('分心柱与隔扇',WOOD)
    lines=[-w*.5+.398,-bay*.5,bay*.5,w*.5-.398]
    front=d*.5-1.066
    for e in SIDE:
        xx=e*(w+bay)*.25
        for s in SIDE:
            p.block(e*(w*.5-.19),s*front*.72,base+1.66,.183,front*.576,3.42,DARK)
        p.block(e*(w*.5-.19),0,(plate+base)/2,.246,front*2,plate-base,OXIDE if not inner else DARK)
        if not inner:
            p.block(xx,0,base+.247,(w-bay)*.5-.307,.315,.481,ASH,m=STONE)
            grille(p,xx,.137,base+.478,(w-bay)*.5-.267,plate-base-1.401,.096,True)
            p.block(e*(bay*.5+.078),0,(plate+base)/2,.363,1.14,plate-base,LACQUER)
            p.block(e*(bay*.5-.213),1.05,base+1.724,.153,2.045,3.441,OXIDE)
            for j in range(4):p.block(e*(bay*.5-.296),1.06,base+.241+j*.931,.07,1.966,.071,BROWN)
        else:
            # Open transverse passage to either wing. Only the bottom fence
            # returns to the centre posts on the outside walk.
            rail(p,e*(bay*.5+.138),e*(w*.5-.45),front,base,False)
        p.block(xx,0,plate-.783,(w-bay)*.5-.413,.395,1.13,BROWN)
        p.block(0,e*front,plate-.078,w-.207,.392,.386,DARK)
        p.block(0,e*front,plate-.78,w-.468,.331,.422,TIMBER)
        p.block(0,e*(front+.118),plate-.885,w-.296,.234,.068,BRASS,bulb(WARM,.102),WOOD)
        festival_lamp(p,e*(bay*.5+.884),-front-.655,plate-1.16,.547 if inner else .517)
    for x in lines:
        for y in (-front,0,front):
            post(p,x,y,base,plate-base-.104,.247 if inner else .236,DARK)
            if y:brace(p,x,y,plate-.588,1 if y>0 else -1,1.137)
        p.block(x,0,plate-.125,.292,d-.055,.268,BROWN)
    for left,right in zip(lines,lines[1:]):
        trim(p,(left+right)/2,-front-.108,plate-.496,right-left,inner)
    for x in np.linspace(-w*.5+.576,w*.5-.576,22):
        p.block(x,0,plate+.101,.122,d-.212,.163,TIMBER)
    p.block(0,0,plate+.221,w-.237,d-1.083,.16,DARK,bulb(WARM,.032))
    p.section('金字匾联与灯笼',WOOD)
    plaque(p,title,0,-front-.411,plate-.754,bay-.226,1.339 if inner else 1.23,
           TIMBER if inner else 0x6C3C27,BLACK if inner else 0x213326)
    for s,txt in zip(SIDE,pairs):
        couplet(p,txt,s*bay*.5,-front-.27,(plate+base)*.5-.441,.39 if inner else .35,plate-base-1.944 if inner else plate-base-1.491)
    if inner:
        roof(p,0,0,plate+.46,w+1.472,d+.516,2.688,ridge=w-1.66,flare=.683,lamps=.104,dense=True)
    else:
        pitched(p,0,0,plate+.431,w+.61,d+.419,2.174,2,OXIDE)
    p.finish(m,'武侯祠 · '+('过厅' if inner else '二门'),ids,area,
        '地图轮廓定位，按调查记录复原三开间和檐饰。匾额、楹联用内置字体示意，非原书法复制。')

def rail(p,x0,x1,y,z,stone=False):
    count=max(1,round(abs(x1-x0)/(2.086 if stone else 2.732)))
    pts=np.linspace(x0,x1,count+1)
    mat=STONE if stone else WOOD
    c=0xAAA493 if stone else BROWN
    for a,b in zip(pts,pts[1:]):
        u=(a+b)*.5
        w=abs(a-b)
        p.block(u,y,z+.766,w,.138,.113,c,m=mat)
        p.block(u,y,z+.203,w,.134,.154,c,m=mat)
        for xx in np.linspace(a,b,6)[1:-1]:
            p.block(xx,y,z+.486,.079,.095,.451,STONE_C if stone else TIMBER,m=mat)
    for xx in pts:
        p.block(xx,y,z+.466,.201,.208,.932,c,m=mat)
        p.block(xx,y,z+.931,.234,.242,.096,PALE if stone else TIMBER,m=mat)
        if stone:
            p.ellipsoid(xx,y,z+1.097,.105,.105,.155,STONE_C,m=STONE,N=7,K=4)
            p.ellipsoid(xx,y-.041,z+1.231,.081,.087,.096,STONE_C,m=STONE,N=6,K=4)
            p.pipe((xx,y-.092,z+1.248),(xx,y-.151,z+1.229),.047,ASH,m=STONE,N=5)

def wing(m,oid,x,y,w,d,a=0,inner=False,side=None):
    p=Site(x,y,a)
    p.section('厢房 · 青灰砖墙、木门与柱廊',WOOD)
    base=.377
    plate=4.216 if inner else 4.032
    p.block(0,0,base-.261,w,d,.522,ASH,m=STONE)
    p.block(0,0,base-.052,w+.123,d+.116,.101,PALE,m=STONE)
    p.block(0,d/2-.184,base+1.803,w,.372,3.618,0x716E62,m=BRICK)
    p.block(0,0,plate-.118,w,d-.123,.22,DARK,m=WOOD)
    n=round(w/3.463)
    for e in SIDE:
        p.block(e*(w/2-.111),0,base+1.871,.225,d,3.743,0x726451,m=BRICK)
        p.block(0,e*(d*.5-.399),plate-.341,w,.316,.372,BROWN)
    edge=np.linspace(-w/2+.277,w/2-.277,n+1)
    for i,(a,b) in enumerate(zip(edge,edge[1:])):
        xx=(a+b)/2
        grille(p,xx,-d/2+1.657,base,b-a,3.369,.126,False)
        if i%2:glow(p,xx,-d/2-.064,plate-1.071,1.104,4.24)
    for xx in edge:
        post(p,xx,-d/2+.384,base,plate-base,.159,BROWN,True)
        p.block(xx,-d/2+.226,plate-.571,.499,.463,.179,TIMBER)
        p.block(xx,-d/2+.159,plate-.431,.812,.842,.151,BROWN)
        p.block(xx,0,plate-.078,.276,d+.077,.251,BROWN)
    if inner:
        roof(p,0,0,plate+.287,w+.749,d+1.012,2.269,ridge=w-2.614,flare=.689,lamps=.062,dense=False)
    else:
        pitched(p,0,0,plate+.32,w+.214,d+.995,1.834,0,0x726451)
    if m is None:return p
    if side:p.absorb(wing(None,None,*side,True))
    area=w*d+(side[2]*side[3] if side else 0)
    p.finish(m,'武侯祠 · '+('东' if x>0 else '西')+('厢房' if inner else '二门配房'),[oid],round(area,1),
             '依地图定位厢房与走廊。间距、开窗和屋面按照片比例推算。')
def gallery(m,e):
    from wuhou_clay import effigy
    east=e>0
    w,d=(47.994,10.148) if east else (45.936,10.074)
    x,y=(24.553,89.466) if east else (-24.138,88.466)
    p=Site(x,y,-e*pi*.5)
    title='文臣廊' if east else '武将廊'
    base=.412
    top=4.958
    p.section(title+' · 长台与后檐墙',STONE)
    p.block(0,0,base-.397,w,d,.794,0x756D65,m=BRICK)
    p.block(0,0,base-.062,w+.15,d+.164,.124,STONE_C,m=MARBLE)
    p.block(0,d*.5-.173,base+2.116,w,.345,4.246,0x77776D,m=BRICK)
    p.block(0,2.825,base+2.121,w-.461,.142,4.272,0x554534,m=WOOD)
    p.block(0,1.546,base+.344,w-.667,2.496,.687,SPINE,m=BRICK)
    p.block(0,1.546,base+.694,w-.443,2.609,.118,ASH,m=STONE)
    p.block(0,-d*.5-.343,base-.243,w-.283,.649,.244,ASH,m=STONE)
    p.section(title+' · 木柱与通檐枋',WOOD)
    for e2 in SIDE:
        p.block(e2*(w*.5-.163),1.376,base+2.256,.328,d*.686,4.51,0x6C5E50,m=BRICK)
    front=-d*.5+.706
    bays=np.linspace(-w/2+.463,w/2-.463,8)
    for yy in (front,.116,4.466):
        p.block(0,yy,top-.466,w,.349,.418,DARK)
        p.block(0,yy,top-.076,w,.273,.162,TIMBER)
    p.block(0,0,top-.057,w,d-.19,.155,BROWN,bulb(WARM,.028))
    for xx in bays:
        for yy in (front,.116):
            post(p,xx,yy,base,top-base-.166,.194,DARK,True)
            if yy==front:brace(p,xx,yy,top-.662,-1,1.016)
        p.block(xx,0,top-.263,.279,d+.72,.234,TIMBER)
    for a,b in zip(bays,bays[1:]):
        trim(p,(a+b)/2,front-.068,top-.46,b-a,False)
        glow(p,(a+b)/2,front-.483,top-1.306,1.39,5.326)
        p.luminaire((a+b)/2,-.612,3.779,4.585,.46,0)
    p.section(title+' · 双坡悬山瓦顶',CERAMIC)
    pitched(p,0,0,top+.297,w+.329,d+1.266,2.66,0,0x6B5B51)
    p.section(title+' · 十四尊彩塑示意',WOOD)
    for i,xx in enumerate(np.linspace(-w/2+2.594,w/2-2.594,14)):
        # Rolled back panels, wood border and the plinth tablets in front.
        p.block(xx,2.687,2.644,2.59,.163,2.999,0x704633,bulb(WARM,.047))
        quad(p,xx,2.589,2.683,2.371,2.715,0x816548,bulb(WARM,.054))
        for r in (.819,.975):
            p.strip([(xx+r*cos(t),2.55,2.624+r*sin(t)) for t in np.linspace(0,2*pi,19)],.041,.043,BRASS,m=WOOD)
        effigy(p,xx,1.789,base+.757,i,'civil' if east else 'military',1.031)
        p.block(xx,.346,base+.881,.512,.196,.275,0x544B43,m=STONE)
        p.block(xx,.394,base+1.286,.409,.107,.758,0x4D4843,m=STONE)
        for k in range(-3,4):quad(p,xx+.044*k,.324,base+1.285,.012,.564,ASH,mat=STONE)
    rail(p,-w*.5+.466,w*.5-.466,-.473,base)
    p.finish(m,'武侯祠 · '+title,['w1203841546' if east else 'w1203841547'],round(w*d,1),
             '廊庑依图源轮廓定位，依馆方记述布置廊内十四尊彩塑。衣冠、色彩和碑石为概括示意，不复原具体人物相貌。')
def burner(p,x,y,z,scale=1):
    p.section('殿前石台与铜鼎',METAL)
    s=scale
    iron=0x48473E
    lip=0x79715A
    p.block(x,y,z+.077*s,1.904*s,1.657*s,.154*s,ASH,m=STONE)
    p.block(x,y,z+.194*s,1.67*s,1.462*s,.101*s,STONE_C,m=STONE)
    def pt(u,v,w):return (x+u*s,y+v*s,z+w*s)
    def profile(pairs,col):
        p.revolve(x,y,[(z+h*s,r*s)for h,r in pairs],col,bulb(WARM,.047),METAL,N=20)
    for a in (pi/2,pi*7/6,pi*11/6):
        u,v=cos(a),sin(a)
        p.pipe(pt(.566*u,.566*v,.275),pt(.405*u,.405*v,.842),s*.09,iron,m=METAL,N=8,r2=s*.153)
        p.ellipsoid(*pt(.57*u,.57*v,.317),s*.118,s*.122,s*.072,lip,m=METAL,N=8,K=4)
        p.ellipsoid(*pt(.444*u,.444*v,.705),s*.154,s*.164,s*.187,lip,m=METAL,N=8,K=5)
    profile([(.641,.238),(.789,.502),(.929,.667),(1.009,.683),(1.113,.638),(1.23,.727)],iron)
    for h,r in ((.929,.678),(1.066,.687),(1.211,.751)):
        profile([(h-.028,r),(h+.028,r)],lip)
    p.revolve(x,y,[(z+1.228*s,.636*s),(z+1.249*s,.653*s)],0x6F6453,m=STONE,N=20)
    for e in SIDE:
        p.line([pt(e*u,0,h) for u,h in [(.569,.884),(.839,1.014),(.988,1.389),(.934,1.606),
                                              (.772,1.619),(.661,1.5),(.732,1.358)]],.076*s,iron,m=METAL,N=8)
        p.ellipsoid(*pt(e*.724,-.016,1.442),.152*s,.112*s,.085*s,lip,m=METAL,N=9,K=5)
        for j in range(3):
            p.pipe(pt(e*(.852+.044*j),0,1.483),pt(e*(.965+.033*j),.01,1.741+j*.025),
                   .055*s,lip,m=METAL,N=5,r2=.015*s)
    for a in np.linspace(.148,2*pi+.148,9,endpoint=False):
        c,b=cos(a),sin(a)
        p.ellipsoid(*pt(.644*c,.644*b,1.033),.083*s,.083*s,.075*s,lip,m=METAL,N=6,K=4)

def spider_window(p,x,y,z,w,h):
    """Wood lattice centred on a spiderweb rosette above each door panel."""
    grille(p,x,y,z,w,h,.084,False)
    cols=max(2,round(w/.997))
    for j in range(cols):
        u=x-w/2+(j+.5)*w/cols
        r=.436*w/cols
        mid=z+h*.68
        for dz in (-.52,.49):
            for i in range(3):
                X=u+(i-1)*r*.67
                quad(p,X,y-.109,mid+dz,.029,.649,WOOD_TINT)
        for radius in (.386,.732,1):
            pts=[(u+cos(t)*r*radius,y-.136,mid+sin(t)*r*radius)for t in np.linspace(pi/8,pi*2+pi/8,9)]
            for a,b in zip(pts,pts[1:]):
                aw=r*.026
                dx=b[0]-a[0];dz=b[2]-a[2]
                u,v=-dz*aw/hypot(dx,dz),dx*aw/hypot(dx,dz)
                p.q((a[0]-u,a[1],a[2]-v),(a[0]+u,a[1],a[2]+v),
                    (b[0]+u,b[1],b[2]+v),(b[0]-u,b[1],b[2]-v),WOOD_TINT,m=WOOD)
        for t in np.linspace(pi/8,pi*2+pi/8,8,endpoint=False):
            co,si=cos(t),sin(t)
            p.q((u+si*.012,y-.14,mid-co*.012),(u-si*.012,y-.14,mid+co*.012),
                (u+co*r-si*.012,y-.14,mid+si*r+co*.012),(u+co*r+si*.012,y-.14,mid+si*r-co*.012),
                TIMBER,bulb(WARM,.03),WOOD)

WOOD_TINT=0x835138

def altar(p,x,y,z,style,depth=1):
    from wuhou_clay import effigy
    main=style in ('fan','ruler')
    p.section('供案、船形龛架与贴金塑像示意',WOOD)
    w=5.06 if main else 4.006
    p.block(x,y+.284,z+.394,w,2.625,.789,0x584235)
    p.block(x,y+.275,z+.801,w+.147,2.716,.108,BRASS,bulb(WARM,.127),COPPER)
    p.block(x,y+1.114,z+2.296,w,.188,4.591,0x592722,bulb(WARM,.092))
    for r in (1.06,1.226,1.439):
        p.strip([(x+cos(t)*r,y+1.008,z+2.607+sin(t)*r)for t in np.linspace(0,2*pi,29)],.035,.035,BRASS,bulb(WARM,.179),COPPER)
    for e in SIDE:
        X=x+e*w*.464
        p.pipe((X,y-.997,z+.803),(X,y-.997,z+4.198),.106,LACQUER,bulb(WARM,.061),WOOD,N=9)
        for h in (1.02,3.897):p.pipe((X,y-.997,z+h),(X,y-.997,z+h+.134),.126,BRASS,bulb(WARM,.159),COPPER,N=9)
        glow(p,x+e*w*.346,y-1.114,z+3.457,.982,0)
    p.block(x,y-.119,z+4.287,w+.316,2.659,.31,BROWN,bulb(WARM,.097))
    trim(p,x,y-1.356,z+4.252,w+.32,True)
    scale=1.693 if style=='ruler' else 1.264 if main else 1.202
    effigy(p,x,y,z+.862,2 if style=='military' else 0,style,scale,True)
    if main:
        for i,e in enumerate(SIDE):
            effigy(p,x+e*1.535,y+.225,z+.856,i,'civil' if style=='fan' else 'military',1.061,True)
    p.block(x,y-1.372,z+1.106,w-.704,.784,.169,0x733B28,bulb(WARM,.091))
    for e in SIDE:
        p.block(x+e*(w*.5-.6),y-1.367,z+.512,.238,.292,1.042,LACQUER)
        a=x+e*(w*.5-.827)
        p.revolve(a,y-1.319,[(z+1.186,.109),(z+1.286,.119),(z+1.413,.18),(z+1.554,.055),(z+1.607,.104)],
                  BRASS,bulb(WARM,.198),COPPER,N=9)
        p.pipe((a,y-1.319,z+1.602),(a,y-1.319,z+1.882),.041,RED,bulb(WARM,.221),WOOD,N=6)
        p.ellipsoid(a,y-1.319,z+1.907,.024,.024,.059,GOLD,bulb(WARM,2.574),LED,N=6,K=4)
    p.luminaire(x,y-2.051,z+3.257,5.418,.811,0)

def hall(m,zhuge=False):
    from wuhou_roof import hip_gable,rafters
    if zhuge:
        p=Site(-.339,169.819)
        front=-4.73
        w,d=30.0,11.0
        base=.87
        plate=6.288
        ext=-7.584
        roof_w,roof_d,rise=33.271,15.442,4.366
        label='名垂宇宙'
        lines=[-14.531,-11.868,-8.273,-2.762,2.762,8.273,11.868,14.531]
        pairs=('不審勢則寬嚴皆誤後來治蜀要深思','能攻心則反側自消從古知兵非好戰')
    else:
        p=Site(.216,114.926)
        front=-7.006
        w,d=29.632,18.477
        base=1.041
        plate=6.878
        ext=-10.734
        roof_w,roof_d,rise=33.693,20.346,5.225
        label='業紹高光'
        lines=[-18.746,-14.162,-8.614,-2.79,2.79,8.614,14.162,18.746]
        pairs=('巴蜀繫漢朝終始遺民猶在霸圖餘古柏祠堂','使君為天下英雄正統攸歸王氣鍾樓桑車蓋')
    p.section('石砌月台、踏步与栏杆',STONE)
    p.block(0,0,base-.721,w,d,1.442,0x746E65,m=BRICK)
    p.block(0,0,base-.064,w+.159,d+.177,.127,STONE_C,m=MARBLE)
    p.block(0,(ext-d*.5)/2,base-.586,13.377,-d*.5-ext+.17,1.171,ASH,m=BRICK)
    p.block(0,(ext-d*.5)/2,base-.067,13.519,-d*.5-ext+.223,.134,PALE,m=STONE)
    step(p,0,ext-.087,.15,base,11.337,-1,5 if not zhuge else 4,.409)
    if not zhuge:step(p,0,d*.5+.083,.166,base,14.094,1,5,.41)
    for e in SIDE:
        rail(p,e*6.951,e*(w*.5-.344),-d*.5+.18,base,True)
        if not zhuge:
            ax=e*17.019
            p.block(ax,-2.384,base-.611,4.895,11.64,1.216,0x756A5B,m=BRICK)
            p.block(ax,-2.384,base-.091,4.897,11.765,.153,STONE_C,m=MARBLE)
            step(p,ax,-8.246,.142,base,3.705,-1,5,.386)
            p.block(ax,-2.31,plate-.98,4.55,11.376,.238,TIMBER,m=WOOD)
            roof(p,e*15.709,-2.281,plate-.497,10.083,13.49,2.032,ridge=6.628,flare=.743,lamps=.079,dense=False)
    burner(p,0,ext+1.087,base,1.083 if zhuge else 1.157)
    p.section('面阔柱网与雕花撑弓',WOOD)
    postcol=0x6B3425 if zhuge else STONEPOST
    rows=[(front,lines)]
    if zhuge:
        rows+=[(-1.775,[lines[i] for i in (0,2,3,4,5,7)]),(4.967,[lines[i] for i in (0,2,3,4,5,7)])]
    else:
        # Eight columns per rank. The rear rank tightens to follow the
        # setback of the mapped rear wall. The aisles at x=±5.7 stay open.
        rows+=[(-3.492,lines),(2.435,lines),(8.759,[-14.231,-11.458,-8.539,-2.798,2.798,8.539,11.458,14.231])]
    for y,posts in rows:
        for x in posts:
            h=plate-base-.042-(.81 if abs(x)>15 else 0)
            post(p,x,y,base,h,.244,postcol)
            if y==front:
                if zhuge:brace(p,x,y,plate-.644,-1,1.38)
                else:colored_brace(p,x,y,h+base-.544)
        p.block(0,y,plate-.18,w,.339,.33,BROWN)
        if not zhuge:
            for sign in SIDE:
                if y<6:p.block(sign*16.988,y,plate-1.043,5.163,.321,.351,DARK)
    for a,b in zip(lines,lines[1:]):
        trim(p,(a+b)/2,front-.15,plate-.602-(.81 if abs(a+b)>30 else 0),b-a,not zhuge)
    for x in lines:
        if abs(x)>15:continue
        p.block(x,0,plate-.075,.314,d+.195,.37,BROWN)
        p.block(x,0,plate+.07,.366,d+.365,.127,TIMBER,bulb(WARM,.054))
    p.section('隔扇与后墙',WOOD)
    for e in SIDE:
        px=w*.5-.197
        if not zhuge:
            p.block(e*19.176,-1.915,base+2.533,.262,10.587,5.087,0x66584E,m=BRICK)
            p.block(e*16.86,3.046,base+2.506,4.902,.28,5.035,0x735C46,m=BRICK)
            p.block(e*px,5.909,base+2.965,.332,6.719,5.951,0x695B4D,m=BRICK)
            grille(p,e*11.167,8.961,base,7.047,4.682,.081)
            p.block(e*11.166,8.982,plate-.49,7.184,.274,1.117,DARK)
            grille(p,e*(lines[4]+lines[5])*.5,-3.515,base,0.694,4.284,.134)
            grille(p,e*11.624,-3.515,base,5.651,4.518,.062)
            grille(p,e*16.697,-3.515,base,2.179,4.257,.075)
            altar(p,e*11.272,.214,base,'military')
        else:
            p.block(e*px,.236,base+2.667,.361,10.624,5.341,BROWN)
            for x in (5.428,11.48):
                spider_window(p,e*x,-1.827,base,5.311 if x<8 else 6.112,4.15)
                trim(p,e*x,-1.82,base+4.32,5.432 if x<8 else 6.287,False)
    if zhuge:
        grille(p,0,5.074,base,w-.507,5.31,.074,False)
    else:
        p.block(0,8.917,base+2.92,6.243,.328,5.882,0x6E4634)
        p.block(0,8.908,plate-.443,w-.442,.381,.955,BROWN)
    altar(p,0,2.017 if zhuge else 2.647,base,'fan' if zhuge else 'ruler')
    p.section('金匾与楹联',WOOD)
    plaque(p,label,0,front-.495,plate-1.134,5.097,1.486,0x90552F,BLACK)
    for e,txt in zip(SIDE,pairs):
        couplet(p,txt,e*lines[4],front-.284,base+2.22,.452,3.604)
        glow(p,e*4.463,front-.79,plate-1.473,1.768,5.997)
        for x in (e*1.09,e*1.689):
            pot(p,x,ext+1.434,base,.706)
        if not zhuge:
            glow(p,e*11.662,front-.456,plate-1.737,1.49,5.568)
    hip_gable(p,0,0,plate+.423,roof_w,roof_d,rise,1.348 if zhuge else 1.207,zhuge)
    rafters(p,0,0,plate+.423,roof_w-7.168,roof_d,rise)
    p.finish(m,'武侯祠 · '+('诸葛亮殿' if zhuge else '刘备殿'),['w653532215' if zhuge else 'w653532200'],
             576 if zhuge else 787,
             ('中心按地图定位，面阔 30 米、进深 11 米，单檐歇山、八檐柱及蛛网格门按馆方记载。' if zhuge else
              '地图品字形轮廓，按馆方记载七间、三十二石柱，前宽后窄。')+'檐高、彩塑、纹饰、陈设和照明按照片及比例示意。',
             extra=(FACADE,) if zhuge else ('https://k.sina.com.cn/article_1191867367_p470a73e702700c4zs.html',))
