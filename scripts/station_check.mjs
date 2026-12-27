/** Local episode smoke test. Run after node demo/build.mjs with
 * .venv/Scripts/python.exe scripts/check_demo.py station_check.mjs [spots...]
 * SHOTS=1 saves unmodified orbit and pedestrian views. TOUCH=1 tests portrait.
 * The desktop run includes curb delivery and a short drive at spot 3.
 */
import assert from 'node:assert/strict'
import {openBrowser,setup,target} from './shots.mjs'

const url=new URL(process.env.VIEWER)
assert.equal(url.hostname,'127.0.0.1')
for(const [key,value] of Object.entries({district:'east',qa:1,aa:1,walkers:0,traffic:0}))url.searchParams.set(key,value)
const touch=process.env.TOUCH==='1'
const browser=await openBrowser()
try{
 const p=touch?await setup(browser,390,844,{isMobile:true,hasTouch:true}):await setup(browser,1200,752)
 const art=[]
 p.on('request',r=>{
  const u=new URL(r.url())
  if(u.pathname.startsWith('/city/v2/places/'))art.push(u.pathname)
 })
 const snap=async k=>{
  if(process.env.SHOTS!=='1')return
  const prefix=target+'/station-'
  await p.waitForTimeout(425)
  await p.screenshot({path:prefix+(touch?'portrait-':'')+k+'.jpg',quality:86,timeout:30000})
 }
 await p.goto(url.href,{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.play.host.photoReady,null,{timeout:95000})
 await p.evaluate(()=>document.fonts.ready)
 const initial=await p.evaluate(()=>({id:cityQA.district,count:cityQA.spots.length,report:cityQA.report}))
 assert.equal(initial.id,'east')
 assert.deepEqual(art,['/city/v2/places/east.glb'])
 console.log(initial)
 // Intersect the moving coach envelope with the actual loaded triangles.
 // Include station doors/aprons, the street bridges and the yard portals.
 const clearance=await p.evaluate(()=>{
  const {play,places,streets,scene}=cityQA,{rail,host}=play
  const track=rail.readTrack(host)
  if(!track)throw Error('missing train alignment')
  const along=rail.place(0,1,0),across=rail.place(1,0,0)
  const samples=[]
  for(let s=-430;s<=430;s+=.5){
   const {x,h}=track.at(s)
   let rise=h
   for(const offset of [-12,-6,0,6,12]){
    const pose=track.pose(s+offset)
    rise=Math.max(rise,pose.h-Math.sin(pose.pitch)*offset)
   }
   samples.push({x,h,rise})
  }
  const objects=[...places.groups.get('east').children,...streets.loaded.get('0_0').children]
  scene.traverse(m=>{if(m.name.includes('引导灯和信号'))objects.push(m)})
  const profile=[[-1.65,3.06],[-1.37,3.48],[-.78,3.7],[0,3.88],[.78,3.7],[1.37,3.48],[1.65,3.06]]
  let min=Infinity,at,name
  for(const mesh of objects){
   if(mesh===track.staticTrain)continue
   const p=mesh.geometry.attributes.position,I=mesh.geometry.index.array
   const pts=[]
   for(let i=0;i<p.count;i++){
    const x=mesh.position.x+p.getX(i),z=mesh.position.z+p.getZ(i)
    pts.push([x*across.x+z*across.z,x*along.x+z*along.z,mesh.position.y+p.getY(i)])
   }
   for(let i=0;i<I.length;i+=3){
    const [x,s,h]=pts[I[i]],[u,v,w]=pts[I[i+1]],[a,b,c]=pts[I[i+2]]
    const low=Math.min(x,u,a),high=Math.max(x,u,a)
    if(low>39||high<32)continue
    const d=(u-x)*(b-s)-(a-x)*(v-s)
    if(Math.abs(d)<1e-6)continue
    const start=Math.max(-430,Math.ceil(2*Math.min(s,v,b))/2),end=Math.min(430,Math.max(s,v,b))
    for(let y=start;y<=end;y+=.5){
     const row=samples[(y+430)*2]
     for(const [lateral,roof]of profile){
      const px=row.x+lateral
      if(px<low||px>high)continue
      const k=((px-x)*(b-s)-(a-x)*(y-s))/d,q=((u-x)*(y-s)-(px-x)*(v-s))/d
      if(k<0||q<0||k+q>1)continue
      const hit=h+(w-h)*k+(c-h)*q
      if(hit<row.h-.02)continue
      const gap=hit-row.rise-roof
      if(gap<min){min=gap;at=[px,y,hit];name=mesh.name}
     }
    }
   }
  }
  const stop=track.pose(-189.5)
  const step=stop.h+1.172+Math.sin(stop.pitch)*9.1-track.top(-180.4)
  return {min,at,name,step,rows:track.rows.length,origin:[track.originX,track.originZ]}
 })
 console.log('Coach clearance (m)',clearance)
 const ids=process.argv.length>2?process.argv.slice(2).map(Number):Array.from({length:initial.count},(_,i)=>i)
 const results=[]
 for(const i of ids){
  assert.ok(i>=0&&i<initial.count)
  await p.evaluate(i=>cityQA.visit(i),i)
  await p.waitForFunction(()=>cityQA.ready,null,{timeout:45000})
  await snap('look-'+i)
  await p.evaluate(()=>cityQA.foot.start())
  await p.waitForFunction(()=>!cityQA.foot.pending,null,{timeout:30000})
  const result=await p.evaluate(i=>{
   const {play,spots,foot,report}=cityQA
   const [x,n,,,h]=spots[i][4]
   return {i,name:spots[i][0],active:foot.active,pose:foot.coords,
    adjusted:foot.lastStats?.adjusted,kind:foot.lastStats?.kind,
    offset:Math.hypot(foot.eye.x-x,-foot.eye.z-n),dy:foot.floor-h,
    action:play.rail.probe()?.label,errors:report.errors}
  },i)
  results.push(result)
  console.log(JSON.stringify(result))
  await snap('walk-'+i)
  if(i===3){
   if(!touch){
    const curb=await p.evaluate(()=>{
     const {foot,play}=cityQA,{drive}=play
     const called=drive.call()
     const found=drive.probe(),used=found&&drive.use(found)
     const start={called,found:!!found,used,active:drive.active,y:drive.car?.y}
     if(drive.active){
      const s=play.rail.place(0,1,0)
      start.offset=Math.abs(drive.car.x*s.x+drive.car.z*s.z+110.9)
      play.host.keys.add('KeyW')
      for(let i=0;i<98;i++)drive.tick(.03)
      play.host.keys.clear()
      start.speed=drive.speed
      drive.exit()
     }
     return {...start,exit:foot.coords}
    })
    console.log('Upper curb',curb)
    assert.ok(curb.active&&curb.speed>20&&curb.offset<6.2,'curb delivery and departure')
    await p.evaluate(i=>{cityQA.visit(i);cityQA.foot.start()},i)
    await p.waitForFunction(()=>!cityQA.foot.pending,null,{timeout:30000})
   }
   // Traverse the upper entrance with the same sub-steps and collision
   // queries as ordinary walking. Do not reposition through the doorway.
   const approach=await p.evaluate(()=>{
    const {foot,play}=cityQA,{rail}=play
    const toLocal=()=>{
     const along=rail.place(0,1,0),across=rail.place(1,0,0)
     return [foot.eye.x*across.x+foot.eye.z*across.z,foot.eye.x*along.x+foot.eye.z*along.z,foot.floor]
    }
    function walk(x,s){
     const goal=rail.place(x,s,0)
     for(let j=0;j<840;j++){
      const dx=goal.x-foot.eye.x,dz=goal.z-foot.eye.z,d=Math.hypot(dx,dz)
      if(d<.11)break
      foot.check()
      if(!foot.move(.1*dx/d,.1*dz/d))break
     }
     return toLocal()
    }
    return [walk(0,-64),walk(26.93,-42.5),rail.probe()?.label]
   })
   console.log('South entrance to B15',JSON.stringify(approach))
   assert.equal(approach.at(-1),'检票')
  }
 }
 assert.deepEqual(p.errors,[])
 assert.deepEqual(clearance.origin,[0,0])
 assert.equal(clearance.rows,905)
 assert.ok(clearance.min>.18&&clearance.min<3,'underpass clearance')
 assert.ok(Math.abs(clearance.step)<.11,'boarding step')
 for(const r of results){
  assert.ok(r.active,r.name)
  assert.ok(r.offset<.15&&Math.abs(r.dy)<.1,r.name+' landing')
  assert.equal(r.errors.length,0)
  if(r.i===2)assert.equal(r.action,'检票')
 }
 console.log('Station chapter passed',results.length,touch?'mobile emulation':'desktop')
}finally{await browser.close()}
