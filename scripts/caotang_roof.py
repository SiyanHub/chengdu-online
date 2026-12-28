"""Slate tile fields, timber frames, wave crests and modest gable ends.
All profiles are original constructions. Local dimensions are interpreted.
"""
from caotang_site import *

CLAY=28
EARTH_BRICK=27

def coursed(p,f,z,w,d,rise,turn=.24,hip=0.,detailed=1,colour=SLATE):
    """Two profiled tile sheets and a closed underside. The measured eave
    outline remains constant. Set hip to pull the ridge ends inward.
    """
    a,b=w*.5,d*.5
    hip=min(max(0.,hip),a*.58)
    detail=detailed>0
    rib=[i/5 for i in range(-5,6)] if detail else [-1.,-.749,.0,.749,1.]
    if detail:
        count=max(13,round(w/.232))
        samples=[(i+gap,relief) for i in range(count)
                 for gap,relief in ((0.,.047),(.212,.007),(.783,.0))]
        samples.append((count,.047))
        heights=[0.,.193,.421,.64,.821,.935,1.]
    else:
        count=max(8,round(w/1.49))
        samples=[(i,0.) for i in range(count+1)]
        heights=[0.,.362,.71,1.]
    def pos(s,r,t,dz=.0):
        edge=(a-hip*(1-t))
        x=r*edge;y=s*b*t
        horn=max(0.,1-(1-abs(r))*a/max(.6,min(3.1,a*.61)))
        base=z+rise*((1.-t)**1.49)
        return f(x,y,base+turn*horn**2.4*(.39+.61*t*t)+dz)
    for side in SIDES:
        rows=[[pos(side,2*i/count-1,t,dz) for i,dz in samples] for t in heights]
        p.loft(rows,colour,m=CLAY,smooth=True)
        # Eave fascia from the upper tile edge, including scalloped ends.
        ends=rows[-1]
        for u,v in pairs(ends):
            p.q(u,v,move(v,z=-.121),move(u,z=-.121),0x363C3C,m=STONE)
        rim=[pos(side,r,1.,-.146) for r in rib]
        p.strip(rim,.141,.113,0x473128,m=WOOD)
        if detail:
            for k in range(count+1):
                r=2*k/count-1
                v=pos(side,r,1.,-.021)
                out=f(0.,side*.071,0)
                dr=(out[0]-f.x,out[1]-f.y,0)
                p.pipe(v,move(v,*dr),.063,0x535B58,m=CERAMIC,N=6,caps=False)
                tip=move(v,*dr)
                for j in range(6):
                    aa=pi*j/3;bb=aa+pi/3
                    u1=move(tip,.063*f.c*cos(aa),.063*f.s*cos(aa),.063*sin(aa))
                    v1=move(tip,.063*f.c*cos(bb),.063*f.s*cos(bb),.063*sin(bb))
                    p.tri(tip,u1,v1,0x454C4C if j%2==0 else 0x535B59,m=CERAMIC)
        soffit=[[pos(side,r,t,-.141) for r in rib]for t in heights]
        p.loft(soffit,0x4D362A,m=WOOD,smooth=True)
        for k in (-1,1):
            rake=[pos(side,k,t,.069) for t in heights]
            p.strip(rake,.179,.165,RIDGE,m=CLAY)
            p.strip([move(q,z=-.182) for q in rake],.205,.124,0xE2D9BD,m=STONE)
        if detail:
            n=int(w/.563)
            for i in range(1,n):
                r=2*i/n-1
                p.beam(pos(side,r,.506,-.206),pos(side,r,.996,-.199),
                       .091,.129,WOODEN,m=WOOD)
        for t in (.277,.677,.935):
            p.strip([pos(side,r,t,-.245) for r in rib],.128,.154,WALNUT,m=WOOD)
    # Closed rows under both gables and white end faces under the bargeboard.
    for side in SIDES:
        for t0,t1 in pairs(heights):
            m,n=pos(-1,side,t0),pos(-1,side,t1)
            u,v=pos(1,side,t0),pos(1,side,t1)
            if hip>0.:
                if t0==0.:p.tri(m,n,v,colour,m=CLAY)
                else:p.q(m,n,v,u,colour,m=CLAY)
                if t0==0.:p.tri(move(m,z=-.14),move(n,z=-.14),move(v,z=-.14),WALNUT,m=WOOD)
                else:p.q(*(move(x,z=-.14) for x in (m,n,v,u)),WALNUT,m=WOOD)
            else:
                for r,s in ((m,n),(u,v)):
                    p.q(move(r,z=-.108),move(s,z=-.108),at(s,z-.31),at(r,z-.31),PLASTER,m=STONE)
        if hip>0.:
            m,n=pos(-1,side,1.),pos(1,side,1.)
            p.beam(m,n,.146,.213,SLATE,m=CLAY)
    # Raised spine with two fine lines, raking slightly toward its tips.
    for h0,width,height,c in [(.069,.293,.225,0x706F65),(.198,.337,.073,RIDGE),(.268,.209,.095,SLATE)]:
        points=[pos(1,r,0,h0) for r in rib]
        p.strip(points,width,height,c,m=STONE)
    if detailed>1:
        for s in SIDES:
            q=pos(1,s,0,.271)
            def end(u,v,z):return move(q,*(np.array(f(s*u,v,z))-f(0.,0.,0.)))
            for side in SIDES:
                p.q(end(-.354,.088*side,0),end(.109,.088*side,-.093),
                    end(.344,.064*side,.496),end(.052,.072*side,.229),SLATE,m=CLAY)
            p.strip([end(-.617,0,.014),end(-.191,0,.123),end(.079,0,.284),
                     end(.321,0,.519),end(.371,0,.694)],.129,.111,0x595B4D,m=STONE)
            p.ellipsoid(*end(-.268,0,.167),.116,.095,.123,RIDGE,m=STONE,N=7,K=4)

