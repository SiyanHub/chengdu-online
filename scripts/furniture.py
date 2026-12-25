"""Supplement city vectors with street objects, tree rows & sports fields from same OSM extract."""
from base import *
import osmium as osm
TAGS={
 'highway':('crossing','street_lamp','traffic_signals','bus_stop','speed_camera','mini_roundabout','motorway_junction','stop','give_way'),
 'natural':('tree','tree_row','rock','shrub','spring','stone'),
 'leisure':('pitch','track','swimming_pool','playground','fountain','sports_centre','outdoor_seating'),
 'amenity':('bench','shelter','fountain','waste_basket','bicycle_parking','drinking_water','telephone','taxi','bus_station','parking','fuel','clock'),
 'barrier':('wall','hedge','retaining_wall','railing','fence','city_wall','bollard','gate','lift_gate','kerb'),
 'man_made':('flagpole','tower','mast','chimney','water_tower','lighthouse','street_cabinet','pier','bridge','embankment','communications_tower'),
 'water':('fountain','pool','basin'),
 'public_transport':('platform',),
 'railway':('platform','subway_entrance','crossing','level_crossing','station','tram_stop'),
 'historic':('monument','memorial','city_gate','ruins'),
 'aeroway':('gate','helipad','windcone','parking_position','taxilane','marking','control_tower','navigationaid'),
 'tourism':('artwork','attraction','viewpoint'),
 'power':('pole','tower','line','minor_line'),
 'traffic_calming':('bump','hump','island','table'),
 'place':('square',)
}
def build():
 start=now()
 bound=data('borders')[2110264][0];s.prepare(bound)
 p=osm.FileProcessor('raw/sichuan.osm.pbf').with_locations().with_filter(osm.filter.KeyFilter(*TAGS))
 factory=osm.geom.WKBFactory()
 nodes=[];lines=[];bad=Counter()
 for f in p:
  if f.is_relation():continue
  t=f.tags
  category=next((k for k,v in TAGS.items() if t.get(k) in v),None)
  if not category:continue
  if f.is_way():
   if len(f.nodes)<2:continue
   loc=f.nodes[0].location
   if not loc.valid() or not (102.82<loc.lon<105.07 and 29.93<loc.lat<31.60):continue
   try:lines.append((bytes.fromhex(factory.create_linestring(f)),t[category],dict(t),'w'+str(f.id)))
   except (RuntimeError,ValueError):bad[t[category]]+=1
  else:
   if f.location.valid() and 102.82<f.location.lon<105.07 and 29.93<f.location.lat<31.60:
    nodes.append((f.location.lon,f.location.lat,t[category],dict(t),'n'+str(f.id)))
 ll=np.array([r[:2] for r in nodes])
 keep=s.contains_xy(bound,*ll.T)
 pts=np.asarray(proj.transform(*ll[keep].T)).T
 a=[(float(x),float(n),*v[2:]) for (x,n),v in zip(pts,(r for r,b in zip(nodes,keep) if b))]
 geoms=s.from_wkb([t[0] for t in lines]);keep=s.intersects(bound,geoms)
 b=[(g,*r[1:]) for g,r in zip(xy(geoms[keep]),(v for v,k in zip(lines,keep) if k))]
 save('street_nodes',a);save('street_lines',b)
 d=dict(nodes=Counter(r[2] for r in a),ways=Counter(r[1] for r in b),skipped=bad)
 dump('checks/furniture.json',d,True);print(round(now()-start,2),len(a),len(b),d)
if __name__=='__main__':build()
