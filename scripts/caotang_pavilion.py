"""Six timber supports, circular thatched eaves and Shaoling's stele."""
from caotang_cottage import *

SHAOLING=Frame(PAV.x,PAV.y,PAV.w,PAV.d,radians(-61.5))
STELE_Z=LEVELS[BEI]
STELE_W=.8
STELE_H=1.75

def dragon(p,f,x,y,z,s):
    """Abstract incised cloud scrolls and a dragon head on each side."""
    c=0xA7A289
    def draw(u,v,d=.0):return f(x+u*s,y-d,z+v)
    path=[(.339,.05),(.327,.123),(.206,.153),(.147,.097),(.237,.046),(.318,.07),
          (.359,.152),(.292,.224),(.202,.216),(.187,.171),(.101,.203),(.083,.151)]
    p.line([draw(*t) for t in path],.012,c,m=STONE,N=5)
    for i in range(3):
        p.line([draw(.182,.201),draw(.129,.211+i*.016),draw(.105,.228+i*.017)],
               .007,0xC3BEB0,m=STONE,N=4)
    p.ellipsoid(*draw(.103,.153,.013),.051,.017,.022,c,m=STONE,N=7,K=3)
    p.ellipsoid(*draw(.11,.16,.027),.01,.011,.009,IVORY,m=STONE,N=5,K=2)
    p.line([draw(.082,.149),draw(.062,.093),draw(.12,.121)],.006,c,m=STONE,N=4)

def stele(p,f,z):
    p.section('少陵草堂 · 碑座与双龙戏珠纹样',STONE)
    for h,w,d,ht,col in ((.082,1.492,.972,.161,0x646762),(.181,1.269,.774,.099,0x959384),
                         (.305,1.118,.684,.183,0x726D62),(.427,1.26,.796,.083,0xA19988)):
        f.plate(p,0,0,z+h,w,d,ht,col,m=STONE)
    t=z+.468
    f.plate(p,0,0,t+STELE_H*.5,STELE_W,.303,STELE_H,0x656960,m=STONE)
    f.plate(p,0,-.153,t+.729,.559,.023,1.398,0x2B403B,m=WOOD)
    # Red edge frame set back behind the incised stone.
    for s in SIDES:
        f.plate(p,s*(STELE_W*.5+.043),0,t+.88,.085,.393,1.921,0x832B29)
        f.plate(p,.0,0,t+.875+s*.922,.968,.396,.107,0x852D23)
    for sign in SIDES:
        f.plate(p,.294*sign,-.166,t+.736,.029,.021,1.463,0xB1A28E,m=STONE)
        f.plate(p,0,-.158,t+.759+.683*sign,.604,.028,.021,0xC4B296,m=STONE)
        f.plate(p,.386*sign,-.163,t+.731,.025,.018,1.457,0xACA394,m=STONE)
        for row in range(4):
            base=t+.058+.342*row
            curlicue=[f(sign*(.342-.024*sin(a)),-.173,base+.331*a/(pi*2))
                      for a in np.linspace(0.,pi*2,11)]
            p.line(curlicue,.009,0xABA492,m=STONE,N=5)
        dragon(p,f,0,-.176,t+1.452,sign)
    p.ellipsoid(*f(0,-.18,t+1.604),.051,.023,.051,TEA,m=STONE,N=7,K=4)
    f.plaque(p,'少陵草堂',0,-.178,t+.76,.269,1.264,IVORY,True,.1,weight=705)

def straw_cone(p,f,z):
    x,y=f.xy();rng=p.random
    def shell(angle,t,u=.0):
        r=.066+1.929*t+.027*sin(8*angle+.4*t)
        h=z+1.75*max(0.,1.-t)**1.291+u+.025*cos(angle*6.0)
        return f(r*cos(angle),r*sin(angle),h)
    for j in range(6):
        a=j*pi/3
        for i in range(5):
            ang=a+i*pi/15.
            p.pipe(shell(ang,.034,-.196),shell(ang,.529,-.216),.048,WALNUT,m=WOOD,N=5)
            p.pipe(shell(ang,.529,-.216),shell(ang,.978,-.218),.045,TIMBER,m=WOOD,N=5)
    for lift,col in ((.0,0x80623C),(-.194,0x644C2D)):
        p.loft([[shell(a,t,lift) for a in np.linspace(.0,pi*2,43)]for t in np.linspace(.0,1.,6)],
               col,m=WOOD,smooth=True)
    for row in range(4):
        sectors=75+row*39
        for i in range(sectors):
            a=2*pi*(i+.316*row+rng.uniform(-.135,.143))/sectors
            m=3.86/sectors
            h=.031+rng.uniform(.013,.041)
            t=(row+1)*.25+rng.uniform(.0,.046)
            top=row*.25
            k=shell(a-m,top,h*.68);l=shell(a+m,top,h*.68)
            s=shell(a-m,t,h);b=shell(a+m,t,h)
            e=shell(a,t+.019,h+.017)
            c=rng.choice(STRAW)
            p.q(k,l,b,s,c,m=WOOD)
            p.tri(e,l,k,scaled(c,rng.uniform(.798,1.103)),m=WOOD)
            p.q(s,e,move(e,z=-.053),move(s,z=-.052),scaled(c,.686),m=WOOD)
            if row==3:
                dh=-rng.uniform(.23,.309)
                p.q(s,b,move(b,z=dh),move(s,z=dh*.93),scaled(c,.711),m=WOOD)
                p.tri(b,s,move(e,z=dh-.041),scaled(c,.633),m=WOOD)
    for angle in np.linspace(.0,2*pi,12,endpoint=False):
        p.line([shell(angle,t,.103) for t in (.066,.291,.573,.796,.987)],
               .021,0x816135,m=WOOD,N=5)
    p.revolve(x,y,[(z+h,r)for h,r in ((1.481,.402),(1.669,.294),(1.844,.189),(1.926,.09),
               (2.054,.079),(2.151,.026))],0x74542C,m=WOOD,N=12)
    for h,r in ((1.714,.302),(1.853,.204),(1.970,.106)):
        p.revolve(x,y,[(z+h,r),(z+h+.029,r*.971)],0x58371D,m=WOOD,N=10)

