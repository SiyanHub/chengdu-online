"""Seven lawns of the Chengdu IFS deck. Photo outline fits in ifs_bundle.
Slope and low walls are parametric. Garden equipment and planting indicative.
"""
from ifs_towers import *
from shapely.geometry import Point,LineString,Polygon,box
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay
from random import Random
import numpy as np
TURF=53;BUSH=54;PORCELAIN=55;OPAQUE=56
Z=PLAZA
MOSS=0x64803b
INK=0x37393a
CREAM=0xdcdcd3
BROWN=0x886646
def spline(v,close=True,density=1.36):
 a=np.asarray(v+[v[0]] if close else v,'f8');s=np.cumsum(np.r_[0.,np.linalg.norm(np.diff(a,axis=0),axis=1)])
 return CubicSpline(s,a,bc_type='periodic' if close else 'natural')(np.linspace(0,s[-1],round(max(17,s[-1]*density))))
def shape(v):
 g=Polygon(spline(v))
 return g if g.is_valid else g.buffer(0)
def lawns():
 # Lawn contours oriented with the Hongxing Road facade down, Panda at x=0.
 # Preserve a full-width accessible path to the oval and between the gardens.
 west=shape([(-111.31,24.7),(-107.4,29.1),(-98,32.6),(-91.81,36.4),(-88.39,44.8),(-82.1,51.6),(-74,55.2),(-70.5,62.8),(-64.5,66.3),(-58,62.6),(-55.6,53.3),(-61.6,45.41),(-70.95,36.87),(-75.6,29.44),(-79.87,24.53),(-87.42,22.169),(-99.6,22.5)])
 nw=shape([(-110.38,57.19),(-106.21,60.94),(-97.63,67.57),(-89,71.56),(-79,74),(-71.26,75.13),(-64.31,74.27),(-65.17,70.57),(-71.74,68.1),(-77.41,61.29),(-82.44,57.5),(-88.348,58.8),(-93.57,55.44),(-96.96,49.237),(-104.16,48.48)])
 north=shape([(-56.56,72.57),(-47.6,77.201),(-37.76,77.888),(-27.23,74.816),(-18.44,70.75),(-15.95,65.27),(-20.335,58.6),(-27.66,60.784),(-36.262,58.693),(-45.26,56.9),(-50.56,63.71)])
 crescent=shape([(-66.3,28.5),(-63.2,33.31),(-58.11,37.67),(-52.3,37.3),(-48.9,31.6),(-53,33.16),(-58.95,30.88),(-63.3,28.3)])
 centre=shape([(-51.32,42.93),(-47.342,47.79),(-34.32,51.629),(-27.91,54.46),(-20.63,53.49),(-19.53,50.93),(-23.796,45.16),(-29.194,36.03),(-37.26,35.32),(-43.428,37.71)])
 inset=shape([(-48.407,43.01),(-42.48,45.18),(-37.96,46.05),(-34.84,49.1),(-29.831,51.35),(-24.45,50.389),(-24.07,47.41),(-28.538,43.29),(-31.477,38.17),(-38.932,37.65),(-45.851,40.3)])
 centre=centre-(inset.boundary.buffer(.494,quad_segs=4)&centre)
 pear=shape([(-25.526,30.702),(-25.041,34.1),(-19.31,40.03),(-14.391,45.29),(-10.166,44.173),(-6.715,36.49),(-.387,29.714),(-2.811,26.164),(-11.889,25.691),(-18.623,26.215)])
 egg=shape([(4.06,33.412),(11.28,38.712),(18.26,37.111),(21.47,29.327),(19.113,24.247),(13.61,20.494),(7.31,21.55),(4.72,25.6)])
 return [west,nw,north,crescent,centre,pear,egg]
def clumps():
 return [
 shape([(-25.1,72.6),(-21.1,72.3),(-17.421,66.136),(-18.37,60.57),(-20.371,58.37),(-23.236,59.428),(-24.625,64.959),(-26.388,69.145)]),
 shape([(-23.928,44.206),(-20.36,50.233),(-24.217,54.292),(-29.405,54.34),(-29.511,51.737),(-26.219,49.817)]),
 shape([(-38.813,35.436),(-35.643,34.81),(-30.727,35.205),(-28.607,37.417),(-31.942,37.933),(-36.349,37.692)]),
 shape([(-21.9,26.357),(-17.834,26.071),(-10.642,25.084),(-7.3,25.486),(-10.751,28.876),(-15.464,30.026),(-20.765,29.81)])]
