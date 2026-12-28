"""Sunlit public hall and the entrance canopy.

Only the circulation envelope is represented. Doors leading into the six
solid exhibit volumes are closed. Walkable stair treads approximate the
escalators in the completion photographs.
"""
from nature_site import *
from nature_welcome import desk,glazed_lift
from nature_foyer import foyer,LOBBY,TOUR,ATTR

PECAN = 0x8C5C37
OAK = 0xBB9265
WALK = 0x969691
LAMP = bulb(HONEY,.92)
ENTRY = -25.
SIGN_Y = -33.96
# Arrival at the first timber bridge and landing beside the sky corridor.
FAR = 53.26
WIDTH = 4.4
TOP = FAR-WIDTH*.5
STAIR = TOP-61*.346

def ceiling(p):
    p.section('采光中庭 · 天窗桁架',METAL)
    # Slab clipped to a plane parallel to the street at its front.
    floor=sh.Polygon([h(u,v)[:2] for u,v in [(-14.75,-12.),(10,-12.),(10,66.8),(-14.75,66.8)]])
    plane=floor.intersection(sh.box(-100,-25.,100,83.))
    p.extrude(plane,-2.62,0,WALK,m=MARBLE)
    # Return below +10 on the sky bridge side.
    p.extrude(sh.Polygon([h(u,v)[:2] for u,v in [(-12,65.),(9.6,65.),(9.6,68.6),(-12,68.6)]]),-2.06,0,WALK,m=MARBLE)
    vv=lambda x,y:-(x-4)*sin(HALL)+(y+25)*cos(HALL)
    glass=floor.intersection(sh.box(-100,-27.95,100,83.))
    def cap(x,y):
        return x,y,30.25+vv(x,y)*.043
    for pts,t in triangulate(glass):
        p.mesh([cap(*q) for q in pts],t,0x91A3A8,bulb(ICE,.147),GLASS)
    def beam(u,v,t,r,size=.091,shade=WALL):
        line=sh.LineString([h(u,v)[:2],h(t,r)[:2]]).intersection(glass)
        if line.length<.012:return
        a,b=[cap(*i) for i in line.coords]
        p.beam(shifted(a,h=-size*.45),shifted(b,h=-size*.45),size,size*1.35,shade,m=METAL)
    for u in np.arange(-13.52,9.84,1.47):beam(u,-12.,u,67.)
    for j,v in enumerate(np.arange(-11.,67.,2.53)):
        beam(-15.,v,10.,v,.204 if j%2==0 else .091)
        if j%2:continue
        beam(-13.,v,7.7,v+5.06,.165)
        if v>5. and v<60.:
            p.beam(h(-12.3,v,29.47+v*.043),h(8.43,v,29.47+v*.043),.208,.274,WHITE,m=METAL)
            for u in np.arange(-11.,7.,3.):
                p.beam(h(u,v,29.49+v*.043),h(u+1.46,v,30.22+v*.043),.102,.134,WALL,m=METAL)
                p.beam(h(u+1.46,v,30.22+v*.043),h(u+3.,v,29.49+v*.043),.102,.134,WALL,m=METAL)
    p.section('展体之间 · 天窗与玻璃端墙',GLASS)
    # Ends of the three shorter arms of the atrium. The roof is made of
    # separate bays so no pane has to cross the ridge between two blocks.
    arms=[
      [(-.2,-17.1,30.3),(-7.2,-5.5,30.4),(35.8,-2.82,32.8),(37.1,-14.52,32.68)],
      [(37.1,-14.52,32.68),(35.8,-2.82,32.8),(59.54,9.6,33.31),(67.2,.41,33.0)],
      [(-19.7,10.98,31.89),(-12.6,5.92,31.89),(41.94,42.9,33.7),(35.64,54.7,33.7)],
      [(-13.4,-15.6,30.8),(-19.3,-7.67,31.7),(-68.9,-21.44,27.69),(-59.96,-34.61,27.1)],
      [(-45.33,22.14,32.6),(-31.1,32.9,32.6),(-33.17,36.28,32.1),(-46.08,24.54,32.2)]]
    for j,(a,b,c,d) in enumerate(arms):
        p.glass(a,d,c,b,pitch=1.58,shade=0x88A0AC,light=.088,thick=.139,rows=(.25,.5,.75),frame=RIM)
        if j in (1,2,3):
            p.glass(at(d,-2.2),at(c,-2.2),c,d,pitch=1.437,rows=(.29,.61,.925),thick=.176,frame=STEEL)
    # Close off the side galleries, whose contents are intentionally absent.
    for u,start,end in ((7.51,5.96,17.9),(7.18,35.72,43.56),(-10.6,19.02,33.24)):
        p.glass(h(u,start,-1.71),h(u,end,-1.71),h(u,end,32.41),h(u,start,32.41),
                light=.079,shade=0x474C4B,rows=(.16,.325,.626,.863),frame=PEARL)
        for z in (4.39,9.72,18.72):
            p.beam(h(u,start,z),h(u,end,z),.374,.44,PECAN,m=WOOD)
    # Rear curtain split at the landing. Only the flat public threshold is open.
    p.glass(h(11.,66.22,-1.68),h(-12.1,66.22,-1.68),h(-12.1,66.22,9.91),h(11.,66.22,9.91),
            pitch=1.37,rows=(.54,),thick=.155,mat=CURTAIN)
    for left,right in [(-12.1,-2.171),(3.62,11.)]:
        p.glass(h(right,66.22,9.91),h(left,66.22,9.91),h(left,66.22,33.17),h(right,66.22,33.17),
                pitch=1.39,rows=(.201,.392,.783),frame=PEARL)
    p.glass(h(3.62,66.22,14.21),h(-2.171,66.22,14.21),h(-2.171,66.22,33.17),h(3.62,66.22,33.17),
             pitch=1.42,rows=(.301,.78))
    # Floor bands and recessed lighting.
    for side in (-8.4,5.43):
        p.beam(h(side,8.,.006),h(side,65.,.006),.096,.008,PEARL,m=METAL)
    for v in (9.,28.,42.,61.):p.luminaire(*h(-1.2,v)[:2],5.6,10.7,.26)
    for j in range(14):
        u,v=(-10.46,23.44) if j<7 else (7.04,36.3)
        deck(p,u,v+1.02*(j%7),.224,.884,4.17,.066,WALL,m=LED,lit=bulb(HONEY,.48))

