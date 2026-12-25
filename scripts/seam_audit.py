"""Compare the live and disabled overlay, then optionally verify baked indices."""
from base import *
import stock as state
import argparse

def controls(k,book,base):
 by={r[1]:r for r in base}
 oid=next(iter(book))
 a=by[oid];b=by[book[oid]['keep']['id']]
 def change(r,i,new):return (*r[:i],new,*r[i+1:])
 def moved(r):return change(r,0,s.transform(r[0],lambda p:p+[.01,0]))
 count=0
 for rows in ([a],[a,moved(b)],[moved(a),b],[change(a,3,a[3]+2),b],[change(a,4,1),b],
     [change(a,6,3),b],[change(a,5,'floor'),b],[change(a,2,'label'),b],
     [change(a,9,{'_parent':b[1]}),b],[change(a,9,{'height':a[3]}),b]):
  counts=Counter(r[5]for r in rows)
  live,held,changed,stats,drop=state.separate_seams(k,rows,[],{},counts,{})
  assert live==rows and not held and not drop and not changed
  count+=1
 return count

def check(k,book):
 rows=state.inputs(*map(int,k.split('_')))
 os.environ['CHENGDU_SEAMS']='0'
 base,prior,old,counts,excluded=state.stock(k,rows=rows)
 os.environ.pop('CHENGDU_SEAMS',None)
 live,held,edits,stats,drop=state.stock(k,rows=rows)
 delta=drop.keys()-excluded.keys()
 assert delta==book.keys(),(k,delta^book.keys())
 assert len(live)==len(base)-len(book) and len(held)==len(prior)+len(book)
 assert all(drop[oid]==reason for oid,reason in excluded.items())
 assert stats==Counter(r[5] for r in live)
 assert [r[1]for r in base if r[1]not in book]==[r[1]for r in live]
 assert held[:len(prior)]==prior
 assert {oid:v for oid,v in old.items()if oid not in book}==edits
 orig={r[1]:r for r in base}
 assert len(orig)==len(base)
 assert all(r==orig[r[1]]for r in live)
 assert {r[1]for r in held[len(prior):]}==book.keys()
 assert [r[1]for r in live if r[5]=='sky']==[r[1]for r in base if r[5]=='sky']
 for row in held[len(prior):]:
  g,oid,title,h,mn,source,level,use,pt,t=row
  rec=book[oid];a=rec['source'];b=rec['keep']
  assert row==orig[oid] and b['id'] in orig and b['id'] not in drop
  assert drop[oid]==['displaced',1.,rec['reason']] and b['id']in rec['reason']
  assert oid not in state.manual() and oid not in state.peer_estimates(k) and oid not in state.tower_estimates(k)
  assert oid not in state.bases().get(k,{}) and oid not in state.open_roofs().get(k,{})
  assert not title and not level and not mn and use=='cbResidential' and source in ('cb','blend','narrow')
  assert not t.get('_parent') and not t.get('_frame') and not t.get('_struct')
  assert state.seam_shape(g)==a['shape'] and state.seam_shape(orig[b['id']][0])==b['shape']
  assert s.equals_exact(s.from_wkt(a['outline_m']),g,.001)
 # The same old order used by build_v2 must survive a newly generated mask.
 full=read('city/buildings/'+k+'.json')
 wanted=[r[1]for r in full if r[1]not in drop]+[oid for oid,(flag,rec)in state.bases().get(k,{}).items()if flag]
 assert wanted==[r[1]for r in live]
 assert len(live)+len(held)==len(full)+sum(flag for flag,_ in state.bases().get(k,{}).values())
 return Counter(before=len(base),after=len(live),review_before=len(prior),review_after=len(held),unchanged=len(live)+len(prior),
   transferred=len(delta),protected_sky=counts['sky'],guard_tests=controls(k,book,base))

def baked(manifest):
 checked=0
 for k,book in manifest['tiles'].items():
  solid={r[1]:r for r in read(BAKE/'solid'/(k+'.json'))}
  held={r[1]:r for r in read(BAKE/'review'/(k+'.json'))}
  assert not (solid.keys()&held.keys())
  for oid,rec in book.items():
   assert oid in held and oid not in solid and rec['keep']['id'] in solid,(k,oid)
   assert held[oid][-1]==['displaced',1.,rec['reason']]
   assert abs(held[oid][3]-rec['source']['h'])<.015
   checked+=1
 report=dict(version=manifest['version'],path=str(BAKE),tiles=len(manifest['tiles']),reviewed=checked,retained=checked)
 dump('checks/v2/seam_baked.json',report,True)
 print(report)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--baked',action='store_true')
 manifest=state.seam_manifest()
 assert len(manifest['tiles'])>0
 assert manifest['files']=={k:len(v)for k,v in manifest['tiles'].items()}
 if parser.parse_args().baked:return baked(manifest)
 os.environ.pop('CHENGDU_SKY',None)
 total=Counter();start=now()
 for i,(k,book)in enumerate(manifest['tiles'].items()):
  total.update(check(k,book))
  if i%10==0:print('tile',i,k,total['before'],total['transferred'],round(now()-start,1),flush=True)
 assert total['transferred']==sum(manifest['files'].values())
 report=dict(version=manifest['version'],tiles=len(manifest['tiles']),counts=total,
  checks='Compared CHENGDU_SEAMS=0 against enabled stock. Every retained row, geometry and attribute, earlier review row, old reason, prior change record and relative order must match. Every transferred shape must match its archived WKT to 1 mm. Checked source protections, retained IDs, stock counts, final bake order and synthetic changes to either geometry, missing target, floors, tags, title and heights.')
 dump('checks/v2/seam_audit.json',report,True)
 print(dict(total),'in',round(now()-start,2),'seconds')
if __name__=='__main__':main()
