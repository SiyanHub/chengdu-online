"""A winding red-walled walk constrained to the mapped east approach to Huiling.
The wall returns, capped tiles and bamboo are illustrative, not surveyed.
"""
from wuhou_parts import *
from base import data

def red_walk(p):
    paths=data('traffic/0_0')[0]
    way=next(g for oid,g,*_ in paths if oid=='w786214416')
    pts=[p.local(*q) for q in way.coords]
    def nearest(x,y):
        a,b=p.local(*GATE.geo(x,y))
        return min(range(len(pts)),key=lambda i:hypot(pts[i][0]-a,pts[i][1]-b))
    low,hi=nearest(-45.9,189.5),nearest(-105.7,97.5)
    path=np.array(pts[min(low,hi):max(low,hi)+1])
    if low<hi:path=path[::-1]
    original=sh.LineString(path)
    for _ in range(2):
        a=path[:-1];b=path[1:]
        path=np.vstack([path[0],np.stack([a*.792+b*.208,a*.208+b*.792],axis=1).reshape(-1,2),path[-1]])
    result=sh.LineString(path)
    assert 97<result.length<141 and result.hausdorff_distance(original)<1.55
    return result

def culm(p,x,y,dx,dy,h,g):
    """Tapered stalk with some leaves facing the visitor and some on edge."""
    z=p.surface(x,y)
    def at(t):
        return np.array([x+dx*t**1.757,y+dy*t**1.757,z+h*t])
    col=g.choice([0x637444,0x738451,0x566742,0x475E35,0x7F8150])
    radius=g.uniform(.035,.057)
    levels=[.014,.37,.567,.744,.916,1]
    for a,b in zip(levels,levels[1:]):
        p.pipe(at(a),at(b),radius*(1-.647*a),col,m=WOOD,N=5,r2=radius*(1-.647*b),caps=False)
    for t in (.483,.602,.724,.83,.934):
        if t*h<2.848:continue
        pos=at(t)
        angle=g.uniform(0,2*pi)
        size=g.uniform(.614,1.26)
        v=np.array([cos(angle),sin(angle),g.uniform(.027,.482)])*size
        u=np.array([-sin(angle),cos(angle),0])
        tip=pos+v
        p.pipe(pos,tip,.0147,col,m=WOOD,N=4,r2=.005,caps=False)
        c=g.choice([0x405F33,0x67883F,0x6B813B,0x54713A,0x84924A])
        for j in range(12):
            sign=(-1)**j
            origin=pos+v*(.165+.818*j/12)
            delta=v*g.uniform(.123,.291)+u*g.uniform(.168,.376)*sign
            delta[2]-=g.uniform(.066,.297)
            lateral=g.uniform(.036,.076)*np.array([-sin(angle),cos(angle),g.uniform(-.828,.738)])
            middle=origin+delta*.419+np.array([0,0,.064])
            p.q(origin,middle+lateral,origin+delta,middle-lateral,scaled(c,g.uniform(.829,1.147)),m=FOLIAGE)

