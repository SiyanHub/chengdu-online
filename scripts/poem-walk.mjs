/** Exercise all eight stops through the game's walking collision resolver.
 * The first steps, every interaction and every ink gesture use UI input.
 * No coordinates are written to the player object to skip a collision. */
import {app,target,setup,openBrowser,pause} from './shots.mjs'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const touch=process.env.MOBILE==='1',arcade=process.env.ARCADE==='1'
const w=+(process.env.W||(touch?390:1440)),h=+(process.env.H||(touch?844:860))
const tag='poems-'+(arcade?'stage':'city')+'-'+(touch?'touch':'pc')+'-'+w
const where=process.env.POEM_OUT||target
mkdirSync(where,{recursive:true})
const browser=await openBrowser(),brief=process.env.SHORT==='1'
const p=await setup(browser,w,h,{isMobile:touch,hasTouch:touch,acceptDownloads:true})
const selector='#poemBook[open]',el=s=>p.locator(s).first()
const click=s=>touch?el(s).tap({timeout:6500}):el(s).click({timeout:6500})
const wait=(f,v,t=30000)=>p.waitForFunction(f,v,{timeout:t})
const snap=async key=>{
 await p.evaluate(()=>document.fonts.ready)
 await pause(245)
 await p.screenshot({path:where+'/'+tag+'-'+key+'.jpg',quality:93})
}
const mode=m=>wait(s=>document.querySelector('#poemBook[open]')?.dataset.page===s,m,8500)
const interact=async()=>{
 await wait(()=>document.querySelector('#useNearby:not([hidden])')&&cityQA.play.action?.stop,null,8500)
 if(touch)await click('#useNearby')
 else await p.keyboard.press('KeyF')
}
const assertLayout=async()=>{
 const errors=await p.evaluate(()=>{
  const panel=document.querySelector('#poemBook')
  const r=panel.getBoundingClientRect(),list=[]
  if(r.left<0||r.top<0||r.right>innerWidth+1||r.bottom>innerHeight+1||panel.scrollWidth>panel.clientWidth+1)list.push('panel')
  for(const b of panel.querySelectorAll('button:not(:disabled)')){
   const r=b.getBoundingClientRect()
   if(!r.width)continue
   const m=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)
   if(!b.contains(m))list.push(b.innerText||b.className)
  }
  return list
 })
 assert.deepEqual(errors,[])
}
const steep=[]
const walk=async i=>{
 const ans=await p.evaluate(i=>{
  const {play,foot:f}=cityQA,poems=play.poems
  const raw=poems.group.children.find(m=>m.userData.place?.caotangGame).userData.place.caotangGame
  const q=raw.stops[i]
  let drift=0,err=0,maxStep=0,edge=null
  for(const [x,n,y]of raw.paths[i].slice(1)){
   for(let j=0;j<800;j++){
    const u=x-f.eye.x,v=-n-f.eye.z,d=Math.hypot(u,v)
    if(d<.08)break
    f.yaw=Math.atan2(u,-v);f.check()
    const prev=f.floor
    if(!f.move(u*.076/d,v*.076/d))return {stuck:[x,n,y,f.eye.x,f.eye.z,f.floor]}
    if(Math.abs(f.floor-prev)>maxStep)edge=[f.eye.x,-f.eye.z,prev,f.floor]
    maxStep=Math.max(maxStep,Math.abs(f.floor-prev))
    f.eye.y=f.floor+1.64
   }
   err=Math.max(err,Math.abs(f.floor-y))
   drift=Math.max(drift,Math.hypot(f.eye.x-x,f.eye.z+n))
   f.face()
   poems.tick()
  }
  f.yaw=q.yaw*Math.PI/180;f.tilt=q.tilt*Math.PI/180
  f.face();play.update();play.host.wake()
  return {id:q.id,action:play.action?.stop?.id,distance:f.distance,drift,err,maxStep,edge}
 },i)
 assert.ok(!ans.stuck,JSON.stringify(ans))
 if(ans.maxStep>.18)console.log('step',i,ans.maxStep.toFixed(3),ans.edge.map(n=>+n.toFixed(4)))
 if(ans.maxStep>=.28)steep.push(ans)
 assert.ok(ans.drift<.115&&ans.err<.24,JSON.stringify(ans))
 assert.equal(ans.action,ans.id)
 console.log(i,ans.id,ans.distance.toFixed(2),'m',ans.err.toFixed(3),'height difference')
}
const close=async()=>{
 if(touch)await click('.poemClose')
 else await p.keyboard.press('Escape')
 await wait(()=>!document.querySelector('#poemBook[open]'))
}
const checkBack=async()=>{
 await p.reload({waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.play?.poems.trail&&cityQA.foot.active&&!cityQA.foot.pending&&document.querySelector('#startup').hidden,null,95000)
 assert.deepEqual(await p.evaluate(()=>[cityQA.play.poems.count,!!cityQA.play.poems.sealed]),[8,true])
 await walk(0)
 await interact()
 await mode('print')
 await click('.poemRepeat')
 await wait(()=>cityQA.play.poems.group&&cityQA.play.poems.trail&&cityQA.foot.active&&!cityQA.foot.pending&&cityQA.play.trip.active?.id==='poems'&&!cityQA.play.poems.openNow)
 assert.deepEqual(await p.evaluate(()=>[cityQA.play.poems.count,cityQA.play.trip.stamps.poems.count,JSON.parse(localStorage.getItem('cd.poems.walk.v1')).sealed]),[0,1,true])
 await walk(0)
 await interact()
 await mode('quiz')
 await close()
 await click('#endQuest')
 assert.equal(await p.evaluate(()=>cityQA.play.trip.active),null)
 assert.equal(await el('#poemPin').count(),0)
}
try{
 const u=new URL(app)
 u.searchParams.set('qa','1');u.searchParams.set('play','poems')
 if(arcade)u.searchParams.set('district','caotang')
 u.searchParams.set('aa','1')
 await p.goto(u.href,{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.play?.poems?.trail&&cityQA.foot.active&&!cityQA.foot.pending&&!cityQA.play.trip.finished&&document.getElementById('startup').hidden,null,94000)
 assert.equal(await p.evaluate(()=>cityQA.play.poems.trail.stops.length),8)
 await snap('entry')
 if(!touch){
  await p.keyboard.down('KeyW')
  await wait(()=>cityQA.foot.distance>.85,null,6800)
  await p.keyboard.up('KeyW')
 }
 for(let i=0;i<8;i++){
  await walk(i)
  await interact()
  await mode('quiz')
  if(i===0){
   await snap('question')
   await close()
   for(let k=0;k<(touch?2:6);k++){
    await interact()
    await mode('quiz')
    if(k+1<(touch?2:6))await close()
   }
  }
  await assertLayout()
  const list=await el('.poemOptions').locator('button span').allTextContents()
  const correct=await p.evaluate(i=>cityQA.play.poems.trail.stops[i].last,i)
  const index=list.indexOf(correct)
  assert.ok(index>=0)
  const choose=async j=>touch?click('.poemOptions button:nth-child('+(j+1)+')'):p.keyboard.press('Digit'+(j+1))
  if(i===0){
   await choose((index+1)%3)
   await mode('quiz')
   assert.equal(await el('.poemOptions button:disabled').count(),1)
   assert.equal(await p.evaluate(()=>cityQA.play.poems.count),0)
   await snap('retry')
  }
  await choose(index)
  await mode('solved')
  await assertLayout()
  assert.equal(await p.evaluate(()=>cityQA.play.poems.count),i+1)
  if(i===0||i===7)await snap('solved'+i)
  if(touch)await click('.poemPage .poemOk')
  else await p.keyboard.press('KeyF')
  if(i!==7)await wait(()=>!document.querySelector('#poemBook[open]'))
  if(i===1)await snap('bridge')
 }
 assert.deepEqual(steep,[])
 await mode('rub')
 await assertLayout()
 await snap('blank')
 const box=await el('#poemStamp').boundingBox()
 const cd=touch?await p.context().newCDPSession(p):null
 for(const y of [.17,.5,.83]){
  const xy=x=>[box.x+x*box.width,box.y+y*box.height]
  if(process.env.BUTTON){
   await click('.poemPage .poemOk')
  }else if(touch){
   const gesture=(type,v)=>cd.send('Input.dispatchTouchEvent',{type,touchPoints:v.map(([x,y])=>({x,y,radiusX:4,radiusY:4}))})
   await gesture('touchStart',[xy(.04)])
   for(const x of [.22,.56,.79,.96])await gesture('touchMove',[xy(x)])
   await gesture('touchEnd',[])
  }else{
   await p.mouse.move(...xy(.04))
   await p.mouse.down()
   await p.mouse.move(...xy(.96),{steps:5})
   await p.mouse.up()
  }
  if(y===.5)await snap('ink')
 }
 await wait(()=>cityQA.play.poems.sealed&&cityQA.play.trip.finished,null,4800)
 await snap('stamp')
 const result=await p.evaluate(()=>({driver:cityQA.play.poems.book.brush.row.name,count:cityQA.play.events.filter(t=>t.type==='poems').length,mark:cityQA.play.trip.stamps.poems}))
 assert.equal(result.count,1);assert.equal(result.mark.count,1)
 await click('.poemPage .poemOk')
 await mode('print')
 await wait(()=>document.querySelector('.poemFinish .poemOk:not(:disabled)'))
 await snap('print')
 await assertLayout()
 await click('.poemZoom')
 await p.waitForFunction(()=>document.querySelector('.poemPreview.magnify')?.scrollLeft>0)
 const scroll=await p.evaluate(()=>{const d=document.querySelector('.poemPreview');return [d.clientWidth,d.clientHeight,d.scrollWidth,d.scrollHeight]})
 assert.ok(scroll[0]<scroll[2]&&scroll[1]<scroll[3],JSON.stringify(scroll))
 await snap('reading')
 await click('.poemZoom')
 await assertLayout()
 const got=p.waitForEvent('download',{timeout:8000})
 await click('.poemFinish .poemOk')
 const file=await got
 assert.ok(file.suggestedFilename().endsWith('.jpg'))
 const path=where+'/'+tag+'-scroll.jpg'
 await file.saveAs(path)
 assert.ok(readFileSync(path).length>150000)
 assert.deepEqual(await p.evaluate(()=>{const c=document.querySelector('.poemPreview canvas');return [c.width,c.height]}),[2048,1320])
 await click('.poemBack')
 await wait(()=>!document.querySelector('#poemBook[open]'))
 await interact()
 await mode('print')
 await close()
 assert.equal(await p.evaluate(()=>cityQA.play.events.filter(t=>t.type==='poems').length),1)
 if(!brief)await checkBack()
 console.log(tag,'ink, export, re-open, quest',result,brief?'':'and reload passed')
 assert.deepEqual(p.errors,[])
 writeFileSync(where+'/'+tag+'.json',JSON.stringify(result))
}catch(e){
 try{await snap('error');console.log('failed at',await p.evaluate(()=>[document.getElementById('startMsg')?.innerText,document.getElementById('poemBook')?.dataset?.page,window.cityQA?.play?.poems?.count,document.querySelector('.poemNote')?.innerText]))}catch{}
 throw e
}finally{await browser.close()}
