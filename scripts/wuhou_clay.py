"""Low relief, static, individually coloured clay effigies for the shrine.
The series describes the placement and scale of the original groups. These are
interpretive silhouettes and garments, not portraits or copies of photographs.
"""
from wuhou_parts import *

def effigy(p,x,y,z,k,style='civil',scale=1,gilded=False):
    ruler=style=='ruler'
    advisor=style=='fan'
    military=style=='military'
    coat=([0x355842,0x35576A,0x8F4736,0x5F4B65,0x77703C,0x405E5E,0x844637]
          if not military else [0x4D7562,0xA64A36,0x335967,0x88704C,0x6F4635,0x456048,0x66434E])[k%7]
    if gilded:coat=0xB8853A
    lining=0xB9965E if not gilded else 0xD9A650
    robe=scaled(coat,.765)
    skin=0xD3A579 if not gilded else 0xC5974D
    beard=0x292521 if k%5 not in (3,4) or gilded else 0x948777
    hat=0x40352D if not gilded else 0xA97A3A
    bronze=0xA9864F if not gilded else 0xC4964B
    boot=0x44352D if not gilded else 0xA67839
    lit=bulb(WARM,.136 if gilded else .076)
    surface=COPPER if gilded else WOOD
    def at(dx,dy,dz):return x+dx*scale,y+dy*scale,z+dz*scale
    def oval(u,v,h,a,b,c,col,n=7,j=4):
        p.ellipsoid(*at(u,v,h),a*scale,b*scale,c*scale,col,lit,surface,N=n,K=j)
    def box(u,v,h,a,b,c,col):
        p.block(*at(u,v,h),a*scale,b*scale,c*scale,col,lit,surface)
    def ring(u,v,profile,depth,col,n=9):
        p.revolve(x+scale*u,y+scale*v,[(z+scale*h,scale*r)for h,r in profile],
                  col,lit,surface,N=n,d=depth,caps=False)
    def baton(a,b,r,col,r2=None,n=6):
        p.pipe(at(*a),at(*b),r*scale,col,lit,surface,N=n,r2=r2*scale if r2 else None,caps=False)
    # Dais, straight-backed seat and robe falling over the knees.
    box(0,.035,.308,.715,.554,.593,0x4A2E24)
    box(0,.043,.642,.898,.684,.114,bronze)
    box(0,.29,.979,.854,.104,.727,0x744D31)
    for e in SIDE:
        box(.396*e,-.093,.758,.077,.703,.112,0x603C25)
        box(.388*e,-.357,.594,.077,.075,.318,0x593B29)
        box(.379*e,.284,1.058,.098,.144,.793,bronze)
    ring(0,-.355,[(.105,.396),(.218,.381),(.511,.36),(.642,.423),(.713,.348)],.595,robe)
    ring(0,-.355,[(.136,.398),(.162,.4)],.6,lining)
    for e in SIDE:
        oval(e*.216,-.5,.092,.136,.253,.096,boot)
        oval(e*.209,-.273,.662,.208,.332,.138,coat)
        for j in range(2):
            u=e*(.116+.115*j)
            baton((u,-.565,.164),(u*.877,-.533,.658),.021,coat,.034,5)
    ring(0,0,[(.627,.342),(.741,.339),(.885,.278),(1.171,.348),(1.227,.236),(1.273,.117)],.681,coat)
    ring(0,0,[(.816,.318),(.854,.309),(.876,.301)],.691,bronze)
    oval(0,-.212,.853,.077,.033,.044,lining)
    for e in SIDE:
        baton((.162*e,-.126,1.236),(-.126*e,-.216,.927),.026,lining,n=5)
        # Distinct gestures under the robe and the raised ceremonial tablet.
        u=e*.349
        elbow=(u,-.096,.865+(k%2)*.046)
        hand=(e*(.087 if k%3!=2 or e<0 else .262),-.446 if e>0 else -.418,.966 if k%3!=2 or e<0 else .766)
        baton((e*.253,0,1.158),elbow,.138,coat,.169)
        oval(e*.299,-.029,1.143,.124,.152,.112,coat)
        baton(elbow,hand,.152,coat,.101)
        oval(*elbow,.141,.146,.134,robe)
        baton((hand[0]+.049*e,hand[1]+.062,hand[2]-.018),hand,.119,lining,.103)
        oval(*hand,.061,.081,.055,skin)
        if military:
            oval(e*.309,-.028,1.172,.174,.162,.118,bronze)
            for j in range(2):
                baton((e*.262,-.173,1.119-j*.042),(e*.479,-.094,1.096-j*.056),.017,lining,n=5)
    if advisor:
        baton((-.055,-.493,.812),(.26,-.488,1.256),.017,bronze)
        for j in range(8):
            ang=-.12+j*.178
            tip=(.155+sin(ang)*.411,-.487,1.077+.362*cos(ang))
            baton((.155,-.483,1.077),tip,.023,0xD0B772,.046,n=5)
            oval(*tip,.044,.027,.065,lining,n=5,j=3)
    elif k%3==2 and not ruler:
        baton((-.152,-.452,.405),(-.078,-.45,1.198),.026,bronze)
        oval(-.077,-.45,1.228,.053,.044,.068,lining)
    else:
        p.beam(at(-.087,-.45,.864),at(-.05,-.486,1.237),.095*scale,.03*scale,lining,lit,surface)
    # Ears, neck, cheek and jaw, with incised brows beneath the headpiece.
    ring(0,0,[(1.214,.107),(1.273,.093),(1.299,.107)],.952,skin)
    oval(0,-.026,1.397,.15,.144,.186,skin,10,7)
    oval(0,-.058,1.341,.128,.119,.111,skin)
    for e in SIDE:
        oval(e*.142,-.014,1.384,.029,.037,.047,skin,n=5,j=3)
        baton((e*.021,-.167,1.438),(e*.104,-.132,1.46),.013,beard,.009,n=4)
        baton((e*.026,-.167,1.417),(e*.089,-.139,1.424),.006,0x463124,n=4)
        baton((e*.011,-.18,1.331),(e*.082,-.158,1.276),.017,beard,.009,n=5)
    baton((0,-.173,1.361),(0,-.153,1.435),.027,skin,.012,n=5)
    oval(0,-.175,1.356,.031,.02,.018,skin,n=5,j=3)
    if k%4!=1 or gilded:
        for e in (-1,0,1):
            baton((e*.069,-.134,1.294),(e*.041,-.233,1.021+(k%3)*.04+abs(e)*.059),.052,beard,.017,n=6)
    if ruler:
        ring(0,.005,[(1.495,.143),(1.619,.132)],.933,hat)
        box(0,-.045,1.631,.463,.435,.033,bronze)
        for t in np.linspace(-.209,.209,10):baton((t,-.244,1.612),(t,-.244,1.409),.006,lining,n=4)
    elif military:
        oval(0,.014,1.534,.182,.168,.144,bronze,n=9,j=5)
        ring(0,.012,[(1.475,.191),(1.512,.19),(1.531,.179)],.991,lining)
        oval(0,-.008,1.697,.062,.066,.066,lining)
        if k%2:baton((0,.038,1.66),(.132,.182,1.842),.062,0x87442D,.015)
    else:
        ring(0,.01,[(1.488,.151),(1.522,.162),(1.587,.144),(1.709,.115),(1.729,.068)],1.037,hat)
        ring(0,.01,[(1.508,.167),(1.534,.164)],1.036,bronze)
        box(0,.009,1.724,.208,.208,.036,hat)
        if not advisor:
            baton((-.246,.028,1.627),(.246,.028,1.627),.026,hat,n=6)
            for e in SIDE:oval(e*.228,.028,1.63,.056,.037,.05,hat,n=5,j=3)
