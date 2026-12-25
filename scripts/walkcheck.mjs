import {WalkGrid,EYE,hitPrism} from '../viewer/next/walknet.mjs'
import {strict as assert} from 'node:assert'
import * as T from 'three'
const floor=(y,x=0,z=0,w=18,d=18)=>new T.Mesh(new T.PlaneGeometry(w,d).rotateX(-Math.PI/2).translate(x,y,z))
const box=(x,y,z,w,h,d)=>new T.Mesh(new T.BoxGeometry(w,h,d).translate(x,y,z))
let wall=box(-2,2,0,.24,4,9), bridge=box(0,3.7,0,5,.6,4)
let world=new WalkGrid([[floor(0),1],[wall,3],[bridge,2]],0,0,0)
assert.equal(world.tryAt(0,0,0),0)
assert.equal(world.tryAt(0,0,4),4)
assert.equal(world.tryAt(-1.7,0,0),null)
assert.equal(world.tryAt(-2.23,1,0),null)
assert.equal(world.tryAt(-1.6,0,0),0)
assert.equal(world.tryAt(0,2.3,4),null)
for(const h of [0,.2,5,22]){
 let p=new WalkGrid([[floor(h),1],[box(1,h+1.6,0,1.3,.3,1),2],[box(-1,h+2.7,0,1.3,.3,1),2]],0,h,0)
 assert.equal(p.tryAt(1.2,.2,h),null)
 assert(Math.abs(p.tryAt(-1.2,.2,h)-h)<.00004)
}
for(const s of [1,-1]){
 let stairs=[floor(0),...Array.from({length:13},(_,i)=>box((i+.5)*.33*s,.09*(i+1),0,.33,.18*(i+1),4.5))]
 let g=new WalkGrid(stairs.map(a=>[a,4]),0,0,0,12,5,6)
 let y=0
 for(let f=0;f<2;f++)for(let k=0;k<105;k++){
  const x=((f?104-k:k)-4)*.041*s
  let h=g.tryAt(x,0,y)
  assert.notEqual(h,null,'stair '+x+' '+y)
  assert(Math.abs(h-y)<.181)
  y=h
 }
 assert.equal(y,0)
}
assert(hitPrism(0,-2,-2,0,10,0,0,-2,3,.32,1.85,.228))
assert(!hitPrism(1,-2,-2,1,10,0,1,-2,3,.32,1.85,.228))
console.log('walk grid ok, eye at',EYE)

import {Obstacles,vehicleDistance} from '../viewer/next/solids.mjs'
function visible(x,y,z,w,h,d,t=0){
 const m=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),1)
 const a=new T.Matrix4().makeRotationY(t).scale(new T.Vector3(w,h,d)).setPosition(x,y,z)
 m.setMatrixAt(0,a)
 return m
}
const city={arch:{forms:{object:visible(-2,1,-2,3,2,.15,Math.PI/4)}},streets:{fleet:{vehicles:new Map([[1,visible(0,0,3,1,1,1,Math.PI/2)]])},lamps:{object:visible(0,3,0,1,1,1)}},canopy:{geo:null,near:[visible(5,0,3,8,6,8)]}}
const obs=new Obstacles(city,0,0)
for(const z of [1,2,3,4,5]){
 assert(obs.overlaps(.16,z,.33,1.89))
 assert(!obs.overlaps(1.29,z,.33,1.89))
}
assert(!obs.overlaps(0,0,.34,1.89))
assert(obs.overlaps(0,0,2.7,4.2))
assert(obs.overlaps(-2.88,-1.16,.38,1.81))
assert(!obs.overlaps(-2.88,-1.79,.38,1.81))
assert(obs.overlaps(5.33,3,.31,1.87))
assert(!obs.overlaps(5.58,3,.31,1.87))
assert(obs.overlaps(5.58,3,.31,1.87,.22,true))
assert(!obs.overlaps(5.58,3,.31,1.27,.22,true))
console.log('walking collisions ok including rotated car, wall, elevated parts, tree trunk and crown')