"""Local translations inferred only from other, independently paired shapes.

The fitted vector is used to test a hypothesis about a duplicated footprint,
never to move real geometry. All inputs and outputs stay in the local preview.
"""
from collections import Counter
import pickle
from ghosts_scan import (LOCAL,cKDTree,centred,data,evidence,
                         np,s,tiles)

def build(T):
 k=T['key']
 # These CB outlines survived the original OSM merge, before downstream
 # road cuts. Controls include earlier, parked observations. They have no
 # authority to alter the current footprint or the protected source list.
 cb,numbers,_,_=data('cb/'+k)
 osm=[r for r in data('ob/'+k)if not r[4]and not r[9].get('_parent')]
 shapes=np.concatenate([cb,np.array([r[0]for r in osm])])
 ids=np.array(['c'+str(i)for i in numbers]+[r[1]for r in osm])
 batches=np.r_[numbers.astype('i8'),np.zeros(len(osm),'i8')]
 area=s.area(shapes)
 good=(area>82)&(area<4200)&(s.get_num_geometries(shapes)==1)&s.is_valid(shapes)
 g=shapes[good];ids=ids[good];batches=batches[good];area=area[good]
 xy=s.get_coordinates(s.centroid(g))
 M=evidence(k)
 roof=np.array([M[i][1][0]if i in M and M[i][1][10]>=97 and abs(M[i][0]-a)<.05 else -1 for i,a in zip(ids,area)],int)
 # Search the same broad disk for *every* potential match, including those
 # that disagree with any candidate's own displacement and near-zero shifts.
 cbidx=np.where(batches>0)[0];refs=np.where((roof>=60)&(batches==0))[0]
 c=np.empty((0,),int)
 if len(cbidx)and len(refs):
  N=cKDTree(xy[refs]).query_ball_point(xy[cbidx],106.)
  i=np.repeat(cbidx,[len(row)for row in N])
  j=refs[np.concatenate(N).astype(int)]
  keep=(area[i]>.47*area[j])&(area[j]>.47*area[i])
  i,j=i[keep],j[keep]
 else:i,j=c,c
 if len(i):
  core=centred(g,xy)
  overlaps=s.area(s.intersection(core[i],core[j]))
  shape=overlaps/(area[i]+area[j]-overlaps)
 else:shape=np.empty(0,float)
 keep=shape>=.50
 i,j,shape=i[keep],j[keep],shape[keep]
 used=np.unique(np.r_[i,j])
 idx=np.full(len(g),-1,int);idx[used]=np.arange(len(used))
 return dict(ids=ids[used],batches=batches[used],xy=xy[used],roof=roof[used],
   size=area[used],a=idx[i],b=idx[j],score=shape)

def support(T):
 with open(LOCAL/(T['key']+'.support.pkl'),'rb')as handle:return pickle.load(handle)

def prepare():
 report=Counter()
 for n,T in enumerate(tiles('all')):
  D=build(T)
  f=LOCAL/(T['key']+'.support.pkl')
  with f.open('wb')as handle:pickle.dump(D,handle,pickle.HIGHEST_PROTOCOL)
  report.update(tiles=1,pairs=len(D['a']))
  if n%15==0:print(n,'tiles prepared',flush=True)
 print(dict(report))

if __name__=='__main__':prepare()