def heights(points,g,k):
 # Smooth variation in two directions, feathered to 6 cm at the paving.
 x,y=np.asarray(points).T
 d=sh.distance(sh.points(points),g.boundary)
 q=np.clip(d/np.array([9.4,6.2,7.94,5.26,7,6.5,7.2])[k],0.,1.)
 h=np.array([1.19,.753,.947,.306,.783,.683,.44])[k]
 swell=.89+.184*np.sin(x*.385+y*.227+1.447)+.077*np.cos(x*.662-y*.353+.812)
 return Z+.063+h*swell*q*q*(3.-q*2.)
def meshpatch(p,g,k,step=1.07,hfn=None,c=MOSS,mat=TURF):
 # Share normals over a sampled height surface. Insert a second collar so
 # constrained, concave edges are preserved even at a 1 metre sample distance.
 if g.is_empty:return
 for part in sh.get_parts(g):
  if part.area<.01:continue
  a,b,c0,d=part.bounds
  X,Y=np.mgrid[a:c0:step,b:d:step]
  good=sh.contains_xy(part,X,Y)
  internal=np.column_stack([X[good],Y[good]])
  edge=sh.get_coordinates(sh.segmentize(part,step*.72))
  inner=sh.get_coordinates(sh.segmentize(part.buffer(-step*.43,quad_segs=3),step*.77))
  pts=np.unique(np.round(np.r_[internal,edge,inner],5),axis=0)
  if len(pts)<3:continue
  faces=Delaunay(pts).simplices
  center=pts[faces].mean(1)
  faces=faces[sh.contains_xy(part,*center.T)]
  z=hfn(pts) if hfn else heights(pts,part,k)
  p.mesh(np.c_[pts,z],faces,c,bulb(MINT,.012),mat)
def plantHeight(g,k,x,y):return float(heights([[x,y]],g[k],k)[0])
def hedge(p,shape,lawn,k,rng):
 # Slightly undulating upper face and densely clipped sides of a privet border.
 bd=sh.get_coordinates(sh.segmentize(shape,.627))[:-1]
 def h(q):
  x,y=q.T
  d=sh.distance(sh.points(q),shape.boundary)
  return heights(q,lawn,k)+.259+.39*np.minimum(1,d*.744)**.35+.031*np.sin(x*8.57+y*.87)
 meshpatch(p,shape,0,.396,hfn=h,c=0x512933,mat=BUSH)
 bd=np.vstack([bd,bd[0]])
 p.loft([np.c_[bd,np.full(len(bd),Z+.023)],np.c_[bd,h(bd)]],0x462536,BLANK,BUSH,True)
 for i in range(12):
  c=shape.centroid;a=i*.5236
  width=shape.bounds[2]-shape.bounds[0]
  t=np.array([[c.x+width*rng.uniform(.19,.51)*cos(a),c.y+width*rng.uniform(.19,.41)*sin(a)]])
  if not sh.contains_xy(shape,*t.T)[0]:continue
  p.ellipsoid(*t[0],h(t)[0]-.042,.522,.611,.141,0x5a2933,BLANK,BUSH,N=7,K=4)

