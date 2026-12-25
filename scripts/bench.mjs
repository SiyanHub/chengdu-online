/** Measure actual document, scene, first usable frame and full streaming, including cold shaders. */
import {setup,openBrowser,app,ready,target,pause} from './shots.mjs'
import {writeFileSync} from 'node:fs'
const [prefix='bench',...args]=process.argv.slice(2)
const browser=await openBrowser()
const runs=[]
try{
 for(const [n,query]of (args.length?args:['spot=0&hour=gold']).entries()){
  const w=Number(process.env.W||1340),h=Number(process.env.H||761)
  const page=await setup(browser,w,h)
  await page.addInitScript(()=>{
   performance.setResourceTimingBufferSize(3000)
   const times=window.benchmark={tasks:[],record:{}}
   if(PerformanceObserver.supportedEntryTypes.includes('longtask'))new PerformanceObserver(v=>{
    for(const i of v.getEntries())if(i.duration>=80)times.tasks.push([Math.round(i.startTime),Math.round(i.duration)])
   }).observe({type:'longtask',buffered:true})
   const time=k=>{if(!(k in times.record))times.record[k]=Math.round(performance.now())}
   document.addEventListener('DOMContentLoaded',()=>time('dom'))
   function sample(){
    const q=window.cityQA,s=document.getElementById('startup')
    if(document.querySelector('#space canvas'))time('canvas')
    if(q){
     time('controls')
     if(q.renderer.info.render.calls)time('submitted')
     if(q.tiles.tiles.size)time('chunk')
     if(q.arch.total)time('facades')
     if(!q.tiles.busy&&!q.tiles.jobs.length)time('tiles')
     if(s&&s.style.opacity==='0')time('interactive')
     if(s?.hidden)time('splashEnd')
     if(q.ready&&s?.hidden){time('settled');return}
    }
    requestAnimationFrame(sample)
   }
   requestAnimationFrame(sample)
  })
  const start=performance.now()
  await page.goto(app+'?qa&'+query,{waitUntil:'domcontentloaded'})
  await page.waitForFunction(()=>window.benchmark?.record.settled!==undefined,undefined,{timeout:90000})
  const detail=await page.evaluate(()=>{
   const resources=performance.getEntriesByType('resource'),keep=resources.filter(r=>r.transferSize>500000||r.name.includes('.wasm')||r.name.includes('/engine/'))
   const largest=keep.sort((a,b)=>b.transferSize-a.transferSize).slice(0,30)
   const graph=largest.map(r=>[r.name.split(location.origin).pop(),Math.round(r.transferSize/1024),Math.round(r.startTime),Math.round(r.duration)])
   const sizes=resources.reduce((obj,r)=>{obj.count++;obj.bytes+=r.transferSize;return obj},{bytes:0,count:0})
   const images=performance.getEntriesByType('paint').map(r=>[r.name,r.startTime])
   return {...window.benchmark,core:window.cityCore,engine:document.documentElement.dataset.engine,graph,sizes,images,report:cityQA.report,heapMB:Math.round(performance.memory.usedJSHeapSize/1048576)}
  })
  console.log(n,query,detail.engine,JSON.stringify(detail.record),Math.round(performance.now()-start),'ms',detail.heapMB+'MiB',JSON.stringify(detail.sizes),JSON.stringify(detail.core))
  if(process.env.SNAP!=='0')await page.screenshot({path:target+'/'+prefix+n+'.jpg',quality:95})
  runs.push({query,...detail,errors:page.errors})
  await page.close()
  if(detail.report.errors.length||page.errors.length||(!query.includes('compat')&&process.env.RUST&&detail.engine!=='rust-201'))process.exitCode=1
 }
}finally{
 writeFileSync(target+'/'+prefix+'.json',JSON.stringify(runs,null,1))
 await browser.close()
}