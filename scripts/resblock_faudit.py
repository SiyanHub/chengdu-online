"""Validate the written glTF geometry, source tags and full-city viewer tests."""
import struct,sys
from resblock_audit import asset_summary,review_poses
from resblock_fbase import *

def check_tag(info):
 j=next(n for n,i in NUMBER_F.items()if i==info['oid'])
 n=8 if j<20 else (33 if j==24 else 34)
 assert info['floors']==n and info['modelWindowBands']==n-1
 assert info['use']=='apartments'and not info['surveyed']
 assert math.isclose(info['extent'],n*3.05)
 if j==23:
  assert info['conflictingHeightTag_m']==34 and info['comparisonLevelCount']==33
  assert info['originalTop_m']==34
 else:assert info['originalTop_m']==info['extent']
 if j==24:
  assert info['streetArcade']=='game' and len(info['teaSeats'])==2
 else:assert not info.get('teaSeats')
def verify_caps():
 # Reproject the triangles of the actual shell, not its metadata bounding box.
 src=ASSET/(TWO+'.glb')
 doc=load_glb(src)
 data=src.read_bytes()
 cap=struct.unpack_from('<I',data,12)[0]
 start=20+cap+8
 assert data[start-4:start]==b'BIN\x00'
 def values(index):
  accessor=doc['accessors'][index]
  view=doc['bufferViews'][accessor['bufferView']]
  assert 'byteStride' not in view
  offset=start+view.get('byteOffset',0)+accessor.get('byteOffset',0)
  columns={'VEC3':3,'SCALAR':1,'VEC4':4}[accessor['type']]
  fmt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[accessor['componentType']]
  return np.frombuffer(data,fmt,count=columns*accessor['count'],offset=offset).reshape(-1,columns)
 cap_checks={}
 for n in doc['nodes']:
  q=n['extras']
  oid=q['oid'];control=shape(TWO,oid,True)
  mesh=doc['meshes'][n['mesh']]['primitives'][0]
  p=values(mesh['attributes']['POSITION']).astype(float)
  assert np.isfinite(p).all()
  kinds=values(mesh['attributes']['_LUMEN'])[:,3]
  assert all(np.any(kinds==k)for k in (18,20,22))
  t=values(mesh['indices']).reshape(-1,3)
  assert t.max()<len(p)
  a,b,c=p[t].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1.e-8
  stop,label=q['sections'][0]
  assert label.startswith('原始轮廓')
  slab=p[t[:stop,:]]
  upper=slab[np.all(np.abs(slab[:,:,1]-(q['deck_m']-.068))<.0001,axis=1)]
  assert len(upper)
  x,y,z=n['translation']
  rings=upper[:,:,[0,2]]*[1.,-1.]+[x,-z]
  surface=sh.union_all(sh.polygons(rings))
  err=surface.symmetric_difference(control).area
  assert err<.003 and surface.is_valid,(oid,err)
  cap_checks[oid]=dict(symDifference_m2=err,coveredFraction=overlap(control,surface),
                       shellCapTriangles=len(upper))
 return cap_checks
def verify_tea(result,mode):
 records=load_record('f-'+mode+'-tea.json')
 assert len(records)==2
 for j,row in enumerate(records.values()):
  assert row['before']['mode']=='tea' and row['mobile']==(mode=='touch')
  assert row['after']['coords']==row['before']['coords']and row['after']['cupReturned']
  assert row['seat']==result['teaSeats'][j]
  assert not row['before']['errors']and not row['after']['errors']
  assert (FOLDER/f'f-{mode}-{j}-sip.jpg').stat().st_size>10000
 return len(records)
def check_walk():
 from resblock_fwalk import routes
 tests=load_record('f-walk.json')
 expect=routes()
 assert len(tests)==len(expect)
 for rec in expect:
  r=tests[rec['path']+'-'+str(rec['part'])]
  assert r['passed']and not r['errors']
  assert r['originalBlock_m']==rec['originalBlock_m']
  assert r['cross']<.372 and abs(r['along']-rec['length'])<1.05
 return dict(legs=len(tests),metres=sum(r['along']for r in tests.values()),
   maxLateral_m=max(r['cross']for r in tests.values()))
def audit_f(visual=False,installed=False):
 proof=verify_estate()
 assert proof==load_record('registrationF.json')
 result=asset_summary(TWO,ESTATE,{NUMBER_F[n]:ids for n,ids in REPLACES.items()},REF_F,check_tag)
 assert len(result['nodes'])==24 and result['masks']==32 and len(result['teaSeats'])==2
 result['slabs']=verify_caps()
 result['maxPlanarDelta_m2']=max(q['symDifference_m2']for q in result['slabs'].values())
 if visual:
  from resblock_fpreview import VIEWS_F
  result['views']=review_poses('viewerF.json',24,32)
  assert set(load_record('viewerF.json'))==set(VIEWS_F)
  for key in ('f-23','f-courts','f-villas','f-porch'):
   assert (FOLDER/('old-'+key+'.jpg')).stat().st_size>10000
  result['teaActions']={k:verify_tea(result,k)for k in ('keyboard','touch')}
  result['walking']=check_walk()
 if installed:
  entries=load_record('entries-'+TWO+'.json')
  assert len(entries)==3 and list(entries.values())[-1]['drankAndReturned']
  assert all(v['visible']and not v['errors']and v['stats']['adjusted']<.1 for v in entries.values())
  result['publicSpots']=list(entries)
 print({k:v for k,v in result.items()if k not in ('nodes','slabs','teaSeats','validator')})
 save('assetsF.json',result)
if __name__=='__main__':audit_f('--visual'in sys.argv,'--installed'in sys.argv)
