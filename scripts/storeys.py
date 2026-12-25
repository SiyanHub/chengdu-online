"""Read-back QA for storey grids and the eave height available to them."""
from base import *
from concurrent.futures import ProcessPoolExecutor
import sys
path=Path('city/v2/solid')
def one(k):
 a=np.fromfile(path/(k+'.bin'),'u1').reshape(-1,6).astype('f8')
 rows=read(path/(k+'.json'))
 hh=np.array([[r[3],r[6] or 0] for r in rows])
 shell=hh[:,0]-a[:,5]*.02
 pitch=a[:,2]>0
 fd=shell/np.maximum(1,a[:,4])
 home=np.isin(a[:,0],[1,2,3])
 house=pitch&home
 info=Counter()
 for mask,key in [(pitch,'sloped'),(house,'home'),(home & ~pitch,'flat_home'),(house&(hh[:,1]>0),'recorded_floors')]:
  info[key]=int(mask.sum())
  for h in [2.39,2.55,2.65,4.25]:
   test=(fd<h) if h<4 else (fd>h)
   info[key+'_lt_'+str(h) if h<4 else key+'_gt_'+str(h)]=int((test&mask).sum())
 return info
if __name__=='__main__':
 info=Counter()
 with ProcessPoolExecutor(6) as p:
  for r in p.map(one,read('city/v2/geometry.json'),chunksize=6):info.update(r)
 print(info)
 dump('checks/v2/storeys'+('_'+sys.argv[1] if len(sys.argv)>1 else '')+'.json',info,True)