"""Additional support volumes for elevated fragments and planar union accounting.
The 3D tile is a visualization. Original outlines and starting levels are
retained in the source layers, with a machine-readable decision ledger.
"""
from stock import *
from conservation import *
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
def supports():
 vals={}
 for key,parts in [('0_0',('w652723952','w663989634')),('0_-1',('w530995248',))]:
  rows={r[1]:r for r in stock(key,clean=False)[0] if r[1] in parts}
  for oid in parts:
   g,_,_,h,bottom,src,floors,use,anchor,t=rows[oid]
   p=Place(*anchor)
   base=into(sh.get_parts(g)[0],p).buffer(-.219,join_style='mitre')
   note='未查到承接上部的地面轮廓。沿上部轮廓略内收并补至分部起高，底层形态和用途尚待核实。'
   component(key,'d:base-'+oid,oid,p,base,'推定下部',bottom,0,'base',use,note,0)
  if key=='0_0':vals['w663989635']=dict(key=key,anchor=list(rows['w663989634'][8]),reason='与其下的 24 米屋面共用地坪，保留顶部与起高。')
 for oid in ('w1395650545','w1395650546','w549931755'):
  vals[oid]=dict(key='0_0',minimum=0,reason='远景模型将离地 0.3 米的景观底部接至地面。近景改用独立广场模型。')
 airport='9_-9'
 rs={r[1]:r for r in stock(airport,clean=False)[0]}
 base=list(rs['r18562217'][8])
 vals['r18562213']=dict(key=airport,anchor=base,kind='hotel',reason='相连两翼共用同一屋盖，按屋盖地坪对齐。与并列记录重叠的平面只保留一份。')
 vals['r18562215']=dict(key=airport,kind='hotel')
 vals['r18562217']=dict(key=airport,minimum=37.8,kind='roof',reason='顶部保持 40 米，下沿由 39.5 米接至酒店的 37.8 米檐口。过渡段按高差补足。')
 # The mapped sections have incompatible height-per-storey assumptions. Use the
 # mapped floor bands, keeping the full top band and 14-storey count.
 for oid,title,lower,upper in [('r21128149','下部',0,18.75),('r21128148','中部',18.75,37.5),('r21128150','上部',37.5,52.5)]:
  vals[oid]=dict(key='-5_4',anchor=[-22045,15165],kind='commercial',title='成都国盾融合创新中心 · '+title,minimum=lower,height=upper,source='base' if oid!='r21128150' else 'floor',reason='远景三层轮廓高度按同一地坪和连续分段估计。原始标签只标明部分楼层。三段位置重合，近景以独立建筑取代。',tags={'roof:shape':'flat'})
 revise(vals)
def subset(args):
 key,oids=args
 return {r[1]:(key,r) for r in stock(key,clean=False)[0] if r[1] in oids}
