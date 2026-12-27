"""Non-branded street merchandise and hardware. Only the public-facing
side of a shop is drawn, with the pedestrian through-line kept unobstructed.
"""
from home_green import *

# The shop type is a visual suggestion. No real retailer is identified.
CHERRY = 0xB23C35
HONEY = 0xD29751
LEMON = 0xD8AE57
SPRUCE = 0x45654B
BEAN = 0x70442B
ALUMINUM = 0xA1ABA8

def blade(p,x,y,z,label,hue):
    # Small projecting two-sided blade. Cantilever stays over the shop edge.
    p.block(x,y-.511,z+.455,.074,1.074,.095,GRAPHITE,m=METAL)
    p.block(x,y-.787,z,.086,.81,.768,BRONZE,m=COPPER)
    for s in SIDE:
        q=p.turn(x+s*.045,y-.786,s*pi/2)
        face(q,0,0,z,.754,.717,hue,bulb(WARM,.028),WOOD)
        ink(q,label,0,-.008,z,.487,.515,0xF8E7C4,.823,True)
        p.put(q)

def score(p,x,y,z,w,h,hue):
    # Chalk rule, not a legible price or an operating-hours notice.
    face(p,x,y,z,w,h,hue,m=WOOD)
    for i in range(4):
        a=.56+.294*(i%3)*.5
        face(p,x-w*.25*(1-a),y-.002,z+h*(.23-i*.168),w*a,.0082,0xE8CC97,m=WOOD)

def fruit(p,x,y,z,col):
    # Slightly irregular, shared-vertex pear/apple mesh.
    w=planting.uniform(.049,.068)
    v=[(x,y,z+w*1.537),(x,y,z-.34*w)]
    for i in range(5):
        a=1.257*i
        v.append((x+w*cos(a),y+w*sin(a),z+w*.702))
    k=p.extend(v,col,BLANK,LEAF)
    for i in range(5):
        a=k+2+i;b=k+2+(i+1)%5
        p.f.extend(((k,a,b),(k+1,b,a)))
    p.tri((x,y,z+w*1.287),(x+.036,y-.031,z+w*1.72),(x+.053,y,z+w*1.682),SPRUCE,m=LEAF)

def crate(p,x,y,z,style):
    p.block(x,y,z+.335,.773,.879,.684,BEAN,m=WOOD)
    p.block(x,y,z+.704,.82,.903,.13,0xBD864B,m=WOOD)
    for k in range(6):
        p.block(x,y-.451,z+.083+k*.106,.781,.022,.092,scaled(HONEY,.793-.032*(k%3)),m=WOOD)
    for side in SIDE:
        p.block(x+side*.369,y-.454,z+.386,.059,.052,.702,HONEY,m=WOOD)
        p.block(x+side*.396,y,z+.81,.034,.902,.126,0xAE8243,m=WOOD)
        p.block(x,y+side*.423,z+.804,.798,.042,.11,HONEY,m=WOOD)
    palette=((CHERRY,0xD56037,0xC64223),(0xBFC352,0xB2AE3C,0x89A148),
             (0xDB7D22,0xE99939,0xC37D25))
    for i in range(5):
        for j in range(5):
            fruit(p,x+(i-2)*.137,y+(j-2)*.144,z+.803,
                  planting.choice(palette[style%3]))
    p.block(x-.12,y-.463,z+.726,.302,.025,.131,GRAPHITE,m=WOOD)
    score(p,x-.12,y-.478,z+.729,.25,.095,DARK)

def shelf(p,x,y,z,style):
    # A small street counter or a shaded window display.
    p.block(x,y,z+.408,1.446,.753,.791,BEAN,m=WOOD)
    for i in range(12):
        p.block(x+(i-5.5)*.119,y-.379,z+.442,.105,.046,.704,0x976744,m=WOOD)
    p.block(x,y,z+.803,1.524,.856,.086,PARCHMENT,m=MARBLE)
    for j in range(2):
        h=z+.861+j*.347
        p.block(x,y,h,1.331,.682,.041,DARK,m=METAL)
        for i in range(6):
            u=x+(i-2.5)*.192
            if style:
                p.block(u,y,h+.132,.155,.298,.236,scaled(HONEY,.839+.145*(i%3)),m=WEAVE)
                p.block(u,y,h+.179,.168,.315,.036,CHERRY,m=WEAVE)
                p.block(u,y-.158,h+.143,.074,.016,.097,0xE2D2A8,m=WEAVE)
            else:
                p.revolve(u,y-.185,[(h+.026,.062),(h+.085,.079),(h+.126,.062),(h+.152,.019)],
                          scaled(HONEY,.876+.085*(i%3)),m=WOOD,N=7)
                p.block(u,y+.116,h+.07,.148,.256,.097,scaled(BEAN,1.25),m=WOOD)
    for s in SIDE:
        for t in SIDE:p.block(x+s*.651,y+t*.319,z+1.191,.032,.033,.728,SIGN_C,m=METAL)
    p.block(x,y,z+1.578,1.401,.711,.087,BEAN,m=WOOD)
    p.block(x,y-.354,z+1.545,1.336,.024,.06,PARCHMENT,bulb(WARM,.78),LED)

