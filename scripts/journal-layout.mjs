/** Keyboard, pointer and reachable layout checks for the field guide. */
import {openBrowser,setup,app,target,pause} from './shots.mjs'
import {strict as assert} from 'node:assert'
import {mkdirSync} from 'node:fs'
const arcade=process.env.ARCADE==='1',edition=arcade?'roam':'city'
const b=await openBrowser()
try{
 const p=await setup(b,1440,900,{hasTouch:true})
 const out=process.env.JOURNAL_OUT||target
 mkdirSync(out,{recursive:true})
 const url=new URL(app)
 url.searchParams.set('play','book')
 url.searchParams.set('qa','1')
 if(arcade)url.searchParams.set('district','caotang')
 await p.goto(url.href,{waitUntil:'domcontentloaded'})
 const ready=async()=>{
  await p.waitForFunction(()=>window.cityQA?.ready&&document.querySelector('#journal[open] #sideTrips'),null,{timeout:120000})
  await p.evaluate(()=>Promise.all([document.fonts.ready,...[...document.querySelectorAll('#journal img')].map(e=>e.decode())]))
 }
 await ready()
 const el=q=>p.locator(q).first()
 const pages=await p.evaluate(()=>[...document.querySelectorAll('#sideTrips button')].map(b=>b.dataset.journey))
 assert.deepEqual(pages,arcade?['poems','wings','rail','table']:['poems','wings','rail','table','cab','bus'])
 const sizes=[[1440,900],[1366,768],[1280,720],[1024,660],[903,690],[845,390],[786,860],[690,620],[430,932],[390,844],[375,667],[340,594]]
 for(const [width,height]of sizes){
  await p.setViewportSize({width,height})
  await p.evaluate(()=>{document.getElementById('journal').scrollTop=0})
  await pause(180)
  const state=await p.evaluate(()=>{
   const d=document.getElementById('journal')
   const items=[...d.querySelectorAll('button[data-journey]')]
   const errors=[]
   const box=d.getBoundingClientRect()
   if(d.scrollWidth>d.clientWidth+1||box.left<0||box.right>innerWidth+1||box.top<0||box.bottom>innerHeight+1)errors.push('journal')
   for(const b of items){
    const r=b.getBoundingClientRect()
    if(r.width<80||r.height<38||r.right>box.right+1||r.left<box.left-1||b.scrollWidth>b.clientWidth+1)errors.push(b.dataset.journey)
    if(innerWidth>=900&&innerHeight>=700&&r.bottom>box.bottom-1)errors.push('below fold '+b.dataset.journey)
   }
   return {errors,n:items.length,overflow:d.scrollHeight-d.clientHeight}
  })
  console.log(width,height,state)
  if([1440,1280,390,845].includes(width))await p.screenshot({path:out+'/menu-'+edition+'-'+width+'.jpg',quality:92})
  assert.deepEqual(state.errors,[])
  if(width<=880){
   await el('.jumpBonus').tap()
   await pause(180)
   const r=await el('[data-journey="poems"]').boundingBox()
   const head=await el('.bookHead').boundingBox()
   const reachable=await el('#bookClose').evaluate(el=>{
    const r=el.getBoundingClientRect()
    return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
   })
   assert.ok(reachable&&r.y>=head.y+head.height-1&&r.y+r.height<height,'visible chapter and close key')
   if(width===390)await p.screenshot({path:out+'/menu-'+edition+'-extras.jpg',quality:93})
  }
 }
 await p.keyboard.press('Escape')
 await p.keyboard.press('KeyM')
 await ready()
 await el('[data-journey="drive"]').tap()
 assert.equal(await p.locator('[data-route]').count(),3)
 await el('[data-back-book]').tap()
 await ready()
 await el('.jumpBonus').tap()
 await el('[data-journey=poems]').tap()
 await p.waitForFunction(()=>cityQA?.play.trip.active?.id==='poems'&&cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:42000})
 assert.deepEqual(p.errors,[])
 console.log('Verified menu, route selection, return and poetry',edition)
}finally{await b.close()}
