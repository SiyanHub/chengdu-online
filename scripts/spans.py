"""Share the exact upper edge of the elevated street ribbons with their soffits.
The light and dark concrete bands model cantilevered girders, not surveyed sections.
Stores geometry already cut on each tile; the model needs no OSM queries at runtime.
"""
from base import *
from terrain import sample
from glb import linear
from functools import lru_cache
class SpanBook:
 def __init__(self,k):
  self.k=k;self.rows=[]
 def add(self,oid,rank,level,width,walk,B,heights,cover):
  # B is world x,n at the precise miter of transport.strip. Use float64 until tiling.
  self.rows.append((oid,rank,level,width,walk,B.reshape(-1,2,2),heights,cover))
 def write(self):
  Path('cache/spans').mkdir(exist_ok=True)
  save('spans/'+self.k,self.rows)

def deckheight(level,end0,end1,dist,L):
 ramp=min(72,max(1,L*.45))
 z=np.minimum(np.minimum(level,end0+(level-end0)*dist/ramp),end1+(level-end1)*(L-dist)/ramp)
 return np.maximum(.18,5.2*z)+.12
def surface(h,a,oid,level,ends,dist,L):
 v=sample(h,*a.T)+deckheight(level,*ends,dist,L)+.064
 if oid in ('w337786609','w260798760','w337779577'):
  center=(4225.,-10366.) if oid=='w337786609' else (4303.,-10384.)
  rise=np.clip((126.-np.linalg.norm(a-np.asarray(center),axis=1))/94.,0.,1.)
  v+=1.549*rise**2*(3.-2.*rise)
 return v
def under(rank,width):
 return 1.09 if rank in (8,9,10) or width>10 else .816 if rank>2 or width>3.69 else .449
def put(m,i,j):
 k=tid(i,j);path=Path('cache/spans/'+k+'.pkl')
 if not path.is_file():
  if Path('cache/traffic/'+k+'.pkl').exists() and any(r[4]>0 for r in data('traffic/'+k)[0]):raise FileNotFoundError('Run transport.py before surface_model.py '+k)
  return 0
 records=data('spans/'+k)
 positions=[];colors=[];tri=[];masks=defaultdict(list)
 vertex=0;start=0
 for oid,rank,level,W,walk,B,z,mask in records:
  # Deck top sits 5.8 cm below the asphalt. All offsets are normal to each local edge.
  B=B-[i*T,j*T]
  centre=np.mean(B,axis=1);right=B[:,1]-centre
  H=under(rank,W)
  if W>3.2:
   profile=[(-1.,.058),(1.,.058),(1.,.316*H),(.79,.39*H),(.728,H),(-.728,H),(-.79,.39*H),(-1.,.316*H)]
   c=[(102,109,111),(185,184,176),(136,141,137),(165,163,154),(104,112,109),(165,163,154),(136,141,137),(185,184,176)]
  else:
   profile=[(-1.,.058),(1.,.058),(1.,H),(-1.,H)]
   c=[(111,113,113),(171,170,159),(121,124,123),(171,170,159)]
  n=len(profile);side,dy=np.array(profile).T
  xy=centre[:,None,:]+right[:,None,:]*side[None,:,None]
  P=np.stack([xy[:,:,0],z[:,None]-dy[None,:],-xy[:,:,1]],axis=2)
  cols=np.column_stack([(linear(c)*255+.5).astype('u1'),np.full(n,255,dtype='u1')])
  idx=np.arange(len(z)*n,dtype='i4').reshape(-1,n)[:-1]
  # Each quad keeps an independent material and flat normal across sharp folds.
  order=np.stack([np.arange(n),np.roll(np.arange(n),-1)],axis=1).flatten()
  corners=P[:,order,:]
  ids=idx*2
  faces=(ids[:,:,None]+np.array([0,1,2*n,1,1+2*n,2*n])).ravel()
  positions.append(corners.reshape(-1,3).astype('f4'));colors.append(np.tile(np.repeat(cols,2,axis=0),(len(z),1)))
  tri.append((faces+vertex).astype('u4'))
  vertex+=corners.shape[0]*corners.shape[1]
  if mask:masks[mask].append([start,faces.size])
  start+=faces.size
 if not tri:return 0
 mat=m.material('Elevated roads and rail | concrete beams',twoside=True)
 m.mesh('Decks',np.concatenate(positions),np.concatenate(tri),mat,colors=np.concatenate(colors),translate=[i*T,0,-j*T],extras={'overlaps':masks} if masks else None)
 return len(records)
