from buildings import *
from extract import batch
from roads import load_lines
from concurrent.futures import ThreadPoolExecutor
import threading
def registration(g,rawid):
 # Estimate a translation only for cells with repeated, similarly sized OSM references.
 # Compare on held-out pairs. Keep outlying, mixed or sparsely observed cells unmodified.
 x=s.get_coordinates(s.centroid(g));a=s.area(g)
 idx,b=ref.query(s.points(x),predicate='within')
 ratio=a[idx]/areas[b]
 ok=(ratio>.68)&(ratio<1.48)&(a[idx]>65)&(a[idx]<2200)
 idx=idx[ok];b=b[ok]
 if len(idx)<50:return g,[0,0,0]
 d=x[idx]-oc[b]
 e=d[np.linalg.norm(d,axis=1)<14]
 if len(e)<50:return g,[0,0,0]
 tr=e[::2];hold=e[1::2];offset=np.median(tr,axis=0)
 if np.linalg.norm(offset)<1.7 or np.linalg.norm(offset)>9:return g,[0,0,0]
 old=np.linalg.norm(hold,axis=1);new=np.linalg.norm(hold-offset,axis=1)
 if np.median(new)>min(3.8,.77*np.median(old)) or (new<old).mean()<.68:return g,[0,0,0]
 moved=s.transform(g,lambda arr:arr-offset)
 return moved,[-round(float(o),3) for o in offset]+[len(e),round(float(np.median(old)),3),round(float(np.median(new)),3)]
def intersect_tile(path):
 key=path.stem;i,j=map(int,key.split('_'))
 gg,ids,heights,classes=batch(path)
 ids=ids.astype('i8')
 n=len(gg)
 gg,adjust=registration(gg,ids)
 ar=s.area(gg)
 ii,oo=ref.query(gg,predicate='intersects')
 rejected=np.zeros(n,bool);matched=[]
 if len(ii):
  area=s.area(s.intersection(gg[ii],og[oo]))
  iou=area/np.maximum(ar[ii]+areas[oo]-area,1e-3)
  cover=area/np.maximum(np.minimum(ar[ii],areas[oo]),.01)
  # A CBMF estimate can only be transferred if it corresponds spatially to the OSM footprint.
  eligible=(iou>=.27)|((cover>.6)&(ar[ii]>.35*areas[oo])&(ar[ii]<areas[oo]*2.6))
  for p in np.where(eligible)[0]:
   ci,oi=ii[p],oo[p]
   if oi<lenout and 1.9<=heights[ci]<=300:matched.append((int(oi),float(iou[p]),float(heights[ci]),int(ids[ci])))
  rejected[ii[(cover>.20)|(iou>.115)]]=True
  rejected[np.bincount(ii,weights=area,minlength=n)>ar*.19]=True
  # Retain the non-overlapping part at slight edge intersections.
  a=(~rejected[ii])&(area>.05)
  if a.any():
   for tt in np.unique(ii[a]):
    gg[tt]=s.difference(gg[tt],s.union_all(og[oo[ii==tt]]))
 dup=int(rejected.sum())
 # Exclude old detections deep within a current mapped river or a major at-grade road.
 water=[];routes=[]
 for obj in load_lines(i,j):
  if obj[0]=='water':water.append(obj[1])
  elif obj[0]=='road' and obj[2]>=5 and obj[4]==0 and obj[3]>=7:
   routes.append((obj[1],obj[3]*.34))
 wt=rd=0
 if water:
  a,b=s.STRtree(water).query(s.point_on_surface(gg),predicate='within')
  drop=a[(~rejected[a])&(s.area(s.intersection(gg[a],np.array(water)[b]))>ar[a]*.55)]
  wt=len(set(drop));rejected[drop]=True
 if routes:
  lines,width=map(np.array,zip(*routes))
  a,b=s.STRtree(lines).query(s.centroid(gg),predicate='dwithin',distance=max(width))
  select=(~rejected[a])&(s.distance(lines[b],s.centroid(gg[a]))<width[b])&(ar[a]<1800)
  drop=a[select];rd=len(set(drop));rejected[drop]=True
 invalid=(s.area(gg)<1)|(~s.is_valid(gg))|(~s.contains(limit,s.centroid(gg)))
 keep=~(invalid|rejected)
 if np.any(keep):save('cb/'+key,(gg[keep],ids[keep],heights[keep],classes[keep]))
 counts=Counter(classes[keep].tolist())
 return key,matched,[n,int(keep.sum()),dup,wt,rd,int((invalid&~rejected).sum()),adjust,counts]
def merge():
 global ref,og,oc,areas,lenout,limit
 osm=data('osm_outlines');lenout=len(osm)
 og=np.array([r[0] for r in osm]+[r[0] for r in data('construction')])
 areas=s.area(og);oc=s.get_coordinates(s.centroid(og))
 ref=s.STRtree(og)
 limit,ds=bounds();s.prepare(limit)
 files=sorted(Path('cache/cbraw').glob('*.pkl'),key=lambda p:-p.stat().st_size)
 Path('cache/cb').mkdir(exist_ok=True)
 for p in Path('cache/cb').glob('*.pkl'):p.unlink()
 assert sum(len(batch(p)[0]) for p in files)==read('checks/cbmf.json')['records']
 sets={};matches={};details={}
 with ThreadPoolExecutor(7) as pool:
  for ix,(key,mm,stats) in enumerate(pool.map(intersect_tile,files)):
   for oi,iou,ht,cb in mm:
    if oi not in matches or iou>matches[oi][0]:matches[oi]=(iou,ht,cb)
   details[key]=stats
   if ix%90==0:print(ix,key,stats,len(matches),flush=True)
 save('matches',{i:(h,'c'+str(f)) for i,(_,h,f) in matches.items()})
 dump('checks/merge_tiles.json',details)
 sums=np.sum([v[:6] for v in details.values()],axis=0)
 cats=sum((Counter(v[7]) for v in details.values()),Counter())
 shifts={k:v[6] for k,v in details.items() if v[6][2]}
 summary=dict(zip(['input','kept','overlap','water','road','invalid'],map(int,sums)))
 summary.update(classifications=cats,adjustments=shifts,heightCandidates=len(matches),medianMatchIoU=float(np.median([v[0] for v in matches.values()])))
 dump('checks/merge.json',summary,True)
 print('total',sums,cats,len(shifts),len(matches))
if __name__=='__main__':merge()

