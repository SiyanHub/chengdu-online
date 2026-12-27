/** Reach a real chair from the journal, drink, play three hands and return. */
import {openBrowser,setup,app,pause} from './shots.mjs'
import {strict as assert} from 'node:assert'
import {mkdirSync} from 'node:fs'
const path='checks/tea/'
mkdirSync(path,{recursive:true})
const touch=process.env.MOBILE==='1',query=process.env.DISTRICT||''
const w=Number(process.env.W||(touch?390:1420)),h=Number(process.env.H||(touch?844:825))
const browser=await openBrowser(),prefix=(query||'city')+'-'+w+'-'
try{
 const page=await setup(browser,w,h,{isMobile:touch,hasTouch:touch})
 const wait=(fn,t=20000)=>page.waitForFunction(fn,null,{timeout:t})
 const el=s=>page.locator(s).first()
 const key=k=>page.keyboard.press(k)
 const click=s=>touch?el(s).tap({timeout:9500}):el(s).click({timeout:9500})
 const shot=async n=>{await pause(360);await page.screenshot({path:path+prefix+n+'.jpg',quality:93})}
 const metrics=()=>page.evaluate(()=>{
  const d=document.getElementById('teaTable')
  return {round:cityQA.play.table.turns.length,won:cityQA.play.table.perfect,overflow:d.scrollWidth-d.clientWidth,
    extra:d.scrollHeight-d.clientHeight,render:document.documentElement.dataset.engine||cityQA.report.engine,seat:cityQA.foot.coords.slice(0,2)}
 })
 const q=new URLSearchParams({play:'book',qa:'1',aa:'2'})
 if(query)q.set('district',query)
 if(process.env.COMPAT)q.set('compat','1')
 await page.goto(app+'?'+q,{waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA&&cityQA.play.trip.openNow,95000)
 await page.evaluate(()=>document.fonts.ready)
 await shot('journal')
 await click('#journal [data-journey=table]')
 await wait(()=>window.cityQA?.play.trip.active?.id==='table'&&cityQA.foot.active&&!cityQA.foot.pending,61000)
 await wait(()=>cityQA.play.probe()?.mode==='tea',10000)
 await wait(()=>cityQA.ready,88000)
 await shot('start')
 if(touch)await click('#useNearby')
 else await key('f')
 await wait(()=>cityQA.play.table.canPlay()&&!document.getElementById('teaPlay').hidden,18000)
 const seat=await page.evaluate(()=>cityQA.foot.coords.slice(0,2))
 await shot('drink')
 console.log('chair',seat)
 if(touch)await click('#teaPlay')
 else await key('t')
 await wait(()=>cityQA.play.table.openNow)
 await shot('rack')
 await click('[data-rule]')
 await shot('help')
 if(touch)await click('[data-go-back]')
 else await key('Escape')
 await wait(()=>cityQA.play.table.openNow&&!cityQA.play.table.explaining)
 let best=0
 for(let i=0;i<3;i++){
  const score=await page.evaluate(i=>{
   const q=cityQA.play.table.q,id=i===1?q.results.at(-1):q.best[0]
   return {k:q.hand.indexOf(id.discard),max:q.max,hit:+(id.score===q.max),discard:id.discard}
  },i)
  best+=score.hit
  assert.equal(await el('[data-play]').isDisabled(),true)
  if(i===0&&!touch){
   await key('Home')
   for(let j=0;j<score.k;j++)await key('ArrowRight')
  }else await click('.teaRack [data-ix="'+score.k+'"]')
  await wait(()=>cityQA.play.table.selected!==null)
  assert.equal(await page.evaluate(()=>cityQA.play.table.selected),score.k)
  if(i===0)await shot('selected')
  await click('[data-play]')
  await wait(()=>cityQA.play.table.review)
  const m=await metrics()
  console.log(i,m,score)
  assert.equal(m.overflow,0)
  assert.equal(m.round,i+1)
  assert.equal(m.won,best)
  assert.deepEqual(m.seat,seat)
  await shot('review'+i)
  if(i===0){
   if(touch)await click('[data-close-tea]')
   else await key('Escape')
   await wait(()=>!cityQA.play.table.openNow)
   assert(await page.evaluate(()=>cityQA.play.table.canPlay()))
   await click('#teaPlay')
   await wait(()=>cityQA.play.table.review)
   assert.equal((await metrics()).round,1)
  }
  if(i===1)await click('.teaWin')
  await click('[data-play]')
 }
 await wait(()=>cityQA.play.table.final&&cityQA.play.trip.finished)
 await shot('prize')
 await click('[data-close-tea]')
 await wait(()=>!cityQA.play.table.openNow)
 const record=await page.evaluate(()=>cityQA.play.trip.stamps.table)
 assert.equal(record.perfect,best)
 assert.deepEqual((await metrics()).seat,seat)
 await shot('stamp')
 await click('#useNearby')
 await wait(()=>!cityQA.play.life.active&&!cityQA.play.table.canPlay())
 await click('#advanceQuest')
 await wait(()=>cityQA.play.trip.openNow)
 await wait(()=>document.querySelector('[data-journey=table] b').textContent.includes('最佳'))
 await shot('earned')
 await click('#bookClose')
 await wait(()=>!cityQA.play.trip.openNow)
 await page.reload({waitUntil:'domcontentloaded'})
 await wait(()=>window.cityQA?.play.trip.openNow,58000)
 const after=await page.evaluate(()=>cityQA.play.trip.stamps.table)
 assert.deepEqual(record,after)
 assert.deepEqual(page.errors,[])
 console.log('verified',w,h,touch,after)
}finally{await browser.close()}
