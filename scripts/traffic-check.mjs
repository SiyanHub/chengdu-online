/** Real local street triangles, props and the shipped Rust WebAssembly core.
 * Run from the workspace root while the app server is running.
 * Set VIEWER to the app URL and optionally TRAFFIC_WASM to a private test build.
 * Set GRID=1 for the denser 432-site audit. No downloaded data is retained.
 */
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {buildNetwork,localRoads} from '../viewer/next/trafficRoads.mjs'
import {Garage} from '../viewer/next/driveFleet.mjs'
import {carLengthScale,carWidthScale} from '../viewer/next/car.mjs'

const app=new URL(process.env.VIEWER||'http://127.0.0.1:18763/')
assert(['localhost','127.0.0.1','[::1]'].includes(app.hostname),'Local viewer required')
async function get(path){
 const response=await fetch(new URL(path,app))
 if(!response.ok)throw Error(path+' HTTP '+response.status)
 return response.arrayBuffer()
}
const wasm=process.env.TRAFFIC_WASM?readFileSync(process.env.TRAFFIC_WASM):await get('engine.wasm')
const api=(await WebAssembly.instantiate(wasm,{})).instance.exports
assert.equal(typeof api.cd_traffic_tick,'function','Build and install the Rust WebAssembly module first')
const root={streets:{tiles:{places:{groups:new Map(),active:new Set()}},loaded:new Map(),garage:new Garage()}}

