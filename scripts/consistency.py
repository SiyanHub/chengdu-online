"""Compare two source heights where both are available. Neither source is taken as ground truth."""
from buildings import *
from extract import batch
from inspect_city import RES
import sqlite3
def main():
 out=data('osm_outlines');matches=data('matches')
 byid=defaultdict(list)
 for i,(h,c) in matches.items():
  g,t,oid=out[i]
  a=infer(t,oid,g.area)
  if a[2]!='osm' or a[1] or t.get('_parent') or a[0]<2.5:continue
  byid[int(c[1:])].append((g,a[0],a[4],h))
 adjust=read('checks/merge.json')['adjustments'];rows=[]
 for p in Path('cache/cbraw').glob('*.pkl'):
  if p.stem not in readme:continue
  g,ids,heights,cats=batch(p)
  off=adjust.get(p.stem,[0,0])[:2]
  for j in np.where(np.isin(ids,list(byid)))[0]:
   gg=s.transform(g[j],lambda a:a+off)
   for osm,tag,kind,h in byid[int(ids[j])]:
    area=gg.intersection(osm).area
    iou=area/(gg.area+osm.area-area)
    rows.append([iou,tag,h,kind in RES])
 def summary(q):
  d=q[:,1]-q[:,2]
  return dict(n=len(d),median_absolute_difference_m=round(float(np.median(np.abs(d))),2),mean_absolute_difference_m=round(float(np.mean(np.abs(d))),2),p90_absolute_difference_m=round(float(np.percentile(abs(d),90)),2))
 a=np.array(rows)
 assert len(a)==sum(map(len,byid.values()))
 strong=a[a[:,0]>=.65]
 report={'scope':'Paired raw OSM height tags vs CBMF estimates. No claim of ground truth or spatial representativeness. Model keeps the tagged values. Excludes parent-linked parts, nonzero bases, estimated tags, document overrides and heights under 2.5 m.','all':summary(a),'iou_at_least_065':summary(strong)}
 for title,q in [('osm_residential',strong[strong[:,3]>0]),('osm_over_50m',strong[strong[:,1]>=50])]:
  if len(q):report[title]=summary(q)
 print(report)
 dump('checks/source_comparison.json',report,True)
if __name__=='__main__':
 readme=read('checks/merge_tiles.json')
 main()
