"""A small, local surface-height atlas for view-dependent reflections.
4m pixels, 256m overlap. Lossless RGB channels pack base height and identity.
"""
from buildings import *
from stock import stock
from functools import lru_cache
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
ROOT=Path('city/v2/field')
M=256
N=(T+2*M)//4
def init():
 global h,can
 h=raster('h')
 can=set(read('city/v2/geometry.json').keys())
@lru_cache(maxsize=20)
def get_rows(key):
 g=stock(key)[0]
 return np.asarray([r[0] for r in g]),np.array([r[3] for r in g]),np.asarray([r[8] for r in g])
def read_near(i,j,l,b,r,u):
 rows=[]
 for x in range(i-1,i+2):
  for y in range(j-1,j+2):
   k=tid(x,y)
   if k not in can:continue
   gg,heights,cen=get_rows(k)
   if (i,j)!=(x,y):
    good=(cen[:,0]>l-104)&(cen[:,0]<r+104)&(cen[:,1]>b-104)&(cen[:,1]<u+104)
    gg=gg[good];cen=cen[good];heights=heights[good]
   rows.extend(zip(gg,heights,cen))
 return rows
def one(k):
 i,j=map(int,k.split('_'))
 l,b,r,u=np.array(rect(i,j))+[-M,-M,M,M]
 tr=Affine(4,0,l,0,-4,u)
 a=read_near(i,j,l,b,r,u)
 g,z,p=zip(*a)
 height=sample(h,*np.array(p).T)+np.asarray(z)
 valid=(height<5400)&(height>-1010)
 ordered=np.where(valid)[0][np.argsort(np.asarray(z)[valid])]
 # Upper 16 bits keep top and lower 8 retain an independent colour seed (zero is ground).
 seq=ordered.astype('u4')
 stamp=(np.clip(np.rint((height[ordered]+1024)*10),1,65534).astype('u4')<<8)+1+(seq*3377)%254
 grid=features.rasterize([(g[ix],int(val)) for ix,val in zip(ordered,stamp)],out_shape=(N,N),transform=tr,dtype='uint32',fill=0)
 val=np.stack([grid>>16,grid>>8,grid],axis=-1).astype('u1')
 # PNG is a lossless integer data texture. The renderer decodes it as non-colour data.
 Image.fromarray(val).save(ROOT/(k+'.png'),compress_level=4)
 return k
if __name__=='__main__':
 ROOT.mkdir(exist_ok=True,parents=True)
 cells=read('city/v2/geometry.json')
 q=list(cells)
 q.sort(key=lambda k:sum(int(x)**2 for x in k.split('_')))
 if 'trial' in sys.argv:q=q[:10]
 if 'keys' in sys.argv:
  changed=[tuple(map(int,k.split('_'))) for k in sys.argv[sys.argv.index('keys')+1:]]
  q=[k for k in q if any(max(abs(a-c),abs(b-d))<=1 for a,b in changed for c,d in [map(int,k.split('_'))])]
 with ProcessPoolExecutor(5,initializer=init) as pool:
  for i,k in enumerate(pool.map(one,q)):
   if i%70==0:print(i,k)
 print('done',len(q))
