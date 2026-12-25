"""Procedural architectural geometry toolkit, local right-handed east, north, up metres.
GIS and photo interpretation stay separate from visual detail. No images are included.
Each mesh has colour, light, surface and labelled ranges for later editing.
"""
from pathlib import Path
from math import pi, sin, cos, atan2, hypot, sqrt, ceil
import numpy as np, mapbox_earcut as ear, shapely as sh, json
from glb import GLB, linear
from functools import lru_cache
from terrain import sample,raster
ASSET=Path('city/v2/places')
ASSET.mkdir(parents=True,exist_ok=True)
# Surface codes. Lumens are display coefficients, expressed in linear RGB (0..8).
STONE=1; CERAMIC=2; MARBLE=3; WOOD=4; COPPER=5; GLASS=6; FOLIAGE=7; WATER=8; METAL=9; LED=10; WEAVE=11
BLANK=(0,0,0)
def rgb(c):
 if isinstance(c,(int,np.integer)):return (c>>16,(c>>8)&255,c&255)
 return c
def scaled(c,f):return tuple(int(min(255,max(0,round(x*f)))) for x in rgb(c))
def bulb(rgb,intensity):return tuple(x*intensity for x in rgb)
@lru_cache(maxsize=1)
def ground():return raster('h')
def top(x,n):return float(sample(ground(),x,n))
def circular(cx,cy,r,a=0,b=2*pi,n=24,ry=None):
 return [(cx+r*cos(t),cy+(ry or r)*sin(t)) for t in np.linspace(a,b,n+1)]
def triangulate(g):
 for s in sh.get_parts(g):
  if s.geom_type!='Polygon' or s.area<1e-7:continue
  arr=[np.asarray(x.coords)[:-1,:2] for x in (s.exterior,*s.interiors)]
  co=np.vstack(arr)
  tri=ear.triangulate_float64(co,np.cumsum([len(x) for x in arr]).astype('u4')).reshape(-1,3)
  if len(tri):yield co,tri
