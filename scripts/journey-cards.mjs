/** Real in-engine thumbnails. No compositing or network requests. */
import {openBrowser,setup,app} from './shots.mjs'
import {journeys} from '../viewer/next/journeys.mjs'
import fs from 'node:fs'
const folder=process.env.CARDS||'city/v2/journal'
fs.mkdirSync(folder,{recursive:true})
const browser=await openBrowser(),items=process.argv.slice(2)
try{
 const page=await setup(browser,686,378)
 const frames=journeys.filter(j=>!items.length||items.includes(j.id))
 const q=new URLSearchParams({qa:'1',clean:'1',walk:frames[0].pose.join(','),hour:frames[0].hour,aa:'3'})
 await page.goto(app+'?'+q,{waitUntil:'domcontentloaded'})
 for(const [i,j] of frames.entries()){
  if(i)await page.evaluate(j=>{
   const p=cityQA,f=p.foot
   f.stop(false);p.atlasUI.setTime(j.hour)
   p.go(j.place,j.pose[0],j.pose[1],110,-j.pose[2],41,1,0)
   f.start(j.pose)
  },j)
  await page.waitForFunction(()=>window.cityQA?.ready,{},{timeout:100000})
  await page.waitForTimeout(360)
  console.log(j.id,await page.evaluate(()=>[cityQA.foot.coords,cityQA.play.probe()?.title,cityQA.play.probe()?.key,cityQA.report.errors]))
  if(j.id==='tea'||j.id==='drive'||j.id==='hoop'){
   await page.keyboard.press('f')
   await page.waitForFunction(id=>{
    const {drive,life}=cityQA.play
    return id==='drive'?drive.active&&drive.busy<=.02:life.active&&life.elapsed>=(id==='tea'?2.3:.92)
   },j.id,{timeout:9000}).catch(e=>console.log('Pose',e.message))
  }
  await page.screenshot({path:folder+'/'+j.id+'.jpg',quality:93})
 }
 if(page.errors.length)process.exitCode=1
}finally{await browser.close()}
