"""Public landscape study. OSM outlines and existing tree anchors are fixed.

The three garden footprints come from the numbered wings. Paths, lights,
pergola, seating and planted borders are game scenery, not survey evidence.
"""
from resblock_street import *

# E/N in project metres. Shared route through the west opening and the
# three yards. No geometry changes to city streets or individual homes.
SPINE=[GATE,(4960,-923),(4961.4,-906),(4962,-887),(4974,-879),(5016,-878),
       (5046,-882),(5067,-882),(5089,-880),(5096,-869),(5123,-865),(5162,-865),
       (5195,-869),(5199,-887),(5190,-911),(5183,-929),(5183,-968),(5157,-970)]
YARDS={7:(5048,-853,10.4),8:(5162,-843,16.9),11:(5183,-929,12.3)}
BRANCHES={
 7:[[(4974,-879),(4981,-854),(4993,-818),(4997,-804),(5033,-804),(5048,-815),
     (5055,-827),(5048,-853),(5046,-882)],[(5048,-853),(5023,-860),(5016,-878)]],
 8:[[(5072,-803),(5121,-803),(5185,-805),(5191,-826),(5195,-869)],
    [(5191,-826),(5162,-843),(5162,-865)],[(5096,-869),(5102,-830),(5121,-803)],
    [(5102,-830),(5134,-836),(5162,-843)],[(5162,-843),(5146,-817),(5121,-803)]],
 11:[[(5190,-911),(5156,-918),(5117,-929),(5115,-968),(5157,-970)],
     [(5156,-918),(5152,-946),(5157,-970)],[(5115,-946),(5152,-946),(5183,-929)]]}
ALL_WALLS=sh.union_all([tile(j)for j in NUMBERS])
STEMS=sh.MultiPoint([(x,y)for _,x,y in SITE['trees']]).buffer(.911,quad_segs=5)
FOOTWAYS=shape(ONE,BLOCK,True).buffer(-.71).difference(ALL_WALLS.buffer(.032))
def pavers(p,region,h,tone,material=55):
 # Split the paving along the same DEM diagonals as the ground mesh. This
 # avoids sinking into the surface or floating across a previous grade.
 if region.is_empty:return
 left,bot,right,top=region.bounds
 for x in range(math.floor(left/32)*32,math.ceil(right/32)*32,32):
  for y in range(math.floor(bot/32)*32,math.ceil(top/32)*32,32):
   for end in [(x,y+32),(x+32,y)]:
    cell=Polygon([(x,y),(x+32,y+32),end])
    if not region.intersects(cell):continue
    shape0=region.intersection(cell)
    for part in sh.get_parts(shape0):
     if part.geom_type!='Polygon'or part.area<.003:continue
     for co,indices in triangulate(part):
      p.mesh([(*p.local(e,n),datum(ONE,e,n)-p.elev+h)for e,n in co],indices,tone,m=material)
def path(points,width):
 return LineString(points).buffer(width/2,quad_segs=4)
def terraces():
 # Complete the courtyard-side approaches, leaving a clear gap between
 # columns and tree trunks. Entrances anchor the paths, not the reverse.
 paths={7:[path(SPINE,4.07)],8:[],11:[]}
 routes=[LineString(SPINE)]
 for j,rows in BRANCHES.items():
  paths[j].extend(path(pts,2.496)for pts in rows)
  routes.extend([LineString(pts)for pts in rows])
 loop=sh.union_all(routes)
 for j in range(1,12):
  p=Residence(j)
  owner=next(k for k,g in zip((7,8,11),COURTYARDS)if j in g)
  paths[owner].append(tile(j).buffer(2.092,quad_segs=3))
  for i in FRONTS[j]:
   f=Face(p,*list(outlines(p.domain))[i])
   us=[0.]if len(FRONTS[j])>1 else[-f.w*.24,f.w*.24]
   for u in us:
    pos=p.geo(*f.xy(u,4.621))
    from shapely.ops import nearest_points
    hit=nearest_points(Point(pos),loop)[1].coords[0]
    pts=[p.geo(*f.xy(u,1.567)),pos,hit]
    paths[owner].append(path(pts,3.25))
    paths[owner].append(Point(pts[0]).buffer(4.607,quad_segs=5))
 for j,(x,y,r)in YARDS.items():
  paths[j].append(Point(x,y).buffer(r,quad_segs=22))
 combined=sh.union_all([g for gs in paths.values()for g in gs])
 garden=combined.intersection(FOOTWAYS).difference(STEMS)
 edging=garden.difference(garden.buffer(-.217,quad_segs=3))
 fringe=(combined.buffer(1.744,quad_segs=3).difference(combined).intersection(FOOTWAYS)
                   .difference(STEMS).difference(ALL_WALLS.buffer(3.5)))
 # Attach to courtyard hosts by geographical region, limiting vertex counts.
 cuts={7:box(4900,-1010,5078,-741),8:box(5078,-906,5254,-737),11:box(5078,-1028,5254,-906)}
 return {j:tuple(g.intersection(cuts[j])for g in (garden,edging,fringe))for j in cuts}