def pavilion(g):
    p=PlaceSite(1734);f=SHAOLING;z=STELE_Z
    x,y=f.xy()
    p.section('少陵草堂碑亭 · 环阶与六角木架',STONE)
    for r,h,col in ((2.339,-.292,0x807D71),(2.041,-.149,0x8B887B),(1.744,0.,0xA6A18E)):
        p.revolve(x,y,[(z+h-.608,r-.029),(z+h-.051,r-.027),(z+h-.046,r),(z+h,r)],
                  col,m=STONE,N=30,smooth=False)
    points=[(1.449*cos(a),1.449*sin(a))for a in np.linspace(0,2*pi,6,endpoint=False)]
    for i,((u,v),(a,b)) in enumerate(ring(points)):
        px,py=f.xy(u,v)
        p.revolve(px,py,[(z-.003,.213),(z+.088,.212),(z+.151,.178),(z+.222,.144)],
                  0x746E61,m=STONE,N=8)
        crooked=[f(u,v,z+.201),f(u*.981,v*1.024,z+.96),f(u*.972,v*.995,z+1.691),
                  f(u,v,z+2.418)]
        p.line(crooked,.107,0x642925,m=WOOD,N=8)
        for s in SIDES:
            j=(i+s)%6
            dx,dy=points[j]
            f.beam(p,(u,v,z+1.811),(.712*u+.288*dx,.712*v+.288*dy,z+2.29),
                   .096,.088,0x563823)
        f.beam(p,(u,v,z+2.325),(a,b,z+2.325),.169,.173,0x462D20)
        f.beam(p,(u,v,z+2.271),(u*1.296,v*1.296,z+2.395),.091,.114,0x55381C)
        # A stepped lattice console between the upright and roof beams.
        side=segment(f.xy(u,v),f.xy(a,b))
        for s in SIDES:
            for j in range(3):
                q=s*(side.w*.5-.156-.146*j)
                yy=z+1.977+.102*j
                side.plate(p,q,0.,yy,.181,.044,.024,0x772625)
                side.plate(p,q,0.,yy+.201,.181,.044,.023,0x772625)
                side.plate(p,q+.091*s,0.,yy+.094,.024,.044,.211,0x772625)
                side.plate(p,q-.091*s,0.,yy+.094,.024,.044,.211,0x772625)
        # Curved timber benches span five sides. Keep the axial bay free.
        if i!=4:
            side.plate(p,0.,.026,z+.412,side.w+.062,.404,.081,0x672528)
            side.plate(p,0.,-.29,z+.894,side.w+.262,.112,.061,0x72302B)
            for v0 in (-1,1):
                side.plate(p,.457*v0,.071,z+.21,.093,.195,.431,0x602623)
            for j in range(7):
                xx=(j-3)*.186
                side.plate(p,xx,.088,z+.193,.039,.036,.386,0x632324)
                a1=(xx,-.098,z+.451)
                for v0,h0 in [(-.179,.569),(-.214,.749),(-.289,.889)]:
                    b1=(xx,v0,z+h0)
                    side.beam(p,a1,b1,.043,.046,0x742A28)
                    a1=b1
    stele(p,f,z)
    p.section('少陵草堂碑亭 · 六角圆檐压草',WOOD)
    straw_cone(p,f,z+2.571)
    p.luminaire(*f(0,-.981,z+2.157),3.214,.489)
    p.done(g,'少陵草堂碑亭',[BEI],[museum(53),MAP],
           '按官网约一米七五乘零点八米碑身，六角木柱和圆檐茅顶，龙纹与碑文采用原创简化线刻',
           monument=[STELE_W,STELE_H])
