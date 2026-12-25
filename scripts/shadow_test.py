"""Exploratory held-out tests. No production changes are made here.
Use the exact prior GroupKFold partition for every estimator comparison.
"""
from shadow_inputs import *
from estimate import empirical,baseline,stats
from sklearn.ensemble import HistGradientBoostingRegressor as HGB,HistGradientBoostingClassifier as HGC
from threadpoolctl import threadpool_limits
def dataset():
 ids,X,xy,t,old,fold=data('heldout')
 a={}
 for path in cache.glob('*.pkl'):
  labels,Z,names,ii=data('shadow/'+path.stem)
  a.update(zip(labels,Z))
 assert all(o in a for o in ids),len(a)
 stack=np.row_stack([a[o] for o in ids]) if hasattr(np,'row_stack') else np.vstack([a[o] for o in ids])
 return ids,np.hstack([X,stack]),xy,t,old,fold,read('cache/predictors.json')+names

def fit(X,Y,source):
 weight=np.where(source==2,1.18,1.)
 opts=dict(learning_rate=.072,max_iter=145,max_leaf_nodes=16,min_samples_leaf=37,l2_regularization=9.,early_stopping=False,max_features=.72,random_state=24)
 return [
  HGB(**opts,loss='squared_error').fit(X,Y,sample_weight=weight),
  HGB(**opts,loss='absolute_error').fit(X,Y,sample_weight=weight),
  HGC(**opts,loss='log_loss').fit(X,Y>=47,sample_weight=weight),
  HGB(**opts,loss='squared_error').fit(X,np.log(Y),sample_weight=weight)]
def predict(m,X):
 a,b,c,d=m
 return np.column_stack([a.predict(X).clip(2.9,167),b.predict(X).clip(2.9,167),c.predict_proba(X)[:,1],np.exp(d.predict(X)).clip(2.9,167)])
def train_fold(f):
 with threadpool_limits(2):
  _,X,xy,t,_,fold,_=data('shadow_train')
  train=fold!=f
  m=fit(X[train],t[train,0],t[train,1])
  return f,predict(m,X[~train])
def breakdown(X,names,t):
 y=t[:,0]
 d=lambda k:X[:,names.index(k)]
 return dict(all=np.ones(len(t),bool),meters=t[:,1]==2,levels=t[:,1]==1,home=t[:,2]==1,untyped=t[:,2]==0,
  cb=np.isfinite(d('cb')),no_cb=~np.isfinite(d('cb')),mid=(y>=12)&(y<42),lower=y<12,upper=y>=50,
  upper_home=(y>=50)&(t[:,2]==1),mid_home=(y>=12)&(y<42)&(t[:,2]==1),
  dense=d('near140')>16,outside=d('radius')>31000,core=d('radius')<14700,
  large=d('area')>=400,small=d('area')<200)
def diagnose(y,h):
 return [*stats(y,h),int(((y<23)&(h>=50)).sum()),int(((y>=50)&(h<23)).sum())]
def run(reuse=False):
 start=now()
 if not reuse:
  ids,X,xy,t,old,fold,names=dataset()
  print('Predictors',X.shape)
  assert not np.any(np.isinf(X))
  save('shadow_train',(ids,X,xy,t,old,fold,names))
  raw=np.zeros((len(ids),4),'f4')
  with ProcessPoolExecutor(5) as ex:
   for k,test in ex.map(train_fold,range(5)):
    raw[fold==k,:]=test
    print('fold',k,len(test),round(now()-start,2))
  save('shadow_oof',raw)
 else:
  ids,X,xy,t,old,fold,names=data('shadow_train');raw=data('shadow_oof')
 y=t[:,0]
 pred=(.26*raw[:,0]+.58*raw[:,1]+.16*raw[:,3])
 tables={}
 for cat,mask in breakdown(X,names,t).items():
  vals=[diagnose(y[mask],h[mask]) for h in [empirical(old),raw[:,0],raw[:,1],raw[:,3],pred]]
  tables[cat]=vals
  print(cat,vals[0],vals[-1],flush=True)
 dump('checks/v2/shadow_test.json',dict(validation='Same five spatial folds of 2 km squares as estimate.py. Mixed label sources, no measurement claim.',methods=['prior','raw squared','raw absolute','log squared','combined'],columns=['n','target mean','estimate mean','median absolute','mean absolute','p90 absolute','mean rel %','within 5m %','low as high','high as low'],results=tables),True)
if __name__=='__main__':run('reuse' in sys.argv)
