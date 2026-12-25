"""Shared low-detail roof LOD for the Global Center, its vault and passage.
Surface controls are shared with the near model. All boundaries use the same
float32 vertices as the walls. Preserve the courtyard cutout.
"""
import numpy as np
import shapely as sh
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from globe import P,ROT,GC,DOME,LINK,rpoint
from math import sin,cos

def lookup(oid,xy):
 b=xy-P
 x=b[:,0]*cos(ROT)+b[:,1]*sin(ROT)
 y=-b[:,0]*sin(ROT)+b[:,1]*cos(ROT)
 if oid==GC:
  stations=np.array([rpoint(i,t,u) for i in range(4)for t in np.linspace(-1.,1.,117) for u in np.linspace(0.,1.,9)])
  plan=stations[:,:2];h=stations[:,2]
  roof=LinearNDInterpolator(plan,h)(x,y)
  miss=np.isnan(roof)
  if miss.any():roof[miss]=NearestNDInterpolator(plan,h)(x[miss],y[miss])
  return roof
 if oid==DOME:
  f=np.clip((abs(x)-5.2)/216.5,0,1)
  f=f*f*(3-2*f)
  w=97.-19.5*f;h=99.9-12.31*f;rise=h-51.4
  offset=abs(y+.983)
 elif oid==LINK:
  u=np.clip((y+185)/94.5,0,1)
  w=35.905-.89*u;rise=16.1;h=73.6
  offset=abs(x+8.05-.449*u)
 else:raise KeyError(oid)
 r=(w*w+rise*rise)/(2.*rise)
 return h-r+np.sqrt(r*r-np.minimum(w,offset)**2)

def surface(oid,outline,nxt,pivot,absolute,datum):
 rings=np.split(outline[:-1],np.flatnonzero(nxt<np.arange(len(nxt)))[:-1]+1)
 rings[-1]=np.vstack([rings[-1],outline[-1]])
 shape=sh.Polygon(rings[0],rings[1:])
 step=3.75 if oid!=LINK else 2.37
 x0,y0,x1,y1=shape.bounds
 u,v=np.mgrid[x0:x1:step,y0:y1:step]
 inside=sh.contains_xy(shape.buffer(-3.27),u,v)
 fill=np.stack((u[inside],v[inside]),1)
 fill=(fill-pivot).astype('f4').astype('f8')+pivot
 xy=np.vstack((outline,fill))
 ix=Delaunay(xy).simplices
 mids=xy[ix].mean(1)
 ix=ix[sh.contains_xy(shape,*mids.T)]
 z=lookup(oid,xy)
 # Normalize only the discretization error at the peak.
 assert abs(z.max()-absolute)<1.,(oid,z.max(),absolute)
 z+=(absolute-z.max())
 pos=np.stack([xy[:,0]-pivot[0],z+datum,pivot[1]-xy[:,1]],1).astype('f4')
 a,b,c=np.moveaxis(pos[ix].astype('f8'),1,0)
 normals=np.cross(b-a,c-a)
 assert normals[:,1].min()>0 and abs(normals[:,1].sum()*.5-shape.area)<.00001,oid
 # Every internal edge has a reverse and the boundary matches all walls.
 n=len(pos)
 start=np.r_[ix.ravel(),nxt];end=np.r_[np.roll(ix,-1,axis=1).ravel(),np.arange(len(nxt))]
 assert np.array_equal(np.sort(start*n+end),np.sort(end*n+start)),oid
 avg=np.zeros_like(pos)
 for j in range(3):np.add.at(avg,ix[:,j],normals)
 avg/=np.linalg.norm(avg,axis=1,keepdims=True)
 assert np.isfinite(avg).all()
 return pos,ix,avg
