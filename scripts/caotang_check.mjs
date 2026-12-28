/** Test only. Normal mode loads the in-memory source with a temporary place
 * reference. SOURCE=0 exercises the actual distribution after integration.
 * Accepts a route name or name,x,y,yaw,tilt,offset,fov in the local metre frame.
 * Set MODEL to test a local GLB without changing the running server.
 */
import {openBrowser,setup} from './shots.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
import {strict as assert} from 'node:assert'

const {VIEWER='http://127.0.0.1:18763/',AA=1,W=1152,H=714,SNAP=1,SOURCE=1,HH='day',RUN=''}=process.env
const D=Math.PI/180,ax=-32.6*D,c=Math.cos(ax),s=Math.sin(ax)
const n=num=>+num.toFixed(4)
const coord=(x,y)=>[n(-3710+x*c-y*s),n(311+x*s+y*c)]
const landing=(x,y,bearing=0,tilt=7,level=.23,fov=68)=>[...coord(x,y),n((bearing-ax/D+360)%360),tilt,level,fov]
const home=(u,v)=>[17.975+u*Math.cos(11.003*D)-v*Math.sin(11.003*D),97.357+u*Math.sin(11.003*D)+v*Math.cos(11.003*D)]
const shots={
 pond:[-2.011,-62,4.21,6,.55,62],
 humble:[14.641,85.611,12.472,2.07,1.81,68],
 gateNight:[-1.53,-86.33,-5.03,9,-.50,64],
 stoneNight:[21.741,52.925,61.5,2.6,2.01,53],
 deskNight:[...home(-2.651,-.712),-13.28,-19.6,2.07,73],
 west:[-32.69,8.5,1.83,3,2.13,66],
 east:[13.97,26.28,9.83,6,1.43,64],
 field:[10.23,43.86,117,3,1.66,71],
 quarterAir:[47.346,19.53,305.,32.,53.,8.99,44],
 eastAir:[104.,51.7,129.,36.,53.,8.66,45],
 stone:[21.741,52.925,61.5,2.6,2.01,53],
 calligraphy:[22.433,53.301,61.5,1,2.01,57],
 portal:[96.896,50.239,-117.026,8,1.17,76],
 mosaic:[94.484,49.738,152.973,2,1.17,65],
 bamboo:[73.785,38.327,62.973,4,1.32,68],
 approach:[11.66,-98.50,-43.54,7,-.72,65],
 inside:[...home(0,-1.45),-11.003,-12,2.05,77],
 desk:[...home(-2.651,-.966),-10.8,-14.96,2.03,77],
 bed:[...home(2.639,-1.367),-10.,-17,2.05,74],
 kids:[...home(-5.343,-1.316),-12.,-18.,2.05,76],
 cook:[...home(5.172,-1.275),-10.,-14,2.05,73],
 rooms:[...home(5.86,-.717),-101,1,2.,77],
 yard:[13.92,74.433,-57.32,6,1.96,72],
 plum:[12.75,83.83,31.,5,1.82,69],
 gate:[-1.53,-86.33,-5.03,9,-.50,64],
 screen:[5.17,-83.03,-138.26,8,-.34,66],
 bridge:[-1.99,-66.56,.05,11,-.2,64],
 lobby:[-.74,-44.77,5.6,6,.30,69],
 study:[.36,-35.02,-3.21,7,1.26,76],
 patio:[-.60,-21.39,-2.,6,1.1,63],
 cloister:[-15.72,-28.12,-1.,6,1.98,66],
 poem:[-.83,-7.51,1.52,11,1.05,76],
 rear:[-.51,9.68,-1.01,9,.71,68],
 chaimen:[-.56,21.983,.23,9,1.38,65],
 gong:[-1.28,33.982,-1.23,7,1.69,68],
 shrine:[-2.05,47.479,-3.56,7,2.09,77],
 stele:[17.391,50.727,61.50,8,1.78,61],
 wood:[21.563,58.308,-21.12,7,2.2,61],
 hut:[15.264,83.972,12.112,5,1.88,67],
 flower:[33.65,18.69,65.,5,1.53,62],
 temple:[87.29,45.169,62.91,7,1.31,63],
 mainAir:[-1.84,-10.33,176,-18.1,54,9.92,42],
 siteAir:[36.9,12.732,321,-13.2,56,9.26,44],
 courtAir:[-.594,-15.2,66.55,-11.57,42.61,10.43,46],
 hutAir:[17.62,89.94,42.3,-17.22,37.7,8.93,43],
 roofAir:[22.73,8.965,226,-32.6,85.,6.93,56]
}
const path=[
 [-2.53,-81.64],[-2.32,-79.84],[-2.4,-76.211],[-2.56,-73.18],
 [-2.231,-59.446],[-2.006,-47.66],[-1.591,-40.74],[.10,-37.64],[3.798,-36.318],
 [3.945,-34.381],[3.739,-32.15],[3.213,-28.696],[2.018,-26.34],[-.927,-22.29],
 [-.894,-8.38],[1.616,-4.667],[1.608,.32],[1.624,4.184],[-.641,7.86],
 [-.486,12.846],[-.571,24.06],[-.561,28.78],[-.519,31.443],[-.811,41.21],[-1.636,48.633]]
