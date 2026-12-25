"""Reversible view of building sources. Baseline GeoPackage and tiles stay intact."""
from buildings import *
from functools import lru_cache
import os
def index_tags():
 fields=('roof:colour','roof:material','building:colour','building:material','amenity','tourism','historic','roof:shape','roof:height','building:part','building:levels:underground','location','addr:housenumber','addr:street','shop','office','leisure','aeroway','tunnel','public_transport','wikidata','building:use','building:architecture')
 info={oid:{k:v for k,v in t.items() if k in fields} for l in ('bld','part') for g,t,oid in data(l)}
 for g,t,oid in data('osm_outlines'):
  if oid not in info:info[oid]={k:v for k,v in t.items() if k in fields}
 # Confirm only the allowlist is persisted
 info={oid:t for oid,t in info.items() if t}
 save('object_tags',info)
@lru_cache(maxsize=1)
def tags():
 if not Path('cache/object_tags.pkl').exists():index_tags()
 return data('object_tags')
@lru_cache(maxsize=2)
def removals():
 return read('cache/remove.json') if Path('cache/remove.json').exists() else {}
@lru_cache(maxsize=2)
def manual():
 p=Path('research/revisions.json')
 return read(p) if p.exists() else {}
@lru_cache(maxsize=9)
def sports_adjustments():
 p=Path('cache/sports_review.json')
 return read(p) if p.is_file() else {}
@lru_cache(maxsize=9)
def modifications(key):
 excluded={**removals().get(key,{}),**sports_adjustments().get(key,{})}
 for oid,t in manual().items():
  if t['key']!=key:continue
  if t.get('omit'):excluded[oid]=[t['omit'],1,t.get('reason','')]
  if t.get('retain'):excluded.pop(oid,None)
 estimates=data('inferred/'+key) if Path('cache/inferred/'+key+'.pkl').is_file() else {}
 return excluded,estimates
@lru_cache(maxsize=1)
def bases():
 contents=data('bases') if Path('cache/bases.pkl').exists() else {}
 path=Path('research/volumes.json')
 if path.is_file():
  for obj in read(path):
   k=obj['key'];oid=obj['id'];g=s.Polygon(obj['ring'])
   if not g.is_valid or g.area<1:raise ValueError(oid)
   point=obj.get('anchor',g.centroid.coords[0])
   t={'_parent':obj['parent'],'_struct':obj['note'],'roof:shape':'flat','building:part':'yes',**obj.get('tags',{})}
   rec=(g,oid,obj['name'],obj['height'],obj.get('min',0),obj['source'],obj.get('floors',0),obj['kind'],tuple(point),t)
   contents.setdefault(k,{})[oid]=(1,rec)
 return contents
@lru_cache(maxsize=1)
def cuts():
 path=Path('cache/cuts.pkl')
 return data('cuts') if path.exists() else {}
@lru_cache(maxsize=12)
def road_cuts(key):
 path=Path('cache/roadclear')/(key+'.pkl')
 return data('roadclear/'+key) if path.is_file() else {}
@lru_cache(maxsize=8)
def peer_estimates(key):
 path=Path('cache/peers')/(key+'.pkl')
 return data('peers/'+key) if path.is_file() else {}
@lru_cache(maxsize=1)
def tower_manifest():
 path=Path('research/overrides/highert.json')
 return read(path) if path.is_file() else {}
@lru_cache(maxsize=12)
def tower_estimates(key):
 manifest=tower_manifest()
 count=manifest.get('files',{}).get(key)
 book=manifest.get('tiles',{}).get(key,{})
 return book if count and len(book)==count else {}
@lru_cache(maxsize=1)
def seam_manifest():
 path=Path('research/overrides/seams.json')
 return read(path) if path.is_file() else {}
def seam_shape(g):
 # Exact binary geometry comparison for both members of an approved pair.
 import zlib
 return f"{zlib.crc32(s.to_wkb(g,byte_order=1)):08x}"
