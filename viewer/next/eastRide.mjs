// The active station experience owns both walking bounds and passenger view.
// Assets are created only after the visitor enters the waiting area.
import {Vector3} from 'three'
import {EYE} from './walknet.mjs'
import {EastTrain} from './eastRideModel.mjs'
import {EastTrack,world,angle,gatePose,marker,doorZ,seatZ} from './eastRideTrack.mjs'
export {gatePose}
const pi=Math.PI,d=pi/180
const {abs,sin,cos,atan2,hypot,min,max}=Math
const clamp=(a,l,h)=>max(l,min(a,h))
const smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)}
const turn=(a,b,f)=>a+atan2(sin(b-a),cos(b-a))*f
const button=(label,title,distance=0,point)=>({label,title,distance,point})

// The signs and controls are spatial, not a ticketing service. The regular
// F prompt continues to work on desktop and as a touch button.
class Panel{
 constructor(ride){
  this.root=document.createElement('section')
  this.root.id='eastPassenger'
  this.root.setAttribute('aria-label','东站乘车体验')
  this.root.innerHTML=`
   <div class="eastCard">
    <div class="eastLine"><span class="eastPill">模拟乘车</span><b>成都东</b>
      <span class="eastRoute">15 道</span><span class="eastData">
       <i class="eastDir" aria-hidden="true" hidden></i><strong class="eastSpeed"></strong></span></div>
    <div class="eastTask"></div>
    <div class="eastBar" role="presentation"><span></span></div>
    <div class="eastActions">
     <button type="button" data-east="exit">返回候车厅</button>
     <button type="button" data-east="rate">1× 速度</button>
     <span class="eastLook">拖动环视</span>
    </div>
   </div>
   <div class="eastFlash"></div>`
  const el=s=>this.root.querySelector(s)
  this.task=el('.eastTask');this.speed=el('.eastSpeed');this.route=el('.eastRoute')
  this.dir=el('.eastDir')
  this.line=el('.eastBar span');this.fade=el('.eastFlash')
  this.rate=el('[data-east="rate"]')
  this.rate.onclick=()=>{
   ride.rate=ride.rate===1?2:1
   this.rate.textContent=ride.rate+'× 速度'
   this.rate.blur()
  }
  el('[data-east="exit"]').onclick=()=>ride.exit()
  document.body.append(this.root)
  document.body.classList.add('eastJourney')
 }
 paint(step,goal,speed,progress,fade=0){
  if(this.root.dataset.stage!==step){
   this.root.dataset.stage=step
   document.body.classList.toggle('eastOnPlatform',step==='platform')
   this.rate.hidden=step!=='ride'&&step!=='inbound'
   this.route.textContent=step==='ride'?'03 车':'15 道'
  }
  if(this.task.textContent!==goal)this.task.textContent=goal
  if(this.speed.textContent!==speed)this.speed.textContent=speed
  this.fade.style.opacity=String(fade)
  this.line.style.transform='scaleX('+clamp(progress,0,1)+')'
 }
 destroy(){
  this.root.remove()
  document.body.classList.remove('eastJourney','eastOnPlatform')
 }
}

