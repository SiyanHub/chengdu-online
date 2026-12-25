"""Check safety and reversal against the active stock, never against a printout.

The first pass uses the normal input code with the overlay disabled. The
second checks exact geometry, metadata, protected heights and ordering for
every row in every affected tile. Nothing is written under city/.
"""
from base import *
import stock as state
import argparse

def one(k,book,preview):
 rows=state.inputs(*map(int,k.split('_')))
 os.environ['CHENGDU_SKY']='0'
 base,held,old,stats,excluded=state.stock(k,rows=rows)
 os.environ.pop('CHENGDU_SKY',None)
 if preview:state.tower_estimates=lambda key:book if key==k else {}
 current,parked,changes,after,removed=state.stock(k,rows=rows)
 assert len(current)==len(base) and len(held)==len(parked)
 assert [r[1]for r in parked]==[r[1]for r in held]
 assert removed.keys()==excluded.keys()
 assert np.array_equal(np.array([r[1]for r in base]),np.array([r[1]for r in current]))
 assert np.all(s.equals_exact(np.array([r[0]for r in base]),np.array([r[0]for r in current]),0))
 count=Counter();updated=set()
 for a,b in zip(base,current):
  oid=b[1];src=a[5]
  assert a[1:3]==b[1:3] and a[4]==b[4] and a[6:]==b[6:],oid
  if src not in ('blend','match','cb','grid') or a[4] or a[6] or oid in state.manual() or oid in state.peer_estimates(k) or a[9].get('_parent') or a[9].get('_struct'):
   count['protected']+=1
   assert b[5]!='sky',oid
  if b[5]!='sky':
   assert a[3]==b[3] and a[5]==b[5] and changes.get(oid)==old.get(oid),oid
   continue
  updated.add(oid)
  assert oid in book and abs(book[oid][1]-a[3])<.015 and abs(book[oid][0]-b[3])<1e-5
  assert b[3]>a[3] and b[3]<=106. and not a[4] and not a[6]
  assert src in ('blend','match','cb','grid') and a[7] in ('apartments','residential','cbResidential')
  assert oid in changes and book[oid][-1] in changes[oid][-1]
  count['updated']+=1
 assert len(updated)==after['sky']==count['updated']
 count['rows']=len(base);count['parked']=len(held)
 return count,sorted(set(book)-updated)

def audit(preview=False):
 if preview:
  from tower_gate import prepare
  versions=None;out=prepare()[0]
 else:
  manifest=state.tower_manifest()
  versions=manifest['version'];out={k:state.tower_estimates(k) for k in manifest['files']}
  assert sum(map(len,out.values()))==sum(manifest['files'].values())
 start=now()
 counts=Counter();lost={}
 for i,(k,book) in enumerate(out.items()):
  total,skipped=one(k,book,preview)
  counts.update(total)
  if skipped:lost[k]=skipped
  if i%15==0:print('Tile',i,k,counts['rows'],counts['updated'],round(now()-start,1),flush=True)
 print('Total',dict(counts),'not applied',sum(map(len,lost.values())),round(now()-start,2))
 report=dict(version=versions,tiles=len(out),scanned=counts,missing=lost,
  tests='Compared every affected-tile stock row with CHENGDU_SKY=0. Same IDs and order, geometries, title, floors, minimum, use, origin and tags. No explicit, peer, restored, manual or part heights modified. Candidate IDs changed only height and source. Each change retains the earlier basis and explanatory note.')
 dump('checks/v2/tower_audit'+('_preview'if preview else '')+'.json',report,True)
 if lost:print('By key',lost)

def baked():
 # Optional post-bake check. Read the actual triangle ranges in each GLB.
 # BAKE resolves to cache/staged for a staged build, otherwise city/v2.
 manifest=state.tower_manifest()
 directory=BAKE/'solid'
 deviations={};missing={};count=0
 for k in manifest['files']:
  expected=state.tower_estimates(k)
  rows=read(directory/(k+'.json'))
  actual={r[1]:j for j,r in enumerate(rows)if r[5]=='sky'}
  if actual.keys()!=expected.keys():missing[k]=sorted(actual.keys()^expected.keys())
  if not actual:continue
  payload=(directory/(k+'.glb')).read_bytes()
  assert payload[:4]==b'glTF' and int.from_bytes(payload[8:12],'little')==len(payload)
  length=int.from_bytes(payload[12:16],'little')
  doc=json.loads(payload[20:20+length]);offset=28+length
  primitive=doc['meshes'][0]['primitives'][0]
  def view(index,channels):
   a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
   dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
   start=offset+v.get('byteOffset',0)+a.get('byteOffset',0)
   assert v.get('byteStride',channels*np.dtype(dt).itemsize)==channels*np.dtype(dt).itemsize
   return np.frombuffer(payload,dt,count=a['count']*channels,offset=start).reshape(-1,channels)
  faces=view(primitive['indices'],1).reshape(-1,3)
  vertices=view(primitive['attributes']['POSITION'],3)
  for oid in actual.keys()&expected.keys():
   j=actual[oid];row=rows[j];value=expected[oid]
   assert abs(row[3]-value[0])<.015 and not row[4] and not row[6] and not row[12]
   assert value[-1] in row[15][2],(k,oid)
   first=rows[j-1][0]if j else 0
   roof=float(vertices[faces[first:row[0]],1].max())+H-row[9]
   if abs(roof-row[3])>.03:deviations[oid]=[k,row[3],round(roof,4)]
   count+=1
 report=dict(version=manifest['version'],root=str(directory),confirmed=count,
             expected=sum(manifest['files'].values()),id_delta=missing,top_delta_over_3cm=deviations)
 dump('checks/v2/tower_baked.json',report,True)
 print('GLB entries',count,'ID changes',sum(map(len,missing.values())),'height differences',len(deviations))
 if missing or deviations:raise SystemExit('Review checks/v2/tower_baked.json')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--preview',action='store_true')
 parser.add_argument('--baked',action='store_true',help='Verify actual GLB triangle heights and sidecars after baking.')
 args=parser.parse_args()
 if args.baked:baked()
 else:audit(args.preview)
