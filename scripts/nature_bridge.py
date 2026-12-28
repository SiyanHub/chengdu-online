"""The glazed suspended passage, entrance portico and doors."""
from nature_hall import *
from nature_welcome import pots
from nature_foyer import threshold_screen
from signs import lettering

# Oblique hall frame u,v. Controls follow the OSM outer edge and its bend.
# +10 and +19 are the second and third floor levels on the published section.
TRACE=((12.84,70.1,79.98,10.),(3.68,66.12,78.91,10.),(-2.37,66.12,77.98,10.),
       (-51.29,60.5,71.72,17.52),(-61.47,56.77,67.41,19.),(-67.51,58.66,65.16,19.))
RISE=8.73

def edge(a,o=0,d=0,z=0):
    x,lo,hi,h0=a
    return h(x,(hi if o else lo)+d,h0+z)

def skywalk(g):
    p=Site()
    rng=random.Random(19074)
    p.section('恐龙盒子 · 外倾幕墙与栈道',CURTAIN)
    for j,(a,b) in enumerate(zip(TRACE,TRACE[1:])):
        s,e=edge(a,1),edge(b,1)
        length=dist(s,e)
        count=max(3,round(length/1.59))
        heads=[pt(a,b,i/count) for i in range(count+1)]
        p.glass(s,e,edge(b,1,.73,RISE),edge(a,1,.73,RISE),pitch=length/count,
                shade=0x597680,light=.036,thick=.137,fins=True,frame=MULL,
                rows=(.389,.836),mat=CURTAIN)
        p.beam(edge(a,1,.73,RISE-.158),edge(b,1,.73,RISE-.158),.286,.417,DARK,m=METAL)
        p.beam(edge(a,1,.781,RISE-.45),edge(b,1,.781,RISE-.45),.199,.076,STEEL,m=METAL)
        p.beam(edge(a,1),edge(b,1),.213,.261,DARK,m=METAL)
        p.beam(edge(a,1,.113,.095),edge(b,1,.113,.095),.072,.091,WHITE,bulb(HONEY,1.11),LED)
        # Perimeter floor and soffit; walkable incline from +10 to +19.
        p.q(edge(a),edge(a,1),edge(b,1),edge(b),0xAFAFA6,m=MARBLE)
        p.q(edge(a,0,0,-.786),edge(b,0,0,-.786),edge(b,1,0,-.786),edge(a,1,0,-.786),STEEL,m=METAL)
        p.q(edge(a,1),edge(a,1,0,-.786),edge(b,1,0,-.786),edge(b,1),MULL,m=METAL)
        p.q(edge(a,0,0,-.786),edge(a),edge(b),edge(b,0,0,-.786),DARK,m=METAL)
        if j!=1:
            p.glass(edge(b),edge(a),edge(a,0,0,RISE),edge(b,0,0,RISE),
                    light=.07,shade=0x647D80,rows=(.389,.837),thick=.121)
        else:
            p.glass(edge(b,0,0,4.19),edge(a,0,0,4.19),edge(a,0,0,RISE),edge(b,0,0,RISE),
                    light=.055,shade=0x617079)
        # Recessed low planter and handrail.
        for d,z,w,t,c in [(-.71,.233,.089,.347,STEEL),(-.34,.208,.686,.329,0x465545),(-.864,.643,.057,.066,RIM)]:
            p.beam(edge(a,1,d,z),edge(b,1,d,z),w,t,c,m=METAL)
        for k in range(max(1,round(length*2.98))):
            q=pt(a,b,(k+.46)/max(1,round(length*2.98)))
            x,y,z=edge(q,1,-.357,.396)
            p.ellipsoid(x,y,z,.381,.29,rng.uniform(.14,.289),rng.choice([0x527245,0x576B37,0x718044,0x626C39]),m=LEAF,N=5,K=3)
        # Tubular tension rods, diagonal bracing, glare baffles and an
        # inclined glass soffit between the two longitudinal chords.
        for i,r in enumerate(heads):
            z=RISE-.57
            k=edge(r,1,-.041,.031)
            m=edge(r,1,.656,z)
            t=edge(r,0,.021,z)
            p.beam(k,edge(r,1,-.778,.634),.065,.071,PEARL,m=METAL)
            p.beam(k,m,.083,.08,RIM,m=METAL)
            if i%3==0 or i==count:
                p.beam(t,m,.21,.413,WALL,m=METAL)
                p.beam(k,m,.19,.242,WALL,m=METAL)
                if i<count:
                    n=heads[min(i+3,count)]
                    p.beam(t,edge(n,1,.62,z),.192,.227,WALL,m=METAL)
                    p.pipe(m,edge(n,1,.021,.249),.047,PEARL,m=METAL,N=6,caps=False)
            if i<count:
                n=heads[i+1]
                p.q(edge(r,0,0,RISE),edge(r,1,.705,RISE),edge(n,1,.705,RISE),edge(n,0,0,RISE),
                    0xA8B0B3,bulb(ICE,.155),GLASS)
                for j in range(5):
                    a0=pt(r,n,j/5)
                    p.beam(edge(a0,0,0,RISE-.12),edge(a0,1,.735,RISE-.12),.089,.14,PEARL,m=METAL)
                p.beam(edge(r,1,-.476,RISE-.46),edge(n,1,-.476,RISE-.46),.143,.118,WHITE,bulb(HONEY,.327),LED)
    p.section('连廊端墙与金属收边',METAL)
    for r in (TRACE[0],TRACE[-1]):
        p.glass(edge(r),edge(r,1),edge(r,1,.73,RISE),edge(r,0,0,RISE),
                shade=0x38545B,rows=(.389,.836),frame=MULL,thick=.146)
        p.beam(edge(r,0,0,-.372),edge(r,1,0,-.372),.227,.748,DARK,m=METAL)
    for u,v,z in [(-7.,74.,14.9),(-25.,71.1,18.),(-43.,67.,20.8),(-58.,63.,22.)]:
        p.luminaire(*h(u,v)[:2],z,7.,.176)
    p.submit(g,'恐龙盒子 · 东侧玻璃栈道',replaces=[osm(24)],sources=[LINK,PLANS,
             'https://www.openstreetmap.org/relation/17922124'],estimate='依据东侧外轮廓和二三层层高拟合斜坡、转角与构架')

