/** Real local street triangles, props and the shipped Rust WebAssembly core.
 * Run from the workspace root while the app server is running.
 * Set VIEWER to the app URL and optionally TRAFFIC_WASM to a private test build.
 * Set GRID=1 for the denser 432-site audit. No downloaded data is retained.
 */
import {strict as assert} from 'node:assert'
import {api,root,tile,overlap,staticBodies,buildNetwork,localRoads,carLengthScale,carWidthScale} from './traffic-local.mjs'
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
