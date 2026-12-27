"""Envelopes, two-storey garden stacks, and public-side tower entries.

All units remain closed. No apartment plans, household information, visits
to interiors or non-public routes are represented.
"""
from home_green import *

# x and y are the facade setbacks from the mapped outer box. The planted
# shelves return to that box. Narrower buildings have two main garden faces.
SETBACKS = ((5.24,5.24),(1.29,4.34),(4.88,5.62),(5.19,5.89),
            (4.57,5.41),(1.64,4.52),(5.16,5.25),(4.83,4.94))
# Orient the sheltered house doors towards the public planting and paths.
DOORS = (1,1,0,0,1,2,3,3)
glazing=(0x58737B,0x4B6672,0x587377,0x64777B,0x607579,0x3D5361)
stucco=(0xDDD9CF,0xD7D4CB,0xE2DDD1,0xD2CEC1,0xE4DFD6)
slab=(0xDDDBD4,0xDBD6CE,0xE6E4DB,0xF2F0E9)

def parapet(p,x,y,z,w,d,h,c):
    for s in SIDE:
        p.block(x,y+s*(d/2-.07),z+h*.5,w,.14,h,c,m=STONE)
        p.block(x+s*(w/2-.07),y,z+h*.5,.14,d-.28,h,c,m=STONE)

def headhouse(p,w,d,idx):
    p.section('屋面 · 浅色女儿墙和设备间',STONE)
    p.block(0,0,ROOF,w+.476,d+.476,.26,PUTTY)
    parapet(p,0,0,ROOF+.121,w+.29,d+.29,1.138,PARCHMENT)
    p.block(.5,.31,ROOF+1.93,10,7.13,3.78,DOVE)
    p.block(1.13,.15,ROOF+4.29,6.52,4.16,1.48,PUTTY)
    p.block(1.13,.15,ROOF+5.11,6.91,4.65,.226,PARCHMENT)
    p.block(.5,.31,ROOF+3.849,10.76,7.97,.18,WHITE)
    p.block(-2.13,-3.27,ROOF+1.31,1.65,.265,2.43,LAVA)
    for i in range(7):
        p.block(2.32,-3.32,ROOF+1.21+.173*i,3.68,.156,.12,GRAPHITE,m=METAL)
    for k in SIDE:
        p.block(k*(w/2-2.57),1.3,ROOF+.72,2.07,3.62,1.32,PUTTY)
        for y in (.579,1.952):p.revolve(k*(w/2-2.57),y,[(ROOF+1.38,.61),(ROOF+1.62,.61)],
                                         DARK,m=METAL,N=8)
        for j in range(6):
            p.block(k*(w/2-.34),k*(d/2-.56-j*.52),ROOF+1.74,1.49,.123,.248,PARCHMENT)
        for j in [0,3]:
            p.block(k*(w/2-.34),k*(d/2-.43-j),ROOF+.978,1.16,.18,1.51,PARCHMENT)
    p.pipe((1,1,ROOF+5.15),(1,1,ROOF+7.29),.048,GRAPHITE,m=METAL,N=5,caps=False)
    p.revolve(1,1,[(ROOF+7.22,.089),(ROOF+7.46,.069)],0xD74634,
              bulb((1,.042,.008),1.79),LED,N=6)

def residential_glass(p,x,z,w,h,close,bay):
    bright=seed.random()<.294
    light=bulb(WARM if seed.random()<.853 else COLD,seed.uniform(.19,.796)) if bright else BLANK
    glass=seed.choice(glazing)
    y=-.42 if bay else -.079
    if bay:
        front(p,x,0,z,w+.261,.4,h+.262,PUTTY,m=STONE)
    if close:
        face(p,x,y+.019,z,w+.129,h+.126,DARK,m=METAL)
        p.block(x,y-.018,z-h*.5-.036,w+.182,.163,.078,DOVE,m=MARBLE)
        p.block(x,y-.011,z+h*.5+.05,w+.151,.175,.06,SEPIA,m=METAL)
    face(p,x,y,z,w,h,glass,light,19 if w>2.33 else 18,True)

