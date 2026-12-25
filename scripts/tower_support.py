"""Sample CHRUC inside the reference traces as well as the city candidates."""
from tower_inventory import crop,array,ProcessPoolExecutor
from extract import batch
from base import *

def one(segment):
 key,original,alternate,shift=segment
 lookup={o:g for g,o,*_ in data('ob/'+key)}
 lc=array(key,'lc')
 Z=[(j,crop(lookup[o],key,lc))for j,o in original]
 P=[]
 if alternate:
  g,ids,h,c=batch(Path('cache/cbraw')/(key+'.pkl'))
  positions={int(o):i for i,o in enumerate(ids)}
  for j,o in alternate:
   polygon=g[positions[o]]
   if any(shift):polygon=s.transform(polygon,lambda p:p+shift)
   P.append((j,crop(polygon,key,lc)))
 return Z,P

def main():
 labels,X,points,t,old,fold,names=data('shadow_train')
 pairs,Y,meta=data('shadow_paired')
 original=defaultdict(list);alternate=defaultdict(list)
 for i,p in enumerate(points):original[tid(*tile_of(p))].append((i,str(labels[i])))
 for j,p in enumerate(points[pairs]):alternate[tid(*tile_of(p))].append((j,int(meta[j,4])))
 adjust=read('checks/merge.json')['adjustments']
 osm=np.full(len(labels),np.nan)
 cb=np.full(len(pairs),np.nan)
 batches=[(k,v,alternate.get(k,[]),adjust.get(k,[0,0])[:2])for k,v in original.items()]
 start=now()
 with ProcessPoolExecutor(3)as pool:
  for a,b in pool.map(one,batches):
   for j,h in a:osm[j]=h
   for j,h in b:cb[j]=h
 assert np.isfinite(osm).all() and np.isfinite(cb).all()
 print('Map and alternate support',np.percentile(osm,[5,50,95]),np.percentile(cb,[5,50,95]),'sec',round(now()-start,1))
 save('tower_support',(osm,cb))

if __name__=='__main__':main()
