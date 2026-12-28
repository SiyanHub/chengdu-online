"""Read-only screen of the installed building table for displaced detections.

Only a per-tile working set under checks/ghosts/local is produced. The raw
coordinates are not part of the distributable proposal. No network access.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json,os,pickle,re,time,zipfile
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
 os.environ[_v]='1'
import numpy as np
import shapely as s
from scipy.spatial import cKDTree
from base import read,data,proj
from stock import (stock,bases,manual,cuts,peer_estimates,tower_estimates,
                   open_roofs,road_cuts,span_cuts,fragments,seam_manifest)
from skyline_scan import SOLID,load_glb

OUT=Path('checks/ghosts')
LOCAL=OUT/'local'
PUBLIC=Path('city/v2/places')
def save_report(name,obj):
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def load_report(name):return read(OUT/name)

def fold(k):
 # One in five 4096 m tiles held back. Each tile has its own evidence and
 # alignment, and no neighbouring control from another tile is imported.
 x,y=map(int,k.split('_'))
 return (x+2*y)%5

@lru_cache(maxsize=1)
def reserved():
 masks=set();known=set()
 for path in sorted(PUBLIC.glob('*.glb')):
  for node in load_glb(path)['nodes']:
   e=node.get('extras',{})
   masks.update(e.get('replaces',()))
   if e.get('oid'):masks.add(e['oid'])
 # Storefront and cultural overlays can introduce active local entrances.
 for records in read('city/v2/fronts.json').values():known.update(records)
 known.update(data('civic_stores'))
 known.update(read('research/estates.json'))
 for rows in seam_manifest()['tiles'].values():
  for a,t in rows.items():known.update([a,t['keep']['id']])
 prior={}
 for i,_,why in read('checks/v2/seam_gate.json')['rejected']:
  if prior.get(i,'')in ('','cohort','visible'):prior[i]=why
 return masks,known,prior

@lru_cache(maxsize=1)
def markers():
 # Do not retain names or contact information. Any non-building point of
 # interest near the source is a reason to preserve the active frontage.
 pts=[proj.transform(a,b)for a,b,*_ in data('poi')]
 pts.extend((x,y)for x,y,*_ in data('addresses_on_foot'))
 pts.extend((x,y)for _,x,y,*_ in data('places'))
 return s.STRtree(s.points(pts))

@lru_cache(maxsize=1)
def offsets():
 return {k['key']:k['aligned'][:2]for k in read('checks/cmab-alignment.json')['tiles']}
def other_footprints(k,polys):
 # Compare the former CMAB building layer both as stored and after this
 # project's previously validated tile alignment. No geometry is moved.
 out=np.zeros((len(polys),5))
 if not Path('cache/cmab/'+k+'.pkl').is_file():return out
 rows=data('cmab/'+k)
 B=np.asarray([row[0]for row in rows])
 residential=np.array([row[4]=='Residence'for row in rows])
 if not len(B):return out
 move=offsets().get(k)
 variants=[B]
 if move:variants.append(s.transform(B,lambda x:x+move))
 out[:,2]=1
 for alt in variants:
  ii,jj=s.STRtree(alt).query(polys,predicate='intersects')
  if not len(ii):continue
  a,b=s.area(polys[ii]),s.area(alt[jj])
  inside=s.area(s.intersection(polys[ii],alt[jj]))
  # Conservative sum for vetoing any support at the original site. This
  # can overcount overlaps, so cap it at one and also keep best single IoU.
  out[:,0]=np.maximum(out[:,0],np.bincount(ii,weights=inside/a,minlength=len(polys)).clip(0,1))
  iou=inside/np.maximum(.001,a+b-inside)
  np.maximum.at(out[:,1],ii,iou)
  # CMAB usage distinguishes a tower-sized housing outline from a commercial neighbour.
  np.maximum.at(out[:,3],ii,iou*residential[jj])
  np.maximum.at(out[:,4],ii,(inside/a)*(~residential[jj]))
 return out

def evidence(k):
 ids,part,m,area=data('street_evidence/'+k)
 counts=Counter(ids)
 return {str(i):(a,v)for i,a,v in zip(ids,area,m)if counts[i]==1}

def pairs(A,B,search=94.):
 # Rows in installed JSON have flat centre metadata in metres. Subsequent
 # shape checks use unrounded geometric centroids.
 shape=(0,2)
 if not A or not B:return np.empty(shape,dtype=int)
 a=np.array([q[10:12]for q in A]);b=np.array([q[10:12]for q in B])
 aa=np.array([q[8]for q in A]);bb=np.array([q[8]for q in B])
 adjacency=cKDTree(b).query_ball_point(a,search)
 x=np.repeat(np.arange(len(a)),[len(r)for r in adjacency])
 if not len(x):return np.empty(shape,dtype=int)
 y=np.concatenate(adjacency).astype(int)
 dist=np.linalg.norm(a[x]-b[y],axis=1)
 ok=(dist>7.8)&(aa[x]>.424*bb[y])&(aa[x]<1.96*bb[y])
 return np.column_stack([x[ok],y[ok]])
def candidates(rows):
 a=[];b=[]
 freq=Counter(r[1]for r in rows)
 for r in rows:
  _,i,title,h,mn,code,lv,kind,area,*_=r
  if freq[i]!=1 or mn or area<96 or area>3700 or h<6.1:continue
  if i.startswith('c'):
   if kind=='cbResidential'and not title and not lv:a.append(r)
  elif i[:1]in ('r','w')and (kind in ('apartments','residential')or
   (kind=='yes'and code in ('floor','osm')and (lv>=4 or h>=14))):b.append(r)
 return a,b

def centred(G,xy):
 pts,idx=s.get_coordinates(G,return_index=True)
 return s.set_coordinates(G.copy(),pts-xy[idx])

def extract(k,rows,extra,detail):
 masks,known,prior=reserved()
 active,held,_,_,_=stock(k)
 # Retain previous review-layer outlines as geometric corroboration only.
 # They can never be proposed a second time.
 archived=set(r[1]for r in extra)
 present={q[1]for q in rows}
 needed=set(present)|archived
 looked={a[1]:a for a in active+held if a[1]in needed}
 remove={i for i in present if i not in looked}
 assert not remove,(k,len(remove))
 eventful=set(manual())|set(bases().get(k,{}))|set(open_roofs().get(k,{}))
 eventful.update(tower_estimates(k));eventful.update(peer_estimates(k))
 eventful.update(cuts().get(k,{}));eventful.update(road_cuts(k))
 eventful.update(span_cuts(k));eventful.update(fragments(k))
 zones={i:area for area,col in data('precinct/'+k).items()for i in col}
 sem=evidence(k)
 eligible=[];polys=[]
 for r in rows:
  _,i,title,h,bottom,code,lv,kind,area,*_=r
  if i not in sem:continue
  g,oid,name,top,low,src,floors,use,_,t=looked[i]
  orig_area,values=sem[i]
  if (abs(g.area-area)>.04 or abs(g.area-orig_area)>.04
      or s.get_num_geometries(g)!=1 or not g.is_valid):continue
  if (abs(h-top)>.051 or low or src!=code or use!=kind or lv!=floors):continue
  if not i.startswith('c') and (values[0]<46 or values[10]<95):continue
  if not i[1:].isdigit():continue
  tags=any(t.get(a)for a in ('_parent','_struct','_frame','location','tunnel','aeroway','historic',
     'shop','office','amenity','building:part','leisure','tourism','public_transport','building:min_level'))
  blocked='overlay' if i in masks else ('revised' if i in known or i in eventful else ('structure' if tags else ''))
  if i.startswith('c')and not blocked:
   if code not in ('cb','blend')or h<11.5 or t.get('height')or t.get('building:levels'):
    blocked='lowOrRefined'
  eligible.append(dict(id=i,code=code,levels=lv,area=g.area,h=h,kind=kind,
    labeled=bool(title),archived=False,zone=int(zones.get(i,-1)),
    blocked=blocked,prior=prior.get(i,''),sem=values.tolist()))
  polys.append(g)
 if not eligible:return None
 # A parked source cannot be the primary target or influence semantic
 # validity. It is retained separately for non-circular historical checks.
 for r in extra:
  i=r[1]
  if i in present:continue
  if i not in looked:continue
  g=looked[i][0]
  if abs(g.area-r[8])>.051 or s.get_num_geometries(g)!=1 or not g.is_valid:continue
  eligible.append(dict(id=i,code=r[5],levels=0,area=g.area,h=r[3],kind=r[7],
    labeled=False,archived=True,zone=int(zones.get(i,-1)),blocked='archived',
    prior='',sem=None))
  polys.append(g)
 G=np.asarray(polys);n=len(G)
 points=s.get_coordinates(s.centroid(G))
 corners=s.get_coordinates(s.minimum_rotated_rectangle(s.convex_hull(G))).reshape(-1,5,2)
 edges=np.diff(corners[:,:3],axis=1);lengths=np.linalg.norm(edges,axis=2)
 D=edges[np.arange(n),lengths.argmax(axis=1)]
 hints=other_footprints(k,G)
 near,_=markers().query(G,predicate='dwithin',distance=5.05)
 protected=set(near)
 source=[];target=[]
 # A possible podium or shared structure is an absolute veto. Exclude
 # sources within a metre of *any* other active wall, even if previously
 # clipped to avoid an overlap with mapped buildings.
 buildings=[r[0]for r in active]
 aa,bb=s.STRtree(buildings).query(G,predicate='dwithin',distance=1.05)
 abutting={i for i,j in zip(aa,bb)if eligible[i]['id']!=active[j][1]}
 for ix,x in enumerate(eligible):
  x.update(xy=points[ix].tolist(),short=float(lengths[ix].min()),long=float(lengths[ix].max()),
     angle=float(np.arctan2(D[ix,1],D[ix,0])),cm=hints[ix].tolist())
  if x['id'].startswith('c'):
   if ix in protected and not x['blocked']:x['blocked']='mappedActivity'
   if ix in abutting and not x['blocked']:x['blocked']='abutting'
   source.append(ix)
  else:target.append(ix)
 if not source or not target:return None
 # Recompute broad adjacency based on exact geometric centroids.
 src=np.array(source);dst=np.array(target)
 adjacency=cKDTree(points[dst]).query_ball_point(points[src],94.)
 x=np.repeat(src,[len(r)for r in adjacency])
 if not len(x):return None
 y=dst[np.concatenate(adjacency).astype(int)]
 area=s.area(G)
 d=np.linalg.norm(points[y]-points[x],axis=1)
 keep=(d>=8)&(area[x]>.43*area[y])&(area[x]<1.9*area[y])
 x,y=x[keep],y[keep]
 C=centred(G,points)
 overlap=s.area(s.intersection(C[x],C[y]))
 iou=overlap/(area[x]+area[y]-overlap)
 good=iou>=.46
 if not good.any():return None
 x,y,score=x[good],y[good],iou[good]
 keep=np.unique(np.r_[x,y])
 trans=np.full(n,-1,int);trans[keep]=np.arange(len(keep))
 detail.update(evaluated=len(eligible),shapePairs=len(x),shapeIDs=len(keep))
 return dict(key=k,objects=[eligible[i]for i in keep],G=G[keep],
   x=trans[x],y=trans[y],quality=score)

def scan():
 # Do not let imports manufacture missing legacy inputs.
 assert Path('cache/object_tags.pkl').is_file()
 assert os.getenv('CHENGDU_SEAMS')!='0' and os.getenv('CHENGDU_SKY')!='0'
 assert sum(1 for _ in Path('cache/street_evidence').glob('*.pkl'))>0,'Missing derived source caches'
 LOCAL.mkdir(parents=True,exist_ok=True)
 start=time.monotonic()
 reports=[];counts=Counter()
 with zipfile.ZipFile(SOLID)as source,zipfile.ZipFile(SOLID.with_name('review.zip'))as former:
  keys=[m[1]for m in (re.fullmatch(r'solid/(-?\d+_-?\d+)\.json',n)for n in source.namelist())if m]
  assert set(keys)==set(read('city/v2/geometry.json'))
  for n,k in enumerate(sorted(keys)):
   current=json.loads(source.read('solid/'+k+'.json'))
   a,b=candidates(current);possible=pairs(a,b)
   has=Path('cache/street_evidence/'+k+'.pkl').is_file()
   detail=dict(key=k,fold=fold(k),active=len(current),source=len(a),target=len(b),
     adjacent=len(possible),support=int(has))
   if has and a and b:
    file='review/'+k+'.json'
    extra=candidates(json.loads(former.read(file)))[0]if file in former.namelist()else []
    allrows=a+b
    result=extract(k,allrows,extra,detail)
    if result:
     with (LOCAL/(k+'.pkl')).open('wb')as handle:pickle.dump(result,handle,pickle.HIGHEST_PROTOCOL)
   reports.append(detail)
   counts.update({key:value for key,value in detail.items()if key not in ('key','fold')})
   if n%120==0:print(n+1,'/',len(keys),'tiles',round(time.monotonic()-start,2),'s',flush=True)
 summary=dict(tiles=len(reports),**counts,workingSets=sum('shapePairs'in row for row in reports))
 save_report('census.json',dict(summary=summary,coverage=reports))
 print(summary)

def tiles(which='train'):
 for record in load_report('census.json')['coverage']:
  if 'shapePairs'not in record:continue
  if which!='all'and (record['fold']==0)!=(which=='test'):continue
  with (LOCAL/(record['key']+'.pkl')).open('rb')as f:yield pickle.load(f)
if __name__=='__main__':scan()
