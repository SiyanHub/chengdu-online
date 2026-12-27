// The full-city taxi shift runs on normal car controls and the installed
// Rust road network. No teleporting a car, forced completion or live fares.
import {originKey} from './ride.mjs'
import {groundLevel} from './navigator.mjs'
import {orders,approach} from './cabJobStops.mjs'
import {CabScene} from './cabJobScene.mjs'
export {cabJourney} from './cabJobStops.mjs'

const {hypot,round,abs,min,max}=Math
const distance=d=>d>999?(d/1000).toFixed(1)+' km':round(d)+' m'
const fit=(v,a,b)=>min(b,max(a,v))
const button=(label,title)=>({label,title,distance:0})

function locate(host,goal,c){
 const x=goal.x-c.x,n=goal.n+c.z
 const gap=hypot(x,n),along=x*goal.dx+n*goal.dn,across=x*goal.dn-n*goal.dx
 const heading=c.u*goal.dx-c.v*goal.dn
 const y=groundLevel(host,goal.x,goal.n)+goal.deck
 return {gap,along,across,heading,y,level:abs(y-c.y)<.83}
}

export class CabJob{
 constructor(play){
  this.play=play;this.host=play.host;this.active=false
 }
 get drop(){return this.phase==='drop'}
 get owned(){return this.nav?.target?.cab===this.session}
 get wrongCar(){return this.drop&&this.seat&&this.drive.active&&this.seat!==this.drive.car?.key}
 start(){
  const {drive,navigator,trip}=this.play
  this.clear()
  this.drive=drive;this.nav=navigator;this.trip=trip
  drive.garage.moved.delete(originKey)
  drive.blockedKey=null
  this.host.streets.key=''
  this.session={}
  this.active=true;this.index=0;this.scores=[];this.meters=0
  this.view=new CabScene(this.host)
  this.begin('pick')
  document.body.classList.add('cabJob')
  this.host.wake()
 }
 clear(){
  if(!this.active)return
  this.active=false
  if(this.owned)this.nav.clear()
  this.view?.dispose()
  this.view=this.phase=this.seat=this.vehicle=this.session=this.motion=this.parked=null
  document.body.classList.remove('cabJob','cabNear','cabReview')
  this.host.wake()
 }
 begin(phase){
  this.phase=phase
  this.motion=null;this.vehicle=null;this.slot=null
  this.order=orders[this.index]
  this.goal=this.order[phase]
  this.view.set(this.order,phase)
  this.lastTrip=0;this.overshot=0
  if(!this.drop){
   this.seat=null
   this.stats={faults:0,braking:0,speeding:0,metres:0,start:0,approach:0}
  }
  document.body.classList.remove('cabReview','cabNear')
  this.play.last=0
  this.host.wake()
 }
 plan(){
  if(!this.active||!this.goal||this.wrongCar||!this.drive.active||this.phase==='review')return
  const goal=this.goal,session=this.session,phase=this.phase
  const title=this.drop?'送至'+goal.name:'接'+this.order.name
  this.overshot=0
  const task={x:goal.x,n:goal.n,deck:goal.deck,title,cab:session,
   approach:(path,c)=>approach(path,goal,c)}
  this.nav.start(task).then(ok=>{
   if(!this.active||this.session!==session||this.phase!==phase||!this.owned)return
   if(ok&&this.drop&&!this.stats.start)this.stats.start=this.nav.state.total
   this.play.last=0;this.host.wake()
  })
 }
 returning(){
  if(!this.active||this.drive.active||!this.seat)return false
  const car=this.drive.garage.moved.get(this.seat)||this.parked
  const f=this.play.foot
  if(!car||!f.active||f.pending)return false
  const dx=car.x-f.eye.x,dz=car.z-f.eye.z
  f.yaw=Math.atan2(dx,-dz)
  f.up=-.09;f.face()
  this.host.flash('沿当前方向返回原车 · '+distance(hypot(dx,dz)),2150)
  this.host.wake()
  return true
 }
 probe(){
  if(!this.active||!this.drive.active||this.wrongCar)return null
  if(this.phase==='review')return button('接单','下一单 · '+orders[this.index+1].name)
  if(this.motion)return button('请稍候',this.drop?'乘客下车中':'乘客上车中')
  if(!this.owned||this.nav.state?.status==='error')return button('继续导航',this.goal.name)
  if(!this.slot||this.slot.gap>11||!this.slot.level)return null
  if(!this.inside)return button('停靠',this.hint)
  return button(this.drop?'送达':'接客',this.drop?this.goal.name:this.order.name)
 }
 use(){
  if(!this.probe()||this.motion)return
  this.host.keys.clear()
  if(this.phase==='review'){
   this.index++
   this.begin('pick')
   this.tick(0)
   return
  }
  if(!this.owned||this.nav.state?.status==='error'){this.plan();return}
  if(!this.inside){this.host.flash('停进黄框，标线变绿后确认',1300);return}
  this.motion={time:0,x:this.drive.car.x,z:this.drive.car.z}
  this.play.last=0;this.host.wake()
 }
 get progress(){
  return (this.index+(this.phase==='review'?1:this.drop?.5:0)+
   (this.phase==='review'?0:.46*this.ratio))/orders.length
 }
 get ratio(){
  const state=this.nav.state
  if(!state?.total||!this.owned)return 0
  return fit(1-state.remaining/state.total,0,1)
 }
 paint(top,bottom){
  this.trip.paint(top,bottom,this.progress)
 }
 updateSpot(c){
  const q=this.slot=locate(this.host,this.goal,c)
  const a=abs(q.along),l=abs(q.across)
  const wide=this.index===0
  const length=wide?2.25:1.85,width=wide?1.24:1.04
  this.inside=a<=length&&l<=width&&q.heading>.887&&q.level&&this.drive.speed<1.15
  if(!q.level)this.hint='请回到正确路面'
  else if(q.heading<.12)this.hint='车头朝向与箭头一致'
  else if(a>length)this.hint=(q.along>0?'向前 ':'倒车 ')+distance(a)
  else if(l>width)this.hint=(q.across>0?'向右靠近 ':'向左靠近 ')+l.toFixed(1)+' m'
  else if(q.heading<=.887)this.hint='沿箭头摆正车头'
  else if(this.drive.speed>=1.15)this.hint='刹车停稳'
  else this.hint=this.drop?'确认乘客下车':'确认乘客上车'
 }
 sample(dt,c){
  const d=this.drive,k=this.stats
  const delta=max(0,d.trip-this.lastTrip)
  this.lastTrip=d.trip
  if(delta<max(5,45*dt)){
   this.meters+=delta
   if(this.drop)k.metres+=delta
  }
  if(!this.drop)return
  if(d.lock&&!this.locked)k.faults++
  this.locked=!!d.lock
  if(d.load<-6.5&&abs(c.speed)>4.5)k.braking+=dt
  if(d.speed>58)k.speeding+=dt
 }
 serve(){
  const {goal,slot,stats:k,drive,order}=this
  const address={index:this.index+1,x:goal.x,n:goal.n}
  this.motion=null
  if(this.owned)this.nav.clear()
  this.play.last=0
  const cost=abs(slot.across)*3.8+abs(slot.along)*1.8+max(0,1-slot.heading)*14
  if(!this.drop){
   this.seat=drive.car.key
   this.locked=false;k.approach=cost
   this.host.emit('cab',{...address,phase:'pickup'})
   this.begin('drop')
   this.tick(0)
   return
  }
  const penalty=cost+k.approach+12*k.faults+min(16,k.braking*4)+min(10,k.speeding*.56)
  const score=fit(round(100-penalty),30,100)
  this.scores.push(score)
  this.phase='review';this.vehicle=this.seat=null
  this.view.hide()
  document.body.classList.remove('cabNear')
  this.host.emit('cab',{...address,phase:'drop',score,meters:round(k.metres)})
  if(this.index+1<orders.length){
   document.body.classList.add('cabReview')
   this.paint(order.name+' · '+score+' 分',distance(k.metres)+' · '+(k.faults?'碰撞 '+k.faults+' 次':'平安送达'))
   this.host.wake()
  }else{
   const average=round(this.scores.reduce((a,b)=>a+b,0)/this.scores.length)
   const record={score:average,orders:this.scores.length,metres:round(this.meters)}
   this.host.emit('cab',{...address,...record,phase:'complete'})
   this.trip.complete('送达 '+orders.length+' 单 · 平均 '+average+' 分',record)
   this.clear()
  }
 }
 tick(dt){
  if(!this.active)return
  const d=this.drive,nav=this.nav
  this.view.roof.update(d,this.drop)
  if(this.phase==='review')return
  if(!d.active||this.wrongCar){
   if(this.vehicle){
    this.parked={x:this.vehicle.x,z:this.vehicle.z}
    this.vehicle=this.motion=this.slot=null
    this.view.hide()
    document.body.classList.remove('cabNear')
   }
   const f=this.play.foot
   const dist=this.parked?hypot(f.eye.x-this.parked.x,f.eye.z-this.parked.z):0
   if(this.wrongCar)this.paint('换回原车','乘客在原车内，请先下车')
   else if(this.seat)this.paint('回到驾驶座','乘客在等你 · '+distance(dist))
   else this.paint(this.index?'继续接单':'上车接单','沿街接送四位乘客')
   return
  }
  const c=d.car
  if(this.vehicle!==c){
   this.vehicle=c;this.parked=null
   this.lastTrip=d.trip
   this.plan()
  }
  this.sample(dt,c)
  this.updateSpot(c)
  const q=this.slot,near=q.gap<17&&q.level
  document.body.classList.toggle('cabNear',near)
  if(this.motion){
   if(hypot(this.motion.x-c.x,this.motion.z-c.z)>.23||!this.inside){
    this.motion=null
    this.host.flash('请停稳后再操作',1750)
   }else{
    this.motion.time+=min(.12,dt)
    if(this.motion.time>=1.46){this.serve();return}
   }
  }
  this.view.update(dt,c,q,this.inside,this.motion?.time)
  if(!this.owned||nav.state?.status==='error'){
   this.paint('路线已暂停',nav.state?.message||'继续导航前往'+this.goal.name)
   return
  }
  if(nav.state?.status==='arrived'&&q.gap>18&&!near){
   this.overshot+=dt
   if(this.overshot>1.2)this.plan()
  }else this.overshot=0
  const order=(this.index+1)+' / '+orders.length
  const tip=this.drop?'送往':'接客'
  if(this.motion)this.paint(this.drop?'乘客下车中':'乘客上车中','请保持停车')
  else if(near)this.paint(this.hint,order+' · '+this.goal.name)
  else if(innerWidth<=370)this.paint((this.drop?'送至':'去')+this.goal.name,order+' · '+this.order.name)
  else this.paint(tip+' · '+this.goal.name,order+' · '+this.order.name)
 }
}
