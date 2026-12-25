"""Cross-check feature transfer to AI-derived footprints on the paired subset.
We take independently segmented, original CBMF polygons that spatially match a
tagged or level-derived OSM reference. Neither set is surveyed ground truth.
No target attribute is used as a predictor. The model trained on other regions
can then be tested against transformed inputs in the original test blocks.
"""
from shadow_inputs import *
from extract import batch
from collections import defaultdict
import height_features
def crosswalk():
 a=data('osm_outlines');match=data('matches')
 ids,X,pts,t,old,fold,names=data('shadow_train')
 counter=Counter(v[1] for v in match.values())
 tags={o:i for i,o in enumerate(ids)}
 keys=defaultdict(dict)
 for j,(h,cid) in match.items():
  g,att,o=a[j]
  if o not in tags or counter[cid]!=1:continue
  ix=tags[o];key=tid(*tile_of(pts[ix]))
  keys[key][int(cid[1:])]=(o,g,ix)
 return keys
def initall():
 global adjustments
 init();height_features.init()
 adjustments=read('checks/merge.json')['adjustments']
def work(d):
 key,items=d
 if not Path('cache/cbraw/'+key+'.pkl').exists():return
 i,j=map(int,key.split('_'))
 rows=inputs(i,j)
 where={r[1]:v for v,r in enumerate(rows)}
 selected=[];meta=[];labels=[]
 for x,y in [(0,0)]:
  src=tid(i+x,j+y);p=Path('cache/cbraw/'+src+'.pkl')
  if not p.exists():continue
  G,ids,H,C=batch(p)
  shift=adjustments.get(src,[0,0])[:2]
  for n,b in enumerate(ids.astype(int)):
   if b not in items:continue
   o,g,ix=items[b]
   if o not in where:continue
   other=G[n]
   if any(shift):other=s.transform(other,lambda a:a+shift)
   a=g.intersection(other).area;overlap=a/(g.area+other.area-a)
   if overlap<.36:continue
   row=where[o]
   labels.append(ix)
   selected.append(row)
   meta.append([overlap,float(H[n]),other.area/g.area,other.centroid.distance(g.centroid),int(b),int(C[n]=='Residential')])
   rows[row]=(other,'c'+str(b),'',float(H[n]),0.,'cb',0,'cb'+str(C[n]),other.centroid.coords[0],{})
 if not len(labels):return
 X,names,pos=height_features.extract(key,rows)
 g=np.array([v[0] for v in rows])
 geom=shape_neighbourhood(g,X,pos)
 q=pos[selected]
 features={name:x[selected] for name,x in geom.items()}
 features.update(spectral(q));features.update(classified(key,q))
 Y=np.column_stack([X[selected],*features.values()]).astype('f4')
 return np.array(labels),Y,np.asarray(meta)
def run():
 keys=crosswalk();table=[];start=now()
 print(len(keys),'tiles',sum(map(len,keys.values())),'pairs')
 with ProcessPoolExecutor(4,initializer=initall)as ex:
  for i,r in enumerate(ex.map(work,keys.items())):
   if r:table.append(r)
   if i%35==0:print(i,len(table),round(now()-start,2))
 ids,Y,meta=[np.concatenate(a) for a in zip(*table)]
 save('shadow_paired',(ids,Y,meta))
 print(len(ids),np.median(meta,0),np.sum(meta[:,-1]),round(now()-start,2))
if __name__=='__main__':run()
