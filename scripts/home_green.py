"""Lightweight planted balconies. Heights follow the public section.
Leaf volume, pruning, species mix and arrangement are procedural.
"""
from home_site import *

canopy = (0x627649,0x446549,0x6D8554,0x75895D,0x687A4C,0x50603E,0x6B8859,
          0x5B724B,0x758A4C,0x809758,0x66885C,0x4B704D)
rush = (0x9EAD64,0x7B8F4B,0x5C7E4C,0x829C57,0x4D744D,0x648B57)
red = (0xA83E46,0xE66F7F,0xC3625D,0xF4C8AB,0xB47D46)
planting = random.Random(73084)

def bloom(p,x,y,z,w,d,h,c,n=4):
    """Stem and small petals set into the shrub below, never loose confetti."""
    b=planting.uniform(0,2*pi)
    u=x+w*.71*cos(b)
    v=y+d*.62*sin(b)
    p.q((x-.007,y,z),(x+.007,y,z),(u+.014,v,z-.462),(u-.012,v,z-.462),0x476134,m=LEAF)
    for j in range(n+1):
        a=b+j*2*pi/(n+1)
        dx=w*cos(a);dy=d*sin(a)
        p.q((x,y,z-h*.11),(x+.51*dx-.39*dy,y+.54*dy+.35*dx,z+.36*h),
            (x+.88*dx,y+.87*dy,z+h*.813),(x+.52*dx+.42*dy,y+.54*dy-.32*dx,z+.63*h),
            scaled(c,planting.uniform(.87,1.13)),m=LEAF)
    p.tri((x-w*.31,y,z+h*.51),(x+.24*w,y-.15*d,z+.27*h),
          (x+.17*w,y+d*.32,z+.48*h),0xF5AC44,m=LEAF)

def sprig(p,x,y,z,w,d,h,c):
    """Pinpoint leaves breaking up the outer silhouette of a near bush."""
    b=planting.uniform(0,2*pi)
    for j in range(14):
        a=b+j*2.4
        t=planting.uniform(.36,1.23)
        k=planting.uniform(.26,.72)
        dx=w*cos(a)*t;dy=d*sin(a)*t
        p.tri((x+.67*dx,y+.67*dy,z+h*k-.092),
              (x+.74*dx-.162*dy,y+.74*dy+.17*dx,z+.68*h*k),
              (x+dx,y+dy,z+h*k+.092),scaled(c,planting.uniform(.68,1.35)),m=LEAF)

def crown(p,x,y,z,w,d,h,c,n=5,deep=False):
    """A faceted asymmetric crown. Share vertices across each band."""
    a=seed.random()*pi
    split=seed.uniform(-.31,.31)*w
    top=(x+split,y+seed.uniform(-.26,.26)*d,z+h)
    bottom=(x-.53*split,y,z-h*.85)
    ring=[]
    for i in range(n):
        b=a+2*pi*i/n
        ring.append((x+w*cos(b)*seed.uniform(.78,1.21),y+d*sin(b)*seed.uniform(.77,1.21),
                     z+h*seed.uniform(-.4,.32)))
    k=p.extend([top],scaled(c,1.19),BLANK,LEAF)
    p.extend(ring,c,BLANK,LEAF)
    if deep:
        floor_ring=[(x+(u-x)*.83,y+(v-y)*.87,t-h*.41)for u,v,t in ring]
        p.extend(floor_ring,scaled(c,.72),BLANK,LEAF)
    bot=p.extend([bottom],scaled(c,.52),BLANK,LEAF)
    for i in range(n):
        u=k+1+i;v=k+1+(i+1)%n
        p.f.append((k,u,v))
        if deep:
            p.f.extend(((u,u+n,v+n),(u,v+n,v)))
            u+=n;v+=n
        p.f.append((bot,v,u))

def branch(p,x,y,z,h,w,c,full):
    trunk=seed.choice((0x453425,0x514134,0x7E6F57,0x706149))
    a=seed.uniform(-.21,.21);b=seed.uniform(-.18,.18)
    p.pipe((x,y,z),(x+a,y+b,z+.76*h),.046,trunk,m=WOOD,N=5 if full else 3,r2=.025,caps=False)
    crown(p,x+a,y+b,z+.776*h,w*.87,w*.77,.255*h,c,7 if full else 5,full)
    for i in SIDE:
        X=x+i*.49*w;Y=y+.24*w*i
        H=z+h*seed.uniform(.51,.73)
        if full:p.pipe((x+a*.6,y+b*.6,z+h*.391),(X,Y,H),.027,trunk,m=WOOD,N=4,r2=.012,caps=False)
        crown(p,X,Y,H,.58*w,.69*w,.19*h,scaled(c,seed.uniform(.78,1.16)),6 if full else 4,full)
    if full:
        for j in range(7):
            b=j*2.399
            crown(p,x+.762*w*cos(b),y+.765*w*sin(b),z+h*seed.uniform(.54,.9),
                  w*.343,w*.381,w*seed.uniform(.32,.61),scaled(c,seed.uniform(.86,1.31)),5)

