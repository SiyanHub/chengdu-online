"""Run the application's WalkGrid on Luodai, both original tiles and all masked outlines."""
import json,os,subprocess,tempfile
from zipfile import ZipFile
from town_base import *
from kuan_audit import NODE
def stamped(points):
 return [[*np.round(en(x,y),4),round(grade(x,y)+BASE+.211,4)]
         for x,y in sh.get_coordinates(sh.segmentize(LineString(points),5.))]
def routes():
 out=[];offsets={}
 walks=read(HERE/'model.json')['paths']
 for name,path in [*PATHS.items(),*walks.items()]:
  points=sh.get_coordinates(path)if name in PATHS else np.asarray(path)
  delta=np.diff(points,axis=0)
  normal=delta[:,::-1]*np.array([-1,1])/np.linalg.norm(delta,axis=1)[:,None]
  arrive=np.vstack([normal[0],normal])
  depart=np.vstack([normal,normal[-1]])
  shift=(arrive+depart)/(1+(arrive*depart).sum(axis=1)[:,None])
  # The actual polygon clearance at pinch points is 0.49–0.57 m to one side.
  # Reserve 0.228 m for the controller and 0.14 m for door frames and stone plinths.
  gap=min((q.distance(path)for o,q in B.items()if q.distance(path)>.28),default=99)if name in PATHS else 99
  width=min(.35 if name in MAIN else .31,gap-.373)
  offsets[name]=round(width,4)
  out.append([name,stamped(points)])
  for label,d in (('L',width),('R',-width)):out.append([name+'/'+label,stamped(points+shift*d)])
 return out,offsets
def run():
 node=NODE.replace('kuanzhai','town').replace('maxIssues:14','maxIssues:500')
 for token in ('for(const [name,k]of',"inputRoots[name]+'/0_0'","sources.push(name)","JSON.parse(process.env.KUAN_TEST_LINES)","if(!existsSync(prefix+'.glb')"):
  assert token in node,('Review the shared collision probe',token)
 node=node.replace("['streets',5]","['streets',5],['sport',6]")
 node=node.replace('meshes.push([m,kind])',"meshes.push([m,kind===1&&n.name==='Decks'?2:kind])")
 node=node.replace('for(const [name,k]of',f'for(const key of {json.dumps(KEYS)})for(const [name,k]of')
 node=node.replace("inputRoots[name]+'/0_0'","inputRoots[name]+'/'+key").replace('sources.push(name)','sources.push(name+"/"+key)')
 node=node.replace("if(!existsSync(prefix+'.glb')||name==='solid'&&!existsSync(prefix+'.json'))continue","if(!existsSync(prefix+'.glb')||name==='solid'&&!existsSync(prefix+'.json')){if(name==='sport')continue;throw Error(prefix)}")
 if os.getenv('TOWN_STAGE'):node=node.replace("inputRoots.places+'/town.glb'","'checks/town/first.glb'")
 tests,offsets=routes()
 test=node.replace('JSON.parse(process.env.KUAN_TEST_LINES)',json.dumps(tests,separators=(',',':')))
 with tempfile.TemporaryDirectory(dir=HERE,prefix='audit-')as tmp:
  roots={'places':ASSET.as_posix()}
  seen={};sport=[]
  for name in ('ground','solid','streets','sport'):
   path=Path(tmp)/name
   path.mkdir();roots[name]=path.as_posix()
   with ZipFile('city/library/'+name+'.zip')as zip:
    for key in KEYS:
     for ext in (('.glb','.json')if name=='solid'else('.glb',)):
      fn=name+'/'+key+ext
      if name=='sport':
       if fn not in zip.namelist():continue
       sport.append('sport/'+key)
      data=zip.read(fn)
      (path/(key+ext)).write_bytes(data)
      if name=='solid'and ext=='.json':
       for row in json.loads(data):
        if row[1]in IDS:seen[row[1]]=key
  assert seen=={o:STOCK[o]['key'] for o in IDS},'Base solids changed, review masks before use'

  env={**os.environ,'KUAN_SOURCES':json.dumps(roots)}
  task=subprocess.run(['node','--input-type=module','-'],input=test,encoding='utf8',env=env)
 if task.returncode:raise SystemExit(task.returncode)
 result=read(HERE/'walk.json')
 assert result['masks']==len(seen) and len(result['seats'])==4 and result['attempts']==len(tests)
 required={'town',*sport,*(k+'/'+key for k in ('solid','ground','streets')for key in KEYS)}
 assert set(result['sources'])==required
 result.update(offset_m=offsets,verifiedSourceRows=len(seen))
 dump(HERE/'walk.json',result,True)
if __name__=='__main__':run()
