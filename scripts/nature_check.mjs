/** Inspect and walk the Chengdu Natural History Museum, using production
 * collision queries and the local Rust service. No site bundle is written.
 * Commands: node scripts/nature_check.mjs gallery frontAir canalAir night show
 * For manual shots pass name,x,y,yaw,tilt,offset,FOV in the forecourt frame.
 */
import {openBrowser,setup} from './shots.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
import {strict as assert} from 'node:assert'

const {VIEWER='http://127.0.0.1:18763/',AA=1,W=1152,H=714,SNAP=1,SOURCE=1,HH='day',RUN=''}=process.env
const D=Math.PI/180,ax=-135.246058*D,c=Math.cos(ax),s=Math.sin(ax),angle=Math.atan2(.65,.76)
const n=num=>+num.toFixed(4)
const coord=(x,y)=>[n(7520+x*c-y*s),n(2300+x*s+y*c)]
const hall=(u,v)=>[4+u*Math.cos(angle)-v*Math.sin(angle),-25+u*Math.sin(angle)+v*Math.cos(angle)]
const landing=(x,y,bearing=0,tilt=12,level=.19,fov=68)=>[...coord(x,y),n((bearing-ax/D+360)%360),tilt,level,fov]
const shots={
 front:[25.1,-80.71,-21.2,17.6,.187,68],
 show:[-15.78,-81.22,15.6,18,.18,74],
 canopy:[19.68,-59.5,-24.95,12,.34,67],
 entrance:[10.7,-46.81,-12.9,14,1.21,74],
 pool:[-57.72,-76.2,338,14,.23,72],
 edge:[-100.18,-62.36,43,8,.23,71],
 gate:[-103.6,-15.9,133,15,.21,73],
 canal:[-81.5,33.94,128,15,.22,74],
 flower:[-69.1,61.9,144.8,6,.24,72],
 garden:[-65.41,29.56,132.7,14.5,.24,70],
 hall:[...hall(-.6,9.81),-angle/D,18,1.06,74],
 low:[...hall(-.59,6.42),-angle/D-4,33,1,74],
 map:[...hall(.41,20.3),-angle/D-4,-15,.90,68],
 desk:[...hall(-3.19,19.41),-angle/D-60,0,.94,74],
 fly:[...hall(-3.19,18.27),-angle/D+19,40,.95,74],
 foyer:[...hall(-1.6,17.41),-angle/D+12,10,.94,74],
 atrium:[...hall(-3.48,31.44),-angle/D+165,22,.87,74],
 lift:[...hall(.748,30.),-angle/D-5,17,.84,74],
 stair:[...hall(-3.89,21.42),-angle/D-7,14,1.11,75],
 bridge:[...hall(-1.3,53.26),180-angle/D,-8,11.07,73],
 gallery:[...hall(1.1,74.06),-angle/D-97,8,10.99,72],
 high:[...hall(-53.45,66.11),-angle/D+84,-4,19.16,73],
 pondside:[-123.73,-27.71,105,9,.22,71],
 frontAir:[-9.6,-4.74,212,-132,19.2,16.8,43],
 canalAir:[-23.34,16.7,183,31.2,16.4,16.5,43],
 siteAir:[-25,-8,352,-148.7,61,4.95,45],
 roofAir:[-13,13,253,ax/D,83,9.2,57]
}
const hallPath=[[7.15,-60.02],[7.15,-49.77],[7.15,-34.19],[7.15,-23.12],hall(-2.19,10.1),
 hall(-4.38,19.09),hall(-5.73,24.81),hall(-8.015,27.93),hall(-8.014,30.07),hall(-8.014,51.38),hall(-8.014,53.23),hall(.61,53.23),
 hall(.61,60.9),hall(.61,66.46),hall(.61,73.55),hall(-13.1,73.03),hall(-40.13,69.53),hall(-50.7,67.33),hall(-62.33,63.16)]