def unit(a):return a/np.linalg.norm(a).clip(1.e-9)
class Place:
 def __init__(self,x,n,angle=0,base=None):
  self.xy=(x,n);self.co=cos(angle);self.si=sin(angle)
  self.elev=top(x,n) if base is None else base
  self.v=[];self.f=[];self.rgb=[];self.lights=[];self.mat=0;self.parts=[];self.current=''
 def local(self,x,n):
  a=x-self.xy[0];b=n-self.xy[1]
  return a*self.co+b*self.si,-a*self.si+b*self.co
 def geo(self,x,y):
  return self.xy[0]+x*self.co-y*self.si,self.xy[1]+x*self.si+y*self.co
 def surface(self,x,y):return top(*self.geo(x,y))-self.elev
 def section(self,s,mat=0):
  if self.current and (not self.parts or self.parts[-1][0]!=len(self.f)):self.parts.append([len(self.f),self.current])
  self.current=s;self.mat=mat
 def extend(self,v,c,lit=BLANK,m=None):
  start=len(self.v)
  self.v.extend(v);self.rgb.extend([rgb(c)]*len(v));self.lights.extend([(*lit,self.mat if m is None else m)]*len(v))
  return start
 def tri(self,a,b,c,color,lit=BLANK,m=None):
  n=self.extend((a,b,c),color,lit,m);self.f.append((n,n+1,n+2))
 def q(self,a,b,c,d,color,lit=BLANK,m=None):
  n=self.extend((a,b,c,d),color,lit,m);self.f.extend(((n,n+1,n+2),(n,n+2,n+3)))
 def mesh(self,v,t,col,lit=BLANK,m=None):
  i=self.extend(v,col,lit,m);self.f.extend((np.asarray(t)+i).tolist())
 def block(self,x,y,z,w,d,h,c,lit=BLANK,m=None,a=0):
  # Flat-shaded architectural boxes. Horizontal angle is counterclockwise from +x.
  if min(w,d,h)<=1e-5:return
  co=cos(a);si=sin(a);xl=w*co*.5;yl=w*si*.5;xd=-d*si*.5;yd=d*co*.5
  p=[(x+xl*i+xd*j,y+yl*i+yd*j,z+h*k*.5) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
  for i in range(4):
   j=(i+1)%4;self.q(p[i],p[j],p[j+4],p[i+4],c,lit,m)
  self.q(*p[4:],c,lit,m);self.q(p[0],p[3],p[2],p[1],c,lit,m)
 def beam(self,a,b,w,h,c,lit=BLANK,m=None):
  A=np.asarray(a,'f8');B=np.asarray(b,'f8');d=B-A
  if np.linalg.norm(d)<1.e-5:return
  if abs(d[0])+abs(d[1])<1.e-6:
   self.block(*((A+B)*.5),w,h,abs(d[2]),c,lit,m);return
  f=unit(d);u=unit(np.array([-f[1],f[0],0]))*w*.5;t=unit(np.cross(f,u))*h*.5
  p=np.vstack([pt+i*u+j*t for pt in (A,B) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
  for i in range(4):
   j=(i+1)%4;self.q(p[i],p[j],p[j+4],p[i+4],c,lit,m)
  self.q(*p[4:],c,lit,m);self.q(p[0],p[3],p[2],p[1],c,lit,m)
 def strip(self,pts,w,h,c,lit=BLANK,m=None):
  for a,b in zip(pts,pts[1:]):self.beam(a,b,w,h,c,lit,m)
 def loft(self,groups,c,lit=BLANK,m=None,smooth=False):
  # each row is a ring of vertices, last repeats first if closed
  if smooth:
   v=np.asarray(groups);n=len(v[0]);ix=np.arange(n*len(v)).reshape(-1,n)[:-1,:-1].flatten()
   f=np.stack((ix,ix+1,ix+1+n,ix,ix+1+n,ix+n),1).reshape(-1,3)
   self.mesh(v.reshape(-1,3),f,c,lit,m)
  else:
   for row,r in zip(groups,groups[1:]):
    for a,b,g,h in zip(row,row[1:],r,r[1:]):self.q(a,b,h,g,c,lit,m)
 def revolve(self,x,y,profile,c,lit=BLANK,m=None,N=16,d=1,smooth=True,spin=0,caps=True):
  a=np.linspace(0,2*pi,N+1)+spin
  cols=np.cos(a);rows=np.sin(a)
  rings=[np.column_stack([cols*max(.0001,r)+x,rows*(d*max(.0001,r))+y,np.full(N+1,z)]) for z,r in profile]
  self.loft(rings,c,lit,m,smooth)
  if caps:
   for row,sign in [(rings[0],-1),(rings[-1],1)]:
    if np.linalg.norm(row[0,:2]-(x,y))<.002:continue
    for i in range(N):self.tri((x,y,row[0,2]),row[i],row[i+sign if i>0 or sign>0 else N-1],c,lit,m)
 def ellipsoid(self,x,y,z,rx,ry,rz,c,lit=BLANK,m=None,N=14,K=8,smooth=True):
  self.revolve(x,y,[(z+rz*sin(q),rx*cos(q)) for q in np.linspace(-pi/2,pi/2,K+1)],c,lit,m,N,ry/rx,smooth,caps=False)
 def pipe(self,a,b,r,c,lit=BLANK,m=None,N=8,r2=None,caps=True):
  A=np.asarray(a,'f8');B=np.asarray(b,'f8')
  if np.linalg.norm(B-A)<1e-6:return
  f=unit(B-A);u=unit(np.cross(f,[0,1,0] if abs(f[2])>.97 else [0,0,1]));t=np.cross(f,u)
  ang=np.linspace(0,2*pi,N+1)
  circ=np.cos(ang[:,None])*u+np.sin(ang[:,None])*t
  bot=A+r*circ;cap=B+(r if r2 is None else r2)*circ
  self.loft((bot,cap),c,lit,m,True)
  if caps:
   for i in range(N):
    self.tri(A,bot[i+1],bot[i],c,lit,m);self.tri(B,cap[i],cap[i+1],c,lit,m)
 def line(self,pts,r,c,lit=BLANK,m=None,N=6,caps=False):
  for a,b in zip(pts,pts[1:]):self.pipe(a,b,r,c,lit,m,N,None,caps)
 def extrude(self,g,low,hi,c,lit=BLANK,m=None,fn=None,tops=True):
  # Accept horizontal and other sketch planes and local affine placements.
  def p(a,h):return fn(a[0],a[1],h) if fn else (a[0],a[1],h)
  if tops:
   for v,t in triangulate(g):
    self.mesh([p(r,hi) for r in v],t,c,lit,m)
    if low!=hi:self.mesh([p(r,low) for r in v],t[:,::-1],c,lit,m)
  if low==hi:return
  for face in sh.get_parts(g):
   if face.geom_type!='Polygon':continue
   for ring in [face.exterior,*face.interiors]:
    for a,b in zip(ring.coords,ring.coords[1:]):
     self.q(p(a,low),p(b,low),p(b,hi),p(a,hi),c,lit,m)
 def luminaire(self,x,y,z,r,intensity=.51,color=0):
  # Lightweight footprints of the actual local lights for the night shader.
  if not hasattr(self,'pools'):self.pools=[]
  self.pools.append([round(t,4) for t in (*self.geo(x,y),self.elev+z,r,intensity,color)])
 def export(self,glb,name,span=None,**data):
  if hasattr(self,'pools'):data['pools']=self.pools
  self.section('')
  if not self.f:raise ValueError('empty section '+name)
  x,n,z=np.asarray(self.v,dtype='f4').T
  p=np.column_stack([x*self.co-n*self.si,z,-(x*self.si+n*self.co)]).astype('f4')
  colors=np.column_stack([(linear(self.rgb)*255+.5).astype('u1'),np.full(len(z),255,dtype='u1')])
  code=np.asarray(self.lights,'f4')
  code[:,:3]=np.sqrt(code[:,:3].clip(0,8)/8)*255
  mat=glb.material(name,twoside=True,rough=.58)
  data.update(detail=True,sections=self.parts,center=list(self.xy),elevation=self.elev,extent=span or round(float(z.max()),2))
  glb.mesh(name,p,np.asarray(self.f),mat,colors=colors,translate=[self.xy[0],self.elev,-self.xy[1]],extras=data)
  glb.j['meshes'][-1]['primitives'][0]['attributes']['_LUMEN']=glb.acc((code+.5).astype('u1'))
  if hasattr(self,'panels'):
   film=np.zeros((len(z),2),'u2');loc=np.asarray(self.panels)
   ids=loc[:,0].astype('i4')
   film[ids]=np.rint(loc[:,1]*65535).astype('u2')[:,None]*[1,0]
   film[ids+1]=np.rint(loc[:,2]*65535).astype('u2')[:,None]*[1,0]
   film[ids+3,0]=film[ids,0];film[ids+2,0]=film[ids+1,0]
   film[ids+2,1]=65535;film[ids+3,1]=65535
   glb.j['meshes'][-1]['primitives'][0]['attributes']['TEXCOORD_0']=glb.acc(film,norm=True)
  return len(self.f)
def publish(g,key):
 file=ASSET/(key+'.glb');tot=g.write(file)
 print(key,round(file.stat().st_size/1e6,2),'MB',tot,'triangles',[(r['name'],r['extras'].get('extent')) for r in g.j['nodes']])
 return tot
