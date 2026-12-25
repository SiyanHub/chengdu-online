"""Compare city-wide changes by family without changing the current release."""
from base import *
import zipfile
P=Path('city/v2/solid')
Z=Path('cache/grammar-before.zip')
atlas=read('city/v2/precinct/guide.json');moving=Counter();form=Counter()
high=[];special={'w305085809','w653685132','w265252112','w314941786'}
with zipfile.ZipFile(Z) as archive:
 for name in archive.namelist():
  old=np.frombuffer(archive.read(name),np.uint8).reshape(-1,6)[:,0]
  fn=P/name
  new=np.fromfile(fn,np.uint8).reshape(-1,6)[:,0]
  if len(old)!=len(new):print('different sizes',name);continue
  shape=np.fromfile(fn.with_suffix('.form'),np.uint8)
  envelope=np.fromfile(Path('city/v2/precinct')/name,'<u2')
  assert len(shape)==len(new)==len(envelope)
  form.update({int(i):int(n) for i,n in enumerate(np.bincount(shape))})
  diff=old!=new
  moving.update([(int(m),int(n))for m,n in zip(old[diff],new[diff])])
  if not any(diff)and name[0] in '23456789':continue
  rows=read(fn.with_suffix('.json'))
  for i,r in enumerate(rows):
   if r[1]in special or diff[i] and (r[3]>=47 or r[8]>4000) and r[2]:
    zone=atlas[envelope[i]]
    high.append([r[1],r[2],r[3],r[7],r[8],int(old[i]),int(new[i]),int(shape[i]),zone[1]if zone else '',zone[2]if zone else '',r[12]or ''])
high.sort(key=lambda v:-v[2]);print('changed',sum(moving.values()),moving.most_common(14),'\nform',form)
print('big',len(high))
for r in [r for r in high if r[0]in special]+high[:15]:print(*r[:11])
dump('checks/v2/families.json',dict(moving={str(k):v for k,v in moving.items()},shape=form,changed=high),True)