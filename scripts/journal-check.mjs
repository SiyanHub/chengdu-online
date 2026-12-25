/** Browser integration. Actual city, WebGL, input bindings, Wasm drive, gates,
 * three-point shot, tea, lamp, rest, saved photo and reload persistence. */
import {openBrowser,setup,app,ready,pause,target} from './shots.mjs'
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
const browser=await openBrowser()
const mobile=!!process.env.MOBILE
const prefix=mobile?'journal-m-':'journal-'
const state={}
try{
 const p=await setup(browser,mobile?390:1334,mobile?844:779)
 if(mobile){
  const cdp=await p.context().newCDPSession(p)
  await cdp.send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5})
 }
 const check=async(fn,ms=30000,arg=null)=>p.waitForFunction(fn,arg,{timeout:ms})
 const action=async()=>{if(mobile)await p.locator('#useNearby').click();else await p.keyboard.press('KeyF')}
 const snap=async id=>{
  await pause(180)
  await p.screenshot({path:target+'/'+prefix+id+'.jpg',quality:93,timeout:30000})
 }
 const wait=async()=>{
  await check(()=>window.cityQA?.foot.active&&!cityQA.foot.pending,93000)
  if(await p.evaluate(()=>cityQA.play.trip.active?.id==='photo'&&!cityQA.play.host.photoReady)){
   console.log('waiting for full rendering before saving photograph')
   await check(()=>cityQA.play.host.photoReady,92000)
  }
  await check(()=>cityQA.play.action,8000)
  await pause(250)
  const x=await p.evaluate(()=>[cityQA.play.trip.active?.id,cityQA.foot.coords,cityQA.play.probe()?.title,cityQA.tiles.errors])
  console.log(x[0],x[1],x[2],x[3])
  assert.deepEqual(x[3],[])
 }
 const menu=async id=>{
  if(!await p.locator('#journal').isVisible())await p.locator('#book').click()
  await p.locator('[data-journey="'+id+'"]').click()
  if(id==='drive')return
  await wait()
 }
 const complete=async id=>{
  await check(()=>cityQA.play.trip.finished,23000)
  state[id]=await p.evaluate(()=>[document.querySelector('#goalStep').innerText,document.querySelector('#goalDesc').innerText,document.querySelector('#totalSeals').innerText])
  console.log(id,state[id])
  await snap(id)
 }
 await p.goto(app+'?qa&play=drive&route=0&aa=2',{waitUntil:'domcontentloaded'})
 await wait()
 assert.equal(await p.evaluate(()=>cityQA.play.probe().key),await p.evaluate(()=>cityQA.edition==='jinli'?'0_0:0':'0_-1:52440'))
 const before=await p.evaluate(()=>[cityQA.foot.yaw,cityQA.foot.up,...cityQA.foot.eye.toArray()])
 if(!mobile){
  await p.mouse.move(680,375)
  await p.mouse.down({button:'right'})
  await pause(180)
  await p.mouse.move(787,316,{steps:7})
  await pause(110)
  const after=await p.evaluate(()=>[cityQA.foot.yaw,cityQA.foot.up,...cityQA.foot.eye.toArray()])
  console.log('look',before,after)
  assert(after[0]>before[0]&&after[1]>before[1])
  assert.deepEqual(after.slice(2),before.slice(2))
  await p.mouse.up({button:'right'})
  await p.locator('#retryQuest').click()
  await wait()
 }
 for(const n of (mobile?[0]:[0,1,2])){
  if(n){
   await p.locator('#advanceQuest').click()
   await wait()
  }
  await action()
  await check(()=>cityQA.play.drive.active&&cityQA.play.trip.guide?.index===1,9500)
  await pause(570)
  await snap('driving'+n)
  if(!mobile&&!n){
   await p.keyboard.press('KeyM')
   assert(await p.locator('#journal').isVisible())
   await p.keyboard.press('Escape')
   assert(!await p.locator('#journal').isVisible())
   assert(await p.evaluate(()=>cityQA.play.drive.active))
  }
  const result=await p.evaluate(()=>{
   const p=cityQA.play,d=p.drive,t=p.trip,c=d.car,{keys,streets,aim,camera}=d.host
   const finish=t.guide.plan.points.at(-1),side=t.guide.plan.turn,dt=1/60
   const local=cityQA.edition==='jinli'
   const target=local?side*Math.PI/2:side<0?-1.6133:1.557
   let turning=false,straight=false,next=18,max=0
   for(let i=0;i<4050&&!t.finished;i++){
    keys.clear()
    if((side?(-finish[1]-c.z)*side:finish[0]-c.x)<.82)keys.add('Space')
    else if(c.speed<3.66)keys.add('KeyW')
    if(c.x>=(local?24.45:-562.32)&&side)turning=true
    if(turning){
     if(side*(target-c.t)<.065)straight=true
     if(!straight)keys.add(side<0?'KeyA':'KeyD')
     else{
      const z=c.z+side*8
      const x=local?29:-557.74+(side<0?.04254:.0147)*(z-3091.61)
      const delta=Math.atan2(z-c.z,x-c.x)-c.t
      if(Math.abs(delta)>.017)keys.add(delta<0?'KeyA':'KeyD')
     }
    }
    d.tick(dt);t.tick(dt)
    max=Math.max(max,d.speed)
    if(d.lock)break
    if(d.trip>next){
     next+=18
     streets.refreshCars(aim,camera)
     d.world.refresh(c.x,c.z,c.y,true)
    }
   }
   keys.clear()
   return {finish,car:[c.x,-c.z],max,stopped:d.speed===0,progress:t.guide?.run?.state,finished:t.finished}
  })
  console.log('route',n,result)
  assert(result.stopped&&result.finished)
  await complete('drive'+n)
 }
 await menu('tea')
 await action()
 await complete('tea')
 await p.locator('#advanceQuest').click();await wait()
 await action()
 await check(()=>cityQA.play.life.mode==='court'&&cityQA.play.life.settled)
 await snap('attempt')
 for(let i=0;i<3&&!await p.evaluate(()=>cityQA.play.trip.finished);i++){
  await check(()=>cityQA.play.life.cursor>=cityQA.play.life.center-.065&&cityQA.play.life.cursor<=cityQA.play.life.center+.065,5000)
  await action()
  await check(()=>cityQA.play.trip.finished||!cityQA.play.life.active,12000)
  if(!await p.evaluate(()=>cityQA.play.trip.finished))await action()
 }
 await complete('three')
 await menu('lamp')
 await action()
 await pause(260);await snap('off')
 assert(!await p.evaluate(()=>cityQA.play.trip.finished))
 await action()
 await complete('lamp')
 await menu('bench')
 await action()
 await complete('bench')
 await menu('photo')
 await snap('viewfinder')
 await action()
 await complete('photo')
 const photo=await p.evaluate(async()=>{
  const a=document.getElementById('tripSave'),b=await(await fetch(a.href)).blob()
  const image=await createImageBitmap(b)
  return [image.width,image.height,b.type,b.size]
 })
 assert.equal(photo[2],'image/jpeg')
 assert(photo[3]>8000)
 console.log('photo',photo)
 await p.locator('#book').click()
 await pause(450)
 await snap('complete')
 const book=await p.evaluate(()=>[cityQA.play.trip.count(),document.querySelectorAll('#journal .inkSeal').length])
 assert.deepEqual(book,[6,6])
 await p.reload({waitUntil:'domcontentloaded'})
 await wait()
 assert.equal(await p.evaluate(()=>cityQA.play.trip.count()),6)
 assert.deepEqual(p.errors,[])
 fs.writeFileSync(target+'/'+prefix+'results.json',JSON.stringify({state,photo,book,persisted:true,errors:p.errors},null,2))
}finally{await browser.close()}
