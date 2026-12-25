/** Render real cover cards for the viewer. Each is the same navigable world as its shortcut. */
import {setup,openBrowser,app,ready} from './shots.mjs';
import fs from 'node:fs';
import {extraTimes} from '../viewer/next/itinerary.mjs';
const folder='city/v2/thumb';
fs.mkdirSync(folder,{recursive:true});
const browser=await openBrowser();
try{
 const page=await setup(browser,624,340);await page.goto(app+'?spot=0&clean&qa=1&hour=day',{waitUntil:'domcontentloaded'});
 await ready(page,750);
 const total=await page.locator('#sights button').count();
 const times=['gold','day','night','gold','day','night','gold','day','day','gold','day','day','day','gold','gold','day','gold','day','day','day','day','gold','gold',...extraTimes];
 let requests=process.argv.slice(2);if(requests.length===0)requests=[...Array.from({length:total},(_,i)=>i),'normal','sat','home','source'];
 for(let k of requests){
  let i=Number(k);
  if(Number.isNaN(i)){
   await page.evaluate(layer=>{
    cityQA.atlasUI.setTime('day');cityQA.go('俯瞰',0,0,layer==='sat'?4300:1350,25,layer==='sat'?71:31,29,0);
    document.querySelector('[data-style="'+layer+'"]').click()
   },k)
  }else{
   await page.evaluate(([i,hour])=>{
    cityQA.visit(i,0);cityQA.atlasUI.setTime(hour)
   },[i,times[i]||'day']);
  }
  await page.waitForTimeout(315);await ready(page,400);
  if(k==='sat')await page.waitForFunction(()=>[...cityQA.tiles.tiles.values()].every(v=>!v.wait));
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
  await page.screenshot({path:folder+'/'+k+'.jpg',quality:89,timeout:50000});
  console.log(k,JSON.stringify(await page.evaluate(()=>cityQA.report)));
 }
 if(page.errors.length)process.exitCode=1
}finally{await browser.close()}
