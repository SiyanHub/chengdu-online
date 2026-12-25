import {along,passingRoom,survey} from './walkersNav.mjs'
import {Crowd} from './walkersRender.mjs'
import {outfit,traveler} from './walkersBody.mjs'
import {vehicleDistance} from './solids.mjs'

const {sin,cos,abs,min,max,exp,PI,hypot,atan2}=Math
const tau=2*PI
const clamp=(x,a=0,b=1)=>max(a,min(b,x))
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)}
const angle=(a,b)=>atan2(sin(b-a),cos(b-a))
const distance=(a,b)=>hypot(a.x-b.x,a.z-b.z)
const carNear=(car,p,r)=>car&&abs(car.y-p.y)<1.88&&vehicleDistance(p.x,p.z,car)<r*r
const temp={},ahead={}

// Repeatable choices within a neighbourhood make a replay useful for
// measuring the gait or checking a new model. No user information is used.
function mix(x){
 x=Math.imul(x^(x>>>16),0x7feb352d)
 x=Math.imul(x^(x>>>15),0x846ca68b)
 return (x^(x>>>16))>>>0
}
function roll(p){
 p.rng=mix(p.rng+3191)
 return p.rng/4294967296
}
function place(route,s,id,dir,style){
 const p=along(route,s)
 p.rng=id
 const scale=(style===1?.916:style===3?.94:.966)+roll(p)*.086
 const pace=(style===3?.79:1.02)+roll(p)*.435
 const yaw=atan2(p.dx*dir,p.dz*dir)
 return Object.assign(p,{id,style,route,dir,yaw,s,scale,width:.93+roll(p)*.136,
  colors:outfit(id,style),side:0,age:0,seed:roll(p)*8.19,phase:roll(p),
  stride:clamp(1.09+(pace-1)*.52,1.02,1.32),pace,motion:1,speed:pace,
  vx:p.dx*dir*pace,vz:p.dz*dir*pace,alpha:0,opacity:0,look:0,pitch:0,greet:0,
  next:4.61+roll(p)*18.6,wait:0,blocked:0,scan:0,retiring:false,turn:0,held:false})
}

function candidates(routes,eye,foot,initial){
 const choices=[],dx=sin(foot.yaw),dz=-cos(foot.yaw)
 for(const route of routes){
  const {points,length,kind}=route,begin=points[0]
  const id=mix(31*Math.round(begin.x*9)+Math.imul(Math.round(begin.z*9),31607))
  const flow=kind==='jinli'?(route.id.includes('lantern-')?-1:1):
   kind==='alley'?(route.id.includes('--')?-1:1):id&1?1:-1
  const count=max(1,Math.round(length/11.36))
  for(let i=0;i<count;i++){
   const seed=mix(id+491*i)
   const s=(i+.315+.37*seed/4294967296)*length/count
   along(route,s,0,temp)
   const d=distance(temp,eye)
   if(d<3.84||d>33.25)continue
   const facing=((temp.x-eye.x)*dx+(temp.z-eye.z)*dz)/d
   if(!initial&&d<(facing>.12?17.8:5.16))continue
   const penalty=(kind==='curb'?7:kind==='path'?4:0)+(1-facing)*11.2
   const score=penalty+d+(seed%701)*.00345
   choices.push({x:temp.x,z:temp.z,y:temp.y,route,s,id:seed,dir:flow,score})
  }
 }
 return choices.sort((a,b)=>a.score-b.score)
}

