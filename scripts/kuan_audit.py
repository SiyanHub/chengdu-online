"""Walk each mapped centreline, all court entrances and tea approaches.

The viewer's exact WalkGrid is used on the GLB triangles. A direct base tile
is included when present. Otherwise only the place geometry is checked.
"""
from kuan_base import *
from kuan_interior import WALKTOUR
import subprocess,os,tempfile,zipfile
from math import hypot
NODE=r"""
import {glb} from './scripts/plates.mjs'
import {WalkGrid} from './viewer/next/walknet.mjs'
import * as T from 'three'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import validator from 'gltf-validator'
const inputRoots=JSON.parse(process.env.KUAN_SOURCES)
const dir='checks/kuanzhai/',file=inputRoots.places+'/kuanzhai.glb'
const {doc,attr,buf}=glb(file)
const stats=await validator.validateBytes(new Uint8Array(buf),{maxIssues:14})
if(stats.issues.numErrors)console.log('GLTF',stats.issues)
const tests=JSON.parse(process.env.KUAN_TEST_LINES)
const mask=new Set(doc.nodes.flatMap(n=>n.extras.replaces||[]))
const meshes=[]
function add(doc,attr,kind,rows){
 for(const n of doc.nodes){
  if(n.name==='Markings')continue
  const p=doc.meshes[n.mesh].primitives[0],g=new T.BufferGeometry()
  g.setAttribute('position',new T.BufferAttribute(attr(p.attributes.POSITION),3))
  if(p.attributes._LUMEN!=null)g.setAttribute('lamp',new T.BufferAttribute(attr(p.attributes._LUMEN),4))
  let ix=attr(p.indices)
  if(rows){
   let prior=0
   for(const row of rows){
    if(mask.has(row[1]))ix.fill(0,prior*3,row[0]*3)
    prior=row[0]
   }
  }
  g.setIndex(new T.BufferAttribute(ix,1))
  const m=new T.Mesh(g)
  if(n.translation)m.position.fromArray(n.translation)
  meshes.push([m,kind])
 }
}
add(doc,attr,4)
const sources=['kuanzhai']
for(const [name,k]of [['solid',3],['ground',1],['streets',5]]){
 const prefix=inputRoots[name]+'/0_0'
 if(!existsSync(prefix+'.glb')||name==='solid'&&!existsSync(prefix+'.json'))continue
 const t=glb(prefix+'.glb')
 add(t.doc,t.attr,k,name==='solid'?JSON.parse(readFileSync(prefix+'.json')):null)
 sources.push(name)
}
const tea=doc.nodes.flatMap(n=>n.extras.teaSeats||[])
const seats=[]
for(const [x,n,y,X,N,Y]of tea){
 const g=new WalkGrid(meshes,x,y,-n,5)
 const sz=g.floor(x,-n,y-.11,y+.08),cz=g.floor(X,-N,Y-.093,Y+.11)
 const d=Math.hypot(X-x,N-n)
 const sx=x+(x-X)*.66/d,sn=n+(n-N)*.66/d
 const floor=g.floor(sx,-sn,y-.92,y-.19)
 seats.push({x,n,seatDelta:sz?+(sz.y-y).toFixed(4):null,cupDelta:cz?+(cz.y-Y).toFixed(4):null,canStand:!!floor&&g.clear(sx,-sn,floor.y)})
}
const findings=[]
for(const [id,path] of tests){
 let start=path[0],grid=null,last,steps=0,maxRise=0,failed=0,first,cm=0,gaps=0
 for(const [x1,n1,z1]of path.slice(1)){
  const [x0,n0,z0]=start,L=Math.hypot(x1-x0,n1-n0),stepsCount=Math.max(1,Math.ceil(L/.143))
  for(let j=0;j<=stepsCount;j++){
   const t=j/stepsCount,x=x0+(x1-x0)*t,z=-n0-(n1-n0)*t,h=z0+(z1-z0)*t
   if(!grid||Math.hypot(x-grid.x,z-grid.z)>13.25)grid=new WalkGrid(meshes,x,last??h,z,14.25,4,4)
   let next=last===undefined?grid.floor(x,z,h-.49,h+.47)?.y:grid.tryAt(x,z,last)
   if(next==null||!grid.clear(x,z,next)){
    let q=grid.floor(x,z,(last??h)-.71,(last??h)+.31)
    if(!q)gaps++
    if(!first)first={pos:[+x.toFixed(2),+(-z).toFixed(2)],ground:q?.y===undefined?null:+q.y.toFixed(2),last:last===undefined?null:+last.toFixed(2),kind:q?.kind}
    last=undefined;failed++
   }else{
    if(last!==undefined)maxRise=Math.max(maxRise,Math.abs(next-last))
    last=next
   }
   steps++
  }
  start=[x1,n1,z1]
  cm+=L
 }
 findings.push({id,m:+cm.toFixed(2),steps,failed,gaps,maxRise:+maxRise.toFixed(4),first})
}
const bad=findings.filter(q=>q.failed)
const result={sources,triangles:stats.info.totalTriangleCount,errors:stats.issues.numErrors,warnings:stats.issues.numWarnings,masks:mask.size,
 attempts:findings.length,samples:findings.reduce((n,r)=>n+r.steps,0),passed:findings.length-bad.length,seats,findings}
writeFileSync(dir+'walk.json',JSON.stringify(result,null,2))
console.log('GLB',stats.issues.numErrors,stats.issues.numWarnings,'Layers',sources,'seats',seats)
console.log('Paths',findings.length,'Passed',result.passed,'Samples',result.samples,'Top rise',Math.max(...findings.map(q=>q.maxRise)))
for(const b of bad)console.log(JSON.stringify(b))
if(stats.issues.numErrors||bad.length||seats.some(s=>s.seatDelta==null||s.cupDelta==null||Math.abs(s.seatDelta)>.009||Math.abs(s.cupDelta)>.009||!s.canStand))process.exitCode=2
"""
def stamped(points):
 # Insert height checkpoints every five metres, allowing the Walking grid
 # to follow the local undulation after an interrupted segment.
 out=[]
 for x,y in sh.get_coordinates(sh.segmentize(LineString(points),5.)):
  out.append([*np.round(en(x,y),4),round(grade(x,y)+BASE+.166,4)])
 return out
