"""Conservative correction for unsurveyed urban heights. Original values kept in a separate lookup.
We do not overwrite explicit, level-derived or manually reviewed records. See validation report.
"""
from estimate import *
def propose(X,old,raw):
 # Differentiate buildings that have any support from the footprint shapes represented by OSM.
 d=lambda k:X[:,names.index(k)]
 h=np.maximum(old,2.95)
 pred=empirical(raw)
 concordance=np.abs(np.log(raw[:,0]/raw[:,1]))
 hi=d('area')>116
 context=(d('near140')>=13)|(d('dsmMax')>=14)|np.isfinite(d('cmab'))
 cnh=d('cn9p')
 visible=(cnh>0)|np.isfinite(d('cmab'))|(d('dsmMax')>7)
 cb=np.isfinite(d('cb'))
 direct=(h>11.99)&(h<150)
 support=(concordance<.353)&(d('area')>=60)&(d('area')<=4550)&(d('minWidth')>=2.62)&(d('aspect')<7.5)&(d('relief')<23)&visible
 # Cautious with small structures, isolated objects, and very high estimates.
 support&=(context|((h>21)&(d('area')<265)))
 support &= (~cb|((h>=14.)&hi)|(pred<h*.732))
 support &= (~((h>=70)&(d('area')>=410)&(pred<h*.7))|np.isfinite(d('cmab')))
 support &= (direct|(hi&(h>8.65)&(pred>1.81*h)&(d('dsmMax')>10)))
 weight=np.where(cb,.70,.78)
 # Prevent applying unsupported height jumps to low-rise ancillary structures.
 limited=np.clip(pred,h*.29,h*np.where((h<16)&(d('dsmMax')<15),1.66,np.where(d('area')>421,3.56,2.09)))
 final=(1-weight)*h+weight*limited
 keep=support&(np.abs(final-h)>=np.maximum(2.68,.14*h))
 return np.where(keep,final,h),keep
def check():
 ids,X,xy,t,pred,fold=data('heldout')
 y=t[:,0];old=baseline(X,names)
 result,k=propose(X,old,pred)
 k &= (t[:,2]!=2)
 result=np.where(k,result,old)
 dataout={'rule':'calibrate.py, screening fixed after the initial cross-validator. Exploratory comparison, no independent survey test.', 'columns':['n','reference mean','model mean','median |diff|','mean |diff|','p90 |diff|','mean rel %','within 5 m %'],'regions':{}}
 for cat,a in buckets(X,t,names).items():
  def row(mask):return [stats(y[mask],f[mask]) for f in [old,result]]
  dataout['regions'][cat]=[row(a),row(k&a)]
  if cat in ('metres','residential','reference','h_gt_50','cb_region','grid_region','urban','large','small','tight'):
   print(cat,'n',int((a&k).sum()),'of',int(a.sum()),'all',*[u[3:6] for u in row(a)])
 dump('checks/v2/height_blend.json',dataout,True)
def infer(models):
 # Batch inference; the saved index is array-aligned with the original unmodified rows.
 envelope=Path('cache/inferred')
 envelope.mkdir(exist_ok=True)
 paths=sorted(Path('cache/regress').glob('*.pkl'))
 summary=[];total1=total2=0;start=now()
 for lo in range(0,len(paths),45):
  groups=[data('regress/'+f.stem) for f in paths[lo:lo+45]]
  X=np.concatenate([g[1] for g in groups]);rows=np.concatenate([g[3] for g in groups])
  heights=rows[:,0];area=X[:,0]
  eligible=(rows[:,3]>0)&(heights>=8.62)&(area>=60)&(area<=4550)
  # Factory roofs, narrow spires and very small outbuildings are excluded from this regressor.
  eligible&=(rows[:,2]!=2)
  ii=np.where(eligible)[0]
  tmp=np.zeros_like(heights)
  if len(ii):
   raw=predict(models,X[ii])
   value,good=propose(X[ii],heights[ii],raw)
   a=ii[good];tmp[a]=value[good]
   total1+=len(a)
  # Separate geometric moderation for tiny implausible remote-height samples.
  flags=np.zeros(len(X),'u1');flags[tmp>0]=1
  isCB=np.concatenate([np.char.startswith(g[0],'c') for g in groups])
  slim=isCB&(area<380)&(heights>21)&(heights>4.45*np.sqrt(area))
  small=slim&(area<60)
  final=np.minimum(heights*.618,np.maximum(6.,np.sqrt(area)*2.14))
  final=np.where(tmp>0,np.minimum(tmp,final),final)
  tmp[slim]=final[slim]
  flags[slim]=2;total2+=int(slim.sum())
  start1=0
  for f,(ids,q,p,tg) in zip(paths[lo:lo+45],groups):
   stop=start1+len(ids);take=np.where(flags[start1:stop]>0)[0]
   anchor={str(ids[i]):[round(float(tmp[start1+i]),2),int(flags[start1+i])] for i in take}
   save('inferred/'+f.stem,anchor)
   summary.append([f.stem,len(anchor),int((flags[start1:stop]==2).sum())])
   start1=stop
  if lo%135==0:print(lo,total1,total2,'sec',round(now()-start,2),flush=True)
 dump('checks/v2/inference_totals.json',{'proposed':sum(r[1] for r in summary),'shapeFlags':total2,'keyed':summary},True)
if __name__=='__main__':
 names=read('cache/predictors.json')
 with threadpool_limits(3):
  check()
  if 'check' not in sys.argv:infer(data('height_estimator'))
