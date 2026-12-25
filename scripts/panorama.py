"""Municipal relief LOD. Edge spacing matches the 32 m interior tiles exactly.
The two levels share the same cover sources and unlit albedo.
"""
from terrain import *
from glb import GLB
from scipy.spatial import Delaunay
from PIL import Image
import ground,sys,cv2
from functools import lru_cache
dest=Path('city/v2')
rawgrid=Path('cache/palette')
side=128
@lru_cache(2)
def template(skip):
 r,c=np.mgrid[:129,:129];mask=((r%skip==0)&(c%skip==0))|(r==0)|(c==0)|(r==128)|(c==128)
 rows=r[mask];cols=c[mask]
 q=Delaunay(np.column_stack([cols,rows]))
 return rows,cols,q.simplices[:,::-1].copy()
def small(i,j,skip=4):
 l,b,r,u=rect(i,j)
 rows,cols,ids=template(skip)
 Lx=cols*STEP;Ly=rows*STEP
 X=(l-L)//STEP+cols;Y=(U-u)//STEP+rows
 G=ground.h;z=G[Y,X]
 gX=(G[Y,X+1]-G[Y,X-1])/(2*STEP)
 gZ=(G[Y+1,X]-G[Y-1,X])/(2*STEP)
 no=np.column_stack([-gX,np.ones(len(z)),-gZ])
 no/=np.linalg.norm(no,axis=1)[:,None]
 pos=np.column_stack([Lx-T/2,z,Ly-T/2]).astype('f4')
 uv=(pos[:,[0,2]]+T*.5)/T
 city=ground.limit
 if not city.covers(s.box(l,b,r,u)):
  cent=pos[ids][:,:,[0,2]].mean(1)
  ids=ids[s.contains_xy(city,i*T+cent[:,0],j*T-cent[:,1])]
  if not len(ids):return ground.mesh(i,j)
 return pos,ids,no,uv
def save_low(k,color,water):
 # Coarse daylight rendering of water. The detailed river shader is used at street scale.
 rawgrid.mkdir(exist_ok=True,parents=True)
 tmp=cv2.resize(color,(side,side),interpolation=cv2.INTER_AREA)
 wet=cv2.resize(water.astype('f4'),(side,side),interpolation=cv2.INTER_AREA)
 for c,v in enumerate([56,94,112]):
  tmp[:,:,c]=(tmp[:,:,c]+(v-tmp[:,:,c].astype('f4'))*wet).astype('u1')
 tmp.tofile(rawgrid/(k+'.rgb'))
def make():
 ground.init();pairs=tiles(ground.limit)
 xmin,xmax=min(i for i,j in pairs),max(i for i,j in pairs)
 ymin,ymax=min(j for i,j in pairs),max(j for i,j in pairs)
 nx,ny=xmax-xmin+1,ymax-ymin+1
 atlas=np.empty((side*ny,side*nx,3),'u1');atlas[:]=[79,100,76]
 for i,j in pairs:
  k=tid(i,j);x=(i-xmin)*side;y=(ymax-j)*side
  file=rawgrid/(k+'.rgb')
  atlas[y:y+side,x:x+side]=np.fromfile(file,dtype='u1').reshape(side,side,3)
 m=GLB(dict(lod='128 m, 32 m edges',origin=ORIGIN,credits='OSM, CBMF, Copernicus, ESA WorldCover, CHRUC, CHMv2, SinoLC-1. See SOURCES.md'))
 mat=m.material('成都 · 市域',jpeg=ground.jpg(Image.fromarray(atlas),90))
 for i,j in pairs:
  v,idx,n,uv=small(i,j)
  uv=(uv*(1-1/side)+.5/side+[i-xmin,ymax-j])/[nx,ny]
  m.mesh('C_'+tid(i,j),v,idx,mat,normals=n,uv=uv,translate=[i*T,0,-j*T])
 part=dest/'panorama.part';p=dest/'panorama.glb'
 count=m.write(part);part.replace(p)
 print('panorama',len(m.j['nodes']),count,len(m.bin))
 dump('checks/v2/panorama.json',dict(tiles=len(m.j['nodes']),triangles=count,bytes=p.stat().st_size,edgeStep_m=32))
if __name__=='__main__':make()
