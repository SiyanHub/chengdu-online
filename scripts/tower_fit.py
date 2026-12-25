"""Spatial tests for upward correction of missing residential heights.
Alternate CBMF traces augment only the other folds, with reduced weight.
Assign the whole family of paired polygons to its original hold-out fold.
"""
from shadow_test import *
import re
def use(names):
 blacklist='cmab|cn9min|cn49med|dsmStd|^shade|^cold|greyMin|greyMax|greyMean|greyStd|^ndviStd|shadowStd|nirMean|nirStd|castBack|valueBack|blueBack|blueDip|blueStd|^nearcoverageVR|nearcn9|neardirt|nearcbRaw0|nearelongate|nearnote|nearwidth1|nearlength1|neardc|neararea|soil|water'
 return np.array([i for i,n in enumerate(names) if not re.search(blacklist,n,re.I)])
def training(f):
 ids,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Z,meta=data('shadow_paired')
 train=fold!=f
 ok=train[pairs]
 cols=use(names)
 # Balance alternative geometries of one building against unique references.
 weight=np.ones(len(X),'f4')
 weight[pairs]=.64
 aux=.36*np.clip(meta[:,0]/.525,.55,1.)
 WT=np.r_[weight[train],aux[ok]]
 heights=np.r_[t[train,0],t[pairs[ok],0]]
 Q=np.vstack([X[train][:,cols],Z[ok][:,cols]])
 return Q,heights,WT,cols,X[~train][:,cols],Z[~ok][:,cols]
def fit(X,y,w,seed):
 opts=dict(max_iter=167,learning_rate=.063,max_leaf_nodes=14,min_samples_leaf=36,l2_regularization=7.4,early_stopping=False,max_features=.735,random_state=seed)
 flag=HGC(**opts).fit(X,y>=47,sample_weight=w)
 central=HGB(**opts).fit(X,y,sample_weight=w)
 hi=y>=43.
 detail=HGB(**{**opts,'max_iter':95,'max_leaf_nodes':8,'learning_rate':.054,'min_samples_leaf':43}).fit(X[hi],y[hi].clip(43.,145.),sample_weight=w[hi])
 return flag,central,detail
def predict(m,X):
 a,b,c=m
 return np.column_stack((a.predict_proba(X)[:,1],b.predict(X).clip(3.,180.),c.predict(X).clip(45.,145.)))
def estimate_high(raw):
 p,mean,high=raw.T
 trust=np.clip((p-.37)*2.,0.,1.)
 return mean+(high-mean)*trust*.68
def runfold(k):
 with threadpool_limits(2):
  X,y,w,cols,osm,cb=training(k)
  m=fit(X,y,w,882)
  if k==10:
   save('tower_fit',(m,cols));return
  save('tower_folds/'+str(k),(m,cols))
  return k,predict(m,osm),predict(m,cb)
def run():
 start=now()
 Path('cache/tower_folds').mkdir(exist_ok=True)
 a,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Y,meta=data('shadow_paired')
 out=np.zeros((len(X),3),'f4');check=np.zeros((len(Y),3),'f4')
 print('Features',len(use(names)),flush=True)
 with ProcessPoolExecutor(5)as pool:
  for w in pool.map(runfold,[0,1,2,3,4,10]):
   if w:
    k,u,v=w
    out[fold==k]=u;check[fold[pairs]==k]=v
    print('Fold',k,len(u),len(v),round(now()-start,2),flush=True)
 save('tower_oof',(out,check))
 print('Training duration',round(now()-start,2))
def examine():
 a,X,xy,t,old,fold,names=data('shadow_train')
 pairs,Y,meta=data('shadow_paired')
 out,check=data('tower_oof')
 for label,q,v in [('osm',np.arange(len(X)),out),('cb',pairs,check)]:
  y=t[q,0];z=estimate_high(v)
  for threshold in [.35,.53,.65,.75,.85,.95]:
   group=v[:,0]>=threshold
   print(label,threshold,int(group.sum()),np.round([np.mean(y[group]>=47.),np.mean(y[group]<23.),np.mean(y[group]),np.mean(z[group]),np.median(np.abs(y[group]-z[group])),np.mean(np.abs(y[group]-z[group]))],2))
if __name__=='__main__':
 if 'test' not in sys.argv:run()
 examine()
