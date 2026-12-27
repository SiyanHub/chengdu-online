/** Exercise the real East Station journey, including the Rust/WebAssembly bridge.
 * VIEWER is the full local page URL. Set DEV=1 for an in-memory build, TOUCH=1
 * for mobile emulation at night, SHOTS=1 for unmodified screenshots.
 */
import assert from 'node:assert/strict'
import {mkdirSync} from 'node:fs'
import {openBrowser,setup} from './shots.mjs'

const touch=process.env.TOUCH==='1',shots=process.env.SHOTS==='1'
const url=new URL(process.env.VIEWER||'http://127.0.0.1:18763/')
if(!['127.0.0.1','localhost','[::1]'].includes(url.hostname))throw Error('Use a local VIEWER URL')
for(const [key,value] of Object.entries({qa:1,aa:1,traffic:1,walkers:1,play:'rail'}))url.searchParams.set(key,value)
if(shots)mkdirSync('checks/east',{recursive:true})
const browser=await openBrowser()
try{
 const p=touch?await setup({newPage:o=>browser.newPage({...o,isMobile:true,hasTouch:true})},390,844):await setup(browser,1264,792)
 if(process.env.DEV==='1'){
  const {build}=await import('esbuild')
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false})
  await p.route(/\/(app|candidate)\.js(?:\?|$)/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 }
 const view=async (stage,action,shot)=>{
  await p.waitForFunction(([s,a])=>{
   const r=cityQA.play.rail
   return r.stage===s&&(!a||r.probe()?.label===a&&document.querySelector('#useLabel').textContent===a&&!document.querySelector('#useNearby').hidden)
  },[stage,action],{timeout:15000})
  await p.waitForTimeout(285)
  const out=await p.evaluate(()=>{
   const {play,foot}=cityQA,{rail:r,host}=play,train=r.train
   const staticTrain=host.places.groups.get('east').children.find(m=>m.userData.place?.eastTrain===15)
   return {stage:r.stage,action:r.probe()?.label,active:r.active,capture:r.capture,
    staticVisible:staticTrain.visible,rows:r.track?.rows.length,coaches:train?.coaches.length,
    bridge:train?.bridge.visible,door:train?.door.position.z,nose:train?.nose,speed:r.speed,aisle:r.aisle,
    trains:host.scene.children.filter(m=>m.name==='成都东站 · 站台体验').length,
    traffic:play.traffic.enabled,walkers:play.walkers.enabled,events:play.events.filter(e=>e.type==='rail').map(e=>e.phase),
    stamps:play.trip.stamps.rail?.count||0,finished:play.trip.finished,coords:foot.coords,floor:foot.floor,
    adjusted:foot.lastStats.adjusted,errors:cityQA.report.errors}
  })
  console.log(stage,action,JSON.stringify(out.coords),out.nose??'',out.events)
  assert.equal(out.stage,stage)
  if(action)assert.equal(out.action,action)
  const active=stage!=='idle'
  assert.equal(out.active,active)
  assert.equal(out.capture,active)
  assert.equal(out.trains,active?1:0)
  assert.equal(out.staticVisible,!active)
  assert.equal(out.traffic,!active)
  assert.equal(out.walkers,!active)
  if(active){
   assert.equal(out.rows,905)
   assert.equal(out.coaches,8)
  }
  if(shots&&shot)await p.screenshot({path:'checks/east/ride-'+shot+'.jpg',quality:86,timeout:45000})
  return out
 }
 // Run the regular simulation ticks faster between the observed key frames.
 // User inputs below all go through the real UI and the public key bindings.
 const advance=(stage,time=Infinity)=>p.evaluate(([stage,time])=>{
  const r=cityQA.play.rail
  for(let i=0;i<1000&&r.stage===stage&&r.time<(time??Infinity);i++)r.tick(.05)
 },[stage,isFinite(time)?time:null])
 const use=()=>touch?p.locator('#useNearby').tap({timeout:12000}):p.keyboard.press('f')
 await p.goto(url.toString(),{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play?.host?.photoReady,null,{timeout:120000})
 await p.evaluate(()=>document.fonts.ready)
 const gate=await view('idle','检票')
 assert.ok(Math.abs(gate.floor-17.1)<.01)
 assert.equal(gate.adjusted,0)
 if(touch)await p.evaluate(()=>cityQA.atlasUI.setTime('night'))
 await use()
 await view('platform',null,touch?'touch':null)
 // An aborted journey must restore the static vehicle and never issue a ticket.
 if(touch)await p.locator('[data-east=exit]').tap()
 else await p.keyboard.press('Escape')
 const retry=await view('idle','检票')
 assert.deepEqual(retry.coords,gate.coords)
 assert.equal(retry.stamps,0)
 assert.deepEqual(retry.events,['exit'])
 await use()
 await view('platform')
 if(touch){
  const cdp=await p.context().newCDPSession(p)
  const rect=await p.locator('#stick').boundingBox()
  assert.ok(rect)
  await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:rect.x+.5*rect.width,y:rect.y+.11*rect.height}]})
  await p.waitForFunction(()=>cityQA.play.rail.distance<1.43,null,{timeout:65000})
  await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
 }else{
  await p.keyboard.down('w')
  await p.waitForFunction(()=>cityQA.play.rail.distance<1.23,null,{timeout:65000})
  await p.keyboard.up('w')
 }
 await view('platform','候车')
 assert.equal(await p.evaluate(()=>cityQA.play.rail.train.guide.children[1].visible),false)
 await use()
 await advance('inbound',2.57)
 const approaching=await view('inbound',null,touch?null:'train')
 assert.ok(approaching.nose>-231&&approaching.nose<-127&&approaching.speed>0)
 assert.equal(approaching.bridge,false)
 assert.equal(approaching.door,-9.1)
 if(touch){
  await p.locator('[data-east=rate]').tap()
  assert.equal(await p.evaluate(()=>cityQA.play.rail.rate),2)
 }
 await advance('inbound')
 const stop=await view('ready','上车',touch?null:'door')
 assert.ok(Math.abs(stop.nose+127)<1e-6&&stop.speed===0&&stop.bridge&&stop.door<-10)
 await use()
 await view('board')
 await advance('board')
 await advance('ride',1.05)
 const seat=await view('ride','换视角')
 assert.deepEqual(seat.events,['exit','board'])
 assert.equal(seat.aisle,false)
 await use()
 await advance('ride',6.22)
 const aisle=await view('ride','换视角',touch?null:'cabin')
 assert.ok(aisle.aisle&&!aisle.bridge&&aisle.door===-9.1)
 if(touch)await use()
 else await p.keyboard.press('c')
 if(!touch)await p.evaluate(()=>cityQA.atlasUI.setTime('gold'))
 await advance('ride',35.77)
 const window=await view('ride','换视角',touch?null:'window')
 assert.ok(!window.aisle&&window.nose>160&&window.speed>60)
 if(!touch)await p.evaluate(()=>cityQA.atlasUI.setTime('day'))
 await advance('ride')
 const done=await view('idle','检票',touch?null:'ticket')
 assert.deepEqual(done.coords,gate.coords)
 assert.deepEqual(done.events,['exit','board','arrive'])
 assert.equal(done.stamps,1)
 assert.ok(done.finished)
 assert.equal(done.errors?.length||Number(done.errors)||0,0)
 assert.deepEqual(p.errors,[])
 console.log('East Station journey passed',touch?'mobile emulation':'desktop')
}finally{
 await browser.close()
}