def tassel(p,x,y,z,w,h,c,full):
    """Move the irregular edge down and out over the lip of the planting bed."""
    a,b=x-w/2,x+w/2
    if not hasattr(p,'panels'):p.panels=[]
    p.panels.append((len(p.v),0,1))
    f=planting.uniform(.22,.64)
    p.q((a+f*.74*w,y,z-h*.81),(b-f*.72*w,y-.04,z-h),
        (b,y-.08,z),(a,y-.04,z),c,BLANK,23)
    if full:
        for i in range(6):
            u=seed.uniform(a,b)
            l=seed.uniform(.3,1.07)*h
            v=seed.uniform(-.14,.09)
            p.tri((u-.14,y-.04,z),(u+.09,y-.07,z),(u+v,y-.08,z-l),scaled(c,.81),m=LEAF)
            for j in range(4):
                r=seed.random()
                p.tri((u+v*r,y-.08,z-l*r),(u+v*r-.04,y-.12,z-l*r-.132),
                      (u+v*r+seed.uniform(-.115,.115),y-.19,z-l*r-.047),scaled(c,1.16),m=LEAF)

def terrace(p,x,w,d,z,close,concentrated):
    # Two independent vegetation bands. Lighter shrubs trail across the front,
    # while a few larger specimens grow closer to the bearing wall.
    density=seed.uniform(.807,1.28)
    species=seed.choice(canopy)
    # Give selected corner gardens the same animated foliage as the
    # surrounding city. Their anchors follow the projection and floor.
    if close or planting.random()<.46:
        h=planting.uniform(3.536,4.827)
        u=x+planting.uniform(-.318,.318)*w
        p.garden.tree(u,-d*.678,h,planting.uniform(1.328,1.875),
                      planting.choice((0,1,1,2)),z+.24)
    for j in range(2 if w>8.6 else 1):
        off=(.225+.55*j)*w-w*.5 if w>8.6 else seed.uniform(-.244,.244)*w
        px=x+off+seed.uniform(-.053,.053)*w
        py=-d*seed.uniform(.276,.634)
        h=min(4.946,seed.uniform(3.43,4.92)*density)
        branch(p,px,py,z,h,seed.uniform(1.178,2.142),seed.choice(canopy),close)
    shrubs=max(3,round(w/1.514)) if concentrated else 4
    drop=min(5.5,seed.uniform(.53,4.27)*density)
    for j in range(shrubs):
        u=x+((j+seed.uniform(.33,.68))/shrubs-.5)*w
        c=seed.choice(canopy) if seed.random()<.68 else species
        r=w/shrubs*seed.uniform(.412,.972)
        dz=seed.uniform(.694,1.437)*density
        crown(p,u,-d+.552,z+.499+.57*dz,r,seed.uniform(.712,1.558),dz,c,6 if close else 5,close)
        if close:sprig(p,u,-d+.317,z+.493+.57*dz,r,1.326,dz,c)
        if seed.random()>.164 or close:
            a=scaled(seed.choice(rush),.942)
            crown(p,u,-d-.148,z+.531,.952*r,.805,seed.uniform(.662,1.157),a,6 if close else 4)
            tassel(p,u,-d-.232,z+.404,1.682*r,drop*seed.uniform(.32,1.205)+.64,c,close)
        if close and seed.random()<.6:
            a=seed.choice(red)
            for k in range(6):
                bloom(p,u+seed.uniform(-.495,.495),-d-.194,z+seed.uniform(.673,1.14),
                      .104,.087,.083,a,4)
    for side in SIDE:
        if seed.random()>.84 and not close:continue
        u=x+side*(.5*w-.396)
        crown(p,u,-d*.609,z+.745,1.04,d*.421,seed.uniform(.663,1.45),seed.choice(canopy),5,close)
        if seed.random()<.77 or close:
            a=x+side*(w/2+.132)
            if not hasattr(p,'panels'):p.panels=[]
            for j in range(4):
                b=-d*(j+1)/4
                h=seed.uniform(.86,1.34)*(drop+.53)
                p.panels.append((len(p.v),0,1))
                p.q((a,b+d*.071,z-h),(a,b+d*.186,z-.73*h),(a,b+d*.25,z+.42),(a,b,z+.42),
                    seed.choice(canopy),BLANK,23)
        if close:
            for j in range(4):
                crown(p,u,-d*(j+1)*.202,z+.89,.681,.812,.67,seed.choice(rush),5)
