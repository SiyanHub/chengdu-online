import {sceneIds} from './district-list.mjs'
import {app,target,setup,openBrowser,pause} from './shots.mjs'
import {writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const touch=process.env.MOBILE==='1',small=touch?'tap':'mouse',brief=!!process.env.UI_ONLY
const w=Number(process.env.W||(touch?390:1440)),h=Number(process.env.H||(touch?844:840)),name=small+'-'+w
const browser=await openBrowser()
try{
 const p=await setup(browser,w,h,{isMobile:touch,hasTouch:touch}),net=[],outside=[],seen=[],stats=[]
 p.on('request',e=>{
  const u=new URL(e.url())
  if(['http:','https:'].includes(u.protocol)&&u.origin!==new URL(app).origin)outside.push(u.host)
  else if(u.pathname.endsWith('.glb'))net.push(u.pathname.split('/').pop().replace('.glb',''))
  else if(/\/scenes\/[a-z0-9]+-[0-9a-f]{12}\.bin$/.test(u.pathname))net.push(u.pathname.split('/').pop().split('-')[0])
 })
 const el=s=>p.locator(s).first()
 const click=s=>touch?el(s).tap({timeout:14000}):el(s).click({timeout:14000})
 const live=()=>p.waitForFunction(()=>window.cityQA&&document.getElementById('startup').hidden&&document.fonts.status==='loaded',null,{timeout:90000})
 const shot=async n=>{
  await pause(300)
  await p.screenshot({path:target+'/switch-'+name+'-'+n+'.jpg',quality:94})
 }
 const visit=async id=>{
  await p.waitForFunction(k=>window.cityQA?.district===k,id,{timeout:95000})
  await live()
  await pause(305)
  assert.equal(await p.evaluate(()=>document.body.scrollWidth>innerWidth),false)
  const perf=await p.evaluate(()=>({first:performance.now(),tri:cityQA.report.triangles,api:cityQA.report.engine}))
  console.log(id,perf,net)
  assert.deepEqual(new Set(net),new Set(id==='jinli'?['wuhou','anshun']:[id]))
  net.length=0;stats.push({id,...perf});seen.push(id)
 }
 const trigger=async()=>{
  await click('#episode')
  await p.waitForFunction(()=>document.getElementById('travelBook').open)
  const cards=await p.evaluate(()=>Array.from(document.querySelectorAll('.postcard'),x=>[x.dataset.districtTo,x.querySelector('.travelArt').style.backgroundImage,x.getAttribute('aria-current')]))
  assert.deepEqual(cards.map(([key])=>key),sceneIds)
  for(const [key,img,current]of cards){
   assert.equal(key===seen.at(-1),current==='location')
   assert.match(img,/\.jpg/,key+' thumbnail')
  }
  const blank=await p.evaluate(()=>[...document.querySelectorAll('.postcard .travelArt')].map(a=>getComputedStyle(a).backgroundImage).filter(u=>!u||u==='none').length)
  assert.equal(blank,0)
  assert.equal((await el('#travelBook').evaluate(d=>d.scrollWidth-d.clientWidth)),0)
 }
 const flow=process.argv.slice(2)
 const from=flow.shift()||'jinli'
 await p.goto(app+'?qa&district='+from+'&aa=2',{waitUntil:'domcontentloaded'})
 await visit(from)
 await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:70000})
 await shot('first')
 await trigger()
 await shot('book')
 const close=touch?()=>click('.closeTrips'):()=>p.keyboard.press('Escape')
 await close()
 await el('#travelBook').waitFor({state:'hidden'})
 if(!brief){
  for(const key of flow.length?flow:['town','daci']){
   if(!touch){
    await p.keyboard.press('KeyB')
    await el('#travelBook').waitFor({state:'visible'})
   }else await trigger()
   await click('[data-district-to="'+key+'"]')
   await visit(key)
   await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:70000})
   await shot(key)
   if(key==='east'){
    await p.waitForFunction(()=>cityQA.play.trip.active?.id==='rail'&&cityQA.foot.active&&!cityQA.foot.pending)
    await click('#endQuest')
    await p.waitForFunction(()=>!cityQA.play.trip.active)
    await click('#exitFoot')
    await p.waitForFunction(()=>!cityQA.foot.active)
   }
   await click('#more')
   await shot(key+'-list')
   const i=await p.evaluate(()=>cityQA.spots.findIndex(s=>s[0].includes('茶')))
   if(i<0){await click('#sights [data-i="0"]');continue}
   await click('#sights [data-i="'+i+'"]')
   await click('#onFoot')
   await p.waitForFunction(()=>cityQA.play.probe()?.mode==='tea',null,{timeout:9000})
   await shot(key+'-walk')
   await click('#useNearby')
   await p.waitForFunction(()=>cityQA.play.life.drank,null,{timeout:15000})
   await shot(key+'-tea')
   await click('#useNearby')
   await p.waitForFunction(()=>!cityQA.play.life.active)
   await trigger()
   await close()
   await el('#travelBook').waitFor({state:'hidden'})
  }
  assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('chengdu.stages.v1'))),[...new Set(seen)])
  if(seen.at(-1)!=='jinli'){
   await click('#book')
   await click('[data-journey=hoop]')
   await visit('jinli')
   await p.waitForFunction(()=>cityQA.play.trip.active?.id==='hoop'&&cityQA.foot.active&&!cityQA.foot.pending)
   await shot('journal')
  }
 }
 assert.deepEqual(p.errors,[])
 assert.equal(outside.length,0)
 console.log('verified',seen)
 writeFileSync(target+'/switch-'+name+'.json',JSON.stringify({seen,stats,outside}))
}finally{await browser.close()}
