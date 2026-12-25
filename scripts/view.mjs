import {chromium} from 'playwright-core'
import fs from 'node:fs'
const bin=process.env.LOCALAPPDATA+'/ms-playwright'
const browser=await chromium.launch({executablePath:process.env.BROWSER||bin+'/'+fs.readdirSync(bin).find(n=>/^chromium-\d+/.test(n))+'/chrome-win64/chrome.exe',headless:true,args:['--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows']})
try{
const width=Number(process.env.W||1380),height=Number(process.env.H||820)
const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1})
page.on('pageerror',e=>console.log('ERROR',e.message,e.stack?.slice(0,280)))
page.on('console',m=>{if(['error','warning'].includes(m.type()))console.log(m.type(),m.text().slice(0,1400))})
page.on('requestfailed',rq=>console.log(rq.url(),rq.failure()))
const snap=async name=>{
 await page.waitForTimeout(600)
 await page.screenshot({path:'checks/'+name+'.jpg',quality:93,timeout:45000})
 console.log(name,await page.locator('#metric').innerText(),await page.locator('#status').innerText())
}
await page.goto('http://127.0.0.1:18761/',{waitUntil:'domcontentloaded'})
await page.waitForSelector('#space canvas')
console.log(await page.evaluate(()=>{const g=document.querySelector('#space canvas').getContext('webgl2');return g?.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}))
await page.waitForSelector('#startup[hidden]',{state:'attached',timeout:40000})
await page.waitForTimeout(2300)
await snap('IFS')
for(const item of process.argv.slice(2)){
 if(item==='pick'){
  for(const [i,j] of [[.5,.49],[.53,.45],[.48,.5],[.54,.54],[.46,.55],[.55,.42],[.6,.52],[.4,.4]]){
   await page.mouse.click(width*i,height*j);await page.waitForTimeout(250)
   if(await page.locator('#inspect').isVisible())break
  }
  console.log('detail',await page.locator('#inspect').textContent())
  if(await page.locator('#inspect').isVisible()){
   const evt=page.waitForEvent('download',{timeout:6500})
   await page.locator('#inspect button.action').nth(1).click()
   const dl=await evt;await dl.saveAs('checks/'+dl.suggestedFilename());console.log('Export',dl.suggestedFilename())
  }
  await snap('pick');await page.keyboard.press('Escape')
 }else if(item==='block'){
  await page.mouse.click(width*.5,height*.50);await page.waitForTimeout(300);
  console.log('housing',await page.locator('#inspect').textContent());
  await snap('apartment');
  for(const button of [page.locator('#inspect button.action').nth(1),page.locator('#inspect button.action').last()]){
   const evt=page.waitForEvent('download',{timeout:15000});
   await button.click({timeout:5000});
   const dl=await evt;await dl.saveAs('checks/'+dl.suggestedFilename());console.log('Export',dl.suggestedFilename())
  }
  await page.keyboard.press('Escape')
 }else if(item==='site'){
  await page.mouse.click(width*.5,height*.5);await page.waitForTimeout(200)
  console.log('stage',await page.locator('#inspect').textContent())
  await snap('site');await page.keyboard.press('Escape')
 }else if(item==='geo'){
  await page.fill('#search','104.051785, 30.658383');await page.keyboard.press('Enter');await page.waitForTimeout(2400);await snap('geo')
 }else if(['home','source','sat','normal'].includes(item)){
  if(!await page.locator('#layersPanel').isVisible())await page.click('#layers')
  await page.click('[data-style="'+item+'"]');await page.waitForTimeout(1700);await snap(item);await page.keyboard.press('Escape')
 }else if(item==='measure'){
  await page.click('#ruler');await page.mouse.click(width*.42,height*.62);await page.mouse.click(width*.58,height*.57);await snap('measure');await page.keyboard.press('Escape')
 }else if(item==='search'){
  await page.fill('#search','成都东软学院');await page.keyboard.press('Enter');await page.waitForTimeout(3500);await snap('search')
 }else{
  await page.click('#more');await page.locator('#sights button').nth(+item).click()
  await page.waitForTimeout(2900);await snap('place'+item)
 }
}
}finally{await browser.close()}