def caption(p):
    p.section('入口 · 双馆名与雨棚檐口',METAL)
    for title,sub,x,w in [('成都自然博物馆','Chengdu Natural History Museum',2.96,8.201),
        ('成都理工大学博物馆','The Museum of Chengdu University of Technology',13.005,10.045)]:
        letters(p,title,x,SIGN_Y-.019,7.704,w,.901,0xFAFAEE,bulb(ICE,.92),m=LED,style='serif',weight=680,thick=.095,tol=.0068)
        for i in range(len(title)):
            xx=x+w*((i+.5)/len(title)-.5)
            p.block(xx,SIGN_Y+.059,7.418,.126,.142,.57,STEEL,m=METAL)
            p.beam((xx,SIGN_Y+.58,7.181),(xx,SIGN_Y+.063,7.616),.052,.053,STEEL,m=METAL)
        # Metal typography clipped to the front skirt.
        sign=lettering(sub,w*.96,.213,.042,'sans',650,.0087)
        for row,t in triangulate(sign):
            p.mesh([(x+u,SIGN_Y-.065,6.97+z) for u,z in row],t,0xF8F8F4,bulb(ICE,.674),m=LED)
    p.block(6.39,-28.39,6.859,31.86,11.14,.593,STEEL,m=METAL)
    p.block(6.39,SIGN_Y-.008,6.863,31.88,.072,.604,0x999EA1,m=METAL)
    for z in (6.554,7.18):
        p.block(6.39,SIGN_Y-.026,z,31.94,.117,.053,PEARL,m=METAL)
    for i in range(22):
        x=-9.32+i*1.49
        p.block(x,-29.147,6.55,.029,9.541,.042,MULL,m=METAL)
        p.block(x,SIGN_Y-.049,6.861,.018,.018,.504,MULL,m=METAL)
    for i in range(9):
        p.block(6.38,-32.81+i*1.19,6.538,31.8,.025,.043,DARK,m=METAL)
    for j in range(3):
        for i in range(10):
            x,y=-7.+2.98*i,-26.341-j*2.984
            p.revolve(x,y,[(6.502,.096),(6.54,.11)],BASALT,m=METAL,N=8)
            p.revolve(x,y,[(6.48,.061),(6.503,.061)],WHITE,bulb(HONEY,1.1),m=LED,N=8)
            if j==1 and i%2==0:p.luminaire(x,y,6.36,5.1,.386)
    for x in (-5.,-1.,3.,7.,11.,15.):
        p.beam((x,SIGN_Y+.014,6.482),(x,-25.,6.482),.083,.094,WALL,bulb(HONEY,.254),LED)

