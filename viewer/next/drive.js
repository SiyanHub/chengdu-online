import {Vector3} from 'three'
import {EYE} from './walknet.mjs'
import {vehicleDistance} from './solids.mjs'
import {DriveWorld} from './driveWorld.mjs'
import {driveStep} from './driveMotion.mjs'
import {DriverCar} from './driveModel.mjs'
import {ChaseCamera} from './driveCamera.mjs'
import {DrivePanel} from './drivePanel.mjs'
import {DriveSound} from './driveSound.mjs'

const {sin,cos,abs,max,min,hypot,atan2,exp}=Math
const clamp=(v,a,b)=>min(b,max(a,v))
const typing=()=>document.activeElement?.matches('input,textarea,[contenteditable=true]')||document.querySelector('dialog[open]')
const kind=car=>car.model===8?'SUV':'轿车'
const deliverySeed=.74231
export class Driving{
 constructor(host){
  this.host=host
  this.garage=host.streets.garage
  this.active=false;this.mode=0
  this.sound=new DriveSound(()=>{host.flash('当前设备无法启用车辆音效');this.reframe()})
  this.chase=new ChaseCamera(this)
  this.panel=new DrivePanel(this)
  this.bind()
 }
 bind(){
  const {canvas,keys}=this.host
  this.chase.bind(canvas)
  window.addEventListener('keydown',e=>{
   if(!this.active||e.ctrlKey||e.metaKey||e.altKey||typing())return
   if(['Space','ArrowUp','ArrowDown','ArrowRight','ArrowLeft'].includes(e.code))e.preventDefault()
   if(e.repeat)return
   if(e.code==='KeyC')this.cycle()
   if(e.code==='KeyL')this.lamp()
   if(e.code==='KeyJ')this.horn()
  })
  const stop=()=>{
   if(!this.active)return
   keys.clear();this.panel.reset();this.chase.drag=null
   this.car.speed=this.car.hold=0
   this.sound.stop(false)
   this.reframe()
  }
  window.addEventListener('blur',stop)
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
 }
 cycle(){
  if(!this.active)return
  this.mode=(this.mode+1)%4
  this.chase.start(this.car)
  this.reframe()
 }
 lamp(){
  if(!this.active)return
  this.on=!this.on
  this.reframe()
 }
 horn(){
  if(this.active&&!this.sound.horn())this.host.flash('在车速表旁开启声音后可按 J 鸣笛',1750)
 }
 reframe(){
  this.busy=.64
  this.host.wake()
 }
 get speed(){return abs(this.car?.speed||0)*3.6}
 probe(){
  const {foot}=this.host
  if(this.active)return {label:'下车',title:kind(this.car),distance:0,key:this.car.key}
  if(!foot.active||foot.pending||!this.garage.nearby.size)return null
  const {x,z}=foot.eye
  let score=Infinity,best=null
  const ux=sin(foot.yaw),uz=-cos(foot.yaw)
  for(const car of this.garage.nearby.values()){
   if(car.key===this.blockedKey&&performance.now()<this.blockedUntil)continue
   const dx=x-car.x,dz=z-car.z
   if(dx*dx+dz*dz>32||abs(foot.floor-car.y)>1.28)continue
   const distance=Math.sqrt(vehicleDistance(x,z,car))
   if(distance>2.88)continue
   const dot=-(dx*ux+dz*uz)/max(.01,hypot(dx,dz))
   const cost=distance+(1-dot)*.39
   if(cost>=score||dot<-.68&&distance>1.56)continue
   const f=clamp(dx*car.u+dz*car.v,-car.a,car.a),r=clamp(dz*car.u-dx*car.v,-car.b,car.b)
   const a=car.x+car.u*f-car.v*r,b=car.z+car.v*f+car.u*r
   // Don't open a door through the opposite side of a wall or railing.
   let visible=true
   for(let d=.225;d<distance-.235;d+=.206){
    const q=d/distance,h=foot.floor+(car.y-foot.floor)*q,px=x+(a-x)*q,pz=z+(b-z)*q
    if(!foot.cache?.clear(px,pz,h,.144)||foot.objects?.overlaps(px,pz,h+.42,h+1.71,.131)){
     visible=false;break
    }
   }
   if(!visible)continue
   best={label:'上车',title:kind(car),key:car.key,distance,point:new Vector3(a,car.y+.89,b)}
   score=cost
  }
  return best
 }
 call(){
  const {foot,flash,streets,aim,camera}=this.host
  if(this.active||!foot.active||foot.pending)return false
  if(!streets.key){flash('请先打开街道与设施图层');return false}
  const existing=this.probe()
  let car=existing&&this.garage.nearby.get(existing.key)
  if(!car){
   const world=new DriveWorld(this.host)
   car=world.delivery(foot,deliverySeed)
   if(!car){flash('这里没有足够的停车空间，请到路边再试');return false}
   if(this.blockedKey===car.key)this.blockedKey=null
   this.garage.park(car)
   streets.refreshCars(aim,camera)
   foot.build(foot.eye.x,foot.eye.z)
  }
  const dx=car.x-foot.eye.x,dz=car.z-foot.eye.z
  foot.yaw=atan2(dx,-dz);foot.up=atan2(car.y+.89-foot.eye.y,hypot(dx,dz))
  foot.face()
  if(!this.probe())flash('车已停在附近，走近即可上车')
  return true
 }
 use(action){
  if(this.active){
   if(this.speed>1.25){
    this.exiting=true;this.reframe()
    this.host.flash('正在刹车，停稳后下车')
    return true
   }
   return this.park(false)
  }
  const here=this.probe()
  if(!here||action&&action.key!==here.key)return false
  const {foot,streets,camera,aim,keys,flash}=this.host
  const moved=this.garage.moved.has(here.key)
  const car=this.garage.take(here.key)
  if(!car)return false
  streets.refreshCars(aim,camera)
  const world=new DriveWorld(this.host)
  world.refresh(car.x,car.z,car.y,true)
  const original={...car}
  if(!world.settle(car,true)||!world.door(car)){
   if(moved)this.garage.park(original)
   else this.garage.taken=null
   this.blockedKey=here.key;this.blockedUntil=performance.now()+15000
   streets.refreshCars(aim,camera)
   flash('这辆车周围空间不足，请换一辆车')
   return false
  }
  this.startPoint={x:foot.eye.x,y:foot.floor,z:foot.eye.z}
  this.lastDoor=world.door(car)
  this.fov=camera.fov
  foot.release();keys.clear();foot.dismiss?.()
  this.car=Object.assign(car,{speed:0,rack:0,hold:0,spin:0})
  this.world=world
  this.model=new DriverCar(this.host.scene,car)
  this.active=true;this.exiting=false;this.hand=false
  this.nextRoad=this.trip=this.lean=this.load=this.lock=0
  this.road='';this.mode=0
  this.hour=document.body.dataset.hour
  this.on=this.hour!=='day'
  this.chase.start(car)
  this.panel.root.hidden=false
  document.body.classList.add('driving')
  this.sound.enter()
  this.reframe()
  this.tick(0)
  this.host.emit('enterCar',{x:car.x,n:-car.z})
  return true
 }
 step(dt,pedal,turn,hand){
  const car=this.car
  const [speed,rack,hold,dist,yaw,slip,lateral,brake]=driveStep(this.host.engine(),dt,car,pedal,turn,hand)
  const last=car.speed
  car.rack=rack;car.hold=hold
  this.braking=!!brake
  if(abs(dist)>1e-9){
   const t=car.t+yaw,d=car.t+yaw*.5+slip
   const next={...car,t,u:cos(t),v:sin(t),x:car.x+dist*cos(d),z:car.z+dist*sin(d)}
   this.world.refresh(next.x,next.z,car.y)
   if(!this.world.settle(next)){
    // Commit only complete, supported poses. Latch a held pedal after impact
    // so it cannot keep nudging a stopped car into a rail each frame.
    this.lock=Math.sign(dist)
    car.speed=0;car.hold=0
    this.braking=true;this.load=last>0?-7:4
    if(abs(last)>3.3)this.host.flash(last>0?'前方受阻，按 S 倒车':'后方受阻，按 W 前进',1550)
    return 0
   }
   Object.assign(car,next)
   car.spin=(car.spin+dist/(.323*car.lengthScale))%(Math.PI*2)
  }
  car.speed=speed
  this.lean+=(lateral-this.lean)*(1-exp(-8*dt))
  this.load+=(clamp((speed-last)/max(dt,.001),-10,8)-this.load)*(1-exp(-9*dt))
  return abs(dist)
 }
 tick(dt){
  if(!this.active)return false
  const {car,panel,host}=this
  const {foot,keys}=host,disabled=typing()
  const input=(k,alt)=>!disabled&&(keys.has(k)||keys.has(alt)||panel.pressed(k))?1:0
  const pedal=input('KeyW','ArrowUp')-input('KeyS','ArrowDown')
  const turn=input('KeyD','ArrowRight')-input('KeyA','ArrowLeft')
  const hand=!!(this.exiting||disabled||input('Space'))
  const hour=document.body.dataset.hour
  if(hour!==this.hour){this.hour=hour;this.on=hour!=='day';this.reframe()}
  if(this.lock!==pedal)this.lock=0
  const throttle=this.lock?0:pedal
  if(!throttle&&!turn&&!car.speed&&!this.exiting&&hand===this.hand&&this.busy<=0){
   if(this.mode===3)this.model.cabin?.update(this)
   return true
  }
  this.hand=hand
  if(throttle||turn||car.speed)this.busy=1.1
  else this.busy-=dt
  // Bound both integration time and sweep distance on a slow rendering frame.
  const frame=clamp(dt,0,.11),n=max(1,Math.ceil(frame*max(90,(abs(car.speed)+.75)/.167)))
  let metres=0
  for(let i=0;i<n;i++)metres+=this.step(frame/n,this.lock?0:throttle,turn,hand)
  if(metres>0){
   this.trip+=metres
   host.emit('drive',{metres,x:car.x,n:-car.z,speed:this.speed})
   if(!this.active||car!==this.car)return true
  }
  if(this.trip>=this.nextRoad){
   this.nextRoad=this.trip+3
   this.road=foot.wayfinding.near(car.x,-car.z,this.road)?.name||''
   const door=this.world.door(car)
   if(door)this.lastDoor=door
  }
  this.model.update(car,this.on,this.braking||!!this.lock,this.lean,this.load)
  this.sound.update(car,throttle,this.braking||!!this.lock)
  this.chase.update(frame)
  panel.update(this)
  if(this.exiting&&this.speed<.18)this.park(false)
  return true
 }
 exit(){return this.park(true)}
 park(force){
  if(!this.active)return false
  const {car,host,world}=this,{foot,streets,camera,keys,aim}=host
  world.refresh(car.x,car.z,car.y,true)
  let at=world.door(car)
  if(!at&&!force){
   this.exiting=false
   host.flash('两侧车门受阻，请换个位置停车')
   return false
  }
  this.active=this.exiting=false
  this.sound.stop()
  this.garage.park(car)
  this.model.dispose();this.model=null
  this.chase.drag=null
  keys.clear();this.panel.reset()
  this.panel.root.hidden=true;document.body.classList.remove('driving')
  streets.refreshCars(aim,camera)
  if(!at){
   // Esc or a map jump cannot leave an orphaned car. Only fall back to the
   // pedestrian locator after registering its parked collision volume.
   const exact=foot.exact,desired=foot.desired
   foot.exact=false;foot.desired=undefined
   at=foot.locate(car.x,car.z)||this.lastDoor||this.startPoint
   foot.exact=exact;foot.desired=desired
  }
  foot.release()
  foot.eye.set(at.x,at.y+EYE,at.z);foot.floor=at.y
  foot.yaw=car.t+Math.PI*.5;foot.up=.025
  camera.fov=this.fov;camera.userData.eye=true;camera.updateProjectionMatrix()
  foot.build(at.x,at.z);foot.nameAt(true);foot.face()
  this.world=null;this.car=null
  host.emit('leaveCar',{x:at.x,n:-at.z})
  return true
 }
}