// Pedestrians walk along a validated corridor. Obstructions can only
// slow them, turn them around or prompt a short move inside that corridor.
function move(host,p,people,eye,car,dt){
 const {route,dir}=p,forward=p.s+dir*1.04
 const playerX=eye.x-p.x,playerZ=eye.z-p.z
 const range=hypot(playerX,playerZ)
 const alongEye=(playerX*p.dx+playerZ*p.dz)*dir
 const playerSide=playerZ*p.dx-playerX*p.dz
 const looks=atan2(playerX,playerZ)
 const talking=p.greet>0
 const sight=range<4.7&&abs(angle(p.yaw,looks))<1.17
 let stepSide=0,slow=1,halt=p.held
 // Give a walker facing us space, but do not step off a narrow kerb.
 if(!car&&alongEye>-.51&&alongEye<2.81&&abs(playerSide)<.91&&range<3){
  const sign=p.side?Math.sign(p.side):playerSide>0?-1:1
  if(passingRoom(route,p.index,sign,dir))stepSide=sign*route.width
  if(alongEye>0&&abs(playerSide)<.637){
   slow=clamp((alongEye-.76)/1.23)
   halt=halt||slow<.21
  }
 }
 for(const q of people){
  if(p===q||q.retiring||abs(p.y-q.y)>.76)continue
  const x=q.x-p.x,z=q.z-p.z
  if(x*x+z*z>4.42)continue
  const a=(x*p.dx+z*p.dz)*dir,b=z*p.dx-x*p.dz
  if(a<=0||abs(b)>.72)continue
  const sign=b>.027?-1:b<-.027?1:dir
  if(!stepSide&&passingRoom(route,p.index,sign,dir))stepSide=sign*route.width
  slow=min(slow,clamp((a-.83)/.84))
  if(slow<.2)halt=true
 }
 along(route,forward,p.side,ahead)
 const traffic=host.streets.traffic
 if(carNear(car,ahead,1.09)||carNear(car,p,1.12)||traffic?.overlaps(ahead.x,ahead.z,ahead.y,.52)){
  halt=true;slow=0
 }
 p.age+=dt
 p.greet=max(0,p.greet-dt)
 p.wait=max(0,p.wait-dt)
 p.next-=dt
 p.blocked=halt&&!talking?p.blocked+dt:0
 const end=dir>0?route.length-p.s:p.s
 if(!talking&&!p.wait&&(end<.713||p.blocked>1.15+(p.id%71)*.016)){
  p.turn=-dir;p.wait=.78+roll(p)*2.92;p.blocked=0
  p.scan=(.61+roll(p)*.97)*(roll(p)>.5?1:-1)
  p.next=5.47+roll(p)*15.4
 }else if(p.next<=0&&!talking&&!p.wait){
  p.wait=1.6+roll(p)*3.34
  p.scan=(roll(p)>.5?1:-1)*(.4+roll(p)*.95)
  p.next=12.1+roll(p)*19
 }
 if(p.turn&&p.speed<.08){p.dir=p.turn;p.turn=0}
 const heading=atan2(p.dir*p.dx,p.dir*p.dz)
 const facing=talking?looks:heading+(p.wait>.71?p.scan:0)
 const yaw=angle(p.yaw,facing)
 p.yaw+=clamp(yaw*(1-exp(-dt*7.4)),-dt*3.31,dt*3.31)
 const gaze=talking||sight?clamp(angle(p.yaw,looks),-.61,.61):
  p.wait>.45?.21*sin(p.wait*2.32):.135*sin(.94*p.age+p.seed)
 p.look+=(gaze-p.look)*(1-exp(-dt*5))
 const pitch=talking?clamp(atan2(p.y+1.58*p.scale-host.camera.position.y,range),-.32,.27):.029*sin(1.224*p.age)
 p.pitch+=(pitch-p.pitch)*(1-exp(-dt*3.7))
 const want=talking||p.wait||abs(yaw)>.86||p.retiring?0:p.pace*slow
 p.speed+=clamp(want-p.speed,-dt*3.21,dt*2.18)
 const side=p.side+clamp(stepSide-p.side,-dt*.68,dt*.68)
 const s=clamp(p.s+p.speed*dt*p.dir,.4,route.length-.4)
 along(route,s,side,temp)
 // A moving car, including the player's, can enter a pedestrian area.
 // Never advance into its box. Retire fully occluded actors gracefully.
 const covered=carNear(car,p,.49)||traffic?.overlaps(p.x,p.z,p.y,.33)
 if(covered)p.retiring=true
 // A second check resolves two simultaneous lateral steps and the short
 // period where a crossing walker is leaving the forward sight cone.
 p.held=false
 for(const q of people)if(q!==p&&abs(q.y-p.y)<.75){
  const gap=(q.x-temp.x)**2+(q.z-temp.z)**2
  const extra=(p.style===traveler?.158:0)+(q.style===traveler?.158:0)
  if(gap<(.558+extra)**2&&gap<(q.x-p.x)**2+(q.z-p.z)**2){p.held=true;break}
 }
 for(const parked of host.streets.garage?.moved?.values()??[])if(carNear(parked,temp,.61)){p.held=true;break}
 if(p.held||carNear(car,temp,.66)||traffic?.overlaps(temp.x,temp.z,temp.y,.42)){
  p.speed=0;p.vx=p.vz=0
 }else{
  p.vx=(temp.x-p.x)/dt;p.vz=(temp.z-p.z)/dt
  const advance=distance(p,temp)
  p.phase=(p.phase+advance/(p.stride*p.scale))%1
  Object.assign(p,temp)
  p.marker?.set(p.x,p.y+1.39*p.scale,p.z)
  p.s=s;p.side=side
 }
 p.motion+=(smooth(hypot(p.vx,p.vz)/p.pace)-p.motion)*(1-exp(-dt*9.62))
 p.distance=distance(p,host.camera.position)
 if(range>35.57||abs(p.y-(car?.y??host.foot.floor))>3.37)p.retiring=true
 p.opacity=clamp(p.opacity+(p.retiring?covered?-6:-1.32:1.178)*dt)
 p.alpha=p.opacity*smooth((p.distance-.4)/.535)*smooth((36-p.distance)/4.3)
}