def rail(p,a,b,r=1.09,slope=0,pitch=1.39):
    # Clear central sight line. Rail stanchions, tapered shoe and top cap.
    count=max(1,ceil(dist(a,b)/pitch))
    for z,w,h0,c in [(.068,.126,.106,STEEL),(r,.078,.071,PECAN),(.897,.031,.027,STEEL)]:
        p.beam(shifted(a,h=z),shifted(b,h=z),w,h0,c,m=METAL)
    for i in range(count+1):
        k=pt(a,b,i/count)
        p.beam(k,shifted(k,h=r),.052,.047,STEEL,m=METAL)
        p.beam(k,shifted(k,h=.182),.091,.083,PEARL,m=METAL)
    # Closely spaced satin-steel balusters keep the edges collidable.
    for i in range(count):
        for j in (.25,.5,.75):
            k=pt(a,b,(i+j)/count)
            p.beam(shifted(k,h=.112),shifted(k,h=.897),.018,.023,PEARL,m=METAL)

def timber(p,v,z,lo,hi,tilt,width):
    # Laminated wood slats wrap the underside of the crossing.
    path=lambda u,j,l:h(u,v+tilt*u+j,z+l)
    d=width*.5
    half=[(d,0),(d,-.251),(d-.052,-.491),(d-.163,-.679),(d-.396,-.936),
          (d-.727,-1.177),(d-1.033,-1.283),(0,-1.358)]
    line=half+[(-a,b) for a,b in half[-2::-1]]
    for j,((a,f),(b,g)) in enumerate(zip(line,line[1:])):
        p.q(path(lo,a,f),path(hi,a,f),path(hi,b,g),path(lo,b,g),OAK,m=WOOD)
        n=max(1,round(hypot(b-a,g-f)/.105))
        for k in range(n):
            t=k/n
            y,l=a+(b-a)*t,f+(g-f)*t
            p.beam(path(lo,y,l),path(hi,y,l),.019,.019,0x513D2F,m=WOOD)
    p.q(path(lo,-d,0),path(hi,-d,0),path(hi,d,0),path(lo,d,0),WALK,m=MARBLE)
    for side in (-d,d):
        a,b=path(lo,side,0),path(hi,side,0)
        p.beam(a,b,.103,.086,PECAN,m=WOOD)
        p.beam(path(lo,side,-.086),path(hi,side,-.086),.069,.027,WHITE,bulb(HONEY,.45),LED)
        if z==10. and v==FAR:
            if side<0:
                rail(p,path(lo,side,0),path(-9.18,side,0))
                rail(p,path(-4.48,side,0),path(3.155,side,0))
            else:
                rail(p,a,path(-2.35,side,0))
                rail(p,path(3.7,side,0),b)
        elif z==10. and v<30 and side>0:rail(p,a,path(3.155,side,0))
        else:rail(p,a,b)