def pine(p,x,y,z,h,seed):
 # Hand-shaped garden pine. Crooked leaders, down-angled scaffolds and
 # cloud-pruned, flattened crowns in place of a full spherical canopy.
 rng=Random(seed);k=h/4.41
 def pt(u,v,w):return (x+k*u,y+k*v,z+k*w)
 for j in range(3):
  pts=[pt(.248*j*i/3+.116*cos(i*1.782+j),.271*sin(1.217*j+.522*i),i*(.937-.156*j))for i in range(5)]
  for i,(a,b)in enumerate(zip(pts,pts[1:])):
   p.pipe(a,b,k*(.144-.0187*i)*(1.0-.24*j),0x554537,BLANK,WOOD,N=6,r2=k*(.144-.0187*(i+1))*(1.0-.24*j))
 for i in range(13):
  u=i*2.393+seed
  r=rng.uniform(1.313,1.851)*(1-i*.0385) if i<12 else .094
  x0=r*cos(u)+.171;y0=r*sin(u)
  b=1.12+.234*i+sin(u)*.155
  p.beam(pt(.18,.131,b-.433),pt(x0*.823,y0*.777,b-.249),k*.109,k*.092,0x514538,BLANK,WOOD)
  p.pipe(pt(x0*.823,y0*.777,b-.249),pt(x0,y0,b+.046),k*.048,0x604d35,BLANK,WOOD,N=6)
  for j in range(3):
   r=rng.uniform(.64,.965)
   center=pt(x0+(j-1)*.455,y0+sin(j*pi/2)*.379,b+r*.123)
   p.ellipsoid(*center,k*r,k*r*rng.uniform(.775,.971),k*r*.361,scaled(0x304d2e,.768+.032*i+rng.random()*.197),bulb(MINT,.014),BUSH,N=9,K=5)
 p.luminaire(x-.461,y+.661,z+.228,4.166,.342)
def public_art(p,greens):
 # Long-legged metal grazing figures are generic impressions of the sculptures
 # seen on the west lawn; no fixed position or collection is asserted.
 p.section('雕塑庭院 · 金属群像与园路',METAL)
 for i,(x,y,angle,hue,k) in enumerate([(-93.741,26.224,-2.46,0x556568,1.08),(-87.51,31.67,-2.07,0xe1e1d8,.9),(-99.463,28.53,-2.616,0x536769,.77)]):
  z=plantHeight(greens,0,x,y)
  def pt(u,v,w):return (*axis(x,y,angle,u*k,v*k),z+w*k)
  start=len(p.v)
  p.ellipsoid(0,0,1.568,.984,.395,.443,hue,bulb(ICE,.063),METAL,N=12,K=7)
  p.ellipsoid(-.556,0,1.557,.489,.422,.509,hue,bulb(WHITE,.063),METAL,N=10,K=5)
  for a in (-1,1):
   for b in (-1,1):
    u=a*.589;v=b*.211;w=a*(.69+.21*b*a)
    U,V=axis(x,y,angle,w*k,b*.312*k)
    z0=(plantHeight(greens,0,U,V)-z-.045)/k
    p.pipe((u,v,1.55),(a*.623,b*.25,.871),.18,hue,BLANK,METAL,N=7,r2=.082)
    p.pipe((a*.623,b*.25,.871),(w,b*.312,z0+.18),.079,hue,BLANK,METAL,N=7,r2=.042)
    p.pipe((w,b*.312,z0+.18),(w+.069,b*.312,z0),.068,hue,BLANK,METAL,N=7,r2=.095)
  head=.985 if i!=0 else 1.937
  p.pipe((.711,0,1.704),(1.367,-.14,head),.371,hue,BLANK,METAL,N=11,r2=.209,caps=True)
  p.pipe((1.397,-.14,head+.108),(1.806,-.182,head-.464),.197,hue,BLANK,METAL,N=9,r2=.127,caps=True)
  p.ellipsoid(1.431,-.14,head,.22,.228,.247,hue,bulb(ICE,.063),METAL,N=9,K=6)
  for a in [-1,1]:p.pipe((1.383,-.14+a*.128,head+.081),(1.373,-.167+a*.201,head+.357),.064,hue,BLANK,METAL,N=5,r2=.012)
  p.pipe((-1,0,1.79),(-1.254,.14,.812),.139,hue,BLANK,METAL,N=6,r2=.063,caps=True)
  p.v[start:]=[pt(*v) for v in p.v[start:]]
  p.luminaire(x,y-1,z+.209,3.461,.619)
 # Dark, polished ovoid on the small oval. A narrow circular border.
 a=13.127;b=29.92;t=plantHeight(greens,6,a,b)
 p.revolve(a,b,[(t-.15,1.071),(t+.043,1.11),(t+.127,.755)],0x646b61,bulb(ICE,.023),METAL,N=24)
 p.ellipsoid(a,b,t+1.261,.984,.841,1.176,0x293338,bulb(MOONLIGHT,.072),METAL,N=24,K=13)
 for x,y in [(10.8,27.79),(15.284,31.4)]:p.luminaire(x,y,t+.381,3.654,.734)
 # Intersecting copper-green arcs echo the art on the centre island.
 x,y=-35.81,43.522;z=plantHeight(greens,4,x,y)
 p.revolve(x,y,[(z-.117,.724),(z+.101,.627)],0x6c7566,BLANK,METAL,N=12)
 for s in [-1,1]:
  t=np.linspace(-pi,pi,37)
  pts=np.column_stack([x+.766*np.sin(t)+.3*s*np.sin(2*t),y+.412*np.sin(t)*s,z+1.424+1.337*np.cos(t)])
  pipepath(p,pts,.173,0x167650,bulb((.17,.541,.25),.119),METAL,N=8)
 p.luminaire(x,y-1.28,z+.181,3.377,.591)