def separate_seams(key,current,parked,changes,stats,excluded):
 book=seam_manifest().get('tiles',{}).get(key)
 if not book:return current,parked,changes,stats,excluded
 keepers=Counter(x['keep']['id'] for x in book.values())
 by_id={r[1]:r for r in current if r[1] in book or r[1] in keepers}
 protect=set(manual())|set(peer_estimates(key))|set(bases().get(key,{}))|set(open_roofs().get(key,{}))|set(tower_estimates(key))
 omit={}
 for oid,record in book.items():
  target=record['keep']['id']
  if oid not in by_id or target not in by_id or target in book or keepers[target]!=1:continue
  g,_,title,h,mn,src,levels,use,_,tags=by_id[oid]
  if oid in protect or not oid.startswith('c') or title or mn or levels or use!='cbResidential':continue
  if src not in ('cb','blend','narrow') or any(tags.get(f)for f in ('_parent','_struct','_frame','building:part','height','building:levels')):continue
  a=record['source'];b=record['keep'];ref=by_id[target]
  if a['id']!=oid or a['key']!=key or b['key']!=key or a['src']!=src or abs(h-a['h'])>.002:continue
  if ref[7]!=b['kind'] or ref[4] or ref[9].get('_parent') or ref[9].get('_frame'):continue
  if a['shape']!=seam_shape(g) or b['shape']!=seam_shape(ref[0]):continue
  omit[oid]=['displaced',1.,record['reason']]
 if not omit:return current,parked,changes,stats,excluded
 # Stock inputs remain intact. Archive the exact geometry seen in the
 # preceding pass, including any road cuts, in the separate review layer.
 retained=[]
 for r in current:
  if r[1] not in omit:
   retained.append(r);continue
  parked.append(r)
  changes.pop(r[1],None)
  stats[r[5]]-=1
  if not stats[r[5]]:del stats[r[5]]
 return retained,parked,changes,stats,{**excluded,**omit}
@lru_cache(maxsize=1)
def open_roofs():
 return data('roofsurvey') if Path('cache/roofsurvey.pkl').exists() else {}
@lru_cache(maxsize=16)
def span_cuts(key):
 path=Path('cache/spanclear')/(key+'.pkl')
 return data('spanclear/'+key) if path.is_file() else {}
@lru_cache(maxsize=12)
def fragments(key):
 path=Path('cache/fragments')/(key+'.pkl')
 return data('fragments/'+key) if path.is_file() else {}
