"""Original static sculptural studies. These silhouettes are composed for
the walkthrough. They do not reproduce the contemporary works on display.
"""
from caotang_site import *

def scholar(p,f,z,scale=1.,bust=False,robe=None,age=0):
    metal=robe is None
    skin=0x7B6045 if metal else 0xBE8360
    cloth=robe or 0x4A483C
    top=0x302D26 if metal else 0x302722
    trim=0x645849 if metal else 0xA15A36
    beard=0x473E33 if metal else (0x716758 if age==1 else 0x382E2A)
    m=WOOD if metal else CERAMIC
    offset=.585 if bust else 0.
    def q(x,y,h):return f(x*scale,y*scale,z+(h-offset)*scale)
    def band(rings,col,count=12,fold=.0):
        seq=[]
        for u,v,h,rx,ry in rings:
            vs=[]
            for i in range(count+1):
                a=i*2*pi/count
                k=1+fold*cos(a*5.)
                vs.append(q(u+k*rx*cos(a),v+k*ry*sin(a),h))
            seq.append(vs)
        p.loft(seq,col,m=m,smooth=True)
        for k in (0,-1):
            for i in range(1,count-1):
                p.tri(seq[k][0],seq[k][i],seq[k][i+1],col,m=m)
    def stroke(path,r,col):
        p.line([q(*v) for v in path],r*scale,col,m=m,N=5)
    def roundel(x,y,h,a,b,c,col):
        p.ellipsoid(*q(x,y,h),a*scale,b*scale,c*scale,col,m=m,N=8,K=5)
    # A drape with a hem and separate lapels, shoulders pulled back.
    if not bust:
        band([(0,0,.0,.466,.383),(0,.012,.062,.479,.392),(.008,-.08,.194,.438,.398),
             (.003,-.053,.325,.421,.351),(-.011,.02,.462,.298,.246),
             (.003,.032,.659,.297,.198)],cloth,18,.023)
        for side in SIDES:
            for n in (0.,.069,.127):
                stroke([(side*(.173+n),-.154,.47),(side*(.32+n*.474),-.302,.313),
                        (side*(.257+n*.613),-.389,.212),(side*(.169+n*.603),-.361,.069)],
                       .022,scaled(cloth,.86+1.33*n))
    band([(0,.017,.585,.287,.195),(.006,.038,.686,.316,.186),
          (.018,.047,.884,.362,.174),(.016,.034,.957,.318,.162),
          (.011,.008,1.016,.143,.131),(.011,-.01,1.072,.109,.104)],cloth,14,.035)
    band([(.005,.0,.969,.104,.098),(.004,-.008,1.12,.101,.103)],skin)
    for s in SIDES:
        stroke([(s*.12,.084,1.026),(s*.146,-.089,.996),
                (s*.131,-.141,.954),(-s*.107,-.154,.754)],.028,trim)
    if not bust:
        for s in SIDES:
            band([(s*.248,-.176,.391,.134,.136),(s*.318,-.071,.457,.148,.207),
                  (s*.343,-.038,.622,.135,.158),(s*.303,.005,.828,.116,.123),
                  (s*.282,.033,.944,.079,.096)],cloth,10,.052)
            p.pipe(q(s*.316,-.1,.523),q(s*.157,-.273,.638),.119*scale,cloth,
                   r2=.141*scale,m=m,N=9)
            roundel(s*.123,-.298,.666,.079,.086,.044,skin)
        p.beam(q(-.151,-.322,.631),q(.161,-.322,.651),.111*scale,.044*scale,trim,m=m)
        p.pipe(q(-.193,-.343,.669),q(.191,-.343,.689),.024*scale,trim,m=m,N=8)
    # Chin, cheekbones and brow line, then a low cloth cap with a folded tail.
    band([(0,-.086,1.042,.071,.059),(.006,-.053,1.074,.112,.119),
          (.011,-.029,1.151,.137,.143),(.008,-.021,1.251,.15,.149),
          (.007,-.017,1.354,.135,.124),(.004,-.002,1.4,.088,.093)],skin)
    band([(.011,-.171,1.146,.039,.038),(.006,-.173,1.175,.026,.049),
          (.006,-.154,1.255,.019,.022)],skin,7)
    for s in SIDES:
        roundel(.008+s*.148,-.005,1.155,.029,.036,.061,skin)
        stroke([(.007+s*.03,-.17,1.238),(.01+s*.086,-.155,1.255),
                (.01+s*.119,-.119,1.244)],.012,beard)
        stroke([(.01+s*.034,-.165,1.213),(.016+s*.076,-.152,1.208),
                (.011+s*.111,-.117,1.216)],.007,BLACK)
        stroke([(.008,-.177,1.115),(.005+s*.075,-.178,1.113),
                (.005+s*.086,-.163,1.048)],.014,beard)
    band([(0,-.131,1.092,.086,.051),(.012,-.149,1.031,.083,.065),
          (.015,-.18,.984,.065,.044),(.041,-.218,.863-.037*age,.021,.017)],beard,10,.053)
    band([(.0,-.018,1.291,.163,.171),(.009,-.011,1.332,.17,.176),
          (-.006,.014,1.383,.155,.132),(-.026,.037,1.432,.13,.111),
          (-.037,.071,1.493,.073,.069)],top)
    band([(.009,-.009,1.301,.167,.175),(.007,-.009,1.325,.174,.18)],trim)
    stroke([(-.117,.097,1.372),(-.131,.133,1.241),(-.126,.139,1.098),
            (-.181,.182,.94)],.036,top)

def display(p,f,z,mode):
    p.section('静态写意人物与基座',COPPER)
    if mode=='sanctuary':
        f.floor(p,0,1.82,z+.87,10.21,2.31,.88,0x673A2C,m=WOOD)
        f.floor(p,0,1.82,z+.96,10.42,2.43,.09,0x9C5B3A,m=WOOD)
        f.floor(p,0,1.82,z+.23,10.49,2.54,.21,0x53392E,m=WOOD)
        for k in SIDES+(0,):
            home=f.offset(3.014*k,1.91,-.087*k)
            home.floor(p,0,0,z+1.163,1.861,1.691,.218,0x493223,m=WOOD)
            scholar(p,home,z+1.167,1.67 if not k else 1.441,robe={0:0x723331,-1:0x38584F,1:0x554531}[k],age=k)
    elif mode=='poetry':
        for h,w,d,thick,c in [(.125,1.634,1.443,.138,SLATE),(.207,1.52,1.305,.094,ROCK),
            (1.256,1.134,1.019,1.092,0x625645),(1.381,1.21,1.092,.135,BASEMENT)]:
            f.floor(p,0,0,z+h,w,d,thick,c,m=STONE)
        f.plaque(p,'杜甫',0,-.514,z+.774,.201,.479,GOLD,True,.035)
        scholar(p,f,z+1.382,1.553,True)
    else:
        f.floor(p,0,0,z+.211,2.656,1.993,.221,0x756D61)
        f.floor(p,0,0,z+.556,2.416,1.817,.362,0x4C504B)
        f.floor(p,0,0,z+.637,2.52,1.84,.083,0x676657)
        scholar(p,f,z+.644,1.627,age=1)
