import {chromium} from 'playwright-core'
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {wgs,local} from '../viewer/geo.mjs'
const bin=process.env.LOCALAPPDATA+'/ms-playwright'
const browser=await chromium.launch({executablePath:process.env.BROWSER||bin+'/'+fs.readdirSync(bin).find(n=>/^chromium-\d+/.test(n))+'/chrome-win64/chrome.exe',headless:true,args:['--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
const result={areas:[],errors:[]}
const url='http://127.0.0.1:18761/'
try{
 const ref=JSON.parse(fs.readFileSync('checks/metric.json'))
 for(const p of ref.checks){
  const [ex,no]=local(...p.wgs84,ref.origin)
  assert(Math.hypot(ex-p.x,no-p.y)<.001)
  const [a,b]=wgs(p.x,p.y,ref.origin)
  assert(Math.hypot(a-p.wgs84[0],b-p.wgs84[1])<1e-8)
 }
 const page=await browser.newPage({viewport:{width:1320,height:840}})
 page.on('pageerror',e=>result.errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')result.errors.push(m.text().slice(0,800))})
 page.on('response',r=>{if(r.status()>=400)result.errors.push([r.status(),r.url()])})
 await page.goto(pathToFileURL('成都模型预览.html').href)
 result.gallery=await page.locator('article').count()
 assert(result.gallery===15&&await page.locator('tbody tr').count()===20)
 await page.screenshot({path:'checks/guide.jpg',quality:88})
 await page.locator('tbody th a').first().click()
 const ready=async()=>{await page.waitForSelector('#startup[hidden]',{state:'attached',timeout:35000});await page.waitForTimeout(600)}
 await ready()
 assert.equal(await page.locator('#place').innerText(),'简阳市')
 await page.goto(url+'?spot=19&layer=home');await ready()
 assert.equal(await page.locator('#place').innerText(),'长城园 · 住宅')
 assert.equal(await page.locator('.styles .sel').innerText(),'住宅')
 await page.click('#help');assert(await page.locator('#intro').isVisible())
 const response=await page.request.get(url+'SOURCES.md')
 assert(response.ok()&&(await response.text()).includes('1,928,701'))
 await page.keyboard.press('Escape')
 const report=JSON.parse(fs.readFileSync('checks/districts.json'))
 for(const area of Object.keys(report)){
  await page.click('#areas')
  await page.locator('#matches').getByText(area,{exact:true}).click()
  await page.waitForFunction(name=>document.getElementById('place').textContent===name,area,{timeout:6000})
  await page.waitForTimeout(1340)
  const msg=await page.locator('#status').innerText()
  if(msg.includes('异常'))result.errors.push(msg)
  result.areas.push(area);console.log(area,await page.locator('#metric').innerText())
 }
 await page.setViewportSize({width:414,height:884})
 await page.goto(url+'?spot=20');await ready()
 await page.screenshot({path:'checks/portrait.jpg',quality:86})
 await page.goto(url+'?spot=15');await ready()
 await page.screenshot({path:'checks/campus-mobile.jpg',quality:86})
 assert.equal(result.errors.length,0)
}finally{
 fs.writeFileSync('checks/interaction.json',JSON.stringify(result,null,2))
 console.log(result)
 await browser.close()
}
