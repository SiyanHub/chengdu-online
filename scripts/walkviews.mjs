/** Render the actual local application at a series of pedestrian starts.
 * Also test controller travel, turning, returning to orbit and mobile inputs.
 */
import {openBrowser,setup,ready,pause,snap,target} from './shots.mjs'
import fs from 'node:fs'
const app=process.env.VIEWER||'http://127.0.0.1:18761/next/candidate.html'
const W=+process.env.W||1080,H=+process.env.H||640
const args=process.argv.slice(2),prefix=args.shift()||'walk'
const browser=await openBrowser()
const state={},ms=+process.env.SETTLE||248
async function shot(page,name){
 await ready(page,ms)
 const data=await page.evaluate(()=>{
  const q=cityQA,p=q.foot
  let ways=[]
  if(p.active&&p.cache){
   for(let j=0;j<16;j++){
    let dir=p.yaw+j*Math.PI/8,y=p.floor,i=1
    for(;i<=48;i++){
     const x=p.eye.x+Math.sin(dir)*i*.075,z=p.eye.z-Math.cos(dir)*i*.075
     const h=p.cache.tryAt(x,z,y,p.mask)
     if(h===null||p.objects?.overlaps(x,z,h+.32,h+1.83))break
     y=h
    }
    ways.push(+((i-1)*.075).toFixed(2))
   }
  }
  return {starts:p.active,view:p.active?p.coords:q.view,height:q.camera.position.y,ms:p.lastStats,vertices:q.report.triangles,meters:p.distance||0,ways}
 })
 console.log(name,JSON.stringify(data))
 await page.screenshot({path:target+'/'+prefix+name+'.jpg',quality:95})
 state[name]=data
}
async function move(page,spec){
 const it=await page.evaluate(spec=>{
  const p=cityQA.foot
  const [duration,key='KeyW',delta='0',shift='0']=spec.split(',')
  const done=p.distance
  let before=JSON.stringify(p.coords)
  if(delta!=='0')p.yaw=+delta*Math.PI/180
  p.keys.add(key)
  if(+shift)p.keys.add('ShiftLeft')
  let errors=[],H=p.floor,t=performance.now(),maxDt=0
  for(let i=0;i<Math.ceil(+duration*30);i++){
   const v=performance.now()
   p.tick(1/30)
   if(Math.abs(p.floor-H)>.75||!isFinite(p.floor))errors.push([H,p.floor])
   H=p.floor;maxDt=Math.max(maxDt,performance.now()-v)
  }
  p.keys.clear();p.face()
  return {before,meters:p.distance-done,dest:p.coords,errors,ms:performance.now()-t,maxDt}
 },spec)
 console.log('travel',JSON.stringify(it))
 await pause(340)
 return it
}
try{
 const mobile=!!process.env.TOUCH
 const page=mobile?await browser.newPage({hasTouch:true,isMobile:true,viewport:{width:W,height:H},deviceScaleFactor:1}):await setup(browser,W,H)
 if(mobile)page.on('pageerror',e=>{console.log('ERROR',e.message);process.exitCode=1})
 await page.goto(app+'?qa&spot='+(+args[0]||0)+'&hour='+(process.env.HOUR||'day')+'&aa='+(process.env.AA||2)+(process.env.CLEAN?'&clean':''),{waitUntil:'domcontentloaded'})
 await ready(page,ms)
 let current=+args[0]||0
 for(const action of args){
  const [key,post]=action.split(':')
  if(key==='shot'){await shot(page,post);continue}
  if(key==='go'){await page.evaluate(vals=>{if(cityQA.foot.active)cityQA.foot.stop(false);cityQA.foot.start(vals)},post.split(',').map(Number));await pause(280);continue}
  if(key==='wait'){await pause(+post);continue}
  if(key==='move'){await ready(page,ms);state['motion'+Object.keys(state).length]=await move(page,post);continue}
  if(key==='key'){await page.keyboard.press(post);await pause(240);continue}
  if(key==='click'){await page.locator(post).first().click({timeout:3000});await pause(180);continue}
  if(key==='front'){await page.evaluate(([a,b])=>{let f=cityQA.foot;f.yaw=a*Math.PI/180;f.up=b*Math.PI/180;f.face()},post.split(',').map(Number));await pause(250);continue}
  if(['day','night','gold'].includes(key)){await page.evaluate(hour=>cityQA.atlasUI.setTime(hour),key);await pause(450);continue}
  if(key==='size'){const [width,height]=post.split(',').map(Number);await page.setViewportSize({width,height});await pause(220);continue}
  if(key==='touch'){
   const c=await page.context().newCDPSession(page)
   const r=await page.locator('#stick').boundingBox(),x=r.x+r.width/2,y=r.y+r.height/2
   const base=await page.evaluate(()=>cityQA.foot.coords)
   const touch=async (type,pts)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))})
   await touch('touchStart',[[x,y]])
   await touch('touchMove',[[x,y-32]])
   await pause(650)
   await touch('touchStart',[[x,y-32],[W*.69,H*.48]])
   await touch('touchMove',[[x,y-32],[W*.299,H*.42]])
   await pause(425);await touch('touchEnd',[])
   console.log('touch',base,await page.evaluate(()=>cityQA.foot.coords))
   await pause(350);continue
  }
  if(!/^\d+$/.test(key))throw Error(key)
  const num=+key
  if(current!==num){
   await page.evaluate(i=>cityQA.visit(i,0),num)
   current=num
   await pause(340);await ready(page,ms)
  }
  if(await page.evaluate(()=>!cityQA.foot.active))await page.keyboard.press('g')
  await pause(215)
  await shot(page,post||key)
 }
 if(page.errors?.length)process.exitCode=2
}finally{
 fs.writeFileSync(target+'/'+prefix+'.json',JSON.stringify(state,null,2))
 await browser.close()
}