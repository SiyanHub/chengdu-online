from base import *
# rank, representative carriageway width in metres only where OSM has no width / lane count
TYPES={'motorway':(9,13),'trunk':(8,12),'primary':(7,11),'secondary':(6,10),'tertiary':(5,8),
 'residential':(4,6),'living_street':(3,5),'unclassified':(4,5.5),'service':(3,4.2),'pedestrian':(2,6),
 'footway':(1,2),'cycleway':(1,2.6),'path':(1,1.5),'steps':(1,2.5),'track':(2,3.5)}
def style(k,t):
 ttype=t.get('highway') or t.get('railway') or t.get('aeroway') or t.get('waterway') or 'other'
 width=num(t.get('width'))
 if k=='road':
  priority,fallback=TYPES.get(ttype.replace('_link',''),(3,5))
  if ttype.endswith('_link'):priority-=1;fallback=5.5
  n=num(t.get('lanes'))
  if n>0:fallback=3.4*min(14,n)+.7
  if t.get('highway') in ('primary','secondary','tertiary') and t.get('oneway')!='yes' and not n:fallback*=1.38
 elif k=='rail':
  priority,fallback=10,3.1
 elif k=='runway':
  priority,fallback=11,45 if ttype=='runway' else 21
 else:
  priority,fallback=0,{'river':19,'canal':8,'stream':3,'drain':2.2,'ditch':1.5}.get(ttype,2)
 layer=int(max(-5,min(5,num(t.get('layer')))))
 if (t.get('tunnel') not in (None,'no') or t.get('location')=='underground' or layer<0 or (ttype=='subway' and not t.get('bridge') and layer<=0)):
  layer=-1
 elif t.get('bridge') not in (None,'no') or t.get('location')=='overground':layer=max(1,layer)
 else:layer=0
 return ttype,priority,width if .25<=width<=160 else fallback,layer
def main():
 import pyogrio
 limit,_=bounds();s.prepare(limit)
 index=defaultdict(list)
 stats={}
 places=[];targets=[]
 for x,y,t,oid in data('poi'):
  if 'name' not in t or (t.get('railway') in ('subway_entrance','stop') or t.get('public_transport') in ('stop_position','platform','stop_area')):continue
  xx,yy=proj.transform(x,y)
  places.append([label(t),round(xx,1),round(yy,1),t.get('name:en',''),oid])
 root=Path('cache/ways');root.mkdir(exist_ok=True)
 for group in ('land','park','paving','water','site','river','runway','road','rail'):
  gs,ts,ids=projected(group)
  bad=~s.is_valid(gs)
  if np.any(bad):gs[bad]=s.make_valid(gs[bad])
  clip=~s.covers(limit,gs)
  gs[clip]=s.intersection(limit,gs[clip])
  line=group in ('road','rail','river','runway')
  forms=[];names=[];osm=[];kinds=[];widths=[];layers=[]
  nodes=defaultdict(list);counter=0;reps={}
  for g,t,r in zip(gs,ts,ids):
   if g.is_empty:continue
   if line:
    typ,rank,width,layer=style(group,t)
    if layer<0:counter+=1
    for a in parts(g,'LineString'):
     if a.length<.25:continue
     start=tuple(np.round(a.coords[0],2));end=tuple(np.round(a.coords[-1],2))
     nodes[start].append(layer);nodes[end].append(layer)
     forms.append(a);kinds.append(typ);widths.append(width);layers.append(layer);names.append(label(t));osm.append(r)
    if label(t) and (label(t) not in reps or reps[label(t)][0]<g.length):
     mid=s.line_interpolate_point(g,0.5,normalized=True)
     reps[label(t)]=(g.length,[label(t),round(mid.x,1),round(mid.y,1),t.get('name:en',''),r])
   else:
    if label(t):
     ctr=g.centroid
     places.append([label(t),round(ctr.x,1),round(ctr.y,1),t.get('name:en',''),r])
    if group=='site':continue
    for a in parts(g):
     if a.area<2:continue
     forms.append(a);names.append(label(t));osm.append(r)
     kinds.append(t.get('landuse') or t.get('leisure') or t.get('natural') or group)
  places.extend(p for d,p in reps.values())
  if not forms:continue
  bat=defaultdict(list)
  for ix,((x0,y0,x1,y1),shape) in enumerate(zip(s.bounds(forms),forms)):
   if line and layers[ix]<0:continue
   margin=(widths[ix]/2+4 if line else 4)
   l,b,r,u=tile_of(np.array([x0-margin,y0-margin,x1+margin,y1+margin]))
   if line:
    layer=layers[ix]
    def joint(w):
     v=nodes[tuple(np.round(w,2))]
     return min([max(0,i) for i in v]) if len(v)>1 else 0
    heights=(joint(shape.coords[0]),joint(shape.coords[-1])) if layer>0 else (0,0)
    rank=style(group,{'highway':kinds[ix]})[1]
    obj=group,shape,rank,widths[ix],layer,heights
   else:obj=group,shape,kinds[ix]
   for i in range(l,r+1):
    for j in range(b,u+1):
     if (l==r and b==u) or shape.intersects(s.box(*rect(i,j)).buffer(margin,quad_segs=1)):
      bat[tid(i,j)].append(obj)
  for key,entries in bat.items():
   with (root/(key+'.pkl')).open('ab') as f:pickle.dump(entries,f,protocol=5)
  stats[group]=dict(input=len(gs),features=len(forms),undergroundExcluded=counter)
  if line:
   stats[group].update(km=round(s.length(forms).sum()/1000,3),viaductSegments=sum(h>0 for h in layers))
  print(group,stats[group],flush=True)
  path='city/Chengdu_vectors.gpkg'
  fields=['osm_id','name','kind'];arrs=[osm,names,kinds]
  if line:fields.extend(['width_m','model_layer']);arrs.extend([widths,layers])
  pyogrio.raw.write(path,s.to_wkb(forms),[np.asarray(a) for a in arrs],fields=fields,layer=group,geometry_type='LineString' if line else 'Polygon',driver='GPKG',crs=pj.CRS(CRS).to_wkt(),append=False)
 save('places',places)
 dump('checks/vectors.json',stats,True)
def load_lines(i,j):
 f=Path('cache/ways/'+tid(i,j)+'.pkl');out=[]
 if f.exists():
  with f.open('rb') as g:
   while True:
    try:out.extend(pickle.load(g))
    except EOFError:break
 return out
if __name__=='__main__':
 for f in Path('cache/ways').glob('*.pkl'):f.unlink()
 main()

