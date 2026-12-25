/** Measure actual input-to-frame cadence while flying and walking, then await idle supersampling. */
import {setup,openBrowser,app,ready,target} from './shots.mjs'
import {writeFileSync} from 'node:fs'
const [prefix='motion',...queries]=process.argv.slice(2)
const browser=await openBrowser(),runs=[]
try{
 const w=+(process.env.W||1360),h=+(process.env.H||768)
 const page=await setup(browser,w,h)
 for(const [i,query]of (queries.length?queries:['spot=0&hour=gold','spot=78&hour=night&walk','play=drive&route=0']).entries()){
  await page.goto(app+'?qa=1&'+query,{waitUntil:'domcontentloaded'})
  await page.waitForFunction(()=>window.cityQA?.ready,null,{timeout:150000})
  if(query.includes('drive')){
   await page.keyboard.press('f')
   await page.waitForFunction(()=>cityQA.play.drive.active,null,{timeout:5500})
   await page.waitForTimeout(850)
  }
  await page.evaluate(()=>{
   window.movement=[]
   const r=cityQA.renderer,g=r.getContext(),d=g.getExtension('WEBGL_debug_renderer_info')
   window.hw=d?g.getParameter(d.UNMASKED_RENDERER_WEBGL):'WebGL2'
   window.sampling=true
   let last=0
   function loop(t){
    if(!window.sampling)return
    const m=cityQA.pass,rt=m.moving?m.quick:m.sceneRT
    if(last)movement.push([+(t-last).toFixed(1),r.info.render.calls,Math.round(r.info.render.triangles/1000),rt?.width,rt?.height,!!m.moving,cityQA.camera.position.toArray()])
    last=t
    requestAnimationFrame(loop)
   }
   requestAnimationFrame(loop)
  })
  await page.keyboard.down('w')
  await page.waitForTimeout(4300)
  await page.keyboard.up('w')
  const records=await page.evaluate(()=>{window.sampling=false;return{gpu:window.hw,movement}})
  if(query.includes('drive')){
   await page.keyboard.down('Space')
   await page.waitForTimeout(800)
   await page.keyboard.up('Space')
  }
  if(!query.includes('drive'))await ready(page,115)
  const frames=records.movement.slice(3)
  const times=frames.map(f=>f[0]).sort((a,b)=>a-b),at=n=>times[Math.round((times.length-1)*n)]
  const metrics={frames:times.length,fps:+(1000*times.length/times.reduce((a,b)=>a+b,0)).toFixed(2),p50:at(.50),p95:at(.95),long:times.filter(t=>t>50).length,final:frames.at(-1)}
  console.log(query,records.gpu,JSON.stringify(metrics))
  runs.push({query,metrics,records,report:await page.evaluate(()=>cityQA.report)})
  if(!Number.isFinite(metrics.fps)||frames.length<3||page.errors.length)process.exitCode=1
  if(process.env.SNAP==='1')await page.screenshot({path:target+'/'+prefix+i+'.jpg',quality:94})
 }
}finally{
 writeFileSync(target+'/'+prefix+'.json',JSON.stringify(runs))
 await browser.close()
}