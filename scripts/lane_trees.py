"""Compile sparse, reversible exclusions for likely crowns on playing surfaces.
Keep both original tile files and all mapped tree records. Rebuild after sports or wood.
"""
from base import *
def run():
 areas=defaultdict(list);entries=read('city/v2/sport/summary.json')
 for key in entries:
  for g,ref,sport in data('sport-seen/'+key):
   g=g.buffer(.85)
   x,y,u,v=tile_of(np.asarray(g.bounds))
   for i in range(x,u+1):
    for j in range(y,v+1):areas[tid(i,j)].append(g)
 hidden={};labels=Counter()
 for k,polys in areas.items():
  p=Path('city/v2/wood/'+k+'.bin')
  if not p.is_file():continue
  l,_,_,u=rect(*map(int,k.split('_')))
  v=np.fromfile(p,'<i2').reshape(-1,6)
  g=s.union_all(polys);s.prepare(g)
  P=(v[:,5]>>8)
  ids=np.where(s.contains_xy(g,l+.2*v[:,0],u-.2*v[:,1]))[0]
  labels.update(P[ids].tolist())
  infer=ids[P[ids]>=3]
  if len(infer):hidden[k]=infer.tolist()
 dump('city/v2/sport/prune.json',hidden)
 print('field mask',sum(map(len,hidden.values())),labels,len(hidden))
if __name__=='__main__':run()