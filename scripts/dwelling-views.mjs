/** Reproduce fixed walk views from the running Rust service. Serve both the
 * private test entry and the esbuild output to Playwright from memory.
 * Example: node scripts/dwelling-views.mjs nanyuan qingyang shuangnan
 * REFERENCE=<commit> uses only the residential modules from a reference
 * commit, keeping the city, time, camera and all other code identical.
 */
import {openBrowser, setup} from './shots.mjs'
import {build} from 'esbuild'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {basename} from 'node:path'
const {W=1250,H=792,AA=2,REFERENCE='',RUN=REFERENCE?'before':'after',
 SNAP=1,DETAIL=0,WAIT=470,DUMP=0,HH='day'}=process.env
const out='checks/dwellings'
const url='http://127.0.0.1:18763/'
const poses={
 nanyuan:[1444.0637,-3373.9177,180.4163,16,.15,65],
 shuangnan:[-3259.332,-1516.5077,269.8715,17,.15,65],
 zijing:[-1253.6753,-4116.3753,209.4846,18,.15,65],
 qingyang:[-2085.5508,1414.672,210.1773,18,.15,65],
 xian:[-1787.3943,806.7654,209.981,18,.15,65],
 shierqiao:[-2152.6162,1188.4953,215.8706,18,.15,65],
 huarun:[5152.545,-1005.9985,.8571,18,.15,65],
 jinxiudongfang:[5093.434,383.3922,73.924,18,.15,65],
 qingyi:[-2134.7617,1386.5252,209.9494,18,.15,65],
 xinjing:[-271.344,-2674.3796,214.8629,18,.15,65],
 alleyQ:[-2083.24466,1410.91936,261.6008,12,.15,70],
 wallQ:[-2085.06909,1409.13458,212.15227,11,.15,63],
 alleyN:[1449.84416,-3376.6246,230.92306,14,.15,68],
 alleyS:[-2144.68381,1180.69266,278.19153,14,.15,73],
 portalD:[-3263.67959,-1519.91744,306.0451,11,.15,68],
 gateH:[5095.77847,382.71492,63.31432,10,.15,72],
 xilight:[-1812.96,759.68,30.9,17,.16,68],
 court:[-2216.97,1513.93,29.06,18,.16,67],
 furong:[-1563.49,1316.76,117.51,18,.16,67],
 sunny:[-2345.04,1276.03,88.5,17,.16,68],
 garden2:[1457.02,-3443.97,114.64,18,.15,71],
 garden3:[7280.72,937.02,112.2,17,.15,68],
}
if(!/^[a-zA-Z0-9-]+$/.test(RUN)||REFERENCE&&!/^[0-9a-f]{7,40}$/.test(REFERENCE))throw Error('Use a short RUN label or a git hash')
const original=fs.readFileSync('viewer/next/index.html','utf8')
const body=original.replace('src="./app.js"','src="./dwelling-lab.js"')
if(body===original)throw Error('Test entry could not be installed')
const bundle=await build({entryPoints:['viewer/next/main.js'],bundle:true,write:false,format:'esm',
 plugins:[{name:'residential-survey',setup(api){
  if(REFERENCE)api.onLoad({filter:/[\\/](homes|alley|foyer|balconies|patterns|aptstyle|vestibules|towerbay|fittings)\.(js|mjs)$/},({path})=>{
   return {contents:execFileSync('git',['show',REFERENCE+':viewer/next/'+basename(path)],{encoding:'utf8'})}
  })
  api.onLoad({filter:/[\\/]instances\.js$/},({path})=>{
   const contents=fs.readFileSync(path,'utf8')
    .replace('let list=[];', 'const start=performance.now();window.houseMetrics={houses:[],ms:0,masked:0,skipped:0};let list=[];')
    .replace('if(ds>r*r||a<9||this.tiles.places.replaced.has(e[1]))continue;', 'if(ds>r*r||a<9)continue;if(this.tiles.places.replaced.has(e[1])){window.houseMetrics.skipped++;continue}')
    .replace('if(l.p!==before)this.total++', 'if(l.p!==before)this.total++;if(this.tiles.places.replaced.has(h.id))window.houseMetrics.masked++;if(s<84)window.houseMetrics.houses.push({s,h,level,parts:l.p-before});')
    .replace('windowPools(this.outlets)','windowPools(this.outlets);window.houseMetrics.ms=performance.now()-start;window.houseMetrics.cap=detailView.housing')
   return {contents}
  })
 }}]})
