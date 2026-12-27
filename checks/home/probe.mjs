/** Test the residential detail with actual street layers from the local
 * Rust server. No dev bundle is written. See research/home.md for examples.
 * Positions in manual views use metre offsets from X=10240, N=18176.
 * Air shots include distance, bearing, pitch and height after these offsets.
 * Named checks: gatewalk, eastwalk, westwalk, teas, survey.
 */
import {openBrowser,setup} from '../../scripts/shots.mjs'
import {build} from 'esbuild'
import fs from 'node:fs'
const origin='http://127.0.0.1:18763/'
const {VIEWER=origin+(fs.existsSync('viewer/next/candidate.html')?'candidate.html':''),
 W=1120,H=705,AA=1,CLEAN=1,MOBILE=0,BUILD=1,SNAP=1,HH='day'}=process.env
const X=10240,N=18176
const geo=(u,v,yaw=0,tilt=14,fov=66,rise=.15)=>[X+u,N+v,yaw,tilt,rise,fov]
// Named walk traces are expressed in the same rotated frontage frame as
// home_walk.py. Only each initial position is placed. Subsequent waypoints
// are reached via the production stepper, on the collision surfaces in use.
const a=Math.atan2(22.79,225.41),c=Math.cos(a),s=Math.sin(a)
const local=(x,y)=>[-22+c*x+s*y,-60.75-s*x+c*y].map(t=>+t.toFixed(5))
function trace(name,start,points){
 const [x,y,yaw,up,fov,h]=start
 return [[name,...local(x,y),yaw+a*180/Math.PI,up,fov,h].join(','),'mask',
  ...points.map(p=>['move',...local(...p)].join(','))]
}
const checks={
 gatewalk:trace('_gate',[0,-24,0,22,68,.15],[[0,-3.1],[0,13],[0,30],[.66,35.31],[3.35,40.01],
  [8.28,44.16],[16.47,48.76],[31.91,51.43],[41.19,53.66],[48.44,59.17],[51.92,67.55],
  [52.24,76.61],[58.36,70.57],[67.07,64.89],[76.39,61.079],[91.89,59.437],[109.76,56.23],
  [116.01,56.23],[123.84,56.23],[134.23,56.23]]),
 eastwalk:trace('_corner',[192,56.23,270,-3,65,.16],[[186,56.23],[164,56.23],[155.4,56.23],
  [151,60.9],[145.083,65.418],[117.016,65.418],[114.35,61.76],[109.76,56.23],
  [91.89,59.437],[76.39,61.079],[67.07,64.89],[58.36,70.57],[52.24,76.61],
  [51.01,89.102],[47.73,100.561],[43.94,113.49],[42.12,119.68]]),
 westwalk:trace('_west',[0,30,0,0,68,1.1],[[.66,35.31],[3.35,40.01],[7.983,43.563],[2.087,47.561],
  [-5.356,51.139],[-15.423,53.128],[-35.897,53.807],[-49.18,50.32],[-59.163,47.31],
  [-68.727,47.26],[-80.03,48.331],[-95.55,47.43],[-109.91,44.27],[-125.74,40.79],
  [-134.75,38.94],[-147.82,32.86],[-154.84,26.78]]),
 teas:['teaA,0','teaB,1','night','teaC,2','teaD,3'],
 survey:['gate,-24.213,-82.638,5.77,21,71,.14','mask','street,-14.253,-67.031,87.17,4,68,.23',
  'garden,-13.592,-15.366,52.77,20,71,1.08','stairs,94.093,-15.971,95.77,7,68,1.37',
  'airGarden,8.49,-17.58,334,12,32,35']
}
const glb=fs.readFileSync('city/v2/places/home.glb')
const metadata=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12))).nodes.map(n=>n.extras)
const teas=metadata.flatMap(r=>r.teaSeats||[])
function teaPose(i){
 const [x,n,h,u,v]=teas[i],d=Math.hypot(u-x,v-n),dx=(u-x)/d,dn=(v-n)/d
 return [x-dx*1.34+dn*.11,n-dn*1.34-dx*.11,Math.atan2(dx,dn)*180/Math.PI,-12,h+7.4-.458,+MOBILE?74:66]
}
const browser=await openBrowser()
try{
 const page=await setup(+MOBILE?{newPage:opts=>browser.newPage({...opts,hasTouch:true,isMobile:true})}:browser,+W,+H)
 if(+BUILD){
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false,
   plugins:[{name:'local-place',setup(api){
    api.onLoad({filter:/[\\/]places\.js$/},({path})=>{
     let contents=fs.readFileSync(path,'utf8')
     if(!/\[\s*['"]home['"]\s*,/.test(contents))contents=contents.replace('const refs=[',"const refs=[['home',10239,18193,1310],")
     return {contents}
    })
   }}]})
  await page.route(/\/(app|candidate)\.js(\?.*)?$/,r=>r.fulfill({body:outputFiles[0].text,contentType:'text/javascript'}))
 }
 let boot=true
 const shot=async k=>{
  if(+SNAP&&/^[a-zA-Z0-9-]+$/.test(k))await page.screenshot({path:'checks/home/'+k+'.jpg',quality:94,timeout:60000})
 }
 const args=process.argv.slice(2)
 for(const arg of (args.length?args:['gatewalk','eastwalk','westwalk']).flatMap(k=>checks[k]||k)){
  const [name,...v]=arg.split(','),nums=v.map(Number)
  if(['night','gold','day'].includes(name)){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),name)
   await page.waitForTimeout(890)
   continue
  }
  if(name.startsWith('air')){
   await page.evaluate(([x,n,...a])=>{
    if(cityQA.foot.active)cityQA.foot.stop(false)
    cityQA.go('七一城市森林花园',10240+x,18176+n,...a,0)
   },nums)
   await page.waitForTimeout(1920)
   await page.waitForFunction(()=>cityQA.ready,null,{timeout:13500}).catch(()=>{})
   await shot(name)
   continue
  }
  if(name==='move'){
   const report=await page.evaluate(([x,n])=>{
    const f=cityQA.foot
    const dx=x-f.eye.x,dz=-n-f.eye.z,len=Math.hypot(dx,dz)
    let floor=f.floor,maxStep=0,attempts=0,drift=0
    while(attempts++<len/.081+90){
     f.check()
     const u=x-f.eye.x,v=-n-f.eye.z,d=Math.hypot(u,v)
     if(d<.088||!f.move(u*.081/d,v*.081/d))break
     f.eye.y=f.floor+1.64
     maxStep=Math.max(maxStep,Math.abs(f.floor-floor));floor=f.floor
     drift=Math.max(drift,Math.abs(u*dz-v*dx)/len)
    }
    f.face()
    return {distance:f.distance,x:f.eye.x-10240,y:-f.eye.z-18176,z:f.floor+7.4,
      delta:Math.hypot(x-f.eye.x,-n-f.eye.z),drift,maxStep}
   },geo(...nums))
   console.log(name,JSON.stringify(report))
   if(report.delta>.24||report.maxStep>.223)process.exitCode=2
   continue
  }
  if(name==='mask'){
   const report=await page.evaluate(()=>{
    const q=cityQA,p=q.tiles.places,group=p.groups.get('home')
    const ids=group.children.flatMap(m=>m.userData.place.replaces)
    const originals=new Map()
    const verify=(phase)=>{
     const result={}
     for(const t of q.tiles.tiles.values()){
      const m=t.blocks?.children[0]
      if(!m)continue
      const rows=m.userData.rows,index=m.geometry.index.array
      for(let i=0;i<rows.length;i++){
       const [end,id]=rows[i]
       if(!ids.includes(id))continue
       const first=(rows[i-1]?.[0]||0)*3
       const ix=index.subarray(first,end*3)
       if(phase==='before'){
        const original=m.userData.disabled?.find(([from])=>from===first)?.[1]
        if(original)originals.set(id,original.slice())
       }
       const original=originals.get(id)
       result[id]=original?.length===ix.length&&(
        phase==='restored'?ix.every((a,j)=>a===original[j]):ix.every(a=>a===original[0]))
      }
     }
     return result
    }
    const hidden=verify('before')
    group.visible=false;p.synchronise()
    const visible=verify('restored')
    group.visible=true;p.synchronise()
    const again=verify('again')
    return {count:ids.length,indices:[...originals.values()].reduce((s,x)=>s+x.length,0),
      all:ids.every(id=>hidden[id]&&visible[id]&&again[id])}
   })
   console.log('mask',report)
   if(!report.all)process.exitCode=2
   continue
  }
  const tea=name.startsWith('tea')&&nums.length===1
  const args=tea?teaPose(nums[0]):geo(...nums)
  if(boot){
   const q=new URLSearchParams({qa:1,aa:AA,walk:args.join(','),hour:HH})
   if(+CLEAN)q.set('clean',1)
   await page.goto(VIEWER+'?'+q,{waitUntil:'domcontentloaded'})
   boot=false
  }else await page.evaluate(args=>{const f=cityQA.foot;if(f.active)f.stop(false);f.start(args)},args)
  await page.waitForFunction(()=>window.cityQA?.foot?.active&&!cityQA.foot.pending&&cityQA.tiles.places.groups.get('home')?.visible,null,{timeout:95000})
  if(tea)await page.waitForFunction(()=>cityQA.play.host.photoReady,null,{timeout:60000})
  await page.waitForTimeout(466)
  if(!tea&&!name.startsWith('_'))await page.waitForFunction(()=>cityQA.ready,null,{timeout:12500}).catch(()=>{})
  const report=await page.evaluate(()=>({coords:cityQA.foot.coords,errs:cityQA.report.errors,
   adj:cityQA.foot.adjusted,trees:cityQA.report.trees,floor:cityQA.foot.floor+7.4}))
  console.log(name,JSON.stringify(report))
  if(report.errs.length||report.adj>1)process.exitCode=2
  await shot(name)
  if(tea){
   const trigger=()=>+MOBILE?page.locator('#useNearby').tap({timeout:10000}):page.keyboard.press('f')
   const action=await page.evaluate(()=>{
    const q=cityQA.play.life.probe()
    return [q?.mode,q?.eye?.x,-q?.eye?.z]
   })
   const [sx,sn]=teas[nums[0]]
   if(action[0]!=='tea'||Math.hypot(sx-action[1],sn-action[2])>.12)throw Error('tea mismatch at '+name+' '+JSON.stringify(action))
   await trigger()
   await page.waitForFunction(()=>{const l=cityQA.play.life;return l.mode==='tea'&&l.elapsed>1.98&&l.cup.loan?.display?.visible===false},null,{timeout:15000})
   await shot(name+'-sip')
   await page.waitForFunction(()=>{const l=cityQA.play.life;return l.drank&&l.item.serving.display.visible},null,{timeout:16000})
   await trigger()
   await page.waitForFunction(()=>!cityQA.play.life.active,null,{timeout:12000})
   const again=await page.evaluate(()=>({coords:cityQA.foot.coords,visible:cityQA.play.life.probe()?.serving?.display?.visible}))
   if(!again.visible||JSON.stringify(report.coords)!==JSON.stringify(again.coords))throw Error('restore failed '+JSON.stringify(again))
   console.log(name,'picked up, sipped, returned and stood back at start')
  }
 }
 if(page.errors.length)process.exitCode=2
}finally{await browser.close()}
