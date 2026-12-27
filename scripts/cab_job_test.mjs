/** Actual local WebGL, keyboard controls, Rust navigation and collisions.
 * MISS=1 tests recovery, TOUCH=1 SIZES=1 checks the touch HUD, SWITCH=1 redirects.
 * SHOTS=1 retains a small set of representative captures. SHOTS=all saves each stop.
 * RELOAD=1 additionally checks the scores after reloading the page.
 */
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'
import {setup,openBrowser} from './shots.mjs'
import {orders} from '../viewer/next/cabJobStops.mjs'

const shots=process.env.SHOTS,mobile=process.env.TOUCH==='1'
const captures=new Set(mobile?['start','journal','summary']:['leg-0','rating','rerouted'])
const challenge=process.env.MISS==='1'
const url=new URL(process.env.VIEWER||'http://127.0.0.1:18763/candidate.html')
assert.ok(['127.0.0.1','localhost','[::1]'].includes(url.hostname))
for(const [key,value]of Object.entries({qa:1,aa:1,walkers:process.env.WALKERS||0,traffic:1,play:'cab'}))url.searchParams.set(key,value)
if(shots)mkdirSync('checks/cab',{recursive:true})

// The driving test follows each road segment as a human would. It sends
// throttle, brake and steering commands and never modifies a car transform.
async function driveLeg({speed=8.2,stopAt=Infinity,straight=false}={}){
 const {navigator:N,drive:d,cab}=cityQA.play,c=d.car,{keys,streets,aim,camera}=d.host
 const q=N.route,end=q.at(-1),dt=.025
 const goal=stopAt>0?Math.min(stopAt,end.s):Math.max(0,end.s+stopAt)
 let progress=N.progress,nextFrame=d.trip+35,nextCheck=d.trip+15,maxOff=0,ticks=0
 const samples=[]
 for(;ticks<21000;ticks++){
  let best=Infinity,k=progress
  for(let i=0;i<q.length-1;i++){
   const a=q[i],b=q[i+1],l=b.s-a.s
   if(a.s>progress+10)break
   if(b.s<progress-5||l<.05)continue
   const u=(b.x-a.x)/l,v=(a.n-b.n)/l
   const t=Math.max(0,Math.min(l,(c.x-a.x)*u+(c.z+a.n)*v))
   const gap=Math.hypot(c.x-a.x-t*u,c.z+a.n-t*v)
   if(gap<best){best=gap;k=a.s+t}
  }
  progress=k;maxOff=Math.max(maxOff,best)
  const s=Math.min(goal,progress+3.1+c.speed*.24)
  let i=0
  while(i<q.length-2&&q[i+1].s<s)i++
  const a=q[i],b=q[i+1],t=Math.max(0,Math.min(1,(s-a.s)/(b.s-a.s)))
  const x=a.x+t*(b.x-a.x)-c.x+c.u*1.35,z=-a.n+t*(a.n-b.n)-c.z+c.v*1.35
  const turn=straight?0:Math.atan(2.785*c.lengthScale*2*(c.u*z-c.v*x)/Math.max(.1,x*x+z*z))
  const corner=N.path.turns.some(t=>t.s>progress-7&&t.s<progress+19)
  const left=goal-progress
  const target=straight?speed:Math.min(corner?2.9:Math.abs(turn)>.115?4.2:speed,Math.max(1.3,Math.sqrt(Math.max(0,left)*5)))
  keys.clear()
  if(left<.24+c.speed*c.speed/24.2){
   keys.add('Space')
   if(!c.speed)break
  }else if(c.speed<target)keys.add('KeyW')
  else if(c.speed>target+.64)keys.add('KeyS')
  if(Math.abs(turn)>.009&&(Math.sign(turn)!==Math.sign(c.rack)||Math.abs(turn)>Math.abs(c.rack)))keys.add(turn>0?'KeyD':'KeyA')
  d.tick(dt);N.tick(dt)
  cab.tick(dt)
  if(d.lock||N.pending||N.route!==q)break
  if(d.trip>=nextFrame){
   keys.clear()
   await new Promise(done=>requestAnimationFrame(()=>done()))
   if(d.lock||N.pending||N.route!==q)break
   nextFrame+=35
  }
  if(d.trip>=nextCheck){
   streets.refreshCars(aim,camera)
   d.world.refresh(c.x,c.z,c.y,true)
   samples.push([Math.round(c.x),Math.round(-c.z),Math.round(progress)])
   nextCheck+=15
  }
 }
 keys.clear()
 if(straight){
  keys.add('Space')
  for(let i=0;i<90&&c.speed;i++){d.tick(dt);N.tick(dt);cab.tick(dt)}
  keys.clear()
 }
 const gap=Math.hypot(end.x-c.x,end.n+c.z)
 return {ticks,status:N.state?.status,trip:d.trip,progress,target:goal,blocked:d.lock,speed:d.speed,maxOff,
  car:[c.x,-c.z,c.y,c.u,-c.v],gap,tail:samples.slice(-3),last:q.slice(-2).map(p=>[p.x,p.n])}
}

