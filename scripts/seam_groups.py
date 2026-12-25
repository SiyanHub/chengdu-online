"""Estimate local parallel offsets from other pairs, never from source IDs alone."""
from base import *
from scipy.spatial import cKDTree

def candidates():
 R,a,b,quality=data('seam_pairs')
 coords=np.column_stack([R['x'],R['n']])
 shift=coords[b]-coords[a]
 adjust=read('checks/merge.json')['adjustments']
 removed=np.zeros_like(coords)
 for k,offset in adjust.items():
  subset=(R['k']==k.encode())&(R['raw']>0)
  removed[subset]=offset[:2]
 # Compare source observations prior to any cross-tile registration. Distances
 # written in the result still refer to the actual rendered positions.
 raw=shift+removed[a]-removed[b]
 return R,a,b,quality,coords,shift,raw,removed

def search():
 start=now()
 R,a,b,quality,xy,d,raw,translation=candidates()
 mag=np.linalg.norm(d,axis=1)
 val=R['v']
 ca=val[a,0].astype(float)*.01;cb=val[b,0].astype(float)*.01
 others=val[a,1:6].max(axis=1)*.01
 cbpair=R['raw'][b]>0
 # Large similarly oriented strips must not match small square towers.
 axis=np.minimum(R['long'][a]/R['short'][a],R['long'][b]/R['short'][b])
 angular=np.abs(np.sin(R['angle'][a]-R['angle'][b]))
 good=(angular<.46)|(axis<1.34)
 anchor=(ca<=.275)&(cb>=.56)&(quality>=.485)&good
 candidate=anchor&(ca<=.18)&(others<=.41)&(cb>=.64)&(mag>=14.)&(mag<=98.)&(R['area'][a]>=110)
 idx=np.flatnonzero(anchor)
 # Similar shape and unusually weak original rooftop evidence are necessary
 # but not enough. Leave each source-target pair out while voting for its offset.
 coord=np.column_stack((xy[a],raw*33.,cbpair.astype('f4')*720.))
 tree=cKDTree(coord[idx])
 pre=np.flatnonzero(candidate)
 groups=tree.query_ball_point(coord[pre],268.,p=np.inf,workers=1)
 print('Anchors',len(idx),'candidates',len(pre),'sources',len(np.unique(a[pre])),'near',sum(map(len,groups)),flush=True)
 selected=[]
 for i,lst in zip(pre,groups):
  if len(lst)<2:continue
  m=idx[lst]
  m=m[(a[m]!=a[i])&(b[m]!=b[i])&(np.abs(R['raw'][a[m]]-R['raw'][a[i]])<=4300)]
  if cbpair[i]:m=m[np.abs(R['raw'][b[m]]-R['raw'][b[i]])<=4300]
  if not len(m):continue
  radius=np.linalg.norm(xy[a[m]]-xy[a[i]],axis=1)
  delta=np.linalg.norm(raw[m]-raw[i],axis=1)
  valid=(radius<=258.)&(delta<=min(8.,3.45+.112*mag[i]))
  vote=(quality[m]+.24*(cb[m]-ca[m]))/(1.+radius/680.+delta*.056)
  aa=set();bb=set();agree=[]
  for j in np.argsort(-vote):
   if not valid[j]:continue
   pair=m[j]
   if a[pair] in aa or b[pair] in bb:continue
   aa.add(a[pair]);bb.add(b[pair]);agree.append(pair)
   if len(agree)>=16:break
  if not agree:continue
  match=np.array(agree,int)
  median=np.median(raw[match],axis=0)
  difference=float(np.linalg.norm(raw[i]-median))
  residual=np.linalg.norm(raw[match]-median,axis=1)
  spread=float(np.median(residual))
  score=float(quality[i]+.32*(cb[i]-ca[i])+.11*np.log2(1+len(match))-.03*difference-.015*spread)
  selected.append([int(i),len(match),score,difference,spread,median.tolist(),[int(t)for t in match]])
 order=sorted(selected,key=lambda r:-r[2])
 keep=defaultdict(list)
 for item in order:keep[int(a[item[0]])].append(item)
 print('Coherent sources',len(keep),'pairs',len(order),'elapsed',round(now()-start,2))
 print('Independent support counts',Counter(v[0][1]for v in keep.values()))
 save('seam_groups',dict(keep))
if __name__=='__main__':search()
