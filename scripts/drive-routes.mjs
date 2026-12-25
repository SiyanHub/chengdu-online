/** Check the two turns from the orange SUV using the loaded scene.
 * The path sweep tests clearance. The second pass drives on the real
 * integrator with stepped keyboard inputs. It is not a frame rate test. */
import {setup,openBrowser} from './shots.mjs'
import {strict as assert} from 'node:assert'
const {VIEWER='http://127.0.0.1:18763/',TURN='left'}=process.env
const routes={
 left:{name:'玉林北街',side:-1,finish:[-561.2,-3013]},
 right:{name:'玉林五巷',side:1,finish:[-555.31,-3252.33]}
}
const browser=await openBrowser()
try{
 const p=await setup(browser,880,535)
 const deck=TURN==='bridge'
 const start=deck?[-4238.67,1466.526,179.57,-9,5.75,68]:[-588.754,-3097.705,38.37,-12,.1,68]
 await p.goto(VIEWER+'?qa=1&aa=1&walk='+start.join(','),{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending,null,{timeout:90000})
 const initial=await p.evaluate(()=>({coords:cityQA.foot.coords,offer:cityQA.play.drive.probe()}))
 console.log(initial)
 assert(initial.offer)
 await p.keyboard.press('f')
 await p.waitForFunction(()=>cityQA.play.drive.active,null,{timeout:8500})
 if(deck){
  const result=await p.evaluate(()=>{
   const d=cityQA.play.drive,c=d.car,{keys,ht,camera,aim,streets}=d.host
   const samples=[]
   let next=0
   for(let i=0;i<1000;i++){
    keys.clear()
    if(d.trip<63){
     if(d.speed<29)keys.add('KeyW')
    }else{
     keys.add('Space')
     if(!d.speed)break
    }
    d.tick(1/60)
    if(d.lock)break
    if(d.trip>=next){
     next+=8
     streets.refreshCars(aim,camera)
     d.world.refresh(c.x,c.z,c.y,true)
     samples.push([c.x,-c.z,c.y-ht(c.x,-c.z),c.pitch].map(v=>+v.toFixed(4)))
    }
   }
   keys.clear()
   d.use(d.probe())
   return {samples,metres:d.trip,parked:!d.active,last:cityQA.foot.coords,errors:cityQA.tiles.errors}
  })
  console.log(JSON.stringify(result))
  assert(result.metres>63)
  assert(result.parked)
  assert(result.samples.every(v=>v[2]>3.2))
  assert(result.last[4]>3.2)
  assert.deepEqual(result.errors,[])
 }else{
 const sweep=await p.evaluate(()=>{
  const d=cityQA.play.drive
  const result=[]
  for(const side of [-1,1])for(const radius of [5,6.3,7.5,9])for(const lane of [-1.5,-.75,0,.75,1.5]){
   const c={...d.car},w=d.world
   const forward=c.t,start=(-557.74+lane-c.x)/c.u-radius
   let dist=0
   while(dist<214){
    const a=Math.min(Math.PI*.5,Math.max(0,(dist-start)/radius))
    c.t=forward+side*a;c.u=Math.cos(c.t);c.v=Math.sin(c.t)
    if(a>=Math.PI/2){c.t=side<0?-1.6133:1.557;c.u=Math.cos(c.t);c.v=Math.sin(c.t)}
    c.x+=.21*c.u;c.z+=.21*c.v;dist+=.21
    w.refresh(c.x,c.z,c.y)
    if(!w.settle(c))break
   }
   result.push({side,radius,lane,end:[c.x,c.z].map(v=>+v.toFixed(2)),dist:+dist.toFixed(2)})
  }
  return result
 })
 for(const {side,name} of Object.values(routes)){
  const found=sweep.filter(v=>v.side===side&&v.lane===0)
  console.log(name,found.map(v=>[v.radius,v.dist]))
  assert(found.some(v=>v.dist>100))
 }
 const test=await p.evaluate(({name,finish,side})=>{
  const d=cityQA.play.drive,c=d.car,{keys,camera,aim,streets}=d.host
  const dt=1/60
  const target=side<0?-1.6133:1.557
  let turning=false,straight=false,blocked=false,next=18,top=0
  const samples=[]
  for(let i=0;i<3900;i++){
   keys.clear()
   if((-finish[1]-c.z)*side<.82){
    keys.add('Space')
    if(d.speed===0)break
   }else if(c.speed<3.66)keys.add('KeyW')
   if(c.x>=-562.32)turning=true
   if(turning){
    if(side*(target-c.t)<.065)straight=true
    if(!straight)keys.add(side<0?'KeyA':'KeyD')
    else{
     const z=c.z+side*8
     const x=-557.74+(side<0?.04254:.0147)*(z-3091.61)
     const delta=Math.atan2(z-c.z,x-c.x)-c.t
     if(Math.abs(delta)>.017)keys.add(delta<0?'KeyA':'KeyD')
    }
   }
   d.tick(dt)
   top=Math.max(top,d.speed)
   if(d.lock){blocked=true;break}
   if(d.trip>next){
    next+=18
    streets.refreshCars(aim,camera)
    d.world.refresh(c.x,c.z,c.y,true)
    samples.push([c.x,-c.z].map(v=>+v.toFixed(2)))
   }
  }
  keys.clear()
  return {name,blocked,samples,finish,car:[c.x,-c.z],metres:d.trip,speed:d.speed,top,errors:cityQA.tiles.errors}
 },routes[TURN])
 console.log(JSON.stringify(test))
 assert(!test.blocked)
 assert.equal(test.speed,0)
 assert(Math.hypot(...test.finish.map((p,i)=>p-test.car[i]))<2)
 assert.deepEqual(test.errors,[])
 }
 assert.deepEqual(p.errors,[])
}finally{await browser.close()}
