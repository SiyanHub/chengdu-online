// Offline coverage for the fitted outdoor courts and deterministic shot physics.
import {readFileSync,readdirSync} from 'node:fs'
import assert from 'node:assert/strict'
import * as T from 'three'
import {Shot,hoops,flexNet} from '../viewer/next/life-court.mjs'
import {Gaiwan,nearestCup} from '../viewer/next/life-models.mjs'
import {fitting,mountAlong} from '../viewer/next/fittings.mjs'

function equipment(path){
 const data=readFileSync(path),size=data.readUInt32LE(12)
 const doc=JSON.parse(data.toString('utf8',20,20+size))
 const node=doc.nodes.find(m=>m.name==='Equipment')
 if(!node)return null
 const attr=doc.meshes[node.mesh].primitives[0].attributes
 const geometry=new T.BufferGeometry()
 for(const [name,code,Type,n]of [['position','POSITION',Float32Array,3],['color','COLOR_0',Uint8Array,4]]){
  const a=doc.accessors[attr[code]]
  const offset=data.byteOffset+28+size+doc.bufferViews[a.bufferView].byteOffset+(a.byteOffset||0)
  geometry.setAttribute(name,new T.BufferAttribute(new Type(data.buffer,offset,a.count*n),n,n===4))
 }
 return {geometry,position:new T.Vector3(...node.translation)}
}
const base='city/v2/sport/'
let rims=0,batches=0
for(const file of readdirSync(base).filter(f=>f.endsWith('.glb'))){
 const areas=JSON.parse(readFileSync(base+file.replace('.glb','.json'),'utf8'))
 const pairs=areas.filter(a=>a.kind==='basketball').flatMap(a=>a.units)
 const mesh=equipment(base+file)
 const targets=mesh?hoops(mesh):[]
 assert.equal(targets.length,pairs.length*2,file)
 if(mesh)assert.equal(hoops(mesh),targets)
 const pos=mesh?.geometry.attributes.position,original=pos?.array.slice()
 for(const hoop of targets){
  const before=pos.version
  flexNet(hoop,.132)
  assert.equal(pos.version,before+1,file)
  const [{start,count}]=pos.updateRanges
  assert.equal(count,180)
  assert.equal(pos.array[start+1],original[start+1])
  assert(pos.array[start+13]<original[start+13])
  flexNet(hoop,null)
 }
 if(mesh)assert.deepEqual(pos.array,original)
 for(let i=0;i<pairs.length;i++){
  const [x,n,w,l]=pairs[i]
  const a=targets[2*i],b=targets[2*i+1]
  const midpoint=a.point.clone().lerp(b.point,.5)
  assert(Math.hypot(midpoint.x-x,midpoint.z+n)<.005,file)
  assert(Math.abs(Math.hypot(a.point.x-b.point.x,a.point.z-b.point.z)-(l-3.15))<.006,file)
  assert(a.normal.dot(b.normal)<-.999,file)
  assert(a.normal.dot(b.point.clone().sub(a.point))>0,file)
 }
 rims+=targets.length;batches++
}
let cases=0
for(const angle of [0,1.3,2.9,-2.3]){
 const n=new T.Vector3(Math.sin(angle),0,Math.cos(angle))
 const hoop={point:new T.Vector3(20785,6.31,-19986),normal:n}
 for(const d of [1.64,2.5,5.8,7,10.96]){
  for(const timing of [-5,-1,0,1,5]){
   const start=hoop.point.clone().addScaledVector(n,d)
   start.y-=1.27
   const a=new Shot(start,hoop,timing),b=new Shot(start,hoop,timing)
   a.advance(3.4)
   for(let i=0;i<68;i++)b.advance(.05)
   assert.equal(a.made,Math.abs(timing)<=1)
   assert.equal(a.made,b.made)
   assert.equal(a.p.distanceTo(b.p),0)
   assert(a.landed)
   cases++
  }
 }
}
// Borrow a cup, return it and repeat after a fixture batch rebuild. This
// deliberately reverses the two instances to expose stale index mistakes.
const settings=[]
mountAlong({sx:34,sz:291,ux:.8,uz:.6},{prop:(...a)=>settings.push(a)})(2,1.2,3,'teatable',.873,.4)
const [[tx,ty,tz]]=settings
const bowls=settings.filter(v=>v[5]==='teabowl')
assert.equal(bowls.length,2)
const tableware=new T.InstancedMesh(fitting('teabowl'),new T.MeshLambertMaterial(),2)
const rebuild=items=>{
 tableware.count=items.length
 items.forEach(([x,y,z,u,v,,s],i)=>tableware.setMatrixAt(i,new T.Matrix4().makeRotationY(-Math.atan2(v,u)).scale(new T.Vector3(s,s,s)).setPosition(x,y,z)))
 tableware.instanceMatrix.needsUpdate=true
 return tableware.instanceMatrix.array.slice()
}
const before=rebuild(bowls)
const hand=Object.assign(Object.create(Gaiwan.prototype),{root:{visible:false}})
const cup=nearestCup(tableware,tx,ty+.771*.873,tz,new T.Vector3(...bowls[0].slice(0,3)))
hand.take(cup);hand.take(cup)
assert.equal(tableware.count,1)
hand.putBack()
assert.deepEqual(tableware.instanceMatrix.array,before)
hand.take(cup)
const next=rebuild(bowls.toReversed())
hand.take(cup)
assert.equal(tableware.count,1)
hand.putBack()
assert.equal(tableware.count,2)
assert.deepEqual(tableware.instanceMatrix.array,next)
console.log({batches,rims,cases,tea:'pickup, restore and reorder verified'})
