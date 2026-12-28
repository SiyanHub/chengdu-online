"""Rebuild the 24 Pidu buildings, public landscaping and two tea seats."""
from resblock_fplaza import *

def patch(p,g,h,tone,mat):
 # Subdivide on the same 32 m diagonals as the archived ground.
 x0,y0,x1,y1=g.bounds
 for x in range(math.floor(x0/32)*32,math.ceil(x1/32)*32,32):
  for y in range(math.floor(y0/32)*32,math.ceil(y1/32)*32,32):
   for tip in ((x+32,y),(x,y+32)):
    q=g.intersection(Polygon([(x,y),(x+32,y+32),tip]))
    for a,tris in triangulate(q):
     p.mesh([(*p.local(e,n),datum(TWO,e,n)-p.elev+h)for e,n in a],tris,tone,m=mat)

def planter(f,u,v,width):
 p=f.p;z=f.foot(u,v)
 f.box(u,v,z+.062,width,.856,.488,0x925f4a,21)
 f.box(u,v,z+.296,width+.118,.942,.125,0xc9af89,STONE)
 f.box(u,v,z+.376,width-.206,.762,.042,0x6f4a33,STONE)
 m=max(2,round(width/.611))
 for i in range(m):
  x=u+((i+.5)/m-.5)*(width-.239)
  y=v+p.rng.uniform(-.099,.099)
  h=z+p.rng.uniform(.513,.726)
  c=p.rng.choice([0x678246,0x657c46,0x4b6d3b,0x547344,0x526f3b])
  p.ellipsoid(*f.xy(x,y),h,.479,.397,.354,c,m=FOLIAGE,N=6,K=3)
  if i%2==0:
   for k in (-1,1):
    p.ellipsoid(*f.xy(x+.163*k,y+.161),h+.238,.104,.113,.122,
                p.rng.choice([0xf1b866,0xb54332,0xdd8354,0xf8dda1]),m=FOLIAGE,N=4,K=2)

def post_light(f,u,v):
 p=f.p;z=f.foot(u,v)
 x,y=f.xy(u,v)
 p.revolve(x,y,[(z-.06,.192),(z+.13,.196),(z+.296,.148),(z+.816,.114)],BRONZE,m=METAL,N=8)
 p.revolve(x,y,[(z+.815,.123),(z+1.012,.131)],0xf6de9c,bulb(TEA,1.088),LED,N=8)
 p.revolve(x,y,[(z+1.008,.199),(z+1.071,.184),(z+1.114,.071)],BRONZE,m=METAL,N=8)
 p.luminaire(x,y,z+.921,3.877,.479,0)

def forecourt(p):
 p.section('步道衔接与花坛 · 游戏景观')
 f=p.porch
 apron=bounds_f(f,-2.648,2.648,1.471,3.926)
 route=p.path.buffer(1.252,quad_segs=5)
 zone=apron.union(route).intersection(LOT).difference(STATIC)
 stems=TREES.intersection(zone.buffer(.608))
 if not stems.is_empty:zone=zone.difference(stems.buffer(.583,quad_segs=6))
 zone=zone.difference(WALKS.buffer(.918,quad_segs=3))
 patch(p,zone,.084,0xcabda4,55)
 rim=zone.difference(zone.buffer(-.164,quad_segs=3))
 patch(p,rim,.108,0x987456,STONE)
 # Trim at the front edge, visible in the closer street views.
 for k in (-1,1):
  x=k*1.093
  tile_course(f,x,2.172,2.16,.193,.126,0x9b7457,STONE)
  tile_course(f,x,2.387,2.16,.063,.129,CANAL,CERAMIC)
  # Clear both the path and existing trees before placing new furniture.
  plant=bounds_f(f,k*2.897,k*5.493,.711,1.862)
  if plant.distance(TREES)>.54 and plant.distance(STATIC)>.398 and plant.distance(WALKS)>1.23:
   planter(f,k*4.217,1.243,2.413)
  if p.no in (3,6,11,13,14,17,19,20,21,22,23,24):
   x=k*2.881;v=3.211
   loc=Point(p.geo(*f.xy(x,v)))
   if loc.distance(TREES)>.86 and loc.distance(STATIC)>1.1 and loc.distance(WALKS)>1.579:
    post_light(f,x,v)
 # Borders alongside the path stay low so a player can see the doorway.
 if p.path.length<5.4:return
 a,b=[p.local(*pt)for pt in p.path.coords]
 path=Face(p,a,b)
 for k in (-1,1):
  for i in range(int((path.w-3.4)/3.084)):
   u=2.876+i*3.084-path.w/2
   area=bounds_f(path,u-1.372,u+1.372,k*1.58,k*2.73)
   if area.distance(STATIC)<1.847 or area.distance(TREES)<.873 or area.distance(WALKS)<1.683:continue
   if area.distance(apron)<.661:continue
   planter(path,u,k*2.091,2.621)
def finish(doc,j):
 p=GardenHome(j)
 walls(p)
 forecourt(p)
 opts=dict(gardenInterpretation=True)
 if j==23:opts.update(conflictingHeightTag_m=34,comparisonLevelCount=33)
 if j==24:opts.update(teaSeats=street_tea(p),streetArcade='game')
 p.record(doc,**opts)
 return p
def build():
 proof=verify_estate()
 doc=GLB(dict(reference=REF_F,audit='research/resblock_flamenco.md',
    measurement='Map footprint, floor-based estimate. Building 23 disputed.'))
 for j in NUMBER_F:finish(doc,j)
 tmp=FOLDER/(TWO+'.glb')
 count=doc.write(tmp)
 assert len(doc.j['nodes'])==len(doc.j['meshes'])==24
 assert count<485000,count
 dst=ASSET/(TWO+'.glb')
 tmp.replace(dst)
 save('registrationF.json',proof)
 print(TWO,len(doc.j['nodes']),count,dst.stat().st_size)
if __name__=='__main__':build()
