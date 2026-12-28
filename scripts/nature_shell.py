"""Six folded building envelopes. Roof edges use the PC&P roof plan frame.
The secondary break lines, sills and feet are inferred from elevations,
the reference sections and completion photos. No exhibit interiors.
"""
from nature_site import *

# Each entry is roof perimeter, ridge endpoint used for triangulation,
# lower fold, base return. Each pair of rings shares corner indices. The
# northern volume has a separate support above the reflecting pool.
ROCKS={
 26:('前场西南展体',
     [(1149,663,39.18),(1229,657,39.82),(1312,619,35.97),
      (1326,701,36.18),(1284,706,38.92),(1195,719,45.)],5,
     [(1151,665,8.4),(1236,657,9.1),(1317,619,7.03),(1353,719,6.19),
      (1288,723,8.16),(1209,726,9.19)],
     [(1154,663,-1.41),(1229,657,-1.41),(1312,620,-1.31),
      (1348,716,5.29),(1266,722,.134),(1207,722,.256)]),
 27:('南侧中间展体',
     [(1099,605,37.1),(1239,513,40.23),(1285,581,39.5),
      (1285,608,38.4),(1224,637,39.82),(1135,646,38.54)],1,
     [(1104,605,10.5),(1259,503,11.4),(1298,563,7.64),
      (1310,590,8.57),(1231,640,9.7),(1139,643,9.26)],
     [(1103,605,-1.29),(1255,506,-1.5),(1294,564,-1.5),
      (1305,591,-1.56),(1226,639,-1.39),(1135,642,-1.5)]),
 28:('滨渠南侧展体',
     [(1064,505,38.1),(1162,441,43.821),(1234,492,39.14),
      (1094,598,38.19),(1056,554,36.21),(1078,504,37.77)],5,
     [(1064,505,11.4),(1166,425,8.2),(1248,477,10.32),
      (1096,596,11.18),(1050,542,8.95),(1052,515,7.63)],
     [(1066,507,-1.37),(1163,429,-1.35),(1246,479,-1.39),
      (1096,595,-1.2),(1055,543,-1.51),(1056,515,-1.29)]),
 29:('滨渠北侧展体',
     [(1013,568,39.0),(1079,646,37.77),(1026,665,35.36),
      (965,686,33.0),(942,657,33.02)],0,
     [(1012,573,9.24),(1077,648,10.69),(1021,665,9.22),
      (967,684,8.65),(939,658,8.21)],
     [(1015,574,-1.41),(1075,647,-1.59),(1021,666,-1.31),
      (966,685,-1.19),(940,658,-1.49)]),
 30:('入口北侧展体',
     [(979,704,33.),(1093,663,39.),(1151,730,38.784),
      (1071,730,35.69),(1001,730,33.0)],2,
     [(983,704,11.8),(1090,667,10.3),(1152,740,7.69),
      (1081,747,9.67),(1003,739,12.01)],
     [(987,704,-.75),(1088,671,-.91),(1141,738,.15),
      (1101,751,.32),(1014,744,7.19)]),
 31:('水庭悬挑展体',
     [(875,742,32.09),(916,689,30.941),(938,672,29.038),
      (983,728,29.97),(952,736,28.43),(904,736,30.89)],1,
     [(900,742,8.97),(928,697,8.73),(940,678,7.64),
      (993,739,8.26),(974,747,7.71),(914,748,7.38)],
     [(912,740,7.45),(932,702,7.23),(942,687,7.37),
      (981,735,7.31),(968,743,7.13),(917,744,7.21)])}

# Corners on the long, folded front elevations share a continuous pattern.
PHASE = {
 26:[.27,.92,.177,1.,.494,0.],
 27:[0.,1.,.563,0.,.52,1.],
 28:[0.,.509,1.,0.,.53,1.],
 29:[.94,0.,.481,.917,.23],
 30:[1.,.13,1.,.447,0.],
 31:[1.,.42,1.,0.,.255,.738]}
def stone(p,a,b,c,d,top0,top1,fromX,toX,mode,shade=WHITE):
    # Corner order: bottom left/right then top right/left. The folded
    # sheets have separate triangle normals, but shared UVs at the crease.
    dx,dy=(b[0]+c[0]-a[0]-d[0])*.5,(b[1]+c[1]-a[1]-d[1])*.5
    scale=hypot(dx,dy)
    if scale<1.e-4:return
    vec=np.asarray([dx/scale,dy/scale])
    origin=np.asarray(a[:2])
    points=[a,b,c,d]
    tile=[(float((np.asarray(v[:2])-origin)@vec)+14.,v[2]+5.57) for v in points]
    params=[(q,max(0,min(1,v[2]/height)),mode) for q,height,v in
            zip((fromX,toX,toX,fromX),(top0,top1,top1,top0),points)]
    for ids in ((0,1,2),(0,2,3)):
        tri=[points[k] for k in ids]
        if np.linalg.norm(np.cross(np.subtract(tri[1],tri[0]),np.subtract(tri[2],tri[0])))<.000001:continue
        p.tex(tri,[tile[k] for k in ids],shade,SKIN,[params[k] for k in ids])