def reconcile():
 hits=read('checks/v2/intersections.json')
 # Omitted from union clipping if an alternate custom model or unusual elevation
 # controls that record. Identify cross-tile pairs by their object IDs.
 seen=defaultdict(set)
 for row in hits:
  i,j=map(int,row[0].split('_'))
  seen[row[0]].update(r[0] for r in row[5:])
 extra={}
 with ProcessPoolExecutor(5) as pool:
  for r in pool.map(subset,seen.items()):extra.update(r)
 missing=set.union(*seen.values())-extra.keys()
 if missing:
  for f in sorted(Path('cache/edges').glob('*.pkl')):
   for r in data('edges/'+f.stem):
    if r[1] in missing:extra[r[1]]=(f.stem,r)
 missing=set.union(*seen.values())-extra.keys()
 if missing:print('not found',missing)
 group=defaultdict(set);recs=[];masks=defaultdict(dict)
 def score(r):
  # Preserve the named/narrower record when two solids share their roof.
  return ({'doc':10,'osm':9,'floor':7,'tag':6,'blend':5,'cb':4,'match':4,'grid':3,'rule':1}.get(r[5],2),int(bool(r[2])),int(not r[9].get('_parent')),-r[0].area,r[1])
 for key,volume,ratio,rate,overlap,aa,bb in hits:
  if aa[0] not in extra or bb[0] not in extra:continue
  a,b=extra[aa[0]][1],extra[bb[0]][1]
  if a[4] or b[4]:
   # Limit corrections of lifted parts to clear complete overlap of equal
   # sections. Other volumes can be supported from below at shared levels.
   if a[4]!=b[4]:continue
  if a[1].startswith('d:') or b[1].startswith('d:'):continue
  if a[0].area>b[0].area:a,b=b,a
  if a[7] in ('bridge','roof') or b[7] in ('bridge','roof'):continue
  h1,h2=a[3]+top(*a[8]),b[3]+top(*b[8])
  scale=a[0].area/b[0].area
  if {a[1],b[1]}=={'r18562215','r18562213'}:takeone=a[1]=='r18562213'
  elif ratio>.995 and scale>.995:takeone=score(a)>score(b) if abs(h1-h2)<.48 else h1>h2
  elif ratio>.985 and scale<.977:
   # More specific zones retain their own height; a surrounding outline may
   # include multiple lower wings, courtyards, compounds or different towers.
   takeone=(h1>h2-.25 or score(a)[0]>=score(b)[0] or a[2] and not b[2])
   if h1<h2-.25 and score(b)[0]>=7 and score(a)[0]<6:takeone=False
  else:takeone=h1>h2 if abs(h1-h2)>.21 else score(a)>score(b)
  group[a[1] if takeone else b[1]].add(b[1] if takeone else a[1])
 # Cycle-free pair assignment. Every reduction uses only the *visible* area of
 # the other solid. Never subtract the full footprint of a previously cut piece.
 sources={oid:extra[oid][1][0] for oid in extra}
 final=dict(sources);decisions=defaultdict(list)
 todo=sorted(group.items(),key=lambda x:-extra[x[0]][1][3])
 for k,others in todo:
  for name in sorted(others):
   high=final[k];low=final[name]
   if high.is_empty or low.is_empty:continue
   diff=low.difference(high);change=low.area-diff.area
   if change<.005:continue
   clean=sh.get_parts(diff)
   keep=[g for g in clean if g.geom_type=='Polygon' and g.area>.035]
   result=sh.MultiPolygon(keep) if keep else sh.Polygon()
   if not result.is_valid:result=sh.make_valid(result)
   final[name]=result
   decisions[name].append(k)
 for oid in sorted(decisions):
  k,record=extra[oid]
  g=sources[oid];new=final[oid]
  remain=new.area
  ratio=1.-remain/g.area
  if remain<.05:
   isrepeat=any(g.equals(sources[o]) and abs(record[3]-extra[o][1][3])<.018 for o in decisions[oid])
   typ='duplicate' if isrepeat else 'inside'
   reason=('同一轮廓及高度重复。' if isrepeat else '轮廓已被重叠的其他建筑分部覆盖。')+'关联记录 '+ '、'.join(decisions[oid][:4])+'。原值保留在待核对图层。'
   masks[k][oid]=(None,round(ratio,5),reason,typ)
  else:
   typ='cut'
   reason=f'原始平面 {g.area:.1f} 平方米。与相邻建筑或分部重叠的范围已分开，当前面积为可见模型分区。'
   masks[k][oid]=(new,round(ratio,5),reason,typ)
  recs.append([k,oid,record[2],typ,round(g.area,3),round(remain,3),decisions[oid]])
 # Union must be preserved in each group. Report any roundoff slivers.
 difference=[];sum_before=0;sum_after=0
 for tile in sorted({v[0] for v in extra.values()}):
  ids=[o for o,v in extra.items() if v[0]==tile]
  base=sh.union_all([sources[i] for i in ids])
  after=sh.union_all([final[i] for i in ids])
  loss=base.symmetric_difference(after).area
  if loss>.001:difference.append([tile,round(loss,4)])
  sum_before+=base.area;sum_after+=after.area
 # Also check whole union (neighbour tiles can differ while joint union holds).
 assert all((g.is_valid or g.is_empty) for g in final.values())
 delta=sh.union_all(list(sources.values())).symmetric_difference(sh.union_all(list(final.values()))).area
 print('ledger',Counter(r[3] for r in recs),len(masks),'tiles; mismatches',difference[:6],'total m2',round(delta,4))
 assert delta<3,'union mismatch'
 dump('checks/v2/reconcile.json',dict(records=recs,area_before=sum_before,area_after=sum_after,unionChange_m2=delta,sources=len(sources),perTile=difference))
 save('cuts',dict(masks))
if __name__=='__main__':
 supports()
 manual.cache_clear();modifications.cache_clear();bases.cache_clear()
 reconcile()
