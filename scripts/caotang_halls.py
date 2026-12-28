"""Courtyard sequence, including open halls, rear shrine and side galleries."""
from caotang_roof import *
from caotang_figures import display

def platform(p,f,z,side=False):
    w,d=f.w,f.d
    f.floor(p,0,0,z-.071,w-.552,d-.352,1.893,0x736E60,BRICK)
    f.floor(p,0,0,z,w-.392,d-.221,.117,0xA59A86,PAVE)
    for s in SIDES:
        f.floor(p,0,s*(d*.5-.221),z+.004,w-.336,.196,.163,ROCK)
        f.floor(p,s*(w*.5-.231),0,z+.005,.198,d-.239,.16,ROCK)

def gables(p,f,z,h,inset=.74,trim=CHALK,low=True):
    for side in SIDES:
        x=side*(f.w*.5-inset)
        depth=f.d-1.122
        f.plate(p,x,0,z+h*.5,.277,depth,h,trim,m=STONE)
        f.plate(p,x,0,z+.373,.302,depth+.08,.756,0x858273,m=BRICK)
        f.plate(p,x,0,z+.773,.318,depth+.094,.082,BASEMENT,m=STONE)
        f.plate(p,x,0,z+h-.185,.351,depth+.11,.196,WALNUT)
        if low:
            for s in SIDES:
                f.plate(p,x+side*.154,s*depth*.27,z+h*.536,.041,.918,1.079,WOODEN)
                for k in range(-3,4):
                    f.plate(p,x+side*.19,s*depth*.27+.11*k,z+h*.536,.021,.034,.979,TEAK)

def doors(p,f,y,z,surface):
    """Timbered entrance doors folded back along the inside walls."""
    for s in SIDES:
        x=2.252*s
        f.plate(p,x,y+.834,z+1.464,.141,1.736,2.907,surface)
        for h0 in (.267,.871,2.163,2.723):
            f.plate(p,x-s*.087,y+.834,z+h0,.052,1.739,.088,WALNUT)
        for i in range(7):
            f.plate(p,x-s*.087,y+.093+.24*i,z+1.466,.016,.015,2.885,0x462C23)
        f.plate(p,x-s*.088,y+1.48,z+1.368,.045,.176,.233,0xA98148,m=COPPER)
        p.ellipsoid(*f(x-s*.127,y+1.48,z+1.368),.066,.066,.066,0xAA7641,m=COPPER,N=7,K=4)
        f.floor(p,x+s*.307,y-.178,z+.497,.459,.685,.51,0x878577)
        f.floor(p,x+s*.307,y-.2,z+.619,.491,.579,.134,0x989584)

