"""Metric hipped and pitched roofs. Preserve the mapped footprint and the recorded top."""
import numpy as np
import shapely as s

def place_ridges(rows,geom,gi,q,ends,roof,drop,designs):
 # A four-sided convex footprint is required. A gable uses the same ridge and two vertical end walls.
 typ=designs['pitch']
 ok=(np.diff(np.r_[0,ends])==4)&(np.bincount(gi,minlength=len(rows))[gi]==1)&(typ[gi]>0)
 ok &= ~np.fromiter((r[9].get('_skeleton',False) for r in rows),dtype=bool,count=len(rows))[gi]
 if not ok.any():typ[:]=0;return
 idx=np.nonzero(ok)[0];building=gi[idx]
 original=np.array(typ[building]);typ[:]=0
 v=ends[idx,None]+np.arange(-4,0)
 points=q[v]
 ab=np.roll(points,-1,1)-points
 length=np.linalg.norm(ab,axis=2)
 start=np.argmax(length,axis=1)
 theta=ab/np.maximum(length[:,:,None],.001)
 # Reject skew where an approximate ridge would project outside of the house.
 flat=(theta*np.roll(theta,-1,axis=1)).sum(2)
 valid=(np.abs(flat).max(1)<.33)&(length.min(1)>3.8)&(length.max(1)<250)&(np.abs(length-np.roll(length,2,axis=1)).max(1)<np.minimum(length.max(1)*.17,8.))
 if not np.any(valid):return
 v=np.take_along_axis(v,(np.arange(4)[None,:]+start[:,None])%4,axis=1)[valid]
 building=building[valid];typ[building]=original[valid]
 a,b,c,d=np.moveaxis(q[v],1,0)
 left=(a+d)/2;right=(b+c)/2
 width=(np.linalg.norm(a-d,axis=1)+np.linalg.norm(b-c,axis=1))*.5
 length=np.linalg.norm(left-right,axis=1)
 is_gable=np.isin(typ[building],[2,3])
 end=np.where(is_gable,0,np.minimum(.43,.39*width/length))
 L=left+end[:,None]*(right-left)
 R=right+end[:,None]*(left-right)
 top=roof[v[:,0]].copy()
 heights=designs['height'][building]
 rise=np.clip(width*np.where(typ[building]==3,.065,.19),.60,np.where(typ[building]==3,2.35,3.4))
 rise=np.minimum(rise,np.minimum(heights*.255,np.maximum(heights-2.6,.15)))
 drop[building]=rise
 roof[v]-=rise[:,None]
 designs['rise'][building]=rise
 return building,v,L,R,top,is_gable

def add_roofs(ps,ns,cs,us,tris,rec,i,j,cols,info,drop):
 ids,v,L,R,top,gable=info
 # Remove the old horizontal lid, preserving the floor slab and indexed walls.
 selected=np.zeros_like(drop,dtype=bool);selected[ids]=True
 keep=~(selected[rec]&(tris[:,0]%6==0))
 assert int((~keep).sum())==2*len(ids)
 tris=tris[keep];rec=rec[keep]
 def peak(q):return np.stack([q[:,0]-i*4096,top,4096*j-q[:,1]],1)[:,None,:]
 pts=np.concatenate([ps[v*6],peak(L),peak(R)],1).astype('f4')
 # Duplicate edges by plane to keep crisp ridges and gable end normals.
 six=pts[:,[0,1,5,4,1,2,5,2,3,4,5,3,0,4]]
 ix=np.array([[0,1,2],[0,2,3],[4,5,6],[7,8,9],[7,9,10],[11,12,13]],'i4')
 n=np.cross(six[:,ix[:,1]]-six[:,ix[:,0]],six[:,ix[:,2]]-six[:,ix[:,0]])
 n/=np.maximum(1.e-7,np.linalg.norm(n,axis=2,keepdims=True))
 # Vertical gable end and sloped surface have independent materials.
 normals=n[:,[0,0,0,0,2,2,2,3,3,3,3,5,5,5]]
 color=np.repeat(cols[v[:,0],0:1],14,axis=1)
 for a,b in [(4,7),(11,14)]:color[gable,a:b]=cols[v[gable,0],1:2]
 tris=np.vstack([tris, (ix[None,:,:]+np.arange(len(ids))[:,None,None]*14+len(ps)).astype('u4').reshape(-1,3)])
 rec=np.r_[rec,np.repeat(ids,6)]
 ps=np.vstack([ps,six.reshape(-1,3)]);ns=np.vstack([ns,normals.reshape(-1,3)])
 cs=np.vstack([cs,color.reshape(-1,4)]);us=np.vstack([us,np.zeros((len(six)*14,2),'f4')])
 return ps,ns,cs,us,tris,rec


