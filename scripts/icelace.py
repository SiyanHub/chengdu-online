"""Continuous reflective outer skin. Physical metal strips independent of the
glass sheets. In each bay a branching triangular lattice changes with panel
family and alternating orientation. Coordinates follow ruled surface rows.
"""
from sitework import *
# Theme-specific material codes. Keep light controls separable in exports.
MEDIA_RIB=12
MEDIA_GLASS=13
MEDIA_TRIM=14
def ribbons(p,q0,q1,width,normal,col,lit,mat=METAL):
 a=np.asarray(q0);b=np.asarray(q1)
 if not len(a):return
 v=np.cross(normal,b-a)
 v*=np.asarray(width).reshape(-1,1)/np.maximum(np.linalg.norm(v,axis=1),1.e-8)[:,None]*.5
 co=np.stack([a-v,b-v,b+v,a+v],axis=1).reshape(-1,3)
 ix=4*np.arange(len(a))[:,None]+[0,1,2,0,2,3]
 p.mesh(co,ix.reshape(-1,3),col,lit,mat)
def frost(p,low,high,seed=0,w=.092,mat=METAL,lit=(.057,.085,.119),col=0xC9D1D2,coarse=False):
 # equal arc length vertical intervals. Surface frame from actual tangents.
 a,b=np.asarray(low),np.asarray(high)
 a0=a[:-1];a1=a[1:];b0=b[:-1];b1=b[1:]
 width=.5*(np.linalg.norm(a1-a0,axis=1)+np.linalg.norm(b1-b0,axis=1))
 normal=np.cross(a1-a0,b0-a0)
 normal/=np.maximum(1.e-7,np.linalg.norm(normal,axis=1))[:,None]
 j=np.arange(len(width))
 # Five proportional families. Adjacent panels mirror the branch points.
 pattern=(j+seed*2)%5
 def lerp(u,v,t):return u+(v-u)*np.asarray(t).reshape(-1,1)
 def uv(s,t):return lerp(lerp(a0,a1,s),lerp(b0,b1,s),t)
 def strip(x,y,r=1):ribbons(p,x,y,w*r,normal,col,lit,mat)
 # Small shifts keep the panel corners continuous without a tiled X-grid.
 u=np.array([.236,.703,.534,.294,.626])[pattern]
 v=np.array([.678,.272,.471,.53,.35])[pattern]
 lo=np.array([.194,.321,.272,.353,.26])[pattern]
 hi=np.array([.721,.643,.679,.789,.735])[pattern]
 c=uv(u,.355);d=uv(v,.703)
 l=uv(.007,.483);r=uv(.993,.483)
 strip(a0,b0,1.18)
 strip(a0,a1,1.28)
 if coarse:
  strip(a0,d);strip(d,b1);strip(d,l);strip(b0,r);strip(a1,l)
  return
 strip(a0,c);strip(a1,c);strip(c,l);strip(c,r)
 strip(l,d);strip(r,d);strip(d,b1);strip(d,b0)
 strip(c,d)
 strip(c,uv(lo,0),.83);strip(d,uv(hi,1),.83)
def rail(p,points,width,height,col,lit,m=METAL):
 # continuous folded C rail around an ellipse, with joined mitres.
 pts=np.asarray(points)
 d=np.gradient(pts,axis=0)
 off=np.c_[-d[:,1],d[:,0],np.zeros(len(d))]
 off/=np.maximum(np.linalg.norm(off,axis=1),1.e-8)[:,None]
 off*=width*.5;z=[0,0,height*.5]
 p.loft([pts-off-z,pts-off+z,pts+off+z,pts+off-z,pts-off-z],col,lit,m,True)