def stock(key,rows=None,clean=True,clear=True,peer=True,elevated=True,fine=True):
 peers=peer_estimates(key) if clear and clean and peer else {}
 # This layer is last. Earlier stages, including the neighbour pass, must
 # never consume these inferred estimates as input to their own inference.
 towers=tower_estimates(key) if clear and clean and peer and elevated and fine and os.getenv('CHENGDU_SKY')!='0' else {}
 if rows is None:rows=inputs(*map(int,key.split('_')))
 restored=bases().get(key,{})
 rawrecord={r[1]:r for r in rows if r[1] in restored} if restored else {}
 if restored:
  rows=[restored[r[1]][1] if r[1] in restored else r for r in rows]
  rows.extend(r for flag,r in restored.values() if flag)
 excluded,estimates=modifications(key)
 refinements=cuts().get(key,{}) if clean else {}
 if clear and clean and road_cuts(key):
  refinements={**refinements,**{o:x for o,x in road_cuts(key).items() if o not in manual() and o not in excluded}}
 if clear and clean and elevated and span_cuts(key):
  refinements={**refinements,**{o:x for o,x in span_cuts(key).items() if o not in manual() and o not in excluded}}
 if clear and clean and elevated and fine and fragments(key):
  refinements={**refinements,**{o:x for o,x in fragments(key).items() if o not in manual() and o not in excluded}}
 frames=open_roofs().get(key,{}) if clear and clean else {}
 if frames:refinements={oid:r for oid,r in refinements.items() if oid not in frames}
 if refinements:
  excluded=dict(excluded)
  for ref,delta in refinements.items():
   if delta[0] is None:excluded[ref]=[delta[3],delta[1],delta[2]]
 reviewed=manual();current=[];parked=[];changes={};stats=Counter()
 for g,oid,title,h,mn,source,level,use,point,t in rows:
  if oid in excluded:
   parked.append((g,oid,title,h,mn,source,level,use,point,t));continue
  if oid in tags():t={**tags()[oid],**t}
  old=[h,source]
  if t.get('_struct'):
   if '_before' in t:old=list(t['_before'])
   elif oid in restored:
    base=rawrecord.get(oid)
    if base:old=[base[3],base[5]]
   old.append(t['_struct'])
  m=reviewed.get(oid)
  if m:
   h=m.get('height',h);mn=m.get('minimum',mn);source=m.get('source',source);level=m.get('levels',level)
   use=m.get('kind',use);title=m.get('title',title)
   if 'reason' in m:old.append(m['reason'])
   if 'ring' in m:
    g=s.Polygon(m['ring'])
    if not g.is_valid or g.is_empty or g.area<1:raise ValueError(oid)
    point=g.centroid.coords[0]
   if 'anchor' in m:point=tuple(m['anchor'])
   if 'tags' in m:t={**t,**m['tags']}
  elif not t.get('_struct') and oid in estimates and not mn and not level and not t.get('_parent') and source in ('match','grid','cb'):
   value,code=estimates[oid]
   if abs(h-value)>.05 and oid not in ('w430060724','w1356175211'):
    source='blend' if code==1 else 'narrow';h=value
  if oid in peers and not m and source in ('blend','cb','grid','match','narrow','rule') and not mn and not level and not t.get('_parent') and not t.get('_struct'):
   nh,code,prior,links=peers[oid]
   if abs(prior-h)<.015:
    h=nh;source=code
    if code=='thin':old.append(f'轮廓短边约 {links[0]:g} 米。原始遥感估高与形体比例异常，按尺寸下调。')
    else:old.append(f'参考 {links[2]} 个临近同形轮廓的高度或层数，结合原估值推算。代表参照 {links[0]}，中心相距 {links[3]:g} 米。')
  if oid in refinements:
   delta=refinements[oid]
   g=delta[0];old.append(delta[2])
   if delta[3]!='setback' and 'roof:shape' not in t:t={**t,'roof:shape':'flat'}
  if oid in frames and not m:
   frame=frames[oid]
   h=frame['h'];mn=frame['min'];point=frame['anchor'];use=frame['kind']
   if frame['gate']:
    source='rule';level=0;title=frame.get('title') or title
    q='按收费站轮廓开放通道。' if frame['match']=='roof' else '根据收费节点与相交道路匹配顶棚，轮廓对应未实测。'
    old.append(q+' 站棚净高和柱网按地形与棚宽推算。')
   else:
    if source not in ('osm','tag') and h!=old[0]:source='rule'
    old.append(frame.get('note','原图注明独立顶棚，柱网位置按轮廓和路网推算。'))
   t={**t,'_posts':frame['posts'],'_frame':True}
  if oid in towers and not m and oid not in peers and oid not in restored and oid not in frames and not mn and not level:
   value,prior,former,kind,size,x,n,note=towers[oid]
   # Match the actual pre-correction state and footprint, not just an ID.
   # Changed geometry and any later enrichment automatically opt out.
   eligible=(source==former and source in ('grid','cb','match','blend') and use==kind and use in ('apartments','residential','cbResidential'))
   eligible=eligible and not any(t.get(a)for a in ('_parent','_struct','_frame','height','building:part','location','aeroway','tunnel','amenity','office','shop','historic','tourism','leisure'))
   if eligible and abs(prior-h)<.015 and h<value<=106. and abs(size-g.area)<.015 and g.centroid.distance(s.Point(x,n))<.53:
    h=value;source='sky';old.append(note)
  if old[0]!=h or old[1]!=source or m or t.get('_struct') or oid in refinements or t.get('_frame'):
   changes[oid]=old[:2]+([' '.join(old[2:])] if len(old)>2 else [])
  if h<=mn:raise ValueError((oid,h,mn))
  stats[source]+=1
  current.append((g,oid,title,h,mn,source,level,use,point,t))
 if clean and clear and peer and elevated and fine and os.getenv('CHENGDU_SEAMS')!='0':
  return separate_seams(key,current,parked,changes,stats,excluded)
 return current,parked,changes,stats,excluded