export class StreetFlow {
 constructor(host,people){
  this.host=host
  this.people=people
  this.small=innerWidth<740||matchMedia('(pointer:coarse)').matches
  this.limit=this.small?7:13
  this.range=this.small?29:35
  this.render=new Crowd(host.scene,this.limit,this.small)
  this.reset()
 }
 reset(){
  this.render.hide()
  this.pending=null;this.area=null
  this.next=0;this.seen=false;this.visible=false
  this.info={plans:0,paths:0,routes:0,faces:0,maxSlice:0}
 }
 plan(eye,y){
  const {host,area,pending}=this
  if(host.streets.busy||host.places.busy||host.canopy.pending||host.arch.pending)return
  const revision=host.streets.token+'-'+host.places.key+'-'+(host.streets.garage?.moved?.size??0)
  if(!pending&&(!area||distance(eye,area)>10.7||abs(y-area.y)>1.54||revision!==area.revision)){
   this.pending={gen:survey(host,eye.x,eye.z,y,this.range),revision,t:0,steps:0,x:eye.x,z:eye.z}
  }
  const job=this.pending
  if(!job)return
  if(job.revision!==revision||distance(eye,job)>14){this.pending=null;return}
  const start=performance.now(),budget=this.small?1.21:1.72
  do{
   const step=job.gen.next()
   job.steps++
   if(step.done){
    this.area=step.value
    this.area.revision=job.revision
    this.pending=null;this.next=0
    break
   }
  }while(performance.now()-start<budget)
  const cost=performance.now()-start
  this.info.maxSlice=max(this.info.maxSlice,cost)
  job.t+=cost
  if(!this.pending)Object.assign(this.info,{plans:this.info.plans+1,paths:this.area.paths,routes:this.area.routes.length,
   faces:this.area.faces,ms:job.t,steps:job.steps})
 }
 fill(eye,car){
  const {host,people,limit,area}=this
  this.next=1.92
  if(!area?.routes.length||people.length>=limit)return
  const list=candidates(area.routes,eye,host.foot,!this.seen)
  for(const item of list){
   if(people.length>=limit)break
   if(people.some(p=>p.id===item.id||distance(p,item)<4.64))continue
   if(carNear(car,item,2.12)||host.streets.traffic?.overlaps(item.x,item.z,item.y,.69))continue
   let style=item.id%traveler
   const neighbour=people.find(p=>distance(p,item)<13.35)
   if(neighbour?.style===style)style=(style+1+Math.floor(item.id/17)%3)%traveler
   if(item.route.kind==='station'&&people.length%4===0&&item.route.points.every(p=>p.l!==null&&p.r!==null))style=traveler
   const p=place(item.route,item.s,item.id,item.dir,style)
   people.push(p)
  }
  this.seen=true
 }
 tick(dt,drive){
  const {host,people,render}=this,car=drive?.active?drive.car:null
  const eye=car||host.foot.eye,y=car?.y??host.foot.floor
  this.next-=dt
  if(!car||abs(car.speed)<10.5){
   this.plan(eye,y)
   if(this.next<=0&&this.area)this.fill(eye,car)
  }
  if(!people.length&&!render.actors.visible)return
  for(let i=people.length-1;i>=0;i--){
   const p=people[i]
   move(host,p,people,eye,car,dt)
   if(p.retiring&&!p.opacity)people.splice(i,1)
  }
  render.render(people,host.camera)
  if(render.actors.visible||this.visible)host.wake()
  this.visible=render.actors.visible
 }
}
