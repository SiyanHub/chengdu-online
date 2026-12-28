/** Real WebGL integration tests. The patch is bundled in memory, never written
 * to the public viewer. Run after scripts/ghosts_export.py with VIEWER set. */
import {setup,openBrowser,ready,app} from './shots.mjs'
import {build} from 'esbuild'
import {checkField} from './ghosts_readback.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const base='checks/ghosts/'
const cases=JSON.parse(readFileSync(base+'selected.json','utf8'))
const views={
 c672276:[229,-78,60,38],c504413:[122,-70,52,13],
 c1614184:[164,-56,55,23],c3450687:[109,23,48,7],
}
function inject(path){
 let contents=readFileSync(path,'utf8').replace(/\r\n/g,'\n')
 function replace(from,to){
  if(!contents.includes(from))throw Error('Preview anchor changed '+from)
  contents=contents.replace(from,to)
 }
 if(path.endsWith('ghosts.mjs')){
  if(process.env.GHOST_LOCAL)contents=readFileSync(base+'ghosts.mjs','utf8')
  contents+='\nwindow.ghostSpec=records\n'
 }else if(path.endsWith('places.js')){
  const hook='ghostPairs(this.tiles,this.enabled!==false)'
  replace(hook,'ghostPairs(this.tiles,this.enabled!==false&&this.qaGhosts!==false)')
 }else{
  contents=[
   "import {lookupObject as resolveGhost} from './find.js'",
   "import {ghostPairs} from './ghosts.mjs'",
   "import {castFirst as castGhost} from './picking.mjs'",
   "import {WalkGrid,worldMeshes} from './walknet.mjs'",
   "import {Obstacles} from './solids.mjs'",
   "import {Raycaster as GhostRay,Vector3 as GhostPoint} from 'three'",
   'window.ghostQA={resolveGhost,ghostPairs,castGhost,GhostRay,GhostPoint,WalkGrid,worldMeshes,Obstacles}',
   contents
  ].join('\n')
 }
 return {contents,loader:'js'}
}
const code=await build({entryPoints:['viewer/next/main.js'],bundle:true,write:false,
 minify:true,format:'esm',target:'es2022',plugins:[{name:'local-ghost-test',setup(b){
  b.onLoad({filter:/[\\/]viewer[\\/]next[\\/]((main|places)\.js|ghosts\.mjs)$/},({path})=>inject(path))
 }}]})
