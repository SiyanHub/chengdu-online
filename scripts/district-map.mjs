import {sceneIds,destinations} from './district-list.mjs'
import {app,target,openBrowser,setup,pause} from './shots.mjs'
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
const touch=process.env.MOBILE==='1',brief=process.env.SHORT==='1'
const W=Number(process.env.W||(touch?390:1440)),H=Number(process.env.H||(touch?844:853))
const ids=process.argv.slice(2),tag=(touch?'tap-':'pc-')+W
const browser=await openBrowser(),report=[]
try{
 for(const district of (ids.length?ids:sceneIds)){
  const p=await setup(browser,W,H,{isMobile:touch,hasTouch:touch})
  const el=s=>p.locator(s).first(),tap=s=>touch?el(s).tap({timeout:6500}):el(s).click({timeout:6500})
  const wait=(f,t=32000)=>p.waitForFunction(f,null,{timeout:t})
  const grab=async suffix=>{
   await pause(282)
   await p.screenshot({path:target+'/map-'+tag+'-'+district+'-'+suffix+'.jpg',quality:94})
  }
  const open=async()=>{
   await wait(()=>window.cityQA?.guide.visible&&cityQA.guide.map.paper&&document.getElementById('stageLoading').hidden)
   await pause(215)
   assert.equal(await p.evaluate(()=>document.body.scrollWidth>innerWidth||document.getElementById('districtGuide').scrollWidth>document.getElementById('districtGuide').clientWidth),false)
  }
  await p.goto(app+'?district='+district+'&qa=1&aa=1&walkers=0&traffic=0',{waitUntil:'domcontentloaded'})
  await wait(()=>window.cityQA?.ready,75000)
  await grab('free')
  if(touch)await tap('#stageMap')
  else await p.keyboard.press('KeyN')
  await open()
  const start=await p.evaluate(()=>{
   const {guide,spots,district}=cityQA,{map}=guide
   return {district,selected:guide.choice.title,spots:spots.length,illustration:[map.paper.canvas.width,map.paper.canvas.height],sha:document.documentElement.dataset.engine}
  })
  assert.equal(start.spots,destinations.find(s=>s.id===district).views)
  console.log(start.district,start.illustration,start.spots,start.sha)
  await grab('map')
  if(brief){await p.close();continue}
  await tap('#stagePlus')
  await wait(()=>cityQA.guide.map.scale>cityQA.guide.map.base*1.25)
  await tap('#stageHome')
  await wait(()=>cityQA.guide.map.scale===cityQA.guide.map.base)
  const idx={jinli:2,east:2,home:3,town:6,daci:2,kuanzhai:4,nature:5,resblock24:2,resblockflamenco:2}[district]??1
  await tap('[data-stop="'+idx+'"]')
  await grab('place')
  await tap('#stageGo')
  await wait(()=>!cityQA.guide.visible&&cityQA.foot.active&&!cityQA.foot.pending)
  await pause(450)
  const walk=await p.evaluate(i=>{
   const a=cityQA.spots[i][4],f=cityQA.foot
   return {where:cityQA.spots[i][0],delta:Math.hypot(f.eye.x-a[0],f.eye.z+a[1]),kind:f.stats?.kind,action:cityQA.play.probe()?.label}
  },idx)
  console.log('walk',walk)
  assert.ok(walk.delta<1.75)
  await grab('walking')
  await tap('#stageMap')
  await open()
  const xy=await p.evaluate(()=>{
   const {map,host}=cityQA.guide
   const q=host.wayfinding.edges[0]
   const r=map.canvas.getBoundingClientRect()
   return [r.x+map.x(q.x+q.a*q.d*.73),r.y+map.z(q.z+q.b*q.d*.73),q.name]
  })
  if(touch)await p.touchscreen.tap(xy[0],xy[1]);else await p.mouse.click(xy[0],xy[1])
  await pause(235)
  await grab('road')
  const road=await p.evaluate(()=>[cityQA.guide.choice.title,cityQA.guide.choice.road.name,cityQA.guide.choice.index])
  console.log('pick',xy,road)
  assert.equal(road[1],xy[2])
  await tap('#stageCar')
  await wait(()=>!cityQA.guide.visible&&cityQA.foot.active&&!cityQA.foot.pending&&cityQA.guide.pending===null)
  await pause(735)
  await grab('car')
  const trip=await p.evaluate(()=>{
   const {play,foot,guide}=cityQA,d=play.drive
   return {ok:d.active,road:guide.choice.road.name,key:d.car?.key,ground:d.car?.ground,y:foot.floor,delta:d.active?Math.hypot(guide.choice.road.x-d.car.x,guide.choice.road.n+d.car.z):null,reason:document.getElementById('status').textContent}
  })
  console.log('trip',trip)
  assert.equal(trip.ok,true)
  assert.equal(trip.ground,5)
  assert.ok(trip.delta<16)
  await tap('#stageRoute')
  await open()
  await tap('#stageClose')
  await wait(()=>cityQA.play.drive.active&&!cityQA.guide.visible)
  assert.deepEqual(p.errors,[])
  report.push({start,walk,trip})
  await p.close()
 }
 writeFileSync(target+'/map-'+tag+'.json',JSON.stringify(report,null,2))
}finally{await browser.close()}
