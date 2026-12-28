"""Tiled hip returns at the two irregular peripheral roof plans."""
from caotang_roof import *

UNEVEN={486576165,1283559855}

def rim(roof,delta):
    return roof.buffer(-delta,join_style='mitre',mitre_limit=2.5)

def compound_roof(p,roof,z,rise=.477):
    """Facet the irregular eaves at constant distances from their edge.
    Levels reconnect across narrow valleys and split around the courtyard.
    """
    boundary=roof.boundary
    def xyz(v):
        d=boundary.distance(sh.Point(*v))
        return v[0],v[1],z+rise*(d+.042*d*d)
    i=0;prev=roof
    while not prev.is_empty:
        i+=1
        new=rim(roof,i*.697)
        band=prev.difference(new)
        for vertices,indices in triangulate(band):
            p.mesh([xyz(v)for v in vertices],indices,SLATE,m=CLAY)
        if new.is_empty or new.area<1.5:
            if not new.is_empty:
                for vertices,indices in triangulate(new):
                    p.mesh([xyz(v)for v in vertices],indices,SLATE,m=CLAY)
            break
        prev=new
    for a,b in ring(list(roof.exterior.coords)[:-1]):
        p.beam(at(a,z),at(b,z),.137,.129,0x3F4744,m=CLAY)
        p.beam(at(a,z-.138),at(b,z-.138),.184,.116,0xDECCA6,m=STONE)
        n=max(1,round(dist(a,b)/.412))
        for j in range(n):
            u=lerp(a,b,j/n)
            v=lerp(a,b,(j+.5)/n)
            p.beam(at(u,z+.033),at(v,z+.033),.063,.093,0x525C57,m=CLAY)
    p.extrude(roof,z-.213,z-.213,0x493223,m=WOOD)

def irregular(p,k):
    poly=sh.Polygon(BUILDINGS[k][1])
    z=LEVELS[k];h=4.206 if k==486576165 else 5.621
    foot=rim(poly,.321);plinth=rim(poly,.991)
    p.extrude(foot,z-3.304,z,BASEMENT,m=BRICK)
    p.extrude(plinth,z,z+h-.187,PLASTER,m=0)
    seq=list(plinth.exterior.coords)[:-1]
    for a,b in ring(seq):
        f=segment(a,b)
        if not plinth.contains(sh.Point(*f.xy(0,.121))):f=f.offset(a=pi)
        f.plate(p,0.,-.02,z+.369,f.w+.051,.149,.748,0x6B7068,m=BRICK)
        f.plate(p,0.,-.036,z+h-.254,f.w+.074,.211,.337,0x5A3726)
        if f.w<1.211:continue
        n=max(1,round(f.w/3.912))
        for i in range(n):
            u=f.w*((i+.5)/n-.5);w=f.w/n*.617
            f.plate(p,u,-.033,z+h*.517,w,.174,h*.473,0x774328)
            f.plate(p,u,-.162,z+h*.525,w*.831,.107,h*.341,0x483E2F)
            for t in range(5):
                f.plate(p,u+(t-2)*w*.147,-.217,z+h*.533,.067,.039,h*.376,0x8F583B)
            x=u+f.w/n*.481
            p.pipe(f(x,-.122,z),f(x,-.122,z+h-.216),.129,0x6A3020,m=WOOD,N=6,caps=False)
    compound_roof(p,poly,z+h)

def portico(p,k):
    """Pick up the semicircular bay at the end of the east link."""
    pts=BUILDINGS[k][1]
    poly=sh.Polygon([*pts[:5],pts[-1]])
    z=LEVELS[k];eave=z+3.673
    p.extrude(poly.buffer(-.23),z-1.691,z-.059,0x797D72,m=BRICK)
    p.extrude(poly.buffer(-.138),z-.061,z,ROCK,m=STONE)
    for x,y in pts[:4]:
        p.revolve(x,y,[(z,.226),(z+.196,.206)],ROCK,m=STONE,N=7)
        p.pipe((x,y,z+.182),(x,y,eave-.129),.127,0x6D3229,m=WOOD,N=8)
    compound_roof(p,poly,eave,.457)
