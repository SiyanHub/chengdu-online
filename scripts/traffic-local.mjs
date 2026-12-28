// Shared loopback-only road and Wasm fixtures for the street traffic audits.
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {localRoads,buildNetwork} from '../viewer/next/trafficRoads.mjs'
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

export {get,wasm,api,root,tile,overlap,staticBodies,buildNetwork,localRoads,carLengthScale,carWidthScale}