const through=[[7.3,44.1],[13.7,48.0],[21.5,52.9],[21.38,59.142],[16.88,71.735],
  [13.92,74.433],[9.67,77.16],[11.955,82.52],[16.524,86.94],[18.391,90.843],
  [18.762,93.26],[18.296,95.664],[17.98,97.36]]
const interior=[home(0,-.705),home(-2.643,-.712),home(-5.631,-.716),home(2.611,-.715),home(5.624,-.716),home(.019,-.719),home(.032,-4.155)]
const fromStreet=[[6.247,-92.657],[1.349,-87.657],[-1.54,-86.33]]
const flowerCross=[[58.48,30.52],[56.95,32.86],[37.95,41.08],[31.14,44.7],[14.66,46.19],[13.65,48.03]]
const westBridge=[[10.76,53.31],[10.505,59.036],[9.75,70.72],[9.62,73.037]]
const routes={
 westEntry:['gate',[-7.31,-87.64],[-14.98,-100.31],[-7.31,-87.64],[-1.53,-86.33]],
 sideBridge:['portal',...flowerCross,...westBridge,...through.slice(6)],
 laneBack:['portal',...flowerCross.slice(0,1),[28.99,16.53],[-.37,10.67]],
 grove:['inside',home(0,-4.157),[19.69,92.08],[30.14,77.47],[43.21,80.94],[52.26,58.71],[61.75,35.34],[56.95,32.86],[58.48,30.52]],
 game:['approach','tokens'],
 wicket:['rear',[-.45,10.665],[-32.66,8.46],[-32.587,11.753],[-32.21,19.94],[-32.197,39.77],[-12.97,42.516],[-1.01,40.46]],
 south:['stone',[22.433,53.301],[23.65,53.961],[22.433,53.301],[21.741,52.925],[21.38,59.142]],
 entrance:['approach',...fromStreet,...path.slice(0,7)],
 house:['inside',...interior],
 full:['approach',...fromStreet,...path.slice(0,-1),...through,...interior],
 exit:['inside',...through.slice(0,-1).reverse(),[-.811,41.21],...path.slice(0,-2).reverse(),...fromStreet.slice().reverse(),[11.66,-98.5]],
 axis:['gate','mask',...path],
 descend:['shrine',...path.slice(0,-1).reverse(),[-1.53,-86.33]],
 river:['gong',[-.811,41.21],...through],
 loop:['patio',[-2.631,-15.23],[-13.515,-16.148],[-15.713,-16.311],[-15.789,-7.05],[-15.929,-.78],[-13.113,-.79],[-9.84,-1.06]],
 lane:['rear',[-.45,10.665],[29.04,16.51],[58.5,30.496],[97.622,50.54]]
}
const here=(x,z)=>[n((x+3710)*c+(-z-311)*s),n(-(x+3710)*s+(-z-311)*c)]
async function maskCheck(page){
 const status=await page.evaluate(()=>{
  const tiles=cityQA.tiles,site=tiles.places,group=site.groups.get('caotang')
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
 if(status.ids!==37||status.hidden.length||status.restored.length||status.again.length)process.exitCode=2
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
 console.log('walk',JSON.stringify([to.map(n),here(x,z),n(y-8),drift,n(step),n(dev),n(dist),up,down]))
 if(Number.isFinite(to[2])&&Math.abs(y-to[2])>.165){console.error('path elevation',y,to);process.exitCode=2}
 if(drift>.125||step>.268||dev>.19||stuck){process.exitCode=2;return false}
 return true
}
async function play(page){
 const game=await page.evaluate(()=>cityQA.tiles.places.groups.get('caotang').children.find(o=>o.userData.place.caotangGame).userData.place.caotangGame)
 assert.equal(game.stops.length,8)
 assert.equal(game.paths.length,game.stops.length)
 const chunks=[]
 for(const [i,stop] of game.stops.entries()){
  const path=game.paths[i]
  assert.deepEqual(path[0],game.stops[i-1]?.stand||game.entry)
  assert.deepEqual(path.at(-1),stop.stand)
  for(const [x,n,y] of path.slice(1)){
   if(!await follow(page,[...here(x,-n),y]))throw Error('route '+stop.id)
  }
  const eye=await page.evaluate(({yaw,tilt})=>{
   const f=cityQA.foot;f.yaw=yaw*Math.PI/180;f.up=tilt*Math.PI/180;f.face()
   return f.coords
  },stop)
  chunks.push([stop.id,...eye])
  if(+SNAP){
   await page.waitForTimeout(316)
   await page.screenshot({path:'checks/caotang/'+RUN+'token-'+stop.id+'.jpg',quality:94,timeout:56000})
  }
 }
 console.log('visited',JSON.stringify(chunks))
}
async function memoryPreview(page){
 const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,target:'es2022',format:'esm',write:false,
   plugins:[{name:'caotang-only',setup(api){
     api.onLoad({filter:/[\\/]places\.js$/},({path})=>{
      let contents=fs.readFileSync(path,'utf8')
      if(!/\[\s*['"]caotang['"]\s*,/.test(contents)){
       contents=contents.replace(/const refs=([^\n]*?)\[\r?\n/,"const refs=$1[\n ['caotang',-3710,311,1440],\n")
       assert(contents.includes("['caotang',-3710,311,1440],"))
      }
      return {contents}
     })
   }}]})
 await page.route(/\/(app|candidate)\.js(\?.*)?$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
}
let browser
try{
 browser=await openBrowser()
 const page=await setup(browser,+W,+H)
 if(+SOURCE)await memoryPreview(page)
 let modelHit=false
 if(process.env.MODEL){
  const glb=fs.readFileSync(process.env.MODEL)
  await page.route(/\/city\/v2\/places\/caotang\.glb(?:\?.*)?$/,r=>{
   modelHit=true
   return r.fulfill({body:glb,contentType:'model/gltf-binary'})
  })
 }
 page.on('console',msg=>{if(msg.type()==='error'&&msg.text().includes('Shader'))console.log(msg.text().slice(-900))})
 const list=process.argv.slice(2)
 if(!list.length)list.push('game','axis','descend','river','loop','lane','full','exit','wicket','south','westEntry','sideBridge','laneBack','grove')
 let start=true,skip=false
 for(const param of list.flatMap(v=>routes[v]||v)){
  if(Array.isArray(param)){if(!skip)skip=!await follow(page,param);continue}
  skip=false
  if(param==='tokens'){await play(page);continue}
  if(param==='mask'){await maskCheck(page);continue}
  if(['night','gold','day'].includes(param)){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),param)
   await page.waitForTimeout(879)
   continue
  }
  const [name,...raw]=param.split(','),air=name.endsWith('Air')
  const values=raw.length?raw.map(Number):shots[name]||[]
  assert(/^[a-z0-9_-]+$/i.test(RUN+name)&&values.length>=(air?6:4)&&values.every(Number.isFinite),'Unknown shot or invalid coordinates '+name)
  const walk=landing(...(air?shots.gate:values))
  if(start){
   const q=new URLSearchParams({qa:1,aa:AA,walk:walk.join(','),hour:HH,clean:1,traffic:0,walkers:0})
   await page.goto(VIEWER+'?'+q,{waitUntil:'domcontentloaded'})
   await page.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.tiles.places.groups.get('caotang')?.visible,null,{timeout:85000})
   await page.waitForTimeout(1510)
   if(+process.env.LEVELS){
    const entries=Object.entries(shots).filter(([key])=>!key.endsWith('Air')).map(([name,[u,v]])=>[name,...coord(u,v)])
    const heights=await page.evaluate(rows=>Object.fromEntries(rows.map(([name,x,n])=>[name,+cityQA.foot.ht(x,n).toFixed(3)])),entries)
    console.log('levels',JSON.stringify(heights))
   }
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
   await page.evaluate(p=>cityQA.go('杜甫草堂',...p),pose)
   console.log(name,pose.slice(0,6))
  }
  await page.waitForTimeout(air?1267:475)
  await page.waitForFunction(()=>cityQA.ready,null,{timeout:10500}).catch(()=>{})
  const info=await page.evaluate(()=>{
   const {foot:f,report:r}=cityQA
   return {coords:f.active?f.coords:null,adjust:f.adjusted,level:+(f.floor-8).toFixed(3),errors:r.errors,trees:r.nearTrees,draws:r.draws}
  })
  console.log(name,JSON.stringify(info))
  if(info.errors.length||!air&&(!info.coords||!Number.isFinite(info.adjust)||info.adjust>.4))process.exitCode=2
  if(+SNAP){
   fs.mkdirSync('checks/caotang',{recursive:true})
   await page.screenshot({path:'checks/caotang/'+RUN+name+'.jpg',quality:94,timeout:56000})
  }
 }
 if(process.env.MODEL)assert(modelHit,'The local GLB override was not loaded')
 if(page.errors.length){console.log('errors',page.errors.slice(0,3));process.exitCode=2}
}finally{await browser?.close()}