def post(p,f,u,v,z,h,r=.152,colour=WINE):
    x,y=f.xy(u,v)
    p.revolve(x,y,[(z-.023,r*1.68),(z+.107,r*1.68),(z+.167,r*1.343),
                   (z+.21,r*1.4),(z+.34,r*1.099)],0x868277,m=STONE,N=9)
    p.revolve(x,y,[(z+.29,r),(z+h,r*.862)],colour,m=WOOD,N=10,caps=False)
    p.revolve(x,y,[(z+.274,r*1.13),(z+.31,r*1.137)],0x39312B,m=METAL,N=10,caps=False)
    f.plate(p,u,v,z+h-.145,r*2.37,r*2.37,.289,colour)

def bracket(p,f,u,v,z,sign,scale=1.,colour=WOODEN):
    for i in range(3):
        a=scale*(.297+.217*i)
        f.plate(p,u,v+sign*a*.4,z+scale*.092*i,a,.642*a+.12*scale,.126*scale,
                colour if i!=1 else WALNUT)
    for s in SIDES:
        f.beam(p,(u,v,z-.314*scale),(u+s*.539*scale,v,z+.13*scale),.132*scale,
               .096*scale,colour)
    f.beam(p,(u,v,z-.439*scale),(u,v+sign*.633*scale,z+.122*scale),.181*scale,
           .155*scale,colour)
    f.plate(p,u,v+sign*.658*scale,z+.212*scale,.142*scale,.15*scale,.101*scale,TEA)

def lantern(p,f,u,v,z,r=.18,line=.34,colour=0xB73726):
    x,y=f.xy(u,v)
    glow=bulb((1.,.165,.035),.338)
    p.pipe((x,y,z),(x,y,z-line),.012,INK,m=METAL,N=5,caps=False)
    z-=line+r*.73
    p.revolve(x,y,[(z+k*r,b*r)for k,b in [(-.677,.451),(-.487,.823),(0.,1.),
               (.48,.827),(.677,.448)]],colour,glow,LED,N=11,caps=False)
    for sign in SIDES:
        p.revolve(x,y,[(z+sign*.621*r,.441*r),(z+sign*.841*r,.43*r)],GOLD,m=COPPER,N=9)
    p.pipe((x,y,z-.811*r),(x,y,z-1.54*r),.037,BLOOD,m=WEAVE,N=6,r2=.052)

def plaque(p,f,v,z,width,height,txt,back=INK,front=GOLD):
    f.plate(p,0,v,z,width,.164,height,back)
    f.plate(p,0,v-.084,z,width-.078,.026,height-.076,BRONZE)
    f.plate(p,0,v-.105,z,width-.137,.033,height-.126,back)
    f.plaque(p,txt,0,v-.124,z,width*.79,height*.682,front,lit=.116)
    for x in SIDES:
        for y in SIDES:
            p.ellipsoid(*f(x*(width*.5-.145),v-.126,z+y*(height*.5-.111)),
                        .026,.026,.026,GOLD,m=COPPER,N=5,K=3)

def sill(p,f,u,v,z,width,height,style=0,detail=True):
    """Framed panel with solid kickboard, lattice and openwork transom."""
    body=0x433327 if style!=1 else 0x443A33
    glass=0x474941 if style!=2 else 0xB7A07B
    f.plate(p,u,v,z+height*.5,width,.095,height,body)
    casing=0x6F4530 if style==0 else 0x664030
    for side in SIDES:
        f.plate(p,u+side*(width*.5-.043),v-.053,z+height*.5,.078,.083,height,casing)
    y=v-.056
    h=height*.55;t=z+.317*height
    f.plate(p,u,y,t+.5*h,width-.131,.045,h,glass,SHADE,bulb(HONEY,.081))
    for zb in (z+.09,t,t+h,z+height-.042):
        f.plate(p,u,v-.087,zb,width,.071,.081,casing)
    if not detail:return
    r=(width-.143)*.5
    for s in SIDES:
        f.plate(p,u+s*r*.76,y-.043,t+.5*h,.032,.04,h,WOODEN)
    f.plate(p,u,v-.068,z+.17*height,width*.709,.071,height*.149,0x744932)
    for i in (-1,0,1):f.plate(p,u+i*r*.367,y-.071,t+.5*h,.021,.034,h,WOODEN)
    for t0 in (.169,.222,.787,.833):
        f.plate(p,u,y-.056,t+t0*h,width-.138,.032,.023,WOODEN)
    if width>.49:
        for s in SIDES:
            for j in SIDES:
                f.beam(p,(u+s*r*.64,y-.081,t+h*.51),(u,y-.081,t+h*(.51+.154*j)),
                       .031,.029,CHEST)
