/** Optical sight integration. Steer the live camera using pointer or touch
 * events. Only read the target geometry and the public camera pose from QA. */
import {app,target,openBrowser,setup,pause} from './shots.mjs'
import {strict as assert} from 'node:assert'
import {mkdirSync,writeFileSync} from 'node:fs'
import {wingFocus} from '../viewer/next/wingWatch.mjs'
const mobile=process.env.MOBILE==='1',publicRun=process.env.ARCADE==='1'
const W=+(process.env.W||(mobile?390:1264)),H=+(process.env.H||(mobile?844:792))
const logname='wing-'+(publicRun?'arcade-':'city-')+(mobile?'tap-':'pc-')+W
const b=await openBrowser()
const p=await setup(b,W,H,{isMobile:mobile,hasTouch:mobile,acceptDownloads:true})
const outside=[]
p.on('request',r=>{if(/^https?:/.test(r.url())&&new URL(r.url()).origin!==new URL(app).origin)outside.push(r.url())})
const touch=mobile?await p.context().newCDPSession(p):null
const el=s=>p.locator(s).first()
const hit=s=>mobile?el(s).tap({timeout:8000}):el(s).click({timeout:8000})
const shot=async n=>{await pause(215);await p.screenshot({path:target+'/'+logname+'-'+n+'.jpg',quality:94})}
const wait=(f,t=16000,x=null)=>p.waitForFunction(f,x,{timeout:t})
const status=()=>p.evaluate(()=>{const w=cityQA.play.wings;return{n:w.found,active:w.openNow,review:w.review,focus:w.focus?.i,q:w.focus?.quality,fov:cityQA.camera.fov,yaw:w.yaw,tilt:w.tilt,mode:w.xform,role:cityQA.play.trip.active?.id,finish:cityQA.play.trip.finished,walking:cityQA.foot.coords,stamp:cityQA.play.trip.stamps.wings}})
const drag=async(dx,dy)=>{
 const a=W*.5,b=H*.5
 if(touch){
  for(const [type,x,y]of [['touchStart',a,b],['touchMove',a+dx,b+dy],['touchEnd',a+dx,b+dy]])
   await touch.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:1}]})
 }else{
  await p.mouse.move(a,b);await p.mouse.down({button:'right'});await p.mouse.move(a-dx,b-dy);await p.mouse.up({button:'right'})
 }
}
const aim=async i=>{
 for(let k=0;k<28;k++){
  const [dx,dy,q,zoom,size]=await p.evaluate(i=>{
   const w=cityQA.play.wings,a=w.subjects[i],scale=cityQA.camera.fov*Math.PI/180/innerHeight
   const diff=a.yaw-w.yaw
   return[-Math.atan2(Math.sin(diff),Math.cos(diff))*Math.max(.48,Math.cos(w.tilt))/scale,(a.tilt-w.tilt)/scale,a.quality,w.zoom,a.w/a.dir.length()*w.zoom/1.466]
  },i)
  if(size>.79&&zoom>1){await hit('#wingScope [data-less]');continue}
  if(size<.345&&zoom<4.9){await hit('#wingScope [data-more]');continue}
  const clip=Math.max(1,Math.abs(dx)/(.34*W),Math.abs(dy)/(.28*H))
  if(Math.hypot(dx,dy)>.7){await drag(dx/clip,dy/clip);continue}
  if(q<0&&zoom<4.95){await hit('#wingScope [data-more]');continue}
  assert.ok(q>0,JSON.stringify([i,dx,dy,q]))
  return
 }
 throw Error('Cannot aim '+i+' '+JSON.stringify(await status()))
}
try{
 mkdirSync(target,{recursive:true})
 await p.goto(app+'?play=wings&qa&aa=1&traffic=0&walkers=0'+(publicRun?'&district=nature':''),{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.ready&&cityQA.foot.active&&!cityQA.foot.pending,85000)
 await pause(390)
 const initial=await status()
 assert.equal(initial.role,'wings')
 await shot('start')
 assert.match(await el('#useLabel').textContent(),/望远镜/)
 const open=()=>mobile?hit('#useNearby'):p.keyboard.press('f')
 const close=()=>mobile?hit('.lensTop [data-leave]'):p.keyboard.press('Escape')
 await open()
 await wait(()=>cityQA.play.wings.openNow)
 await shot('scope')
 const stats=await status()
 assert.deepEqual(stats.n,0)
 assert.equal(stats.mode,process.env.COMPAT==='1'?'js':'rust')
 const pair=await p.evaluate(()=>{
  const w=cityQA.play.wings,c=cityQA.camera
  const f=w.host.engine()?.cd_wing_focus
  if(!f)return []
  const rows=[]
  for(const a of w.subjects)for(const dx of [-.35,-.08,-.02,0,.035,.22])for(const dy of [0,.06,.27])for(const aspect of [.46,1,1.5]){
   const args=[...a.dir.toArray(),a.w,a.yaw+dx,a.tilt+dy,c.fov*Math.PI/180,aspect]
   rows.push([args,f(...args)])
  }
  return rows
 })
 for(const [a,s]of pair)assert.equal(wingFocus(...a),s)
 if(stats.mode==='rust')assert.equal(pair.length,324)
 console.log('lens',stats.mode,'cases',pair.length)
 await hit('#wingScope [data-guide]')
 for(const [k,i]of [3,4,5,2,0,1].entries()){
  await aim(i)
  const check=await status()
  console.log(i,check.q,check.n,check.fov.toFixed(2))
  assert.equal(check.focus,i)
  if(k===2||k===0)await shot('focus'+k)
  if(!mobile&&k%2)await p.keyboard.press('f');else await hit('[data-shot]')
  await wait(n=>cityQA.play.wings.found===n,6500,k+1)
  if(k===0){
   await hit('[data-shot]');await pause(250)
   assert.equal((await status()).n,1)
   await close()
   await wait(()=>!cityQA.play.wings.openNow)
   assert.deepEqual((await status()).walking,initial.walking)
   // Reopen before Chromium's deferred close event can finish. This used
   // to swallow F while focus remained inside the closed viewfinder.
   for(let turn=0;turn<(mobile?2:20);turn++){
    if(turn){await close();await wait(()=>!cityQA.play.wings.openNow)}
    await open();await wait(()=>cityQA.play.wings.openNow,3000)
   }
  }
 }
 const result=await status()
 assert.equal(result.review,true);assert.equal(result.finish,true)
 assert.ok(result.stamp.score>=90)
 await shot('complete')
 assert.equal(await p.evaluate(()=>document.querySelector('.wingPaper').scrollWidth>document.querySelector('.wingPaper').clientWidth),false)
 const [dl]=await Promise.all([p.waitForEvent('download',{timeout:8000}),hit('[data-export]')])
 await dl.saveAs(target+'/'+logname+'-book.jpg')
 await hit('.wingTitle [data-leave]')
 await wait(()=>!cityQA.play.wings.openNow)
 assert.deepEqual((await status()).walking,initial.walking)
 await shot('result')
 await p.reload({waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.ready&&cityQA.play.wings.found===6,80000)
 await open();await wait(()=>cityQA.play.wings.review)
 assert.equal((await status()).stamp.score,result.stamp.score)
 assert.equal(await p.evaluate(()=>[...document.querySelectorAll('.wingGrid img')].filter(e=>e.src).length),6)
 assert.deepEqual(p.errors,[]);assert.deepEqual(outside,[])
 writeFileSync(target+'/'+logname+'.json',JSON.stringify({startup:initial,shots:result,wasmComparison:pair.length,offline:true}))
 console.log(logname,'six photos, export, save and return verified')
}catch(e){
 await shot('error')
 console.log(await p.evaluate(()=>({scene:window.cityQA?.district,loading:document.getElementById('startMsg')?.textContent,errors:window.cityQA?.report?.errors})))
 throw e
}finally{await b.close()}
