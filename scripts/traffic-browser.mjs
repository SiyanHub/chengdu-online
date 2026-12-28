/** Browser regression with the real app and engine. Optional SHOTS=1 writes
 * unaltered JPGs in checks/traffic. DEV=1 bundles current sources in memory.
 */
import {strict as assert} from 'node:assert'
import {mkdirSync,readFileSync} from 'node:fs'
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
 if(process.env.TRAFFIC_WASM){
  const wasm=readFileSync(process.env.TRAFFIC_WASM)
  await page.route(/\/engine\.wasm(?:\?.*)?$/,r=>r.fulfill({body:wasm,contentType:'application/wasm'}))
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
 if(process.env.SHOTS)await wait(()=>!document.body.classList.contains('instructions'))
 // Start at the same signal phase regardless of shader compilation time.
 const state=await page.evaluate(()=>{
  const t=cityQA.play.traffic
  t.clear()
  for(let i=0;i<60;i++)t.tick(1/30)
  const c=t.cars.find(c=>c.reason===2&&c.speed<.3&&Math.hypot(c.x-492,c.z+184)<16)
  const near=t.signals.filter(l=>Math.hypot(l.x-492,l.z+184)<175)
  return {stats:t.stats,signals:t.signals.length,phase:t.phase,count:t.cars.length,id:c?.id,z:c?.z,
   lamps:near.map(l=>[l.x,l.z,l.shown,l.small]).slice(0,10),
   solid:c&&t.overlaps(c.x,c.z,c.y,.23)&&t.intersects(c)&&!t.overlaps(c.x,c.z,c.y+4.5,.23)}
 })
 console.log('red light',state)
 assert(state.stats.routes>0&&state.signals>0&&state.count<=14&&state.solid&&state.phase===2)
 await page.waitForTimeout(350)
 await shot('red')
 const move=await page.evaluate(id=>{
  const t=cityQA.play.traffic
  let steps=0
  const shown=t.signals.find(l=>Math.hypot(l.x-478.2,l.z+170.8)<.6)
  while((shown?(shown.shown&3)!==2:t.phase!==8)&&steps++<900)t.tick(1/30)
  for(let i=0;i<41;i++)t.tick(1/30)
  const c=t.cars.find(c=>c.id===id)
  return {speed:c?.speed,z:c?.z,phase:t.phase}
 },state.id)
 console.log('green light',move)
 assert(move.speed>1.2&&move.z>state.z+1.)
 await page.waitForTimeout(270)
 await shot('green')
 const cycles=await page.evaluate(()=>{
  const t=cityQA.play.traffic,{streets}=t.host
  if(!t.api.cd_traffic_lamp)return null
  const heads=[[451.26,-103.66],[478.17,-170.78],[546.88,-137.63],[516.85,-85.23]]
  const getHead=p=>t.signals.find(l=>Math.hypot(l.x-p[0],l.z-p[1])<.3)
  const examples=new Set(),errors=[]
  let checked=0
  const before=performance.now()
  for(let i=0;i<510;i++){
   t.tick(1/10)
   const lamps=heads.map(getHead)
   if(lamps.some(l=>!l))throw Error('Missing signal on the four-way intersection')
   const [a,b,c,d]=lamps.map(l=>l.shown&3)
   if(a!==c||b!==d||a*b!==0)errors.push([i,'conflict',a,b,c,d])
   examples.add(a+'/'+b)
   for(const l of lamps){
    const stage=t.api.cd_traffic_lamp(l.x,l.y,l.z,l.angle)
    if(stage===255||stage!==l.shown)errors.push([i,'display',l.x,stage,l.shown])
    if((stage&4)&&(stage&3))errors.push([i,'walk',l.x,stage])
    for(const row of [l.first+3,l.first+7])for(let j=0;j<3;j++){
     const expected=(stage&3)===j?3+j:0
     if(streets.lamps.tag.array[row+j]!==expected)errors.push([i,'lens',l.x,j])
    }
    if(l.small&&streets.lamps.tag.array[l.first+11]!==((stage&4)?5:3))errors.push([i,'foot',l.x])
    checked++
   }
  }
  return {checked,examples:[...examples].sort(),errors:errors.slice(0,6),ms:performance.now()-before}
 })
 if(cycles){
  console.log('lamp states',cycles)
  assert.deepEqual(cycles.errors,[])
  assert.deepEqual(cycles.examples,['0/0','0/1','0/2','1/0','2/0'])
 }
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

 // Keep the original signal fixture independent of walker placement. At a
 // second street run both controllers together and check animated instances.
 if(await page.evaluate(()=>!!cityQA.play.traffic.api.cd_traffic_bend)){
  url.search='?qa=1&aa=1&traffic=1&walkers=1&walk=-338,-3093.6,311,-4,.2,66'
  await page.goto(url.href,{waitUntil:'domcontentloaded'})
  await wait(()=>window.cityQA?.play?.traffic?.live&&cityQA.play.host.photoReady&&!cityQA.foot.pending)
  await wait(()=>cityQA.play.traffic.stats.bends>0)
  const result=await page.evaluate(()=>{
   const t=cityQA.play.traffic,walkers=t.host.streets.walkers
   t.clear()
   const previous=new Map(),errors=[]
   let probes=0,merges=0,flicker=0,maxSteer=0,wheelSamples=0,lenses=0,flashes=0
   const begin=performance.now()
   for(let i=0;i<90*12;i++){
    t.tick(1/12)
    walkers.tick(1/12)
    for(const c of t.cars){
     const old=previous.get(c.id)
     if(old&&old.lane!==c.lane){
      if(old.seed!==c.seed||Math.hypot(c.x-old.x,c.z-old.z)>1.35||
        c.u*old.u+c.v*old.v<.996||c.travel<old.travel)errors.push('handoff')
      merges++
     }
     if(c.indicating&&old?.indicating&&old.lit!==(c.flash<.36))flicker++
     previous.set(c.id,{x:c.x,z:c.z,u:c.u,v:c.v,lane:c.lane,
       seed:c.seed,travel:c.travel,indicating:c.indicating,lit:c.flash<.36})
    }
    for(const [key,obj] of t.models.groups){
     if(!obj.count||key<10)continue
     const {steering,rolling}=obj.geometry.attributes
     if(!lenses)lenses=rolling.array.filter(n=>n===2).length
     for(let j=0;j<obj.count;j++){
      const a=steering.getX(j),b=steering.getY(j)
      if(Math.abs(a*a+b*b-1)>.001)errors.push('axle')
      maxSteer=Math.max(maxSteer,Math.atan2(a,b))
      flashes+=steering.getZ(j)
      wheelSamples++
     }
    }
    for(const p of walkers.people)if(p.opacity>.16){
     if(t.overlaps(p.x,p.z,p.y,.26))errors.push([i,'pedestrian',p.x,p.z])
     probes++
    }
   }
   return {merges,probes,errors:errors.slice(0,5),maxSteer,wheelSamples,lenses,flicker,flashes,
    elapsed:performance.now()-begin,stats:t.stats}
  })
  console.log('Live corner',result)
  assert(result.probes>500&&result.merges>=2)
  assert(result.wheelSamples>300&&result.maxSteer>.22&&result.maxSteer<.56)
  assert(result.lenses>0&&result.flashes>12&&result.flicker>4)
  assert.deepEqual(result.errors,[])
  if(process.env.SHOTS){
   await wait(()=>!document.body.classList.contains('instructions'))
   await page.evaluate(()=>cityQA.atlasUI.setTime('gold'))
   await page.waitForTimeout(1050)
   assert(await page.evaluate(()=>{
    const t=cityQA.play.traffic
    for(let i=0;i<45*15;i++){
     t.tick(1/15)
     t.host.streets.walkers.tick(1/15)
     if(t.cars.some(c=>c.indicating&&c.steer>.3&&c.flash<.24&&c.u>.5&&c.v<-.46))return true
    }
    return false
   }))
   await shot('turn')
  }
  assert.deepEqual(page.errors,[])
 }
}finally{
 await browser.close()
}
