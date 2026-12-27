"""Repeatable checks against the installed ZIP. All inputs remain read only."""
import zipfile
from skyline_audit import check_asset
from skyline_scan import SOLID,places
from skyline_more import *
import skyline_more_tx as tx
import skyline_more_school as jy

def audit():
 _,owners,_=places(include_overlays=True)
 occupied={i for i,owner in owners.items()if owner not in {n+'.glb'for n in RANGES}}
 # Include earlier files explicitly. A dictionary cannot detect collisions with
 # a duplicate key that was encountered later during directory traversal.
 for file in ASSET.glob('*.glb'):
  if file.stem in RANGES:continue
  for node in load_glb(file)['nodes']:
   occupied.update(node.get('extras',{}).get('replaces',[]))
 seen=set();masks=occupied.copy()
 with zipfile.ZipFile(SOLID)as archive:
  assets={k:check_asset(ASSET/(k+'.glb'),DATA[k],archive,seen,masks)for k in RANGES}
 assert len(seen)==len(masks-occupied)==9
 totals=dict(files=len(RANGES),nodes=len(seen),masks=len(masks-occupied),
  triangles=sum(a['triangles']for a in assets.values()),bytes=sum(a['bytes']for a in assets.values()))
 for key,data in assets.items():
  assert data['reference']==ref(key)
  originals=DATA[key]['blocks']
  for node in data['nodes']:
   oid=node['oid'];source=originals[oid]
   assert node['old'][0]['oid']==oid
   assert node['source'] in ('doc','photo','evidence')
   assert source['bottom_m']==0 and source['levels']==0
   if key==JY:
    g=shape(JY,oid)
    assert shape(JY,jy.CAMPUS,True).covers(g)
    assert source['use']in ('school','cbEducation') and source['source']in('match','cb','blend')
    assert node['top_m']<26<source['top_m']
    assert max((g.intersection(shape(JY,i)).area for i in originals if i!=oid),default=0)<.01
   else:
    assert node['top_m']==source['top_m']==219.
    assert shape(TX,tx.PROJECT,True).covers(shape(TX,oid))
 assert len(tx.PITCH)==45 and abs(sum(tx.PITCH)-206.4)<.0001
 assert tx.PITCH[-7:]==[6.35]*6+[6.3]
 towers=[]
 for j,oid in enumerate(tx.IDS):
  tower=Tower(TX,[oid])
  f=tx.entrance_axis(tower,j)
  verge=Polygon([tower.geo(*f.xy(u,v))for u,v in [(-10,.01),(10,.01),(10,9.2),(-10,9.2)]])
  assert not shape(TX,'r17928330',True).intersects(verge)
  assert not any(shape(TX,i).intersects(verge)for i in DATA[TX]['blocks']if i!=oid)
  clearance=min(verge.distance(sh.from_wkt(t['line']))-t['width_m']/2 for t in DATA[TX]['roads'].values())
  assert clearance>0 and abs(tower.domain.length-191.55)<1.
  towers.append(dict(oid=oid,perimeter_m=tower.domain.length,approachClearance_m=clearance))
 old=DATA[JY]['blocks']
 area=sum(old[i]['area_m2']*old[i]['top_m']for i in seen if i in old)
 hall=Tower(JY,[jy.DINING]);cafeteria=hall.domain
 assert jy.theatre().disjoint(cafeteria)
 assert all(hall.into(shape(JY,i)).disjoint(jy.theatre())for i in old)
 from base import rect
 with zipfile.ZipFile(SOLID.with_name('wood.zip'))as trees:
  key=DATA[JY]['key']
  grove=np.frombuffer(trees.read('wood/'+key+'.bin'),'<i2').reshape(-1,6)
  west,_,_,north=rect(*map(int,key.split('_')))
  observed={(round(x),round(y))for e,n,*_ in grove.tolist()for x,y in [hall.local(west+.2*e,north-.2*n)]}
  assert set(jy.TREES)<=observed
 markings=[jy.court(*args)for args in jy.COURTS]+[rotate(box(-7,-3.3,7,3.3),-12)]
 for i,patch in enumerate(markings):
  assert cafeteria.buffer(-.77).covers(patch)
  assert all(patch.disjoint(test)for test in markings[:i])
 report=dict(totals=totals,assets=assets,txPerimeters=towers,
   txDocumentedStandardPitch=3.9,txModelPitches=tx.PITCH,
   schoolDesignText_m2=94376.43,schoolDesignFooter_m2=96176.43,
   schoolDiagnosticOnly=dict(oldEnvelopeVolume_m3=area,areaEquivalent_3p6m=area/3.6,
     areaEquivalent_4p5m=area/4.5))
 save_extra('assets.json',report)
 print(totals,towers,report['schoolDiagnosticOnly'])
if __name__=='__main__':audit()
