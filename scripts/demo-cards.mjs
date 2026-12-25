/** Capture thumbnails directly from the finished WebGL world. */
import fs from 'node:fs'
import {app,ready,target,setup,openBrowser,pause} from './shots.mjs'
import {spots} from '../demo/stops.mjs'
import {journeys} from '../viewer/next/journeys.mjs'
const browser=await openBrowser()
const dir=process.env.RENDER_CARDS?'demo/art/album/':target+'/'
try{
 const p=await setup(browser,+(process.env.W||704),+(process.env.H||396))
 const thumb=dir+'thumb/',album=dir+'journal/'
 for(const s of [thumb,album])fs.mkdirSync(s,{recursive:true})
 await p.goto(app+'?clean&qa&spot=0&aa=4',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:130000})
 const save=async(name)=>{
  await pause(260);await ready(p,123)
  const s=await p.evaluate(()=>({r:cityQA.report,a:cityQA.play.probe()?.title,ground:cityQA.foot.lastStats}))
  await p.screenshot({path:name+'.jpg',quality:95})
  console.log(name,JSON.stringify(s))
 }
 for(const i of spots.keys()){
  await p.evaluate(i=>cityQA.visit(i),i)
  await save(thumb+i)
 }
 for(const j of journeys){
  await p.evaluate(j=>{
   if(cityQA.foot.active)cityQA.foot.stop(false)
   cityQA.go(j.place,j.pose[0],j.pose[1],77,-j.pose[2],35,1.3)
   cityQA.atlasUI.setTime(j.hour)
   cityQA.foot.start(j.pose)
  },j)
  await save(album+j.id)
 }
 if(p.errors.length)process.exitCode=1
}finally{await browser.close()}