// Read only the four uncompressed GLB attributes needed for this CPU audit.
// The actual browser test exercises the normal GLB reader and visible masks.
async function tile(key){
 const path='/city/v2/streets/'+key
 const [buf,props]=await Promise.all([get(path+'.glb'),get(path+'.bin')])
 const len=new DataView(buf).getUint32(12,true)
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,len)))
 function field(id,width){
  const a=doc.accessors[id],b=doc.bufferViews[a.bufferView]
  const Type=({5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
  const data=new Type(buf,28+len+(b.byteOffset||0)+(a.byteOffset||0),a.count*width)
  return new T.BufferAttribute(data,width)
 }
 const node=doc.nodes[0],p=doc.meshes[node.mesh].primitives[0],g=new T.BufferGeometry()
 g.setAttribute('position',field(p.attributes.POSITION,3))
 g.setAttribute('uv',field(p.attributes.TEXCOORD_0,2))
 g.setAttribute('lane',field(p.attributes._LANE,4))
 g.setIndex(field(p.indices,1))
 const group=new T.Group(),mesh=new T.Mesh(g)
 mesh.position.fromArray(node.translation)
 group.add(mesh)
 group.userData.props=new Float32Array(props)
 root.streets.loaded.set(key,group)
}

function overlap(a,b){
 const x=a.x-b.x,z=a.z-b.z
 if(Math.abs(a.y-b.y)>1.76||Math.abs(x)>10||Math.abs(z)>10)return false
 const p=Math.abs(a.u*b.u+a.v*b.v),q=Math.abs(a.u*b.v-a.v*b.u)
 return Math.abs(x*a.u+z*a.v)<a.a+b.a*p+b.b*q+.03&&Math.abs(z*a.u-x*a.v)<a.b+b.a*q+b.b*p+.03&&
  Math.abs(x*b.u+z*b.v)<b.a+a.a*p+a.b*q+.03&&Math.abs(z*b.u-x*b.v)<b.b+a.a*q+a.b*p+.03
}
function staticBodies(x,z,hidden){
 const props=[]
 for(const [key,group] of root.streets.loaded){
  const m=group.children[0],b=group.userData.props
  if(key==='0_-1')assert(!hidden.get(b)?.has(52440),'Yulin task car must stay interactive')
  for(let i=0;i<b.length;i+=8){
   const k=b[i+4]
   if(k<1||k>3||hidden.get(b)?.has(i))continue
   const X=m.position.x+b[i],Z=m.position.z+b[i+2]
   if(Math.hypot(X-x,Z-z)>189)continue
   const a=carLengthScale(b[i+5]),d=carWidthScale(a)
   props.push({x:X,y:b[i+1],z:Z,u:Math.cos(b[i+3]),v:Math.sin(b[i+3]),key:key+':'+i,
     a:(k===1?2.255:k===2?5.514:3.787)*a,b:(k===1?.933:k===2?1.22:1.16)*d})
  }
 }
 return props
}
const total={sites:0,active:0,observations:0,metres:0,stopped:0,signals:0}
function audit(x,z,seconds,limit=14){
 total.sites++
 const fs=15,near=p=>Math.hypot(p[0]-x,p[2]-z)
 const roads=localRoads(root.streets,x,0,z,237).sort((a,b)=>near(a.a)-near(b.a))
 if(!roads.length)return
 const y=roads[0].a[1]
 const user={x,y,z,u:1,v:0,a:.228,b:.228}
 api.cd_traffic_clear()
 const net=buildNetwork(api,root,user,limit)
 const parked=staticBodies(x,z,net.hidden)
 const prev=new Map()
 let cars=0,signals=0
 for(let frame=0;frame<seconds*fs;frame++){
  const state=api.cd_traffic_tick(1/fs,x,y,z,1,0,.228,.228,0,0,x,z,1,0,.55)
  const count=state&255,phase0=(state>>8)&3,phase1=(state>>10)&3
  assert(count<=limit&&!(phase0&&phase1))
  const buffer=new Float64Array(api.memory.buffer,api.cd_traffic_result(),16*count)
  const others=[]
  for(let k=0;k<buffer.length;k+=16){
   const px=buffer[k],py=buffer[k+1],pz=buffer[k+2],u=buffer[k+3],v=buffer[k+4],s=buffer[k+7]
   const speed=buffer[k+8],id=buffer[k+10],cause=buffer[k+11],distance=buffer[k+12]
   assert(Math.abs(u*u+v*v-1)<1e-6&&speed>=0&&speed<17&&distance>=0)
   const a=carLengthScale(s),b=carWidthScale(a)
   const car={x:px,y:py,z:pz,u,v,a:2.27*a,b:.965*b,id}
   for(const obj of others)if(overlap(car,obj))assert.fail('Two cars overlap '+JSON.stringify({x,z,frame,car,obj}))
   for(const obj of parked)if(overlap(car,obj))assert.fail('Stationary collision '+JSON.stringify({x,z,frame,car,obj}))
   if(overlap(car,user))assert.fail('Player collision '+JSON.stringify({x,z,frame,car,user}))
   others.push(car)
   const step=distance-(prev.get(id)??0)
   assert(step>=0&&step<17/fs)
   total.metres+=step
   prev.set(id,distance)
   cars++
   if(speed<.12)total.stopped++
   if(cause===2)signals++
  }
 }
 if(cars)total.active++
 total.observations+=cars
 total.signals+=signals
 return {routes:net.count,hidden:net.size,cars,signals}
}

for(const key of ['0_0','0_-1','2_-1'])await tile(key)
if(process.env.GRID){
 for(const [bx,bz] of [[0,0],[0,4096],[8192,4096]]){
  for(let x=bx-1680;x<=bx+1680;x+=299)for(let z=bz-1765;z<=bz+1765;z+=311)audit(x,z,22)
 }
 assert.equal(total.sites,432)
}else{
 const centre=audit(466,-141,75)
 assert(centre.routes>=3&&centre.signals>0)
 assert(audit(492,-184,48,7).cars>0)
 assert(audit(7210,3200,36).cars>0)
 audit(-590,3095,35)
 audit(-701,3095,35)
 audit(477,-130,45)
}
total.metres=Math.round(total.metres)
assert(total.metres>1400&&total.stopped>0&&total.signals>0)
console.log('Local traffic audit passed',total)
