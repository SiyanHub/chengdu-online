/** Cabin and car regression in a real local viewer. SHOTS=1 writes examples.
 * BENCH=1 alternates mirror updates on/off while keeping the view fixed. */
import {setup,openBrowser} from './shots.mjs'
import {driveSource} from './drive-source.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const {VIEWER='http://127.0.0.1:18763/',MOBILE,BENCH,SHOTS,
 W=MOBILE?390:1376,H=MOBILE?844:812,OUT='checks/drive'}=process.env
const url=new URL(VIEWER)
assert(['127.0.0.1','localhost','[::1]'].includes(url.hostname))
url.search='?qa=1&aa=1&traffic=1&walkers=1&walk=-589.73,-3098.26,42.5,-11,.1,68'
const browser=await openBrowser()
try{
 const p=await setup(browser,+W,+H,MOBILE?{hasTouch:true,isMobile:true}:{})
 await driveSource(p,VIEWER)
 const wait=(fn,timeout=16000)=>p.waitForFunction(fn,null,{timeout})
 const snap=async name=>{
  if(!SHOTS)return
  fs.mkdirSync(OUT,{recursive:true})
  await p.waitForTimeout(320)
  await p.screenshot({path:OUT+'/'+(MOBILE?'touch-':'')+'cab-'+name+'.jpg',quality:93,timeout:30000})
 }
 const click=q=>MOBILE?p.locator(q).first().tap():p.locator(q).first().click()
 const action=(q,k)=>MOBILE?click(q):p.keyboard.press(k)
 const cdp=MOBILE&&await p.context().newCDPSession(p)
 async function press(code,on){
  if(!MOBILE)return on?p.keyboard.down(code):p.keyboard.up(code)
  const {x,y,width,height}=await p.locator('[data-pedal="'+code+'"]').boundingBox()
  await cdp.send('Input.dispatchTouchEvent',{type:on?'touchStart':'touchEnd',
   touchPoints:on?[{x:x+width/2,y:y+height/2}]:[]})
 }
 const cycle=async expected=>{
  await action('#driveView','c')
  await p.waitForFunction(n=>{
   const drive=cityQA.play.drive
   return drive.mode===n&&drive.panel.root.dataset.view===String(n)
  },expected)
 }
 const enter=async()=>{
  await action('#useNearby','f')
  await wait(()=>cityQA.play.drive.active&&cityQA.play.drive.mode===0)
  assert(await p.evaluate(()=>!cityQA.play.drive.model.cabin),'cabin should be created on demand')
  for(const mode of [1,2,3])await cycle(mode)
  await wait(()=>cityQA.play.drive.model.cabin?.mirrors.frames>=2)
  await targetsClear()
 }
 const targetsClear=async()=>{
  const hidden=await p.evaluate(()=>{
   const blocked=[]
   for(const el of document.querySelectorAll('#useNearby,.carSound button,.carTouch button,.carSwitches button')){
    const r=el.getBoundingClientRect()
    if(!r.width||!r.height)continue
    for(const u of [.2,.5,.8]){
     if(!el.contains(document.elementFromPoint(r.x+r.width*u,r.y+r.height*.5))){
      blocked.push(el.id||el.dataset.pedal);break
     }
    }
   }
   return blocked
  })
  assert.deepEqual(hidden,[],'a drive button is covered')
  const mirror=await p.evaluate(()=>{
   const d=cityQA.play.drive,c=d.host.camera,m=d.model.cabin.mirrors.mesh
   const pos=m.geometry.attributes.position,v=c.position.clone()
   let extent=0
   for(let i=0;i<m.geometry.userData.centerEnd;i++){
    v.fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld).project(c)
    extent=Math.max(extent,Math.abs(v.x),Math.abs(v.y))
   }
   return extent
  })
  assert(mirror<1,'centre mirror clipped at '+mirror)
 }
 const inspect=async expectedModel=>{
  const state=await p.evaluate(()=>{
   const d=cityQA.play.drive,m=d.model,c=m.cabin,r=c.mirrors,g=c.gauges
   const buffer=new Uint8Array(r.target.width*r.target.height*4)
   d.host.renderer.readRenderTargetPixels(r.target,0,0,r.target.width,r.target.height,buffer)
   const bins=new Set()
   for(let i=0;i<buffer.length;i+=4)bins.add(buffer[i]*65536+buffer[i+1]*256+buffer[i+2])
   const layers=[]
   c.root.traverse(obj=>{if(obj.isMesh)layers.push(obj.geometry.attributes.position.count/3)})
   return {car:d.car.model,road:g.state.road,gear:g.state.gear,frame:r.frames,kmh:g.state.kmh,
    seated:m.shell.material.userData.seated.value,patch:g.patch.bins.size,layers,
    mirror:[r.target.width,r.target.height],colors:bins.size,main:cityQA.report.triangles}
  })
  console.log('Cabin',JSON.stringify(state))
  assert.equal(state.car,expectedModel);assert.equal(state.seated,1)
  assert.equal(state.gear,'D');assert.equal(state.kmh,0)
  assert(state.frame>=2&&state.colors>64&&state.patch>0)
  assert.equal(state.layers.length,4);assert(state.layers.reduce((a,b)=>a+b,0)<9000)
 }
 const exit=async()=>{
  await p.evaluate(()=>{
   const {mirrors:r,gauges:g,wheel}=cityQA.play.drive.model.cabin
   window.removed=[]
   for(const [name,target]of Object.entries({target:r.target,atlas:g.texture,steering:wheel.geometry,
      screens:g.mesh.geometry,mirrors:r.mesh.geometry}))
    target.addEventListener('dispose',()=>window.removed.push(name))
  })
  await action('#useNearby','f')
  await wait(()=>!cityQA.play.drive.active)
  assert.deepEqual(await p.evaluate(()=>window.removed.sort()),['atlas','mirrors','screens','steering','target'])
 }
 await p.goto(url.href,{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.play?.drive?.probe()&&cityQA.play.host.photoReady,90000)
 await snap('exterior')
 await enter()
 await inspect(8)
 await snap('sunset')
 if(BENCH)console.log('Mirror benchmark',JSON.stringify(await p.evaluate(benchmark)))
 if(!MOBILE){
  await action('#driveNav','n')
  await wait(()=>cityQA.play.navigation.openNow&&cityQA.play.navigation.map.graph&&document.querySelector('.guideResult'),38000)
  await p.locator('#driveGuide input[type=search]').fill('成都东站')
  await wait(()=>document.querySelector('.guideResult b')?.textContent.includes('成都东'))
  await click('.guideResult')
  await click('[data-begin]')
  await wait(()=>!cityQA.play.navigation.openNow&&cityQA.play.navigator.state?.status==='driving')
  await wait(()=>{
   const g=cityQA.play.drive.model.cabin.gauges
   if(!g.state.route?.length)return false
   const data=g.g.getImageData(512,0,283,256).data
   return data.some((v,i)=>i%4===1&&v>210&&data[i-1]<120&&data[i+1]>160)
  })
  console.log('Active route painted on the dashboard',await p.evaluate(()=>cityQA.play.navigator.state.remaining))
  await snap('route')
  await click('#driveTurn [data-end]')
  await wait(()=>!cityQA.play.drive.model.cabin.gauges.state.route?.length)
  const cx=W/2,cy=H*.48
  await p.mouse.move(cx,cy)
  await p.mouse.down({button:'right'})
  await p.mouse.move(cx+W*.2,cy+H*.045,{steps:11})
  await p.mouse.up({button:'right'})
  await wait(()=>cityQA.play.drive.chase.x>.5)
  await snap('passenger')
  await p.mouse.move(cx+W*.2,cy+H*.045)
  await p.mouse.down({button:'right'})
  await p.mouse.move(cx,cy,{steps:11})
  await p.mouse.up({button:'right'})
  await wait(()=>Math.abs(cityQA.play.drive.chase.x)<.02)
 }else{
  await p.setViewportSize({width:844,height:390})
  await p.waitForTimeout(320)
  await targetsClear()
  await snap('landscape')
  await p.setViewportSize({width:+W,height:+H})
  await p.waitForTimeout(320)
  await targetsClear()
 }
 await click('[data-hour="night"]')
 await wait(()=>cityQA.play.drive.model.cabin.mirrors.time==='night')
 await snap('night')
 await action('#driveLamp','l')
 await wait(()=>cityQA.play.drive.model.cabin.gauges.state.on===false)
 await action('#driveLamp','l')
 await wait(()=>cityQA.play.drive.model.cabin.gauges.state.on===true)
 await press('KeyA',true)
 await wait(()=>{
  const {car,model}=cityQA.play.drive
  return Math.abs(car.rack)>.14&&Math.abs(model.cabin.wheel.rotation.x-car.rack*9.6)<1e-6
 })
 await press('KeyA',false)
 await wait(()=>Math.abs(cityQA.play.drive.car.rack)<.002)
 await press('KeyW',true)
 await wait(()=>cityQA.play.drive.model.cabin.gauges.state.kmh>=11)
 await press('KeyW',false)
 await press('Space',true)
 await wait(()=>cityQA.play.drive.model.cabin.gauges.state.gear==='P')
 await press('Space',false)
 await cycle(0)
 assert(await p.evaluate(()=>{
  const {model:m,trip}=cityQA.play.drive
  return !m.cabin.root.visible&&!m.shell.material.userData.seated.value&&trip>1
 }))
 await exit()
 await p.evaluate(()=>cityQA.play.drive.host.jump(-558.7,-3067,357))
 await wait(()=>cityQA.foot.active&&!cityQA.foot.pending,60000)
 await action('#bringCar','v')
 await wait(()=>cityQA.play.drive.probe()?.key==='delivery')
 await enter()
 await inspect(1)
 await click('[data-hour="day"]')
 await wait(()=>cityQA.play.drive.model.cabin.mirrors.time==='day')
 await snap('sedan')
 await press('KeyS',true)
 await wait(()=>cityQA.play.drive.model.cabin.gauges.state.gear==='R')
 await press('KeyS',false)
 await exit()
 assert.deepEqual(await p.evaluate(()=>cityQA.report.errors),[])
 assert.deepEqual(p.errors,[])
 console.log('SUV and sedan verified. View cycle, steering, lights, gears, mirrors and cleanup passed.')
}finally{await browser.close()}