def bench(f,z):
 for side in (-1.,1.):
  f.box(side*.706,0,z+.247,.131,.536,.447,0x5e6362,METAL)
  f.box(side*.706,-.199,z+.62,.093,.081,.594,0x70665d,METAL)
 for i in range(5):f.box(0,(i-2)*.091,z+.48,1.851,.079,.054,0xa97643,WOOD)
 for i in range(3):f.box(0,-.248,z+.672+i*.089,1.871,.066,.077,0xa86e40,WOOD)
def low_light(p,e,n):
 x,y=p.local(e,n);z=p.surface(x,y)+.056
 p.block(x,y,z+.343,.184,.192,.692,0x45494a,m=METAL)
 p.block(x,y,z+.655,.164,.175,.177,0xffe7b9,bulb(TEA,1.153),LED)
 p.block(x,y,z+.753,.221,.229,.042,BROWN,m=METAL)
 p.luminaire(x,y,z+.762,3.91,.511,0)
def bedding(p,u,v,r=1.446,d=.976):
 # A shallow bed built on top of the local ground datum. Small clusters of
 # shrubs sit below eye level and do not replace the city's taller trees.
 z=p.surface(u,v)
 p.revolve(u,v,[(z-.133,r),(z+.334,r),(z+.414,r*1.031)],0x9a8d7e,m=STONE,N=14,d=d)
 p.revolve(u,v,[(z+.375,r*.934),(z+.449,r*.935)],0x6e5640,m=STONE,N=14,d=d)
 for j in range(8):
  a=j*2*pi/8
  x=u+cos(a)*r*.668;y=v+sin(a)*r*.668*d
  shade=p.rng.choice([0x618041,0x56713d,0x537341,0x79954f,0x416745])
  p.ellipsoid(x,y,z+.567,r*.326,r*.332*d,.312,shade,m=FOLIAGE,N=6,K=3)
  p.ellipsoid(x,y,z+.811,.125,.147,.096,(0xe5c679 if j%2 else 0xb66f62),m=FOLIAGE,N=5,K=3)
 p.ellipsoid(u,v,z+.611,r*.518,r*.465*d,.522,0x45693e,m=FOLIAGE,N=7,K=4)
def shade(p,e,n):
 # Timber pergola for the simulated common garden.
 x,y=p.local(e,n);z=p.surface(x,y)+.079
 f=Face.axis(p,x,y,9.331,math.radians(8.57))
 for side in (-1.,1.):
  for u in (-4.,0.,4.):
   f.box(u,side*1.782,z+1.367,.248,.254,3.198,BROWN,WOOD)
   f.box(u,side*1.782,z+.062,.384,.389,.429,MID,STONE)
   f.box(u,side*1.782,z+2.888,.44,.47,.157,TAN,MARBLE)
  f.box(0,side*1.782,z+3.017,9.438,.294,.273,LACQUER,WOOD)
  f.box(0,side*1.782,z+2.877,9.091,.094,.074,HIGHLIGHT,LED,bulb(TEA,.716))
 for t in range(27):
  f.box((t-13)*.337,0,z+3.205,.167,4.487,.234,0x986a3f,WOOD)
 for u in (-2.,2.):
  seat=f.span(u,2.,-1.422)
  bench(seat,seat.foot()+.054)
  p.luminaire(*f.xy(u,.314),z+2.91,5.33,.622,0)
