"""Check the individual shells remaining after street and bridge setbacks.
This is a visual correction to uncertain CBMF detections only. Preserve OSM,
reviewed elevations, every original outline and the whole review queue.
"""
from stock import *
from street_evidence import mapping
from concurrent.futures import ProcessPoolExecutor
import sys
root=Path('cache/fragments')
def evaluate(group,h,loss,coverage,full):
 # Conservative limits for an unattached occupied structure. Keep even
 # unusually narrow towers if they have a single intact footprint and support.
 keep=[];flags=[];detail=[];m=len(group)
 for ix,g in enumerate(group):
  w=2*s.maximum_inscribed_circle(g,tolerance=.079).length
  ratio=h/max(.12,w);A=g.area
  part=A/full
  reason=''
  supported=unsure=road=park=False
  if coverage is not None:
   data,areas=coverage
   assert abs(g.area-areas[ix])<.01
   q=data[ix].astype(int)
   if q[10]>=93:
    supported=q[0]>51 or q[:4].max()>77
    road=q[11]+q[12]>86 and q[0]<9 and q[:6].max()<29
    park=q[14]>84 and q[0]<4 and q[:6].max()<14
    unsure=q[0]<8 and q[:6].max()<21
  else:q=None
  # Strong conflict with both the centreline model and a separate land-use map.
  if road and (m>1 or loss>.238 or loss>.173 and (h>23.7 or A<64)):reason='street'
  elif m>1 and not supported and part<.269 and (w<2.69 or w<3.83 and A<22 and ratio>1.89):reason='sliver'
  elif m>1 and (w<3.6 and ratio>4.54 or w<5.67 and ratio>5.6 or ratio>7.73 and w<8.82):
   if not supported or ratio>7.91 or w<2.76:reason='scale'
  elif m>1 and (park or unsure) and (ratio>4.61 or loss>.35 and part<.45 or loss>.277 and A<54):reason='land'
  elif ratio>8.99 and w<5.56 and not supported and loss>.33:reason='scale'
  elif unsure and loss>.43 and h>22 and (w<7.25 or A<104.5):reason='land'
  if not reason:keep.append(ix)
  flags.append(reason)
  detail.append([round(A,2),round(w,2),int(q[0]) if q is not None and q[10]>92 else -1,reason])
 if len(keep)==m:return group,flags,detail
 kept=sum(group[i].area for i in keep)
 if keep and kept/full<.41:
  # The original roof may be divided into several strips, only one of
  # which has any support at all. Do not let it inherit a tower's height.
  for i in keep:
   A,w,prob,f=detail[i]
   if ((h>max(21,5.15*w) and prob<42) or
       (m>2 and 0<=prob<34 and kept/full*(1.-loss)<.18 and flags.count('street')>=2)):
    flags[i]=detail[i][-1]='orphan'
  keep=[i for i in keep if not flags[i]]
 return [group[i] for i in keep],flags,detail
def one(key):
 left,notes,stats={},[],Counter()
 r0,r1=road_cuts(key),span_cuts(key)
 refs={**cuts().get(key,{}),**r0,**r1}
 if not refs:return key,{},stats,notes
 rows=stock(key,fine=False)[0]
 cover=mapping(key)
 for g,oid,name,h,b,src,f,k,xy,t in rows:
  if oid not in refs or oid in manual() or not oid.startswith('c') or b or f or t.get('_parent') or t.get('_frame'):continue
  v=refs[oid]
  loss=v[1]
  group=[r for r in s.get_parts(g)if r.geom_type=='Polygon']
  if not group:continue
  pieces,flags,detail=evaluate(group,h,loss,cover.get(oid),g.area)
  stats['screened']+=1;stats['pieces']+=len(flags)
  if not any(flags):continue
  stats['changed']+=1
  stats.update(f for f in flags if f)
  n=len(group)-len(pieces)
  if pieces:
   shape=pieces[0] if len(pieces)==1 else s.MultiPolygon(pieces)
   assert shape.is_valid and shape.area<=g.area+.00001
   new=shape.area
   reason=f'沿路分割的 {len(group)} 片中，有 {n} 片的宽度、估高比例或分类图支持不足。保留其余约 {new:.1f} 平方米。'
   stats['trimmed']+=1
  else:
   shape=None;stats['parked']+=1
   new=0
   reason='剩余轮廓过于狭窄，或在道路和地表分类中均与建筑不符，待复核。'
  ratio=1-(1-loss)*(new/g.area)
  left[oid]=(shape,round(ratio,5),v[2]+reason,'setback')
  notes.append([key,oid,h,float(loss),detail])
 return key,left,stats,notes
def run():
 keys=list(read('city/v2/geometry.json'))
 if 'keys'in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 root.mkdir(exist_ok=True)
 report=[];counts=Counter()
 with ProcessPoolExecutor(5)as pool:
  for i,(k,x,s,n)in enumerate(pool.map(one,keys,chunksize=3)):
   counts.update(s);report.extend(n)
   if x or (root/(k+'.pkl')).is_file():save('fragments/'+k,x)
   if not i%150:print(i,counts,flush=True)
 print('complete',counts,flush=True)
 if 'keys'not in sys.argv:
  dump('checks/v2/separate.json',dict(counts=counts,columns=['key','oid','height','portion removed earlier','[area, diameter, percent building or -1, action]'],records=report))
if __name__=='__main__':run()