const browser=await openBrowser()
try{
 const p=mobile?await setup(browser,390,844,{isMobile:true,hasTouch:true}):await setup(browser,1200,758)
 p.setDefaultTimeout(140000)
 const snap=async name=>{
  if(shots!=='all'&&(shots!=='1'||!captures.has(name)))return
  await p.waitForTimeout(370)
  await p.screenshot({path:'checks/cab/'+(mobile?'mobile-':'')+name+'.jpg',quality:87})
 }
 const tap=selector=>mobile?p.locator(selector).tap():p.locator(selector).click()
 const use=()=>mobile?p.locator('#useNearby').tap():p.keyboard.press('f')
 const log=(...args)=>console.log(...args.map(v=>typeof v==='string'?v:JSON.stringify(v,(k,q)=>typeof q==='number'?+q.toFixed(3):q)))
 const touchSizes=mobile&&process.env.SIZES==='1'
 async function checkSizes(stage){
  const errors=[]
  for(const [width,height]of [[320,640],[360,780],[844,390],[390,844]]){
   await p.setViewportSize({width,height})
   await p.waitForTimeout(310)
   const hidden=await p.evaluate(()=>{
    const need='#driveMode button:not([hidden]), #useNearby, #endQuest, #retryQuest, #streetPlan, #advanceQuest'
    const wrong=[]
    for(const button of document.querySelectorAll(need)){
     const r=button.getBoundingClientRect()
     if(!r.width||!r.height)continue
     for(const [u,v]of [[.5,.5],[.28,.25],[.73,.75]]){
      const node=document.elementFromPoint(r.x+u*r.width,r.y+v*r.height)
      if(!button.contains(node)){
       wrong.push([button.id||button.dataset.pedal||button.className,node?.id||node?.className||null])
       break
      }
     }
    }
    return wrong
   })
   log(stage,width,hidden)
   if(hidden.length)errors.push([width,hidden])
   await snap('layout-'+stage+'-'+width)
  }
  assert.deepEqual(errors,[])
 }
 await p.goto(url.href,{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play?.host?.photoReady)
 await p.waitForTimeout(495)
 await use()
 await p.waitForFunction(()=>cityQA.play.drive.active)
 const stops=orders.flatMap(o=>[o.pick,o.drop])
 for(const [i,stop]of stops.entries()){
  await p.waitForFunction(()=>cityQA.play.navigator.state?.status==='driving')
  await p.waitForFunction(()=>cityQA.play.cab?.active)
  if(!i&&touchSizes){
   await checkSizes('driving')
   await p.locator('#driveLamp').tap()
   assert.equal(await p.evaluate(()=>cityQA.play.drive.on),true)
   await p.locator('#driveLamp').tap()
  }
  if(!i&&process.env.SWITCH==='1'){
   await p.keyboard.press('n')
   await p.waitForFunction(()=>cityQA.play.navigation.openNow)
   await p.evaluate(async target=>{
    const {navigation:g}=cityQA.play
    g.choose(target)
    await g.start()
   },{x:-561.2,n:-3013,title:'玉林北街'})
   await p.waitForFunction(()=>!cityQA.play.navigation.openNow)
   const result=await p.evaluate(()=>{
    const {cab,navigator,trip,drive}=cityQA.play
    return [cab.active,!!trip.active,navigator.target?.title,navigator.state?.status,drive.active,
     document.body.classList.contains('cabJob'),cityQA.scene.children.some(a=>a.name==='出租车 · 运营灯')]
   })
   assert.deepEqual(result,[false,false,'玉林北街','driving',true,false,false])
   log('manual navigation preserves the new route',result)
   break
  }
  if(i===0)await snap('start')
  if(challenge&&!i){
   const early=await p.evaluate(driveLeg,{speed:2.53,stopAt:-4.8})
   log('early stop',early)
   assert.ok(early.gap>4.5&&early.gap<5.5&&!early.speed)
   await use()
   assert.equal(await p.evaluate(()=>cityQA.play.cab.motion),null)
   await snap('approach')
  }
  if(challenge&&i===1){
   const seat=await p.evaluate(()=>cityQA.play.cab.seat)
   await p.keyboard.press('n')
   await p.waitForFunction(()=>cityQA.play.navigation.openNow)
   await p.keyboard.press('Escape')
   await p.waitForFunction(()=>!cityQA.play.navigation.openNow)
   assert.equal(await p.evaluate(()=>cityQA.play.cab.owned),true)
   await p.locator('#driveTurn [data-end]').click()
   await p.waitForFunction(()=>cityQA.play.cab.probe()?.label==='继续导航')
   await use()
   await p.waitForFunction(()=>cityQA.play.navigator.state?.status==='driving')
   await use()
   await p.waitForFunction(()=>!cityQA.play.drive.active)
   await p.keyboard.press('v')
   await p.waitForFunction(()=>cityQA.play.drive.probe()?.label==='上车',null,{timeout:10000})
   await use()
   await p.waitForFunction(()=>cityQA.play.drive.active&&cityQA.play.navigator.state?.status==='driving',null,{timeout:10000})
   assert.equal(await p.evaluate(()=>cityQA.play.drive.car.key),seat)
   log('map close, pause, resume, exit, V and return passed')
  }
  if(challenge&&i===3){
   const fault=await p.evaluate(driveLeg,{straight:true,speed:6.1})
   log('deliberate miss',fault)
   assert.equal(fault.status,'rerouting')
   await p.waitForFunction(()=>cityQA.play.navigator.state?.status==='driving',null,{timeout:13000})
   await snap('rerouted')
  }
  const plan=await p.evaluate(()=>{const n=cityQA.play.navigator;return [n.path.total,n.state.offset,n.path.turns.map(t=>t.turn)]})
  const r=await p.evaluate(driveLeg,{})
  log(i,stop.name,plan,r)
  if(r.blocked)log('obstacles',await p.evaluate(()=>{
   const {car:c,world:w}=cityQA.play.drive
   const near=[...new Set([...w.objects.cells.values()].flat())].filter(o=>Math.hypot(o.x-c.x,o.z-c.z)<8)
   return near.filter(o=>o.r>1.7&&o.b>.68).slice(0,5).map(o=>[o.x,o.z,o.r,o.key,o.a,o.b])
  }))
  await snap('leg-'+i)
  assert.ok(!r.blocked&&r.gap<.6&&!r.speed,stop.name)
  {
   const live=await p.evaluate(()=>{
    const {cab}=cityQA.play
    return [cab.phase,cab.index,cab.view.patch,cab.inside,cab.probe()?.label]
   })
   log('stop',live)
   assert.ok(live[2]&&live[3])
   await use()
   await p.waitForFunction(()=>!cityQA.play.cab.motion,null,{timeout:18000})
   if(i%2===1&&i<stops.length-1){
    await p.waitForFunction(()=>cityQA.play.cab.phase==='review')
    if(i===1)await snap('rating')
    await use()
   }
  }
 }
 if(process.env.SWITCH!=='1'){
  const end=await p.evaluate(()=>{
   const {cab,trip,navigator,events}=cityQA.play
   return {scores:cab.scores,stamp:trip.stamps.cab,finished:trip.finished,active:cab.active,
    nav:navigator.active,phases:events.filter(e=>e.type==='cab').map(e=>e.phase)}
  })
  log('shift',end)
  assert.equal(end.scores.length,orders.length)
  assert.equal(end.stamp.count,1)
  assert.equal(end.stamp.orders,orders.length)
  assert.equal(end.stamp.score,Math.round(end.scores.reduce((a,b)=>a+b,0)/orders.length))
  assert.deepEqual(end.phases,[...orders.flatMap(()=>['pickup','drop']),'complete'])
  assert.ok(end.finished&&!end.active&&!end.nav)
  if(touchSizes)await checkSizes('earned')
  await snap('summary')
  await tap('#advanceQuest')
  await p.waitForFunction(()=>cityQA.play.trip.openNow)
  const entry='[data-journey="cab"]',best=await p.locator(entry).textContent()
  assert.ok(best.includes('最佳 '+end.stamp.score+' 分'),best)
  await snap('journal')
  await tap(entry)
  await p.waitForFunction(()=>cityQA.play.cab.active&&cityQA.foot.active&&!cityQA.foot.pending)
  await p.waitForFunction(()=>cityQA.play.drive.probe()?.label==='上车')
  await use()
  await p.waitForFunction(()=>cityQA.play.drive.active&&cityQA.play.navigator.state?.status==='driving')
  const restart=await p.evaluate(()=>{
   const {trip,cab,navigator,drive}=cityQA.play
   return {index:cab.index,phase:cab.phase,marks:trip.stamps.cab,scoreCount:cab.scores.length,route:navigator.state.total,
    car:drive.car.key,signs:cityQA.scene.children.filter(o=>o.name==='出租车 · 运营灯').length}
  })
  log('journal and restart',restart)
  assert.ok(!restart.index&&restart.phase==='pick'&&restart.scoreCount===0&&restart.signs===1)
  assert.deepEqual(restart.marks,end.stamp)
  assert.ok(restart.route>54&&restart.route<58)
  await tap('#endQuest')
  await p.waitForFunction(()=>!cityQA.play.trip.active&&!cityQA.play.navigator.state)
  assert.equal(await p.evaluate(()=>cityQA.scene.children.filter(o=>o.name.startsWith('出租车 ·')).length),0)
  if(process.env.RELOAD==='1'){
   await p.reload({waitUntil:'domcontentloaded'})
   await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play?.host?.photoReady)
   const stamp=await p.evaluate(()=>cityQA.play.trip.stamps.cab)
   assert.deepEqual(stamp,end.stamp)
   log('after reload',stamp)
  }
 }
 assert.deepEqual(p.errors,[])
 if(process.env.SWITCH!=='1')console.log('All curbs passed')
}finally{await browser.close()}
