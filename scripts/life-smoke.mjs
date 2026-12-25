// Run against a built viewer, e.g. VIEWER=http://127.0.0.1:18763/candidate.html.
// Real keyboard and touch inputs. Does not edit the scene or set any game state.
import {openBrowser,setup} from './shots.mjs'
import {strict as assert} from 'node:assert'

const url=process.env.VIEWER||'http://127.0.0.1:18763/'
const t=process.env.TOUCH==='1',w=+(process.env.W||(t?390:940)),h=+(process.env.H||(t?844:570))
const starts={
 court:[252.7,-1783.16,90,12],long:[250,-1783.16,90,12],
 tea:[-510.3,390.51,279,-20],garden:[683,1808.7,28,-19],
 bus:[1377.2,-238.2,300,-17],bench:[-811.32,-20.61,228,-20],
 lamp:[1440.51,-56.66,74,-9]
}
const expected={court:'court',long:'court',tea:'tea',garden:'tea',bus:'sit',bench:'sit',lamp:'lamp'}
const browser=await openBrowser()
try{
 const page=t?await browser.newPage({isMobile:true,hasTouch:true,deviceScaleFactor:1,viewport:{width:w,height:h}}):await setup(browser,w,h)
 if(t){
  page.errors=[]
  page.on('pageerror',e=>page.errors.push(String(e)))
  page.on('console',m=>{if(m.type()==='error')page.errors.push(m.text().slice(0,300))})
 }
 const button=page.locator('#useNearby')
 const press=async()=>t?button.tap({timeout:5000}):page.keyboard.press('f')
 const wait=async(fn,arg,timeout=16000)=>page.waitForFunction(fn,arg,{timeout})
 const snap=async name=>{
  if(process.env.SNAP)await page.screenshot({path:'checks/v2/life-ui-'+w+'-'+name+'.jpg',quality:94})
 }
 const initial=process.argv.slice(2)
 const cases=initial.length?initial:['court','long','tea','bus','bench','lamp','garden']
 for(const [i,name]of cases.entries()){
  const p=starts[name],mode=expected[name]
  if(!p)throw Error('Unknown case '+name)
  if(i===0)await page.goto(url+'?qa=1&aa=1&hour=day&walk='+p.join(','),{waitUntil:'domcontentloaded'})
  else await page.evaluate(p=>{cityQA.foot.stop(false);cityQA.foot.start(p)},p)
  await wait(()=>window.cityQA?.foot.active&&!cityQA.foot.pending,null,100000)
  await wait(()=>window.cityQA?.play?.action&&document.querySelector('#useNearby')?.offsetWidth,null,9000)
  const before=await page.evaluate(()=>{
   const {foot,play,camera}=cityQA,a=play.action
   return {eye:foot.eye.toArray(),fov:camera.fov,yaw:foot.yaw,title:a.title,mode:a.mode,label:a.label,events:play.events.length,feet:foot.coords}
  })
  console.log(name,JSON.stringify(before))
  assert.equal(before.mode,mode)
  assert(await button.isVisible())
  if(mode==='lamp'){
   await page.evaluate(()=>cityQA.atlasUI.setTime('night'))
   await wait(()=>cityQA.play.action?.label==='关灯')
   await page.waitForTimeout(500)
  }
  await snap(name+'-start')
  await press()
  if(mode==='court'){
   await wait(()=>cityQA.play.life.active&&cityQA.play.life.settled)
   await snap(name+'-aim')
   await wait(()=>{
    const q=cityQA.play.life
    return Math.abs(q.cursor-q.center)<q.margin*.5
   })
   await press()
   await wait(()=>cityQA.play.life.shot?.time>.1)
   await snap(name+'-flight')
   await wait(()=>cityQA.play.life.done)
   await snap(name+'-net')
   const res=await page.evaluate(()=>cityQA.play.events.at(-1))
   assert.equal(res.type,'shoot');assert.equal(res.score,name==='long'?3:2)
  }else if(mode==='lamp'){
   await wait(()=>cityQA.play.action?.label==='开灯')
   assert.equal(await page.evaluate(()=>cityQA.foot.streets.lamps.tag.array[cityQA.play.action.obj.bulb]),0)
   await page.waitForTimeout(580)
   await snap(name+'-off')
   await press()
   await wait(()=>cityQA.play.action?.label==='关灯')
   assert.equal(await page.evaluate(()=>cityQA.foot.streets.lamps.tag.array[cityQA.play.action.obj.bulb]),4)
   await page.evaluate(()=>cityQA.atlasUI.setTime('day'))
  }else{
   await wait(()=>cityQA.play.life.settled)
   if(mode==='tea')await wait(()=>cityQA.play.life.elapsed>1.69)
   await snap(name+'-seat')
   const sit=await page.evaluate(()=>({y:cityQA.foot.eye.y,sit:cityQA.play.events.at(-1)}))
   assert(sit.y<before.eye[1]-.1,'Expected eye to lower')
   if(mode==='tea')await wait(()=>cityQA.play.life.drank)
   else assert.equal(sit.sit.type,'sit')
   await press()
  }
  await wait(()=>!cityQA.play.life.active)
  const after=await page.evaluate(()=>({eye:cityQA.foot.eye.toArray(),yaw:cityQA.foot.yaw,fov:cityQA.camera.fov,count:cityQA.play.events.length,errors:cityQA.tiles.errors}))
  assert.deepEqual(after.eye,before.eye)
  assert.equal(after.yaw,before.yaw)
  assert.equal(after.fov,before.fov)
  assert(after.count>before.events)
  assert.deepEqual(after.errors,[])
 }
 await page.keyboard.press('g')
 await wait(()=>!cityQA.foot.active)
 assert(await button.isHidden())
 assert.deepEqual(page.errors,[])
 console.log('Street life verified',JSON.stringify({w,h,t,cases}))
}finally{await browser.close()}
