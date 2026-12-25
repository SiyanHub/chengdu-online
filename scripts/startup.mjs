/** Inspect the actual first visible frame and asynchronous shader timeline. */
import {setup,openBrowser,app,target,pause} from './shots.mjs'
import {writeFileSync} from 'node:fs'
const [name='opening',query='spot=0&hour=gold',w='1230',h='740']=process.argv.slice(2)
const browser=await openBrowser()
try{
 const p=await setup(browser,+w,+h)
 await p.addInitScript(()=>{
  let f=window.framesSeen=[]
  const o=new PerformanceObserver(entries=>{for(let q of entries.getEntries())f.push([q.name,Math.round(q.startTime)])})
  o.observe({type:'mark'})
  const ts=()=>Math.round(performance.now())
  let start=0,previous=0
  function watch(){
   const q=window.cityQA
   if(q){
    const now=ts(),n=q.renderer.info.render
    if(!start||now-previous>300||(q.ready&&!window.stopped)){
     f.push([now,n.calls,Math.round(n.triangles/1000),q.tiles.busy,q.tiles.jobs.length,q.report.places,!!document.querySelector('#startup').hidden,!!document.querySelector('#refining')?.hidden])
     previous=now
     if(!start)start=previous
     if(q.ready){window.stopped=true;return}
    }
   }
   requestAnimationFrame(watch)
  }
  requestAnimationFrame(watch)
 })
 await p.goto(app+'?qa&'+query,{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA&&document.getElementById('startup').hidden,null,{timeout:90000})
 const save=async n=>{
  const record=await p.evaluate(()=>[Math.round(performance.now()),cityQA.report,!!document.querySelector('#refining')?.hidden,cityQA.ready])
  await p.screenshot({path:target+'/'+name+n+'.jpg',quality:93})
  console.log(n,record[0],record[1].draws,record[1].triangles,record[2],record[3])
 }
 await save('-begin')
 await pause(2400)
 await save('-mid')
 await p.waitForFunction(()=>cityQA.ready,null,{timeout:99000})
 await save('-end')
 const info=await p.evaluate(()=>({timeline:framesSeen,report:cityQA.report}))
 console.log(info.timeline.filter(x=>typeof x[0]==='string'),p.errors)
 writeFileSync(target+'/'+name+'.json',JSON.stringify(info,null,1))
 if(p.errors.length||info.report.errors.length)process.exitCode=1
}finally{await browser.close()}
