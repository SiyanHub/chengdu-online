"""Read back the actual distributed assets and check the campus registration."""
from scholar import *
from foundation import find_in
from itertools import combinations
def design():
 plan={};seen=[];openings=[];garden=[]
 for f in sorted(Path('city/v2/places').glob('nsu*.glb')):
  if f.stem in ['nsuzone','nsuvillage']:continue
  with f.open('rb')as src:
   src.seek(12);length=int.from_bytes(src.read(4),'little');src.seek(20)
   items=json.loads(src.read(length))['nodes']
  for obj in items:
   it=obj['extras']
   code=it['campusUnit']
   if 'campusShape' in it:
    plan[code]=sh.from_geojson(it['campusShape'])
   for o in it.get('replaces',[]):
    if o in seen:raise ValueError('Duplicate source '+o)
    seen.append(o)
   openings+=it.get('openings',[])
   garden+=it.get('planting',[])
 return plan,seen,openings,garden
def planview(p):
 return into(find_in('land',(-44838,25720,-44812,25766))['w572783230'],p)
def roadways(p):
 g=planview(p)
 return {oid:(into(geo,p),width)for oid,geo,rank,width,level,*rest in data('traffic/'+TILEKEY)[0]if rank==3 and not level and g.intersects(into(geo,p))}
def yard(p):return into(sh.from_geojson(read('cache/nsulawn.json')),p)
def report():
 p=College('survey')
 plan,ids,op,gdn=design()
 site=planview(p)
 roads=roadways(p)
 slab=yard(p)
 # Shapes and roads are in the campus frame. Detect any positive-area overlap.
 conflict=[]
 for a,v in plan.items():
  for b,(g,w)in roads.items():
   d=v&g.buffer(w*.5)
   if d.area>.014:
    conflict.append([a,b,round(d.area,3),np.round(d.bounds,3).tolist()])
  if (v&slab).area>.02:conflict.append([a,'lake shore',round((v&slab).area,3)])
 for a,b in combinations(plan,2):
  d=plan[a]&plan[b]
  if d.area>.013:conflict.append([a,b,round(d.area,3)])
 others=[]
 for g,oid,*rest in stock(TILEKEY)[0]:
  if not site.intersects(into(g,p))or oid in ids:continue
  v=into(g,p)
  others.append([oid,np.round(v.bounds,1).tolist(),round(g.area,2),[k for k,s in plan.items()if s.intersection(v).area>.2]])
 print('Conflicts',conflict)
 print('Outside',others)
 print('Total',len(plan),'plan units',len(ids),'replaced',round(sh.union_all(list(plan.values())).area,2),'m²')
 dump('checks/v2/nsu-survey.json',dict(total=len(plan),area_m2=round(sh.union_all(list(plan.values())).area,2),replaced=ids,trees=len(gdn),conflicts=conflict,notReplaced=others),True)
if __name__=='__main__':report()
