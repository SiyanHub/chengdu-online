"""Read-only verification of numbered residential sites against installed ZIPs."""
import collections,hashlib,subprocess,zipfile
from skyline_audit import KST
from skyline_scan import SOLID,record
from resblock_base import *

def asset_summary(name,details,expected_masks,ref,other=lambda n:None):
 source=ASSET/(name+'.glb')
 doc=load_glb(source)
 issues=json.loads(subprocess.check_output(['node','-e',KST.replace('maxIssues:8','maxIssues:100'),source.as_posix()]))
 assert issues['numWarnings']==issues['numErrors']==0,issues
 assert len(doc['nodes'])==len(doc['meshes'])==len(expected_masks)
 assert doc['extras']['reference']==ref
 masked=set()
 for path in ASSET.glob('*.glb'):
  if path==source:continue
  for n in load_glb(path)['nodes']:
   masked.update(n.get('extras',{}).get('replaces',[]))
 key=details['key']
 with zipfile.ZipFile(SOLID)as city:
  originals={a[1]:record(key,a)for a in json.loads(city.read('solid/'+key+'.json'))}
 with zipfile.ZipFile(SOLID.with_name('wood.zip'))as city:
  from base import rect
  west,_,_,north=rect(*map(int,key.split('_')))
  trees=np.frombuffer(city.read('wood/'+key+'.bin'),'<i2').reshape(-1,6)
  for i,x,y in details['trees']:
   assert abs(west+.2*float(trees[i,0])-x)<.01 and abs(north-.2*float(trees[i,1])-y)<.01
 nodes=[];footprints=[];ids=set();seats=[]
 for node in doc['nodes']:
  q=node['extras'];k=q['oid'];m=q['replaces']
  assert q['key']==key and set(m)==set(expected_masks[k])and k in m
  assert not ids.intersection(m)and not masked.intersection(m)
  assert q['links']and q['basis']and q['source']
  ids.update(m)
  old=[originals[i]for i in m]
  for row in old:
   stored=details['blocks'][row['oid']]
   assert all(stored[a]==v for a,v in row.items())
  g=sh.from_wkt(details['blocks'][k]['outline'])
  assert abs(g.area-q['area'])<.01 and g.is_valid
  assert all(other.intersection(g).area<.01 for other in footprints)
  footprints.append(g)
  e,h,s=node['translation']
  assert g.centroid.distance(Point(e,-s))<.001
  primitives=doc['meshes'][node['mesh']]['primitives']
  assert all('_LUMEN'in p['attributes']for p in primitives)
  triangles=sum(doc['accessors'][p['indices']]['count']//3 for p in primitives)
  highest=max(doc['accessors'][p['attributes']['POSITION']]['max'][1]for p in primitives)
  assert abs(highest-q['extent'])<.001 and triangles==q['sections'][-1][0]
  other(q)
  for seat in q.get('teaSeats',[]):
   sx,sn,sz,x,y,z,scale=seat
   assert .58<math.hypot(sx-x,sn-y)<.75 and .25<z-sz<.4 and scale==1
   assert min(sh.distance(g,Point(sx,sn)),sh.distance(g,Point(x,y)))>1.3
   seats.append(seat)
  nodes.append(dict(name=node['name'],oid=k,base_m=h,top_m=q['extent'],meshTop_m=highest,
    area_m2=q['area'],floors=q['floors'],basis=q['basis'],source=q['source'],triangles=triangles,old=old))
 return dict(reference=ref,file=source.name,bytes=source.stat().st_size,
   sha256=hashlib.sha256(source.read_bytes()).hexdigest(),validator=issues,teaSeats=seats,
   nodes=nodes,masks=len(ids),triangles=sum(n['triangles']for n in nodes))
def review_poses(label,models,masks):
 camera=load_record(label)
 for key,row in camera.items():
  assert not row['errors']and row['models']==models
  assert row['folded']==row['again']==len(row['mask'])==masks and row['restored']==0
  assert (FOLDER/(key+'.jpg')).stat().st_size>10240
  if not np.allclose(row['view'][:4],row['pose'][:4],atol=.04):
   raise ValueError((key,row['view'],row['pose']))
 return len(camera)
def check_residence(q):
 if q['oid']==NUMBERS[12]:
  assert q['use']=='commercial'and q['floors']==2
 else:
  assert q['use']=='apartments'and q['floors']==32 and q['modelWindowBands']==31
  assert q['estimatedUnits']==2
  assert q['deck_m']==98.3 and math.isclose(q['extent'],102.14)
def review_tea(mode):
 data=load_record(mode+'-tea.json')
 assert len(data)==2
 for row in data.values():
  assert not row['before']['errors']and not row['after']['errors']
  assert row['before']['coords']==row['after']['coords']and row['after']['cupReturned']
  assert row['before']['mode']=='tea'
  assert row['mobile']==(mode=='touch')
 return len(data)
def audit24(visual=False):
 assert verify_site()==load_record('registration24.json')
 report=asset_summary(ONE,SITE,{NUMBERS[j]:ids for j,ids in USED.items()},REF,check_residence)
 assert len(report['nodes'])==12 and report['masks']==19 and len(report['teaSeats'])==2
 if visual:
  report['views']=review_poses('viewer24.json',12,19)
  report['teaActions']={k:review_tea(k)for k in ('keyboard','touch')}
 print({k:v for k,v in report.items()if k not in ('nodes','teaSeats')})
 save('assets24.json',report)
if __name__=='__main__':
 import sys
 audit24('--visual'in sys.argv)
