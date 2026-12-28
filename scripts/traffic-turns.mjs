/** A real local T-junction, plus occlusion and merge regressions. The
 * renderer and this test use the same local road strips. An independent
 * walk grid checks the actual four tyre paths, throughout every hand-off.
 * Run with VIEWER and optionally TRAFFIC_WASM, like traffic-check.mjs.
 */
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {api,root,tile,overlap,staticBodies,buildNetwork,localRoads,carLengthScale,carWidthScale} from './traffic-local.mjs'
import {WalkGrid} from '../viewer/next/walknet.mjs'

assert(api.cd_traffic_bend&&api.cd_traffic_allow_bend,'Use a WASM build with merge support')
await tile('0_-1')
await tile('2_-1')
root.arch={forms:{}}
root.canopy={near:[]}
root.streets.lamps={}
const street=root.streets.loaded.get('0_-1').children[0]
const observer={x:-354,y:-4,z:3079,u:1,v:0,a:.228,b:.228}
let poses
const instrumented={...api,cd_traffic_bend(i){
 const ptr=api.cd_traffic_bend(i)
 if(ptr)poses=new Float64Array(api.memory.buffer,ptr,32*7).slice()
 return ptr
}}
function rebuild(meshes=[],engine=instrumented){
 api.cd_traffic_clear()
 return buildNetwork(engine,root,observer,14,{meshes})
}
const initial=rebuild()
assert.equal(initial.bends,1)
const {count,blocked}=initial
assert.equal(rebuild([],{...api,cd_traffic_bend:undefined}).bends,0)
const [px,y,pz]=poses.slice(11*7,11*7+3)
const box=new T.Mesh(new T.BoxGeometry(.13,1.42,.13),new T.MeshBasicMaterial())
box.position.set(px,y+.82,pz)
const corner=rebuild([[box,3]])
assert.equal(corner.bends,0)
assert.equal(corner.blocked,blocked,'The obstacle hits the inside of the bend only')
assert.equal(corner.count,count)
box.position.y+=5
assert.equal(rebuild([[box,3]]).bends,1,'An overpass must not block this road')
const pole=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),1)
pole.setMatrixAt(0,new T.Matrix4().makeScale(.14,1.45,.14).setPosition(px,y+.8,pz))
root.streets.lamps.object=pole
assert.equal(rebuild().bends,0)
delete root.streets.lamps.object
const moved=root.streets.garage.moved
moved.set('test',{x:px,y,z:pz,t:-.8,seed:.35})
assert.equal(rebuild().bends,0)
moved.clear()
assert.equal(rebuild().bends,1)
const g=street.geometry,I=g.index.array,P=g.attributes.position.array
const original=I.slice()
let masked=0
try{
 // Only remove secondary triangles, leaving the starting indices used to
 // reconstruct centreline segments intact. This is a surface failure only.
 const uv=g.attributes.uv.array
 for(let k=0;k<I.length;k+=3){
  const a=I[k],b=I[k+1],c=I[k+2]
  if(b===a+1&&uv[2*a+1]+uv[2*c-1]===0)continue
  const x=street.position.x+(P[a*3]+P[b*3]+P[c*3])/3
  const z=street.position.z+(P[a*3+2]+P[b*3+2]+P[c*3+2])/3
  if(Math.hypot(x-px,z-pz)>11)continue
  I[k+1]=I[k+2]=a
  masked++
 }
 g.index.needsUpdate=true
 const cut=rebuild()
 assert(masked>0&&cut.bends===0)
 assert.equal(cut.count,count)
 assert.equal(cut.segments,initial.segments)
}finally{
 I.set(original)
 g.index.needsUpdate=true
}
assert.equal(rebuild().bends,1)
console.log('Road mask, deck, parking and furniture tests passed',{count,masked})

