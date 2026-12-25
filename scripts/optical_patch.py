"""Extract a small patch centred on every footprint for spatial tests.
Four original optical bands, 2024 categorical building support and 1 m
canopy heights in each patch. Pixels are ancillary data, no new imagery.
"""
from shadow_inputs import *
import shadow_inputs as sh
from extract import batch

HALF=12
SIZE=HALF*2
def scene(key,xy):
 g=xy
 y,x=np.mgrid[-HALF:HALF,-HALF:HALF]
 h=np.int32(np.rint((g[:,0]-L)*.125)).clip(HALF,sh.bands[0].shape[1]-HALF)
 v=np.int32(np.rint((U-g[:,1])*.125)).clip(HALF,sh.bands[0].shape[0]-HALF)
 data0=np.zeros((len(g),SIZE,SIZE,6),'u1')
 row=v[:,None,None]+y;col=h[:,None,None]+x
 for j,band in enumerate(sh.bands):data0[:,:,:,j]=band[row,col]
 x0=L+h*8;n0=U-v*8
 left,b,right,top=rect(*map(int,key.split('_')))
 for k,name in enumerate(['lc','chm']):
  field=array(key,name)
  if field is None or len(field)<1024:
   data0[:,:,:,k+4]=127 if k==0 else 0;continue
  if k==0:field=np.where(field==6,255,np.where(field==0,127,0)).astype('u1')
  else:field=(np.minimum(field,25)*10).astype('u1')
  sample=cv2.resize(field,(512,512),interpolation=cv2.INTER_AREA)
  a=(x0-left)//8;c=(top-n0)//8
  data0[:,:,:,k+4]=sample[(c[:,None,None]+y).clip(0,511),(a[:,None,None]+x).clip(0,511)]
 return data0
def work(key):
 ids,Z,names,idx=data('shadow/'+key)
 oid,X,xy,t=data('regress/'+key)
 pts=xy[idx]
 base=scene(key,pts)
 return ids,base
def run():
 ids,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Y,meta=data('shadow_paired')
 output=np.zeros((len(X),SIZE,SIZE,6),'u1')
 index=dict(zip(ids,range(len(ids))))
 start=now()
 with ProcessPoolExecutor(5,initializer=init) as ex:
  for row,p in enumerate(ex.map(work,[f.stem for f in cache.glob('*.pkl')])):
   o,patch=p;output[[index[i] for i in o]]=patch
   if row%40==0:print(row,round(now()-start,2),flush=True)
 np.save('cache/optical.npy',output)
 print('Bands',output.shape,output.mean(axis=(0,1,2)))
if __name__=='__main__':run()