def skeleton_net(p,relative=False):
 # p east, north in local tile coordinates. Preserve the exact input vertices.
 from py_straight_skeleton import compute_skeleton
 import mapbox_earcut as ear
 shift=p.mean(0) if relative else np.array([0.,0.])
 sk=compute_skeleton(exterior=(p-shift).tolist(), holes=[])
 pts=np.array([[v.position.x,v.position.y,v.time] for v in sk.nodes])
 assert len(pts)>len(p) and np.isfinite(pts).all() and pts[:,2].max()>.5
 pts[:,:2]+=shift
 pts=pts.astype('f4').astype('f8')
 xy=pts[:,:2]
 assert np.allclose(xy[:len(p)],p,atol=1e-5,rtol=0)
 # Merge coincident skeleton events after float32 rounding.
 _,leaders,ix=np.unique(xy,axis=0,return_index=True,return_inverse=True)
 canonical=leaders[ix.reshape(-1)]
 assert np.array_equal(canonical[:len(p)],np.arange(len(p)))
 faces=[]
 for f in sk.get_faces():
  assert f[0]==f[-1]
  b=canonical[f[:-1]]
  b=b[np.roll(b,1)!=b]
  if len(b)<3:continue
  q=xy[b]
  ix=ear.triangulate_float64(q,np.array([len(q)],np.uint32)).reshape(-1,3)
  assert len(ix)==len(q)-2
  faces.append(b[ix])
 tri=np.concatenate(faces)
 # Test area of the horizontal projection, winding and manifold shared edges.
 a,b,c=xy[tri].transpose(1,0,2)
 twice=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
 assert twice.min()>1e-7 and abs(twice.sum()*.5-s.Polygon(p).area)<1e-4
 idx=np.arange(len(p))
 edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]],np.stack([np.roll(idx,-1),idx],1)])
 ref=len(pts)
 pos=edges[:,0]*ref+edges[:,1];neg=edges[:,1]*ref+edges[:,0]
 assert len(np.unique(pos))==len(pos) and np.array_equal(np.sort(pos),np.sort(neg))
 return pts,tri
def plan_complex(i,j,rows,geom,gi,q,ends,roof,drop,designs,requested):
 from pathlib import Path
 import pickle
 path=Path('cache/hip')/(str(i)+'_'+str(j)+'.pkl')
 cache={}
 if path.is_file():
  with path.open('rb')as f:cache=pickle.load(f)
 plans=[]
 active=np.array([bool(r[9].get('_skeleton')) or r[1] in cache for r in rows],bool)
 shift=np.array([4096*i,4096*j])
 parts=np.bincount(gi,minlength=len(rows))
 for k in np.flatnonzero(active[gi]):
  a=gi[k];r=rows[a]
  if parts[a]!=1 or len(geom[k].interiors):continue
  start=ends[k-1] if k else 0;end=ends[k]
  p=q[start:end]-shift
  if r[9].get('_skeleton'):
   pts,tri=skeleton_net(p)
   rise=float(rows[a][9]['roof:height'])
  else:
   if drop[a] or requested[a] not in (1,2) or r[4]>.01:continue
   size,val,pts,tri=cache[r[1]]
   if len(p)!=size or not np.array_equal(pts[:size,:2],p) or r[3]-val*.02<2.375:continue
   pts=pts.astype('f8')
   rise=val*.02
  assert 0<rise<=5.10 and drop[a]==0 and rise<rows[a][3]-.5
  drop[a]=rise;designs['pitch'][a]=4;designs['rise'][a]=rise
  roof[start:end]-=rise
  pts[:,2]=roof[start]+rise*pts[:,2]/pts[:,2].max()
  pts[:,1]*=-1
  plans.append((a,start,pts[:,[0,2,1]][tri]))
 return plans