SIGN_C = 0x997C54
def menu(p,x,y,z):
    for s in SIDE:
        p.beam((x+s*.289,y-.338,z),(x+s*.289,y+.062,z+1.032),.039,.055,BEAN,m=WOOD)
        p.beam((x+s*.289,y+.368,z),(x+s*.289,y+.067,z+1.032),.039,.05,BEAN,m=WOOD)
    p.block(x,y-.141,z+.601,.652,.055,.833,BRONZE,m=WOOD)
    score(p,x,y-.171,z+.585,.582,.759,0x294036)
    p.block(x,y-.164,z+1.029,.692,.069,.052,HONEY,m=WOOD)
    p.block(x,y-.206,z+.194,.69,.146,.056,0x96633A,m=WOOD)

def cooled(p,x,y,z):
    p.block(x,y,z+.991,.967,.793,1.973,0xDDDCD4,m=METAL)
    face(p,x,y-.401,z+1.018,.873,1.566,0x343F44,m=GLASS)
    for i in range(5):
        u=z+.335+i*.282
        p.block(x,y-.404,u,.814,.064,.034,ALUMINUM,m=METAL)
        for j in range(8):
            a=x+.095*(j-3.5)
            hue=(CHERRY,0x5EA89C,0xBDB553,0x536FAB,0xC89043)[(i+j//4)%5]
            p.block(a,y-.448,u+.116,.072,.068,.185,hue,bulb(COLD,.042),METAL)
            p.block(a,y-.448,u+.119,.076,.078,.039,DOVE,m=METAL)
    p.block(x,y-.469,z+.983,.05,.033,1.446,ALUMINUM,m=METAL)
    p.block(x,y-.421,z+1.867,.881,.048,.151,0xA5CBDF,bulb(COLD,.312),LED)
    for i in range(4):
        face(p,x,y-.402,z+.061+.043*i,.804,.023,DARK,m=METAL)

def terracotta(p,x,y,z,style):
    hue=(BEAN,0x8C6151,0xAE7459)[style%3]
    h=.547 if style%2 else .368
    p.revolve(x,y,[(z,.149),(z+.049,.168),(z+h-.097,.218),
                     (z+h-.065,.241),(z+h,.246)],hue,m=STONE,N=9)
    p.revolve(x,y,[(z+h,.217),(z+h+.003,.206)],0x4F3423,m=STONE,N=9)
    for i in range(14):
        a=2.389*i
        d=planting.uniform(.162,.322)
        u=cos(a);v=sin(a)
        height=h+planting.uniform(.272,.576)
        c=planting.choice(canopy)
        p.tri((x,y,z+h),(x+d*u-.11*v,y+d*v+.113*u,z+height-.076),
              (x+1.437*d*u,y+1.437*d*v,z+height),c,m=LEAF)
        p.tri((x,y,z+h),(x+d*u+.084*v,y+d*v-.091*u,z+height-.095),
              (x+1.437*d*u,y+1.437*d*v,z+height),scaled(c,.817),m=LEAF)
    if style%3:
        col=planting.choice(red)
        for i in range(8):
            a=i*2.4
            bloom(p,x+cos(a)*.212,y+sin(a)*.211,z+h+.429,.082,.079,.074,col)

def shade_details(p,x,y,w,h,i,label,hue):
    left=x-w*.5+.806
    right=x+w*.5-.933
    if i%3!=1:
        blade(p,left,y,3.289,label[0],hue)
    if i%4==2:
        # Compact heat-exchanger bay at the top of the second floor.
        p.block(right-.128,y-.286,5.014,1.096,.571,.802,0xC5C7C0,m=METAL)
        face(p,right-.128,y-.581,5.021,1.065,.76,0xC7C9C4,m=16,uv=True)
        for s in SIDE:
            p.block(right-.128+s*.431,y-.241,4.534,.073,.799,.131,DARK,m=METAL)
        p.pipe((right+.458,y-.146,4.37),(right+.458,y-.146,7.38),.037,DOVE,m=METAL,N=6)
    # Keep both door leaves and a continuous strip next to the curb clear.
    if label in ('果蔬','鲜果'):
        for j in range(3):
            u=left+.093+j*.846
            crate(p,u,y-1.141,p.surface(u,y-1.141)+.17,i+j)
        p.luminaire(left+.946,y-1.46,2.547,4.4,.39)
    elif label in ('烘焙','茶铺','咖啡','面包','甜品','茶社','早餐'):
        u=left+.552
        shelf(p,u,y-.842,p.surface(u,y-.842)+.17,label in ('茶铺','茶社','咖啡'))
        menu(p,right-.326,y-1.398,p.surface(right-.326,y-1.398)+.168)
    elif label in ('便利店','鲜花','花店'):
        if label=='便利店':cooled(p,left+.072,y-.735,p.surface(left+.072,y-.735)+.17)
        else:
            for j in range(5):
                u=left+.67*(j%3)
                v=y-.814-j//3*.718
                terracotta(p,u,v,p.surface(u,v)+.171,i+j)
    elif i%2==1:
        menu(p,left+.296,y-.974,p.surface(left+.296,y-.974)+.172)
    if i%4 in (0,1):
        terracotta(p,right+.302,y-.769,p.surface(right+.302,y-.769)+.172,i)
