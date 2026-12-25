import {openBrowser,setup,pause,ready,app,target} from './shots.mjs'
import fs from 'node:fs'
const browser=await openBrowser()
const data=[]
try{
 const page=await setup(browser,1320,780)
 await page.addInitScript(()=>{
  globalThis.audit={gpu:[],runs:[],press:0,release:0,anim:[],frame:0,time:0}
  const gl=WebGL2RenderingContext.prototype
  const create=gl.shaderSource,attach=gl.attachShader,log=gl.getProgramInfoLog
  const shaders=new WeakMap,groups=new WeakMap
  gl.shaderSource=function(s,source){
   shaders.set(s,[source.length,source.match(/#define SHADER_NAME +([^\n]+)/)?.[1],['shopRoom','vSuite','vFamily','uField','vLane','uCourt','vAnchor','vPlace','uMirrorMode','vLumen','mask','focal','vFilm','uRubber','vUV'].filter(w=>source.includes(w)).join(',')])
   return create.call(this,s,source)
  }
  gl.attachShader=function(p,s){
   groups.set(p,[...(groups.get(p)||[]),shaders.get(s)])
   return attach.call(this,p,s)
  }
  gl.getProgramInfoLog=function(p){
   const a=performance.now()
   const info=log.call(this,p)
   const end=performance.now()
   audit.gpu.push([Math.round(a),Math.round(end-a),groups.get(p)])
   return info
  }
  for(const [ev,k] of [['pointerdown','press'],['pointerup','release'],['click','click']]){
   addEventListener(ev,e=>{
    if(e.target.closest?.('.doorList button')){
     audit[k]=performance.now()
     if(k==='click'){
      queueMicrotask(()=>audit.task=performance.now())
      requestAnimationFrame(()=>{audit.frame=performance.now()})
      setTimeout(()=>audit.after=performance.now(),0)
     }
    }
   },true)
  }
  const obs=new PerformanceObserver(seq=>audit.runs.push(...seq.getEntries().map(e=>[e.startTime,e.duration])))
  obs.observe({type:'longtask',buffered:true})
 })
 await page.goto(app+'?qa&shop=n12770373136&hour=night&aa=3',{waitUntil:'domcontentloaded'})
 await ready(page,575)
 await page.mouse.click(665,367)
 await pause(289)
 await page.locator('.doorList>summary').click()
 const buttons=page.locator('.doorList>div>button')
 const n=await buttons.count()
 const perf=process.env.PROFILE_CLICK?await page.context().newCDPSession(page):null
 if(perf){
  await perf.send('Profiler.enable')
  await perf.send('Profiler.setSamplingInterval',{interval:2500})
 }
 for(let i=0;i<n;i++){
  if(i){
   await page.mouse.click(661,337)
   await pause(387)
   if(await page.locator('.doorList').count()===0)break
   await page.locator('.doorList>summary').click()
  }
  await pause(338)
  if(i===0&&perf)await perf.send('Profiler.start')
  const before=await page.evaluate(()=>audit.time=performance.now())
  await buttons.nth(i).click({timeout:30000})
  await pause(478)
  await ready(page,189)
  if(i===0&&perf){
   const {profile}=await perf.send('Profiler.stop')
   const name=({callFrame:f})=>f.functionName+':'+(f.url?.split('/').pop()||'native')+':'+f.lineNumber+':'+f.columnNumber
   const ps=new Map
   for(const node of profile.nodes)for(const id of node.children||[])ps.set(id,node)
   let summary=profile.nodes.slice().sort((a,b)=>b.hitCount-a.hitCount).slice(0,20).map(o=>{
    let up=[],p=ps.get(o.id)
    while(p){up.push(name(p));p=ps.get(p.id)}
    return [name(o),o.hitCount,up.slice(0,14)]
   })
   fs.writeFileSync('cache/shop.profile.json',JSON.stringify({summary,profile}))
   console.log(summary.slice(0,4).map(s=>s.slice(0,2)))
  }
  const state=await page.evaluate(()=>({title:document.getElementById('walkSpot').textContent,start:cityQA.foot.lastStats,frames:audit,items:cityQA.report.shops,tris:cityQA.report.triangles,errors:cityQA.tiles.errors,time:performance.now()}))
  const r=state.frames
  delete state.frames
  if(i===0)console.log(JSON.stringify(r.gpu.filter(([t,v])=>v>20||t>=before)))
  const event=['press','click','task','frame','after'].map(k=>Math.round(r[k]-before))
  const long=r.runs.filter(a=>a[0]>=before-50).map(a=>a.map(Math.round))
  console.log(state.title,event,long,Math.round(state.time-before))
  data.push({...state,event,long})
  await page.screenshot({path:target+'/dive'+i+'.jpg',quality:91})
 }
 if(page.errors.length||data.some(v=>v.errors.length)||data.length!==n||n!==5)process.exitCode=1
}finally{
 await browser.close()
 fs.writeFileSync(target+'/dive.json',JSON.stringify(data,null,2))
}