"""Conservative complex hip-roof pass. Store valid straight skeletons by ID
and by exact float32 ring. Roofgen tests both before using the result.
Keep explicitly mapped gable roofs separate from inferred slopes.
"""
from base import *
from stock import stock
from architecture import design
from roofgen import skeleton_net
from concurrent.futures import ProcessPoolExecutor
import sys,os,contextlib
import traceback
folder=Path('cache/hip')
def try_all(p):
 # Floating point errors at ridge events can cause coincident points.
 # Retry in local coordinates, check at final precision in skeleton_net.
 try:return skeleton_net(p)
 except Exception as err:
  if len(p)==4:raise
  return skeleton_net(p,True)
def screens(g):
 nv=s.get_num_coordinates(g)-1
 area=s.area(g)
 quality=4*np.pi*area/np.maximum(s.length(g)**2,.0001)
 keep=(s.get_num_interior_rings(g)==0)&(nv>=4)&(nv<=48)&(area>=10)&(quality>.145)
 if np.any(keep):
  v=nv[keep]+1
  c=s.get_coordinates(g[keep])
  b=np.cumsum(v)-v
  d=np.linalg.norm(np.diff(c,axis=0,append=c[0:1]),axis=1)
  d[b+v-1]=1e6
  width=np.minimum.reduceat(d,b)
  return keep,area[keep],quality[keep],width,nv[keep]
 return keep,[],[],[],[]
def one(k):
 i,j=map(int,k.split('_'))
 rows=stock(k)[0];profile=design(k,rows)
 ids=np.flatnonzero(np.isin(profile['pitch'],[1,2]))
 count=Counter();plans={};example={};fails=[]
 g=s.get_geometry(np.array([rows[q][0] for q in ids],dtype=object),0)
 pick,area,quality,width,nv=screens(g)
 g=s.orient_polygons(s.remove_repeated_points(g[pick],tolerance=.000001))
 ids=ids[pick]
 shift=np.array([4096*i,4096*j])
 old=read('city/v2/solid/'+k+'.json')
 binary=np.fromfile('city/v2/solid/'+k+'.bin','u1').reshape(-1,6)
 prior=dict(zip([v[1]for v in old],binary[:,2]))
 for slot,id in enumerate(ids):
  full,oid,title,h,m,src,lvl,kind,pt,t=rows[id]
  form=profile['forms'][id];mode,epoch,roof,seed=profile['attrs'][id]
  if m>.01 or t.get('_parent') or t.get('_skeleton') or t.get('_frame') or s.get_num_geometries(full)!=1:continue
  if prior.get(oid,0) in (1,2,3):continue
  direct=bool(t.get('roof:shape'))
  if direct and roof!=1:continue
  if mode not in (1,2,6) and not direct:continue
  category='mapped' if direct else 'traditional' if mode==6 else 'terrace' if form in (7,8) else 'remote' if oid.startswith('c') else 'garden'
  if not direct and mode!=6:
   if nv[slot]>22 or not (28<area[slot]<1300) or quality[slot]<.275 or width[slot]<1.351 or h<3.31:continue
  elif width[slot]<.34 or h<2.94 or area[slot]>5900:continue
  count['candidate']+=1
  p=(s.get_coordinates(g[slot].exterior)[:-1]-shift).astype('f4').astype('f8')
  ring=s.Polygon(p)
  if not ring.is_valid or len(np.unique(p,axis=0))!=len(p):count['invalid']+=1;continue
  try:
   with contextlib.redirect_stdout(None),contextlib.redirect_stderr(None):
    pts,tri=try_all(p)
   extent=pts[:,2].max()
   scale=.49 if mode==6 else .42 if form in (7,8) else .367
   style=int(profile['levels'][id])
   rise=min(4.83 if mode==6 else 3.67,h*.294,max(.47,h-max(1,style)*2.42),extent*scale)
   if t.get('roof:height'):
    actual=num(t['roof:height'])
    if 0<actual<min(h-1,5.1):rise=actual
   val=round(rise*50)
   if val<19 or val>255 or h-val*.02<2.375 or val*.02/extent>.84:count['shallow']+=1;continue
   copy=pts.copy();copy[:,2]=(val*.02/extent)*pts[:,2]
   faces=copy[tri]
   ab=faces[:,1]-faces[:,0];ac=faces[:,2]-faces[:,0]
   n=np.cross(ab,ac)
   if np.min(n[:,2]/np.linalg.norm(n,axis=1))<.302:count[' steep']+=1;continue
   if len(pts)>255:continue
   plans[oid]=(len(p),val,pts.astype('<f4'),tri.astype('u1'))
   count[category]+=1;count['accepted']+=1;count['triangles']+=len(tri)
   count['from_'+str(roof)]+=1
   if category not in example or nv[slot]>example[category][0]:
    example[category]=[int(nv[slot]),oid,round(pt[0],3),round(pt[1],3),val*.02,h]
  except Exception as reason:
   count[type(reason).__name__]+=1
   if (direct or mode==6)and len(fails)<14:fails.append(oid)
 tmp=folder/(k+'.part');target=folder/(k+'.pkl')
 with tmp.open('wb')as f:pickle.dump(plans,f,protocol=5)
 tmp.replace(target)
 return k,count,example,fails
if __name__=='__main__':
 folder.mkdir(parents=True,exist_ok=True)
 keys=list(read('city/v2/geometry.json'))
 keys.sort(key=lambda k:sum(int(a)**2 for a in k.split('_')))
 t=now()
 P=Path('checks/v2/hips.json')
 tables=read(P)['tiles'] if P.exists() else {}
 if 'keys'in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 if 'resume'in sys.argv:keys=[k for k in keys if k not in tables]
 tot=Counter()
 with ProcessPoolExecutor(6)as pool:
  for n,(k,stats,refs,fail) in enumerate(pool.map(one,keys,chunksize=1)):
   tables[k]=[stats,refs,fail]
   tot.update(stats)
   if n%45==0 or n==5:print(n,round(now()-t,2),k,tot,flush=True)
   if n%75==0:dump('cache/hips-checkpoint.json',tables)
 total=Counter()
 for stats,refs,fail in tables.values():total.update(stats)
 dump(P,dict(summary=total,tiles=tables),True)
 print('done',len(tables),total,round(now()-t,1))
