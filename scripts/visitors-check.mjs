/** Node-only deterministic QA. Exercise the shader inputs and actual motion
 * state without a canvas. Geometry-to-pavement fitting is independently
 * checked in visitors-routes.mjs. */
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {visits} from '../viewer/next/visitorsPaths.mjs'
import {bind,boneCount,bakePose} from '../viewer/next/walkersRig.mjs'
import {gesture,attention} from '../viewer/next/visitorsPose.mjs'
import {visitorBody,roles} from '../viewer/next/visitorsWardrobe.mjs'
import {body} from '../viewer/next/walkersBody.mjs'
globalThis.innerWidth=1280
const {createVisitors}=await import('../viewer/next/visitors.mjs')
const stats={avatars:0,frames:0,nearTriangles:0,farTriangles:0,maxArmError:0,
 maxVelocity:0,minStandingDistance:Infinity,maxPeople:0,maxCompact:0,maxDraws:0,
 maxTriangles:0,turns:0,pauses:0,activities:0,visibility:0,simulations:0,sweepMM:{}}
const raw=new Float32Array(boneCount*16)
const m=new T.Matrix4(),va=new T.Vector3(),vb=new T.Vector3()
function joint(v,k){return v.fromArray(bind[k]).applyMatrix4(m.fromArray(raw,16*k))}
// Mirror the vertex shader, including both joint weights. Envelope the full
// range of visitor sizes to check the clearance used by the route sampler.
function sweep(mesh,extent){
 const {position:{array:q},jointDye:{array:w}}=mesh.attributes
 for(let j=0,k=0;j<q.length;j+=3,k+=4){
  va.fromArray(q,j).applyMatrix4(m.fromArray(raw,16*w[k]))
  if(w[k+2])va.lerp(vb.fromArray(q,j).applyMatrix4(m.fromArray(raw,16*w[k+1])),w[k+2])
  const r=Math.hypot(va.x*1.078,va.z)*1.066
  extent[0]=Math.max(extent[0],va.y*1.066)
  const i=va.y<.214?1:2
  extent[i]=Math.max(extent[i],r)
 }
}
function avatar(style){
 const extent=[0,0,0],models=[]
 for(const far of [false,true]){
  const mesh=visitorBody(style,far)
  models.push(mesh)
  const count=mesh.index.count/3
  assert(count<(far?1300:4600))
  const key=far?'farTriangles':'nearTriangles'
  stats[key]=Math.max(stats[key],count)
  const a=mesh.attributes
  for(const attr of Object.values(a)){
   assert(attr.array.every(Number.isFinite))
   assert.equal(attr.count,a.position.count)
  }
  for(let j=0;j<a.jointDye.array.length;j+=4){
   const [s,t,w,c]=a.jointDye.array.subarray(j,j+4)
   assert(s>=0&&s<boneCount&&t>=0&&t<boneCount&&w>=0&&w<=1&&c>=0&&c<12)
  }
  mesh.computeBoundingBox()
  assert(mesh.boundingBox.max.y>1.69&&mesh.boundingBox.max.y<1.85)
 }
 const p={style,age:0,seed:0,scale:1,phase:0,motion:0,stride:1.28,s:0,dir:1,
  side:0,look:0,power:0,pitch:0,greet:0,y:0,route:{length:0,width:0,points:[{s:0,x:0,y:0,z:0,dx:0,dz:1}]}}
 for(let j=0;j<600;j++){
  p.age=j/30;p.phase=(j%33)/33
  p.motion=style===2?0:Math.max(0,Math.sin(j/53))
  attention(p,1/30)
  const feet=bakePose(p,raw,0)
  gesture(raw,0,p)
  assert(raw.every(Number.isFinite))
  if(j%5===0)for(const mesh of models)sweep(mesh,extent)
  for(const foot of feet)assert(Math.abs(foot.y-foot.lift-.073)<1e-6)
  for(const k of [6,12]){
   const u=joint(va,k).distanceTo(joint(vb,k+1))
   const v=joint(va,k+1).distanceTo(joint(vb,k+2))
   const error=Math.max(Math.abs(.304-u),Math.abs(.261-v))
   assert(error<.000005,roles[style]+' detached arm')
   stats.maxArmError=Math.max(stats.maxArmError,error)
  }
  stats.frames++
 }
 stats.sweepMM[roles[style]]=extent.map(x=>Math.ceil(1000*x))
 assert(extent[0]<1.97&&Math.max(extent[1],extent[2])<.667,roles[style]+' exceeds the route envelope')
 for(const mesh of models)mesh.dispose()
 stats.avatars++
}
for(const k of [0,1,2,3,5,6])avatar(k)
// The extension callback is optional. Base styling retains its luggage bone.
for(const lod of [false,true]){
 const g=body(4,lod)
 assert(g.attributes.jointDye.array.some((q,j)=>j%4===0&&q===15))
 g.dispose()
}
function run(key,name,small){
 const {nodes,indices,stops}=visits[key],scene=new T.Scene(),camera=new T.PerspectiveCamera(67,small?.492:1.72,.05,210)
 // Use different origin and elevation in each edition, never absolute city
 // coordinates. Profile fitting is tested against both GLBs in the baker.
 const o=new T.Vector3(small?13:25097,small?-4.12:12,small?9:-18060)
 const g={visible:true,children:Array.from({length:nodes},(_,j)=>({position:o,geometry:{index:{count:j?0:indices}}}))}
 const site={groups:new Map([[name,g]]),key:name}
 const host={places:site,scene,camera,foot:{active:false,pending:false},streets:{walkers:{people:[]}},wake(){},photoReady:false}
 const k=stops.findIndex(t=>t[0]===2)
 const [,x,z,y]=stops[Math.max(0,k)]
 const target=o.clone().add(new T.Vector3(x*.001,y*.001+.87,z*.001))
 camera.position.copy(target).add(new T.Vector3(2.6,.8,7))
 camera.lookAt(target);camera.updateMatrixWorld()
 globalThis.innerWidth=small?390:1280
 const v=createVisitors(host)
 const tick=()=>v.update(1/30)
 function off(){
  assert.equal(v.people.length,0)
  assert.equal(v.moving,false)
  assert.equal(v.stats.triangles,0)
 }
 tick();off()
 host.photoReady=true
 const limit=small?14:27
 assert.equal(v.limit,limit)
 let moved=0
 const cache=new Map()
 for(let i=0;i<840;i++){
  tick()
  assert(v.people.length<=limit)
  if(i<2)continue
  const r=v.render?.texture
  assert(r&&r.image.data.every(Number.isFinite))
  const m=small?'maxCompact':'maxPeople'
  stats[m]=Math.max(stats[m],v.people.length)
  stats.maxDraws=Math.max(stats.maxDraws,v.stats.draws)
  stats.maxTriangles=Math.max(stats.maxTriangles,v.stats.triangles)
  const opaque=v.people.filter(p=>p.alpha>.92)
  for(let j=0;j<opaque.length;j++){
   const p=opaque[j]
   const last=cache.get(p)
   if(last?.frame===i-1){
    const speed=30*Math.hypot(p.x-last.x,p.z-last.z)
    stats.maxVelocity=Math.max(stats.maxVelocity,speed)
    if(p.dir!==last.dir)stats.turns++
    if(p.linger>0&&!last.linger)stats.pauses++
    if(!p.stationary)moved+=speed/30
    if(Math.abs(p.power-last.power)>.018)stats.activities++
   }
   cache.set(p,{x:p.x,z:p.z,dir:p.dir,linger:p.linger,power:p.power,frame:i})
   for(let h=j+1;h<opaque.length;h++){
    const q=opaque[h],gap=Math.hypot(q.x-p.x,q.z-p.z,q.y-p.y)
    stats.minStandingDistance=Math.min(stats.minStandingDistance,gap)
   }
  }
  if(v.moving)stats.visibility++
 }
 assert(moved>10,'no walking visitors at '+name)
 assert(stats.maxDraws<=13)
 // Simulate an obstacle that streamed in after the project geometry was
 // baked. Keep navigation functional and hide the resulting occupants.
 host.streets.traffic={overlaps:()=>true}
 for(let i=0;i<21;i++)tick()
 assert(!v.moving&&v.stats.draws===0)
 host.streets.traffic=null
 for(let i=0;i<41;i++)tick()
 assert(v.moving)
 v.enabled=false;tick();off()
 assert.equal(v.models.size,0)
 v.enabled=true
 // A stale animation profile should never run on an unrelated mesh.
 g.children[0].geometry.index.count-=3
 for(let i=0;i<16;i++)tick()
 off()
 g.children[0].geometry.index.count+=3
 camera.position.copy(target).add(new T.Vector3(0,54,4))
 camera.lookAt(target);camera.updateMatrixWorld()
 for(let i=0;i<42;i++)tick()
 assert(v.moving,'missing low aerial '+name)
 camera.position.add(new T.Vector3(0,128,0))
 for(let i=0;i<36;i++)tick()
 off()
 site.groups.clear();site.key='';tick()
 assert.equal(v.models.size,0)
 v.dispose();assert.equal(scene.children.length,0)
 stats.simulations++
}
for(const k of Object.keys(visits)){
 run(k,k,false)
 run(k,k==='wuhou'?'stage':k,true)
}
console.log(stats)
assert(stats.minStandingDistance>.89&&stats.maxVelocity<1.61&&stats.turns>0&&stats.activities>0)
