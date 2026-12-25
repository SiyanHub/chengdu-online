"""Single-eave hip-and-gable roof, ridge figures and exposed timber structure."""
from wuhou_parts import *

def ridge_crests(p,x,y,z,w,chains=False):
    # The short ridges return inwards in the Sichuan manner. Small ceramic
    # ribbons and a pair of catenae replace fine individual porcelain shards.
    p.block(x,y,z+.121,w+.126,.454,.367,0x525756,m=BRICK)
    p.block(x,y,z+.337,w+.494,.572,.122,0x78776E,m=CERAMIC)
    p.block(x,y,z+.469,w+.41,.26,.161,0x585955,m=CERAMIC)
    p.revolve(x,y,[(z+.43,.319),(z+.584,.362),(z+.691,.222),(z+.786,.14)],SPINE,m=CERAMIC,N=10)
    p.ellipsoid(x,y,z+.947,.211,.212,.204,BRASS,bulb(WARM,.179),COPPER,N=9,K=5)
    for i in range(5):
        t=(i-2)*.133
        p.strip([(x+t,y,z+.868),(x+t*1.058-.09,y,z+1.089),(x+t*.592+.064,y,z+1.382-abs(t)*.319),
                 (x+t*.56,y,z+1.547-abs(t)*.745)],.061,.061,0x9F653B,bulb(WARM,.116),CERAMIC)
    for e in SIDE:
        X=x+e*w*.5
        path=[(X+e*u,y,z+h)for u,h in [(-1.537,.433),(-.592,.477),(-.138,.635),(.227,.947),
                                       (.31,1.322),(.123,1.57),(-.143,1.707)]]
        p.strip(path,.296,.216,0x6E7370,m=CERAMIC)
        p.ellipsoid(X,y,z+.801,.388,.223,.364,0x676F68,m=CERAMIC,N=9,K=5)
        p.pipe((X+.182*e,y,z+.67),(X+.57*e,y,z+.891),.172,0x778276,m=CERAMIC,N=7,r2=.071)
        for i in range(4):
            p.pipe((X-e*(.21+.19*i),y,z+.54),(X-e*(.146+.152*i),y,z+1.368-.128*i),
                   .103,SPINE,m=CERAMIC,N=6,r2=.025)
        # Mirror the pair around the central jewel, with undulating bodies.
        path=[(x+e*u,y,z+h)for u,h in [(.377,.867),(.664,1.028),(.872,.774),(1.368,.587),
                                       (1.755,.783),(2.13,.865),(2.511,.664),(2.866,.528),
                                       (3.291,.585),(3.576,.777)]]
        p.line(path,.103,SPINE,m=CERAMIC,N=7)
        p.ellipsoid(x+e*.603,y,z+.974,.237,.138,.134,0x7E8273,m=CERAMIC,N=9,K=4)
        for i in range(16):
            xx=x+e*(.618+i*.153)
            h=z+.845+.147*cos(i*.761)
            p.pipe((xx,y,h-.137),(xx+e*.091,y,h+.153),.069,0x7A6D54,m=CERAMIC,N=5,r2=.017,caps=False)
        if chains:
            p.line([(x+e*w*u/2,y-.112,z+1.344-.717*4*u*(1-u))for u in np.linspace(.026,.994,22)],.023,0x3C3932,m=METAL,N=5)
        for xx in np.linspace(.24,.79,4):
            xx=x+e*xx*w/2
            p.revolve(xx,y,[(z+.507,.153),(z+.619,.176),(z+.712,.103),(z+.8,.071),(z+.859,.102),(z+.936,.042)],0x848478,m=CERAMIC,N=7)

