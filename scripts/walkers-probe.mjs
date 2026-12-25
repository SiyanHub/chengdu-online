/** In-memory Playwright replay with the terrain, street and place meshes from
 * the running service. Examples in PowerShell, from the project root:
 *   $env:MODE='audit'; $env:TRAFFIC=1; node scripts/walkers-probe.mjs
 *   $env:MODE='greet'; node scripts/walkers-probe.mjs jinli
 *   $env:MOBILE=1; $env:W=390; $env:H=844; node scripts/walkers-probe.mjs jinli
 *   $env:MODE='walk'; node scripts/walkers-probe.mjs jinli kuan east
 */
import {openBrowser,setup} from './shots.mjs'
import {build} from 'esbuild'
import fs from 'node:fs'
import {landings} from '../viewer/next/landings.mjs'
const {VIEWER='http://127.0.0.1:18763/candidate.html',W=1120,H=675,MOBILE=0,MODE='audit',TRAFFIC=0,HOUR='day',SNAP=0}=process.env
const points={east:landings[8],kuan:landings[6],chunxi:landings[0],yulin:landings[68],shrine:landings[7],
 jinli:[-1518.069,-1379.693,359.69,5,.17,63],tea:[-1106.096,712.405,27.4,-12,.3,66],
 gate:[-1510.901,-1407.401,329.15,16,-.03,66],ride:[-588.754,-3097.705,38.37,-12,.1,68],
 eastPlaza:landings[75],river:landings[2],bridge:landings[5]}
