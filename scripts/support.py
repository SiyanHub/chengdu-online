"""Reconcile whole OSM buildings with elevated parts.
Full outline restoration only applies to groups with no part reaching street
level. If base and child datums conflict, retain the original numbers alongside
the geometry. No purely horizontal bridge inferred as a freestanding tower."""
from stock import *
def repair():
 original={}
 groups=defaultdict(list)
 for file in Path('cache/ob').glob('*.pkl'):
  key=file.stem
  for r in data('ob/'+key):
   if r[1] in removals().get(key,{}):continue
   original[r[1]]=(key,r)
   p=r[-1].get('_parent')
   if p:groups[p].append(r)
 a,t,ids=projected('bld')
 sources={oid:(s.make_valid(g),tag) for oid,tag,g in zip(ids,t,a) if oid in groups}
 log=defaultdict(list);out=defaultdict(dict)
 for oid,q in sorted(groups.items()):
  z=min(r[4] for r in q)
  if z<.45 or oid in ('w815853368','w1346091164'):continue
  g,raw=sources[oid]
  if raw.get('location')=='underground' or raw.get('underground')=='yes' or any(oid in v for v in removals().values()):continue
  known=original.get(oid)
  center=g.centroid.coords[0]
  key=tid(*tile_of(np.array(center))) if not known else known[0]
  inferred=False
  # Restore the entire underlying envelope beneath the part. V1 had subtracted
  # the projection of upper floors even from the ground storey.
  if known:
   before=known[1];h=before[3]
   if h>z+.15:
    log['left'].append([oid,key,before[2],h,z]);continue
   inferred=abs(z-h)>.12
   src=before[5] if not inferred else 'base'
   note='恢复原始整体轮廓，保留上部分部的起始高度。'
   if inferred:note+='原始底座与上层之间有高差，底座接到最低分部的起点，过渡段为推算。'
   value=(g,oid,before[2],z,before[4],src,before[6],before[7],center,{**before[-1],'_full':True,'roof:shape':'flat','_struct':note})
   out[key][oid]=(0,value)
   log['adjusted' if inferred else 'restored'].append([key,oid,before[2],before[3],z,round(g.area-before[0].area,2)])
  else:
   # In V1 the parent was missing entirely. Preserve its identity. When its
   # height actually denotes the total height, use the lower edge of the first
   # mapped part as the height of this base segment and keep the whole tag.
   value,minimum,src,floors,kind=infer(raw,oid,g.area)
   attr={k:r for k,r in raw.items() if k in ('building:material','building:colour','height','source:height')}
   if minimum>=z:continue
   note='按 OSM 中整栋建筑的外轮廓补回被高架分部覆盖的下段。'
   if abs(value-z)>.17:
    src='base'
    note+='下段顶高由上段起点确定。原记录中的高度或层数可能对应整栋楼。'
   feat=(g,oid,label(raw),z,minimum,src,floors,kind,center,{**attr,'_full':True,'roof:shape':'flat','_struct':note,'_before':(value,src if src!='base' else infer(raw,oid,g.area)[2])})
   out[key][oid]=(1,feat);log['added'].append([key,oid,feat[2],value,z,round(g.area,2)])
 # Align overlaid outline and tower that had sampled two different DSM elevations.
 for oid,parent in [('w653024445','w609065274')]:
  key,r=original[oid];base=original[parent][1]
  value=(*r[:-2],base[8],{**r[-1],'_struct':'原轮廓共同覆盖。沿用裙楼的地面高程，保留独立高度。'})
  out[key][oid]=(0,value)
  log['aligned'].append([key,oid,parent])
 save('bases',dict(out));dump('checks/v2/restored.json',dict(log),True)
 print({k:len(v) for k,v in log.items()})
 print('keys',' '.join(sorted(out)))
if __name__=='__main__':repair()
