"""The vermilion passage and porcelain name wall. The OSM centreline
is continuous. The screen sits to one side, preserving the eastern path.
"""
from caotang_ground import *
from caotang_roof import *

WEST=segment(*FLOWERS[1:3]);EAST=segment(*FLOWERS[2:])
LANE_W=2.021
NAMES=EAST.offset(18.864,-4.127,pi,w=5.687,d=.489)
PETALS=EAST.offset(14.246,0.,pi/2,w=5.626,d=1.685)
VERM=0xA23827
STAMP=0x943227
ROUGE=0xB43E2D
DARK=0x46473F

def parapet(p,f,start,end,side):
    y=LANE_W*side
    intervals=round((end-start)/2.19)
    def slope(u,v,h):return f(u,y+v,grade(*f.xy(u,y))+h)
    def ruled(a,b,r,h,rr,hh,col,m=STONE):
        p.q(slope(a,r,h),slope(a,rr,hh),slope(b,rr,hh),slope(b,r,h),col,m=m)
    # Every cap follows the rise and fall of the path, and turns grey
    # at the foot to separate painted stucco from mossy stone.
    course=[(-.189,-.723),(-.189,.331),(-.171,.374),(-.149,.374),
            (-.149,2.603),(-.231,2.651),(-.231,2.721),(-.343,2.734),
            (-.343,2.801),(0.,2.967),(.0,3.034)]
    colours=[0x66685D,0x807F70,0x696958,VERM,STAMP,0x8F3426,0x6C6459,DARK,0x4E5552,0x696C65]
    for j in range(intervals):
        a=start+(end-start)*j/intervals
        b=start+(end-start)*(j+1)/intervals
        for s in SIDES:
            for i,((r,h),(rr,hh)) in enumerate(pairs(course)):
                m=BRICK if i==0 else 0 if i<=5 else CERAMIC
                ruled(a,b,s*r,h,s*rr,hh,colours[i],m)
        if j==0 or j==intervals-1:
            u=a if j==0 else b
            z=grade(*f.xy(u,y))
            f.plate(p,u,y,z+1.159,.503,.534,3.094,0x9E3325,m=STONE)
            f.plate(p,u,y,z+.052,.591,.621,.733,0x6C706B,m=BRICK)
            f.plate(p,u,y,z+2.728,.629,.707,.141,0x51534A,m=CERAMIC)
        for c in (1,-1):
            for u in np.linspace(a,b,max(2,round((b-a)/.169)),endpoint=False):
                u+=.014
                if c==side and j%2==1:continue
                s=slope(u,.354*c,2.808)
                t=slope(u,.024*c,2.963)
                p.q(move(s,-.014*f.c,-.014*f.s),move(t,-.014*f.c,-.014*f.s),
                    move(t,.029*f.c,.029*f.s,.023),move(s,.029*f.c,.029*f.s,.023),
                    0x6A716D,m=CERAMIC)
        p.beam(slope(a,.0,3.034),slope(b,.0,3.034),.122,.079,0x686B64,m=CERAMIC)

def flower_gate(p):
    f=PETALS;z=grade(*f.xy())+.035
    for s in SIDES:
        u=s*1.712
        for v in (-.311,.311):
            post(p,f,u,v,z-.322,3.887,.163,0x5C3023)
            bracket(p,f,u,v,z+3.151,-1 if v<0 else 1,.794,0x633724)
        f.plate(p,2.192*s,.0,z+1.474,.947,.529,3.736,ROUGE,m=STONE)
        f.plate(p,2.192*s,.0,z+.037,1.012,.627,.736,0x767464,m=BRICK)
        f.plate(p,u,-.507,z+1.623,.269,.089,2.192,INK)
        f.plaque(p,'花学红绸舞' if s>0 else '径开锦里春',u,-.559,z+1.616,
                 .189,1.956,TEA,True,.073)
        f.plate(p,.0,.367*s,z+3.179,5.288,.238,.626,0x622D22)
        f.plate(p,.0,.397*s,z+3.421,5.388,.317,.083,TIMBER_EDGE)
        lantern(p,f,.937*s,.371,z+2.986,.161,.236)
    plaque(p,f,-.657,z+3.132,2.251,.917,'花径',0x302B22,GOLD)
    coursed(p,f,z+3.571,f.w,f.d+.611,.724,.302,.193,1)
    p.luminaire(*f(0,.44,z+2.584),3.918,.408)