def planting_slab(p,x,z,w,d,close,dense):
    # Outdoor soil pit, deep downstand, capping, and dark balustrade.
    color=seed.choice(slab)
    p.block(x,-d/2,z-.324,w,d,.631,color,m=STONE)
    p.block(x,-d*.5,z-.072,w+.192,d+.104,.124,PARCHMENT,m=MARBLE)
    if close or planting.random()<.47:
        # Shielded, recessed downlights on the underside of selected bays.
        for side in SIDE:
            u=x+side*.216*w
            y=-d+.536
            p.q((u-.227,y-.033,z-.647),(u+.227,y-.033,z-.647),
                (u+.227,y+.033,z-.647),(u-.227,y+.033,z-.647),
                BEIGE,bulb(WARM,.562 if close else .225),LED)
    for s in SIDE:
        p.block(x+s*(w/2-.65),-d/2,z-.661,.226,d,.128,BEIGE,m=STONE)
    y=-d+.053
    face(p,x,y-.14,z+.546,w-.17,1.078,GRAPHITE,m=20,uv=True)
    p.block(x,y-.128,z+1.114,w+.082,.085,.082,GRAPHITE,m=METAL)
    if close:
        face(p,x,y-.14,z-.37,w,.14,scaled(color,.827),m=22)
        p.block(x,-d+.614,z+.136,w-.214,.91,.312,LAVA,m=STONE)
        p.block(x,-d+.614,z+.294,w-.532,.75,.033,0x543E2E,m=STONE)
        for u in np.linspace(-w/2+.083,w/2-.083,6):
            p.block(x+u,y-.11,z+.53,.049,.066,1.096,GRAPHITE,m=METAL)
    for s in SIDE:
        u=x+s*(w/2-.038)
        if not hasattr(p,'panels'):p.panels=[]
        p.panels.append((len(p.v),0,1))
        p.q((u,-d,z),(u,0,z),(u,0,z+1.079),(u,-d,z+1.079),GRAPHITE,m=20)
        p.block(u,-d*.5,z+1.114,.075,d,.089,GRAPHITE,m=METAL)
    terrace(p,x,w,d,z,close,dense)

def wall(p,width,d,side,idx):
    p.section('住宅外立面 · 凹窗、边柱和竖向分缝',STONE)
    narrow=idx in (1,5)
    garden=not narrow or side%2==0
    service=narrow and side%2==1
    span=ROOF-POD
    count=max(3,round(width/3.754))
    bay=width/count
    for i in range(count+1):
        x=-width/2+i*bay
        if i in (0,count):
            p.block(x,-.125,POD+span*.5,.374,.31,span+.17,PARCHMENT)
        else:
            if i%3==1:
                face(p,x,-.023,POD+span/2,.56,span,BEIGE,m=22)
            p.block(x,-.079,POD+span/2,.186,.155,span,DOVE)
    if service:
        front(p,.0,0,POD+span/2,2.165,.531,span+.098,0xAEA28C)
        face(p,0,-.541,POD+span/2,1.085,span,SEPIA,m=22)
    for j in range(28):
        z=POD+j*FLOOR
        close=j<3
        # A few bays open onto a terrace. The remaining windows sit above
        # solid sills. Upper windows retain their individual mullions by UV.
        for k in range(count):
            if service and k==count//2:
                face(p,0,-.558,z+1.62,.716,1.876,0x48535D,m=17,uv=True)
                continue
            x=(k+.5)*bay-width/2
            kind=(k+side+idx)%4
            height=2.51 if garden and kind in (1,2) else 1.959
            residential_glass(p,x,z+2.841-height/2,bay*(.765 if kind!=0 else .623),height,close,
                              kind==0 and j%2==0)
        p.block(0,-.074,z-.051,width+.29,.167,.194,DOVE if j%2 else PARCHMENT,m=STONE)
        if garden:
            sign=1 if (j+idx)%2 else -1
            if idx==1:
                # The long thin footprint admits only two opposing stacks.
                # Each stack has two alternating garden bays along its length.
                for u in (-.25,.25):
                    planting_slab(p,width*(u+sign*.122),z,width*.244,d,close,j<13)
            else:
                wid=width*((.57,.52,.475,.493,.513,.526,.57,.637)[idx])
                cx=sign*width*.258
                planting_slab(p,cx,z,wid,d,close,j<13 or side%2==0)
    p.block(0,-.16,ROOF-.114,width+.44,.432,.298,WHITE)
    # Shallow rooftop sun shades over the final balcony tier.
    if garden:
        for i in np.linspace(-width*.46,width*.46,16):
            p.block(i,-.294*d,ROOF+.172,.11,d*.621,.182,PARCHMENT)
        p.block(0,-.561*d,ROOF+.026,width-.774,.158,.217,BEIGE)