function drive(key,x,z,cx,cz,limit,fps){
 const near=r=>Math.hypot(r.a[0]-cx,r.a[2]-cz)
 const roads=localRoads(root.streets,x,0,z,237).sort((a,b)=>near(a)-near(b))
 const y=roads[0].a[1],player={...observer,x,y,z}
 const mesh=root.streets.loaded.get(key).children[0]
 const ground=new WalkGrid([[mesh,5]],cx,y,cz,25,3,3)
 api.cd_traffic_clear()
 const net=buildNetwork(api,root,player,limit,{meshes:[]})
 assert.equal(net.bends,1,'No verified bend near '+[x,z])
 const parked=staticBodies(x,z,net.hidden)
 const fx=(cx-x)/Math.hypot(cx-x,cz-z),fz=(cz-z)/Math.hypot(cx-x,cz-z)
 const prev=new Map()
 let transfers=0,contacts=0,worst=0,maxStep=0,longest=0
 const seconds=96
 for(let frame=0;frame<fps*seconds;frame++){
  const n=api.cd_traffic_tick(1/fps,x,y,z,1,0,.228,.228,0,0,x,z,fx,fz,.66)&255
  const rows=new Float64Array(api.memory.buffer,api.cd_traffic_result(),n*16)
  const live=[]
  for(let i=0;i<rows.length;i+=16){
   const [a,h,b,u,v,pitch,roll,seed,speed,,id,,travel,lane]=rows.subarray(i,i+16)
   const scale=carLengthScale(seed),width=carWidthScale(scale)
   const car={x:a,y:h,z:b,u,v,a:2.27*scale,b:.965*width}
   for(const item of [...live,...parked,player])if(overlap(car,item)){
    assert.fail('Physical overlap '+JSON.stringify({cx,cz,frame,id,car,item}))
   }
   live.push(car)
   const near=Math.hypot(a-cx,b-cz)<18,old=prev.get(id)
   if(old){
    assert.equal(seed,old.seed)
    assert(travel>=old.travel)
    assert(Math.hypot(a-old.a,b-old.b)<16/fps)
    if(near){
     const step=Math.acos(Math.min(1,Math.max(-1,u*old.u+v*old.v)))
     maxStep=Math.max(maxStep,step*fps)
     assert(step*fps<1.36)
    }
    if(old.lane!==lane){
     transfers++
     assert(near&&Math.abs(speed-old.speed)<4/fps&&u*old.u+v*old.v>.997)
    }
   }
   const still=near&&speed<.15?(old?.still??0)+1:0
   longest=Math.max(longest,still/fps)
   prev.set(id,{a,b,u,v,speed,seed,lane,travel,still})
   if(near)for(const s of [-1.409*scale,1.376*scale])for(const k of [-.847*width,.847*width]){
    const expected=h+s*pitch+k*roll
    const bed=ground.floor(a+s*u-k*v,b+s*v+k*u,expected-.16,expected+.16)
    assert(bed,'No street below tyre '+JSON.stringify({id,frame,cx,cz,a,b,s,k,expected}))
    contacts++
    worst=Math.max(worst,Math.abs(bed.y-expected))
   }
  }
 }
 assert(transfers>=2)
 assert(longest<37,'A complete signal cycle elapsed without any progress')
 return {cx,cz,limit,fps,transfers,contacts,offsetMm:Math.round(worst*1000),
  yawRate:+maxStep.toFixed(3),wait:+longest.toFixed(2)}
}

const sites=[
 ['0_-1',-354,3079,-344,3094,14,12],
 ['0_-1',-354,3079,-344,3094,7,8],
 ['0_-1',340.49,5787.61,354,5771,14,15],
 ['0_-1',992.15,5924.35,1006,5908,14,24],
 ['2_-1',6229.99,2717.71,6249,2708,14,30],
 ['2_-1',9977.56,2703.06,9970,2683,14,10]
]
for(const site of sites)console.log('Checked turn',JSON.stringify(drive(...site)))