def add_complex(ps,ns,cs,us,tris,rec,cols,plans):
 entries,starts,parts=zip(*plans)
 # Only remove horizontal lids belonging to complex roofs.
 keep=~(np.isin(rec,entries)&(tris[:,0]%6==0))
 new=np.vstack(parts).astype('f4')
 n=np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0])
 n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1,keepdims=True))
 assert np.isfinite(n).all() and n[:,1].min()>.03
 sizes=np.array([len(part) for part in parts])
 tris=np.vstack([tris[keep],np.arange(len(ps),len(ps)+len(new)*3,dtype='u4').reshape(-1,3)])
 rec=np.r_[rec[keep],np.repeat(entries,sizes)]
 return (np.vstack([ps,new.reshape(-1,3)]),np.vstack([ns,np.repeat(n,3,axis=0)]),
         np.vstack([cs,np.repeat(cols[list(starts),0],sizes*3,axis=0)]),
         np.vstack([us,np.zeros((len(new)*3,2),'f4')]),tris,rec)


def reconcile_storeys(rows,designs,plans,drop,roof,oidx,z):
 # For inferred domestic facades use the actual eave, including irregular
 # roofs and failed roof fits. Do not alter documented heights or storey tags.
 from base import num
 h=np.asarray([r[3] for r in rows])
 controlled=np.array([bool(r[9].get('_skeleton')) or r[4]>.01 or bool(r[9].get('_parent')) or r[9].get('_sample') for r in rows],dtype=bool)
 use=np.isin(designs['attrs'][:,0],[1,2,3]) & (~controlled)
 levels=designs['levels']
 stated=np.array([r[6] or 0 for r in rows],dtype='f8')
 reliable=(stated>0)&(stated<=255)&(h>=stated*2.4)&(h<=stated*6.5)
 base=drop.copy()
 tagged=np.fromiter((num(r[9].get('roof:height')) if r[9].get('roof:height') else 0 for r in rows),dtype='f8')
 explicit=(tagged>.08)&(tagged<5.11)&(h-tagged>=2.38)
 # Enforce genuine roof heights when a pitch can be realized. The cache
 # has already checked the angle of the irregular shapes.
 ids=(drop>0)&explicit&use
 drop[ids]=tagged[ids]
 low=np.maximum(.14,.179*drop)*(drop>0)
 count=np.maximum(1,np.rint((h-drop)/3.067))
 count=np.minimum(count,np.maximum(1,np.floor((h-low+.001)/2.681)))
 inferred=use&(~reliable)
 levels[inferred]=count[inferred]
 levels[use&reliable]=stated[use&reliable]
 limit=np.maximum(low,np.minimum(h-2.724*levels,drop))
 choose=use&(drop>0)&(~explicit)
 # A marginal 2.4 m source grid can consume an entire roof allowance. In
 # that case a nearly flat finish is a better fit than losing the top floor.
 limit=np.maximum(.06,np.minimum(limit,h-2.431*levels))
 drop[choose]=np.rint(limit[choose]*50)*.02
 delta=base-drop
 roof+=delta[oidx]
 designs['rise'][:]=drop
 for a,start,pts in plans:
  if abs(delta[a])<.000001:continue
  eave=z[a]+h[a]-base[a]
  pts[:,:,1]=(pts[:,:,1]-eave)*(drop[a]/base[a])+eave+delta[a]
 assert np.all((drop>=0)&(drop<=5.101))
