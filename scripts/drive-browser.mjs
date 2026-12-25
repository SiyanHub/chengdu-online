/** Integrated browser verification. DEV=1 bundles the current source in
 * memory for the selected template. The on-disk application is untouched. */
import {setup,openBrowser} from './shots.mjs'
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
const {VIEWER='http://127.0.0.1:18763/',DEV,MOBILE,W=MOBILE?390:1280,H=MOBILE?844:754,SHOT=MOBILE?'touch':'desktop',OUT='checks/drive'}=process.env
const browser=await openBrowser()
try{
 const p=await setup(MOBILE?{newPage:opts=>browser.newPage({...opts,hasTouch:true,isMobile:true})}:browser,+W,+H)
 const cdp=MOBILE&&await p.context().newCDPSession(p)
 const trigger=(selector,key)=>MOBILE?p.locator(selector).tap({timeout:9000}):p.keyboard.press(key)
 const audio=()=>p.evaluate(async()=>{
  const graph=cityQA.play.drive.sound.bus
  if(!graph)return null
  const a=graph.ctx.createAnalyser()
  graph.master.connect(a)
  await new Promise(resolve=>setTimeout(resolve,137))
  const v=new Float32Array(a.fftSize)
  a.getFloatTimeDomainData(v);graph.master.disconnect(a)
  return {state:graph.ctx.state,hz:graph.motor.frequency.value,horn:graph.lastHorn,
   rms:Math.sqrt(v.reduce((total,x)=>total+x*x,0)/v.length),peak:Math.max(...v.map(x=>Math.abs(x)))}
 })
 async function hold(code,on){
  if(!MOBILE)return on?p.keyboard.down(code):p.keyboard.up(code)
  const {x,y,width,height}=await p.locator('[data-pedal="'+code+'"]').boundingBox()
  await cdp.send('Input.dispatchTouchEvent',{type:on?'touchStart':'touchEnd',touchPoints:on?[{x:x+width/2,y:y+height/2}]:[]})
 }
 if(DEV){
  const {build}=await import('esbuild')
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false})
  await p.route(/\/(app|candidate)\.js$/,route=>route.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 }
 fs.mkdirSync(OUT,{recursive:true})
 const snap=name=>!MOBILE||name==='follow'?p.screenshot({path:OUT+'/'+SHOT+'-'+name+'.jpg',quality:94,timeout:45000}):null
 await p.goto(VIEWER+'?qa=1&aa=1&walk=-589.73,-3098.26,42.5,-11,.1,68',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.play?.drive?.probe(),null,{timeout:90000})
 await p.waitForTimeout(450)
 console.log(await p.evaluate(()=>cityQA.play.drive.probe()))
 await snap('stand')
 await trigger('#useNearby','f')
 await p.waitForFunction(()=>cityQA.play.drive.active)
 await p.waitForTimeout(550)
 await snap('follow')
 assert.equal(await audio(),null)
 if(MOBILE)await p.locator('#driveSound').tap()
 else await p.locator('#driveSound').click()
 await p.waitForFunction(()=>cityQA.play.drive.sound.bus?.ctx.state==='running',null,{timeout:7000})
 await p.waitForTimeout(350)
 const idle=await audio()
 assert(idle.rms>0&&idle.peak<.26)
 await trigger('#driveHorn','j')
 const horn=await audio()
 assert(horn.horn>=0)
 await hold('KeyW',true)
 await p.waitForFunction(()=>cityQA.play.drive.speed>17,null,{timeout:13000})
 const accelerating=await audio()
 console.log('Synthesized sound',JSON.stringify({idle,horn,accelerating}))
 assert(accelerating.hz>idle.hz*1.45)
 await hold('KeyW',false)
 await trigger('#driveView','c')
 await p.waitForTimeout(250)
 await snap('hood')
 await hold('Space',true)
 await p.waitForFunction(()=>cityQA.play.drive.speed===0,null,{timeout:12000})
 await hold('Space',false)
 await trigger('#driveView','c')
 await trigger('#driveLamp','l')
 await p.waitForTimeout(350)
 await snap('above')
 const steady=await p.evaluate(()=>{
  const d=cityQA.play.drive
  return {speed:d.speed,metres:d.trip,mode:d.mode,car:d.car,engine:!!d.host.engine()?.cd_drive}
 })
 console.log(steady)
 assert.equal(steady.mode,2)
 assert(steady.metres>1.8)
 await trigger('#useNearby','f')
 await p.waitForFunction(()=>!cityQA.play.drive.active)
 assert.equal(await audio(),null)
 const parked=await p.evaluate(()=>{
  const d=cityQA.play.drive
  return {bodyCount:d.garage.moved.size,reuse:d.probe(),errors:cityQA.tiles.errors}
 })
 console.log(parked)
 assert.equal(parked.bodyCount,1)
 assert.equal(parked.reuse.key,steady.car.key)
 assert.deepEqual(parked.errors,[])
 await p.evaluate(()=>cityQA.play.drive.host.jump(-558.7,-3067,357))
 await p.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:60000})
 await trigger('#bringCar','v')
 await p.waitForFunction(()=>cityQA.play.drive.probe()?.key==='delivery',null,{timeout:9000})
 const sent=await p.evaluate(()=>cityQA.play.drive.garage.moved.get('delivery'))
 console.log('Delivered',sent)
 assert(sent.v<-.995&&Math.abs(sent.u)<.075&&sent.x>-558.15,'delivery should follow the northbound lane')
 await trigger('#useNearby','f')
 await p.waitForFunction(()=>cityQA.play.drive.active)
 await p.locator('[data-hour="night"]').click()
 await p.waitForTimeout(550)
 await snap('night')
 assert((await audio())?.rms>0)
 await p.evaluate(()=>window.dispatchEvent(new Event('blur')))
 assert.equal(await audio(),null)
 if(MOBILE){
  await p.setViewportSize({width:844,height:390})
  await p.waitForTimeout(250)
  for(const selector of ['#driveSound','#driveLamp','#driveView','[data-pedal="KeyA"]','[data-pedal="KeyW"]','[data-pedal="Space"]']){
   assert(await p.locator(selector).evaluate(el=>{
    const r=el.getBoundingClientRect()
    return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
   }),selector+' obscured in landscape mode')
  }
 }
 await hold('KeyS',true)
 await p.waitForFunction(()=>cityQA.play.drive.car?.speed< -1.54,null,{timeout:9500})
 await hold('KeyS',false)
 await trigger('#useNearby','f')
 await p.waitForFunction(()=>!cityQA.play.drive.active,null,{timeout:14000})
 const again=await p.evaluate(()=>({key:cityQA.play.drive.probe()?.key,moved:cityQA.play.drive.garage.moved.size}))
 assert.equal(again.key,'delivery')
 assert.equal(again.moved,2)
 console.log('Delivery, reversing, automatic braking to exit, persistent parking OK')
 assert.deepEqual(p.errors,[])
}finally{await browser.close()}
