/** Interleave two render paths on the same GPU, scene and camera. */
import {setup,openBrowser,app,target} from './shots.mjs'
import {writeFileSync} from 'node:fs'
const [name='pace',...cases]=process.argv.slice(2)
const browser=await openBrowser()
const results=[]
try{
 const p=await setup(browser,+(process.env.W||1360),+(process.env.H||768))
 for(const query of cases.length?cases:['spot=0&hour=gold','spot=78&hour=night&walk','play=drive&route=0']){
  await p.goto(app+'?qa&'+query,{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:130000})
  const o=await p.evaluate(async()=>{
   const q=cityQA,pass=q.pass,old=pass.render
   const step=()=>new Promise(r=>requestAnimationFrame(r))
   let variant=0
   pass.render=function(idx=-1,motion){return old.call(pass,idx,variant===1)}
   const samples=[[],[]]
   for(const mode of [1,0,0,1,0,1]){
    variant=mode
    for(let i=0;i<9;i++){q.wake();await step()}
    let start=await step(),t=start
    while(t-start<1800){
     q.wake()
     const n=await step()
     samples[mode].push(n-t)
     t=n
    }
   }
   pass.render=old;q.wake()
   return samples.map(a=>{
    a.sort((a,b)=>a-b)
    return {n:a.length,fps:+(1000*a.length/a.reduce((a,b)=>a+b)).toFixed(1),p50:+a[Math.floor(a.length*.50)].toFixed(1),p95:+a[Math.floor(a.length*.95)].toFixed(1)}
   })
  })
  console.log(query,'normal/quick',JSON.stringify(o))
  results.push({query,o})
  if(p.errors.length)process.exitCode=1
 }
}finally{writeFileSync(target+'/'+name+'.json',JSON.stringify(results));await browser.close()}