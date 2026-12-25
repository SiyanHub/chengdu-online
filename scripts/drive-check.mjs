/** CPU tests for the actual driving queries. Run from the project root.
 * The carried WASM is tested when present. No browser, server or map needed. */
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
import * as T from 'three'
import {DriveWorld} from '../viewer/next/driveWorld.mjs'
import {roadCar,Garage} from '../viewer/next/driveFleet.mjs'
import {driveStep} from '../viewer/next/driveMotion.mjs'
import {WalkGrid} from '../viewer/next/walknet.mjs'
import {Obstacles} from '../viewer/next/solids.mjs'

const ground=(x,y,z,w,d,r=0)=>new T.Mesh(new T.PlaneGeometry(w,d).rotateX(-Math.PI/2).rotateZ(r).translate(x,y,z))
const box=(x,y,z,w,h,d,r=0)=>new T.Mesh(new T.BoxGeometry(w,h,d).rotateY(r).translate(x,y,z))
const empty={arch:{forms:{}},streets:{lamps:{},fleet:{vehicles:new Map()}},canopy:{geo:null,near:[]}}
function world(meshes,y=0,water=false,host=empty){
 const w=new DriveWorld({foot:{mask:{water:()=>water}}})
 w.grid=new WalkGrid(meshes,0,y,0,20,15,12)
 w.tested=new Uint32Array(w.grid.count)
 w.objects=new Obstacles(host,0,0,23)
 return w
}
const car=(x=0,y=0,z=0,t=0)=>roadCar('fixture',x,y,z,t,.74231)
const floor=[ground(0,0,0,40,40),1],deck=[ground(0,5,0,22,6),5]
const bridge=world([floor,deck])
assert(bridge.settle(car(0,0,0)))
assert(bridge.settle(car(0,5,0)))
assert(!bridge.settle(car(0,5,2.4)),'a missing wheel must stop the car before a bridge edge')
const river=world([floor,deck],5,true)
assert(!river.settle(car()),'cannot use submerged terrain')
assert(river.settle(car(0,5)),'a deck must remain drivable over water')
assert(!river.settle(car(0,5,4.8)))
const grade=world([[ground(0,0,0,40,40,.155),5]])
const uphill=car()
assert(grade.settle(uphill,true))
assert(Math.abs(uphill.pitch-Math.tan(.155))<.00001)
for(let i=0;i<105;i++){
 uphill.x+=.1
 assert(grade.settle(uphill))
 assert(Math.abs(uphill.y-Math.tan(.155)*uphill.x)<.0001)
}
assert(!world([[ground(0,0,0,40,40,.392),5]]).settle(car(),true),'reject cliffs')
const wall=world([floor,[box(2.2,1,0,.02,2,15),3]])
assert(!wall.settle(car(.45)))
assert(wall.settle(car(-.45)))
assert(!wall.viewClear(2.2,1,0))
assert(wall.viewClear(2.2,2.35,0))
assert(!world([floor,[box(0,1,.4,.012,2,1.2,.729),3]]).settle(car()),'oblique wall wholly in body')
assert(!world([floor,[box(1.2,1.4,0,2,.03,4),2]]).settle(car()),'roof clearance')
assert(world([floor,[box(1.2,2.2,0,2,.03,4),2]]).settle(car()))
const narrow=world([floor,[box(0,1,-1.31,12,2,.04),3],[box(0,1,1.31,12,2,.04),3]])
assert(narrow.settle(car()))
assert(!narrow.door(car()))
assert(bridge.door(car(0,5)))
const m=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),1)
m.setMatrixAt(0,new T.Matrix4().makeRotationY(Math.PI*.5).setPosition(4,0,0))
const traffic=world([floor],0,false,{...empty,streets:{lamps:{},fleet:{vehicles:new Map([[1,m]])}}})
assert(traffic.settle(car()))
assert(!traffic.settle(car(1.2)))
const parking=new Garage()
parking.begin(0,0);parking.observe('p',1,0,0,0,.143)
const first=parking.take('p')
assert(parking.hidden('p'));assert(!parking.take('p'))
first.x=27
parking.park(first)
parking.begin(300,0)
assert(parking.hidden('p'))
assert.equal(parking.moved.get('p').x,27)
parking.begin(25,0);parking.observe('p',27,0,0,0,.143)
const second=parking.take('p')
assert.equal(second.x,27)
assert.equal(first.color,second.color)
assert(!parking.moved.has('p'))
for(const [flags,heading,direction] of [[2,90,1],[2,270,-1],[18,90,1],[82,90,-1]]){
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute([-9,0,-3.5,-9,0,3.5,9,0,-3.5,9,0,3.5],3))
 g.setAttribute('uv',new T.Float32BufferAttribute([0,-3.5,0,3.5,18,-3.5,18,3.5],2))
 g.setAttribute('lane',new T.Uint8BufferAttribute(Array(4).fill([5,flags,28,255]).flat(),4))
 g.setIndex([1,3,2,0,1,2])
 const street=world([[new T.Mesh(g),5]])
 street.refresh=()=>{}
 const delivered=street.delivery({eye:{x:0,z:0},floor:0,yaw:Math.PI*heading/180},.74231)
 assert(delivered&&delivered.ground===5)
 assert(Math.abs(delivered.u-direction)<.0001)
 assert(delivered.z*direction>1.4&&delivered.z*direction<1.85)
}
console.log('Driving geometry OK: bridge layers, water, slopes, thin walls, roof, doors, traffic, handover and right-hand delivery')
const wasm='viewer/next/engine.wasm'
if(fs.existsSync(wasm)){
 const {instance:{exports:engine}}=await WebAssembly.instantiate(fs.readFileSync(wasm),{})
 assert.equal(typeof engine.cd_drive,'function')
 const c=Object.assign(car(),{speed:0,rack:0,hold:0,road:true})
 for(let i=0;i<6500;i++){
  const control=[1/(90+i%54),c,i%770<510?1:-1,Math.sin(i*.013),i%1611>1570]
  c.pitch=Math.sin(i*.009)*.12;c.road=i%700<560
  const wasmStep=driveStep(engine,...control),js=driveStep(undefined,...control)
  for(let k=0;k<8;k++)assert(Math.abs(wasmStep[k]-js[k])<1e-10,'WASM/JS mismatch at '+i+' component '+k)
  c.speed=wasmStep[0];c.rack=wasmStep[1];c.hold=wasmStep[2]
 }
 console.log('6500 mixed Rust/WASM and compatibility steps agree to 1e-10')
}
