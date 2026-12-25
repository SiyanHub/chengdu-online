"""Local height predictors used solely to test and refine estimated heights.
All features are independent of mapped building height, floor count and neighbours' official heights.
The observations are at different dates; reliability is evaluated by geographic block.
"""
from buildings import *
from concurrent.futures import ProcessPoolExecutor
from extract import batch
from scipy.spatial import cKDTree
from functools import lru_cache
from architecture import RES,FACTORY,GLASS
import warnings
root=Path('cache/regress')
def init():
 global dsm,ground,red,nir,cnh,project,matched
 os.environ['OMP_NUM_THREADS']='1'
 dsm=raster('raw');ground=raster('h')
 red=raster('s2_1');nir=raster('s2_4')
 cnh=[rio.open(f) for f in Path('raw').glob('CNBH*.tif')]
 from multiprocessing.util import Finalize
 for handle in cnh:Finalize(None,handle.close,exitpriority=8)
 project=pj.Transformer.from_crs(CRS,cnh[0].crs,always_xy=True)
 matched=data('rawmatches')
 warnings.filterwarnings('ignore',message='All-NaN')
 warnings.filterwarnings('ignore',message='Mean of empty slice')
def heightpatch(x,n):
 # Native 10 m grid; one local read per contributing raster.
 X,Y=project.transform(x,n);v=np.full((len(x),7,7),np.nan,'f4')
 for src in cnh:
  a,b=(~src.transform)*(X,Y)
  a=a.astype(int);b=b.astype(int)
  on=(a>=0)&(b>=0)&(a<src.width)&(b<src.height)
  if not on.any():continue
  a=a[on];b=b[on]
  x0=a.min()-4;y0=b.min()-4
  A=src.read(1,window=rio.windows.Window(x0,y0,np.ptp(a)+9,np.ptp(b)+9),boundless=True,fill_value=0)
  di,dj=np.mgrid[-3:4,-3:4]
  res=A[(b-y0)[:,None,None]+di,(a-x0)[:,None,None]+dj]
  v[on]=np.fmax(v[on],np.where((res>=2)&(res<=200),res,np.nan))
 return v
