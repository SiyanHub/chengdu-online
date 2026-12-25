import {app,setup,openBrowser,ready,target} from './shots.mjs'
import fs from 'node:fs'
const b=await openBrowser()
let results=[]
try{
 const page=await setup(b,1376,854),m=page.mouse,k=page.keyboard
 await page.goto(app+'?qa=1&aa=2&spot=0')
 const shoot=async n=>page.screenshot({path:target+'/enter-'+n+'.jpg',quality:92})
 const wait=async()=>ready(page,260)
 await wait();await shoot('start')
 for(const [id,mode] of (process.env.QUICK?[[0,'wall'],[5,'bridge']]:[[0,'street'],[0,'wall'],[5,'bridge'],[1,'street'],[60,'street']])){
  if(id)await page.evaluate(id=>cityQA.visit(id,0),id)
  await wait()
  if(id===1)await k.press('p')
  else await page.locator('#chooseStreet').click()
  await page.evaluate(()=>cityQA.foot.wayfinding.locate())
  const rec=await page.evaluate(mode=>{
   const t=cityQA.landing,seen={}
   let best=null,score=Infinity
   const start=performance.now()
   for(let j=0;j<13;j++)for(let i=0;i<18;i++){
    const x=172+59*i,y=226+39*j,here=t.position({clientX:x,clientY:y})
    if(!here.coords)continue
    const name=here.hit.object.name
    const role=here.water?'water':here.wall?'wall':here.bridge||name==='Anshun_Bridge'?'bridge':here.title?'street':'other'
    seen[role]=(seen[role]||0)+1
    if(role!==mode)continue
    const d=Math.hypot(x-innerWidth*.5,y-innerHeight*.553)+Math.min(500,here.hit.distance)*.19
    if(d>=score)continue
    best={x,y,coords:here.coords,label:here.label,note:here.note,name,distance:here.hit.distance,point:here.point.toArray()};score=d
   }
   return {best,seen,ms:performance.now()-start}
  },mode)
  const row={id,mode,...rec}
  results.push(row);console.log(id,mode,rec.seen,Math.round(rec.ms),rec.best?.coords)
  if(!rec.best){await k.press('Escape');continue}
  const {x,y}=rec.best
  await m.move(x,y);await page.waitForTimeout(190)
  await shoot(id+'-'+mode+'-target')
  await m.click(x,y)
  await wait()
  row.actual=await page.evaluate(()=>({on:cityQA.foot.active,p:cityQA.foot.coords,title:document.getElementById('walkSpot').textContent,info:cityQA.foot.lastStats,display:getComputedStyle(document.getElementById('walkMode')).display,error:document.getElementById('status').textContent}))
  console.log(row.actual)
  await shoot(id+'-'+mode+'-ground')
  await k.press('g');await page.waitForTimeout(250)
  if(await page.evaluate(()=>cityQA.foot.active))await k.press('g')
 }
 fs.writeFileSync(target+'/landing.json',JSON.stringify({errors:page.errors,results},null,2))
 if(page.errors.length||!results.every(r=>r.actual?.on))process.exitCode=2
}finally{await b.close()}