def bamboo(m):
    p=Site(-71.733,141.04)
    route=red_walk(p)
    g=random.Random(2568)
    # Leave both junctions open. Distances run north from the southern elbow.
    start=5.774
    end=route.length-4.873
    ss=np.linspace(start,end,1+round((end-start)/.692))
    centre=np.array([route.interpolate(s).coords[0] for s in ss])
    t=np.gradient(centre,axis=0)
    t=t/np.linalg.norm(t,axis=1)[:,None]
    right=np.c_[t[:,1],-t[:,0]]
    z=np.array([p.surface(*pt) for pt in centre])
    def pt(i,offset,h):
        a,b=centre[i]+right[i]*offset
        return a,b,z[i]+h
    def band(i,a,h,b,k,color,mat,light=0):
        p.q(pt(i,a,h),pt(i+1,a,h),pt(i+1,b,k),pt(i,b,k),color,bulb(WARM,light),mat)
    p.section('红墙夹道 · 随地形起伏的青石板',STONE)
    for i in range(len(ss)-1):
        for a,b in zip((-1.394,-.464,.464),(-.464,.464,1.394)):
            corners=np.array([pt(i,a,.147),pt(i+1,a,.147),pt(i+1,b,.147),pt(i,b,.147)])
            inside=corners*.968+np.mean(corners,axis=0)*.032
            corners[:,2]-=.004
            col=scaled(0x979083,g.uniform(.82,1.081))
            p.mesh(np.vstack([corners,inside]),[(4,5,6),(4,6,7)]+[f for j in range(4)for f in
               [(j,(j+1)%4,4+(j+1)%4),(j,4+(j+1)%4,j+4)]],col,m=STONE)
            p.rgb[-8:-4]=[scaled(col,.71)]*4
    p.section('朱砂墙身、青苔檐线与筒瓦压顶',WOOD)
    for i in range(len(ss)-1):
        for e in SIDE:
            width=1.378*e
            far=1.802*e
            # Small variations in stucco aging across the wall. Match the
            # colours on the shared profile to avoid visible panel seams.
            profile=[(-.148,.597),(.246,.635),(.418,.898),(1.386,1.142),(2.331,1.048),(2.622,.695)]
            def tint(j,h,k):
                return scaled(0xA53B2A,k*(.976+.029*sin(.119*j+e)+.035*cos(j*.433+h*1.3)))
            for (h,k),(h2,k2) in zip(profile,profile[1:]):
                band(i,width,h,width,h2,RED,0,.012)
                p.rgb[-4:]=[tint(i,h,k),tint(i+1,h,k),tint(i+1,h2,k2),tint(i,h2,k2)]
            band(i,far,-.141,far,2.627,OXIDE,0)
            band(i,e*1.361,.005,e*1.361,.243,0x696156,BRICK)
            band(i,e*1.286,2.569,e*1.929,2.569,0x515249,STONE)
            band(i,e*1.286,2.569,e*1.276,2.684,0x545247,STONE)
            band(i,e*1.276,2.684,e*1.599,2.848,0x4A4C3A,CERAMIC)
            band(i,e*1.599,2.848,e*1.94,2.639,0x4A4C3A,CERAMIC)
            band(i,e*1.94,2.639,e*1.929,2.569,0x505042,CERAMIC)
            for j in range(3):
                def mix(d,h):
                    return np.array(pt(i,e*d,h))*(1-j/3)+np.array(pt(i+1,e*d,h))*(j/3)
                aa=mix(1.231,2.689)
                bb=mix(1.602,2.865)
                p.pipe(aa,bb,.062,g.choice([0x707054,0x64624D,0x767657,0x636A50]),m=CERAMIC,N=5,caps=False)
                v=np.array([*t[i],0])*.068
                p.tri(aa-v,aa+v,aa-[0,0,.092],0x4E543D,m=CERAMIC)
    for i in (0,len(ss)-1):
        for e in SIDE:
            p.q(pt(i,e*1.378,-.168),pt(i,e*1.802,-.168),pt(i,e*1.802,2.592),pt(i,e*1.378,2.592),RED,m=STONE)
    p.section('竹影 · 竹竿与分枝',FOLIAGE)
    for i in range(len(ss)):
        if i%12==0:
            p.garden.clear(*centre[i],6.158,11.217,atan2(right[i,1],right[i,0]))
        if i%9==0:
            e=(-1)**(i//9)
            a,b=centre[i]+right[i]*e*5.788
            p.garden.tree(a,b,g.uniform(9.211,13.273),g.uniform(3.422,5.321),1)
        if i%2:continue
        e=g.choice(SIDE)
        for k in range(2 if i%4==0 else 1):
            side=e*(-1)**k
            a,b=centre[i]+right[i]*side*g.uniform(2.622,3.852)+t[i]*g.uniform(-.42,.42)
            da,db=right[i]*-side*g.uniform(.722,3.435)+t[i]*g.uniform(-1.054,1.431)
            culm(p,a,b,da,db,g.uniform(6.688,11.381),g)
        if i%12==0:p.luminaire(*pt(i,0,2.066),4.834,.126,0)
    p.finish(m,'武侯祠 · 红墙夹道',['w786214416'],round(2.756*(end-start),2),
             '沿惠陵东侧地图步道拟合。夹道范围、墙高和竹丛依照导览、历史调查及照片推算，未作墙线测绘。',
             extra=('https://drjlt.com/photo/travel/457/chengdu-wuhouci-2025',))
