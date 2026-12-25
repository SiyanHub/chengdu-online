"""Index the same source lines and names as the GeoPackage, enriched by OSM lane tags.
Pre-compute connectivity before tiling. No hidden vector or commercial basemap APIs.
"""
from roads import *
import pyogrio,sys
from areas import avoid_paths
src='city/Chengdu_vectors.gpkg'
root=Path('cache/traffic')
def approx(g,t,i):
 type,rank,w,height=style(g,t)
 if g=='runway':return 11 if type=='runway' else 12,1,0
 if g=='rail':return 10,1,0
 if t.get('footway')=='crossing' or t.get('cycleway')=='crossing':return 1,1,0
 r={'cycleway':13,'steps':14}.get(type,rank)
 drive=1 if t.get('oneway')=='yes' or t.get('junction')=='roundabout' or (type=='motorway' and t.get('oneway')!='no') else -1 if t.get('oneway')=='-1' else 0
 lanes=int(num(t.get('lanes')))
 if not 0<lanes<=15:
  lanes=1 if r<4 or r>9 else max(1,round((w-.38)/3.42))
  if not drive and r<10 and lanes>2 and lanes%2 and not type.endswith('_link'):lanes+=1 if w/lanes>3.8 else -1
  if r==4 and w<5.6:lanes=1
 return r,lanes,drive
