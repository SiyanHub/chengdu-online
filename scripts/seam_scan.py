"""Census of possible offset pairs. Does not alter building sources or tiles.

Coordinates and shifts are local metres, positive east and north. All geometry
comparisons use actual stock shapes. A second stage rechecks raw neighbours
and land-cover support before any pair can be accepted.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
os.environ['CHENGDU_SEAMS']='0'
from base import *
from stock import stock,manual,bases,peer_estimates
from street_evidence import read_evidence,coverage
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor

# Row data kept for the small subset of pairs that survive the coarse search.
rowtype=np.dtype([('k','S12'),('id','S20'),('raw','i8'),('x','f8'),('n','f8'),('h','f4'),('area','f4'),
 ('kind','S18'),('src','S16'),('zone','i4'),('visible','?'),('modifiable','?'),
 ('v','u1',(15,)),('short','f4'),('long','f4'),('angle','f4'),('fill','f4')])
def coverage_table(key,rows,G,A):
 # The previous component evidence is tied to pre-fragment geometries.
 # Any changed or absent record is sampled again on its final polygon.
 idx0,idx1,M,areas=read_evidence(key)
 same=np.r_[False,idx1[1:]==idx1[:-1]]|np.r_[idx1[1:]==idx1[:-1],False]
 lookup={str(o):j for j,o in enumerate(idx0)if not same[j]}
 ref=np.array([lookup.get(r[1],-1) for r in rows],int)
 old=M[ref].copy()
 sample=(ref<0)|(np.abs(A-areas[ref])>=.15)
 if sample.any():old[sample]=coverage(key,G[sample])
 return old

def one(k):
 a,b,edits,stats,excluded=stock(k)
 zones={oid:i for i,lut in data('precinct/'+k).items() for oid in lut}
 rows=a+b
 visible=np.arange(len(rows))<len(a)
 protected=set(manual())|set(peer_estimates(k))|set(bases().get(k,{}))
 G=np.array([r[0]for r in rows]);A=s.area(G)
 allowed=(A>65)&(A<4800.)&(s.get_num_geometries(G)==1)
 sel=np.flatnonzero(allowed)
 G=G[sel];A=A[sel];visible=visible[sel]
 if not len(sel):return len(a),len(b),None,None
 rows=[rows[i]for i in sel]
 V=coverage_table(k,rows,G,A)
 stable=V[:,10]>=80
 source=np.array([r[1].startswith('c') for r in rows])
 height=np.array([r[3]for r in rows])
 valid=(V[:,0]>=50)&visible
 low=(V[:,0]<=34)&source&(height>=5.7)&(A>=87.)
 keep=stable&(valid|low)
 if not keep.any():return len(a),len(b),None,None
 G=G[keep];A=A[keep]
 rows=[rows[i]for i in np.where(keep)[0]]
 R=np.zeros(len(rows),dtype=rowtype)
 R['k']=k;R['area']=A;R['h']=height[keep];R['visible']=visible[keep];R['v']=V[keep]
 R['x'],R['n']=s.get_coordinates(s.centroid(G)).T
 R['id']=[r[1] for r in rows]
 R['raw']=[int(r[1][1:])if r[1].startswith('c') and r[1][1:].isdigit() else 0 for r in rows]
 R['zone']=[zones.get(r[1],0)for r in rows]
 R['kind']=[r[7].encode('ascii','ignore') for r in rows];R['src']=[r[5]for r in rows]
 R['modifiable']=[bool(r[1] not in protected and r[1].startswith('c') and r[5] in ('cb','blend','narrow','thin','rule') and not r[4] and not r[6] and not r[9].get('_struct') and not r[9].get('_frame') and not r[9].get('_parent') and not r[2]) for r in rows]
 R['modifiable']&=R['visible']
 corners=s.get_coordinates(s.minimum_rotated_rectangle(s.convex_hull(G))).reshape(-1,5,2)
 d=np.diff(corners[:,:3],axis=1);spans=np.linalg.norm(d,axis=-1).clip(.1)
 D=d[np.arange(len(G)),spans.argmax(1)]
 R['angle']=np.arctan2(D[:,1],D[:,0])
 R['short']=spans.min(1);R['long']=spans.max(1);R['fill']=A/(R['short']*R['long'])
 return len(a),len(b),R,s.to_wkb(G)

def centered(G,xy):
 coords,it=s.get_coordinates(G,return_index=True)
 return s.set_coordinates(G.copy(),coords-xy[it])

def compare(R,G):
 xy=np.column_stack((R['x'],R['n']))
 potential=np.flatnonzero((R['v'][:,0]<=34)&(R['raw']>0)&(R['area']>=87.)&(R['short']>5.9))
 targets=np.flatnonzero((R['v'][:,0]>=50)&R['visible']&(R['short']>5.9))
 print('Sources',len(potential),'modifiable',int(R['modifiable'][potential].sum()),'targets',len(targets),flush=True)
 catalog=cKDTree(xy[targets])
 # Radius 104 m permits checks across the 4096 m output boundaries.
 adjacency=catalog.query_ball_point(xy[potential],104.,workers=1)
 a=np.repeat(potential,list(map(len,adjacency)))
 b=targets[np.concatenate(adjacency).astype(int)]
 dist=np.linalg.norm(xy[a]-xy[b],axis=1)
 def ratio(name):
  v=R[name]
  return np.minimum(v[a],v[b])/np.maximum(v[a],v[b])
 distinct=(R['raw'][b]==0)|(np.abs(R['raw'][a]-R['raw'][b])>=15000)
 ok=(dist>=9.5)&(ratio('area')>=.462)&(ratio('short')>.48)&(ratio('long')>.48)&distinct
 a=a[ok];b=b[ok]
 print('Candidate pairs',len(a),flush=True)
 referenced=np.unique(np.r_[a,b])
 normal=np.empty(len(G),object)
 normal[referenced]=centered(s.from_wkb(G[referenced]),xy[referenced])
 iou=np.empty(len(a),'f4')
 for start in range(0,len(a),12000):
  sl=slice(start,start+12000)
  i,j=a[sl],b[sl];areas=s.area(s.intersection(normal[i],normal[j]))
  iou[sl]=areas/(R['area'][i]+R['area'][j]-areas)
 keep=iou>=.39
 a=a[keep];b=b[keep];iou=iou[keep]
 used,reverse=np.unique(np.r_[a,b],return_inverse=True)
 aa,bb=reverse.reshape(2,-1).astype('i4')
 print('Pairs above IoU threshold',len(a),'rows',len(used),flush=True)
 return (R[used],aa,bb,iou),dict(possible_sources=len(potential),visible_unprotected=int(R['modifiable'][potential].sum()),strong_targets=len(targets),shape_pairs=len(aa),shape_sources=len(np.unique(aa)))

def census():
 start=now()
 K=list(read('city/v2/geometry.json'))
 files={f.stem for f in Path('cache/street_evidence').glob('*.pkl')}
 valid={}
 for k in K:
  p=Path('cache/raster2')/(k+'.lc')
  if p.is_file():
   with p.open('rb')as f:
    valid[k]=int.from_bytes(f.read(2),'little')
 present=[k for k in K if valid.get(k)==4096 and k in files]
 print('Active coverage',len(present),'of',len(K),'partial rasters',len(valid),flush=True)
 report=dict(all_tiles=len(K),tiles_with_raster=len(valid),tiles_with_valid_support=len(present),
             active_keys=present,skipped_no_support=[k for k in K if k not in present])
 assert all(valid.get(k,0)<4096 or k in files for k in K)
 groups=[];shapes=[];total=0;parked=0
 with ProcessPoolExecutor(3)as pool:
  for i,(x,y,r,wkb) in enumerate(pool.map(one,present)):
   total+=x;parked+=y
   if r is not None:groups.append(r);shapes.append(wkb)
   if i%20==0:print('tile',i,'rows',total,'time',round(now()-start,1),flush=True)
 R,G=np.concatenate(groups),np.concatenate(shapes)
 print('Matching',len(R),'eligible',round(now()-start,1),flush=True)
 result,scores=compare(R,G)
 report.update(scores,active_rows=total,parked_rows=parked)
 save('seam_pairs',result)
 dump('checks/v2/seam_census.json',report,True)
 print('Done',scores,'time',round(now()-start,2))
if __name__=='__main__':census()
