"""Spatial cross-validation and height comparisons for mixed-date inference.
Height tags and level counts are proxies. Report errors against them, not survey accuracy.
No existing height or number of floors is used as a predictor, even from a neighbour.
"""
import os
os.environ['OMP_NUM_THREADS']='3'
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from base import *
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from sklearn.model_selection import GroupKFold
from threadpoolctl import threadpool_limits
import sys
def observations():
 q=[]
 for path in Path('cache/regress').glob('*.pkl'):
  ids,X,xy,t=data('regress/'+path.stem);used=t[:,1]>0
  if used.any():q.append((ids[used],X[used],xy[used],t[used]))
 ids,X,p,t=[np.concatenate(v) for v in zip(*q)]
 return ids,X,p,t
def fitted(X,y,source):
 # Optimise relative error in the presence of per-floor and remote-height uncertainty.
 w=np.where(source==2,1.24,1.)
 opts=dict(max_iter=162,learning_rate=.058,max_leaf_nodes=18,min_samples_leaf=44,l2_regularization=3.7,random_state=188,early_stopping=False)
 return [HGB(**opts,loss=loss).fit(X,np.log(np.maximum(2.8,y)),sample_weight=w) for loss in ('squared_error','absolute_error')]
def predict(models,X):
 return np.stack([np.exp(m.predict(X)) for m in models],axis=1).clip(2.95,175.)
def empirical(pred):return .53*pred[:,0]+.47*pred[:,1]
def stats(y,e):
 err=np.abs(y-e)
 if not len(y):return None
 return [int(len(y)),*map(lambda v:round(float(v),2),(np.mean(y),np.mean(e),np.median(err),np.mean(err),np.percentile(err,90),np.mean(err/np.maximum(y,5))*100,np.mean(err<5)*100))]
def baseline(X,names):
 d=lambda name:X[:,names.index(name)]
 cn=np.where(np.isfinite(d('cn9p')),d('cn9p'),d('cn'))
 return np.where(np.isfinite(d('cb')),d('cb'),cn)
def buckets(X,t,names):
 x=lambda n:X[:,names.index(n)]
 src=t[:,1];rr=t[:,2];truth=t[:,0]
 filter=np.isfinite(baseline(X,names))
 iscb=np.isfinite(x('cb'))
 result={'reference':filter,'metres':src==2,'inferred_from_levels':src==1,'residential':rr==1,'mapped_yes':rr==0,
 'cb_region':iscb,'grid_region':~iscb,'h_lt_12':truth<=12,'h_12_25':(truth>12)&(truth<=25),'h_25_50':(truth>25)&(truth<50),'h_gt_50':truth>=50,
 'small':x('area')<95,'rural':x('radius')>30000,'urban':x('radius')<14000,'large':x('area')>1200,
 'cb_small':iscb&(x('area')<130),'cmab':np.isfinite(x('cmab')),'tight':(x('near140')>30)&(x('area')>91)}
 for base,idx in [('cb',iscb),('grid',~iscb)]:
  for a,b in [(0,7),(7,12),(12,18),(18,25),(25,35),(35,50),(50,80),(80,500)]:
   result[f'{base}{a}-{b}']=idx&(baseline(X,names)>=a)&(baseline(X,names)<b)
 return {k:filter&v for k,v in result.items()}
def run():
 ids,X,xy,t=observations();y=t[:,0];src=t[:,1]
 names=read('cache/predictors.json')
 # Whole 2 km cells are assigned to a single fold. Fitting never sees their tags.
 groups=np.floor(xy/2000).astype(int)
 region=groups[:,0]*1000+groups[:,1]
 start=now();pred=np.zeros((len(y),2),'f4');fold=np.zeros(len(y),int)
 for f,(train,test) in enumerate(GroupKFold(n_splits=5).split(X,y,region)):
  m=fitted(X[train],y[train],src[train])
  pred[test]=predict(m,X[test]);fold[test]=f
  print('Group',f,'records',len(test),'blocks',len(np.unique(region[test])),'sec',round(now()-start,2))
 estimate=empirical(pred)
 base=baseline(X,names)
 compar={}
 for key,keep in buckets(X,t,names).items():
  compar[key]=[stats(y[keep],e[keep]) for e in [base,estimate]]
  print(key,compar[key][0],compar[key][1])
 save('heldout',(ids,X,xy,t,pred,fold))
 estimator=fitted(X,y,src)
 save('height_estimator',estimator)
 dump('checks/v2/height_models.json',dict(validation='5-fold GroupKFold · 2000m blocks, no neighbouring mapped heights or floor counts used as features. Mixed vintages. No survey claims.',columns=['n','reference mean','estimate mean','median |diff|','mean |diff|','p90 |diff|','mean rel %','within 5 m %'],methods=['CBMF or CNBH pixel median','spatially held out predicted'],rows=len(t),folds=5,blocks=len(np.unique(region)),comparison=compar),True)
if __name__=='__main__':
 with threadpool_limits(3):run()