TIMBER_EDGE=0x845134
def mosaic(p,f,z):
    # Colour each porcelain shard separately inside the strokes. The font
    # is the project's OFL family, not a traced copy of the inscription.
    rng=p.random
    zc=z+1.683
    colours=(0xF7F2E5,0xA8C3DC,0x4674A2,0x6284AF,0x264876,0x22477A,0xD6DEDB)
    for u,txt in ((.833,'草'),(-.833,'堂')):
        glyph=lettering(txt,1.466,1.548,.012,'serif',756,.0047)
        for vertices,ix in triangulate(glyph):
            p.mesh([f(u+x,-.301,zc+y) for x,y in vertices],ix,0x263D4A,m=WOOD)
        for part in pieces(glyph,.082):
            for vertices,ix in triangulate(part):
                for indices in np.asarray(ix).reshape((-1,3)):
                    pts=vertices[indices]
                    pts=.948*pts+.052*np.mean(pts,axis=0)
                    p.tri(*[f(u+x,-.313,zc+y) for x,y in pts],rng.choice(colours),m=WOOD)

def name_wall(p):
    f=NAMES;z=grade(*f.xy())+.032
    # White inset, vermilion bead, slate frame and a low bamboo rail
    # ahead of the hedge, as in the museum's public view of this wall.
    f.plate(p,0,0,z+1.353,f.w,f.d,3.662,0x535859,m=0)
    f.plate(p,0,-.256,z+1.733,f.w-.691,.071,2.319,0x9F3625,m=0)
    f.plate(p,0,-.281,z+1.741,f.w-.821,.034,2.217,0xEDEDE4,m=0)
    for s in SIDES:
        f.plate(p,s*(f.w*.5-.358),-.277,z+1.736,.067,.069,2.319,0x9D3122)
    f.plate(p,0,0,z+3.186,f.w+.098,.539,.082,0x973329,m=0)
    f.plate(p,0,0,z+3.241,f.w+.191,.627,.073,0x4A514E,m=CERAMIC)
    f.plate(p,0,-.416,z-.086,f.w+.372,1.554,.626,0x454742,m=STONE)
    f.plate(p,0,-.416,z+.214,f.w+.437,1.599,.082,0x686960,m=STONE)
    mosaic(p,f,z)
    for i in range(32):
        u=(i/31-.5)*(f.w-.245)
        h=z+p.random.uniform(.462,.551)
        p.ellipsoid(*f(u,-.64,h),.257,.272,.262,
                    p.random.choice((0x2F552D,0x49763D,0x3B6834)),m=LEAF,N=7,K=3)
        if i%2==0:
            p.ellipsoid(*f(u,-.658,h+.196),.273,.222,.133,0x457538,m=LEAF,N=6,K=3)
    for i in range(31):
        u=(i/30-.5)*(f.w+.053)
        big=i%6==0
        p.pipe(f(u,-1.021,z+.233),f(u,-1.021,z+(.918 if big else .756)),
               .057 if big else .027,0x996C39,m=WOOD,N=7)
        if big:
            for a in (.478,.837):
                p.pipe(f(u,-1.021,z+a),f(u,-1.021,z+a+.019),.062,0xA98254,m=WOOD,N=8)
    p.pipe(f(-f.w*.509,-1.026,z+.748),f(f.w*.509,-1.026,z+.748),.043,0x946638,m=WOOD,N=8)
    for s in SIDES:p.luminaire(*f(s*1.119,-.588,z+2.494),2.619,.471)

def alley(g):
    p=PlaceSite(7301)
    p.section('花径 · 红墙与瓦顶',STONE)
    for s in SIDES:
        parapet(p,WEST,-13.971,13.944,s)
        parapet(p,EAST,-18.827 if s>0 else -19.371,14.163,s)
    flower_gate(p)
    p.section('草堂影壁 · 青花碎瓷镶字',STONE)
    name_wall(p)
    p.done(g,'红墙花径与草堂影壁',[],[museum(55),museum(56),way(486564029)],
           '取地图路径中线和馆方文字，东口门与影壁位置、墙身尺寸及拼瓷字形为示意')
