/** Full-city WebGL ride. Set DEV=1 for an in-memory local source build,
 * MOBILE=1 for touch emulation, REBOARD=1 to get off and on at every stop.
 * SHOTS=1 writes evidence images. SWITCH=1 also changes journals mid-ride. */
import {setup,openBrowser} from './shots.mjs'
import {driveSource} from './drive-source.mjs'
import {stops} from '../viewer/next/busTrack.mjs'
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'

const {VIEWER='http://127.0.0.1:18763/candidate.html',MOBILE,REBOARD,SHOTS}=process.env
assert(['localhost','127.0.0.1','[::1]'].includes(new URL(VIEWER).hostname),'Local city required')
const touch=MOBILE==='1',all=REBOARD==='1'
const [w,h]=touch?[390,844]:[1376,812]
const browser=await openBrowser()
let p
try{
 p=await setup(browser,w,h,touch?{isMobile:true,hasTouch:true}:{})
 const wait=(fn,t=20000,arg=null)=>p.waitForFunction(fn,arg,{timeout:t})
 const phase=(name,t)=>wait(n=>cityQA.play.bus.stage===n,t,name)
 const hit=selector=>touch?p.locator(selector).tap():p.locator(selector).click()
 const use=()=>touch?hit('#useNearby'):p.keyboard.press('KeyF')
 const change=()=>touch?hit('.busCamera'):p.keyboard.press('KeyC')
 const snap=async name=>{
  if(SHOTS!=='1')return
  mkdirSync('checks/bus',{recursive:true})
  await p.waitForTimeout(165)
  await p.screenshot({path:'checks/bus/'+(touch?'touch-':'')+name+'.jpg',quality:90,timeout:20000})
 }
 const home=async index=>{
  await wait(i=>{
   const {foot,play}=cityQA,{bus,traffic,walkers}=play
   return foot.active&&!foot.pending&&bus.stage==='idle'&&bus.boards.stop?.index===i&&
    play.probe()?.owner===bus&&!play.drive.active&&traffic.enabled&&walkers.enabled
  },20000,index)
  const state=await p.evaluate(()=>{
   const {play,foot}=cityQA,{bus}=play,s=bus.boards.stop
   const a=document.querySelector('#useNearby')
   return {
    name:s.name,distance:Math.hypot(s.x-foot.eye.x,s.z-foot.eye.z),
    parked:bus.host.streets.garage.nearby.size,
    empty:!bus.coach&&!bus.panel&&!document.querySelector('#busRide')&&
     !document.body.classList.contains('busRide')&&a.isConnected,
    clear:foot.cache.clear(foot.eye.x,foot.eye.z,foot.floor)
   }
  })
  assert(state.empty&&state.clear&&state.distance<6.85,JSON.stringify(state))
  console.log('street',state.name,Math.round(state.distance*100)/100,'m',state.parked,'cars')
 }
 const layout=async()=>{
  const bad=await p.evaluate(()=>[...document.querySelectorAll('#busRide button,.busPanel,.busActions')].filter(e=>{
   const {x,y,right,bottom,width,height}=e.getBoundingClientRect()
   return width&&height&&(x<0||right>innerWidth+.01||y<0||bottom>innerHeight+.01)
  }).map(e=>e.className))
  assert.deepEqual(bad,[])
 }
 const call=async()=>{
  await use()
  await phase('approach')
  await phase('ready',24000)
  await wait(()=>cityQA.play.bus.open===1&&cityQA.play.probe()?.label==='上车')
  await layout()
  assert(await p.evaluate(()=>!cityQA.play.traffic.enabled&&!cityQA.play.walkers.enabled&&cityQA.play.bus.speed===0))
 }
 const board=async()=>{
  await use()
  await phase('boarding')
  await phase('ride')
  await layout()
 }
 const look=async()=>{
  const pt=(x,y)=>({x:Math.round(w*x),y:Math.round(h*y)})
  const a=pt(.55,.55),b=pt(.34,.49)
  if(touch){
   const cdp=await p.context().newCDPSession(p)
   for(const [type,touchPoints]of [['touchStart',[a]],['touchMove',[b]],['touchEnd',[]]])
    await cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
   await cdp.detach()
  }else{
   await p.mouse.move(a.x,a.y)
   await p.mouse.down({button:'right'})
   await p.mouse.move(b.x,b.y,{steps:6})
   await p.mouse.up({button:'right'})
  }
  await wait(()=>Math.abs(cityQA.play.bus.pan)>.11)
 }
 await driveSource(p,VIEWER)
 await p.goto(VIEWER+'?qa=1&aa=1&play=bus&traffic=1&walkers=1',{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play.host.photoReady,104000)
 await home(0)

 // Check the loaded building, furniture and vehicle geometry in addition
 // to the offline deck and road audit. A follow camera owns this grid.
 await p.evaluate(()=>{
  const stats=window.busTest={samples:0,frontSteer:0,blocked:[]}
  const tick=()=>{
   const b=cityQA.play.bus
   if(b.stage==='ride'&&b.world?.grid){
    const q=b.current
    stats.samples++
    stats.frontSteer=Math.max(stats.frontSteer,Math.abs(b.coach.wheels[2].pivot.rotation.y))
    if(!b.world.clearBody({...q,a:4.3,b:1.239,height:3.18})&&stats.blocked.length<12)
     stats.blocked.push(Math.round(q.s*100)/100)
   }
   requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
 })
 const count=()=>p.evaluate(()=>cityQA.play.trip.stamps.bus?.count||0)
 const prior=await count()
 for(let i=1;i<stops.length;i++){
  if(i===1||all){
   await call()
   if(i===1)await snap('boarding')
   await board()
   if(i===1){
    if(!touch)await snap('window')
    await look()
    await change()
    await wait(()=>cityQA.play.bus.view===1&&cityQA.play.bus.pan===0)
    await snap('cabin')
    await change()
    await wait(()=>cityQA.play.bus.view===2)
   }
   await hit('.busRate');await hit('.busRate')
   assert.equal(await p.evaluate(()=>cityQA.play.bus.rate),4)
  }else {
   if(touch)await hit('.busNext')
   else await p.keyboard.press('Enter')
   await phase('ride')
  }
  if(i===1||all&&i===2){
   await use()
   await wait(()=>cityQA.play.bus.want)
   if(i===1){
    await use()
    await wait(()=>!cityQA.play.bus.want)
   }
  }
  if(!all&&i===4&&!touch){
   await wait(()=>cityQA.play.bus.s>=1660,44000)
   await snap('street')
  }
  await phase('dwell',79000)
  const state=await p.evaluate(()=>{
   const b=cityQA.play.bus
   return {index:b.index,distance:b.s-b.stop.s,open:b.open,speed:b.speed,
    stop:b.stop.name,errors:cityQA.report.errors,stall:b.stall,display:b.coach.last}
  })
  assert.equal(state.index,i)
  assert.equal(state.stop,stops[i].name)
  assert.equal(state.distance,0);assert.equal(state.speed,0)
  assert.equal(state.stall,0);assert.equal(state.open,1)
  assert(state.display.startsWith(state.stop))
  assert.deepEqual(state.errors,[])
  assert.equal(await count(),prior+(all?i:1))
  await layout()
  console.log('arrival',i+1,state.stop)
  if(i===stops.length-1&&touch)await snap('terminus')
  if(i===stops.length-1||all){
   if(i!==2)await use()
   await phase('idle')
   await home(i)
  }
 }
 await use()
 await home(0)
 await call()
 if(touch)await hit('.busClose')
 else await p.keyboard.press('Escape')
 await home(0)

 const stats=await p.evaluate(()=>window.busTest)
 assert(stats.samples>30&&stats.frontSteer>.07)
 console.log('WebGL collision probes',stats.samples,stats.blocked)
 assert.deepEqual(stats.blocked,[])
 const events=await p.evaluate(()=>cityQA.play.events.filter(e=>e.type==='bus').map(e=>e.phase))
 assert.equal(events.filter(e=>e==='arrive').length,5)
 assert.equal(await count(),prior+(all?5:1))
 if(process.env.SWITCH==='1'){
  await hit('#book')
  await hit('[data-journey="bus"]')
  await home(0)
  await call();await board()
  await wait(()=>cityQA.play.bus.s>51)
  await p.keyboard.press('KeyV')
  assert.equal(await p.evaluate(()=>cityQA.play.drive.active),false)
  await hit('#book')
  const paused=await p.evaluate(()=>cityQA.play.bus.s)
  await p.waitForTimeout(500)
  assert.equal(await p.evaluate(()=>cityQA.play.bus.s),paused)
  await hit('[data-journey="bench"]')
  await wait(()=>cityQA.play.trip.active?.id==='bench'&&cityQA.foot.active&&!cityQA.foot.pending,62000)
  await wait(()=>cityQA.play.traffic.enabled&&cityQA.play.walkers.enabled)
  assert(await p.evaluate(()=>{
   const {bus}=cityQA.play
   return !bus.active&&!bus.coach&&!bus.panel&&!document.querySelector('#busRide')&&
    !document.body.classList.contains('busRide')&&cityQA.play.probe()?.label==='坐下'
  }))
 }
 assert.deepEqual(p.errors,[])
 assert.deepEqual(await p.evaluate(()=>cityQA.report.errors),[])
 console.log('ok',touch?'touch':'desktop',all?'every stop':'through service',events.length,'events')
}catch(error){
 console.error(await p?.evaluate(()=>{const {bus,trip}=cityQA.play;return {
  stage:bus.stage,view:bus.view,index:bus.index,position:bus.s,label:cityQA.play.probe()?.label,
  ready:bus.boards.stop?.name,trip:trip.active?.id,eye:cityQA.foot.eye,
  errors:cityQA.report.errors
 }}).catch(()=>null))
 throw error
}finally{await browser.close()}