def portals(p):
    p.section('西门 · 照壁与正门',BRICK)
    f=frame(SHADOW);z=LEVELS[SHADOW]
    f.floor(p,0,0,z+.097,f.w,f.d,1.871,BASEMENT)
    f.plate(p,0,0,z+1.826,f.w-.381,.802,3.632,0x717774,m=EARTH_BRICK)
    f.plate(p,0,0,z+.186,f.w-.172,1.091,.326,ROCK,m=STONE)
    for s in SIDES:
        f.plate(p,0,s*.412,z+1.841,f.w-1.31,.079,2.39,0x797E77,m=EARTH_BRICK)
        for h in (.489,.635,3.04,3.233,3.421):
            f.plate(p,0,s*.459,z+h,f.w-.821,.129,.102,0x4E524D,m=STONE)
        for x in SIDES:
            f.plate(p,x*(f.w*.5-.626),s*.459,z+1.83,.151,.113,2.422,BASEMENT,m=BRICK)
        f.plate(p,s*(f.w*.5-.418),0,z+1.868,.461,1.089,3.58,0x5D625E,m=BRICK)
    coursed(p,f,z+3.529,f.w+.197,f.d-.104,.529,.091,.61,0)
    f=frame(FRONT);z=LEVELS[FRONT];h=4.127
    platform(p,f,z)
    p.section('草堂正门 · 门枋与开扇',WOOD)
    gables(p,f,z,h,.84,CHALK,False)
    for k in SIDES:
        f.plate(p,k*3.819,-.644,z+h*.5,2.842,.326,h,CHALK,m=0)
        f.plate(p,k*3.82,-.644,z+.551,2.862,.382,1.106,0x74736A,m=BRICK)
        f.plate(p,k*3.824,-.887,z+1.139,2.877,.172,.184,0x673025)
        f.plate(p,k*3.814,-.851,z+.593,1.947,.038,.498,0x4D5049,m=0)
        f.plate(p,k*3.814,-.874,z+.593,1.813,.026,.368,PLASTER,m=0)
        f.plate(p,k*2.435,-.739,z+1.809,.897,.334,3.58,0x4E2723)
        f.plate(p,k*2.05,-.963,z+1.803,.192,.216,3.594,0x772F21)
    # A low, walkable timber threshold and the lime band behind the sign.
    f.floor(p,0,-.792,z+.119,4.148,.304,.118,0x5B342B,WOOD)
    f.plate(p,0,-.765,z+3.704,10.192,.349,.788,0x4A2B25)
    f.plate(p,0,-.961,z+3.701,9.988,.059,.626,IVORY,m=0)
    f.plate(p,0,-2.471,z+3.672,5.212,.182,.796,0x462624)
    f.plate(p,0,-2.592,z+3.679,4.998,.091,.642,PLASTER,m=0)
    doors(p,f,-.591,z,0x744431)
    for s in SIDES:
        v=2.46*s
        for x in (-4.94,-2.464,2.464,4.94):
            post(p,f,x,v,z,h-.184,.202,0x6D302A)
            bracket(p,f,x,v,z+h-.43,s,1.026,WALNUT)
        for dz,d,c in ((-.339,.279,WOODEN),(-.12,.141,WALNUT),(.081,.265,0x4D362A)):
            f.plate(p,0,v,z+h+dz,10.772,.303,d,c)
        f.beam(p,(-5.22,v,z+3.561),(5.22,v,z+3.561),.171,.128,WALNUT)
    for x in (-4.94,-2.464,2.464,4.94):
        f.plate(p,x,0,z+h-.187,.241,5.914,.276,WALNUT)
    plaque(p,f,-2.809,z+3.662,2.77,1.137,'堂草',0x682E25,0xE8CB92)
    for s,title in ((1,'萬里橋西宅'),(-1,'百花潭北莊')):
        f.plate(p,2.464*s,-2.668,z+1.986,.443,.061,2.751,0x712921)
        f.plaque(p,title,2.464*s,-2.701,z+1.986,.319,2.298,0xF4D99F,True,.121)
        for j in (-1,1):
            u=s*4.932
            for r in range(3):
                x=u+j*(.249+r*.214)
                rail=z+3.196+r*.204
                f.plate(p,x,-2.519,rail,.306,.073,.043,0x863C28)
                f.plate(p,x-.157*j,-2.514,rail+.138,.041,.077,.291,0x863C28)
                f.plate(p,x+.157*j,-2.514,rail+.138,.041,.077,.291,0x863C28)
                f.plate(p,x,-2.512,rail+.272,.306,.073,.033,0x863C28)
        lantern(p,f,s*3.79,-2.865,z+3.811,.317,.292)
        p.luminaire(*f(s*3.79,-2.862,z+3.22),5.1,.394)
    coursed(p,f,z+h,f.w+.012,f.d+.038,1.86,.33,.634,2)
    # Low screen walls leading into the bamboo beds, with patterned vents.
    for s in SIDES:
        g=f.offset(s*8.105,-.611,w=5.613,d=1.064)
        g.plate(p,0,0,z+1.049,g.w,.313,2.811,PLASTER,m=STONE)
        g.plate(p,0,0,z-.096,g.w+.017,.409,1.151,BASEMENT,m=BRICK)
        g.plate(p,0,0,z+2.367,g.w+.037,.482,.163,0x646459,m=BRICK)
        coursed(p,g,z+2.528,g.w+.056,.907,.21,.044,0.,0)

def corridor(p,frame0,low,h):
    """Covered walkway with a stone foot, inner posts and open gable ends."""
    f=frame0
    f.floor(p,0,0,low,f.w,f.d,.632,0x908D7D,PAVE)
    count=max(2,round(f.w/4.224))
    for s in SIDES:
        v=(f.d*.5-.381)*s
        f.plate(p,0,v,low+h-.138,f.w,.168,.186,WOODEN)
        f.plate(p,0,v,low+h-.346,f.w,.103,.082,0x875038)
        for i in range(count+1):
            u=(i/count-.5)*(f.w-.694)
            post(p,f,u,v,low,h-.168,.115,0x682F26)
            f.plate(p,u,v,low+h-.263,.446,.463,.12,WINE)
            if s==1:f.plate(p,u,0,low+h-.134,.151,f.d-.32,.191,WOODEN)
            if i>0:
                f.beam(p,(u-.043,v,low+h-.727),(u-.511,v,low+h-.263),.077,.083,CHEST)
            if i<count:
                f.beam(p,(u+.043,v,low+h-.727),(u+.511,v,low+h-.263),.077,.083,CHEST)
        if s==1 and f.w>18.:
            for i in (1,3,5):
                if i>=count:continue
                u=((i+.5)/count-.5)*(f.w-.694)
                lantern(p,f,u,0,low+h-.087,.159,.279)
                p.luminaire(*f(u,0,low+h-.654),4.55,.24)
    coursed(p,f,low+h,f.w+.089,f.d+.164,.764,.08,.44,0)

