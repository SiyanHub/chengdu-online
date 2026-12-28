import * as T from 'three'
import {advance,clamp,corridor,ease,frontDoor,poseAt,service,stops,wrap} from './busTrack.mjs'
import {alignGround,alignStreet} from './busClearance.mjs'
import {BusSurface} from './busSurface.mjs'
import {BusBoards} from './busBoards.mjs'
import {BusModel} from './busVehicle.mjs'
import {BusPanel} from './busPanel.mjs'
import {DriveWorld} from './driveWorld.mjs'
import {EYE} from './walknet.mjs'
const {sin,cos,PI,abs,min,max,hypot,atan2}=Math
const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const button=(label,title,distance=0,point)=>({label,title,distance,point})
const names=['靠窗','车厢','跟车']
const waitTime=11

export const busJourney={
 id:'bus',mark:'乘',title:'锦里 · 乘 1 路',place:'武侯祠（锦里）',
 icon:'bus',hour:'gold',pose:[-1448.57,-1405.31,257,-5,.1,69],range:12,
 hint:'在候车亭等 1 路',desc:'坐一站，收下这张游戏车票',
 brief:'从武侯祠出发，过南门桥到盐市口',ticket:'收下 1 路车票',saved:'公交车票已收入游记'
}
export class BusRide{
 constructor(host){
  this.host=host
  this.active=false;this.stage='idle'
  this.journey=busJourney
  this.boards=new BusBoards(host)
  this.surface=new BusSurface(host.streets)
  this.route=stops
  host.streets.bus=host.tiles.bus=this
  for(const [key,group]of host.streets.loaded)this.align(key,group)
  for(const [key,t]of host.tiles.tiles)if(t.land)this.alignGround(key,t.land)
 }
 align(key,group){return alignStreet(key,group)}
 alignGround(key,group){return alignGround(key,group)}
 reserved(x,y,z,kind){
  if(!this.active||!this.lane(x,z,kind===1?4.1:7.32,this.route[this.start].s-36))return false
  // A lower and an upper carriageway overlap near Nanmen Bridge. Keep
  // the other level populated, even within the horizontal swept lane.
  const ground=this.surface.floor(x,z)
  return !Number.isFinite(ground)||abs(ground-y)<2.6
 }
 get capture(){return this.active}
 get moving(){return this.active}

