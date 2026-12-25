import * as T from 'three'
import {flightStep} from './engine.mjs'
const RAD=Math.PI/180,clip=T.MathUtils.clamp
const flightKeys=['KeyW','KeyA','KeyS','KeyD','KeyE','KeyQ','ArrowLeft','ArrowRight','ArrowUp','ArrowDown']
const xy=e=>new T.Vector2(e.clientX,e.clientY)
const mouse=e=>e.pointerType!=='touch'
const dom=id=>document.getElementById(id)
const opt=k=>{try{return localStorage.getItem('cd.control.'+k)}catch{return null}}
const save=(k,v)=>{try{localStorage.setItem('cd.control.'+k,String(v))}catch{}}
// Compatibility path for a static file server that does not provide the Rust kernel.
function integrate(dt,a,p,h,d,vx,vy,vz,f,r,u,m){
 const sin=Math.sin(a),cos=Math.cos(a),c=Math.cos(p),s=Math.sin(p)
 const x=r*cos-f*c*sin,y=u-f*s,z=-r*sin-f*c*cos
 const rate=clip((6.1+clip(h,1,780000)*.341)*clip(m,.002,128),.36,285000)
 const norm=rate/Math.max(1,Math.hypot(x,y,z))
 const moving=f||r||u
 const tau=moving?.048:.025,ease=-Math.expm1(-dt/tau)
 const result=[],v=[vx,vy,vz],input=[x,y,z]
 for(let k=0;k<3;k++){
  const target=input[k]*norm,dv=target-v[k]
  result[k]=target*dt-dv*tau*ease
  let next=v[k]+dv*ease
  result[k+3]=(!moving&&Math.abs(next)<.012)?0:next
 }
 const target=clip((h+1.5)/Math.max(.49,s),12,750000)
 result[6]=clip(d+(target-d)*(moving?-Math.expm1(-dt*3.8):0),3.2,750000)
 result[7]=rate
 return result
}
export class Flight extends T.EventDispatcher{
 constructor(camera,canvas,ht,keys){
  super();this.camera=camera;this.eye=camera.position;this.target=new T.Vector3()
  this.keys=keys;this.canvas=canvas;this.ht=ht
  this.minDistance=3.2;this.maxDistance=750000
  this.hands=new Map();this.touch0=null;this.drag=null
  this.speedTick=clip(Number(opt('speed'))||0,-12,16)
  this.sensitivity=clip(Number(opt('sensitivity'))||1,.35,2.4)
  this.speed=0;this.velocity=new T.Vector3();this.step=new T.Vector3()
  this.active=true;this.busy=false;this.zoom=null
  this.panPlane=new T.Plane()
  this.ray=new T.Raycaster()
  this.lastPointer=null
  this.tap=true;this.useLock=opt('lock')!=='no'
  this.bind()
 }
 set enabled(value){this.active=value;if(!value)this.stop()}
 get enabled(){return this.active}
 get far(){return this.eye.distanceTo(this.target)}
 get bearing(){return Math.atan2(this.eye.x-this.target.x,this.eye.z-this.target.z)}
 get slope(){return Math.atan2(this.eye.y-this.target.y,Math.hypot(this.eye.x-this.target.x,this.eye.z-this.target.z))}
 getAzimuthalAngle(){return this.bearing}
 getPolarAngle(){return Math.PI/2-this.slope}
 get altitude(){return this.eye.y-this.ht(this.eye.x,-this.eye.z)}
 get multiplier(){return 2**(this.speedTick/3)}
 get holding(){return this.drag?.mode==='look'}
 get engaged(){return this.holding||this.velocity.lengthSq()>0||this.zoom!==null||this.drag?.moving||this.hands.size>1}
 update(){
  this.camera.lookAt(this.target);this.camera.updateMatrixWorld()
 }
 begin(){
  if(this.busy)return
  this.busy=true;this.dispatchEvent({type:'start'})
 }
 mark(){
  this.lastMotion=performance.now()
  this.dispatchEvent({type:'change'})
 }
 finish(){
  if(this.busy&&!this.engaged){
   this.busy=false;this.dispatchEvent({type:'end'})
  }
 }
 cancelLock(){
  if(document.pointerLockElement===this.canvas)document.exitPointerLock?.()
  document.body.classList.remove('cameraLook')
 }
 stop(){
  this.velocity.setScalar(0);this.zoom=null;this.drag=null;this.hands.clear()
  this.touch0=null;this.cancelLock();this.finish()
 }
 showSpeed(){
  const panel=dom('jet'),hint=dom('flightRead')
  if(!panel)return
  const factor=this.multiplier,boost=this.keys.has('ShiftLeft')||this.keys.has('ShiftRight')?3.8:this.keys.has('Space')?.2:1
  const speed=clip((6.1+clip(this.altitude,1,780000)*.341)*factor*boost,.36,285000)
  const v=speed<10?speed.toFixed(1):Math.round(speed)
  const text=(speed>1800?(speed/1000).toFixed(1)+' km/s':v+' m/s')
  if(hint.textContent!==text)hint.textContent=text
  dom('gear').textContent='×'+Number(factor.toFixed(2))
  panel.classList.add('shown')
  clearTimeout(this.clearRead)
  this.clearRead=setTimeout(()=>{if(!this.holding)panel.classList.remove('shown')},1250)
 }
 tune(tick){
  this.speedTick=clip(Math.round(tick),-12,16)
  save('speed',this.speedTick)
  this.showSpeed()
 }
 keepAbove(){
  this.eye.x=clip(this.eye.x,-105600,83100)
  this.eye.z=clip(this.eye.z,-88800,64800)
  const min=this.ht(this.eye.x,-this.eye.z)+1.82
  if(this.eye.y<min)this.velocity.y=Math.max(0,this.velocity.y)
  this.eye.y=clip(this.eye.y,min,752000)
 }
 // Rotate around the observer. Only the focus vector changes during free look.
 look(a,p,d=this.far){
  p=clip(p,-88.95*RAD,89.935*RAD)
  const c=Math.cos(p)
  this.target.set(-Math.sin(a)*c,-Math.sin(p),-Math.cos(a)*c).multiplyScalar(d).add(this.eye)
  this.update();this.mark()
 }
 orbit(a,p,d=this.far){
  p=clip(p,-87*RAD,89.935*RAD)
  const c=Math.cos(p)
  this.eye.set(Math.sin(a)*c,Math.sin(p),Math.cos(a)*c).multiplyScalar(clip(d,this.minDistance,this.maxDistance)).add(this.target)
  this.keepAbove();this.update();this.mark()
 }
 slide(delta){
  const prev=this.eye.clone();this.eye.add(delta);this.keepAbove()
  this.target.add(this.eye).sub(prev);this.update();this.mark()
 }
 cast(x,y){
  const b=this.canvas.getBoundingClientRect()
  this.ray.setFromCamera(new T.Vector2(2*(x-b.left)/b.width-1,1-2*(y-b.top)/b.height),this.camera)
  return this.ray.ray
 }
 aimAt(x,y){
  const r=this.cast(x,y)
  const focus=this.sample?.(x,y)
  const dist=focus?.distance
  if(dist>1&&dist<Math.max(this.far*3.55,1400))return focus.point.clone()
  const n=this.camera.getWorldDirection(new T.Vector3())
  const q=new T.Vector3(),f=this.far/Math.max(.22,n.dot(r.direction))
  if(r.direction.y<-.045){
   let t=f
   for(let i=0;i<4;i++){
    r.at(t,q);t=(this.ht(q.x,-q.z)-this.eye.y)/r.direction.y
   }
   if(t>0&&t<3*f)return r.at(t,q)
  }
  return r.at(f,q)
 }
 scroll(ev){
  if(!this.enabled)return
  ev.preventDefault()
  if(!ev.deltaY)return
  const n=ev.deltaY*(ev.deltaMode===1?18:ev.deltaMode===2?330:ev.ctrlKey?5:1)
  if(this.holding){
   this.gearScroll=(this.gearScroll||0)-clip(n,-270,270)/90
   if(Math.abs(this.gearScroll)>.48){
    const ticks=Math.round(this.gearScroll)
    this.gearScroll-=ticks;this.tune(this.speedTick+ticks)
   }
   return
  }
  this.begin();this.velocity.setScalar(0)
  const now=performance.now()
  const {clientX:x,clientY:y}=ev
  if(!this.zoom||Math.hypot(x-this.zoom.x,y-this.zoom.y)>18||now-this.zoom.at>170){
   const point=this.aimAt(x,y)
   this.zoom={point,x,y,amount:0}
  }
  this.zoom.at=now
  this.zoom.amount=clip(this.zoom.amount+clip(n*.00166,-.69,.69),-1.48,1.48)
  this.mark()
 }
 dolly(point,ratio){
  const prev=this.eye.clone(),p=this.slope,a=this.bearing,d=this.far
  const mag=prev.distanceTo(point)
  ratio=clip(ratio,Math.min(1,2.08/Math.max(.002,mag)),Math.max(1,this.maxDistance/d))
  this.eye.sub(point).multiplyScalar(ratio).add(point)
  this.keepAbove()
  const travelled=prev.distanceTo(this.eye)
  const depth=clip(d+travelled*Math.sign(ratio-1),this.minDistance,this.maxDistance)
  this.look(a,p,depth)
 }
 startDrag(e){
  if(!this.active||e.button>2)return
  const p=xy(e)
  this.zoom=null;this.tap=true
  if(mouse(e))this.lastPointer=p
  this.hands.set(e.pointerId,p)
  try{this.canvas.setPointerCapture(e.pointerId)}catch{}
  if(this.hands.size!==1){
   this.drag=null;this.tap=false;this.touch0=this.gesture()
   this.begin();return
  }
  const mode=e.altKey&&e.button===0?'orbit':e.button===2?'look':e.button===1?'screen':'pan'
  this.drag={id:e.pointerId,mode,x:p.x,y:p.y,old:p,dist:this.far,moving:false}
  if(mode!=='look')return
  this.begin();this.tap=false;this.gearScroll=0;this.showSpeed()
  document.body.classList.add('cameraLook')
  if(!this.useLock||!this.canvas.requestPointerLock||e.pointerType!=='mouse')return
  try{
   const req=this.canvas.requestPointerLock()
   req?.catch(()=>{})
  }catch{}
 }
 gesture(){
  const [a,b]=Array.from(this.hands.values())
  if(!a||!b)return null
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,span:Math.max(6,a.distanceTo(b)),ang:Math.atan2(b.y-a.y,b.x-a.x)}
 }
 nextDrag(e){
  if(mouse(e)&&!this.holding)this.lastPointer=xy(e)
  if(!this.active)return
  if(this.hands.has(e.pointerId))this.hands.set(e.pointerId,xy(e))
  if(this.hands.size>=2){
   const p=this.gesture(),q=this.touch0;this.touch0=p
   if(!q)return
   const r=Math.atan2(Math.sin(q.ang-p.ang),Math.cos(q.ang-p.ang))
   if(!this.touch0.focus)this.touch0.focus=q.focus||this.aimAt(q.x,q.y)
   this.dolly(this.touch0.focus,clip(q.span/p.span,.7,1.4))
   const tilt=(p.y-q.y)/innerHeight
   if(Math.abs(tilt)>.00001||Math.abs(r)>.00001){
    this.orbit(this.bearing+r,this.slope+tilt*2.45)
   }
   this.tap=false;return
  }
  const d=this.drag
  if(!d||d.id!==e.pointerId)return
  const locked=document.pointerLockElement===this.canvas
  let dx=locked?e.movementX:e.clientX-d.old.x,dy=locked?e.movementY:e.clientY-d.old.y
  if(!d.moving&&!this.holding&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<(mouse(e)?4:8))return
  if(dx===0&&dy===0)return
  this.begin();this.tap=false
  if(!d.moving){
   d.moving=true
   if(d.mode==='pan'||d.mode==='screen'){
    const anchor=this.aimAt(d.x,d.y)
    const normal=this.camera.getWorldDirection(new T.Vector3())
    if(d.mode==='pan'&&this.slope>.28&&this.cast(d.x,d.y).direction.y<-.177)normal.set(0,1,0)
    this.panPlane.setFromNormalAndCoplanarPoint(normal,anchor)
    d.anchor=anchor
   }
  }
  d.old=xy(e)
  const scale=this.sensitivity*clip(this.camera.fov/58,.55,1.78)*1.87/clip(innerHeight,570,1280)
  if(d.mode==='look'){
   this.look(this.bearing-dx*scale,this.slope+dy*scale)
  }else if(d.mode==='orbit'){
   this.orbit(this.bearing-dx*scale*1.6,this.slope+dy*scale*1.6)
  }else{
   const hit=this.cast(e.clientX,e.clientY).intersectPlane(this.panPlane,new T.Vector3())
   if(!hit)return
   const t=d.anchor.clone().sub(hit)
   if(t.length()<Math.max(8,d.dist*1.61))this.slide(t)
   else d.anchor=hit
  }
 }
 up(e){
  const current=this.drag
  this.hands.delete(e.pointerId)
  if(this.hands.size<2)this.touch0=null
  if(!current||e.pointerId===current.id){
   this.drag=null
   if(current?.mode==='look'){this.cancelLock();this.showSpeed()}
  }
  this.finish()
 }
 bind(){
  const cv=this.canvas
  cv.addEventListener('contextmenu',e=>e.preventDefault())
  cv.addEventListener('auxclick',e=>e.preventDefault())
  cv.addEventListener('pointerdown',e=>this.startDrag(e))
  cv.addEventListener('pointermove',e=>this.nextDrag(e))
  cv.addEventListener('pointerup',e=>this.up(e))
  cv.addEventListener('pointercancel',e=>this.up(e))
  cv.addEventListener('wheel',e=>this.scroll(e),{passive:false})
  window.addEventListener('mouseup',e=>{if(e.button===2&&this.holding)this.up({pointerId:this.drag.id})})
  window.addEventListener('blur',()=>this.stop())
  document.addEventListener('visibilitychange',()=>{if(document.hidden){this.keys.clear();this.stop()}})
  document.addEventListener('pointerlockchange',()=>{
   if(!this.active)return
   if(document.pointerLockElement===cv){
    if(!this.holding)this.cancelLock()
   }else if(this.holding)this.up({pointerId:this.drag.id})
  })
 }
 tick(dt){
  if(!this.enabled)return
  const key=k=>Number(this.keys.has(k))
  const moving=flightKeys.some(x=>this.keys.has(x))
  if(this.zoom&&!moving){
   const z=this.zoom
   const amount=z.amount*(1-Math.exp(-dt*24))
   this.dolly(z.point,Math.exp(amount))
   z.amount-=amount
   if(Math.abs(z.amount)<.00091)this.zoom=null
  }
  if(moving||this.velocity.lengthSq()){
   this.begin();this.zoom=null
   const a=this.bearing-(key('ArrowRight')-key('ArrowLeft'))*dt*1.21
   const p=this.slope+(key('ArrowDown')-key('ArrowUp'))*dt*.94
   const v=this.velocity
   const boost=key('ShiftLeft')||key('ShiftRight')?3.8:key('Space')?.2:1
   const args=[dt,a,p,this.altitude,this.far,v.x,v.y,v.z,key('KeyW')-key('KeyS'),key('KeyD')-key('KeyA'),key('KeyE')-key('KeyQ'),this.multiplier*boost]
   const steps=flightStep(...args)||integrate(...args)
   this.eye.add(this.step.fromArray(steps))
   this.velocity.fromArray(steps,3);this.speed=steps[7]
   this.keepAbove()
   this.look(a,p,steps[6])
   if(moving)this.showSpeed()
  }
  this.finish()
 }
}