def cloister(p):
    p.section('双侧回廊 · 顺应原转角的柱列与回廊顶',WOOD)
    z=LEVELS[SHI]
    for a,b,d in [((-15.642,-32.29),(-16.19,-.95),3.714),
                  ((16.49,-30.53),(15.63,-.84),3.734),
                  ((-16.77,-32.77),(-7.112,-32.49),3.21),
                  ((8.03,-31.16),(17.48,-30.09),2.878),
                  ((-20.86,-1.16),(-8.51,-.72),3.273),
                  ((7.97,-.894),(20.67,-.708),3.319)]:
        f=segment(a,b);f.d=d
        corridor(p,f,z-.016,3.637)

def hall(p,key):
    f=frame(key);z=LEVELS[key];w=f.w;d=f.d
    txt=BUILDINGS[key][0]
    sanctuary=key==GONG
    h,rise={DAXIE:(4.862,2.29),SHI:(5.139,2.627),GONG:(4.706,2.416)}[key]
    p.section(txt+' · 木架、格扇与石座',WOOD)
    platform(p,f,z)
    xs=(-w*.5+.91,-w*.277,-w*.104,w*.104,w*.277,w*.5-.91)
    span=d*.5-.928
    for s in SIDES:
        v=s*span
        for u in xs:
            post(p,f,u,v,z,h-.251,.177,WINE)
            bracket(p,f,u,v,z+h-.502,s,1.1,WINE)
            if s==-1:
                f.plate(p,u,0,z+h-.164,.224,d-.936,.239,WALNUT)
                f.plate(p,u,0,z+h+.391,.169,d-.407,.163,CHEST)
                for j in SIDES:
                    f.beam(p,(u,j*.09,z+h+rise-.22),(u,j*span,z+h-.043),.151,.133,WOODEN)
        for i,(a,b) in enumerate(pairs(xs)):
            x=(a+b)*.5
            for h0,hh,cc in [(.265,.329,0x733E2B),(.527,.199,WALNUT),(.724,.07,CHEST)]:
                f.plate(p,x,v,z+h-h0,b-a,.234,hh,cc)
            if i==2:
                for j in SIDES:
                    lantern(p,f,j*1.25,v+s*.096,z+h-.618,.205,.309)
                continue
            # Fixed side bays leave the central aisle and inner bays open.
            if i in (0,4) or sanctuary and s==1:
                for j in range(4):
                    sill(p,f,x+((j+.5)/4-.5)*(b-a),v-s*.091,z+.094,
                         (b-a)*.25-.007,h-.87,detail=True)
            else:
                for j in range(10):
                    f.plate(p,a+(j+.5)*(b-a)/10,v,z+h-.876,.054,.074,.246,CHEST)
                f.plate(p,x,v,z+h-1.,b-a,.113,.084,CHEST)
        if sanctuary and s==1:
            f.plate(p,0,v+.161,z+2.229,w-1.716,.225,4.591,0x92382A,m=STONE)
            f.plate(p,0,v+.03,z+2.654,7.849,.15,2.977,0x723224)
            for u in np.linspace(-3.76,3.76,20):
                f.plate(p,u,v-.051,z+2.648,.037,.019,2.967,0xA06331)
        for sign in SIDES:
            x=sign*(w*.5-.859)
            f.plate(p,x,v*.735,z+h*.485,.131,span*.541,h-.214,PLASTER,m=STONE)
            f.plate(p,x,v*.733,z+.38,.198,span*.581,.741,BASEMENT,m=BRICK)
    for u in (-w*.5+.834,w*.5-.834):
        f.plate(p,u,0,z+h-.712,.147,d-2.02,.454,WOODEN)
        if sanctuary:f.plate(p,u,0,z+1.981,.202,d-1.733,3.991,PLASTER,m=STONE)
    plaque(p,f,-span-.281,z+h-.779,3.241 if key!=DAXIE else 2.751,1.158,txt)
    # Pair the crossing lights with their visible lanterns.
    for s in SIDES:
        p.luminaire(*f(s*1.25,-span,z+h-1.142),5.1,.481)
        p.luminaire(*f(s*1.25,span,z+h-1.142),5.1,.379)
        u=xs[1]*s
        f.plate(p,u,-span-.178,z+h*.443,.295,.071,3.145,INK)
    if key==SHI:
        for s,text in ((1,'好雨知时节'),(-1,'当春乃发生')):
            f.plaque(p,text,abs(xs[1])*s,-span-.219,z+h*.441,.215,2.51,IVORY,True,.097)
    elif key==DAXIE:
        for s,text in ((1,'迟日江山丽'),(-1,'春风花草香')):
            f.plaque(p,text,abs(xs[1])*s,-span-.219,z+h*.445,.215,2.517,IVORY,True,.097)
    elif sanctuary:
        for s,text in ((1,'江碧鸟逾白'),(-1,'山青花欲燃')):
            f.plaque(p,text,abs(xs[1])*s,-span-.219,z+h*.441,.215,2.52,IVORY,True,.097)
    p.section(txt+' · 筒瓦与挑檐',CERAMIC)
    coursed(p,f,z+h,w+.072,d+.041,rise,.492,min(d*.253,2.179),2)
    display(p,f,z,{SHI:'poetry',DAXIE:'study',GONG:'sanctuary'}[key])

