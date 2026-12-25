"""Sculpted black and white climbing giant panda. Original approximating mesh.
Coordinates relative to the top edge of the parapet. The arms are bent around
the ledge in positive Y, and the two feet brace on Y = 0 below the terrace.
"""
from placekit import *
from skimage.measure import marching_cubes
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from fast_simplification import simplify
import random
COAL=0x232833
CREAM=0xF5F0E3
GLOSS=0x131924
def roundmesh(parts,step=.11,target=227,soft=.221):
 # Rounded union of oriented ellipsoids. Flattened seams, followed by a
 # quadratic-error simplification, make individual polygon planes readable.
 limits=[];items=[]
 for center,radii,*more in parts:
  R=np.eye(3) if not more else Rotation.from_euler('xyz',more[0],degrees=True).as_matrix()
  ext=np.linalg.norm(R*np.asarray(radii)[None,:],axis=1)
  limits.extend((center-ext,center+ext))
  items.append((np.array(center),radii,R))
 lo=np.min(limits,axis=0)-step*2-soft
 size=np.ceil((np.max(limits,axis=0)+step*2+soft-lo)/step).astype(int)
 xyz=np.ogrid[0:size[0],0:size[1],0:size[2]]
 d=1e6
 for x,r,M in items:
  rel=[(t*step+lo[i]-x[i]).astype('f4') for i,t in enumerate(xyz)]
  local=[sum(rel[i]*float(M[i,j]) for i in range(3))/r[j] for j in range(3)]
  g=(np.sqrt(sum(t*t for t in local))-1.)*min(r)
  d=np.minimum(d,g)-np.maximum(soft-np.abs(d-g),0)**2/(4*soft)
 v,t,_,_=marching_cubes(d,0,spacing=(step,)*3,allow_degenerate=False)
 return simplify(v.astype('f8')+lo,t.astype('i4'),target_count=min(len(t)-2,target),agg=5,verbose=False)
