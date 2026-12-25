"""Georeferenced, feature-level geometry for GIS, BlenderGIS or further corrections."""
import pyogrio
from buildings import *
def main():
 path=Path('city/Chengdu_buildings.gpkg')
 tmp=Path('cache/buildings_new.gpkg')
 if tmp.exists():tmp.unlink()
 n=0;features=[];tags=[]
 def write():
  nonlocal n
  if not features:return
  args=list(zip(*tags))
  cols=['tile','source_id','title','height_m','min_h_m','height_src','floors_tag','class','area_m2','base_m','east_m','north_m','parent_osm','cbmf_match','end_face','tagged_h','ref_height']
  arr=[np.array(col,dtype='float64' if k in (3,4,8,9,10,11) else 'int32' if k in (6,14) else object) for k,col in enumerate(args)]
  pyogrio.raw.write(tmp,np.asarray(features,dtype=object),arr,fields=cols,layer='buildings',driver='GPKG',crs=pj.CRS(CRS).to_wkt(),geometry_type='MultiPolygon',append=n>0,layer_options={'SPATIAL_INDEX':'YES'} if n==0 else None)
  n+=len(features);print(n,flush=True)
  features.clear();tags.clear()
 for key,c,*_ in read('checks/buildings.json'):
  if not c:continue
  i,j=map(int,key.split('_'))
  rows=inputs(i,j);assert len(rows)==c
  meta=read('city/buildings/'+key+'.json')
  gs=np.array([r[0] for r in rows]);ids=s.get_type_id(gs)
  for k in np.where(ids!=6)[0]:
   gs[k]=s.MultiPolygon(list(parts(gs[k])))
  features.extend(s.to_wkb(gs))
  for row,t in zip(rows,meta):
   assert t[1]==row[1]
   tags.append((key,*t[1:],t[0],str(row[9].get('height','')),row[9].get('source:height','')))
  if len(features)>100000:write()
 write()
 assert pyogrio.read_info(tmp)['features']==n==read('city/index.json')['entries']
 tmp.replace(path);print('finished',path,n)
if __name__=='__main__':main()