def routes():
 report=read(HERE/'model.json')
 data=[]
 for o,t in report['routes'].items():data.append([o,stamped(t['path_m'])])
 for o in LINKS:
  line=W[o]
  if o=='w355848640':line=LineString([line.interpolate(line.project(Point(0,-64.488))).coords[0],*list(line.coords)[-2:]])
  data.append([o,stamped(line.coords)])
 for i,t in enumerate(report['portals']):
  x,y=t['centre'];q=t['inside']
  end=at(t['centre'],q,1.-min(.18,1.41/length(t['centre'],q)))
  data.append([t['oid']+'-'+str(i),stamped([t.get('approach',[x,lane(t['road'],x)]),t['entry'],[x,y],end])])
 for name,pts in WALKTOUR.items():data.append([name,stamped(pts)])
 # Also sample left/right traversals. The width remains an accessibility
 # test of this model, not a claim about the surveyed street.
 for name,pts in list(data):
  dist=.36 if '-'in name else 1.06 if name in STREETS else .491
  line=local(LineString([(e,n)for e,n,_ in pts])).simplify(.001)
  points=sh.get_coordinates(line)
  delta=np.diff(points,axis=0)
  normal=delta[:,::-1]*np.array([-1,1])/np.linalg.norm(delta,axis=1)[:,None]
  advance=np.vstack([normal[0],normal])
  depart=np.vstack([normal,normal[-1]])
  bisector=(advance+depart)/(1+(advance*depart).sum(axis=1)[:,None])
  for sign,d in (('L',dist),('R',-dist)):
   data.append([name+'/'+sign,stamped(points+d*bisector)])
 for o,t in report['routes'].items():
  if t['axis_m']!=t['path_m']:data.append([o+'/OSM',stamped(t['axis_m'])])
 return data
def audit_roots(tmp):
 out={}
 for group,items in [('places',['kuanzhai.glb']),('solid',['0_0.glb','0_0.json']),('ground',['0_0.glb']),('streets',['0_0.glb'])]:
  src=Path('city/v2')/group
  lib=Path('city/library')/(group+'.zip')
  if lib.is_file()and (os.environ.get('KUAN_FORCE_LIB')=='1' or not all((src/f).is_file()for f in items)):
   src=Path(tmp)/group
   src.mkdir()
   # Read only the four entries needed for this block and remove the
   # temporary copies on exit. No global unpack or base mutations.
   with zipfile.ZipFile(lib)as package:
    for f in items:(src/f).write_bytes(package.read(group+'/'+f))
  out[group]=src.as_posix()
 return out

def run():
 test=NODE.replace('JSON.parse(process.env.KUAN_TEST_LINES)',json.dumps(routes(),separators=(',',':')))
 with tempfile.TemporaryDirectory(dir=HERE,prefix='audit-')as tmp:
  env={**os.environ,'KUAN_SOURCES':json.dumps(audit_roots(tmp))}
  p=subprocess.run(['node','--input-type=module','-'],input=test,encoding='utf8',env=env)
 if p.returncode:raise SystemExit(p.returncode)
if __name__=='__main__':run()