def extract(k,rows,no_cb=0):
 gg=np.asarray([r[0] for r in rows])
 A=s.area(gg).clip(.5);length=s.length(gg)
 area0=s.area(s.convex_hull(gg)).clip(.1)
 cen=s.get_coordinates(s.centroid(gg));x,n=cen.T
 mids=s.get_coordinates(s.point_on_surface(gg))
 bx,by,ex,ey=s.bounds(gg).T
 cn=heightpatch(*mids.T)
 cls=np.asarray([r[7] for r in rows])
 datax={}
 # Structural proportions and resolution-independent contextual features.
 datax['area']=A
 datax['minWidth']=2*A/(length+.01)
 datax['out']=length
 datax['convex']=A/area0
 datax['fill']=A/((ex-bx)*(ey-by)+.01)
 datax['compact']=A*12.566/(length**2+.01)
 datax['aspect']=np.maximum(ex-bx,ey-by)/(np.minimum(ex-bx,ey-by)+.1)
 datax['ellipse']=np.sqrt(np.maximum(length**2-16*A,0))/(length+.1)
 datax['radius']=np.hypot(x,n)
 # Pre-existing 2020 grid and peaks.
 neighbourhood=cn.reshape(-1,49);center9=cn[:,2:5,2:5].reshape(-1,9)
 datax['cn']=cn[:,3,3]
 datax['cn9p']=np.nanmedian(center9,1)
 datax['cn9max']=np.nanmax(center9,1)
 datax['cn9min']=np.nanmin(center9,1)
 datax['cn49med']=np.nanmedian(neighbourhood,1)
 datax['cn49max']=np.nanmax(neighbourhood,1)
 datax['cnPercent']=np.isfinite(neighbourhood).sum(1)
 # Copernicus DSM minus the filtered terrain, sampled in a neighbourhood.
 d=np.clip(np.rint((U-n)/STEP).astype(int),3,dsm.shape[0]-4)
 e=np.clip(np.rint((x-L)/STEP).astype(int),3,dsm.shape[1]-4)
 di,dj=np.mgrid[-2:3,-2:3].reshape(2,-1)
 D1=d[:,None]+di;E1=e[:,None]+dj
 slope=ground[D1,E1];res=dsm[D1,E1]-slope-500.
 datax['terrain']=ground[d,e];datax['relief']=np.ptp(slope,axis=1)
 datax['dsm']=res[:,12];datax['dsmMed']=np.median(res,1);datax['dsmMax']=res.max(1);datax['dsmStd']=res.std(1)
 # Mean Sentinel-2 visible and near-infrared response in 24m windows.
 a=np.clip(np.floor((U-n)/8).astype(int),2,red.shape[0]-3)
 b=np.clip(np.floor((x-L)/8).astype(int),2,red.shape[1]-3)
 rr=red[a[:,None]+di,b[:,None]+dj].astype('f4')
 nn=nir[a[:,None]+di,b[:,None]+dj].astype('f4')
 datax['shade']=rr.mean(1);datax['dark']=rr.min(1);datax['contrast']=rr.std(1)
 datax['vegetation']=((nn-rr)/(nn+rr+.01)).mean(1)
 # Match calculated in the baseline, independent of tags.
 z=np.asarray([r[3] if r[5]=='cb' else matched.get(r[1],np.nan) for r in rows])
 datax['cb']=z
 links=data('links/'+k) if Path('cache/links/'+k+'.pkl').exists() else {}
 datax['cmab']=np.asarray([links[r[1]][2] if r[1] in links else np.nan for r in rows])
 block=cKDTree(cen)
 zone=block.query_ball_point(cen,64,return_length=True)
 datax['near64']=zone
 datax['near140']=block.query_ball_point(cen,140,return_length=True)
 dist,ix=block.query(cen,k=9,distance_upper_bound=170.)
 datax['nearest']=dist[:,1].clip(0,170)
 datax['near4']=dist[:,4].clip(0,170)
 r=ix[:,1:]
 sizes=np.r_[A,np.nan][r]
 datax['similar']=((sizes>A[:,None]*.78)&(sizes<A[:,None]*1.275)).sum(1)
 datax['peerarea']=np.nanmedian(sizes,1)
 nearby=np.r_[z,np.nan][r]
 datax['peermed']=np.nanmedian(nearby,1);datax['peermax']=np.nanmax(nearby,1)
 datax['peercn']=np.nanmedian(np.r_[datax['cn9p'],np.nan][r],1)
 # Same feature extraction for explicitly tagged and inferred footprints. Class used for reporting only.
 X=np.column_stack(list(datax.values())).astype('f4')
 return X,list(datax),cen
def one(key):
 rows=inputs(*map(int,key.split('_')))
 if not rows:return
 X,names,cen=extract(key,rows)
 ids=np.array([r[1] for r in rows])
 categories=[]
 for g,oid,title,h,m,source,f,kind,anchor,t in rows:
  good=not (m>0 or t.get('_parent') or kind in ('roof','building:part','carport','service','garage','shed','ruins','bunker','water_tower','tent','bridge','statue','grandstand','tower','greenhouse') or g.area<32 or g.area>6600 or h>225 or h<2.9)
  ref=2 if source=='osm' and good else 1 if source=='floor' and good else 0
  cat=1 if kind in RES else 2 if kind in FACTORY else 3 if kind in GLASS else 0 if kind=='yes' else 4
  categories.append([h,ref,cat,1 if source in ('grid','match','cb') and good else 0])
 tags=np.asarray(categories,'f4')
 save('regress/'+key,(ids,X,cen,tags))
 return [key,len(X),int((tags[:,1]>0).sum()),names]
def run(only=False):
 root.mkdir(exist_ok=True,parents=True)
 a=data('osm_outlines');pairs={a[i][2]:h for i,(h,raw) in data('matches').items()};save('rawmatches',pairs)
 keys=list(read('city/v2/geometry.json'));t0=now();count=0;known=0
 if only:keys=[k for k in keys if Path('cache/ob/'+k+'.pkl').exists()]
 if 'incremental' in sys.argv:keys=[k for k in keys if not (root/(k+'.pkl')).exists()]
 with ProcessPoolExecutor(4,initializer=init) as pool:
  for i,(k,len_,ref,names) in enumerate(pool.map(one,keys,chunksize=3)):
   count+=len_;known+=ref
   if i==0:dump('cache/predictors.json',names)
   if i%80==0:print(i,k,len_,count,known,round(now()-t0,2))
 print('Total',len(keys),count,known,'time',round(now()-t0,2))
if __name__=='__main__':run('osm' in sys.argv)