const routes={
 cross:['front','mask',...hallPath],
 descend:['high',...hallPath.slice(0,-1).reverse(),[7.15,-79.13]],
 ramp:['front',[24.,-73.04],[32.57,-69.13],[32.57,-49.43],[19.,-46.04],[8.,-40.32],[7.15,-23.16]],
 edgeway:['front',[-41.6,-72.36],[-79.3,-72.36],[-94.2,-60.7],[-109.8,-37.9],[-108.04,-16.04]],
 keyboard:['map','keys'],
 tableloop:['map',hall(.41,19.25),hall(4.20,19.25),hall(4.20,28.48),hall(-4.85,28.48),
   hall(-4.85,20.15),hall(-3.16,18.97),hall(.41,19.25),hall(.41,20.3)],
 stairs2:['desk',hall(-5.661,27.37),hall(-5.661,29.64),hall(-5.661,51.82),
   hall(-5.661,53.26),hall(-8.015,53.26),hall(-8.015,50.51),hall(-8.015,29.11),hall(-5.661,27.37)],
 galleryloop:['bridge',hall(4.62,53.26),hall(4.62,17.83),hall(-3.8,15.23)],
 gardenloop:['gate',[-108.9,-9.9],[-67.1,27.8],[-36.1,60.2],[-2.3,83.3],
  [-20.4,98.5],[-61.3,69.4],[-69.1,61.9],[-77.3,49.3],[-93.9,18.3],
  [-102.3,9.8],[-143.5,-19.4],[-108.9,-9.9]]
}
const here=(x,z)=>[n((x-7520)*c+(-z-2300)*s),n(-(x-7520)*s+(-z-2300)*c)]
async function maskCheck(page){
 const status=await page.evaluate(()=>{
  const tiles=cityQA.tiles,site=tiles.places,group=site.groups.get('nature')
  const ids=group.children.flatMap(m=>m.userData.place.replaces||[])
  const originals=new Map()
  function verify(state){
   const ok={}
   for(const t of tiles.tiles.values()){
    const mesh=t.blocks?.children[0]
    if(!mesh)continue
    const rows=mesh.userData.rows,ix=mesh.geometry.index.array
    for(const [i,[end,id]] of rows.entries())if(ids.includes(id)){
     const from=3*(rows[i-1]?.[0]||0),chunk=ix.subarray(from,3*end)
     if(state===0){
      const src=mesh.userData.disabled?.find(it=>it[0]===from)?.[1]
      if(src)originals.set(id,src.slice())
     }
     const src=originals.get(id)
     ok[id]=src?.length===chunk.length&&chunk.every((n,j)=>n===src[state===1?j:0])
    }
   }
   return ids.filter(k=>!ok[k])
  }
  const hidden=verify(0)
  group.visible=false;site.synchronise()
  const restored=verify(1)
  group.visible=true;site.synchronise()
  const again=verify(2)
  return {ids:ids.length,hidden,restored,again}
 })
 console.log('mask',status)
 if(status.ids!==15||status.hidden.length||status.restored.length||status.again.length)process.exitCode=2
}
async function stepKeys(page){
 // Go forward using the browser controls, collide with the relief plinth,
 // then reverse. Query the in-game camera rather than emulating its motion.
 const read=()=>page.evaluate(()=>{
  const f=cityQA.foot
  return {x:f.eye.x,n:-f.eye.z,floor:f.floor-7.06,travel:f.distance,active:f.active&&!f.pending}
 })
 const start=await read()
 await page.keyboard.down('w')
 try{
  await page.waitForFunction(()=>cityQA.foot.distance>1.62,null,{timeout:7000})
  await page.waitForTimeout(720)
 }finally{await page.keyboard.up('w')}
 const end=await read(),[x,north]=here(end.x,-end.n)
 const along=-(x-4)*Math.sin(angle)+(north+25)*Math.cos(angle)
 assert(end.active&&end.travel>1.62&&along<22.23&&Math.abs(end.floor)<.024,'Relief plinth did not stop forward walking')
 await page.keyboard.down('s')
 try{
  await page.waitForFunction(d=>cityQA.foot.distance>d+.65,end.travel,{timeout:6000})
 }finally{await page.keyboard.up('s')}
 const back=await read()
 assert(back.active&&Math.hypot(back.x-end.x,back.n-end.n)>.6&&Math.abs(back.floor)<.024,'No reverse from relief')
 console.log('keys W/S',JSON.stringify({forward:n(Math.hypot(end.x-start.x,end.n-start.n)),blockedAt:n(along),reverse:n(Math.hypot(back.x-end.x,back.n-end.n))}))
}
async function follow(page,to){
 const report=await page.evaluate(([x,n])=>{
  const f=cityQA.foot,dx=x-f.eye.x,dz=-n-f.eye.z,len=Math.hypot(dx,dz)
  let maxStep=0,maxDrift=0,start=f.floor,stuck=0,up=0,down=0
  for(let i=0;i<len/.076+30;i++){
   const u=x-f.eye.x,v=-n-f.eye.z,d=Math.hypot(u,v)
   if(d<.082)break
   f.check()
   if(!f.move(u*.076/d,v*.076/d)){stuck++;break}
   f.eye.y=f.floor+1.64
   if(f.floor-start>.13)up++
   if(start-f.floor>.13)down++
   maxStep=Math.max(maxStep,Math.abs(start-f.floor));start=f.floor
   if(len>0)maxDrift=Math.max(maxDrift,Math.abs(u*dz-v*dx)/len)
  }
  f.face()
  return [x-f.eye.x,-n-f.eye.z,f.eye.x,f.eye.z,f.floor,maxStep,maxDrift,f.distance,stuck,up,down]
 },coord(...to))
 const [u,v,x,z,y,step,dev,dist,stuck,up,down]=report
 const drift=n(Math.hypot(u,v))
 console.log('walk',JSON.stringify([to.map(n),here(x,z),n(y-7.06),drift,n(step),n(dev),n(dist),up,down]))
 if(drift>.12||step>.268||stuck){process.exitCode=2;return false}
 return true
}
async function memoryPreview(page){
 const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,target:'es2022',format:'esm',write:false})
 await page.route(/\/(app|candidate)\.js(\?.*)?$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
}
let browser
try{
 browser=await openBrowser()
 const page=await setup(browser,+W,+H)
 if(+SOURCE)await memoryPreview(page)
 page.on('console',msg=>{if(msg.type()==='error'&&msg.text().includes('Shader'))console.log(msg.text().slice(-900))})
 const list=process.argv.slice(2)
 if(!list.length)list.push('cross','descend','ramp','edgeway','galleryloop','gardenloop','tableloop','stairs2','keyboard')
 let start=true,skip=false
 for(const param of list.flatMap(v=>routes[v]||v)){
  if(Array.isArray(param)){if(!skip)skip=!await follow(page,param);continue}
  skip=false
  if(param==='keys'){await stepKeys(page);continue}
  if(param==='mask'){await maskCheck(page);continue}
  if(['night','gold','day'].includes(param)){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),param)
   await page.waitForTimeout(879)
   continue
  }
  const [name,...raw]=param.split(','),air=name.endsWith('Air')
  const values=raw.length?raw.map(Number):shots[name]||[]
  assert(/^[a-z0-9_-]+$/i.test(RUN+name)&&values.length>=(air?6:4)&&values.every(Number.isFinite),'Unknown shot or invalid coordinates '+name)
  const walk=landing(...(air?shots.front:values))
  if(start){
   const q=new URLSearchParams({qa:1,aa:AA,walk:walk.join(','),hour:HH,clean:1,traffic:0,walkers:0})
   await page.goto(VIEWER+'?'+q,{waitUntil:'domcontentloaded'})
   await page.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.tiles.places.groups.get('nature')?.visible,null,{timeout:85000})
   await page.waitForTimeout(1510)
   start=false
  }else if(!air){
   await page.evaluate(w=>{
    const f=cityQA.foot
    if(f.active)f.stop(false)
    f.start(w)
   },walk)
   await page.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:26000})
  }
  if(air){
   const [x,y,d,b,t,z,f=43]=values
   const pose=[...coord(x,y),d,b,t,z,0,false,f]
   await page.evaluate(p=>cityQA.go('成都自然博物馆',...p),pose)
   console.log(name,pose.slice(0,6))
  }
  await page.waitForTimeout(air?1267:475)
  await page.waitForFunction(()=>cityQA.ready,null,{timeout:10500}).catch(()=>{})
  const info=await page.evaluate(()=>{
   const {foot:f,report:r}=cityQA
   return {coords:f.active?f.coords:null,adjust:f.adjusted,level:+(f.floor-7.06).toFixed(3),errors:r.errors,trees:r.nearTrees,draws:r.draws}
  })
  console.log(name,JSON.stringify(info))
  if(info.errors.length||!air&&(!info.coords||!Number.isFinite(info.adjust)||info.adjust>.4))process.exitCode=2
  if(+SNAP){
   fs.mkdirSync('checks/nature',{recursive:true})
   await page.screenshot({path:'checks/nature/'+RUN+name+'.jpg',quality:94,timeout:56000})
  }
 }
 if(page.errors.length){console.log('errors',page.errors.slice(0,3));process.exitCode=2}
}finally{await browser?.close()}
