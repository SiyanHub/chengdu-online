"""Build only the optional Kuanzhai place. No city base tiles are changed."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from kuan_lanes import *
import time
def generate():
 start=time.monotonic()
 doc=GLB(dict(source='OSM contributors, CHRUC, CBMF, local street reports and procedural interpretation. See research/kuanzhai.md. No survey or recovered interiors.',
  units='metres',localOrigin=CENTER,orientationRadians=ANGLE))
 book=houses(doc)
 grounds(doc)
 file=ASSET/'kuanzhai.glb'
 staging=HERE/'build.glb'
 count=doc.write(staging)
 ids=[oid for n in doc.j['nodes']for oid in n['extras'].get('replaces',[])]
 assert len(ids)==len(set(ids)) and set(ids)==set(book)
 assert all(not STOCK[oid]['protected']for oid in ids)
 assert len(TEAS)==4
 for x,y,z,X,Y,Z,k in TEAS:
  assert .58<=hypot(x-X,y-Y)<=.75 and .22<Z-z<.389
 report=dict(triangles=count,bytes=staging.stat().st_size,parts=len(doc.j['nodes']),replaces=ids,
  portals=PORTS,routes=RANGES,teaSeats=TEAS,blocks=book)
 dump(HERE/'model.json',report,True)
 staging.replace(file)
 print('Published',file,count,'triangles',report['bytes'],'bytes in',round(time.monotonic()-start,3),'s')
if __name__=='__main__':generate()