def bear(p,x=0,y=0,z=0):
 rng=random.Random(2127)
 start=len(p.v)
 p.section('黑白熊猫 · 攀爬姿势与金属折面',0)
 # Local pose: head leans toward the right from the terrace.
 face0=np.array([.289,.244,2.899])
 M=Rotation.from_euler('xyz',[8.,13.9,3.6],degrees=True).as_matrix()
 correction=np.array([x,y,z])
 def pt(v,face=False):return correction+(v@M.T+face0 if face else v)
 def point(a,b,c):return pt(np.array([a,b,c]),True)
 def emit(v,tri,c,face=False,gray=1.):
  v=pt(v,face)
  for t in tri:
   col=scaled(c,rng.uniform(.903,1.058)*gray)
   tint=(.018,.021,.033) if c in (COAL,GLOSS) else (.456,.411,.345)
   p.tri(*v[t],col,bulb(tint,rng.uniform(.698,1.096)),0)
 def shell(c,parts,n,face=False,s=.118,soft=.357):
  emit(*roundmesh(parts,s,n,soft),c,face)
 shell(CREAM,[([0,-2.228,-4.338],[3.453,2.692,4.126],[8,-3,3]),([.387,-2.401,-5.527],[3.34,2.764,2.59],[5,0,-4]),([0,-2.173,-1.842],[2.902,2.401,2.896],[7,4,0])],524)
 shell(CREAM,[([.503,-4.044,-7.673],[.759,.856,.671]),([.386,-3.772,-7.285],[.804,.896,.798])],56,s=.068,soft=.125)
 # Shoulders, haunches and legs
 shell(COAL,[([.139,-1.783,.143],[3.509,2.391,2.155],[-13,6,-2]),([-.046,-1.473,1.176],[3.057,2.25,1.326],[-6,8,1]),([-.38,-.608,1.052],[2.685,1.967,1.234])],242)
 shell(COAL,[([2.341,-2.108,-5.525],[1.684,2.328,2.155],[-21,11,12]),([3.349,-1.457,-7.079],[1.258,1.491,2.57],[20,-24,-12]),([4.294,-.517,-8.133],[1.043,.881,1.36],[13,-9,11]),([4.565,-.303,-7.421],[.769,.571,1.028],[12,-13,10])],203)
 shell(COAL,[([-2.432,-1.961,-5.659],[1.566,1.987,2.009],[14,26,9]),([-3.736,-1.869,-4.941],[1.221,1.781,1.654],[-11,17,23]),([-4.077,-.669,-4.923],[1.117,.964,1.31]),([-4.258,-.067,-4.665],[.814,.551,1.206])],202)
 for sign in [-1,1]:
  z0=.138 if sign==-1 else .076
  shell(COAL,[([sign*2.564,-1.299,1.026],[1.373,1.776,1.391],[5,-11*sign,-12*sign]),([sign*3.679,.153,.929],[1.349,2.153,1.035],[7,-6*sign,-24*sign]),([sign*4.581,1.91,.759+z0],[1.315,1.952,.894],[-11,-1,-27*sign]),([sign*5.005,2.969,.451],[1.278,1.294,.679],[-8,1,-13*sign])],194,s=.076)
  for off in range(5):
   q=sign*(4.037+off*.451);u=3.85-.093*abs(off-2)
   a=pt(np.asarray([[q-.234,u-.361,.623],[q+.208,u-.302,.597],[q+.11*sign,u+.319,.177],[q,u-.127,.096]]))
   for t in [(0,1,2),(0,2,3),(1,3,2),(0,3,1)]:p.tri(*a[list(t)],scaled(COAL,rng.uniform(.61,1.16)),(.036,.031,.027))
 # Head, muzzle and pinnae
 V,F=roundmesh([([0,0,0],[2.681,2.192,2.682]),([0,.342,-.483],[2.641,2.172,2.134]),([0,1.928,-.643],[1.29,.852,1.012])],.091,508,.274)
 # Partition the actual head triangles in the frontal projection. Draping an
 # independent patch over an ideal sphere left gaps at the facet ridges.
 border=[(.529,.764),(.605,1.073),(.813,1.275),(1.183,1.357),(1.572,1.178),(1.932,.754),(2.167,.34),(2.222,-.111),(2.061,-.454),(1.797,-.54),(1.449,-.335),(1.221,.024),(.765,.305)]
 mouth=[(-.672,-1.045),(-.35,-1.13),(-.079,-1.036),(0,-.89),(.079,-1.036),(.35,-1.13),(.672,-1.045),(.512,-1.203),(.294,-1.248),(0,-1.131),(-.294,-1.248),(-.512,-1.203)]
 mask=sh.union_all([sh.Polygon([(a*s,b) for a,b in border]) for s in (-1,1)]+[sh.Polygon(mouth)])
 eyes={}
 for t in F:
  xyz=V[t]
  if xyz[:,1].mean()<=.47:
   emit(V,[t],CREAM,True)
   continue
  plane=xyz[:,(0,2)];poly=sh.Polygon(plane)
  if poly.area<1.e-9 or not mask.intersects(poly):
   emit(V,[t],CREAM,True)
   continue
  coef=np.linalg.solve(np.column_stack((plane,np.ones(3))),xyz[:,1])
  for s in (-1,1):
   if poly.covers(sh.Point(1.067*s,.665)):eyes[s]=np.dot(coef,[s*1.067,.665,1])
  for sub,c in [(poly.difference(mask),CREAM),(poly.intersection(mask),COAL)]:
   for vb,tb in triangulate(sub):
    vv=np.column_stack([vb[:,0],vb@coef[:2]+coef[2],vb[:,1]])
    emit(vv,tb,c,True)
 for sign in [-1,1]:
  shell(COAL,[([2.067*sign,-.392,1.852],[.699,.688,.894],[3,18*sign,0])],58,True,s=.072,soft=.127)
  X=1.067*sign;Y=eyes[sign]
  eye=point(X,Y+.028,.665)
  p.ellipsoid(*eye,.209,.211,.246,0x11171D,(.014,.016,.019),0,N=12,K=8)
  p.ellipsoid(*point(X+.038,Y+.208,.729),.057,.04,.067,0xDADCD8,(.298,.288,.269),0,N=7,K=5)
 v=[]
 for dy in (0,.31):
  for a,b in [(-.796,-.476),(-.632,-.223),(0,-.137),(.632,-.223),(.796,-.476),(.538,-.739),(0,-.955),(-.546,-.733)]:
   v.append([a*(1-.456*dy),2.656+dy-.15*abs(a),b+.109*dy])
 v.extend([[.035,3.11,-.411],[-.155,3.02,-.637]])
 emit(np.array(v),ConvexHull(np.array(v)).simplices,GLOSS,True)
 cloud=np.asarray(p.v[start:]);scale=15./float(np.ptp(cloud[:,2]));p.v[start:]=list((cloud-correction)*scale+correction)
