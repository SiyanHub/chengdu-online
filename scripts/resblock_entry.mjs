/** Check the installed public app without source injection. Last stop is a tea seat. */
import { app, setup, openBrowser, ready } from './shots.mjs'
import { landings } from '../viewer/next/landings.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const args=process.argv.slice(2)
const site=args.shift()||'resblock24'
const spots=args.length?args.map(Number):[106,107,108]
const browser=await openBrowser()
try{
 const page=await setup(browser,1060,624)
 const results={}
 await page.goto(app+'?qa=1&spot='+spots[0]+'&aa=1&hour=day',{waitUntil:'domcontentloaded'})
 for(const id of spots){
  if(id!==spots[0]){
   await page.evaluate(i=>cityQA.visit(i,0),id)
   await page.waitForTimeout(420)
  }
  await ready(page,330)
  await page.keyboard.press('g')
  await page.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:15000})
  await ready(page,285)
  const s=await page.evaluate(name=>{
   const q=window.cityQA
   return {coords:q.foot.coords,stats:q.foot.lastStats,visible:!!q.tiles.places.groups.get(name)?.visible,
           mode:q.play.life.probe()?.mode,errors:q.report.errors}
  },site)
  results[id]=s
  console.log(id,JSON.stringify(s))
  assert.equal(s.visible,true)
  assert.deepEqual(s.errors,[])
  assert.ok(s.stats.adjusted<.1)
  const [x,n,yaw,tilt,,fov]=landings[id]
  assert.ok(Math.hypot(x-s.coords[0],n-s.coords[1])<.05)
  assert.ok(Math.abs(yaw-s.coords[2])<.05&&Math.abs(tilt-s.coords[3])<.05&&fov===s.coords[5])
  if(id===spots.at(-1)){
   assert.equal(s.mode,'tea')
   await page.keyboard.press('f')
   await page.waitForFunction(()=>{const l=cityQA.play.life;return l.mode==='tea'&&l.drank&&l.item.serving.display.visible},null,{timeout:26000})
   await page.keyboard.press('f')
   await page.waitForFunction(()=>!cityQA.play.life.active,null,{timeout:12000})
   assert.deepEqual(await page.evaluate(()=>cityQA.foot.coords),s.coords)
   assert.equal(await page.evaluate(()=>cityQA.play.life.probe()?.serving?.display?.visible),true)
   assert.deepEqual(await page.evaluate(()=>cityQA.report.errors),[])
   s.drankAndReturned=true
  }
  await page.keyboard.press('g')
  await page.waitForFunction(()=>!cityQA.foot.active)
 }
 assert.deepEqual(page.errors,[])
 fs.mkdirSync('checks/resblock',{recursive:true})
 fs.writeFileSync('checks/resblock/entries-'+site+'.json',JSON.stringify(results,null,2))
 console.log('Walk entries and tea passed',site)
}finally{
 await browser.close()
}
