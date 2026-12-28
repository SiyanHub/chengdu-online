import * as T from 'three'
import {icon} from '../viewer/next/icons.mjs'
import {initScene} from '../viewer/next/render.js'
import {loadStage} from './theatre.mjs'
import {install,Places,warmLandmarks} from '../viewer/next/places.js'
import {castFirst} from '../viewer/next/picking.mjs'
import {Flight} from '../viewer/next/flight.mjs'
import {Walking} from '../viewer/next/walk.js'
import {LandingTool} from '../viewer/next/landing.js'
import {Play} from '../viewer/next/play.js'
import {Streets} from '../viewer/next/streets.js'
import {Canopy} from '../viewer/next/trees.js'
import {EarlyFrames} from '../viewer/next/daybreak.mjs'
import {groundTextures,River} from '../viewer/next/land.js'
import {cityEngine,startCore,runtime,usage,level} from '../viewer/next/engine.mjs'
import {spots as originalStops,wayfinding as jinliRoads} from './stops.mjs'
import {base,street,basketball,waterAt} from './roads.mjs'
import {neighborhood} from './streetscape.mjs'
import {station} from './station.mjs'
import {district} from './districts.mjs'
import {StageMap} from './districtMap.mjs'
import {mountTrips,thumbnail} from './trips.mjs'
const $=id=>document.getElementById(id),all=s=>Array.from(document.querySelectorAll(s))
const rad=Math.PI/180,clamp=T.MathUtils.clamp
const params=new URLSearchParams(location.search)
const stage=params.get('district')==='east'?station:district(params.get('district'))
const setId=stage?.id||'jinli'
const title=stage?.title||'灯下锦里'
const spots=stage?.spots||originalStops
const wayfinding=stage?.roads||jinliRoads
const [minX,maxX,minZ,maxZ]=stage?.bounds||[-289,291,-233,237]
const furthest=stage?Math.max(780,maxX-minX,maxZ-minZ):625
const mobile=()=>innerWidth<720
const vector=(x,h,z)=>new T.Vector3(x,h,z)
all('[data-icon]').forEach(i=>i.innerHTML=icon(i.dataset.icon))
let dirty=true,hideFlash
const wake=()=>{dirty=true}
function flash(s,d=2450){
 const f=$('status');f.hidden=false;f.textContent=s
 clearTimeout(hideFlash)
 hideFlash=setTimeout(()=>f.hidden=true,d)
}
function dismiss(){
 $('gallery').hidden=$('layersPanel').hidden=true
 $('controls').classList.remove('expanded')
 $('toolMenu').setAttribute('aria-expanded','false')
}
async function main(){
 document.title='成都 Online · '+title
 document.body.dataset.district=setId
 $('startMsg').textContent='正在载入'+title
 const cfg={tiles:{'0_0':[1]},fonts:[new Map,new Map]}
 const boot=startCore(HAS_WASM,cfg,[-512,512,512,3,3,10],new Int16Array(9).buffer)
 const {renderer,scene,camera,light,setTime,draw,pass}=initScene($('space'),wake)
 const canvas=renderer.domElement
 const preview=new EarlyFrames(renderer,scene,camera)
 canvas.tabIndex=0;canvas.setAttribute('aria-label','拖动视角，按 G 步行，M 游记')
 const keysArt=stage?.art||['wuhou','anshun']
 const loading=loadStage(keysArt,title)
 groundTextures(wake)
 const warm=warmLandmarks(renderer,camera,scene,pass)
 const land=new T.Group(),blocks=new T.Group(),strips=new T.Group(),sports=new T.Group(),decor=new T.Group()
 const tiles={
  scene,cfg,update:wake,tiles:new Map([['0_0',{land,blocks}]]),want:new Set(['0_0']),busy:0,jobs:[],errors:[],on:true,
  select(){wake()},
  intersect(query,ground=false,opt={}){
   const meshes=[...land.children,...opt.extra||[]]
   if(!ground){
    meshes.push(...blocks.children)
    for(const g of places.groups.values())meshes.push(...g.children)
   }
   return castFirst(query,meshes,opt)
  }
 }
 const places=new Places(tiles)
 const points=[]
 for(let x=69;x<251;x+=13)for(let z=-123;z< -45;z+=12)points.push([x,z,-7.19])
 const river=stage?null:new River(renderer,camera,scene,tiles,{'0_0':points})
 const streets=new Streets(tiles,{'0_0':1},wayfinding)
 streets.loaded.set('0_0',strips)
 const sport=tiles.sport={busy:false,loaded:new Map([['0_0',sports]])}
 const canopy=tiles.canopy=new Canopy(scene,wake,renderer)
 const arch={forms:{object:null},fittings:{groups:new Map},pending:false}
 const plants=[],pools=[]
 const keys=new Set()
 const ht=stage?.floor||((x,n)=>level(x,n)??0)
 const ctr=new Flight(camera,canvas,ht,keys)
 ctr.maxDistance=furthest
 const aim=ctr.target
 const groupKey='stage'
 let play,foot,drop,pose=0,tag='',previous=null,first=true,lightName='',fromSpot=true
 // The strip mesh is visible to both collision systems. The trees use the
 // existing crown/atlas renderer and the local planting schedule.
 if(!stage){base(land,decor);street(strips,plants);basketball(sports)}
 await document.fonts.ready
 if(!stage)neighborhood(blocks,decor,plants,pools)
 await boot
 document.documentElement.dataset.engine=runtime()
 const groups=await loading
 if(stage)stage.build({land,blocks,strips,sports,decor,plants,pools,groups})
 for(const [i,g]of groups.entries()){
  for(const m of g.children)install(m)
  places.groups.set(stage?keysArt[i]:i===0?groupKey:'arcade',g)
 }
 const record=groups[0].children[0].userData.place
 record.planting=(record.planting||[]).concat(plants)
 record.pools=(record.pools||[]).concat(pools)
 places.synchronise()
 scene.add(land,blocks,strips,sports,decor,...groups)
 scene.updateMatrixWorld(true)
 const setHour=hour=>{
  if(!['day','night','gold'].includes(hour))return
  lightName=hour;setTime(hour);document.body.dataset.hour=hour
  for(const b of all('#hours button')){
   const on=b.dataset.hour===hour;b.classList.toggle('sel',on);b.setAttribute('aria-pressed',on)
  }
  wake()
 }
 const clean=on=>{
  document.body.classList.toggle('clean',on)
  dismiss();drop?.stop()
  if(on&&!params.has('clean')){document.body.classList.add('active');setTimeout(()=>document.body.classList.remove('active'),2600)}
  wake()
 }
 function go(name,x,n,d,b,p,h,fov=46){
  if(foot?.active)foot.stop(false)
  dismiss();drop?.stop();keys.clear();ctr.stop()
  fromSpot=false;tag=name
  $('place').textContent=tag;$('category').textContent=title;$('english').textContent='Chengdu'
  camera.fov=fov;camera.updateProjectionMatrix()
  const a=b*rad,v=p*rad
  aim.set(x,h,-n)
  camera.position.copy(aim).add(vector(d*Math.sin(a)*Math.cos(v),d*Math.sin(v),d*Math.cos(a)*Math.cos(v)))
  ctr.keepAbove();ctr.update();wake()
 }
 function visit(i,keepLight=false){
  const s=spots[i];if(!s)return
  pose=i;const cameraPose=[...s[3]]
  if(camera.aspect<1.09){
   cameraPose[6]=Math.min(97,Math.atan(Math.tan(cameraPose[6]*rad*.5)*1.17/camera.aspect)*2/rad)
   if(!stage&&(i===0||i===1||i===4)||stage&&cameraPose[2]>80)cameraPose[2]*=1.19
  }
  go(s[0],...cameraPose)
  if(!keepLight)setHour(s[2])
  fromSpot=true
  $('english').textContent=s[1]
  $('number').innerHTML=String(i+1).padStart(2,'0')+'<span>/</span><span>'+spots.length+'</span>'
  all('#sights button').forEach((a,k)=>a.classList.toggle('sel',i===k))
 }
 function around(x,n){
  let best=31,label=''
  for(const s of spots){
   const d=Math.hypot(s[4][0]-x,s[4][1]-n)
   if(d<best){best=d;label=s[0]}
  }
  return label
 }
 const shared={camera,aim,canvas,ctr,tiles,streets,sport,canopy,arch,keys,ht,wake,flash,wayfinding}
 foot=new Walking({...shared,around,district:setId,
  read:()=>({name:tag,index:-1,landing:fromSpot?spots[pose][4]:undefined,match:fromSpot,az:ctr.bearing/rad,dist:ctr.far}),
  begin(){drop?.stop();dismiss()},
  beforeStop(){play?.reset()},captured:()=>play?.capture,
  dismiss,returnAt(x,n,a,h){go(around(x,n)||'街区漫游',x,n,83,a,43,h+1.64)}
 })
 foot.mask.water=stage?stage.waterAt||(()=>false):waterAt
 drop=new LandingTool({...shared,foot,busy:()=>false,dismiss,toStreet(a){foot.start(a.coords,a)}})
 const host={lantern:!stage,district:setId,...shared,scene,renderer,foot,places,icon,engine:cityEngine,setTime:setHour,dismiss,
  get photoReady(){return preview.finished},
  cancel(){drop.stop();dismiss();keys.clear();ctr.stop();document.activeElement?.blur()},
  travel(p,name){
   go(name,p[0],p[1],76,-p[2],47,2.1)
   foot.start(p)
  },
  jump(x,n,yaw=0){
   go('街区漫游',x,n,78,-yaw,45,3)
   foot.start([x,n,yaw,4,undefined,67])
  }}
 stage?.attach?.(host)
 if(setId==='nature')host.wingPose=spots[5][4]
 if(setId==='caotang')host.poemPose=spots[0][4]
 host.railJourney??={id:'rail',remote:true}
 const corner=spots.find(s=>s[0].includes('茶'))
 if(corner)host.teaCorner={place:corner[0],pose:corner[4],hour:corner[2]}
 const trips=mountTrips({host,id:setId,title,visit,stage})
 play=new Play(host)
 trips.bind(play)
 const guide=new StageMap({host,play,title,spots,pose:()=>fromSpot?pose:-1,visit,bounds:[minX,maxX,minZ,maxZ],land,blocks,strips,groups,sports})
 function sample(x,y){
  ctr.cast(x,y)
  return tiles.intersect(ctr.ray,false,{extra:strips.children.concat(sports.children)})
 }
 ctr.sample=sample
 ctr.addEventListener('change',wake)
 ctr.addEventListener('end',wake)
 ctr.addEventListener('start',()=>{
  previous=[tag,aim.x,-aim.z,ctr.far,ctr.bearing/rad,ctr.slope/rad,aim.y,camera.fov]
  dismiss();fromSpot=false
 })
 let touch
 canvas.onpointerdown=e=>{
  dismiss();document.activeElement?.blur()
  touch=e.isPrimary&&e.button===0?[e.clientX,e.clientY,e.pointerId]:null
 }
 canvas.onpointerup=e=>{
  if(!touch||touch[2]!==e.pointerId)return
  const a=touch;touch=null
  if(foot.active||!ctr.tap||Math.hypot(e.clientX-a[0],e.clientY-a[1])>(e.pointerType==='touch'?8:4))return
  if(drop.active||e.shiftKey)drop.drop(e)
 }
 canvas.ondblclick=e=>{
  if(foot.active||drop.active)return
  const h=sample(e.clientX,e.clientY)
  if(h)go(h.object.name||'街区漫游',h.point.x,-h.point.z,clamp(h.distance*.44,8,133),ctr.bearing/rad,22,h.point.y+1.4)
 }
 const home=()=>visit(0)
 $('home').onclick=home
 const step=n=>visit((pose+n+spots.length)%spots.length)
 $('next').onclick=()=>step(1);$('prev').onclick=()=>step(-1)
 $('more').onclick=()=>{
  const open=$('gallery').hidden;dismiss();drop.stop()
  $('gallery').hidden=!open
  if(open)$('sights').children[pose].scrollIntoView({block:'nearest'})
 }
 for(const [i,s]of spots.entries()){
  const b=document.createElement('button');b.dataset.i=i;b.onclick=()=>visit(i)
  const thumb=document.createElement('span');thumb.className='thumb'
  thumb.style.backgroundImage=thumbnail(setId,i)
  const label=document.createElement('b');label.textContent=s[0]
  b.append(thumb,label);$('sights').append(b)
 }
 $('totalSpots').textContent=spots.length
 $('help').onclick=()=>{host.cancel();$('intro').showModal()}
 $('intro').querySelector('button').onclick=()=>$('intro').close()
 $('layers').onclick=()=>{const show=$('layersPanel').hidden;dismiss();$('layersPanel').hidden=!show}
 $('flow').onchange=()=>{pass.fast=$('flow').checked;wake()}
 $('shadows').onchange=wake
 for(const b of all('[data-close]'))b.onclick=dismiss
 for(const b of all('#hours button'))b.onclick=()=>setHour(b.dataset.hour)
 $('photo').onclick=()=>clean(true)
 $('returnUI').onclick=()=>clean(false)
 const toggle=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
 $('full').onclick=()=>toggle().catch(()=>flash('当前窗口不支持全屏'))
 $('toolMenu').onclick=()=>{
  const open=$('controls').classList.toggle('expanded')
  $('toolMenu').setAttribute('aria-expanded',open)
 }
 const refocus=(d=ctr.far,b=ctr.bearing/rad,p=ctr.slope/rad)=>go(tag,aim.x,-aim.z,clamp(d,3.2,furthest),b,p,aim.y,camera.fov)
 $('north').onclick=()=>refocus(ctr.far,0)
 $('plus').onclick=()=>refocus(ctr.far*.72);$('minus').onclick=()=>refocus(ctr.far*1.39)
 $('pitch').onclick=()=>refocus(ctr.far,ctr.bearing/rad,ctr.slope>1.3?30:89.9)
 $('focus').onclick=()=>stage?go(title,...stage.focus):go(title,0,6,mobile()?585:483,22,57,3,mobile()?79:53)
 window.addEventListener('keydown',e=>{
  if(e.isComposing||e.ctrlKey||e.altKey||e.metaKey||document.querySelector('dialog[open]')||e.target.matches('input,textarea'))return
  if(e.code==='Escape'){
   if(ctr.holding){keys.clear();ctr.stop();return}
   if(drop.active){drop.stop();return}
   if(document.body.classList.contains('clean')){clean(false);return}
   if(!$('gallery').hidden||!$('layersPanel').hidden){dismiss();return}
   if(play.escape())return
   if(foot.active)foot.stop()
   return
  }
  if(!e.repeat&&e.code==='KeyH')clean(!document.body.classList.contains('clean'))
  if(!foot.active&&!e.repeat){
   if(e.code==='Home')home()
   if(e.code==='KeyP')drop.toggle()
   if(e.code==='KeyR')ctr.tune(0)
   if(e.code==='KeyZ'&&previous)go(...previous)
   if(e.code==='BracketRight')step(1)
   if(e.code==='BracketLeft')step(-1)
  }
  if(e.code==='Space'||e.code.startsWith('Arrow'))e.preventDefault()
  keys.add(e.code)
 })
 window.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',()=>keys.clear())
 window.addEventListener('resize',()=>{
  renderer.setSize(innerWidth,innerHeight,false)
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();wake()
 })
 const selected=+params.get('spot')
 visit(Number.isInteger(selected)&&spots[selected]?selected:0)
 if(params.has('hour'))setHour(params.get('hour'))
 if(params.has('clean'))clean(true)
 const v=params.has('walk')?params.get('walk').split(',').map(Number):null
 if(params.get('play')==='book')play.trip.open()
 else if(params.get('play')==='map')guide.open()
 else if(params.get('play')==='travel')trips.open()
 else if(params.has('play'))play.trip.start(params.get('play'),params.get('route'))
 else if(v){
  if(v.length>=4&&v.length<=6&&v.every(Number.isFinite)&&v[0]>minX&&v[0]<maxX&&-v[1]>minZ&&-v[1]<maxZ)foot.start(v)
  else foot.start()
 }
 let t0=0,after=0
 const prev=new T.Vector3(),q=new T.Quaternion()
 const update=t=>{
  requestAnimationFrame(update)
  const dt=clamp((t-t0)/1000,.0001,.09);t0=t
  if(trips.visible||guide.visible)keys.clear()
  else if(foot.active){if(!play.tick(dt))foot.tick(dt)}
  else{
   ctr.tick(dt)
   const a=camera.position
   const dx=clamp(a.x,minX,maxX)-a.x,dy=clamp(a.y,ht(a.x,-a.z)+1.8,furthest+35)-a.y,dz=clamp(a.z,minZ,maxZ)-a.z
   if(dx||dy||dz){a.add(vector(dx,dy,dz));aim.add(vector(dx,dy,dz));ctr.update();wake()}
  }
  play.updateVisitors(dt)
  if(!dirty&&pass.moving&&t>after&&!play.traffic.moving&&!play.rail?.moving&&!play.visitors.moving)wake()
  if(!dirty){if(preview.finished&&!streets.busy&&!canopy.pending)pass.progress(t);return}
  dirty=false
  const d=Math.max(1,ctr.far)
  streets.update(aim,d,camera,true,false)
  canopy.update([],aim,d,true,camera.position,false,places)
  if(foot.pending)foot.ready()
  guide.finish()
  drop.render();play.project()
  light(aim,d,$('shadows').checked)
  scene.fog.density=Math.max(scene.fog.density,(setId==='jinli'?(lightName==='night'?.00206:.00239):setId==='east'?.00154:setId==='town'?.00114:.00097)*Math.min(1,875/furthest))
  const moving=prev.distanceToSquared(camera.position)>1e-6||1-Math.abs(q.dot(camera.quaternion))>1e-9
  if(moving&&t0>10&&(foot.active||ctr.engaged))after=t+125
  prev.copy(camera.position);q.copy(camera.quaternion)
  if(preview.finished){
   river?.update(aim,d,aim.x>0||d>90)
   draw((t<after||play.traffic.moving||play.rail?.moving||play.visitors.moving)&&!play.trip.nextShot&&!play.wings.nextShot&&!document.body.classList.contains('clean'))
   play.trip.captureFrame();play.wings.captureFrame()
  }else preview.paint()
  $('north').children[0].style.transform='rotate('+ctr.bearing+'rad)'
  $('pitch').textContent=ctr.slope>1.3?'3D':'2D'
  if(first&&!streets.busy&&!canopy.pending){
   first=false;$('startup').style.opacity=0;setTimeout(()=>$('startup').hidden=true,400)
  }
 }
 warm.then(()=>{preview.finish();wake()})
 if(params.has('qa')){
  window.cityCore=usage
  window.cityQA={tiles,camera,foot,renderer,scene,play,pass,wake,visit,ctr,go,streets,places,landing:drop,atlasUI:{setTime:setHour},edition:'jinli',district:setId,spots,trips,guide,
   get ready(){return preview.finished&&!dirty&&!first&&!streets.busy&&!canopy.pending&&!foot.pending&&!ctr.engaged&&pass.settled},
   get report(){return {errors:tiles.errors,triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,feet:foot.active?foot.coords:null,trees:canopy.total,places:places.groups.size,engine:runtime()}}
  }
 }
 requestAnimationFrame(update)
}
main().catch(e=>{
 console.error(e)
 $('startMsg').textContent='无法载入 · '+e.message
 if(typeof PACKED_SCENES!=='undefined'){
  const link=document.createElement('a')
  link.textContent='返回街区选择';link.href='./';link.style.cssText='color:white;padding:12px;pointer-events:auto'
  $('startup').append(link)
 }
})
