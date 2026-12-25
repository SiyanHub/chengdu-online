"""Locate road toll points and canopies in the same OSM vintage as the city."""
from base import *
import osmium

def read_osm():
 buf=[]
 class Plazas(osmium.SimpleHandler):
  def node(self,n):
   if n.tags.get('barrier') in ('toll_booth','toll_gantry') or n.tags.get('highway')=='toll_booth' or n.tags.get('toll')=='yes' or '收费站' in n.tags.get('name',''):
    buf.append((n.location.lon,n.location.lat,dict(n.tags),'n'+str(n.id)))
 Plazas().apply_file('raw/sichuan.osm.pbf')
 limit,ds=bounds();s.prepare(limit)
 group=[(*proj.transform(x,y),t,i) for x,y,t,i in buf if limit.covers(s.Point(proj.transform(x,y)))]
 print('OSM',len(buf),'in Chengdu',len(group))
 save('tollnodes',group)

if __name__=='__main__':read_osm()
