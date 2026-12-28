/** Compare a repeatable set of through movements on the local roads.
 * Use TRAFFIC_WASM to select a privately compiled build. No file output.
 */
import {strict as assert} from 'node:assert'
import {api,root,tile,overlap,staticBodies,buildNetwork,localRoads,carLengthScale,carWidthScale} from './traffic-local.mjs'
const {hypot,abs,min,max,round}=Math
for(const key of ['0_0','0_-1','2_-1'])await tile(key)

const sites=[
 [498,-121,476,-149],
 [28,1106,5,1073],
 [295,546,269,522],
 [6595,3490,6567,3479],
 [498,-121,476,-149,7],
 [-348,3092,-372,3075],
]
const totals={ticks:0,elapsed:0,cars:0,through:0,stopped:0,held:0,late:0,maxHold:0,arrivals:0,turns:0}
const seconds=125
for(const [cx,cz,x,z,limit=14] of sites){
 const r=localRoads(root.streets,x,0,z,237)
 const ground=r.sort((a,b)=>hypot(a.a[0]-cx,a.a[2]-cz)-hypot(b.a[0]-cx,b.a[2]-cz))[0]?.a[1]??0
 const user={x,y:ground,z,u:1,v:0,a:.228,b:.228}
 api.cd_traffic_clear()
 const net=buildNetwork(api,root,user,limit),parked=staticBodies(x,z,net.hidden)
 const fps=12,prev=new Map(),through=[0,0,0,0],late=[0,0,0,0]
 let arrivals=0,blocked=0,maxHold=0,stopped=0,turns=0
 const fx=(cx-x)/hypot(cx-x,cz-z),fz=(cz-z)/hypot(cx-x,cz-z)
 for(let frame=0;frame<seconds*fps;frame++){
  const begin=performance.now()
  const state=api.cd_traffic_tick(1/fps,x,ground,z,1,0,.228,.228,0,0,x,z,fx,fz,.66)
  totals.elapsed+=performance.now()-begin;totals.ticks++
  const n=state&255
  const data=new Float64Array(api.memory.buffer,api.cd_traffic_result(),16*n)
  assert(n<=limit)
  const others=[]
  for(let i=0;i<data.length;i+=16){
   const [px,y,pz,u,v,,,seed,speed,accel,id,reason,travel,lane,s,room]=data.subarray(i,i+16)
   const factor=carLengthScale(seed),car={x:px,y,z:pz,u,v,a:2.27*factor,b:.965*carWidthScale(factor),id}
   if(overlap(car,user))assert.fail('player overlap '+JSON.stringify({cx,cz,car,frame}))
   for(const o of [...others,...parked])if(overlap(car,o))assert.fail('traffic overlap '+JSON.stringify({cx,cz,car,o,frame}))
   others.push(car)
   const previous=prev.get(id),dist=hypot(px-cx,pz-cz)
   const hold=speed<.15?(previous?.hold??0)+1:0
   const moved=previous?hypot(px-previous.x,pz-previous.z):0
   assert(moved<1.6)
   assert(!previous||travel>=previous.travel)
   if(previous&&previous.lane!==lane)turns++
   const counted=previous?.counted??false
   const along=(px-cx)*u+(pz-cz)*v
   const across=abs((px-cx)*v-(pz-cz)*u)
   const front=previous?.front||along<-14&&across<28
   const complete=front&&along>15&&across<28
   if(complete&&!counted){
    const heading=abs(u)>abs(v)?(u>0?0:2):(v>0?1:3)
    through[heading]++
    if(frame>fps*65)late[heading]++
   }
   if(dist<42){
    if(!previous||previous.dist>=42)arrivals++
    if(hold)stopped++
    if(reason===1&&hold>fps*3)blocked++
    maxHold=max(maxHold,hold/fps)
   }
   prev.set(id,{x:px,z:pz,dist,travel,hold,front,counted:counted||complete,lane})
  }
 }
 totals.cars+=prev.size;totals.through+=through.reduce((a,b)=>a+b,0);totals.late+=late.reduce((a,b)=>a+b,0)
 totals.held+=blocked;totals.stopped+=stopped;totals.maxHold=max(totals.maxHold,maxHold)
 totals.arrivals+=arrivals;totals.turns+=turns
 console.log([cx,cz,limit].join('/'),JSON.stringify({segments:net.segments,routes:net.count,cars:prev.size,through,late,arrivals,blocked,stopped,turns,maxHold:+maxHold.toFixed(2)}))
}
console.log('Totals',JSON.stringify({...totals,elapsed:round(totals.elapsed),maxHold:+totals.maxHold.toFixed(2)}))
if(api.cd_traffic_bend){
 assert(totals.through>=145&&totals.late>=69,'Large drop in intersection flow')
 assert(totals.maxHold<33&&totals.held===0,'A lane ended inside the junction or traffic stalled')
 assert(totals.turns>=3,'No regular hand-off at the T-junction')
}
