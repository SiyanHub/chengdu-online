"""Exact source protections and geometry at the pre-tower state.

Run after tower_score.py. Uses the original unmodified and adjusted stock
separately. Does not trust row numbers stored in a previous bake.
"""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[key]='1'
from base import *
from stock import stock,manual,bases,peer_estimates
from surface_data import array
from concurrent.futures import ProcessPoolExecutor

def crop(g,k,lc):
 # Occupancy support in the labelled surface image, sampled within the
 # actual matched polygon. Can be low under displacement, canopy or shadows.
 if lc is None or len(lc)<1024:return -1.
 left,_,_,top=rect(*map(int,k.split('_')))
 a,b,c,d=g.bounds
 step=T//len(lc)
 stride=max(1,round(math.sqrt(max(1.,g.area))/11/step))
 xx=np.arange(max(0,math.floor((a-left)/step)),min(len(lc),math.ceil((c-left)/step)),stride)
 yy=np.arange(max(0,math.floor((top-d)/step)),min(len(lc),math.ceil((top-b)/step)),stride)
 if not len(xx) or not len(yy):return -1.
 x,y=np.meshgrid(xx,yy)
 desired=s.contains_xy(g,left+(x+.5)*step,top-(y+.5)*step)
 cls=lc[y[desired],x[desired]]
 valid=cls>0
 if valid.sum()<14:return -1.
 return (cls[valid]==6).mean()

def one(work):
 os.environ['CHENGDU_SKY']='0'
 os.environ['CHENGDU_SEAMS']='0'
 k,chosen=work
 originals,X,xy,_=data('regress/'+k)
 sel={key:i for i,key in enumerate(originals)}
 indices=[sel[id] for id in chosen]
 items=stock(k)[0]
 lut={row[1]:row for row in items}
 occupied={oid:z for z,inside in data('precinct/'+k).items() for oid in inside}
 protected=set(manual())|set(bases().get(k,{}))|set(peer_estimates(k))
 feat=np.full((len(chosen),13),np.nan)
 seen=[];pos=[];shapes=[];supported=[]
 lc=array(k,'lc')
 for i,(oid,j) in enumerate(zip(chosen,indices)):
  if oid not in lut:seen.append(None);continue
  g,_,title,h,mn,src,level,kind,point,t=lut[oid]
  # These tests are repeated at installation time for all source changes.
  eligible=oid not in protected and src in ('cb','match','grid','blend') and not mn and not level and not any(t.get(a)for a in ('_parent','_struct','_frame','height','building:part','location','aeroway','tunnel','amenity','office','shop','historic','tourism','leisure'))
  diff=np.linalg.norm(np.array(g.centroid.coords[0])-xy[j])
  ratio=g.area/max(1.,X[j,0])
  pos.append(i)
  shapes.append(g)
  supported.append(crop(g,k,lc))
  seen.append([round(float(h),2),src,kind,title,round(g.area,2),int(occupied.get(oid,0)),bool(eligible),round(float(diff),2),round(float(ratio),3)])
 if shapes:
  g=np.asarray(shapes);cub=s.minimum_rotated_rectangle(s.convex_hull(g))
  corners=s.get_coordinates(cub).reshape(-1,5,2)
  d=np.diff(corners[:,:3],axis=1);spans=np.linalg.norm(d,axis=-1).clip(.1)
  D=d[np.arange(len(g)),spans.argmax(1)]
  theta=np.arctan2(D[:,1],D[:,0])
  short=spans.min(1);long=spans.max(1)
  area=s.area(g);length=s.length(g)
  center=s.get_coordinates(s.centroid(g))
  asym=np.linalg.norm(s.get_coordinates(s.point_on_surface(g))-center,axis=1)/np.sqrt(area)
  feat[pos]=np.column_stack((short,long,long/short,area/(short*long),length/(short+long)*.5,
    s.get_num_coordinates(s.simplify(g,.46)),s.get_num_coordinates(s.simplify(g,1.6)),asym,theta,supported,area,*center.T))
 return chosen,seen,feat

def main():
 keys,ids,xy,t,out,X,polygons,score=data('tower_city')
 todo=defaultdict(list)
 for k,o in zip(keys,ids):todo[k].append(str(o))
 groups=[];start=now();seen=0
 with ProcessPoolExecutor(3)as pool:
  for i,d in enumerate(pool.map(one,todo.items())):
   groups.append(d)
   seen+=len(d[0])
   if i%25==0:print(i,len(todo),seen,round(now()-start,2),flush=True)
 ids2=[o for g,_,_ in groups for o in g]
 assert np.array_equal(ids2,ids)
 rows=[r for _,g,_ in groups for r in g]
 geom=np.vstack([x for _,_,x in groups])
 assert len(rows)==len(ids)==len(geom)
 print('Protected',sum(int(not r or not r[6])for r in rows),'of',len(rows),'sec',round(now()-start,2))
 save('tower_inventory',(ids,rows,geom))
if __name__=='__main__':main()