def doors(p):
    p.section('中庭玻璃 · 外倾细分格与明框',METAL)
    # Wide glass wall with a deep open middle pair, two closed side bays
    # and a second set of rails recessed into the shade of the canopy.
    p.glass((-15.14,-25.,4.031),(17.77,-25.,4.031),(16.44,-25.54,10.),(-15.76,-25.54,10.),
            frame=MULL,shade=0x769395,light=.135,rows=(.43,),mat=CURTAIN)
    p.glass((-15.76,-25.54,10.),(17.51,-25.54,10.),(18.33,-27.96,29.743),(-13.79,-27.96,30.66),
            pitch=1.55,shade=0x496870,frame=MULL,thick=.153,light=.098,rows=(.195,.435,.827),fins=True,mat=CURTAIN)
    p.glass((-13.79,-27.96,30.66),(18.33,-27.96,29.743),(18.33,-27.96,30.11),(-13.79,-27.96,30.984),
            pitch=2.,shade=STEEL,frame=PEARL,light=.041)
    for x0,x1 in [(-15.6,-2.),(10.2,19.06)]:
        p.glass((x0,ENTRY,-.23),(x1,ENTRY,-.23),(x1,ENTRY,4.051),(x0,ENTRY,4.051),
                pitch=1.446,thick=.106,frame=MULL,mat=CURTAIN)
    for x in (-2.,4.1,10.2):
        p.block(x,ENTRY,2.05,.237,.407,4.10,DARK,m=METAL)
        p.block(x,ENTRY-.229,.44,.267,.084,.88,PEARL,m=METAL)
        p.block(x,ENTRY-.241,3.81,.13,.093,.21,WHITE,bulb(HONEY,.51),LED)
    for x in (1.05,7.15):
        p.block(x,ENTRY,3.891,6.1,.35,.319,STEEL,m=METAL)
        p.block(x,ENTRY-.187,3.83,6.1,.073,.047,MULL,m=METAL)
        p.block(x,ENTRY,.007,6.06,.332,.015,PEARL,m=METAL)
        for k in (-1,1):
            u=x+k*2.529
            p.block(u,ENTRY,1.869,.863,.124,3.731,0x527581,bulb(ICE,.019),GLASS)
            for a in (-1,1):p.block(u+a*.43,ENTRY,1.869,.078,.188,3.731,PEARL,m=METAL)
            for z in (.192,1.181,1.268,3.61):
                p.block(u,ENTRY,z,.813,.165,.043 if z>1 else .174,WALL,m=METAL)
            p.beam((u-k*.22,ENTRY-.134,.883),(u-k*.22,ENTRY-.134,1.719),.037,.047,RIM,m=METAL)
            for z in (.953,1.67):
                p.beam((u-k*.22,ENTRY-.06,z),(u-k*.22,ENTRY-.134,z),.042,.043,STEEL,m=METAL)
    for x in (1.05,7.15):
        for i in range(11):
            p.block(x,ENTRY-1.94+.128*i,.009,4.16,.092,.013,0x4D5250,m=METAL)
    p.luminaire(3.95,ENTRY+.082,4.26,6.7,.507)

def entrance(g):
    p=Site()
    caption(p)
    doors(p)
    pots(p)
    threshold_screen(p)
    p.submit(g,'双馆名 · 入口雨棚和玻璃门',sources=[PLANS,VIEWS],
             estimate='字牌据完工近照，字体及小字比例为近似')
