"""Combine the five spatially held-out optical networks on unknown buildings.
The primary detector had no access to imagery-classifier outputs.
"""
from optical_model import *
from collections import Counter
def score():
 keys=[];pics=[];polygons=[];groups=[]
 root=Path('city/v2')
 for f in sorted(Path('cache/tower_predictions').glob('*.pkl')):
  k=f.stem
  ids,xy,t,predictors,photo=data('tower_predictions/'+k)
  keys+=[k]*len(ids)
  pics.append(photo)
  rows=read(root/'solid'/(k+'.json'))
  zone=np.fromfile(root/'precinct'/(k+'.bin'),'<u2')
  assert len(rows)==len(zone)
  info={v[1]:(v,int(q)) for v,q in zip(rows,zone)}
  a,X,_,_=data('regress/'+k)
  lut={o:i for i,o in enumerate(a)}
  feat=X[[lut[o]for o in ids]]
  polygons.extend([info.get(o,([],0)) for o in ids])
  groups.append((ids,xy,t,predictors,feat))
 ids,xy,t,out,X=[np.concatenate(v) for v in zip(*groups)]
 print('Polygons',len(ids),Counter(v[5] if v else '-'for v,_ in polygons),flush=True)
 img=normalized(torch.from_numpy(np.concatenate(pics)))
 full=[]
 for f in range(5):
  m=Blocks().to(memory_format=torch.channels_last)
  m.load_state_dict(torch.load('cache/optical/'+str(f)+'.pt',map_location='cpu',weights_only=True))
  full.append(predict(m,img))
  print('Pass',f,flush=True)
 score=np.mean(full,0)
 save('tower_city',(keys,ids,xy,t,out,X,polygons,score))
if __name__=='__main__':score()