function validation({key,src,dst}){
 const {tiles}=window.cityQA,p=tiles.places,t=tiles.tiles.get(key),g=t.blocks,m=g.children[0]
 const {resolveGhost,ghostPairs,castGhost,GhostRay,GhostPoint}=window.ghostQA
 const rows=m.userData.rows,a=rows.findIndex(r=>r[1]===src),b=rows.findIndex(r=>r[1]===dst)
 const ix=m.geometry.index.array,P=m.geometry.attributes.position.array
 const lo=j=>3*(j?rows[j-1][0]:0),hi=j=>3*rows[j][0]
 const check=(ok,msg)=>{if(!ok)throw Error(src+' '+msg)}
 const intact=ix.slice()
 function ray(j){
  // Use an interior point of the largest upward roof triangle. The centroid
  // can lie in the air between two wings of a concave apartment building.
  let point,area=0
  for(let i=lo(j);i<hi(j);i+=3){
   const [v,w,u]=[0,1,2].map(k=>new GhostPoint().fromArray(P,3*intact[i+k]))
   const cross=w.clone().sub(v).cross(u.clone().sub(v)).y
   if(cross>area){area=cross;point=v.add(w).add(u).multiplyScalar(1/3)}
  }
  check(point,'roof missing')
  point.applyMatrix4(m.matrixWorld);point.y=800
  const r=new GhostRay(point,new GhostPoint(0,-1,0))
  const hit=castGhost(r,[m])
  return hit&&rows.find(r=>r[0]>hit.faceIndex)?.[1]
 }
 const resolve=id=>resolveGhost(id,key,tiles,p)?.faceIndex
 const paths=[]
 const probe=(x,z)=>{
  const h=castGhost(new GhostRay(new GhostPoint(x,800,z),new GhostPoint(0,-1,0)),[m])
  return h&&rows.find(r=>r[0]>h.faceIndex)?.[1]
 }
 const ground=rows[a][9]-500
 function grid(x,z){
  return new window.ghostQA.WalkGrid([[t.land.children[0],1],[m,3]],x,ground,z,8,6,8)
 }
 for(let i=lo(a);i<hi(a);i+=3){
  const [v,w,u]=[0,1,2].map(k=>new GhostPoint().fromArray(P,3*intact[i+k]).applyMatrix4(m.matrixWorld))
  const normal=w.clone().sub(v).cross(u.clone().sub(v)).normalize()
  if(Math.abs(normal.y)>.01)continue
  const [e,f]=[[v,w],[v,u],[w,u]].sort(([v1,v2],[w1,w2])=>Math.abs(v1.y-v2.y)-Math.abs(w1.y-w2.y))[0]
  const width=e.distanceTo(f)
  if(width<6)continue
  for(const step of [.50,.29,.71,.15,.85]){
  const x=e.x*step+f.x*(1-step),z=e.z*step+f.z*(1-step)
  let dx=normal.x,dz=normal.z
  if(probe(x+dx,z+dz)===src){dx*=-1;dz*=-1}
  if(probe(x+2.2*dx,z+2.2*dz)||probe(x-3*dx,z-3*dz)!==src)continue
  if(grid(x,z).clear(x,z,ground))continue
  if(!paths.some(p=>Math.hypot(p.x-x,p.z-z)<.12))paths.push({x,z,dx,dz,width})
  }
 }
 check(paths.length,'could not reproduce original obstruction')
 check(a>=0&&b>=0&&!p.replaced.has(src)&&!p.replaced.has(dst),'before')
 check(ray(a)===src&&ray(b)===dst,'before pick '+[ray(a),ray(b)])
 check(resolve(src)===lo(a)/3&&resolve(dst)===lo(b)/3,'before lookup')
 // Exercise mutations on disposable copies, not live rows or buffers.
 let blocked=0
 function fake({mode='normal',review=false,visible=true,on=true,enable=true,geometry=m.geometry,change=()=>{}}={}){
  const mapped=rows.slice()
  for(const j of [a,b,a-1,b-1])if(j>=0)mapped[j]=[...rows[j]]
  change(mapped)
  const fake={visible:true,userData:{rows:mapped},geometry}
  const T={on,mode,review,tiles:new Map([[key,{blocks:{visible,children:[fake]}}]])}
  return ghostPairs(T,enable).some(([i])=>i===src)
 }
 check(fake(),'guard unexpectedly rejected current rows')
 function reject(input){
  check(!fake(input),'accepted mismatch '+blocked);blocked++
 }
 for(const input of [{on:false},{visible:false},{review:true},{mode:'source'},{mode:'home'},{mode:'sat'},{enable:false}])reject(input)
 for(const change of [
  r=>r.splice(b,1),r=>r[a][1]+='x',r=>r[b][1]+='x',
  r=>r[a][2]='known place',r=>r[a][3]=5,r=>r[a][4]=2,r=>r[a][6]=3,r=>r[a][7]='retail',
  r=>r[a][12]='w0',r=>r[b][7]='industrial',r=>r[b][10]+=.01,r=>r[a][8]++,
  r=>r[a][0]++,r=>r[b-1][0]++,r=>r[(a+3)%rows.length]=r[a],
  r=>r[(b+3)%rows.length]=r[b],r=>[r[b],r[a]]=[r[a],r[b]]
 ])reject({change})
 for(const j of [a,b]){
  const pos=P.slice(),id=ix.slice()
  id[lo(j)]+=1;pos[3*ix[lo(j)]]+=.01
  reject({geometry:{index:{array:id},attributes:m.geometry.attributes}})
  reject({geometry:{index:m.geometry.index,attributes:{position:{array:pos}}}})
 }
 function restored(){
  check(!p.replaced.has(src)&&!p.ghosts?.has(src),'stale mask')
  check(ix.length===intact.length&&ix.every((id,i)=>id===intact[i]),'incomplete restore')
  check(ray(a)===src&&ray(b)===dst&&resolve(src)===lo(a)/3,'restore pick')
 }
 let scans=0
 function folded(){
  check(p.replaced.has(src)&&!p.replaced.has(dst)&&p.ghosts?.get(src)===dst,'mask membership')
  check(ix.every((v,i)=>v===(i>=lo(a)&&i<hi(a)?intact[lo(a)]:intact[i])),'collateral triangle')
  check(ray(a)!==src&&ray(b)===dst,'masked pick')
  check(resolve(src)===lo(b)/3&&resolve(dst)===lo(b)/3,'masked lookup')
  scans++
 }
 p.qaGhosts=true;p.synchronise();folded()
 p.synchronise();folded()
 const mode=tiles.mode
 for(const kind of ['source','home','review','sat','off']){
  if(kind==='review')tiles.review=true
  else if(kind==='off')p.qaGhosts=false
  else tiles.mode=kind
  p.synchronise();restored()
  p.qaGhosts=true;tiles.review=false;tiles.mode=mode;p.synchronise();folded()
 }
 const start=performance.now()
 for(let n=0;n<100;n++)p.synchronise()
 const elapsed=performance.now()-start
 folded()
 const routes=[]
 for(const {x,z,dx,dz}of paths.sort((a,b)=>b.width-a.width)){
  const clear=grid(x,z)
  let good=true,level=ground
  for(let i=0;i<=30;i++){
   const distance=2.2-i*.2
   const test=clear.tryAt(x+distance*dx,z+distance*dz,level)
   if(test===null){good=false;break}
   level=test
  }
  if(!good)continue
  routes.push({x,z,dx,dz,ground})
 }
 check(routes.length,'no clear crossing')
 window.cityQA.wake()
 return {routes,blocked,scans,triangles:(hi(a)-lo(a))/3,sourcePick:true,targetPick:true,
   guardedLookup:true,allOtherIndicesUnchanged:true,restorations:5,
   msPerSynchronise:Math.round(elapsed*100)/10000}
}
function selectRoute(routes){
 const f=window.cityQA.foot,{worldMeshes,WalkGrid,Obstacles}=window.ghostQA
 for(const {x,z,dx,dz,ground}of routes){
  const m=worldMeshes(f.tiles,f.streets,f.sport,x,z,16)
  const g=new WalkGrid(m,x,ground,z,8,9,14),obstacles=new Obstacles(f,x,z,15)
  const sx=x+2.2*dx,sz=z+2.2*dz
  const start=g.floor(sx,sz,ground-2,ground+2,true,f.mask)
  if(!start)continue
  let pass=true,level=start.y
  for(let i=0;i<=33;i++){
   const a=sx-.18*i*dx,b=sz-.18*i*dz
   const h=g.tryAt(a,b,level,f.mask)
   if(h===null||obstacles.overlaps(a,b,h+.32,h+1.83,.30)||f.streets?.traffic?.overlaps(a,b,h,.30)){
    pass=false;break
   }
   level=h
  }
  if(pass)return [sx,-sz,Math.atan2(-dx,dz)*180/Math.PI,2,start.y-f.ht(sx,-sz),70]
 }
 throw Error('No valid street-level route')
}
const browser=await openBrowser(),report={}
try{
 const page=await setup(browser,Number(process.env.W||1024),Number(process.env.H||620))
 const script=new URL(app.endsWith('candidate.html')?'candidate.js':'app.js',app).href
 await page.route(script,route=>route.fulfill({contentType:'text/javascript',body:code.outputFiles[0].text}))
 await page.goto(app+'?qa=1&clean&hour=day&aa=1',{waitUntil:'domcontentloaded'})
 await ready(page,240)
 for(const c of cases){
  const key=c.key,src=c.source.id,dst=c.target.id
  if(process.argv.length>2&&!process.argv.includes(src))continue
  const response=await page.request.get(new URL('/city/v2/solid/'+key+'.json',app).href)
  assert.equal(response.ok(),true)
  const rows=await response.json(),a=rows.find(r=>r[1]===src),b=rows.find(r=>r[1]===dst)
  const config=process.env.POSE?process.env.POSE.split(',').map(Number):views[src]||[190,53,55,18]
  const view=[(a[10]+b[10])/2,(a[11]+b[11])/2,...config,0,false,46]
  await page.evaluate(v=>{
   const q=window.cityQA
   q.tiles.places.qaGhosts=false
   q.tiles.places.synchronise()
   q.go('重影复核',...v)
  },view)
  await page.waitForTimeout(325);await ready(page,270)
  await page.screenshot({path:base+src+'-before.jpg',quality:90})
  const field=async(corrected,ambient)=>page.evaluate(checkField,{key,src,corrected,ambient})
  const original=[await field(false,false),await field(false,true)]
  report[src]=await page.evaluate(validation,{key,src,dst})
  await ready(page,515)
  await page.screenshot({path:base+src+'-after.jpg',quality:90})
  const patch=[await field(true,false),await field(true,true)]
  for(const enable of [false,true]){
   await page.evaluate(enable=>{
    const p=cityQA.tiles.places
    p.qaGhosts=enable;p.synchronise();cityQA.wake()
   },enable)
   await page.waitForTimeout(160);await ready(page,220)
   const samples=[await field(enable,false),await field(enable,true)]
   assert.deepEqual(samples.map(p=>p.hash),(enable?patch:original).map(p=>p.hash))
  }
  report[src].gpu={court:patch[0],ambient:patch[1],undo:true,redo:true,
    textureChange:patch[1].textures-original[1].textures}
  const route=await page.evaluate(selectRoute,report[src].routes);delete report[src].routes
  await page.evaluate(route=>cityQA.foot.start(route),route)
  await page.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:20000})
  await ready(page,205)
  const pose=await page.evaluate(()=>({position:cityQA.foot.coords,adjusted:cityQA.foot.adjusted}))
  assert.ok(pose.adjusted<.10,'walk entry adjusted '+pose.adjusted)
  await page.keyboard.down('Shift')
  await page.keyboard.down('w')
  try{
   await page.waitForFunction(r=>{
    const p=cityQA.foot.coords
    return Math.hypot(p[0]-r[0],p[1]-r[1])>5.25
   },route,{timeout:15000})
  }finally{
   await page.keyboard.up('w');await page.keyboard.up('Shift')
  }
  const coords=await page.evaluate(()=>cityQA.foot.coords)
  const yaw=route[2]*Math.PI/180
  const along=(coords[0]-route[0])*Math.sin(yaw)+(coords[1]-route[1])*Math.cos(yaw)
  assert.ok(along>5,'failed wall traversal '+along)
  report[src].crossingMetres=+along.toFixed(2)
  report[src].landingAdjustment=pose.adjusted
  await page.keyboard.press('g')
  await page.waitForFunction(()=>!cityQA.foot.active)
  assert.deepEqual(await page.evaluate(()=>window.cityQA.tiles.errors),[])
  console.log(src,JSON.stringify(report[src]))
 }
 assert.deepEqual(page.errors,[])
 if(process.argv.length===2)writeFileSync(base+'render.json',JSON.stringify(report,null,1)+'\n')
}finally{await browser.close()}
