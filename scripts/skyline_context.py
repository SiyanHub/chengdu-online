"""Optional: collect the local map context before offline GIS cache pruning."""
from skyline_scan import *
from base import data,lonlat,xy
import shapely as s
import numpy as np
def map_context(rows):
 out={row['oid']:{'near':{}}for row in rows}
 points=np.asarray([s.Point(row['east_m'],row['north_m'])for row in rows])
 nearby=lonlat(s.buffer(points,211))
 for layer in ('land','site','bld','part','poi','road'):
  values=data(layer)
  geom=s.points(np.array([(x,y)for x,y,t,o in values]))if layer=='poi'else np.array([v[0]for v in values])
  tree=s.STRtree(geom)
  for row,point,bb in zip(rows,points,nearby):
   oid=row['oid'];record=out[oid];found=[]
   for j in tree.query(bb):
    tags,fid=values[j][-2:]
    title=tags.get('name','')
    if layer in ('bld','part')and fid==oid:
     record['tags']=tags
     record['outline']=s.to_wkt(xy(geom[j]),rounding_precision=2)
     continue
    if not title:continue
    poly=xy(geom[j]);dist=round(point.distance(poly),1)
    if dist<=205:found.append([dist,title,fid])
   if found:
    values0=sorted(found)
    seen=set();items=record['near'][layer]=[]
    for item in values0:
     if item[1]in seen:continue
     seen.add(item[1]);items.append(item)
     if len(items)>=3:break
 write('context.json',out)
if __name__=='__main__':
 dataset=load('baseline.json')
 rows={r['oid']:r for r in [*dataset['tall'],*dataset['inspect']]}
 map_context(list(rows.values()))
 print('mapped context',len(rows))
