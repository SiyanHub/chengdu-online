"""Stress the screening rule on the smaller set of labelled OSM originals.

Secondary assessment only. Assign 8 km blocks to three folds. Exclude all
training observations within 650 m of a test reference, even across a cell
boundary. Both traces of an observation always share a split. Retraining
includes the old model, the tree models and the 6-band patch classifier.
No imagery re-extraction or inference over unlabelled city centres is done.
"""
from tower_gate import *
import tower_fit,estimate,calibrate
from sklearn.model_selection import GroupKFold
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits

def replay():
 import optical_model as optical
 torch=optical.torch
 torch.set_num_threads(2)
 ids,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Z,meta=data('shadow_paired')
 ncols=len(read('cache/predictors.json'))
 ref=data('tower_replay')
 calibrate.names=names
 image=optical.normalized(torch.from_numpy(np.load('cache/optical.npy')))
 starts=np.floor((xy+4000)/8000).astype(int)
 group=starts[:,0]*1000+starts[:,1]
 cols=tower_fit.use(names)
 weights=np.ones(len(X),'f4')
 weights[pairs]=.64
 aux=.36*np.clip(meta[:,0]/.525,.55,1.)
 cached=Path('cache/tower_stress');cached.mkdir(exist_ok=True)
 elapsed=now()
 with threadpool_limits(2):
  for f,(train,hold) in enumerate(GroupKFold(n_splits=3).split(X,t[:,0],group)):
   if (cached/(str(f)+'.pkl')).exists():continue
   distances=cKDTree(xy[hold]).query(xy[train],k=1)[0]
   valid=distances>=650
   test=np.zeros(len(ids),bool);test[hold]=True
   use=np.zeros(len(ids),bool);use[train[valid]]=True
   other=use[pairs]
   assert not np.any(test&use)
   assert not set(group[use]) & set(group[test])
   print('start fold',f,'train',use.sum(),'hold',test.sum(),'buffered',int((~valid).sum()),flush=True)
   baseline=estimate.fitted(X[use,:ncols],t[use,0],t[use,1])
   raw=estimate.predict(baseline,X[test,:ncols])
   proposal,ok=calibrate.propose(X[test],ref['prior'][test],raw)
   prior=np.where(ok,proposal,ref['prior'][test]).round(2)
   primary=np.vstack([X[use][:,cols],Z[other][:,cols]])
   h=np.r_[t[use,0],t[pairs[other],0]]
   w=np.r_[weights[use],aux[other]]
   model=tower_fit.fit(primary,h,w,882)
   out=tower_fit.predict(model,X[test][:,cols])
   torch.manual_seed(12793+f)
   net=optical.train(image,t[:,0],use,test)
   scores=optical.predict(net,image[test])
   meta2=dict(fold=f,train=int(use.sum()),test=int(test.sum()),excluded=int((~valid).sum()),min_distance_m=float(distances[valid].min()))
   save('tower_stress/'+str(f),(test,prior,out,scores,meta2))
   print('finish fold',f,'duration',round(now()-elapsed,1),flush=True)

def report():
 _,sample,labels,_,_=next(validation_sets())
 folds=np.full(len(labels),-1)
 records=[]
 for i in range(3):
  mask,prior,pred,vision,meta=data('tower_stress/'+str(i))
  assert np.all(folds[mask]==-1)
  folds[mask]=i
  sample.prior[mask]=prior;sample.prediction[mask]=pred;sample.vision[mask]=vision
  records.append(meta)
 assert np.all(folds>=0)
 new,on,valid=fix(sample)
 y=labels[:,0]
 def stat(mask):return summarize(sample.prior[mask],new[mask],y[mask])
 cuts={'all':np.ones(len(labels),bool),'tagged_metres':labels[:,1]==2,'level_derived':labels[:,1]==1,'below_23m':y<23,
       '23m_to_50m':(y>=23)&(y<50),'50m_and_over':y>=50,'prefix_subset':np.char.startswith(sample.ids,'w778')|np.char.startswith(sample.ids,'w779')}
 cuts.update({'fold_'+str(i):folds==i for i in range(3)})
 report=dict(protocol='Secondary sensitivity test. OSM mapped and level-derived heights. Three GroupKFold partitions of 8 km cells with at least 650 m centre spacing between all training and held-out OSM samples. The same residential screen is fixed in advance. No external survey.',folds=records,
             all=stat(np.isfinite(sample.prior)),screened=stat(valid),changed={k:stat(mask&on)for k,mask in cuts.items()})
 print(rounded(report['changed']['all']))
 dump('checks/v2/tower_stress.json',rounded(report),True)
if __name__=='__main__':replay();report()
