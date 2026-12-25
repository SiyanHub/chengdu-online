"""Link CMAB estimates with matched buildings, never displace the existing model.
The robust tile shift is applied only when estimating overlap between two datasets.
"""
from buildings import *
from concurrent.futures import ProcessPoolExecutor
folder=Path('cache/links')
def overlap(A,B,selector):
 a=s.area(A);b=s.area(B);ta=s.STRtree(A)
 ia,ib=ta.query(B,predicate='intersects')[::-1]
 keep=(a[ia]>.45*b[ib])&(b[ib]>.45*a[ia])&selector[ia]
 ia=ia[keep];ib=ib[keep]
 inter=s.area(s.intersection(A[ia],B[ib]))
 v=inter/(a[ia]+b[ib]-inter)
 return ia,ib,v
def align(A,B,sel):
 ca=s.get_coordinates(s.centroid(A));cb=s.get_coordinates(s.centroid(B))
 a=s.area(A);b=s.area(B)
 ia,ib=s.STRtree(A).query(s.points(cb),predicate='within')[::-1]
 valid=(b[ib]>.68*a[ia])&(a[ia]>.68*b[ib])&sel[ia]&(a[ia]>60)&(a[ia]<2500)
 ia=ia[valid];ib=ib[valid]
 dif=ca[ia]-cb[ib]
 dif=dif[np.linalg.norm(dif,axis=1)<18.]
 if len(dif)<36:return B,[]
 fit=dif[::2];test=dif[1::2];offset=np.median(fit,axis=0)
 if not 1.3<np.linalg.norm(offset)<12:return B,[]
 old=np.linalg.norm(test,axis=1);new=np.linalg.norm(test-offset,axis=1)
 if np.median(new)>min(.8*np.median(old),4.5) or np.mean(new<old)<.69:return B,[]
 return s.transform(B,lambda a:a+offset),np.round([*offset,len(dif),np.median(old),np.median(new)],3).tolist()
def one(key):
 it=data('cmab/'+key)
 x,y=map(int,key.split('_'))
 rows=inputs(x,y)
 if not it or not rows:return dict()
 B=np.asarray([t[0] for t in it])
 A=np.asarray([r[0] for r in rows])
 valid=np.asarray([not r[9].get('_parent') and r[4]==0 and r[7] not in ('roof','shed') for r in rows])
 O=np.asarray([r[1][0]!='c' for r in rows])
 B2,offset=align(A,B,valid&O)
 ia,ib,v=overlap(A,B2,valid)
 pairs=sorted(zip(ia.tolist(),ib.tolist(),v.tolist()),key=lambda p:-p[2])
 sel=set();links={};comp=[]
 for a,b,quality in pairs:
  if quality<.44:break
  g,oid,title,h,mn,src,level,kind,anchor,tags=rows[a]
  if oid in links or b in sel:continue
  _,id1,id2,ht,fun,age,q,structure,style=it[b]
  if ht is None or not .5<=ht<=400:continue
  sel.add(b)
  links[oid]=[id1,id2,round(ht,2),fun,age,round(quality,3)]
  if quality>=.58 and src in ('osm','doc') and h>=3 and (not level or level*2.4<=h) and h<320:
   comp.append([oid,h,round(ht,2),level,round(quality,3)])
 save('links/'+key,links)
 return dict(key=key,aligned=offset,matches=len(links),total=len(rows),n_cmab=len(it),comp=comp)
def run():
 folder.mkdir(exist_ok=True)
 keys=[r.stem for r in Path('cache/cmab').glob('*.pkl') if Path('city/buildings/'+r.stem+'.glb').exists()]
 keys.sort(key=lambda k:sum(int(v)**2 for v in k.split('_')))
 with ProcessPoolExecutor(5) as pool:res=[r for r in pool.map(one,keys) if r]
 a=np.asarray([r[1:3] for t in res for r in t['comp']])
 stats=[]
 for l,r in [(0,20),(20,45),(45,85),(85,500),(0,500)]:
  b=a[(a[:,0]>=l)&(a[:,0]<r)]
  if not len(b):continue
  dif=np.abs(b[:,0]-b[:,1]);stats.append([l,r,len(b),round(float(np.median(dif)),2),round(float(np.mean(dif)),2)])
 out=dict(links=sum(t['matches'] for t in res),aligned=sum(1 for t in res if t['aligned']),comparison=stats,tiles=res)
 print({k:v for k,v in out.items() if k!='tiles'})
 dump('checks/cmab-alignment.json',out)
if __name__=='__main__':run()
