/** Fixed camera walks through both products. For the portable product use
 * .venv/Scripts/python.exe scripts/check_demo.py visitors-views.mjs jinli home
 * Default SOURCE=1 substitutes an in-memory esbuild of the current entry.
 * Use SOURCE=0 to exercise the JavaScript served by the packaged build. */
import {openBrowser,setup} from './shots.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
import {strict as assert} from 'node:assert'

const {VIEWER:arcade,W=1380,H=824,AA=2,SOURCE=1,SNAP=1,WAIT=960,HH='day',CHECK=1,RUN=arcade?'stage':'city'}=process.env
const base=arcade||'http://127.0.0.1:18763/'
const frames={
 wuhou:[-1573.96,-1409.24,-Math.atan(.047),-1467,-1442],
 kuanzhai:[-1000.23848,652.37948,-27.4*Math.PI/180,-1184,704],
 daci:[1693.02,-393.17,-27.4*Math.PI/180,1728,-448],
 town:[25211,-2199,0,25168,-2208],
 home:[10218,18115.25,-Math.atan2(22.79,225.41),10240,18176]
}
const poses={
 jinli:['wuhou',54.16,18.62,359.3,2,.172,68],
 stall:['wuhou',53.73,21.934,41,0,.173,63],
 market:['wuhou',54.63,29.65,347.5,2,.172,69],
 court:['wuhou',-1.061,15,1,1,.176,69],
 gate:['wuhou',-2.752,-16.2,10.6,3,.176,64],
 kuan:['kuanzhai',-11.16,.137,270,4,.16,67],
 lane:['kuanzhai',-115.73,1.17,272,4,.176,67],
 gallery:['kuanzhai',-16.9,13.69,0,1,.16,67],
 town:['town',12.677,-19.633,264,4,.221,67],
 shops:['town',-54.33,-9.41,264,3,.221,66],
 arch:['town',383.72,-11.86,284.8,3,.19,68],
 temple:['daci',-1.31,-49.421,0,3.22,.183,68],
 pond:['daci',-18.12,-81.24,84.17,4,.183,65],
 mall:['daci',2.891,-159.68,0,2.36,.184,67],
 shopfront:['daci',109.871,-129.532,179,3,.184,66],
 home:['home',.211,11.864,1.8,4.2,1.01,68],
 green:['home',51.08,66.8,345,4,1.01,66],
 gatehouse:['home',.04,1.89,0,7,1.01,65]
}
function position(query){
 const [name,...values]=query.split(',')
 const [site,u,v,d,p,h,f]=poses[name]||[values.shift(),...values.map(Number)]
 const [x,n,a,b,c]=frames[site]
 const walk=[x+u*Math.cos(a)-v*Math.sin(a)-(arcade?b:0),n+u*Math.sin(a)+v*Math.cos(a)-(arcade?c:0),
  d-a*180/Math.PI,p,h,f]
 return {name,site,district:site==='wuhou'?'jinli':site,walk:walk.map(t=>+t.toFixed(4))}
}
let bundle
if(+SOURCE){
 const result=await build({entryPoints:[arcade?'demo/main.mjs':'viewer/next/main.js'],bundle:true,format:'esm',target:'es2022',write:false,
  define:arcade?{CHENGDU_ARCADE:'true',HAS_WASM:'true',STAGE_THUMBS:'[]'}:{}})
 bundle=result.outputFiles[0].text
}
if(!/^[a-z0-9-]+$/i.test(RUN))throw Error('Bad test id')
const browser=await openBrowser()
try{
 const page=await setup(browser,+W,+H)
 if(bundle)await page.route('**/app.js*',r=>r.fulfill({contentType:'text/javascript',body:bundle}))
 const list=process.argv.slice(2)
 if(!list.length)list.push('jinli','town','kuan','temple','mall','home')
 let previous=null
 for(const label of list){
  const {site,district,walk,name}=position(label)
  assert(/^[a-z0-9-]+$/i.test(name)&&walk.every(Number.isFinite))
  if(!previous||arcade&&previous!==district){
   const query=new URLSearchParams({qa:1,walk:walk.join(','),walkers:1,traffic:0,aa:AA,hour:HH})
   if(arcade)query.set('district',district)
   await page.goto(base+'?'+query,{waitUntil:'domcontentloaded'})
   await page.addStyleTag({content:'body > :not(#space) { visibility:hidden !important }'})
   previous=district
  }else await page.evaluate(w=>{
   if(cityQA.foot.active)cityQA.foot.stop(false)
   cityQA.foot.start(w)
  },walk)
  await page.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play?.host.photoReady!==false,null,{timeout:87000})
  await page.waitForFunction(()=>cityQA.play?.visitors?.stats?.count>0,null,{timeout:8200}).catch(()=>{})
  await page.waitForTimeout(+WAIT)
  const info=await page.evaluate(()=>{
   const {play,foot,report,camera,renderer}=cityQA
   const {visitors:v,walkers:w}=play
   const group=v.render?.actors
   const totals=group?.children.filter(m=>m.count>0).map(m=>[m.name,m.count])
   const visible=v.people.filter(p=>p.alpha>.8)
   const distances=visible.map((p,i)=>Math.min(999,...visible.slice(i+1).map(q=>Math.hypot(q.x-p.x,q.y-p.y,q.z-p.z))))
   const nearest=visible.filter(p=>p.distance<16).map(p=>[p.style,+(p.x-foot.eye.x).toFixed(2),+(foot.eye.z-p.z).toFixed(2),+(p.yaw*180/Math.PI).toFixed(1)])
   return {ready:play.host.photoReady,camera:foot.coords,shift:foot.adjusted,errors:report.errors,
    stage:cityQA.district,stats:v.stats,locals:w.people.length,clear:Math.min(...distances),visible:visible.length,
    totals,nearest,time:v.age,draws:renderer.info.render.calls}
  })
  console.log(label,JSON.stringify(info))
  if(info.errors.length||page.errors.length||!info.stats.count||!info.stats.triangles||
     info.stats.draws>13||info.stats.count>info.stats.limit||info.shift>.47||info.clear<.66)process.exitCode=2
  if(+SNAP){
   fs.mkdirSync('checks/visitors',{recursive:true})
   await page.screenshot({path:'checks/visitors/'+RUN+'-'+name+'.jpg',quality:95})
  }
 }
 if(+CHECK){
  const events=await page.evaluate(async()=>{
   const {play,foot}=cityQA,v=play.visitors
   const frames=n=>new Promise(r=>{function step(){if(--n<=0)r();else requestAnimationFrame(step)}requestAnimationFrame(step)})
   const states=[]
   const record=()=>states.push([v.enabled,v.moving,v.people.length,v.stats.draws])
   const toggle=document.getElementById('walkers')
   toggle.click();await frames(3);record()
   toggle.click();await frames(17);record()
   document.body.classList.add('framing');await frames(3);record()
   document.body.classList.remove('framing');await frames(19);record()
   return states
  })
  console.log('activity',JSON.stringify(events))
  if(events.some(([enabled,moving,count,draws],i)=>i%2?!enabled||!moving||!count||!draws:moving||count||draws))process.exitCode=2
 }
 assert.equal(page.errors.length,0)
}finally{await browser.close()}
