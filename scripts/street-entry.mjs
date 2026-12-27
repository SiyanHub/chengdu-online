import {app,openBrowser,pause,setup} from './shots.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const touch=process.env.TOUCH==='1',out=process.env.OUT||'checks/nav'
const width=+(process.env.W||(touch?390:1360)),height=+(process.env.H||(touch?844:806))
const browser=await openBrowser()
fs.mkdirSync(out,{recursive:true})
try{
 const p=await setup(browser,width,height,{hasTouch:touch,isMobile:touch})
 const wait=(f,t=42000)=>p.waitForFunction(f,null,{timeout:t})
 const shot=async k=>{
  await pause(540)
  await p.screenshot({path:out+'/'+(touch?'touch-':'')+k+'.jpg',quality:92})
 }
 const click=async q=>{
  const loc=p.locator(q).first()
  if(touch)await loc.tap()
  else await loc.click()
 }
 const menu=()=>wait(()=>cityQA.play.navigation.openNow&&cityQA.play.navigation.map.graph&&document.querySelector('.guideResult'))
 const search=async query=>{
  await p.locator('#driveGuide input[type=search]').fill(query)
  await p.waitForFunction(text=>document.querySelector('.guideResult b')?.textContent.includes(text),query)
  await click('.guideResult')
 }
 const arrived=()=>wait(()=>cityQA.play.foot.active&&!cityQA.play.foot.pending&&!cityQA.play.navigation.entry.pending)
 const pos=()=>p.evaluate(()=>{
  const {foot:f,drive:d}=cityQA.play
  return d.active?{car:true,x:d.car.x,n:-d.car.z,yaw:d.car.t,street:d.road,floor:d.car.ground}:{car:false,foot:f.coords,stats:f.lastStats}
 })
 await p.goto(app+'?qa&spot=68&aa=2&traffic='+(process.env.CARS||'0'),{waitUntil:'domcontentloaded'})
 await wait(()=>!!window.cityQA&&document.getElementById('startup').hidden)
 await click('#chooseStreet')
 await shot('select')
 await click('#streetPlan')
 await menu()
 const canvas=await p.locator('#driveGuide canvas').boundingBox()
 const point=[canvas.x+canvas.width*.34,canvas.y+canvas.height*.48]
 if(touch)await p.touchscreen.tap(...point)
 else await p.mouse.click(...point)
 await wait(()=>cityQA.play.navigation.entry.link)
 await shot('launch')
 await click('#driveGuide [data-begin]')
 await arrived()
 console.log('pin',await pos())
 assert.equal((await pos()).car,true)
 await p.waitForFunction(()=>document.querySelector('#refining').hidden&&cityQA.play.drive.busy<.01,null,{timeout:70000})
 await shot('launched')
 await click('#useNearby')
 await wait(()=>!cityQA.play.drive.active)
 await click('#walkPlan')
 await menu()
 await search('森林花园')
 await click('[data-on-foot]')
 await arrived()
 const garden=await pos()
 console.log('garden',garden)
 assert(!garden.car&&Math.abs(garden.foot[0]-10215)<30&&Math.abs(garden.foot[1]-18093)<30)
 await shot('walked')
 await click('#exitFoot')
 await wait(()=>!cityQA.play.foot.active)
 const targets=process.argv.slice(2)
 for(const [i,text]of (targets.length?targets:['玉林东路','成都东站','天府广场','武侯祠','七一城市森林花园','洛带']).entries()){
  if(touch){await click('#chooseStreet');await click('#streetPlan')}
  else await p.keyboard.press('KeyN')
  await menu()
  await search(text)
  const lane=await p.evaluate(()=>cityQA.play.navigation.entry.link)
  console.log(text,'nearest',lane?.dist?.toFixed(2),lane?.width)
  assert(lane,text+' must have roads')
  await click('#driveGuide [data-begin]')
  await arrived()
  const car=await pos()
  console.log(text,JSON.stringify(car))
  if(!car.car||Math.hypot(lane.x-car.x,lane.n-car.n)>20){process.exitCode=1;await shot('problem'+i)}
  else if(process.env.ALL==='1')await shot('start'+i)
  if(car.car){await click('#useNearby');await wait(()=>!cityQA.play.drive.active)}
  await click('#exitFoot');await wait(()=>!cityQA.play.foot.active)
 }
 assert.equal(p.errors.length,0)
 console.log('entry',width,height,'errors',process.exitCode||0)
}finally{await browser.close()}