// Both the city and the independent station chapter share the same
// passenger controls. Each supplies its own local frame and track source.
export class StationRide {
 constructor(host,place,readTrack){
  this.host=host
  this.place=place
  this.readTrack=readTrack
  this.gate=place(26.93,-48.14,18.19)
  this.active=false
  this.stage='idle'
  this.aim=new Vector3()
 }
 get capture(){return this.active}
 get moving(){return this.active&&this.stage!=='ready'}
 get distance(){return hypot(this.x-marker[0],this.y-marker[1])}
 probe(){
  const {foot,places}=this.host
  const gate=this.gate
  if(!foot.active||foot.pending)return null
  if(!this.active){
   if(abs(foot.eye.x-gate.x)>7||abs(foot.eye.z-gate.z)>7||abs(foot.floor-17.1)>.74||!places.groups.get('east')?.visible)return null
   const dist=hypot(foot.eye.x-gate.x,foot.eye.z-gate.z)
   return dist<=6.7?button('检票','B15 · 去站台',dist,gate):null
  }
  if(this.stage==='platform'&&this.distance<=1.83)return button('候车','15 道 · 黄线内',this.distance)
  if(this.stage==='ready')return button('上车','03 车 · 靠窗座位')
  if(this.stage==='ride')return button('换视角',this.aisle?'回到座位':'看看车厢')
  return null
 }
 use(){
  if(!this.probe())return false
  if(!this.active)return this.enter()
  if(this.stage==='platform'){
   this.startX=this.x;this.startY=this.y
   this.startYaw=this.yaw;this.startUp=this.up
   this.train.guide.visible=false
   this.change('inbound')
  }else if(this.stage==='ready'){
   this.startYaw=this.yaw;this.startUp=this.up
   this.change('board')
   this.signal('board')
  }else if(this.stage==='ride')this.swap()
  return true
 }
 signal(phase){
  const {eye}=this.host.foot
  this.host.emit('rail',{phase,x:eye.x,n:-eye.z})
 }
 change(stage){
  this.time=0
  this.manual=false
  this.stage=stage
  this.host.foot.release()
  this.host.keys.clear()
  this.drag=null
  this.host.wake()
 }
 enter(){
  const {foot,scene,camera,engine,flash}=this.host
  const api=this.api=engine()
  if(!api?.cd_east_platform||!api?.cd_east_train){
   flash('载入乘车模块后可检票，请刷新页面再试')
   return false
  }
  const track=this.readTrack(this.host)
  if(!track){
   flash('请打开街道和地标图层，等站场载入后再检票')
   return false
  }
  this.home={eye:foot.eye.clone(),floor:foot.floor,yaw:foot.yaw,up:foot.up,fov:camera.fov}
  this.train=new EastTrain(scene,track)
  this.track=track
  this.panel=new Panel(this)
  this.active=true;this.rate=1
  this.x=29.8;this.y=-167
  this.yaw=angle+atan2(marker[0]-this.x,marker[1]-this.y)
  this.up=-.109;this.aisle=false
  this.change('platform')
  this.bind()
  this.lens(69)
  this.tick(0)
  return true
 }
 lens(fov){
  const c=this.host.camera
  c.fov=clamp(fov+(c.aspect<1?7:0),39,86)
  c.updateProjectionMatrix()
 }
 bind(){
  const {canvas,camera,wake}=this.host
  this.controls=new AbortController()
  const signal=this.controls.signal
  const listen=(target,type,fn)=>target.addEventListener(type,fn,{signal,passive:false})
  listen(canvas,'pointerdown',e=>{
   if(this.drag||this.stage==='board'||e.button===1)return
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,look:e.button===2&&e.pointerType!=='touch'}
   try{canvas.setPointerCapture(e.pointerId)}catch{}
  })
  listen(canvas,'pointermove',e=>{
   const p=this.drag
   if(!p||e.pointerId!==p.id)return
   const u=e.clientX-p.x,v=e.clientY-p.y
   p.x=e.clientX;p.y=e.clientY
   if(u||v){
    const scale=(e.pointerType==='touch'?1.76:1.19)*camera.fov*d/innerHeight
    this.manual=true
    this.yaw+=u*scale*(p.look?1:-1)
    this.up=clamp(this.up+v*scale*(p.look?-1:1),-1.19,1.22)
    wake()
   }
  })
  for(const k of ['pointerup','pointercancel','lostpointercapture'])listen(canvas,k,e=>{
   if(e.pointerId===this.drag?.id)this.drag=null
  })
  listen(window,'blur',()=>{this.drag=null;this.host.keys.clear()})
  listen(canvas,'wheel',e=>{
   e.preventDefault()
   camera.fov=clamp(camera.fov+clamp(e.deltaY*.039,-5,5),41,86)
   camera.updateProjectionMatrix();wake()
  })
  listen(window,'keydown',e=>{
   if(this.stage!=='ride'||e.code!=='KeyC'||e.repeat||e.altKey||e.ctrlKey||e.metaKey||document.querySelector('dialog[open]'))return
   e.preventDefault()
   this.swap()
  })
 }
 swap(){
  this.aisle=!this.aisle
  this.yaw=angle+(this.aisle?pi:-pi/2+.054)
  this.up=this.aisle?-.078:.013
  this.manual=false
  this.drag=null
  this.lens(this.aisle?78:73)
  this.host.wake()
 }
 show(eye){
  const {foot}=this.host
  if(this.stage==='ready'&&foot.eye.equals(eye)&&foot.yaw===this.yaw&&foot.up===this.up)return
  foot.eye.copy(eye)
  foot.floor=eye.y-EYE
  foot.yaw=this.yaw;foot.up=this.up
  foot.face()
 }
 walk(dt){
  const {keys,foot}=this.host
  const x=+keys.has('KeyD')-keys.has('KeyA')+foot.axes[0]
  const y=+keys.has('KeyW')-keys.has('KeyS')+foot.axes[1]
  if(hypot(x,y)<.08)return
  const speed=keys.has('ShiftLeft')||keys.has('ShiftRight')||foot.jog?4.61:2.54
  const a=this.yaw-angle,u=sin(a),v=cos(a),s=dt*speed/max(1,hypot(x,y))
  const ptr=this.api.cd_east_platform(this.x,this.y,(v*x+u*y)*s,(v*y-u*x)*s)
  const next=new Float64Array(this.api.memory.buffer,ptr,2)
  this.x=next[0];this.y=next[1]
 }
 schedule(phase){
  const ptr=this.api.cd_east_train(phase,this.time)
  const [nose,v,door,bridge,progress,done]=new Float64Array(this.api.memory.buffer,ptr,6)
  this.speed=v*3.6
  this.train.set(nose,door,bridge)
  return {progress,done,door}
 }
 tick(delta){
  if(!this.active)return false
  if(document.hidden)return true
  if(!this.host.places.groups.get('east')?.visible){this.exit();return false}
  const {keys,camera}=this.host
  const {stage,track,train,panel}=this
  const dt=clamp(delta,0,.1)
  const ratio=stage==='inbound'||stage==='ride'?this.rate:1
  this.time+=dt*ratio
  const t=this.time
  const u=+keys.has('ArrowRight')-keys.has('ArrowLeft'),v=+keys.has('ArrowUp')-keys.has('ArrowDown')
  if((u||v)&&stage!=='board'){
   this.manual=true
   this.yaw+=u*dt*1.34;this.up=clamp(this.up+v*dt*1.062,-1.19,1.22)
  }
  const target=this.aim
  if(stage==='platform'){
   this.walk(dt)
   this.place(this.x,this.y,track.top(this.y)+EYE,target)
   train.arrow(t,this.yaw,this.distance)
   const far=this.distance>1.83
   panel.dir.hidden=!far
   if(far){
    const heading=angle+atan2(marker[0]-this.x,marker[1]-this.y)
    panel.dir.style.transform='rotate('+(heading-this.yaw)+'rad)'
   }
   panel.paint(stage,far?'沿黄线内侧走到候车箭头':'在箭头处等候列车',
    far?Math.ceil(this.distance)+' m':'已到达',1-this.distance/14,1-smooth(t/.45))
  }else if(stage==='inbound'||stage==='ready'){
   const {progress,done,door}=stage==='ready'?{progress:1,done:true,door:1}:this.schedule(1)
   if(stage==='inbound'){
    const ease=smooth(t/.74)
    this.x=this.startX+(marker[0]-this.startX)*ease
    this.y=this.startY+(marker[1]-this.startY)*ease
    if(!this.manual){
     const ahead=angle+pi*.5+(1-smooth((t-1.62)/11.6))*1.24
     this.yaw=turn(this.startYaw,ahead,ease)
     this.up=this.startUp+(.006-this.startUp)*ease
    }
   }
   this.place(this.x,this.y,track.top(this.y)+EYE,target)
   panel.paint(stage,done?'车门已开，欢迎上车':door>0?'正在开门':this.speed<.02?'正在铺设渡板':'列车进站，请在黄线内等候',
    Math.round(this.speed)+' km/h',progress)
   if(done&&stage==='inbound')this.change('ready')
  }else if(stage==='board'){
   const f=smooth((t-.28)/1.54)
   const inside=train.cabin.localToWorld(target.set(-.156,2.754,doorZ))
   target.lerpVectors(this.place(this.x,this.y,track.top(this.y)+EYE),inside,f)
   this.yaw=turn(this.startYaw,angle+pi/2,smooth(t/.36))+smooth((t-1.46)/.61)*pi/2
   this.up=this.startUp*(1-smooth(t/.36))
   panel.paint(stage,'正在前往靠窗座位','03 车',t/2.36,smooth((t-1.94)/.41))
   if(t>=2.36){
    this.change('ride')
    this.yaw=angle-pi/2+.054;this.up=.013
    this.lens(73)
   }
  }else if(stage==='ride'){
   const {progress,done,door}=this.schedule(2)
   if(this.aisle)target.set(-.201,2.713,-5.55)
   else target.set(-1.002,2.399,seatZ)
   train.cabin.localToWorld(target)
   const vibration=.0038*min(1,this.speed/41)
   target.y+=vibration*(sin(train.nose*.71)+.38*sin(train.nose*1.39))
   const tip=door>.01?'车门关闭中':this.speed<.1?'即将发车':this.aisle?'03 车 · 车厢视角':'03 车 · 靠窗视角'
   panel.paint(stage,tip,Math.round(this.speed)+' km/h',progress,
    max(1-smooth(t/.49),smooth((progress-.973)/.027)))
   if(done){this.exit(true);return true}
  }
  camera.userData.eye=true
  this.show(target)
  return true
 }
 exit(arrived=false){
  if(!this.active)return false
  this.active=false
  this.controls.abort()
  this.drag=null
  this.panel.destroy()
  this.train.dispose()
  const {foot,camera,keys,wake}=this.host
  const home=this.home
  foot.release();keys.clear()
  foot.eye.copy(home.eye);foot.floor=home.floor
  foot.yaw=home.yaw;foot.up=home.up
  camera.fov=home.fov;camera.userData.eye=true
  camera.updateProjectionMatrix()
  foot.build(foot.eye.x,foot.eye.z)
  foot.nameAt(true);foot.face()
  this.stage='idle'
  this.train=this.track=this.panel=this.home=this.controls=null
  this.signal(arrived?'arrive':'exit')
  wake()
  return true
 }
}

export class EastRide extends StationRide {
 constructor(host){super(host,world,EastTrack.read)}
}