def lattice_wall(p,a,b,base,top):
    f=segment(a,b);w=f.w
    n=max(1,round(w/2.52))
    f.plate(p,0,0,(top+base)*.5,w,.315,top-base,0x848479,m=EARTH_BRICK)
    f.floor(p,0,0,top+.033,w+.062,.457,.106,BASEMENT)
    f.floor(p,0,0,base+.609,w+.121,.412,.621,0x686B66,BRICK)
    coursed(p,f,top+.047,w+.11,.801,.186,.041,.0,0)
    for i in range(n):
        x=((i+.5)/n-.5)*w
        f.plate(p,x,-.162,top-.749,w/n*.707,.041,.739,0x333A30,m=BRICK)
        for h in SIDES:
            f.plate(p,x,-.205,top-.751+h*.413,w/n*.781,.093,.088,0x929283,m=STONE)
        for j in range(8):
            u=x+(j-3.5)*w/n*.086
            for s in SIDES:
                f.beam(p,(u,-.219,top-.783),(u+s*w/n*.043,-.219,top-.437),.057,.061,BASEMENT,m=STONE)
                f.beam(p,(u,-.219,top-.783),(u+s*w/n*.043,-.219,top-1.089),.057,.061,BASEMENT,m=STONE)

def brushwood(p):
    p.section('柴门和七通碑刻 · 花墙连接两侧配殿',BRICK)
    f=frame(CHAI);z=LEVELS[CHAI];a=f.w*.5;d=f.d*.5
    platform(p,f,z)
    for s in SIDES:
        f.plate(p,s*(a+1.612)*.5,0,z+1.649,a-1.611,.314,3.293,0xD3D1BE,m=STONE)
        f.plate(p,s*(a+1.612)*.5,0,z+.326,a-1.611,.408,.689,BASEMENT,m=BRICK)
        for i in range(4 if s<0 else 3):
            u=s*(2.038+(i+.5)*2.362/(4 if s<0 else 3))
            f.plate(p,u,-.171,z+1.588,.492,.074,1.722,0x58605D,m=STONE)
            for j in range(4):
                f.plate(p,u+j*.083-.139,-.218,z+1.59,.018,.021,1.191+.071*j,0x93948C,m=STONE)
        for j in SIDES:
            post(p,f,s*1.689,j*1.03,z,3.22,.166,WALNUT)
            post(p,f,s*4.233,j*1.03,z,3.22,.152,WOODEN)
    for s in SIDES:
        f.plate(p,0,s*1.021,z+3.082,8.754,.268,.221,CHEST)
        f.plate(p,0,s*1.021,z+3.359,8.874,.247,.238,WALNUT)
    plaque(p,f,-1.316,z+2.956,2.068,.847,'柴门',0x433226,0xF4DEB1)
    coursed(p,f,z+3.423,f.w+.038,f.d+.013,1.198,.282,.584,2)
    lattice_wall(p,(-16.884,27.459),f.xy(-a+.131,0),z-1.35,z+2.106)
    lattice_wall(p,f.xy(a-.083,0),(20.121,31.497),z-1.349,z+2.106)

def main_sequence(g):
    p=PlaceSite()
    portals(p)
    p.done(g,'正门与青砖照壁',[SHADOW,FRONT],[museum(46),MAP],
           '照壁与山门位置采用地图，门联据馆方文字，匾额以项目字体重新排印')
    p=PlaceSite()
    hall(p,DAXIE)
    hall(p,SHI)
    cloister(p)
    p.done(g,'大廨 · 诗史堂与两翼回廊',[DAXIE,SHI,486570095,486570449],
           [museum(49),museum(50),ASSEMBLY],
           '中轴与回廊按地图拟合，木构、灯具和静态人物为原创示意，楹联选杜诗')
    p=PlaceSite()
    brushwood(p)
    hall(p,GONG)
    p.done(g,'柴门 · 工部祠',[CHAI,GONG],[museum(51),museum(52),ASSEMBLY],
           '柴门侧墙布置七碑，祠内三席彩塑为原创静态示意')
