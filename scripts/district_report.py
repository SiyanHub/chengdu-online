"""Break down building evidence by the same centroid assignment used in the full geometry."""
from inspect_city import *
import csv,sqlite3
catalog=read('city/index.json')
district=bounds()[1]
for g in district.values():s.prepare(g)
summary={k:Counter() for k in district}
with sqlite3.connect('file:city/Chengdu_buildings.gpkg?mode=ro',uri=True) as db:
 query=db.execute('select east_m,north_m,class,parent_osm,height_src from buildings order by fid')
 while rows:=query.fetchmany(40000):
  x,n,cl,parent,source=map(np.array,zip(*rows))
  house=np.isin(cl,list(RES))&(parent=='')
  mapped=house&(cl!='cbResidential')
  est=np.isin(source,['cb','match','grid'])
  direct=np.isin(source,['doc','osm'])
  for name,shape in district.items():
   ok=s.contains_xy(shape,x,n)
   summary[name].update({k:int(np.sum(a)) for k,a in zip(['records','housing','mapped','satellite','tagged'],[ok,ok&house,ok&mapped,ok&est,ok&direct])})
for k,d in summary.items():assert d['records']==catalog['districtCounts'][k]
totals=sum(summary.values(),Counter());assert totals['housing']==read('checks/verified.json')['residential']
assert totals['satellite']==1903003
print(totals)
dump('checks/districts.json',summary,True)
with open('区市县建筑统计.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['区市县','地图面积_km2','建筑及分部记录','住宅类记录_不计关联分部','其中地图住宅类','其中推断住宅类','全用途遥感估高','全用途资料或地图标高'])
 for k,d in summary.items():
  w.writerow([k,catalog['districts'][k][2],d['records'],d['housing'],d['mapped'],d['housing']-d['mapped'],d['satellite'],d['tagged']])
 w.writerow(['全市',catalog['area'],totals['records'],totals['housing'],totals['mapped'],totals['housing']-totals['mapped'],totals['satellite'],totals['tagged']])