def bridges(p):
    p.section('中庭木质天桥 · 弧形木饰面与栏杆',WOOD)
    timber(p,FAR,10.,-11.45,8.95,0,WIDTH)
    timber(p,15.7,10.,-13.08,8.94,.112,3.47)
    timber(p,22.79,19.,-12.72,8.29,-.326,3.32)
    timber(p,54.45,19.,-11.98,8.1,.063,3.37)
    # Side passage and rear threshold are kept on the public side of
    # the stone. No gallery beyond the wall is represented.
    deck(p,5.9,34.1,5.51,35.33,9.985,.62,WALK,m=MARBLE)
    rail(p,h(3.18,17.78,9.985),h(3.18,51.03,9.985))
    p.beam(h(3.11,17.63,9.61),h(3.11,51.23,9.61),.14,.56,PECAN,m=WOOD)
    deck(p,.65,61.78,6.,13.1,9.984,.451,WALK,m=MARBLE)
    for u in (-2.35,3.65):rail(p,h(u,55.46,9.984),h(u,66.21,9.984))
    # Shallow lower soffit light washes at the four landings.
    for u,v in [(-5.,53.06),(4.9,19.),(4.3,40.),(.86,63.)]:
        p.luminaire(*h(u,v)[:2],14.,5.6,.268)

def stairs(p):
    p.section('中庭 · 两列踏步和扶手',METAL)
    # Conserve floor heights at +0.00 and +10.00. Use static individual
    # treads and noses, so the standard player steps up each one.
    for u in (-8.016,-5.661):
        for i in range(61):
            v=STAIR+(i+.5)*.346
            z=(i+1)*10/61
            deck(p,u,v,2.17,.346,z,.398,0x6B7072)
            deck(p,u,v-.147,2.075,.033,z+.005,.011,0xE2AD41)
            for side in (-1,1):deck(p,u+.977*side,v,.032,.246,z+.005,.013,0xE6C06C)
        for v,z in ((STAIR-.46,.006),(TOP+.46,10.006)):
            for k in range(11):deck(p,u-.962+.192*k,v,.148,.889,z,.014,STEEL)
        a,b=h(u,STAIR,-.427),h(u,TOP,9.573)
        p.beam(a,b,2.298,.62,DARK,m=METAL)
    for u in (-9.194,-6.838,-4.482):
        a,b=h(u,STAIR,.025),h(u,TOP,10.025)
        for lo,hi,col in ((-.893,.146,PEARL),(.146,.901,0x7E9397)):
            p.q(shifted(a,h=lo),shifted(b,h=lo),shifted(b,h=hi),shifted(a,h=hi),col,m=METAL)
        p.beam(shifted(a,h=-.157),shifted(b,h=-.157),.182,.872,WALL,m=METAL)
        p.beam(shifted(a,h=.171),shifted(b,h=.171),.191,.036,WHITE,bulb(HONEY,.48),LED)
        p.beam(shifted(a,h=.916),shifted(b,h=.916),.143,.116,BASALT,m=METAL)
        for v,z,s in [(STAIR,0.,-1),(TOP,10.,1)]:
            deck(p,u,v+s*.38,.17,.769,z+.971,.912,0x7D8C90)
            points=[h(u,v+s*.724+s*.226*sin(t),z+.708+.226*cos(t)) for t in np.linspace(0,pi,7)]
            p.line([h(u,v,z+.941),*points],.069,BASALT,m=METAL)
    # Faceted structural pier under the upper end of the flights.
    deck(p,-6.86,TOP-.61,4.43,.93,9.31,9.31,WALL,m=STONE)

def public_hall(g):
    p=Site()
    ceiling(p)
    bridges(p)
    stairs(p)
    desk(p)
    glazed_lift(p)
    foyer(p)
    p.submit(g,'采光中庭与木桥',replaces=['w1352000124',osm(25)],
             sources=[*SOURCES,LOBBY,TOUR,ATTR],
             estimate='中庭、悬挂翼龙和沙盘按公开资料推定。扶梯以静态踏步表达，未制作展厅陈列。')
