"""Build a reversible list of local displacements with explicit counterparts."""
from seam_controls import controls,calibrated
from base import *
from stock import stock,seam_shape
import argparse,zlib

def reject(t,local=False):
 a,b=t['source'],t['keep'];C,D,u=a['surface'],b['surface'],t['reg']
 if t['margin']<1.28:return 'alternative'
 if a['key']!=b['key'] or (a['zone'] and b['zone'] and a['zone']!=b['zone']):return 'border'
 if a['size']<164 or t['short']<8.2 or a['h']<9 or b['h']<9 or a['h']>max(b['h']*1.68,24):return 'scale'
 if C['valid']<99 or D['valid']<99 or t['regLand']['valid']<99:return 'nodata'
 if C['roof']>8 or t['nearRoof']>32 or D['roof']<75 or t['regLand']['roof']<70:return 'surface'
 if (D['mappedPark']>18 or D['mappedRoad']>8 or D['road']>15):return 'conflict'
 if t['centredIoU']<.552 or min(t['regIoU'],u['held_iou'])<.509 or u['delta']>4.6 or u['scatter']>5.5 or u['width']<9:return 'shape'
 if t['distance']<17 or t['distance']>78:return 'shift'
 if local:return ''
 if u['matched']<4 or u['matched']<2*u['prior']+1 or u['fit']-u['unshifted']<1.88:return 'cohort'
 if t['aligned']<2 and (t['aligned']<1 or u['matched']<6):return 'visible'
 if not a['zone'] and not b['zone'] and u['matched']<6:return 'unknown'
 return ''

def note(t):
 a,b=t['source'],t['keep'];C,D,u=a['surface'],b['surface'],t['reg']
 raw=f"暂隔离疑似错位住宅轮廓。{u['matched']} 对邻楼支持约 {t['distance']:.0f} 米的偏移，原位对应 {u['prior']} 对。"
 if t['basis']=='road-controls':
  raw=f"两组邻楼同向错位，原轮廓已因压路隔离。此处与保留轮廓相距约 {t['distance']:.0f} 米。"
 return raw+f"原位建筑分类约 {C['roof']:.0f}%，保留 {b['id']} 处约 {D['roof']:.0f}%。邻楼估计偏移后交并比 {t['regIoU']:.2f}。原轮廓保留供复核。"

def prepare(suffix):
 proof=data('seam_proof')
 cases=controls()
 count=Counter();passed=[];rejected=[]
 for t in proof.values():
  local=calibrated(cases,t)
  why=reject(t,local)
  if not why:
   t['basis']='road-controls' if local else 'registration'
   passed.append(t)
  else:
   count[why]+=1
   rejected.append([t['source']['id'],t['keep']['id'],why])
 seen=Counter(t['keep']['id']for t in passed)
 sources=Counter(t['source']['id']for t in passed)
 groups=defaultdict(dict)
 for t in passed:
  a,b=t['source'],t['keep'];oid=a['id'];dest=b['id']
  if seen[dest]!=1 or sources[oid]!=1 or dest in sources:
   count['multiple']+=1
   rejected.append([oid,dest,'multiple']);continue
  groups[a['key']][oid]=t
 for k,book in groups.items():
  rows={r[1]:r for r in stock(k)[0]}
  for oid,t in book.items():
   for member in ('source','keep'):
    x=t[member];g,_,title,h,base,src,levels,kind,p,tag=rows[x['id']]
    assert abs(x['size']-g.area)<.001 and x['kind']==kind and x['src']==src
    assert not base and not tag.get('_parent') and not tag.get('_frame')
    x['shape']=seam_shape(g)
    if member=='source':
     assert not title and not levels and not tag.get('building:levels')
     x['outline_m']=s.to_wkt(g,rounding_precision=3)
   t['reason']=note(t)
 records=[r for key in groups.values() for r in key.values()]
 assert len(records)+len(rejected)==len(proof)
 for oid,r in cases.items():
  r['proposed']=oid in groups.get(r['source']['key'],{})
 dump('checks/v2/seam_controls'+suffix+'.json',cases,True)
 version='s1-'+format(zlib.crc32(json.dumps(groups,sort_keys=True,ensure_ascii=False).encode('utf8')),'08x')
 manifest=dict(version=version,files={k:len(rows)for k,rows in groups.items()},
  units='Projected metres east and north from the project origin. Source outline is local WKT rounded to millimetres. Land-cover indicators are percentages, not probabilities.',
  evidence='Source, keep, and regLand use interior 1 m CHRUC cells. reg excludes the proposed pair. matches are additional reference pairs, including prior review layers. See research/seams.md.',
  tiles=groups)
 def quant(key):
  x=[key(t)for t in records]
  return np.round(np.percentile(x,[0,50,100]),3).tolist()
 report=dict(version=version,proposals=len(proof),accepted=len(records),tiles=len(groups),
   removed_m2=round(sum(t['source']['size'] for t in records),2),
   active_count=len(set(t['source']['id']for t in records)),
   retained_unique=len(set(t['keep']['id']for t in records)),
   reasons=count,classes=Counter(t['basis']for t in records),
   prior=Counter(t['source']['src']for t in records),keep=Counter(('CBMF'if t['keep']['id'].startswith('c')else 'OSM')for t in records),
   target_source=Counter(t['keep']['src']for t in records),
   distribution='Minimum, median, maximum',
   distance_m=quant(lambda t:t['distance']),held_iou=quant(lambda t:t['regIoU']),
   old_roof_pct=quant(lambda t:t['source']['surface']['roof']),new_roof_pct=quant(lambda t:t['keep']['surface']['roof']),
   reg_roof_pct=quant(lambda t:t['regLand']['roof']),matched_others=quant(lambda t:t['reg']['matched']),
   mapped_road_overlap_ge_10=sum(t['source']['surface']['mappedRoad']>=10 for t in records),
   road_or_vegetation_ge_30=sum(max(t['source']['surface'][k]or 0 for k in ('road','treeGrass','canopyGE5','mappedPark'))>=30 for t in records),
   precincts=Counter(t['source']['precinct']or '-'for t in records),files=manifest['files'],
   rejected_columns=['candidate','reference','reason'],rejected=rejected)
 return manifest,report

def run(install):
 suffix=''if install else '_preview'
 manifest,report=prepare(suffix)
 print('Accepted',report['accepted'],'across',report['tiles'],'tiles',report['version'])
 print('Retained',dict(report['keep']),'reasons',dict(report['reasons']))
 print('Ranges',report['distance_m'],report['old_roof_pct'],report['new_roof_pct'],report['reg_roof_pct'])
 if install:
  root=Path('research/overrides');root.mkdir(parents=True,exist_ok=True)
  path=root/'seams.json'
  temp=path.with_suffix('.json.incoming')
  dump(temp,manifest)
  assert read(temp)==manifest
  temp.replace(path)
 dump('checks/v2/seam_gate'+suffix+'.json',report)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--install',action='store_true',help='Write research/overrides/seams.json. No city tiles are baked or updated.')
 run(parser.parse_args().install)
