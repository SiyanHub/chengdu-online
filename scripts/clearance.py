"""Identify road incursions on the simplified building layer. OSM bases and
manually authored shells are retained intact. Do not clip mapped buildings
for any overlap with estimated road widths. Never change source geometry.
Run after reconcile.py and transport_index.py and before build_v2.py.
"""
from stock import *
from concurrent.futures import ProcessPoolExecutor
import sys
def detect(key):
 i,j=map(int,key.split('_'))
 rows=stock(key,clear=False)[0]
 focus=[r for r in rows if r[1].startswith('c') and r[4]<.1 and r[1] not in manual() and not r[9].get('_parent')]
 patches={};detail=[];result=Counter()
 if not focus:return key,result,detail
 geos=np.asarray([r[0] for r in focus])
 bounds=s.total_bounds(geos)
 road=[];w=[];ranks=[];names=[];seen=set()
 x,y,u,v=tile_of(bounds+[-27,-27,27,27])
 for a in range(x,u+1):
  for b in range(y,v+1):
   path='traffic/'+tid(a,b)
   if not Path('cache/'+path+'.pkl').is_file():continue
   for oid,g,r,width,z,*other in data(path)[0]:
    if r<3 or r>9 or z!=0 or width<2.9:continue
    ident=(oid,tuple(g.bounds))
    if ident in seen:continue
    seen.add(ident);road.append(g);w.append(width*.5);ranks.append(r);names.append(oid)
 if len(road):
  road=np.asarray(road);w=np.asarray(w)
  tree=s.STRtree(geos)
  a,b=tree.query(road,'dwithin',distance=np.maximum(.97,w-.35))
  if len(a):
   main,ids=np.unique(a,return_inverse=True)
   # Inferred carriageway widths are uncertain. Only remove material
   # if overlap also penetrates beyond an inner margin and clips ≥ 2m².
   inner=s.buffer(road[main],np.maximum(.97,w[main]-.36),quad_segs=2,cap_style='flat',join_style='bevel')
   zones=s.buffer(road[main],w[main]+.13,quad_segs=2,cap_style='flat',join_style='bevel')
   overlap=s.area(s.intersection(geos[b],inner[ids]))
   clips=defaultdict(list)
   for m in np.where(overlap>1.99)[0]:clips[int(b[m])].append(int(ids[m]))
   for index,parts in clips.items():
    g,oid,*rest=focus[index]
    cut=zones[parts];extent=s.union_all(cut) if len(cut)>1 else cut[0]
    diff=s.difference(g,extent)
    before=float(g.area)
    # tiny cut fragments visible as poles are unusable.
    solids=[p for p in s.get_parts(diff) if p.geom_type=='Polygon' and p.area>10 and p.buffer(-.864).area>.8]
    if solids:
     shape=s.MultiPolygon(solids)
     if not shape.is_valid:shape=shape.buffer(0)
    else:shape=s.Polygon()
    after=shape.area;fraction=1.-after/before
    if fraction<.009:continue
    oidList=sorted({names[main[u]] for u in parts})
    if after<15 or fraction>.643:
     result['parked']+=1
     reason='与道路车行范围冲突。重叠区域以外的候选楼体缺乏可辨识宽度或面积，移至待复核层。'
     shape=None
    else:
     result['trimmed']+=1
     reason=f'源轮廓约 {before:.1f} 平方米。沿推定车行边线裁去冲突区域，保留约 {after:.1f} 平方米。'
    reason+=' 路段 '+','.join(oidList[:2])+'。'
    patches[oid]=(shape,round(fraction,5),reason,'setback')
    detail.append([key,oid,round(before,2),round(after,2) if shape else 0,oidList])
 save('roadclear/'+key,patches)
 return key,result,detail
def run():
 Path('cache/roadclear').mkdir(exist_ok=True,parents=True)
 keys=list(read('city/v2/geometry.json'))
 if 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 t=now();rows=[];totals=Counter()
 with ProcessPoolExecutor(6) as pool:
  for i,(k,v,r) in enumerate(pool.map(detect,keys,chunksize=3)):
   totals+=v;rows.extend(r)
   if not i%90:print(i,k,totals,round(now()-t,1),flush=True)
 print('total',totals,round(now()-t,1))
 if 'keys' not in sys.argv:dump('checks/v2/setbacks.json',dict(counts=totals,records=rows))
if __name__=='__main__':run()