def run():
 t0=now();nodes=data('street_nodes')
 root.mkdir(exist_ok=True,parents=True)
 bytile=defaultdict(list);aux=defaultdict(list);summary=Counter()
 def city(i,j):return tid(i,j)
 def store(v):return city(*tile_of(np.asarray(v)))
 def joint(p):return (round(p[0],2),round(p[1],2))
 mainroad=[];lines=[];vprops=[]
 for group in ('road','rail','runway'):
  tags={r:t for _,t,r in data(group)}
  _,_,w,(oids,names,kinds,widths,layers)=pyogrio.raw.read(src,layer=group)
  geom=s.from_wkb(w)
  heights=defaultdict(list);incidence=defaultdict(list)
  agg=[]
  for j,(g,oid,layer,width) in enumerate(zip(geom,oids,layers,widths)):
   t=tags[oid]
   # A passage below a building may carry layer=-1 to mark the crossing
   # order. Keep the road on the terrain where it is tagged as covered
   # and no tunnel or underground location is indicated.
   if group=='road' and layer<0 and t.get('location')!='underground' and (t.get('tunnel')=='building_passage' or (t.get('covered')=='yes' and t.get('tunnel') in (None,'no'))):
    layers[j]=layer=0
    summary['building_passages']+=1
   flag=approx(group,t,j);agg.append(flag)
   a,b=g.coords[0],g.coords[-1]
   for pt in [joint(a),joint(b)]:heights[pt].append(max(0,int(layer)))
   if layer<0 or group!='road' or not 3<=flag[0]<=9:continue
   # Node incidence, including side roads that end halfway along a main OSM way.
   for p in [joint(a),joint(b)]:incidence[p].append((j,width,flag[0]))
  if group=='road':
   for j,g in enumerate(geom):
    if layers[j]<0 or not 3<=agg[j][0]<=9:continue
    for pt in g.coords[1:-1]:
     p=joint(pt)
     if p in incidence:incidence[p].append((j,widths[j],agg[j][0]))
  for j,(g,oid,layer,width,feat,typ) in enumerate(zip(geom,oids,layers,widths,agg,kinds)):
   if layer<0 or oid in avoid_paths:continue
   t=tags[oid];rank,lanes,oneway=feat
   if t.get('access')=='no' and t.get('highway')=='construction':continue
   def nodeLevel(pt):
    adj=heights[joint(pt)];return min(adj) if len(adj)>1 else 0
   ends=(nodeLevel(g.coords[0]),nodeLevel(g.coords[-1])) if layer else (0,0)
   def cut(pt):
    adj=incidence.get(joint(pt),[])
    if len(adj)<3:return 0.
    wid=max([w for o,w,q in adj if j!=o and q+2>=rank],default=0.)
    return float(wid*.5+1.72) if wid else 0.
   clear=(cut(g.coords[0]),cut(g.coords[-1])) if group=='road' else (0.,0.)
   if rank==1 and ('crossing' in (t.get('footway'),t.get('cycleway'))):summary['crossing_paths']+=1
   elif group=='road':summary['lanes_tagged' if num(t.get('lanes'))>0 else 'lanes_inferred' if 4<=rank<=9 else 'other']+=1
   lanes=min(15,max(1,int(lanes)))
   a,b,c,d=g.bounds
   idx0,j0,idx1,j1=tile_of(np.asarray(g.bounds))
   speed=num(t.get('maxspeed'))
   rec=(oid,g,rank,float(width),int(layer),ends,lanes,oneway,clear,int(speed))
   if 3<=rank<=9 and layer==0:
    mainroad.append(g);vprops.append(rec)
   for i in range(idx0,idx1+1):
    for k in range(j0,j1+1):
     if (idx0==idx1 and j0==j1) or g.intersects(s.box(*rect(i,k))):bytile[tid(i,k)].append(rec)
   summary[group+'_ways']+=1;summary[group+'_m']+=g.length
  print(group,len(geom),len(bytile),round(now()-t0,2))
 # Include crossings explicitly tagged as ways which intersect roads but lack a mapped crossing node.
 tree=s.STRtree(mainroad)
 kept=defaultdict(set)
 def append(x,n,kind,rec,oid,t):
  oid0,g,r,w,z,ends,lanes,drive,clear,speed=rec
  if kind=='crossing' and t.get('crossing:markings')=='no':return
  if kind=='crossing' and (r>=8 or w<3.89 or g.distance(s.Point(x,n))>3.9):return
  u=g.project(s.Point(x,n));v=g.interpolate(u)
  a=g.interpolate(max(.0,u-.95));b=g.interpolate(u+.95)
  if a.distance(b)<.02:return
  dx=(b.x-a.x)/a.distance(b);dn=(b.y-a.y)/a.distance(b)
  sign=1 if (x-v.x)*dn-(n-v.y)*dx>=0 else -1
  back=w*.5+.654
  if kind in ('traffic_signals','street_lamp','bus_stop','stop'):
   if kind=='bus_stop':back+=1.12
   elif kind=='traffic_signals':back+=.25
   if g.distance(s.Point(x,n))<back:x=v.x+dn*sign*back;n=v.y-dx*sign*back
  if kind=='crossing':
   x,n=v.x,v.y
   # Avoid stacking a way and node at the same marked crossing.
   slot=(round(x/3.5),round(n/3.5))
   if slot in kept[kind]:return
   kept[kind].add(slot)
  key=store((x,n))
  aux[key].append((x,n,dx,dn,w,r,sign,kind,oid,label(t),drive));summary[kind]+=1
 for x,n,kind,t,oid in nodes:
  if kind not in ('bus_stop','crossing','traffic_signals','street_lamp','bench','stop','bollard','subway_entrance','waste_basket','shelter','gate','bicycle_parking','lift_gate','flagpole'):continue
  if t.get('location')=='underground' or num(t.get('layer'))<0:continue
  pt=s.Point(x,n);k=tree.nearest(pt)
  if kind in ('traffic_signals','bus_stop') and pt.distance(mainroad[k])>38:continue
  append(x,n,kind,vprops[k],oid,t)
 _,_,w,aa=pyogrio.raw.read(src,layer='road',columns=['osm_id'])
 for g,oid in zip(s.from_wkb(w),aa[0]):
  if oid not in crossings:continue
  for k in tree.query(g,predicate='intersects'):
   inter=g.intersection(mainroad[k])
   for p in parts(inter,'Point'):append(p.x,p.y,'crossing',vprops[k],oid,{})
 for name,records in bytile.items():save('traffic/'+name,(records,aux.get(name,[])))
 print('Tiles',len(bytile),summary,round(now()-t0,2))
 dump('checks/v2/transport_sources.json',dict(counts=summary,tiles={k:[len(v),len(aux.get(k,[]))] for k,v in bytile.items()}),True)
if __name__=='__main__':
 crossings={r for _,t,r in data('road') if 'crossing' in (t.get('footway'),t.get('cycleway')) and t.get('crossing:markings')!='no'}
 run()
