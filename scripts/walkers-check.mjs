/** Geometry, pose and road-mask invariants, independent of the city server. */
import assert from 'node:assert/strict'
import {Matrix4,Vector3} from 'three'
import {body,styleCount,dyeCount,outfit,traveler} from '../viewer/next/walkersBody.mjs'
import {bakePose,bind,boneCount,shoe} from '../viewer/next/walkersRig.mjs'
import {along,passingRoom} from '../viewer/next/walkersNav.mjs'
import {trafficSurface} from '../viewer/next/walkersPaths.mjs'

const points=Array.from({length:35},(_,i)=>({x:0,y:0,z:i*.31,s:i*.31,dx:0,dz:1,l:0,r:0}))
const route={points,length:points.at(-1).s,width:.58}
assert.equal(along(route,3.1,.84).x,-.58)
assert.equal(along(route,3.1,-.84).x,.58)
assert(passingRoom(route,6,1,1))
points[10].r=null
assert(!passingRoom(route,6,1,1))
assert.equal(along(route,3.1,.58).x,0)
const roads=[{ax:1,az:1,bx:9,bz:1,cx:1,cz:9,ay:5,by:5,cy:5,av:0,bv:0,cv:8,half:4.6}]
assert(trafficSurface(roads,2,2,5))
assert(!trafficSurface(roads,2,8,5))
assert(!trafficSurface(roads,2,2,9))

const tri=[]
for(let style=0;style<styleCount;style++)for(const far of [false,true]){
 const g=body(style,far)
 const {position,jointDye,clothAO,normal}=g.attributes
 assert.equal(outfit(227519,style).length,dyeCount)
 for(const attr of [position,jointDye,clothAO,normal]){
  assert.equal(attr.count,position.count);assert(attr.array.every(Number.isFinite))
 }
 assert(g.index.array.every(i=>i<position.count))
 for(let k=0;k<position.count;k++){
  assert(jointDye.getX(k)<boneCount&&jointDye.getY(k)<boneCount)
  assert(jointDye.getZ(k)>=0&&jointDye.getZ(k)<=1)
  assert(jointDye.getW(k)<dyeCount)
 }
 tri.push(g.index.count/3)
 g.dispose()
}
const data=new Float32Array(16*boneCount)
const pose={scale:1,route,side:0,s:5,y:0,dir:1,pitch:-.12,look:.37,seed:2}
const mat=i=>new Matrix4().fromArray(data,i*16)
const world=(k,p)=>new Vector3(...p).applyMatrix4(mat(k))
let poses=0,slip=0,jointGap=0,clearance=0,grip=0
for(const style of [0,traveler])for(const stride of [1.02,1.144,1.32])for(const motion of [0,.56,1])for(let i=0;i<240;i++){
 const phase=i/240,age=phase*3
 bakePose({...pose,style,stride,motion,age,phase,greet:motion===0?Math.max(0,2.92-age):0},data,0)
 if(style===traveler)grip=Math.max(grip,world(14,[.19,.773,0]).distanceTo(world(15,[0,.796,0])))
 poses++
 assert(data.every(Number.isFinite))
 for(let k=0;k<boneCount;k++)assert(Math.abs(mat(k).determinant()-1)<1e-5)
 for(let side=0;side<2;side++){
  const k=3+side*6
  for(const j of [k+1,k+2,k+4,k+5])jointGap=Math.max(jointGap,world(j-1,bind[j]).distanceTo(world(j,bind[j])))
  const h=world(k+2,bind[k+2]).y
  const heel=world(k+2,[bind[k][0],0,-.066]).y,toe=world(k+2,[bind[k][0],0,.173]).y
  assert(Math.min(heel,toe)>-.006&&h<.208)
  if(phase<.55&&motion===1&&!side){
   const f=shoe({},phase,stride,1,-1)
   slip=Math.max(slip,Math.abs(f.z+phase*stride-stride*.551*.5))
   clearance=Math.max(clearance,Math.min(heel,toe))
  }
 }
}
console.log({tri,poses,jointGap,slip,clearance,grip})
assert(jointGap<.009&&slip<1e-5&&clearance<.016&&grip<.005)