def cap(p,line,root,colour=WHITE,bottom=False):
    # The roofs are faceted. Separate sheets keep their ridge rather than
    # sharing averaged normals at a fold.
    for j in range(1,len(line)-1):
        idx=(root,(root+j)%len(line),(root+j+1)%len(line))
        tri=[line[k] for k in idx]
        if not bottom:tri.reverse()
        a,b,c=tri
        if bottom:p.tri(*tri,colour,m=METAL)
        else:
            n=unit(np.cross(np.subtract(b,a),np.subtract(c,a)))
            u=unit(np.cross(n,np.array([0.,0.,1.])))
            if abs(u[0])+abs(u[1])<.05:u=np.array([1.,0.,0.])
            v=np.cross(n,u)
            uv=np.asarray([[np.dot(t,u),np.dot(t,v)] for t in tri])
            uv-=uv.min(0)
            p.tex(tri,uv,colour,ROOF)
    if not bottom:
        for a,b in around(line):
            p.beam(a,b,.142,.138,RIM,m=METAL)
        for j in range(2,len(line)-1):
            p.beam(line[root],line[(root+j)%len(line)],.131,.091,WALL,m=METAL)

def rock(g,key):
    name,top,root,fold,base=ROCKS[key]
    high,middle,low=pts(top),pts(fold),pts(base)
    n=len(high)
    assert len(middle)==len(low)==len(PHASE[key])==n
    p=Site()
    p.section('浅灰石材 · 错缝石板与穿孔光带',SKIN)
    for i in range(n):
        j=(i+1)%n
        a,b=middle[i],middle[j]
        c,d=high[j],high[i]
        start,end=PHASE[key][i],PHASE[key][j]
        family=(.24,.55,.88)[(key+i)%3]
        if key==26 and i in (3,4):family=.88
        if key==30 and i in (2,3):family=.24
        stone(p,a,b,c,d,d[2],c[2],start,end,family)
        stone(p,low[i],low[j],b,a,d[2],c[2],start,end,family,0xDBDAD4)
        # Thin folded-edge flashing outlines the drip over the public path.
        if i in (2,3,4) or key==31:p.beam(a,b,.064,.048,WALL,m=METAL)
    p.section('折面屋盖 · 屋脊与收边',ROOF)
    cap(p,high,root)
    p.section('悬挑底面 · 通高玻璃和压顶',METAL)
    cap(p,low,root,0xA6A7A1,True)
    if key!=31:
        for a,b in around(low):
            if max(a[2],b[2])<-.2:continue
            p.glass(at(a,-1.83),at(b,-1.83),b,a,pitch=1.49,light=.048,frame=STEEL)
            p.beam(a,b,.139,.21,PEARL,m=METAL)
            if min(a[2],b[2])>=.1:
                p.beam(at(a,-.13),at(b,-.13),.24,.37,BASALT,m=METAL)
    else:
        # North block cantilevers over water. A recessed folded footing
        # holds it above the side court. The unsupported tip is deliberate.
        lower=pts([(939,718,-2.1),(949,699,-2.1),(977,733,-2.1),(966,739,-2.1),(945,740,-2.1)])
        upper=pts([(927,719,7.74),(946,695,7.74),(983,734,7.74),(967,743,7.74),(932,742,7.74)])
        for i in range(len(lower)):
            j=(i+1)%len(lower)
            a,b=lower[i],lower[j]
            c,d=upper[j],upper[i]
            if i==1:p.glass(a,b,c,d,pitch=1.05,shade=DARK,light=.041)
            else:stone(p,a,b,c,d,38.,38.,.35,.51,.2,0xC7C6C1)
        for j in range(12):
            a=pt(low[0],low[5],j/12)
            b=pt(low[1],low[4],j/12)
            p.beam(shifted(a,h=-.036),shifted(b,h=-.036),.044,.035,STEEL,m=METAL)
    envelope=sh.MultiPoint([q[:2] for q in high+middle+low]).convex_hull
    source=sh.Polygon([p.local(*xy) for xy in OUTLINES[key]])
    ratio=envelope.intersection(source).area/envelope.union(source).area
    assert ratio>.63,(key,ratio)
    print('rock',key,'overlap',round(ratio,3),'peak',max(q[2] for q in high),'m')
    p.submit(g,name,replaces=[osm(key)],peak=max(q[2] for q in high),
             planOverlap=round(ratio,3),sources=[PLANS,'https://www.openstreetmap.org/relation/179221'+str(key)],
             estimate='屋盖、折线、开孔及退台据公开图文拟合')