MOONLIGHT=(.731,.826,.948)
def dress(p,beds):
 rng=Random(6647)
 p.section('修剪松与紫叶绿篱',BUSH)
 for i,g in enumerate(beds):
  meshpatch(p,g,i,c=[0x668547,0x628042,0x618340,0x768e41,0x719233,0x637f36,0x58802e][i])
  for part in sh.get_parts(g):
   for ring in [part.exterior,*part.interiors]:
    q=np.array(ring.coords)
    p.loft([np.c_[q,np.full(len(q),Z-.017)],np.c_[q,np.full(len(q),Z+.064)]],0x798171,BLANK,STONE,True)
   line=part.exterior
   for u in np.arange(1.427,line.length,9.166):
    if line.length<13:break
    a=line.interpolate(u);b=line.interpolate(u+.248)
    x,y=(a.x*.95+.05*part.representative_point().x,a.y*.95+.05*part.representative_point().y)
    if not g.covers(Point(x,y)):continue
    h=plantHeight(beds,i,x,y)
    p.revolve(x,y,[(h-.112,.136),(h+.065,.131),(h+.155,.142)],0x38413a,BLANK,METAL,N=8)
    p.revolve(x,y,[(h+.155,.129),(h+.186,.127)],0xf3e2bd,bulb(WHITE,1.87),LED,N=8)
    p.luminaire(x,y,h+.215,2.79,.419)
 for k,r in zip([2,4,4,5],clumps()):
  # Avoid the narrow inset path around the green sculpture.
  trimmed=max(sh.get_parts(r&beds[k].buffer(-.112)),key=lambda g:g.area)
  safe=trimmed.buffer(-.129).buffer(.123).simplify(.03)
  hedge(p,safe,beds[k],k,rng)
 for x,y,h in [(-47.2,67.1,3.925),(-43.51,68.916,5.114),(-39.46,69.16,4.769),(-35.581,67.046,3.962)]:
  pine(p,x,y,plantHeight(beds,2,x,y),h,399+int(x))
 p.section('起伏草坡 · 西侧乔木群',FOLIAGE)
 p.trees=[]
 for x,y,h,w in [(-90.94,36.86,5.91,1.982),(-86.351,38.683,6.962,2.094),(-87.34,42,5.781,1.891),(-82.841,43,6.91,2.134)]:
  height=plantHeight(beds,0,x,y)
  p.trees.append([*np.round([*p.geo(x,y),height+p.elev-.077,h,w],3),0,rng.randrange(136)])
  p.luminaire(x+1,y-.51,height+.266,4.31,.39)
 for j in [2,4,5,6]:
  g=beds[j]
  limit=11 if j==6 else 8
  center=g.centroid
  for i in range(limit):
   a=g.boundary.geoms[0] if g.boundary.geom_type!='LineString' else g.boundary
   q=a.interpolate(a.length*i/limit)
   X=q.x*.9+center.x*.1;Y=q.y*.9+center.y*.1
   if not g.covers(Point(X,Y)):continue
   h=plantHeight(beds,j,X,Y)
   for r in range(3):
    R=rng.uniform(.092,.173)
    p.ellipsoid(X+rng.uniform(-.15,.15),Y+rng.uniform(-.15,.15),h+.063,R,R,.141,rng.choice([0x9aa234,0x5c7834,0x947628]),BLANK,BUSH,N=5,K=3)
 public_art(p,beds)
