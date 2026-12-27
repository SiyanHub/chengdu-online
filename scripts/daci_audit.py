"""Validate public paths in the optional Daci layer and underlying city tiles."""
import os,json,subprocess,tempfile
from daci_lanes import *
from daci_trails import ROUTES
from kuan_audit import NODE,audit_roots
def stamped(points):
 return [[*np.round(en(x,y),4),round(grade(x,y)+BASE+.211,4)]
         for x,y in sh.get_coordinates(sh.segmentize(LineString(points),5.))]
def routes():
 out=[]
 for name,path in [*PEDESTRIAN.items(),*ROUTES.items()]:
  points=sh.get_coordinates(path)if name in PEDESTRIAN else np.asarray(path)
  delta=np.diff(points,axis=0)
  normal=delta[:,::-1]*np.array([-1,1])/np.linalg.norm(delta,axis=1)[:,None]
  arrive=np.vstack([normal[0],normal])
  depart=np.vstack([normal,normal[-1]])
  shift=(arrive+depart)/(1+(arrive*depart).sum(axis=1)[:,None])
  width=.35 if name in PEDESTRIAN else .319
  out.append([name,stamped(points)])
  for label,d in (('L',width),('R',-width)):out.append([name+'/'+label,stamped(points+shift*d)])
 return out
def run():
 # Merchant glass carries a UV channel consumed by the viewer shader.
 # Leave room for informational UNUSED_OBJECT notes in stock validators.
 node=NODE.replace('kuanzhai','daci').replace('maxIssues:14','maxIssues:400')
 if os.getenv('DACI_STAGE'):node=node.replace("inputRoots.places+'/daci.glb'","'checks/daci/first.glb'")
 test=node.replace('JSON.parse(process.env.KUAN_TEST_LINES)',json.dumps(routes(),separators=(',',':')))
 with tempfile.TemporaryDirectory(dir=HERE,prefix='audit-')as tmp:
  roots=audit_roots(tmp)
  roots['places']=ASSET.as_posix()
  env={**os.environ,'KUAN_SOURCES':json.dumps(roots)}
  task=subprocess.run(['node','--input-type=module','-'],input=test,encoding='utf8',env=env)
 if task.returncode:raise SystemExit(task.returncode)
if __name__=='__main__':run()
