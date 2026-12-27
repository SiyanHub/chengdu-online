/** Local integration test and actual WebGL renders. All images are unmodified app output. */
import {chromium} from 'playwright-core'
import fs from 'node:fs'
const bin=process.env.LOCALAPPDATA+'/ms-playwright'
export const app=process.env.VIEWER||'http://127.0.0.1:18761/next/index.html'
export const target=process.env.OUT||'checks/v2'
export const pause=ms=>new Promise(r=>setTimeout(r,ms))
export async function openBrowser(){
 return chromium.launch({executablePath:process.env.BROWSER||bin+'/'+fs.readdirSync(bin).find(n=>/^chromium-\d+/.test(n))+'/chrome-win64/chrome.exe',headless:true,args:['--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--force-color-profile=srgb']})
}
export async function setup(browser,width,height,options={}){
 let errors=[];
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:Number(process.env.DPR||1),...options})
 page.on('pageerror',e=>{console.log('ERROR',e.message,e.stack?.slice(0,220));errors.push(e.message)})
 page.on('console',m=>{if(m.type()==='error'||(m.type()==='warning'&&!m.text().includes('GPU stall'))){console.log(m.type(),m.text().slice(0,1800));if(m.type()==='error')errors.push(m.text().slice(0,620))}})
 page.on('requestfailed',rq=>{if(!rq.failure()?.errorText?.includes('ERR_ABORTED'))console.log(rq.url(),rq.failure())})
 page.errors=errors;
 return page
}
export async function ready(page,wait=500){
 await page.waitForFunction(()=>window.cityQA?.ready,{},{timeout:45000})
 await page.evaluate(()=>document.fonts.ready)
 await page.waitForTimeout(wait)
}
export async function snap(page,name,wait=500){
 await ready(page,wait)
 let report=await page.evaluate(()=>cityQA.report)
 const path=target+'/'+name+'.jpg'
 await page.screenshot({path,quality:Number(process.env.QUALITY||94),timeout:50000})
 console.log(name,JSON.stringify(report))
 return report
}
export async function main(){
 const width=Number(process.env.W||1432),height=Number(process.env.H||854)
 fs.mkdirSync(target,{recursive:true})
 const browser=await openBrowser()
 try{
 const page=await setup(browser,width,height)
 const q=new URLSearchParams(process.env.Q||'')
 q.set('qa',1)
 await page.goto(app+'?'+q,{waitUntil:'domcontentloaded'})
 const wait=Number(process.env.WAIT||850)
 await ready(page,wait)
 console.log(await page.evaluate(()=>{const g=document.querySelector('#space canvas').getContext('webgl2');return g?.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}))
 let reports={}
 for(const action of process.argv.slice(2)){
  const [a,...rest]=action.split(':')
  if(/^\d+$/.test(a)){
   await page.evaluate(i=>cityQA.visit(i,0),Number(a))
   await page.waitForTimeout(300);await ready(page,wait)
  }else if(['night','gold','day'].includes(a)){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),a)
   await page.waitForTimeout(620)
  }else if(a==='lens'){
   await page.evaluate(fov=>{cityQA.camera.fov=fov;cityQA.camera.updateProjectionMatrix();cityQA.wake()},Number(rest[0]))
  }else if(a==='go'){
   await page.evaluate(data=>cityQA.go('自由浏览',...data,0),rest[0].split(',').map(Number))
   await page.waitForTimeout(400);await ready(page,wait)
  }else if(a==='size'){
   const [w,h]=rest[0].split(',').map(Number);await page.setViewportSize({width:w,height:h});await page.waitForTimeout(450)
  }else if(a==='find'){await page.locator('#search').fill(rest.join(':'));await page.waitForTimeout(560)}
  else if(a==='identity'){console.log(await page.evaluate(()=>({object:document.querySelector('#inspect').dataset.current,heading:document.querySelector('#inspect h2')?.textContent,options:document.querySelector('#matches').innerText.slice(0,140)})))}
  else if(a==='click'){await page.locator(rest.join(':')).first().click({timeout:Number(process.env.CLICK_LIMIT||7000)});await page.waitForTimeout(400)}
  else if(a==='pick'){const [x,y]=rest[0].split(',').map(Number);await page.mouse.click(x,y);await page.waitForTimeout(240)}
  else if(a==='key'){await page.keyboard.press(rest[0]);await page.waitForTimeout(410)}
  else if(a==='wait'){await page.waitForTimeout(+rest[0])}
  else if(a==='check'){console.log(await page.evaluate(()=>({errors:cityQA.tiles.errors,models:cityQA.scene.children.map(g=>[g.name||g.children[0]?.name,g.visible]).filter(([name])=>name)})))}
  else reports[a]=await snap(page,a,wait)
 }
 if(process.env.REPORT)fs.writeFileSync(process.env.REPORT,JSON.stringify({reports,errors:page.errors},null,2))
 if(page.errors.length)process.exitCode=2
 }finally{await browser.close()}
}
if(process.argv[1].endsWith('shots.mjs'))main().catch(e=>{console.error(e);process.exitCode=1})