const args=process.argv.slice(2)
const labels=args.length?args:Object.keys(points)
const b=await openBrowser()
try{
 const page=await setup(+MOBILE?{newPage:opts=>b.newPage({...opts,hasTouch:true,isMobile:true})}:b,+W,+H)
 const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false,plugins:[{
  name:'walkers-probe',setup(api){
   api.onLoad({filter:/[\\/]main\.js$/},({path})=>({contents:fs.readFileSync(path,'utf8')+
    "\nimport * as wp from './walkersPaths.mjs';import * as wg from './walknet.mjs';import * as wo from './solids.mjs';import * as nav from './walkersNav.mjs';window.testPaths={...wp,...wg,...wo,...nav}\n"}))
  }
 }]})
 await page.route(/\/(app|candidate)\.js(\?.*)?$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 let boot=true
 for(const label of labels){
  const [name,...v]=label.split(','),pose=v.length?v.map(Number):points[name]||landings[+name]
  if(!pose)throw Error('No named pose '+label)
  if(boot){
   const p=new URLSearchParams({qa:1,aa:1,walk:pose.join(','),hour:HOUR,walkers:MODE==='survey'?0:1,traffic:TRAFFIC})
   if(MODE==='survey')p.set('clean',1)
   await page.goto(VIEWER+'?'+p,{waitUntil:'domcontentloaded'});boot=false
  }else{
   await page.evaluate(p=>{cityQA.foot.stop(false);cityQA.play.host.travel(p,'城市漫步')},pose)
  }
  await page.waitForFunction(()=>window.cityQA?.foot?.active&&!cityQA.foot.pending,null,{timeout:120000})
  if(['live','greet','audit','walk','quiet'].includes(MODE)){
   await page.waitForFunction(()=>cityQA.play.host.photoReady&&cityQA.play.walkers.runtime?.info?.plans>0,null,{timeout:120000})
   if(MODE==='walk'){
    await page.waitForTimeout(1000)
    await page.keyboard.down('Shift')
    await page.keyboard.down('w')
    await page.waitForFunction(()=>cityQA.foot.distance>27,null,{timeout:25000})
    await page.keyboard.up('w')
    await page.keyboard.up('Shift')
    await page.waitForTimeout(1420)
    console.log('walk',name,await page.evaluate(()=>({distance:cityQA.foot.distance,pose:cityQA.foot.coords})))
   }
   if(MODE==='greet'){
    if(+MOBILE){
     await page.waitForFunction(()=>cityQA.play.walkers.people.some(p=>p.distance<3.04&&p.alpha>.94),null,{timeout:20000})
     await page.evaluate(()=>{
      const f=cityQA.foot,p=cityQA.play.walkers.people.find(p=>p.distance<3.04&&p.alpha>.94)
      f.yaw=Math.atan2(p.x-f.eye.x,f.eye.z-p.z)-.203
     })
    }
    await page.evaluate(()=>{cityQA.foot.up=-.17;cityQA.foot.face()})
    await page.waitForFunction(()=>{const p=cityQA.play;return p.action?.owner===p.walkers&&!p.button.hidden},null,{timeout:18000})
    const before=await page.evaluate(()=>cityQA.foot.coords)
    if(+MOBILE)await page.locator('#useNearby').tap({timeout:4000})
    else await page.keyboard.press('f')
    await page.waitForFunction(()=>cityQA.play.events.some(e=>e.type==='greet'),null,{timeout:3600})
    await page.waitForTimeout(831)
    const after=await page.evaluate(()=>({coords:cityQA.foot.coords,events:cityQA.play.events,actor:cityQA.play.walkers.people.find(p=>p.greet>0)?.style}))
    console.log('greeting',JSON.stringify(after))
    if(JSON.stringify(before)!==JSON.stringify(after.coords)||after.actor===undefined)throw Error('greeting failed')
   }else await page.waitForTimeout(2080)
   const live=await page.evaluate(()=>{
    const w=cityQA.play.walkers
    return {stats:w.runtime.info,draws:w.runtime.render.info,n:w.people.length,events:cityQA.report.errors,
     styles:w.people.map(p=>p.style),cars:cityQA.play.traffic?.cars?.length}
   })
   console.log(name,JSON.stringify(live))
   if((MODE==='quiet'?live.n!==0:!live.n)||live.events.length)process.exitCode=2
   if(+SNAP||MODE==='live'||MODE==='greet')await page.screenshot({path:'checks/v2/walkers-'+name+(MODE==='greet'?'-greet':'')+(+MOBILE?'-m':'')+'.jpg',quality:94,timeout:60000})
   if(MODE==='audit'){
    const report=await page.evaluate(()=>{
     const h=cityQA.play.host,w=cityQA.play.walkers,flow=w.runtime,f=h.foot
     const {x,z}=f.eye,assertions=[],timings=[]
     // This independent, full neighbourhood query deliberately includes
     // geometry that the production corridor filter should have discarded.
     const all=testPaths.worldMeshes(h.tiles,h.streets,h.sport,x,z,39)
     const grid=new testPaths.WalkGrid(all,x,f.floor,z,38,3.1,4.8)
     const solid=new testPaths.Obstacles(h,x,z,40)
     let count=0,road=0,clip=0,step=0,objects=0,peak=0,contacts=0,maxJump=0,car=0
     for(let j=0;j<780;j++){
      if(cityQA.play.traffic.enabled)cityQA.play.traffic.tick(.04,cityQA.play.drive)
      const start=performance.now()
      w.tick(.04,cityQA.play.drive)
      timings.push(performance.now()-start)
      peak=Math.max(peak,w.people.length)
      for(const p of w.people){
       if(p.retiring||p.opacity<.9)continue
       maxJump=Math.max(maxJump,Math.hypot(p.vx,p.vz)*.04)
       if(j%4)continue
       const {x,y,z}=p
       count++
       const wrong=testPaths.trafficSurface(flow.area.roads,x,z,y)
       const blocked=!grid.clear(x,z,y,.21)
       const floor=grid.floor(x,z,y-.19,y+.22,false,f.mask)
       const gap=!floor||Math.abs(floor.y-y)>.092
       const overlap=solid.overlaps(x,z,y+.32,y+1.827,.212)
       if(cityQA.play.traffic.overlaps(x,z,y,.19))car++
       if(wrong)road++
       if(blocked)clip++
       if(gap)step++
       if(overlap)objects++
       if(w.people.some(q=>q!==p&&q.alpha>.8&&Math.hypot(q.x-x,q.z-z)<.44))contacts++
       if((wrong||blocked||gap||overlap)&&assertions.length<3)
        assertions.push([p.route.kind,...[x,y,z].map(v=>+v.toFixed(3)),wrong,blocked,gap,overlap])
      }
     }
     timings.sort((a,b)=>a-b)
     const enabled=w.enabled
     const box=document.querySelector('#walkers')
     box.click()
     const cleared=!w.enabled&&w.people.length===0&&!flow.render.actors.visible&&w.probe()===null
     box.click()
     return {enabled,cleared,count,road,clip,step,objects,peak,contacts,car,maxJump,assertions,p95:timings[Math.floor(.95*timings.length)],
      mean:timings.reduce((a,x)=>a+x,0)/timings.length}
    })
    console.log('audit',name,JSON.stringify(report))
    if(!report.cleared||!report.enabled||report.road+report.clip+report.objects+report.step+report.contacts+report.car>0||report.peak>(+MOBILE?7:13)||report.maxJump>.11)process.exitCode=2
   }
  }else if(MODE==='survey'){
   const state=await page.evaluate(()=>{
    const h=cityQA.play.host,f=h.foot,{x,z}=f.eye
    const gen=testPaths.survey(h,x,z,f.floor,34),times=[],start=performance.now()
    let item
    do{const t=performance.now();item=gen.next();times.push(performance.now()-t)}while(!item.done)
    const {paths,faces,routes}=item.value,ms=performance.now()-start
    const out=routes.reduce((o,t)=>{(o[t.kind]??=[]).push(Math.round(t.length));return o},{})
    return {faces,paths,routes:out,ms:Math.round(ms*100)/100,longest:times.sort((a,b)=>b-a).slice(0,5).map(x=>+x.toFixed(2))}
   })
   console.log(name,JSON.stringify(state))
  }else throw Error('Unknown mode '+MODE)
 }
 if(page.errors.length)process.exitCode=2
}finally{await b.close()}
