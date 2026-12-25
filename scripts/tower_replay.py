"""Reconstruct the old missing-height pipeline for the held-out buildings.

Run once after tower_fit.py and optical_model.py all. Contains no changes to
city tiles. Both traces of a building belong to its original 2 km fold.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='1'
from base import *
import estimate,calibrate
from threadpoolctl import threadpool_limits

def osm_inputs(ids,X,xy):
 from height import read_heights
 groups=defaultdict(list)
 outlines=np.empty(len(ids),object)
 use=['']*len(ids)
 zones=np.zeros(len(ids),'u2')
 for i,p in enumerate(xy):groups[tid(*tile_of(p))].append(i)
 for k,indices in groups.items():
  records={w[1]:w for w in data('ob/'+k)}
  in_zone={oid:q for q,es in data('precinct/'+k).items() for oid in es}
  for i in indices:
   r=records[ids[i]]
   outlines[i]=r[0];use[i]=r[7];zones[i]=in_zone.get(ids[i],0)
 # Same centre and up to four interior pixels used by buildings.preposm().
 mid=s.get_coordinates(s.point_on_surface(outlines))
 offsets=np.array([[0,0],[4,0],[-4,0],[0,4],[0,-4]])
 pts=mid[:,None,:]+offsets[None,:,:]
 grid=read_heights(pts.reshape(-1,2)).reshape(-1,5)
 for j in range(1,5):grid[~s.contains_xy(outlines,*pts[:,j,:].T),j]=0
 valid=(grid>0).sum(axis=1)
 med=np.ma.median(np.ma.masked_equal(grid,0),axis=1).filled(0.)
 med[valid<3]=grid[valid<3,0]
 good=(med>=3.)&(med<=125.)
 return np.where(np.isfinite(X[:,26]),X[:,26],np.where(good,med,np.nan)).round(2),np.array(use),zones

def alternate_centres(pairs,meta,xy):
 from extract import batch
 from optical_patch import init,scene
 init()
 groups=defaultdict(list)
 for j,pos in enumerate(xy[pairs]):groups[tid(*tile_of(pos))].append(j)
 points=np.zeros((len(pairs),2))
 img=np.zeros((len(pairs),24,24,6),'u1')
 shifts=read('checks/merge.json')['adjustments']
 for k,indices in groups.items():
  x,ids,h,c=batch(Path('cache/cbraw')/(k+'.pkl'))
  index={int(id):j for j,id in enumerate(ids)}
  sel=np.array([index[int(meta[j,4])]for j in indices])
  coords=s.get_coordinates(s.centroid(x[sel]))+shifts.get(k,[0,0])[:2]
  points[indices]=coords
  img[indices]=scene(k,coords)
 difference=np.abs(np.linalg.norm(points-xy[pairs],axis=1)-meta[:,3])
 assert difference.max()<.01,difference.max()
 return points,img

def calibrated(X,prior,raw):
 proposal,ok=calibrate.propose(X,prior,raw)
 return np.where(ok,proposal,prior).round(2)

def replay():
 ids,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Y,meta=data('shadow_paired')
 regions=np.floor(xy/2000).astype(int)
 assert len(np.unique(np.column_stack([regions,fold]),axis=0))==len(np.unique(regions,axis=0))
 assert len(np.unique(pairs))==len(np.unique(meta[:,4]))==len(pairs)
 assert np.allclose(Y[:,26],meta[:,1],atol=.001)
 calibrate.names=names
 ncols=len(read('cache/predictors.json'))
 start=now()
 prior,kind,zones=osm_inputs(ids,X,xy)
 print('OSM',np.isfinite(prior).sum(),len(kind),round(now()-start,2),flush=True)
 axy,pictures=alternate_centres(pairs,meta,xy)
 import optical_model as optical
 torch=optical.torch
 torch.set_num_threads(3)
 images=optical.normalized(torch.from_numpy(pictures))
 alternate=np.zeros((len(pairs),2),'f4')
 scores=np.zeros((len(pairs),len(optical.W)),'f4')
 print('CBMF',len(axy),round(now()-start,2),flush=True)
 with threadpool_limits(3):
  for f in range(5):
   train=fold!=f
   alt=fold[pairs]==f
   # Never evaluate the production regressor on curves seen in training.
   model=estimate.fitted(X[train,:ncols],t[train,0],t[train,1])
   prior_test=estimate.predict(model,X[~train,:ncols])
   discrepancy=np.max(abs(prior_test-old[~train]))
   print('fold',f,'rows',alt.sum(),'OCV replay max difference',float(discrepancy),'sec',round(now()-start,2),flush=True)
   assert discrepancy<.01
   alternate[alt]=estimate.predict(model,Y[alt,:ncols])
   net=optical.Blocks().to(memory_format=torch.channels_last)
   net.load_state_dict(torch.load('cache/optical/'+str(f)+'.pt',map_location='cpu',weights_only=True))
   scores[alt]=optical.predict(net,images[alt])
 save('tower_replay',dict(prior=prior,kind=kind,zones=zones,old=calibrated(X,prior,old),
      points=axy,paired=calibrated(Y,Y[:,26].round(2),alternate),scores=scores))
 print('Total seconds',round(now()-start,1))

if __name__=='__main__':replay()
