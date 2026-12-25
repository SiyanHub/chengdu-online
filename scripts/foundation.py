"""Accurate local cuts in the terrain mesh. A reversible cap stays available for
coarse display. Fine architectural models can have stairs below nominal grade.
"""
from placekit import *
from base import T
import pyogrio
from shapely import affinity

def find_in(layer,bbox,source='city/Chengdu_vectors.gpkg'):
 info,_,wkb,fields=pyogrio.raw.read(source,layer=layer,bbox=bbox)
 return {r[0]:g for g,*r in zip(sh.from_wkb(wkb),*fields)}
def into(g,p):
 c,s=p.co,p.si;X,Y=p.xy
 return affinity.affine_transform(g,(c,s,-s,c,-c*X-s*Y,s*X-c*Y))
def outside(g,p):
 return affinity.affine_transform(g,(p.co,-p.si,p.si,p.co,*p.xy))
def plaza():
 return find_in('paving',(-15,0,15,22))['w1395271422']
def patch(v,f,no,tex,i,j):
 # Subdivide affected triangles along slab outlines. Duplicate seam coordinates
 # with identical y and uv. First n faces hold the permanent terrain.
 caps=[]
 if (i,j)==(0,0):
  caps=[('tianfu',plaza()),('science',outside(sh.box(-40,-18,40,9),Place(.97,245.2,.0248,-5.13)))]
 if (i,j)==(-11,6) and Path('cache/nsulawn.json').is_file():
  from base import read
  caps.append(('nsulawn',sh.from_geojson(read('cache/nsulawn.json'))))
 if (i,j)==(-11,6) and Path('cache/nsufield.json').is_file():
  from base import read
  caps.append(('nsufield',sh.from_geojson(read('cache/nsufield.json'))))
 if (i,j)==(0,-2) and Path('cache/skp.json').is_file():
  from base import read
  caps.append(('skp',sh.from_geojson(read('cache/skp.json'))))
 if (i,j)==(-3,5) and Path('cache/queqiao.json').is_file():
  from base import read
  caps.append(('queqiao',sh.from_geojson(read('cache/queqiao.json'))))
 if not caps:return v,f,no,tex,None
 ids=np.asarray(f).reshape(-1,3);coords=v[:,[0,2]]*[1,-1]+[i*T,j*T]
 normals=no.tolist();positions=v.tolist();uv=tex.tolist();inside={}
 for key,g in caps:
  v=np.asarray(positions);no=np.asarray(normals);tex=np.asarray(uv)
  coords=v[:,[0,2]]*[1,-1]+[i*T,j*T]
  l,b,r,u=g.bounds
  points=coords[ids];mx=points.max(axis=1);mn=points.min(axis=1)
  test=(mx[:,0]>=l)&(mx[:,1]>=b)&(mn[:,0]<=r)&(mn[:,1]<=u)
  pieces=[];topside=[]
  for tri in ids[test]:
   t=sh.Polygon(coords[tri])
   if not g.intersects(t):pieces.append(tri);continue
   if g.covers(t):topside.append(tri);continue
   for shape,logical in [(t-g,pieces),(t&g,topside)]:
    for p,tr in triangulate(shape):
     w=np.column_stack([p,np.ones(len(p))])@np.linalg.inv(np.column_stack([coords[tri],np.ones(3)]))
     off=len(positions)
     positions.extend((w@v[tri]).tolist());normals.extend((w@no[tri]).tolist());uv.extend((w@tex[tri]).tolist())
     logical.extend((tr+off).tolist())
  inside[key]=topside
  ids=np.concatenate([ids[~test],np.array(pieces,dtype='i4').reshape(-1,3)])
 extras=dict(permanent=int(len(ids)),slabs={})
 for key,logical in inside.items():
  extras['slabs'][key]=[int(len(ids)),len(logical)]
  ids=np.concatenate([ids,np.array(logical,'i4')])
 return np.array(positions,'f4'),ids,np.array(normals,'f4'),np.array(uv,'f4'),extras
