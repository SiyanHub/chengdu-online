/** Full local renderer, actual collision meshes, installed Rust/Wasm and UI.
 * CASE=multi,miss selects a subset. DEV=1 serves the current JS source
 * through a private Playwright page, leaving public bundles untouched.
 * No car positions or navigation data are changed within a test drive.
 */
import assert from 'node:assert/strict'
import {openBrowser,setup} from './shots.mjs'

const YULIN=[-588.754,-3097.705,38.37,-12,.1,68]
const HIGHWAY=[-4238.67,1466.526,179.57,-9,5.75,68]
const cases={
 straight:[YULIN,[-532,-3093.6,'玉林东路'],[]],
 left:[YULIN,[-561.2,-3013,'玉林北街'],['left']],
 right:[YULIN,[-555.31,-3252.33,'玉林五巷'],['right']],
 multi:[YULIN,[-264,-2662,'一环路南三段'],['left','right']],
 miss:[YULIN,[-561.2,-3013,'玉林北街'],['left']],
 highway:[HIGHWAY,[-4239,1060,'二环高架路',5.37],[]],
 uturn:[YULIN,[-847,-2676.8,'一环路南三段'],['right','right','right','left','uturn']],
 centre:[[-6.98,-112.62,33.65,-12,.10,68],[267,-90,'东御街'],[]],
 east:[[7019.53,-2947.42,57.40,-12,.08,68],[7177.8,-3022.75,'成都东站',5.375],['slightRight','left','slightLeft','uturn']],
 long:[HIGHWAY,[-4204,-504,'二环高架路',5.37],[]],
 city:[[-6.98,-112.62,33.65,-12,.10,68],[1427,-214,'红星路三段辅路'],['slightLeft','right','right']],
 bridge:[[696.15,106.95,87,-4,.13,68]],
 teleport:[YULIN,[-264,-2662,'一环路南三段'],['left','right']]
}

// Digital pure pursuit. W/S apply the normal accelerator and brake,
// A/D move the rack and Space parks the car. Do not set pose or velocity.
// Step the real controller at 40 Hz, yielding frames to stream the world.
const driveRoute=async({stopAt=1e9,miss=false,speed=8.1,limit=40000}={})=>{
 const N=cityQA.play.navigator,d=cityQA.play.drive,c=d.car,{keys,streets,aim,camera}=d.host
 const q=N.route,end=q.at(-1),target=end.s,dt=1/40
 let frame=d.trip+45,progress=N.progress,top=0,next=15*Math.ceil(d.trip/15),off=0,deck=0,low=Infinity,maxSlip=0,steer=0,ticks=0,events=[]
 const point=s=>{
  let i=0
  while(i<q.length-2&&q[i+1].s<s)i++
  const a=q[i],b=q[i+1]
  const ratio=Math.max(0,Math.min(1,(s-a.s)/(b.s-a.s)))
  return {x:a.x+ratio*(b.x-a.x),z:-a.n+ratio*(a.n-b.n)}
 }
 const aimAt=()=>{
  let best=Infinity,k=progress
  for(let i=0;i<q.length-1;i++){
   const a=q[i],b=q[i+1],l=b.s-a.s
   if(a.s>progress+10)break
   if(b.s<progress-5||l<.05)continue
   const u=(b.x-a.x)/l,v=(a.n-b.n)/l
   const t=Math.max(0,Math.min(l,(c.x-a.x)*u+(c.z+a.n)*v))
   const gap=Math.hypot(c.x-a.x-t*u,c.z+a.n-t*v)
   if(gap<best){best=gap;k=a.s+t}
  }
  progress=k;off=Math.max(off,best)
  const look=3.1+c.speed*.24
  const p=point(Math.min(target,progress+look))
  const x=p.x-c.x+c.u*1.35,z=p.z-c.z+c.v*1.35
  const curve=2*(c.u*z-c.v*x)/Math.max(.1,x*x+z*z)
  const rack=Math.atan(2.785*c.lengthScale*curve)
  maxSlip=Math.max(maxSlip,Math.abs(rack))
  return rack
 }
 for(;ticks<limit;ticks++){
  keys.clear()
  let turn=aimAt()
  const near=N.path.turns.some(t=>t.s>progress-7&&t.s<progress+19)
  const left=target-progress
  if(miss)turn=0
  const targetV=near&&!miss?2.9:Math.abs(turn)>.115?4.2:speed
  if((!miss&&left<.25+c.speed*c.speed/24.2)||progress>stopAt){
   keys.add('Space')
   if(!c.speed)break
  }else if(c.speed<targetV)keys.add('KeyW')
  else if(c.speed>targetV+.65)keys.add('KeyS')
  if(Math.abs(turn)>.009&&(Math.sign(turn)!==Math.sign(c.rack)||Math.abs(turn)>Math.abs(c.rack))){keys.add(turn>0?'KeyD':'KeyA');steer++}
  d.tick(dt);N.tick(dt)
  top=Math.max(top,d.speed)
  deck=Math.max(deck,c.y-d.host.ht(c.x,-c.z))
  low=Math.min(low,c.y-d.host.ht(c.x,-c.z))
  if(d.lock||N.pending)break
  if(d.trip>=frame&&!miss){
   keys.clear()
   await new Promise(done=>requestAnimationFrame(()=>done()))
   if(N.pending||d.lock||N.route!==q)break
   frame+=45
  }
  if(d.trip>=next){
   streets.refreshCars(aim,camera)
   d.world.refresh(c.x,c.z,c.y,true)
   if(next%60===0)events.push([Math.round(c.x),Math.round(-c.z),Math.round(N.progress),N.state.turn])
   next+=15
  }
 }
 keys.clear()
 if(N.pending)keys.add('Space')
 return {ticks,status:N.state.status,trip:d.trip,progress,target,blocked:d.lock,top,speed:d.speed,off,maxSlip,steer,deck,low,events,car:[+c.x.toFixed(2),+(-c.z).toFixed(2)],gap:Math.hypot(end.x-c.x,end.n+c.z)}
}
// Exercise both stair flights and return across the actual pedestrian grid.
const walkAcross=(points)=>{
 const f=cityQA.foot,start=[f.eye.x,-f.eye.z,f.floor]
 let max=-Infinity,rise=0,reached=0
 for(const [x,n] of points){
  for(let i=0;i<920;i++){
   const dx=x-f.eye.x,dz=-n-f.eye.z,d=Math.hypot(dx,dz)
   if(d<.1){reached++;break}
   if(i%17===0)f.check()
   const prev=f.floor
   if(!f.move(dx*.092/d,dz*.092/d))break
   max=Math.max(max,f.floor);rise=Math.max(rise,Math.abs(f.floor-prev))
  }
  if(Math.hypot(f.eye.x-x,f.eye.z+n)>.15)break
 }
 return {start,reached,max,rise,end:[f.eye.x,-f.eye.z,f.floor]}
}