 get terminal(){return this.index===stops.length-1}
 get seated(){return this.stage==='ride'||this.stage==='dwell'||this.stage==='opening'||this.stage==='closing'}
 get ticket(){return this.index===this.start+1&&this.stage==='dwell'}
 get hint(){
  if(this.stage==='approach')return '1 路正在进站'
  if(this.stage==='ready')return this.stop.name
  if(this.stage==='boarding')return '上车中'
  if(this.stage==='leaving')return '下车中'
  if(this.stage==='ride'||this.stage==='closing')return '下站 · '+this.next.name
  return (this.terminal?'终点 · ':'到站 · ')+this.stop.name
 }
 get detail(){
  if(this.stage==='approach')return this.stop.name
  if(this.stage==='ready')return this.open<1?'车门开启中':'车已停稳，可上车'
  if(this.stage==='boarding')return '前门上车 · 靠窗入座'
  if(this.stage==='leaving')return '留意站台边缘'
  if(this.stage==='closing')return '车门关闭中，请坐稳'
  if(this.stage==='opening')return '车门开启中'
  if(this.stage==='dwell')return this.terminal?'本段体验到此结束':this.want?'已预约，在本站下车':Math.ceil(max(0,waitTime-this.time))+' 秒后继续前行'
  return this.want?'已预约下站下车':names[this.view]+' · 拖动环顾'
 }
 get badge(){
  if(this.stage==='ride')return Math.ceil(this.next.s-this.s)+' m'
  if(this.stage==='approach')return Math.ceil(this.stop.s-this.s)+' m'
  return (this.index+1)+' / '+stops.length+' 站'
 }
 get progress(){
  if(this.stage==='approach')return clamp(1-(this.stop.s-this.s)/27,0,1)
  if(this.stage==='dwell'||this.stage==='opening')return 1
  return this.stage==='ride'?clamp((this.s-this.stop.s)/(this.next.s-this.stop.s),0,1):0
 }
 get stop(){return stops[this.index]}
 get next(){return stops[this.index+1]}
 probe(trip){
  if(!this.active){
   if(trip&&trip.id!=='bus')return null
   const p=this.boards.stop,{foot}=this.host
   if(!p||!foot.active||foot.pending||abs(foot.floor-this.boards.height)>1.35)return null
   const x=foot.eye.x-p.x,z=foot.eye.z-p.z
   const along=x*p.u+z*p.v,side=z*p.u-x*p.v,distance=hypot(x,z)
   if(distance>6.85||side>1.38||side< -p.gap-1)return null
   // Leave the centre of the bench available for the original sit action.
   if(!trip&&abs(along)<2.32&&side>-.93)return null
   const target=v(p.x-2.08*p.u+.86*p.v,this.boards.height+2.46,p.z-2.08*p.v-.86*p.u)
   return p.index===stops.length-1?button('回到起点','武侯祠（锦里）',distance,target):button('候车','1 路 · 往盐市口',distance,target)
  }
  if(this.stage==='ready'&&this.open>=1)return button('上车','1 路 · 靠窗')
  if(this.stage==='ride')return button(this.want?'取消预约':'下站下车',this.next.name)
  if(this.stage==='dwell')return button('下车',this.stop.name)
  return null
 }
 use(){
  if(!this.active){
   const p=this.boards.stop
   if(!p)return false
   if(p.index===stops.length-1){
    this.host.jump(...busJourney.pose.slice(0,3))
    return true
   }
   return this.call(p)
  }
  if(this.stage==='ready'&&this.open===1){
   this.change('boarding')
   this.signal('board')
  }else if(this.stage==='ride'){
   this.want=!this.want
  }else if(this.stage==='dwell')this.leave()
  else return false
  return true
 }
 call(stop){
  const {foot,streets,scene,camera,keys,aim,flash}=this.host
  this.lane??=corridor()
  for(const car of streets.garage.moved.values()){
   if(this.lane(car.x,car.z,3.66,stop.s-34)&&abs(this.surface.floor(car.x,car.z)-car.y)<2.6){
    flash('车辆停在公交行驶路线上，移车后再试',3000)
    return false
   }
  }
  const p=poseAt(stop.s-27)
  if(!this.surface.fit(p,true)){
   flash('站台路面尚未加载，请稍候再试',2200)
   return false
  }
  this.home={eye:foot.eye.clone(),floor:foot.floor,yaw:foot.yaw,up:foot.up,fov:camera.fov}
  this.index=this.start=stop.index
  this.profile=service(p.s,stop.s)
  this.spin=0;this.s=p.s;this.speed=min(7.9,this.profile.target(p.s));this.open=0;this.rate=1
  this.want=false;this.pan=0;this.tilt=0;this.zoom=0;this.view=0
  this.inbound=0;this.cleared=false;this.stall=0;this.current=p
  keys.clear();foot.release()
  this.coach=new BusModel(scene)
  this.active=true
  this.change('approach')
  this.panel=new BusPanel(this)
  streets.refreshCars(aim,camera)
  this.updateModel(p,false)
  this.signal('call')
  this.host.wake()
  return true
 }
 signal(phase){
  const {stop}=this
  this.host.emit('bus',{phase,index:this.index,first:this.index===this.start+1,from:stops[this.start].name,stop:stop.name,x:stop.x,n:-stop.z})
 }
 change(stage){
  this.stage=stage;this.time=0
  this.host.wake()
 }
 changeView(){
  if(!this.seated)return
  this.view=(this.view+1)%3
  this.pan=this.tilt=this.zoom=0
  this.world=null
  this.host.wake()
 }
 resume(){
  if(this.stage!=='dwell'||this.terminal)return
  this.want=false
  this.change('closing')
 }
 leave(){
  if(!this.prepareExit()){this.exit();return}
  this.view=0;this.pan=this.tilt=this.zoom=0
  this.change('leaving')
 }
 updateModel(p,braking){
  this.current=p
  this.coach.update(p,this.open,braking,this.spin,this.view!==2&&this.seated,clamp(p.curvature*this.speed*this.speed,-2.2,2.2))
  this.coach.display(this.stage==='ride'||this.stage==='closing'?this.next.name:this.stop.name,
   this.stage==='ride'||this.stage==='closing'?'下一站':this.terminal?'终点站':'本站')
 }
 travel(dt){
  const result=advance(this.profile,this.s,this.speed,dt)
  const p=poseAt(result.s)
  if(!this.surface.fit(p,true)){
   this.stall+=dt
   if(this.stall>6){
    this.exit()
    this.host.flash('下一段路面尚未就绪，已返回上次停靠站',3000)
   }
   return false
  }
  this.stall=0
  this.spin+=result.s-this.s
  this.s=result.s;this.speed=result.speed
  // Damp the cab independently from the four contact points at deck seams.
  const blend=1-Math.exp(-dt*14)
  p.pitch=this.current.pitch+(p.pitch-this.current.pitch)*blend
  p.roll=this.current.roll+(p.roll-this.current.roll)*blend
  p.y=this.current.y+(p.y-this.current.y)*(1-Math.exp(-dt*38))
  this.surface.trim(p)
  this.updateModel(p,result.a<-.22||this.speed<.2)
  if(!result.arrived)return true
  this.surface.fit(p,true)
  if(this.stage==='approach')this.change('ready')
  else{this.index++;this.change('opening')}
  return true
 }
 tick(delta){
  const {host}=this,{foot,keys}=host
  if(!this.active){
   if(foot.active&&!foot.pending)this.boards.update()
   return
  }
  if(document.hidden)return
  if(document.getElementById('streets')?.checked===false){this.exit();return}
  const dt=clamp(delta,0,.1)
  this.time+=dt
  if(this.seated){
   this.pan=clamp(this.pan+dt*1.45*(+keys.has('ArrowRight')-keys.has('ArrowLeft')),-2.32,2.32)
   this.tilt=clamp(this.tilt+dt*(+keys.has('ArrowUp')-keys.has('ArrowDown')),-.87,.87)
  }
  if(this.stage==='approach'||this.stage==='ride'){
   if(!this.travel(dt*(this.stage==='ride'?this.rate:1)))return
  }else{
   switch(this.stage){
    case 'ready':this.open=ease(this.time/.93);break
    case 'boarding':
     if(this.time>2.49)this.change('closing')
     break
    case 'closing':
     this.open=1-ease(this.time/1.17)
     if(this.time>=1.45){
      this.profile=service(this.stop.s,this.next.s)
      this.change('ride')
     }
     break
    case 'opening':
     this.open=ease(this.time/.96)
     if(this.time>=1.04){
      this.change('dwell')
      this.signal('arrive')
     }
     break
    case 'dwell':
     if(this.want&&this.time>1.15||this.terminal&&this.time>6)this.leave()
     else if(!this.terminal&&this.time>=waitTime)this.resume()
     break
    case 'leaving':
     if(this.time>=1.87){this.exit();return}
   }
   this.updateModel(this.current,true)
  }
  this.camera(dt)
  this.panel.update()
  this.boards.update()
  host.wake()
 }
 camera(dt){
  const {host,current:p,home}=this,{foot,camera,aim}=host
  const yaw=p.t+PI*.5,root=this.coach.root
  let eye=v(),angle=yaw,pitch=-.03,fov=71
  const local=(x,y,z)=>v(x,y,z).applyMatrix4(root.matrixWorld)
  const face=target=>{
   const a=target.clone().sub(eye)
   angle=atan2(a.x,-a.z);pitch=atan2(a.y,hypot(a.x,a.z))
  }
  const seat=local(1.921,1.831,.965),forward=yaw+.86
  if(this.stage==='approach'||this.stage==='ready'){
   eye.copy(home.eye)
   face(local(frontDoor-.59,1.633,1.186))
   const t=ease((this.time+(this.stage==='ready'?2:0))/.67)
   angle=home.yaw+t*wrap(angle-home.yaw)
   pitch=home.up+(pitch-home.up)*t
   this.baseYaw=angle
  }else if(this.stage==='boarding'||this.stage==='leaving'){
   const entry=this.stage==='boarding'
   const t=clamp(entry?this.time/2.42:1-this.time/1.82,0,1)
   const start=entry?home.eye:this.landing.eye
   const step=local(frontDoor,1.738,1.666),aisle=local(frontDoor,1.943,.569)
   if(t<.36)eye.copy(start).lerp(step,ease(t/.36))
   else if(t<.66)eye.copy(step).lerp(aisle,ease((t-.36)/.3))
   else eye.copy(aisle).lerp(seat,ease((t-.66)/.34))
   const from=entry?this.baseYaw:this.landing.yaw
   const inside=yaw-PI*.5
   angle=from+wrap(inside-from)*ease(t/.43)+wrap(forward-inside)*ease((t-.59)/.41)
   pitch=-.037-.211*sin(t*PI)
  }else if(this.view===2){
   this.world??=new DriveWorld(host)
   this.world.refresh(p.x,p.z,p.y)
   const distance=9.94-this.zoom*.092
   const a=p.t+PI+this.pan-.291
   eye.set(p.x,p.y+2.353,p.z)
   const slope=clamp(.192+this.tilt,-.08,.66)
   const test=v()
   for(let d=.4;d<=distance;d+=.4){
    test.set(p.x+d*cos(a),p.y+2.353+slope*d,p.z+d*sin(a))
    if(!this.world.viewClear(test.x,test.y,test.z,false))break
    eye.copy(test)
   }
   if(eye.distanceToSquared(root.position)<38){
    // A short boom would reveal the bus shell from inside. Stay in the
    // actual seat until the camera clears the obstruction.
    eye.copy(seat);angle=forward
   }else face(local(.618,1.489,0))
   fov=62
  }else{
   if(this.view===0){
    eye.copy(seat);angle=forward;pitch=-.062
   }else{
    eye.copy(local(2.158,1.904,-.041));angle=yaw+PI-.034;pitch=-.122;fov=78
   }
   angle+=this.pan;pitch+=this.tilt;fov+=this.zoom
  }
  if(this.stage!=='approach'&&this.stage!=='ready'){
   foot.eye.copy(eye);foot.floor=p.y
  }
  foot.yaw=angle;foot.up=pitch
  camera.position.copy(eye)
  aim.set(sin(angle)*cos(pitch),sin(pitch),-cos(angle)*cos(pitch)).multiplyScalar(12).add(eye)
  const lens=clamp(fov+(camera.aspect<.88?8:0),42,88)
  if(camera.fov!==lens){camera.fov=lens;camera.updateProjectionMatrix()}
  camera.lookAt(aim);camera.updateMatrixWorld()
 }
 prepareExit(){
  if(this.landing?.index===this.index)return this.landing
  const {host,stop:q}=this,{foot}=host
  const p=poseAt(q.s)
  if(!this.surface.fit(p,true))p.y=this.boards.height??this.home.floor
  foot.floor=p.y
  foot.build(q.x,q.z)
  const g=foot.cache
  let best=null
  for(const a of [2.85,1.71,.36,-1.74,3.92,-2.83,4.91])for(const b of [-.924,-.617,-1.245,-1.652,1.375,2.1]){
   const x=q.x+q.u*a-q.v*b,z=q.z+q.v*a+q.u*b
   const hit=g.floor(x,z,p.y-1.41,p.y+1.47,false,foot.mask)
   if(!hit||hit.kind===3||!g.clear(x,z,hit.y)||foot.objects.overlaps(x,z,hit.y+.29,hit.y+1.83,.295))continue
   if((z-p.z)*p.u-(x-p.x)*p.v<1.657)continue
   const score=abs(abs(a)-2.85)*.14+abs(b+.91)+(hit.kind===5?.49:0)
   if(!best||score<best.score)best={x,z,h:hit.y,score,kind:hit.kind}
  }
  if(!best)return null
  return this.landing={index:q.index,eye:v(best.x,best.h+EYE,best.z),floor:best.h,yaw:q.t-1.1,up:-.077}
 }
 exit(){
  if(!this.active)return false
  const target=this.index===this.start?this.home:this.prepareExit()
  const {host,home}=this,{foot,camera}=host
  const at=target||home
  this.signal('leave')
  this.reset(false)
  foot.eye.copy(at.eye);foot.floor=at.floor;foot.yaw=at.yaw;foot.up=at.up
  camera.fov=home.fov;camera.userData.eye=true;camera.updateProjectionMatrix()
  foot.face()
  host.streets.refreshCars(host.aim,camera)
  foot.build(at.eye.x,at.eye.z);foot.nameAt(true)
  host.wake()
  return true
 }
 reset(refresh=true){
  this.boards.clear()
  if(!this.active)return
  this.active=false
  this.stage='idle'
  this.coach.dispose()
  this.panel.dispose()
  this.host.foot.release();this.host.keys.clear()
  this.panel=this.coach=this.world=this.home=this.landing=null
  if(refresh)this.host.streets.refreshCars(this.host.aim,this.host.camera)
 }
}
