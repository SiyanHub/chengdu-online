"""Build only the optional Daci Temple / Taikoo Li place."""
import os,time
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from daci_lanes import *
def generate():
 start=time.monotonic()
 doc=GLB(dict(source='OSM contributors, CBMF, published local references and procedural interpretation. See research/daci.md. No survey or recovered interiors.',
  units='metres',localOrigin=CENTER,orientationRadians=ANGLE))
 PARTS.clear()
 halls(doc);courtyard(doc);mall(doc);public_space(doc)
 file=ASSET/'daci.glb'
 staged=HERE/'first.glb'
 count=doc.write(staged)
 ids=[o for n in doc.j['nodes']for o in n['extras'].get('replaces',[])]
 assert len(ids)==len(set(ids))and set(ids)==set(PARTS)
 assert all(not STOCK[o]['manual']and STOCK[o]['min_m']==0 for o in ids)
 assert all(not STOCK[o]['levels']or STOCK[o]['levels']==PARTS[o]['floors']for o in ids)
 assert len(TEAS)==4
 for x,y,z,X,Y,Z,k in TEAS:
  assert .58<=hypot(x-X,y-Y)<=.75 and .22<Z-z<.389
 report=dict(triangles=count,bytes=staged.stat().st_size,parts=len(doc.j['nodes']),replaces=ids,
  teaSeats=TEAS,blocks=PARTS,paths=list(PEDESTRIAN),coverFootprints=SHELTER,
  poolLevels=next(n['extras']['surfaceZ']for n in doc.j['nodes']if 'surfaceZ'in n['extras']))
 dump(HERE/'model.json',report,True)
 if not os.getenv('DACI_STAGE'):staged.replace(file)
 print('Staged'if os.getenv('DACI_STAGE')else'Published',file,count,'triangles',report['bytes'],'bytes in',round(time.monotonic()-start,3),'s')
if __name__=='__main__':generate()