def plaza(p):
 c,d,r=YARDS[p.no]
 x,y=p.local(c,d)
 p.section('庭院 · 游戏布置')
 for i in range(3):
  edge=Point(c,d).buffer(r-1.118-.434*i,quad_segs=23)
  pavers(p,edge.difference(edge.buffer(-(.195 if i==1 else .108))),.124,0x817765,STONE)
 for deg in (26,68,133,163,211,255,302,336):
  t=math.radians(deg)
  low_light(p,c+cos(t)*(r-.535),d+sin(t)*(r-.535))
 for deg in (27,155,214,328):
  t=math.radians(deg)
  seat=Face.axis(p,x+(r-2.764)*cos(t),y+(r-2.764)*sin(t),1.926,t-pi/2)
  bench(seat,seat.foot()+.057)
 if p.no==8:
  shade(p,c,d+8.188)
  # Low ornamental bowl. Its scale and position are inferred from the
  # garden opening. The terrain and hydrological mask stay untouched.
  z=p.surface(x,y)
  p.revolve(x,y,[(z-.16,3.732),(z+.301,3.712),(z+.358,3.836),(z+.437,3.833)],0x918674,m=STONE,N=36)
  p.revolve(x,y,[(z+.302,3.595),(z+.466,3.583)],0x507675,m=WATER,N=36)
  # Layered bronze leaves above the shallow basin. A low-level fixture,
  # not a simulation of any moving water or undocumented plumbing.
  p.revolve(x,y,[(z+.431,.973),(z+.537,.892),(z+.607,.641)],BROWN,m=STONE,N=24)
  for j in range(10):
   t=j*.6283185
   radius=1.181 if j%2 else .77
   top=z+1.182+(.466 if j%2 else .121)
   def leaf(r,w,h):return (x+r*cos(t)+w*sin(t),y+r*sin(t)-w*cos(t),h)
   root=leaf(.336,0.,z+.553);end=leaf(radius,0.,top)
   bridge=leaf(.541*radius,0.,top-.349)
   for side in (-1,1):
    wing=leaf(.826*radius,.239*side,top-.249)
    p.q(root,wing,end,bridge,0xb18a51 if side>0 else 0xcfad70,BLANK,COPPER)
  for col in range(3):
   g=Point(c,d).buffer(4.316+col*.214,quad_segs=24)
   pavers(p,g.difference(g.buffer(-.082)),.145,0x8b7862,STONE)
  for s in (-1.,1.):
   bedding(p,x+8.594*s,y+8.414)
   bedding(p,x+7.041*s,y-7.816,2.279,.644)
   low_light(p,c+s*4.851,d-3.744)
   low_light(p,c+s*4.841,d+3.747)
 elif p.no==7:
  bedding(p,x,y,3.703,.906)
  for s in (-1.,1.):bedding(p,x+s*8.314,y+.706,.946)
 else:
  shade(p,c,d-5.65)
  for s in (-1.,1.):bedding(p,x+s*5.571,y+4.132,1.711)
def street_greens(p):
 for x,y in ((4950.624,-937.226),(4965.347,-936.112),(4945.193,-928.294),(4931.534,-930.411)):
  bedding(p,*p.local(x,y),1.611)
 for u in (-1.,1.):
  x,y=p.local(GATE[0]+u*5.932,GATE[1]-4.521)
  f=Face.axis(p,x,y,1.938,math.radians(-10.27))
  bench(f,f.foot()+.078)
  low_light(p,*p.geo(*f.xy(-1.232*u,.476)))
def build_landscape(doc):
 mats=terraces()
 def garden(p):
  if p.no not in YARDS:return
  p.section('庭院步道 · 模拟铺面')
  walk,edge,bed=mats[p.no]
  pavers(p,walk,.079,0xbab8a7)
  pavers(p,edge,.103,0x928a7b,STONE)
  pavers(p,bed,.059,0x70804c,FOLIAGE)
  plaza(p)
 for j in range(1,12):residential(doc,j,garden)
 retail(doc,street_greens)
if __name__=='__main__':art(build_landscape)
