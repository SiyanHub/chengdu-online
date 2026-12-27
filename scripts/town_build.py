"""Regenerate only the optional Luodai overlay and its audit input from the compact source."""
import os,time
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from town_lanes import *
def generate():
 start=time.monotonic()
 doc=GLB(dict(source='OSM contributors, CBMF and procedural interpretations from public references listed in research/town.md. No indoor survey.',
  units='metres',localOrigin=CENTER,orientationRadians=ANGLE))
 for items in (PARTS,TEAS,ROUTES,VOIDS,COVERED,SPLITS,HALLS):items.clear()
 residential(doc);halls(doc);tulou(doc);lanes(doc)
 file=ASSET/'town.glb'
 staged=HERE/'first.glb'
 count=doc.write(staged)
 ids=[o for n in doc.j['nodes']for o in n['extras'].get('replaces',[])]
 assert len(ids)==len(set(ids))and set(ids)==set(PARTS)==set(IDS)
 assert all(not STOCK[o]['manual']and STOCK[o]['min_m']==0 for o in ids)
 assert all(not STOCK[o]['levels']or STOCK[o]['levels']==PARTS[o]['floors']for o in ids)
 assert len(TEAS)==4
 for x,y,z,X,Y,Z,k in TEAS:assert .58<=math.hypot(x-X,y-Y)<=.75 and .22<Z-z<.389
 report=dict(triangles=count,bytes=staged.stat().st_size,parts=len(doc.j['nodes']),replaces=ids,teaSeats=TEAS,
   blocks=PARTS,paths=ROUTES,covered=COVERED,skywells=VOIDS,shops=SPLITS,halls=HALLS,
   street_m={o:round(q.length,3)for o,q in PATHS.items()})
 dump(HERE/'model.json',report,True)
 if not os.getenv('TOWN_STAGE'):staged.replace(file)
 print('Staged'if os.getenv('TOWN_STAGE')else'Updated',file,count,'triangles',report['bytes'],'bytes in',round(time.monotonic()-start,3),'s')
if __name__=='__main__':generate()