def hip_gable(p,x,y,z,w,d,rise,flare=1,chains=False):
    """Upper vertical gable above each half hip, with curved longitudinal
    roof surfaces and visible eave soffits, not the four-way pyramidal variant.
    """
    p.section('单檐歇山 · 山花、翼角和瓦垄',CERAMIC)
    hip=.552
    inset=d*.174
    half=w/2-inset
    def L(t):return half+inset*max(0,(t-hip)/(1-hip))
    def H(t,u=1):return z+rise*(1-t)**1.574+flare*abs(u)**8*(.036+.982*t**4)
    ts=np.r_[np.linspace(0,hip,6),np.linspace(hip,1,6)[1:]]
    def face(seam,uv,n,tilecount):
        def pt(u,t,add=0):
            a,b,c=seam(u,t)
            return a,b,c+add
        # Doubled board thickness is visible along the leading edge.
        for i in range(n):
            u0=i*2/n-1;u1=(i+1)*2/n-1
            strip=scaled(TILE,seed.uniform(.944,1.097))
            for a,b in zip(uv,uv[1:]):
                p.q(pt(u0,a),pt(u1,a),pt(u1,b),pt(u0,b),strip,bulb(WARM,.027+.013*(i%2)+.071*b**5))
                p.q(pt(u0,a,-.186),pt(u1,a,-.186),pt(u1,b,-.186),pt(u0,b,-.186),DARK,bulb(WARM,.034),WOOD)
        for u in np.linspace(-.994,.994,tilecount):
            v=[]
            for t in uv:
                delta=1.97/tilecount*.273
                v.append([pt(u-delta,t,.005),pt(u,t,.069),pt(u+delta,t,.005)])
            p.loft(v,scaled(SPINE,seed.uniform(.79,1.03)),bulb(WARM,.063),CERAMIC,True)
        for u in np.linspace(-.961,.961,tilecount//2):
            p.beam(pt(u,.691,-.231),pt(u,.993,-.219),.125,.143,TIMBER,bulb(WARM,.042),WOOD)
        for add,a,b,col,g in [(-.249,.268,.223,BROWN,.076),(-.357,.219,.067,TIMBER,.133),
                              (-.069,.204,.181,SLATE,.151),(.049,.212,.058,SPINE,.371)]:
            p.strip([pt(u,1,add)for u in np.linspace(-1,1,n+1)],a,b,col,bulb(WARM,g),WOOD if add<-.192 else CERAMIC)
    for e in SIDE:
        def slope(u,t):return x+u*L(t),y+e*t*d*.5,H(t,u)
        def end(u,t):return x+e*L(t),y+u*t*d*.5,H(t,1)-flare*(1-abs(u)**8)*(.036+.982*t**4)
        face(slope,ts,32,round(w/.239))
        face(end,ts[5:],18,round(d/.253))
        # At the gable the upper face is vertical. Timber studs visible in the
        # shadow below the bargeboard preserve the split silhouette at the hip.
        X=x+e*(half-.117)
        h0=H(hip,1)-.153
        for s in SIDE:
            pts=[(X,y+s*t*d/2,H(t,1)-.119) for t in ts[:6]]
            for a,b in zip(pts,pts[1:]):
                p.q(a,b,(X,b[1],h0),(X,a[1],h0),BROWN,bulb(WARM,.053),WOOD)
            p.strip([(a+.11*e,b,c+.06) for a,b,c in pts],.257,.402,SPINE,m=CERAMIC)
            p.strip([(a+.12*e,b,c-.175) for a,b,c in pts],.209,.116,TIMBER,m=WOOD)
            for t in np.linspace(.029,hip*.871,6):
                hh=H(t,1)-.124
                p.block(X+e*.072,y+s*t*d/2,(hh+h0)/2,.144,.126,hh-h0,TIMBER,m=WOOD)
            edge=[(x+e*L(t),y+s*t*d/2,H(t,1)+.118) for t in np.linspace(hip,1,13)]
            p.strip(edge,.281,.231,0x69706D,bulb(WARM,.157))
            a,b,c=edge[-1]
            p.strip([(a,b,c),(a+e*.191,b+s*.227,c+.16),(a+e*.268,b+s*.318,c+.403),
                     (a+e*.21,b+s*.261,c+.629)],.16,.15,0x66706D,bulb(WARM,.138))
            for t in (.819,.884,.943):
                a=x+e*L(t);b=y+s*t*d/2;c=H(t,1)+.206
                p.revolve(a,b,[(c-.08,.09),(c+.11,.127),(c+.211,.071),(c+.306,.089),(c+.396,.042)],
                          SPINE,m=CERAMIC,N=6)
        p.block(X,y,h0-.059,.323,hip*d+.023,.286,BROWN,m=WOOD)
    p.section('正脊 · 卷翘、双龙与火焰宝珠',CERAMIC)
    ridge_crests(p,x,y,z+rise,half*2,chains)

def rafters(p,x,y,z,w,d,rise):
    p.section('檩梁与檐下明造',WOOD)
    ridge=z+rise-.362
    half=d*.5
    for e in SIDE:
        for t in (.162,.324,.492,.641,.817):
            h=z+rise*(1-t)**1.574-.384
            p.pipe((x-w*.5,y+e*half*t,h),(x+w*.5,y+e*half*t,h),.137,
                   TIMBER,bulb(WARM,.034),WOOD,N=8)
    p.pipe((x-w*.5,y,ridge),(x+w*.5,y,ridge),.204,BROWN,bulb(WARM,.051),WOOD,N=10)
    for u in np.linspace(-w/2,w/2,8):
        for t in (.041,.477,.834):
            h=z+rise*(1-t)**1.574-.595
            if t>.05:p.block(x+u,y,h,.309,d*t+.764,.258,TIMBER,bulb(WARM,.046))
            p.block(x+u,y,z+(h-z)*.5,.261,.288,max(.42,h-z+.278),BROWN,bulb(WARM,.063))
