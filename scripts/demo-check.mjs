/** Exercise the isolated street edition without the city database. */
import {openBrowser,setup,app,target,pause} from './shots.mjs'
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
const b=await openBrowser()
const mobile=!!process.env.MOBILE
const tag=mobile?'portrait':'desktop'
const report={tag,traffic:0,walkers:0}
try{
 const p=await setup(b,mobile?390:1340,mobile?844:784)
 const calls=new Set(),external=new Set()
 p.on('request',q=>{
  const u=new URL(q.url())
  if(!['http:','https:'].includes(u.protocol))return
  if(u.origin!==new URL(app).origin)external.add(u.href)
  calls.add(u.pathname)
 })
 const wait=(fn,t=120000)=>p.waitForFunction(fn,null,{timeout:t})
 const ready=async()=>{await pause(185);await wait(()=>window.cityQA?.ready)}
 const snap=async name=>p.screenshot({path:target+'/'+tag+'-'+name+'.jpg',quality:95})
 await p.goto(app+'?qa&aa=3',{waitUntil:'domcontentloaded'})
 await ready()
 const start=await p.evaluate(()=>({edition:cityQA.edition,engine:cityQA.report.engine,geom:cityQA.report.triangles,
   spots:document.querySelectorAll('#sights button').length,overflow:document.body.scrollWidth-innerWidth,screen:[innerWidth,innerHeight]}))
 assert.equal(start.edition,'jinli')
 assert(start.geom>20000)
 assert.equal(start.spots,10)
 assert(start.overflow<1)
 report.start=start
 console.log('start',start)
 await snap('start')
 await p.locator('#more').click()
 await wait(()=>!document.getElementById('gallery').hidden)
 await pause(390);await snap('spots')
 await p.locator('[data-i="3"]').first().click()
 await ready();await snap('bridge')
 await p.locator('#onFoot').click()
 await ready()
 assert(await p.evaluate(()=>cityQA.foot.active))
 await p.keyboard.press('g')
 await ready()
 assert(!await p.evaluate(()=>cityQA.foot.active))
 await p.evaluate(()=>cityQA.visit(4))
 await ready()
 await p.locator('#chooseStreet').click()
 const click=await p.evaluate(()=>{
  const a=cityQA.landing
  for(const i of [.56,.63,.72,.79,.47])for(const j of [.5,.32,.6]){
   const pos=[innerWidth*j,innerHeight*i],x=a.position({clientX:pos[0],clientY:pos[1]})
   if(x?.coords&&!x.wall&&!x.water)return [...pos,x.coords]
  }
 })
 assert(click,'No reachable road in view')
 await p.mouse.click(click[0],click[1])
 await ready()
 const foot=await p.evaluate(()=>[cityQA.foot.active,cityQA.foot.coords,cityQA.foot.lastStats])
 report.selected={click,foot}
 assert(foot[0]&&foot[2].adjusted<4)
 await snap('picked')
 await p.keyboard.press('g')
 await ready()
 await p.locator('#book').click()
 await pause(350);await snap('book')
 assert.doesNotMatch(await p.locator('#journalPane').innerText(),/undefined|null|NaN/)
 assert.equal(await p.locator('.leaf').count(),6)
 await p.locator('#bookClose').click()
 await p.evaluate(()=>{cityQA.visit(0);document.getElementById('onFoot').click()})
 await ready()
 await p.evaluate(()=>document.querySelector('#walkers').click())
 await wait(()=>cityQA.play.walkers.people.length>0,26000).catch(()=>{})
 await pause(1200)
 report.walkers=await p.evaluate(()=>cityQA.play.walkers.people.length)
 await snap('lanterns')
 await p.evaluate(()=>{
  document.getElementById('walkers').click()
  cityQA.foot.stop(false);cityQA.visit(4)
  document.getElementById('onFoot').click()
  document.getElementById('traffic').click()
 })
 await wait(()=>!cityQA.foot.pending)
 await pause(2100)
 report.traffic=await p.evaluate(()=>cityQA.play.traffic.cars?.length||0)
 await snap('traffic')
 await p.evaluate(()=>document.querySelector('#traffic').click())
 await ready()
 console.log('actors',report.walkers,'cars',report.traffic)
 if(process.env.EXPECT_LIFE){
  assert(report.walkers>0)
  if(start.engine==='rust-201')assert(report.traffic>0)
 }
 report.requests=Array.from(calls).sort()
 report.external=Array.from(external)
 assert.deepEqual(report.external,[])
 assert(!report.requests.some(q=>/elevation|\/engine\/tile|\/city\/v2\/(ground|solid|wood|precinct|find|streets)\//.test(q)))
 assert.deepEqual(p.errors,[])
 report.ok=true
}finally{
 fs.writeFileSync(target+'/'+tag+'-report.json',JSON.stringify(report,null,2))
 await b.close()
}