// Use the driving cadence while stationary so both conditions see the
// same street. Measure the renderer counters for this pass only.
async function benchmark(){
 const d=cityQA.play.drive,m=d.model.cabin.mirrors,r=d.host.renderer
 const samples=[],raw=m.capture.bind(m),step=m.low?227:142
 let next=0
 const render=async (on,n)=>{
  const ticks=[],cpu=[]
  let captures=0,triangles=0,draws=0,last
  m.capture=driver=>{
   const now=performance.now()
   if(!on||now<next)return
   next=now+step
   m.next=0
   const baseCalls=r.info.render.calls,baseTriangles=r.info.render.triangles
   raw(driver)
   cpu.push(performance.now()-now)
   captures++
   triangles+=r.info.render.triangles-baseTriangles
   draws+=r.info.render.calls-baseCalls
  }
  for(let i=0;i<=n;i++){
   d.reframe()
   const time=await new Promise(q=>requestAnimationFrame(q))
   if(last!==undefined)ticks.push(time-last)
   last=time
  }
  const mean=arr=>arr.reduce((a,b)=>a+b,0)/Math.max(arr.length,1)
  const p=(arr,x)=>arr.length?arr.sort((a,b)=>a-b)[Math.floor(arr.length*x)]:0
  const f=v=>Number(v.toFixed(2))
  return {on,n,duration:f(mean(ticks)*ticks.length),mean:f(mean(ticks)),p50:f(p(ticks,.5)),p90:f(p(ticks,.9)),captures,triangles:Math.round(triangles/Math.max(captures,1)),draws:Math.round(draws/Math.max(captures,1)),cost:f(mean(cpu)),p90Cost:f(p(cpu,.9))}
 }
 try{
  await render(true,28)
  for(const state of [false,true,true,false])samples.push(await render(state,72))
 }finally{m.capture=raw}
 return samples
}
