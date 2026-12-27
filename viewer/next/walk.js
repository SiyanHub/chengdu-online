import * as T from 'three'
import {WalkGrid,EYE,WaterMask,worldMeshes,sequence} from './walknet.mjs'
import {Obstacles,obstacleKey} from './solids.mjs'
import {landings as cityLandings} from './landings.mjs'
const landings=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE?{}:cityLandings
const deg=Math.PI/180,clamp=T.MathUtils.clamp,$=id=>document.getElementById(id)
const coarse=()=>matchMedia('(pointer:coarse)').matches
const disabled=()=>document.activeElement?.matches('input,textarea,select,[contenteditable=true]')||document.querySelector('dialog[open]')
const heading=yaw=>(yaw/deg%360+360)%360
const distance=14
const controls=['KeyW','KeyA','KeyS','KeyD','ArrowLeft','ArrowRight','ArrowDown','ArrowUp']
export class Walking {
 constructor(info){
  Object.assign(this,info)
  this.mask=new WaterMask(this.tiles)
  this.pending=this.active=false
  this.drag=null;this.held=null;this.axes=[0,0];this.speed=1.73;this.yaw=0;this.up=0
  this.eye=new T.Vector3()
  this.stick=$('stick');this.stud=this.stick.children[0]
  this.bind()
 }
 bind(){
  const {canvas,stick}=this
  $('onFoot').onclick=()=>this.toggle()
  $('exitFoot').onclick=()=>this.stop()
  $('pace').onclick=()=>this.fast(!this.jog)
  $('lookLevel').onclick=()=>{this.up=0;this.face()}
  $('walkLink').onclick=()=>this.link()
  window.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||disabled()||e.repeat)return
   if(e.code==='KeyG'){e.preventDefault();this.toggle()}
   if(!this.active)return
   if(controls.includes(e.code)){e.preventDefault();if(!$('inspect').hidden)this.dismiss()}
  })
  window.addEventListener('blur',()=>this.release())
  canvas.addEventListener('pointerdown',e=>{
   if(!this.active||this.captured?.()||this.drag||this.pending||e.button===1)return
   const look=e.button===2&&e.pointerType!=='touch'
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,rot:this.yaw,p:this.up,look}
   try{canvas.setPointerCapture(e.pointerId)}catch{}
   if(look){
    document.body.classList.add('cameraLook')
    if(this.ctr.useLock&&canvas.requestPointerLock){
     try{canvas.requestPointerLock()?.catch(()=>{})}catch{}
    }
   }
  })
  canvas.addEventListener('pointermove',e=>{
   const a=this.drag
   if(!this.active||this.captured?.()||!a||a.id!==e.pointerId)return
   if(a.look){
    const locked=document.pointerLockElement===canvas
    const dx=locked?e.movementX:e.clientX-a.x,dy=locked?e.movementY:e.clientY-a.y
    a.x=e.clientX;a.y=e.clientY
    const scale=this.ctr.sensitivity*clamp(this.camera.fov/58,.55,1.78)*1.87/clamp(innerHeight,570,1280)
    this.yaw+=dx*scale
    this.up=clamp(this.up-dy*scale,-78*deg,85*deg)
    this.face()
    return
   }
   const sensitivity=(e.pointerType==='touch'?1.85:1.19)*this.camera.fov*deg/innerHeight
   this.yaw=a.rot-(e.clientX-a.x)*sensitivity
   this.up=clamp(a.p+(e.clientY-a.y)*sensitivity,-78*deg,85*deg)
   this.face()
  })
  for(const k of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(k,e=>{
   if(this.drag?.id!==e.pointerId)return
   if(k==='lostpointercapture'&&this.drag.look&&document.pointerLockElement===canvas)return
   this.releaseLook()
  })
  window.addEventListener('mouseup',e=>{if(e.button===2&&this.drag?.look)this.releaseLook()})
  document.addEventListener('pointerlockchange',()=>{
   if(!this.active)return
   if(document.pointerLockElement===canvas){
    if(!this.drag?.look)this.ctr.cancelLock()
   }else if(this.drag?.look)this.releaseLook()
  })
  document.addEventListener('visibilitychange',()=>{if(document.hidden)this.release()})
  canvas.addEventListener('wheel',e=>{
   if(!this.active||this.captured?.())return
   e.preventDefault()
   this.camera.fov=clamp(this.camera.fov+Math.min(5,Math.max(-5,e.deltaY*.034)),34,83)
   this.camera.updateProjectionMatrix();this.wake()
  },{passive:false})
  const steer=e=>{
   if(e.pointerId!==this.held)return
   const b=stick.getBoundingClientRect(),d=b.width*.3
   const a=(e.clientX-b.x-b.width*.5)/d,g=(e.clientY-b.y-b.height*.5)/d
   const scale=1/Math.max(1,Math.hypot(a,g))
   this.axes=[a*scale,-g*scale]
   this.stud.style.transform='translate('+d*a*scale+'px,'+d*g*scale+'px)'
  }
  stick.addEventListener('pointerdown',e=>{
   if(!this.active||this.pending||this.held!==null)return
   e.preventDefault();this.held=e.pointerId;stick.setPointerCapture(e.pointerId)
   steer(e)
  })
  stick.addEventListener('pointermove',steer)
  for(const k of ['pointerup','pointercancel','lostpointercapture'])stick.addEventListener(k,e=>{
   if(this.held===e.pointerId)this.release()
  })
 }
 fast(on){
  this.jog=on;$('pace').setAttribute('aria-pressed',on);$('pace').classList.toggle('sel',on)
  $('pace').querySelector('span').textContent=on?'快走':'步行'
 }
 releaseLook(){
  if(this.drag?.look)this.ctr.cancelLock()
  this.drag=null
 }
 release(){
  this.releaseLook()
  this.axes=[0,0];this.stud.style.transform='';this.held=null
 }
 toggle(){if(this.active)this.stop();else this.start()}
 async link(){
  if(this.pending||!this.active)return
  const u=new URL(location.href)
  u.hash='';u.search=''
  if(this.district)u.searchParams.set('district',this.district)
  if(this.base.store)u.searchParams.set('shop',this.base.store)
  else if(Number.isInteger(this.base.index)&&this.base.index>=0)u.searchParams.set('spot',this.base.index)
  u.searchParams.set('walk',this.coords.join(','))
  u.searchParams.set('hour',document.body.dataset.hour)
  try{await navigator.clipboard.writeText(u.href);this.flash('已复制这个视角的本地链接')}
  catch{
   const input=$('walkAddress');input.value=u.href;input.hidden=false;input.select()
   input.onblur=()=>{input.hidden=true}
  }
 }
 get coords(){
  return [this.eye.x,-this.eye.z,heading(this.yaw),this.up/deg,this.floor-this.ht(this.eye.x,-this.eye.z),this.camera.fov].map((x,i)=>+x.toFixed(i<2?3:2))
 }
 get isReady(){return !this.pending}
 face(){
  if(!this.active)return
  const {camera,eye,aim}=this
  const cp=Math.cos(this.up)
  camera.position.copy(eye)
  aim.set(Math.sin(this.yaw)*cp,Math.sin(this.up),-Math.cos(this.yaw)*cp).multiplyScalar(distance).add(eye)
  camera.lookAt(aim);camera.updateMatrixWorld()
  this.wake()
 }
 nameAt(force=false){
  const {eye,base}=this
  if(!force&&this.distance<this.nextName)return
  this.nextName=this.distance+2.4
  const delta=Math.hypot(eye.x-this.spawn.x,eye.z-this.spawn.z)
  if((base.match||base.store)&&delta<(base.store?26:base.road?31:55)){
   $('walkSpot').textContent=base.name
   return
  }
  const item=this.wayfinding.near(eye.x,-eye.z,this.lastName)
  this.lastName=item?.name||''
  const label=this.around(eye.x,-eye.z,this.floor-this.ht(eye.x,-eye.z))
  $('walkSpot').textContent=label||this.lastName||'成都'
 }
 start(explicit=null,manual=null){
  if(this.active)return
  const {camera,aim,ctr}=this
  this.base=this.read()
  this.selectedPlace=manual
  if(manual){
   this.base.store=null;this.base.road=null;this.base.landing=null;this.base.match=false
   if(manual.title){this.base.name=manual.title;this.base.match=true}
  }
  this.base.pos=camera.position.clone()
  this.base.aim=aim.clone()
  this.base.fov=camera.fov
  this.distance=0
  const {az,dist,index,match}=this.base
  let preset=explicit||this.base.landing
  if(!preset&&match)preset=landings[index]
  if(!preset&&dist>26000)preset=landings[1]
  const dx=camera.position.x-aim.x,dz=camera.position.z-aim.z
  const offset=Math.min(55,Math.max(3,dist*.343))/Math.max(.00001,Math.hypot(dx,dz))
  this.lookAt=aim.clone()
  this.exact=!!preset
  const [x,n,yaw,tilt,height,fov]=preset||[aim.x+dx*offset,-aim.z-dz*offset,-az,5]
  if(explicit&&!manual){
   const loc=this.base.landing||landings[index]
   if(!loc||Math.hypot(loc[0]-x,loc[1]-n)>76){
    this.base.store='';this.base.match=false
   }
  }
  if(preset&&!explicit&&!this.base.match&&preset===landings[1]){
   this.base.name='天府广场';this.base.match=true
  }
  if(manual?.faceToward){
   const [ex,en]=manual.faceToward
   this.lookAt.set(ex,this.ht(ex,en)+2.5,-en)
  }
  this.explicit=explicit;this.desired=height
  this.yaw=yaw*deg;this.up=clamp(tilt,-78,85)*deg
  this.floor=this.ht(x,n)+(height??0)
  this.eye.set(x,this.floor+EYE,-n)
  this.spawn=this.eye.clone()
  this.begin()
  this.keys.clear();ctr.enabled=false;this.pending=true;this.active=true;this.cache=null
  camera.fov=clamp(fov|| (camera.aspect<1?75:66),34,83)
  camera.userData.eye=true;camera.updateProjectionMatrix()
  this.face()
  this.tiles.select(aim,distance,eyeCopy(this.eye))
  this.fast(false)
  document.body.classList.add('walking','landing')
  $('onFoot').setAttribute('aria-pressed','true')
  $('walkMode').setAttribute('aria-hidden','false')
  $('arrival').textContent='寻找落脚点'
  this.lastName=''
  this.nameAt(true)
  this.wayfinding.locate().then(()=>{if(this.active)this.nameAt(true)})
  $('trail').classList.toggle('onStreet',!!this.base.store)
  $('footDistance').textContent='0 m'
  this.release();this.wake()
 }
 ready(){
  if(!this.pending||this.tiles.busy||this.tiles.jobs.length||this.tiles.places.busy||this.streets.busy||this.sport.busy||this.canopy.pending||this.arch.pending)return
  const {eye}=this
  const start=performance.now()
  const ground=this.locate(eye.x,eye.z)
  if(!ground){
   this.stop(false);this.flash('周围没有找到合适的地面，可以从街道或广场进入',3800)
   return
  }
  const {x,y,z,kind}=ground
  this.eye.set(x,y+EYE,z);this.floor=y
  this.adjusted=Math.hypot(x-this.spawn.x,z-this.spawn.z)
  if(this.selectedPlace&&this.adjusted>3.4){
   this.flash('落点有遮挡，已移到 '+Math.round(this.adjusted)+' 米外的空地',2700)
   this.base.match=false
  }
  if(!this.exact||this.adjusted>6&&(!this.selectedPlace||this.selectedPlace.faceToward)){
   const a=this.lookAt
   if(Math.hypot(a.x-x,a.z-z)>1.1)this.yaw=Math.atan2(a.x-x,z-a.z)
   if(!this.exact)this.up=clamp(Math.atan2(a.y-y-EYE,Math.hypot(a.x-x,a.z-z))*.53,-.11,.465)
  }
  if(this.base.road&&Math.hypot(eye.x-this.base.road.x,eye.z+this.base.road.n)>this.base.road.w*.5+13.6)this.base.match=false
  this.nameAt(true)
  this.build(eye.x,eye.z)
  if(this.selectedPlace)this.openView()
  this.pending=false;this.face()
  document.body.classList.remove('landing')
  this.lastStats={loadMs:Math.round(performance.now()-start),faces:this.cache.count,kind,adjusted:this.adjusted}
  this.howto()
 }
 // A façade tap can put the eye beside a wall. Check the actual corridor
 // in the local collision grid before choosing a comfortable first direction.
 openView(){
  const {eye,cache,objects}=this
  const probe=(a,lane=0)=>{
   const c=Math.cos(a),s=Math.sin(a)
   let h=this.floor
   for(let d=.36;d<7.68;d+=.345){
    const x=eye.x+s*d+c*lane,z=eye.z-c*d+s*lane
    const v=cache.tryAt(x,z,h,this.mask)
    if(v===null||objects.overlaps(x,z,v+.44,v+1.78,.232,true))return d
    h=v
   }
   return 7.68
  }
  const direct=a=>{
   const ray=new T.Raycaster(eye,new T.Vector3(Math.sin(a),.016,-Math.cos(a)),.12,52)
   return this.tiles.intersect(ray,false)?.distance??52
  }
  const protect=!!this.selectedPlace.wall||this.adjusted>1
  if(probe(this.yaw)>=5.4&&(!protect||direct(this.yaw)>22))return
  let best=-Infinity,face=this.yaw
  for(let j=-16;j<16;j++){
   const a=this.yaw+j*Math.PI/16
   const dist=probe(a)
   const wide=dist>.9?Math.min(probe(a,.45),probe(a,-.45)):0
   // Prefer looking along an open street instead of facing a wall a few metres away.
   const view=protect&&dist>2.4?direct(a):0
   const score=dist+.48*wide+1.31*Math.cos(a-this.yaw)+.21*view
   if(score>best){best=score;face=a}
  }
  this.yaw=face
  if(this.selectedPlace.wall)this.up=4*deg
  this.lastView={best,face}
 }
 howto(){
  if(this.hasWalked||this.adjusted>3.4)return
  this.hasWalked=true
  const root=document.body;root.classList.add('instructions')
  clearTimeout(this.timer);this.timer=setTimeout(()=>root.classList.remove('instructions'),5300)
 }
 locate(x,z){
  const e=this.floor,H=this.desired,near=new Obstacles(this,x,z,114)
  const search=(r,placed,cx=x,cz=z)=>{
   const origin=placed?e:this.ht(cx,-cz)
   const meshes=worldMeshes(this.tiles,this.streets,this.sport,cx,cz,r+3)
   const grid=new WalkGrid(meshes,cx,origin,cz,r,Math.max(10,r*.41),placed?13:498)
   const solid=(x===cx&&z===cz)?near:new Obstacles(this,cx,cz,14)
   let best=Infinity,answer=null
   const high=placed&&H!==undefined
   const tight=high?.729:placed?2.13:1.124
   const at=(t,v)=>{
    const a=cx+t,b=cz+v
    const base=high?e:this.ht(a,-b)
    let floor=grid.floor(a,b,base-(high?.93:3.7),base+tight,placed?true:'sky',this.mask)
    if(!floor&&!high&&base>120){
     const trail=grid.floor(a,b,base-9,base+8,'sky',this.mask)
     if(trail&&trail.kind<=2)floor=trail
    }
    if(!floor||!grid.clear(a,b,floor.y))return
    const h=floor.y
    if(solid.overlaps(a,b,h+.325,h+1.83))return
    let score=Math.hypot(t,v)+Math.abs(h-base)*.231+(floor.kind===1&&!placed?1.13:0)
    if(score>=best)return
    if(placed&&this.base.road&&!this.explicit){
     const ca=Math.sin(this.yaw),cb=Math.cos(this.yaw)
     if(solid.overlaps(a,b,h+.622,h+2.037,.683,true))score+=8.31
     if(floor.kind===5&&this.base.road.rank>3)score+=2.29
     for(let d=.41;d<6.73;d+=.47){
      const u=a+d*ca,v=b-d*cb
      if(!grid.at(u,v))break
      if(!grid.clear(u,v,h+.19,.202)||solid.overlaps(u,v,h+.871,h+2.314,.26,true)){
       score+=1.94*(7.28-d);break
      }
     }
    }
    if(!placed){
     const dx=this.lookAt.x-a,dz=this.lookAt.z-b,norm=Math.max(.001,Math.hypot(dx,dz))
     const ox=dx/norm,oz=dz/norm
     // Prefer a view with room for the first few steps. Sample the same
     // world surfaces used for locomotion. Narrow lanes are still usable.
     if(solid.overlaps(a,b,h+.47,h+1.99,.585,true))score+=6
     for(let d=.27;d<6.02&&d<norm;d+=.319){
      const u=a+ox*d,w=b+oz*d
      if(!grid.at(u,w))break
      if(!grid.clear(u,w,h+.22,.218)||solid.overlaps(u,w,h+.89,h+2,.208,true)){
       score+=(6.22-d)*2.4;break
      }
     }
     for(const s of [-.48,.48])if(!grid.clear(a-oz*s,b+ox*s,h)||solid.overlaps(a-oz*s,b+ox*s,h+.34,h+1.88))score+=1
    }
    if(score<best){best=score;answer={x:a,y:h,z:b,kind:floor.kind}}
   }
   at(0,0)
   for(let d=.46;d<r-.42&&d<best;d+=d<4?.46:d<13?1.128:2.5){
    const n=Math.min(78,Math.ceil(7.35*d)+5)
    for(let j=0;j<n;j++){
     const a=this.yaw+2*Math.PI*j/n
     at(-d*Math.sin(a),d*Math.cos(a))
    }
   }
   return answer
  }
  if(this.exact){
   const p=search(this.base.road&&!this.explicit?9:4,true)
   if(p)return p
  }
  const close=search(18,false)||search(47,false)||(this.selectedPlace?null:search(96,false))
  if(close||this.selectedPlace)return close
  // Deep lakes and large station halls may contain no safe floor at all.
  // Probe small detached patches along the shore, first toward the observer.
  const side=Math.PI/6
  for(const r of [124,168,230,317,426,576,802,1050,1390]){
   for(const dir of [0,1,-1,2,-2,3,-3,4,-4,5,-5,6]){
    const angle=this.yaw+side*dir
    const u=x-r*Math.sin(angle),v=z+r*Math.cos(angle)
    if(this.mask.water(u,v))continue
    const p=search(5,false,u,v)
    if(p)return p
   }
  }
  return null
 }
 build(x,z,near){
  const meshes=near||worldMeshes(this.tiles,this.streets,this.sport,x,z,22)
  this.cache=new WalkGrid(meshes,x,this.floor,z,10,4,5.24)
  this.objects=new Obstacles(this,x,z)
  this.lastProbe=performance.now()
 }
 check(){
  const {x,z}=this.eye,g=this.cache
  if(!g||Math.abs(this.floor-g.y)>2.65||Math.max(Math.abs(x-g.x),Math.abs(z-g.z))>7.21)this.build(x,z)
  else if(performance.now()-this.lastProbe>480){
   this.lastProbe=performance.now()
   const meshes=worldMeshes(this.tiles,this.streets,this.sport,x,z,22)
   if(sequence(meshes)!==g.key)this.build(x,z,meshes)
   else if(obstacleKey(this)!==this.objects.key)this.objects=new Obstacles(this,x,z)
  }
 }
 move(dx,dz){
  const me=this.eye
  const take=(u,v)=>{
   const x=me.x+u,z=me.z+v
   const h=this.cache.tryAt(x,z,this.floor,this.mask)
   if(h===null||this.objects.overlaps(x,z,h+.32,h+1.83)||this.streets?.traffic?.overlaps(x,z,h,.228))return false
   this.floor=h;me.x=x;me.z=z
   this.distance+=Math.hypot(u,v)
   return true
  }
  if(take(dx,dz))return true
  // Tangential slide along walls, including oblique walls.
  for(const theta of [.397,-.397,.83,-.83,1.237,-1.237]){
   const a=Math.cos(theta),b=Math.sin(theta)
   if(take((dx*a-dz*b)*a,(dz*a+dx*b)*a))return true
  }
  return false
 }
 tick(dt){
  if(!this.active||this.pending||disabled())return
  const key=k=>Number(this.keys.has(k))
  const dz=key('KeyW')-key('KeyS')+this.axes[1],dx=key('KeyD')-key('KeyA')+this.axes[0]
  const k=key('ArrowRight')-key('ArrowLeft'),j=key('ArrowUp')-key('ArrowDown')
  if(j||k){
   this.yaw+=dt*k*1.221
   this.up=clamp(this.up+dt*j*.972,-78*deg,85*deg)
  }
  const amount=Math.hypot(dx,dz)
  const walking=amount>.085
  if(walking){
   this.check()
   const step=(key('ShiftLeft')||key('ShiftRight')||this.jog?4.88:this.speed)*dt
   const n=Math.ceil(step/.109)
   const d=step/Math.max(1,amount)/n
   const s=Math.sin(this.yaw),c=Math.cos(this.yaw)
   for(let i=0;i<n;i++)if(!this.move((dz*s+dx*c)*d,(-dz*c+dx*s)*d))break
   this.nameAt()
   $('footDistance').textContent=this.distance<1000?Math.round(this.distance)+' m':(this.distance/1000).toFixed(2)+' km'
  }
  // Ease the eye independently of the feet over stairs.
  const delta=this.floor+EYE-this.eye.y
  if(Math.abs(delta)>.001)this.eye.y+=delta*(1-Math.exp(-dt*23.9))
  if(walking||j||k||Math.abs(delta)>.001)this.face()
 }
 stop(near=true){
  if(!this.active)return
  this.beforeStop?.()
  const {eye,camera,ctr,base}=this
  this.release();this.keys.clear()
  this.cache=null;this.objects=null;this.active=false;this.pending=false
  document.body.classList.remove('walking','landing','instructions')
  $('onFoot').setAttribute('aria-pressed','false')
  $('walkMode').setAttribute('aria-hidden','true')
  $('walkAddress').hidden=true
  this.dismiss()
  camera.fov=base.fov;camera.userData.eye=false
  camera.updateProjectionMatrix()
  this.aim.copy(base.aim);camera.position.copy(base.pos);ctr.enabled=true;ctr.update()
  this.lastProbe=0
  if(near&&(this.distance>12||Math.hypot(eye.x-this.spawn.x,eye.z-this.spawn.z)>12))this.returnAt(eye.x,-eye.z,-this.yaw/deg,this.floor-this.ht(eye.x,-eye.z))
  this.wake()
 }
}
const eyeCopy=v=>v.clone()