const browser=await openBrowser()
const tests=process.env.CASE?.split(',')||Object.keys(cases)
const failed=[]
const pretty=o=>JSON.stringify(o,(k,v)=>typeof v==='number'?+v.toFixed(3):v)
try{
 const p=await setup(browser,1152,720)
 p.setDefaultTimeout(120000)
 if(process.env.DEV==='1'){
  const {build}=await import('esbuild')
  const {outputFiles}=await build({entryPoints:['viewer/next/main.js'],bundle:true,format:'esm',write:false})
  await p.route(/\/(app|candidate)\.js(?:\?|$)/,r=>r.fulfill({body:outputFiles[0].text,contentType:'application/javascript'}))
 }
 let graphGets=0
 p.on('request',e=>{if(e.url().includes('/city/v2/route/drive.bin'))graphGets++})
 async function go(pose,onFoot){
  const url=new URL(process.env.VIEWER||'http://127.0.0.1:18763/candidate.html')
  if(!['127.0.0.1','localhost','[::1]'].includes(url.hostname))throw Error('Use a local VIEWER URL')
  for(const [k,v] of Object.entries({qa:1,aa:1,walkers:0,traffic:0,walk:pose.join(',')}))url.searchParams.set(k,v)
  graphGets=0
  await p.goto(url.href,{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play?.host?.photoReady)
  await p.waitForTimeout(460)
  if(onFoot)return
  await p.keyboard.press('f')
  await p.waitForFunction(()=>cityQA.play.drive.active,null,{timeout:15000})
  assert.equal(graphGets,0)
 }
 async function start([x,n,title,deck]){
  await p.keyboard.press('n')
  await p.waitForFunction(()=>cityQA.play.navigation.openNow)
  const plan=await p.evaluate(async item=>{
   const {navigation:g,navigator:nav,drive:d}=cityQA.play
   const before=performance.now()
   const a=await nav.map(),b=await nav.map()
   if(a!==b||a.offset.length!==a.flags.length+1||a.points.length!==a.deck.length*2)throw Error('map cache')
   const ready=performance.now()
   g.choose(item)
   await g.start()
   return {key:d.car.key,mapMs:ready-before,ms:performance.now()-ready,status:nav.state?.status,error:nav.state?.message,
    total:nav.path?.total,turns:nav.path?.turns.map(t=>t.turn),offset:nav.state?.offset}
  },{x,n,title,deck})
  assert.equal(plan.status,'driving',plan.error)
  assert.equal(graphGets,1)
  return plan
 }
 async function finish(){
  await p.keyboard.press('f')
  await p.waitForFunction(()=>!cityQA.play.drive.active&&!cityQA.play.navigator.state,null,{timeout:10000})
  const errors=await p.evaluate(()=>cityQA.report.errors)
  assert.equal(errors?.length||0,0)
  assert.deepEqual(p.errors,[])
 }
 for(const id of tests){
  try{
   const [pose,dest,turns]=cases[id]
   await go(pose,id==='bridge')
   if(id==='bridge'){
    const a=[696.2,106.95],b=[713.965,107.85],c=[713.196,148.902],d=[691.22,147.75]
    for(const q of [[b,c,d],[c,b,a]]){
     const test=await p.evaluate(walkAcross,q)
     console.log('bridge',pretty(test))
     assert.equal(test.reached,q.length)
     assert.ok(test.max>4.1&&test.rise<.25&&test.end[2]<-.9)
    }
    assert.equal(graphGets,0)
    continue
   }
   const plan=await start(dest)
   console.log(id,'plan',pretty(plan))
   assert.deepEqual(plan.turns,turns)
   let checkpoint
   if(process.env.SHOTS==='1'&&['city','east'].includes(id)){
    checkpoint=await p.evaluate(driveRoute,{speed:9.5,stopAt:id==='city'?874:938})
    assert.ok(!checkpoint.blocked&&checkpoint.status==='driving')
    await p.waitForTimeout(750)
    await p.screenshot({path:'checks/nav/route-'+id+'.jpg',quality:91})
   }
   if(id==='teleport'){
    // A result posted after teleport must not put its line in a new scene.
    const clear=await p.evaluate(async xy=>{
     const {navigator:nav,host,drive}=cityQA.play
     const pending=nav.start({x:7175,n:-3150,title:'成都东站'})
     host.jump(...xy)
     const ok=await pending
     return !ok&&!nav.active&&!nav.state&&!drive.active&&!nav.paint&&!nav.lanes&&!nav.route.length
    },HIGHWAY.slice(0,3))
    assert.ok(clear)
    await p.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending)
    console.log(id,'cancelled pending plan')
    continue
   }
   if(id==='miss'){
    const miss=await p.evaluate(driveRoute,{speed:6.25,miss:true,limit:750})
    console.log(id,'detour',pretty(miss))
    assert.equal(miss.status,'rerouting')
    assert.ok(!miss.blocked)
    await p.waitForFunction(()=>!cityQA.play.navigator.pending)
    await p.waitForTimeout(460)
    const retry=await p.evaluate(()=>{
     const n=cityQA.play.navigator
     return {status:n.state.status,turns:n.path?.turns.map(t=>t.turn),total:n.path?.total}
    })
    console.log(id,'retry',pretty(retry))
    assert.equal(retry.status,'driving')
    assert.equal(retry.turns[0],'right')
    assert.ok(!retry.turns.includes('uturn'))
   }
   const r=await p.evaluate(driveRoute,{speed:9.5})
   if(checkpoint){
    r.low=Math.min(checkpoint.low,r.low)
    for(const key of ['deck','off','maxSlip','top'])r[key]=Math.max(checkpoint[key],r[key])
   }
   if(!r.blocked&&r.status==='arrived')delete r.events
   console.log(id,'result',pretty(r))
   assert.ok(!r.blocked)
   assert.equal(r.status,'arrived')
   assert.equal(r.speed,0)
   assert.ok(r.gap<1.6&&r.off<3.4)
   if(id==='east')assert.ok(r.low<.5&&r.deck>5.1)
   if(id==='highway'||id==='long')assert.ok(r.low>4.8&&r.deck>5.2)
   await finish()
  }catch(error){
   console.error(id,error.message,error.stack?.split('\n').slice(1,3).join(' '))
   failed.push(id)
  }
 }
}finally{await browser.close()}
console.log(tests.length-failed.length,'/',tests.length,'passed')
assert.deepEqual(failed,[])
