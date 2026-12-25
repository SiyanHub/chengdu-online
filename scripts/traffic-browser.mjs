/** Browser regression with the real app and engine. Optional SHOTS=1 writes
 * unaltered JPGs in checks/traffic. DEV=1 bundles current sources in memory.
 */
import {strict as assert} from 'node:assert'
import {mkdirSync} from 'node:fs'
import {openBrowser,setup} from './shots.mjs'
const url=new URL(process.env.VIEWER||'http://127.0.0.1:18763/')
assert(['127.0.0.1','localhost','[::1]'].includes(url.hostname))
url.search='?qa=1&aa=1&traffic=1&walkers=0&walk=492,184,226,-1,.2,69'
const browser=await openBrowser()
try{
 const page=await setup(browser,1264,792)
 if(process.env.DEV){
  const {build}=await import('esbuild')
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false})
  await page.route(/\/(app|candidate)\.js$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 }
 function wait(f){return page.waitForFunction(f,null,{timeout:120000})}
 async function shot(name){
  if(process.env.SHOTS){
   mkdirSync('checks/traffic',{recursive:true})
   await page.screenshot({path:'checks/traffic/'+name+'.jpg',quality:86,timeout:45000})
  }
 }
 await page.goto(url.href,{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.play?.traffic?.live&&cityQA.play.host.photoReady&&!cityQA.foot.pending)
 // Start at the same signal phase regardless of shader compilation time.
 const state=await page.evaluate(()=>{
  const t=cityQA.play.traffic
  t.clear()
  for(let i=0;i<60;i++)t.tick(1/30)
  const c=t.cars.find(c=>c.reason===2&&c.speed<.3&&Math.hypot(c.x-492,c.z+184)<16)
  return {stats:t.stats,signals:t.signals.length,phase:t.phase,count:t.cars.length,id:c?.id,z:c?.z,
   solid:c&&t.overlaps(c.x,c.z,c.y,.23)&&t.intersects(c)&&!t.overlaps(c.x,c.z,c.y+4.5,.23)}
 })
 console.log('red light',state)
 assert(state.stats.routes>0&&state.signals>0&&state.count<=14&&state.solid&&state.phase===2)
 await page.waitForTimeout(350)
 await shot('red')
 const move=await page.evaluate(id=>{
  const t=cityQA.play.traffic
  let steps=0
  while(t.phase!==8&&steps++<600)t.tick(1/30)
  for(let i=0;i<41;i++)t.tick(1/30)
  const c=t.cars.find(c=>c.id===id)
  return {speed:c?.speed,z:c?.z,phase:t.phase}
 },state.id)
 console.log('green light',move)
 assert(move.phase===8&&move.speed>1.2&&move.z>state.z+1.)
 await page.waitForTimeout(270)
 await shot('green')
 await page.evaluate(()=>cityQA.atlasUI.setTime('night'))
 await page.waitForTimeout(1350)
 await shot('night')
 await page.evaluate(()=>document.getElementById('traffic').click())
 await wait(()=>!cityQA.play.traffic.enabled&&!cityQA.play.traffic.cars.length)
 assert(await page.evaluate(()=>{
  const t=cityQA.play.traffic
  return !t.hidden.size&&!t.signals.length&&[...t.models.groups.values()].every(m=>!m.visible)
 }))
 await page.evaluate(()=>document.getElementById('traffic').click())
 await wait(()=>cityQA.play.traffic.cars.length>0)
 assert(await page.evaluate(()=>cityQA.play.trip.start('photo')))
 await wait(()=>!cityQA.play.traffic.enabled&&!cityQA.play.traffic.cars.length&&cityQA.play.trip.focus)
 await page.keyboard.press('f')
 await wait(()=>cityQA.play.trip.finished&&document.getElementById('tripImage').naturalWidth>0)
 const photo=await page.evaluate(()=>{
  const image=document.getElementById('tripImage')
  return [image.naturalWidth,image.naturalHeight,cityQA.play.traffic.cars.length,cityQA.report.errors]
 })
 assert(photo[0]>700&&photo[2]===0)
 assert.deepEqual(photo[3],[])
 assert.deepEqual(page.errors,[])
 console.log('Night photo, traffic suspended',photo)
}finally{
 await browser.close()
}