def lobby(p,w,entry):
    p.section('架空层 · 雨棚与住宅外门',MARBLE)
    mid=(POD+BASE)/2
    count=max(3,round(w/3.52))
    if entry and count%2==0:count-=1
    bay=w/count
    for i in range(count):
        x=(i+.5)*bay-w/2
        if entry and i==count//2:continue
        p.block(x,-.129,mid,bay-.091,.267,POD-BASE-.13,0x957F6D,m=STONE)
        for level in range(2):
            z=BASE+1.974+level*3.394
            face(p,x,-.293,z,bay-.451,2.637,0x5F7B82,bulb(WARM,.053),GLASS)
            p.block(x,-.344,z,.054,.053,2.654,BRONZE,m=METAL)
            p.block(x,-.34,z+.827,bay-.385,.058,.062,BRONZE,m=METAL)
    if not entry:return
    for s in SIDE:
        p.block(s*1.887,-.246,BASE+2.069,.521,.658,4.215,PUTTY)
        p.block(s*1.887,-.609,BASE+2.154,.186,.088,1.88,BRONZE,m=METAL)
        face(p,s*1.887,-.661,BASE+2.154,.084,1.56,PARCHMENT,bulb(WARM,.913),LED)
        for k in (0,1):
            x=s*(.4+k*.8)
            face(p,x,-.138,BASE+1.292,.779,2.573,0x455860,bulb(WARM,.115),GLASS)
        p.block(s*.807,-.169,BASE+1.303,.059,.134,2.63,BRONZE,m=METAL)
        p.block(s*.126,-.242,BASE+1.242,.034,.11,.801,GILT,m=METAL)
    p.block(0,-.17,BASE+2.632,3.27,.242,.126,BRONZE,m=METAL)
    front(p,0,-.16,BASE+3.012,3.49,.345,.635,SEPIA,m=WOOD)
    ink(p,'七一城市森林花园',0,-.512,BASE+3.015,2.682,.254,WHITE,.7)
    p.block(0,-1.596,BASE+3.51,5.75,3.395,.339,BRONZE,m=METAL)
    p.block(0,-1.65,BASE+3.684,5.91,3.49,.082,DOVE)
    p.block(0,-3.31,BASE+3.505,5.281,.052,.062,WHITE,bulb(WARM,1.094),LED)
    p.block(0,-1.43,BASE+.027,5.02,2.861,.054,LAVA)
    p.luminaire(0,-1.91,BASE+3.23,6.4,.677)

def tower(g,i):
    x,y,a,w,d=frame(i)
    p=Plot(x,y,a)
    dx,dy=SETBACKS[i]
    u,v=w-2*dx,d-2*dy
    p.section('住宅楼 · 结构体量',STONE)
    p.block(0,0,(POD+ROOF)/2,u,v,ROOF-POD,stucco[i%len(stucco)],m=22)
    p.block(0,0,POD-.558,u+2.122,v+2.122,.944,BEIGE)
    p.block(0,0,POD-1.022,u+2.395,v+2.395,.139,WHITE)
    p.block(0,0,POD-1.232,u+2.175,v+2.175,.307,SEPIA,m=WOOD)
    # Pull in the ground enclosure. Columns mark the common open gallery.
    p.block(0,0,(POD-1.1)/2,u-3.34,v-3.34,POD+1.1,LAVA)
    for s in SIDE:
        for r in SIDE:
            px=s*(u/2+.48);py=r*(v/2+.48)
            p.block(px,py,POD/2-.47,.806,.806,POD-.13,PUTTY)
            p.block(px,py,BASE+.182,.977,.977,.364,LAVA)
            p.block(px,py,POD-1.522,1.074,1.074,.412,BEIGE)
    for side,(width,depth,garden) in enumerate(((u,v,dy),(v,u,dx),(u,v,dy),(v,u,dx))):
        ang=side*pi/2
        r=p.turn(depth/2*sin(ang),-depth/2*cos(ang),ang)
        wall(r,width,garden,side,i)
        q=r.turn(0,1.67)
        lobby(q,width-3.34,side==DOORS[i])
        r.put(q)
        p.put(r)
    headhouse(p,u,v,i)
    oid='w'+str(847733350+i)
    return p.finish(g,'七一城市森林花园 · '+NAMES[i]+'住宅',oid,[oid],
        '原始地图给出楼体包络。按约 30 层、住宅层高约 3.2 米及两层基座推算屋面。'+
        '错层庭院、窗位和绿植根据设计资料与公开外景概括，具体楼号及高度未获竣工资料核实。',
        ['https://www.openstreetmap.org/way/'+oid[1:],DRAW,ARCH,STUDY,RISE,PHOTO],
        area=AREAS[i],levels=30,use='apartments',span=round(ROOF,2),estimated=True,
        parapet_m=round(ROOF+1.259,2),outline=FOOTPRINTS[i])

if __name__=='__main__':
    for i in range(8):
        g=GLB()
        print(i,tower(g,i),'triangles')
