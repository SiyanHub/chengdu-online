"""Independent read-back of per-shell dimensions, wall boundaries, roof
topology, projection areas and V2 sibling indices. All values in metres."""
from inspect_city import glb
from base import *
import sys
from concurrent.futures import ProcessPoolExecutor
from collections import Counter,defaultdict
root=BAKE/'solid'
def check(k):
 i,j=map(int,k.split('_'))
 node,p,ix,attr=glb(root/(k+'.glb'))[0]
 rows=read(root/(k+'.json'))
 assert node['translation']==[i*T,0,-j*T]
 st=np.fromfile(root/(k+'.bin'),'u1').reshape(-1,6)
 count=len(rows);out=Counter()
 assert all(n==count for n in [len(st),(root/(k+'.tint')).stat().st_size//4,(root/(k+'.form')).stat().st_size])
 if (BAKE/'precinct'/(k+'.bin')).is_file():
  assert (BAKE/'precinct'/(k+'.bin')).stat().st_size==count*2
  assert (BAKE/'porches'/(k+'.bin')).stat().st_size==count*8
 ends=np.asarray([r[0] for r in rows])
 starts=np.r_[0,ends[:-1]]
 assert np.all(ends>starts)and ends[-1]==len(ix)
 assert len({r[1] for r in rows})==count
 top=p[ix,1].max(1)
 high=np.maximum.reduceat(top,starts)
 nominal=np.array([r[9]-500+r[3]for r in rows])
 err=np.abs(high-nominal)
 issues=[]
 for q in np.flatnonzero(err>.02):issues.append([rows[q][1],'top',round(err[q],5)])
 out.update(blocks=1,buildings=count,triangles=len(ix),pitches=int((st[:,2]>0).sum()),height_fail=int((err>.02).sum()))
 out.update({'roof_'+str(a):int(b)for a,b in zip(*np.unique(st[:,2],return_counts=True))})
 complex_ids=np.flatnonzero(st[:,2]==4)
 numbers=data('hip/'+k) if Path('cache/hip/'+k+'.pkl').is_file() else {}
 complex_max=0.
 slopes=[]
 if len(complex_ids):
  # Complex roof triangles use a capped floor and independent normals but
  # meet exactly in space. Test the final, quantized GLB, not the cache.
  for q in complex_ids:
   row=rows[q];ids=ix[starts[q]:ends[q]]
   ceiling=high[q]-st[q,5]*.02
   vs=p[ids]
   mask=(np.max(vs[:,:,1],axis=1)>ceiling+.001)
   if not np.all(mask[-2:]):
    issues.append([row[1],'order']);continue
   # eave vertices of the shell are read from the split wall strips
   wall=(ids[:,0]%6==2)&(ids[:,1]==ids[:,0]+1)&(ids[:,2]==ids[:,0]+2)
   wall&=(np.roll(ids[:,0],-1)==ids[:,0])&(np.roll(ids[:,1],-1)==ids[:,0]+2)&(np.roll(ids[:,2],-1)==ids[:,0]+3)
   cut=np.flatnonzero(wall)
   if len(cut)<3:issues.append([row[1],'walls']);continue
   A=p[ids[cut,0]+3]
   B=p[ids[cut,0]+2]
   above=vs[cut[-1]+2:]
   if not len(above):issues.append([row[1],'missing']);continue
   eave=float(np.max(np.abs(A[:,1]-ceiling)));complex_max=max(complex_max,eave)
   if eave>.016:issues.append([row[1],'eave',eave])
   a,b,c=np.moveaxis(above.astype('f8'),1,0)
   nv=np.cross(b-a,c-a)
   slopes.append(np.min(nv[:,1]/np.maximum(np.linalg.norm(nv,axis=1),1.e-12)))
   if slopes[-1]<.023:issues.append([row[1],'orientation',float(slopes[-1])])
   # The closed surface must include each directed edge exactly once in
   # opposite directions. Join by quantized 3D coordinates, not vertex IDs.
   allpt=np.vstack([above.reshape((-1,3)),A,B])
   _,v=np.unique(allpt,axis=0,return_inverse=True)
   v=v.ravel();tri=v[:len(a)*3].reshape((-1,3));u=v[len(a)*3:].reshape(2,-1)
   x=np.r_[tri.ravel(),u[1]];y=np.r_[np.roll(tri,-1,axis=1).ravel(),u[0]]
   base=len(v);d=x*base+y;f=y*base+x
   if not np.array_equal(np.sort(d),np.sort(f)) or len(np.unique(d))!=len(d):issues.append([row[1],'edge'])
   # Independent projected area from the wall-eave polygon.
   xy=A[:,[0,2]].astype('f8')
   area=abs(np.sum((xy[:,0]*np.roll(xy[:,1],-1)-xy[:,1]*np.roll(xy[:,0],-1))))*.5
   if abs(area-nv[:,1].sum()*.5)>.00025:issues.append([row[1],'area',float(area-nv[:,1].sum()*.5)])
   out['complex_triangles']+=len(a)
   if row[1]in numbers:out['automatic']+=1
   else:out['hand']+=1
 out['failures']=len(issues)
 return k,out,float(err.max()),float(complex_max),issues[:32]
if __name__=='__main__':
 keys=sys.argv[1:] or list(read('city/v2/geometry.json'))
 t=now();total=Counter();refs={};examples={};mx=0.;eaves=0.
 with ProcessPoolExecutor(5) as p:
  for i,(k,out,dh,de,bad)in enumerate(p.map(check,keys,chunksize=3)):
   total.update(out);refs[k]=out
   if bad:examples[k]=bad
   mx=max(mx,dh);eaves=max(eaves,de)
   if i%100==0:print(i,round(now()-t,2),total['buildings'],total['failures'],flush=True)
 if examples:print('issues',list(examples.items())[:2])
 print('total',total,'maximum height error',mx,'max eave error',eaves,'ELAPSED',round(now()-t,2))
 rep=dict(counts=total,issues=examples,maxHeightDiscrepancy=mx,maxEaveDiscrepancy=eaves,tiles=refs)
 name='roof-audit'+('-sample' if sys.argv[1:]else'')
 dump('checks/v2/'+name+'.json',rep,True)
 if total['failures']:raise SystemExit(1)