const browser=await openBrowser()
try{
 const page=await setup(browser,+W,+H)
 await page.route(url+'dwelling-lab.html*',r=>r.fulfill({contentType:'text/html',body}))
 await page.route(url+'dwelling-lab.js',r=>r.fulfill({contentType:'text/javascript',body:bundle.outputFiles[0].text}))
 const args=process.argv.slice(2)
 let boot=true
 const reports={}
 for(const arg of args.length?args:Object.keys(poses)){
  const [key,...nums]=arg.split(',')
  if(['night','gold','day'].includes(key)){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),key)
   await page.waitForTimeout(890)
   continue
  }
  if(!/^[a-zA-Z0-9-]+$/.test(key))throw Error('Bad sample key')
  const location=poses[key]||nums.map(Number)
  if(location.length<3||location.some(v=>!Number.isFinite(v)))throw Error('Bad walk '+arg)
  if(boot){
   boot=false
   const q=new URLSearchParams({walk:location.join(','),hour:HH,qa:1,clean:1,aa:AA,walkers:0,traffic:0})
   await page.goto(url+'dwelling-lab.html?'+q,{waitUntil:'domcontentloaded'})
  }else await page.evaluate(args=>{
   const f=cityQA.foot
   if(f.active)f.stop(false)
   f.start(args)
  },location)
  await page.waitForFunction(()=>window.cityQA?.foot?.active&&!cityQA.foot.pending&&window.houseMetrics?.cap,null,{timeout:95000})
  await page.waitForTimeout(362)
  await page.waitForFunction(()=>cityQA.ready&&!cityQA.arch.pending,null,{timeout:43000})
  await page.waitForTimeout(+WAIT)
  if(+SNAP){
   fs.mkdirSync(out,{recursive:true})
   await page.screenshot({path:out+'/'+RUN+'-'+key+'.jpg',quality:96,timeout:60000})
  }
  const data=await page.evaluate(detail=>{
   const {foot,arch,report}=cityQA,f=foot.eye,{houses,ms,cap}=houseMetrics
   const {masked,skipped}=houseMetrics,replaced=cityQA.tiles.places.replaced.size
   const list=[]
   for(const {h,level,parts} of houses){
    if(!h.porch)continue
    const {cx,cz,ux,uz,w,x,clear,j}=h.porch,dx=f.x-cx,dz=f.z-cz
    const ahead=dz*ux-dx*uz,along=dx*ux+dz*uz,d=Math.hypot(dx,dz)
    const labels=[h.id,h.label,h.form,h.mode,h.kind,h.levels,h.src,h.floors,h.seed,h.pitch]
    const pos=[d,ahead,along,x,w,clear,h.porch.e.len].map(t=>+t.toFixed(2))
    const data={}
    if(detail){
     const sample=(u,v)=>h.sample?.(cx+u*ux-v*uz,cz+u*uz+v*ux)
     const grades=[sample(0,.25),sample(-w*.5,.25),sample(w*.5,.25),sample(0,2.219)]
     Object.assign(data,{grades,tower:[h.foot,h.base,h.top,h.height],parent:h.parent,bays:h.porch.e.bays,
       vendors:h.porch.e.vendors?.length,door:h.fronts?.some(a=>a[3]==='entry')})
    }
    list.push({labels,level,parts,pos,xy:[cx,-cz,Math.atan2(uz,ux)*180/Math.PI],j,...data})
   }
   list.sort((a,b)=>a.pos[0]-b.pos[0])
   const {view,draws,pieces,triangles,streetItems,errors}=report
   const tags=arch.forms.tag.array,extra={}
   for(let i=0;i<pieces;i++){const t=tags[i];if(t>54)extra[t]=(extra[t]||0)+1}
   return {coords:foot.coords,adj:foot.adjusted,pieces,glass:arch.forms.glass.count,
    draws,triangles,ms:+ms.toFixed(1),streetItems,extra,near:list.slice(0,detail||1),errors,masked,replaced,skipped,
    cap:[cap.initial-cap.parts,cap.initialPlants-cap.foliage,arch.fittings.groups.get('fanGuard')?.count||0]}
  },+DETAIL)
  console.log(key,JSON.stringify(data))
  reports[key]=data
  if(data.errors.length||page.errors.length||data.masked||data.adj>1.5)process.exitCode=2
 }
 if(+DUMP){fs.mkdirSync(out,{recursive:true});fs.writeFileSync(out+'/'+RUN+'.json',JSON.stringify(reports,null,1))}
}finally{await browser.close()}
