// Moving traffic owns its own collision list. Parked vehicles remain in the
// street fleet and keep their normal interaction and persistence.
import * as T from 'three'
import {roadCar} from './driveFleet.mjs'
import {vehicleDistance} from './solids.mjs'
import {buildNetwork,obstacles} from './trafficRoads.mjs'
import {TrafficModels} from './trafficModels.mjs'
const {abs,min,max,hypot}=Math
const bulbs=[0xef3a15,0xffc534,0x2aed97,0x253432].map(c=>new T.Color(c))
function changed(a,b){
 if(a.size!==b.size)return true
 for(const [buf,ids] of a){
  const next=b.get(buf)
  if(next?.size!==ids.size)return true
  for(const i of ids)if(!next.has(i))return true
 }
 return false
}

export class Traffic {
 constructor(host){
  this.host=host
  this.enabled=true
  host.streets.traffic=this
  this.limit=innerWidth<720?7:14
  this.cars=[]
  this.hidden=new Map()
  this.retired=new WeakMap()
  this.signals=[]
  this.phase=2
  this.signalState=-1
  this.look=new T.Vector3()
  this.live=false
  this.delay=0
  this.stats={routes:0,reserved:0}
 }
 get moving(){return this.live&&this.cars.some(c=>c.speed>.045||c.indicating)}
 clear(){
  if(!this.live)return
  this.live=false
  this.api?.cd_traffic_clear()
  this.cars.length=0
  this.turns=null
  this.models?.clear()
  this.last=null
  this.stats={routes:0,reserved:0}
  this.signals.length=0
  // An occupied former spawn point is not allowed to materialise under the
  // player when photography, a challenge, or the display switch disables flow.
  for(const [buf,ids] of this.hidden)this.retired.set(buf,ids)
  this.hidden.clear()
  const {streets,aim,camera,wake}=this.host
  streets.refreshCars(aim,camera)
  wake()
 }
 reserved(buf,i,x,y,z){
  if(this.hidden.get(buf)?.has(i))return true
  const deferred=this.retired.get(buf)
  if(!deferred?.has(i))return false
  const {foot,streets}=this.host
  const p=this.lastPlayer
  const r=buf[i+4]===1?2.8:6.1
  if(foot.active&&p&&abs(p.y-y)<1.83&&(p.x-x)**2+(p.z-z)**2<(r+p.a+.27)**2)return true
  for(const c of streets.garage.moved.values())if(abs(c.y-y)<1.83&&(c.x-x)**2+(c.z-z)**2<(r+2.52)**2)return true
  deferred.delete(i)
  return false
 }
 beginSignals(){this.signals.length=0}
 signal(angle,first,x,y,z,count){
  if(!this.live||!this.stats.routes)return
  const axis=abs(Math.sin(angle))>abs(Math.cos(angle))?1:0
  const lamp={first,axis,x,y,z,angle,small:count>=12,shown:-1}
  this.signals.push(lamp)
  this.paint(lamp,false)
 }
 paint(lamp,refresh){
  const {first,axis,x,y,z,angle,small}=lamp
  const p=this.lastPlayer
  const local=p&&abs(x-p.x)<273&&abs(z-p.z)<273&&this.api.cd_traffic_lamp
  const value=local?this.api.cd_traffic_lamp(x,y,z,angle):255
  const lamps=value===255?(this.phase>>(axis*2))&3:value
  if(lamps===lamp.shown)return false
  lamp.shown=lamps
  const f=this.host.streets.lamps,lights=f.tag,tint=f.object.instanceColor
  const phase=lamps&3
  for(const row of [first+3,first+7])for(let i=0;i<3;i++){
   const on=i===phase,slot=row+i
   lights.array[slot]=on?(i===2?5:i===1?4:3):0
   f.object.setColorAt(slot,bulbs[on?i:3])
  }
  if(small){
   const walk=!!(lamps&4)
   lights.array[first+11]=walk?5:3
   f.object.setColorAt(first+11,bulbs[walk?2:0])
  }
  if(refresh){
   lights.addUpdateRange(first+3,small?9:7)
   tint.addUpdateRange((first+3)*3,small?27:21)
   lights.needsUpdate=tint.needsUpdate=true
  }
  return true
 }
 overlaps(x,z,h,r=.228){
  for(const c of this.cars){
   if(abs(c.x-x)>4||abs(c.z-z)>4||h>c.y+c.height||h+1.83<c.y+.2)continue
   if(vehicleDistance(x,z,c)<(r+.052)**2)return true
  }
  return false
 }
 intersects(car){
  // The player's swept collision test calls this even with simulated
  // cars switched off. A visible pedestrian still occupies the sidewalk.
  for(const p of this.host.streets.walkers?.people??[]){
   if(p.opacity<.08||abs(p.x-car.x)>4||abs(p.z-car.z)>4||abs(p.y-car.y)>1.78)continue
   if(vehicleDistance(p.x,p.z,car)<.53**2)return true
  }
  for(const b of this.cars){
   const dx=b.x-car.x,dz=b.z-car.z
   if(abs(dx)>6||abs(dz)>6||car.y>b.y+b.height||car.y+car.height<b.y)continue
   const p=abs(car.u*b.u+car.v*b.v),q=abs(car.v*b.u-car.u*b.v)
   if(abs(dx*car.u+dz*car.v)<car.a+b.a*p+b.b*q+.145&&abs(dz*car.u-dx*car.v)<car.b+b.a*q+b.b*p+.096&&
     abs(dx*b.u+dz*b.v)<b.a+car.a*p+car.b*q+.145&&abs(dz*b.u-dx*b.v)<b.b+car.a*q+car.b*p+.096)return true
  }
  return false
 }
 // The network is stable while walking, including when the camera turns.
 // Only a real change to coverage, structures or parked vehicles rebuilds it.
 sync(player,dt){
  const {streets,aim,camera,places}=this.host
  const {x,y,z}=player,garage=streets.garage,old=this.last
  this.delay-=dt
  const token=[streets.token,places.key,garage.taken,garage.moved.size].join('/')
  const shifted=!old||abs(y-old.y)>6||(x-old.x)**2+(z-old.z)**2>(this.limit<10?31:41)**2
  if(!shifted&&old.token===token&&this.delay>0)return
  this.delay=1.04
  const before=performance.now()
  const collision=obstacles(this.host,x,z,this.limit<10?192:241)
  if(!shifted&&old.token===token&&old.key===collision.key)return
  const info=buildNetwork(this.api,this.host,player,this.limit,collision,this.hidden)
  const refresh=changed(this.hidden,info.hidden)||!!this.stats.routes!==!!info.count
  this.hidden=info.hidden
  this.turns=info.turns
  this.last={x,y,z,token,key:collision.key}
  this.stats={routes:info.count,reserved:info.size,segments:info.segments,blocked:info.blocked,bends:info.bends,
    buildMs:performance.now()-before}
  this.live=true
  this.signalState=-1
  if(refresh)streets.refreshCars(aim,camera)
 }
 tick(dt,drive){
  const {foot,engine,streets,camera,scene,wake}=this.host
  const api=engine()
  if(!this.enabled||!foot.active||foot.pending||!streets.key||!api?.cd_traffic_tick||document.body.classList.contains('clean')){
   this.clear()
   return
  }
  if(document.hidden)return
  this.api=api
  const car=drive?.active&&drive.car,prev=this.lastPlayer
  const player=car?{x:car.x,y:car.y,z:car.z,u:car.u,v:car.v,a:car.a,b:car.b,vx:car.u*car.speed,vz:car.v*car.speed}:
   {x:foot.eye.x,y:foot.floor,z:foot.eye.z,u:1,v:0,a:.228,b:.228,vx:0,vz:0}
  if(!car&&prev&&prev.a<.3&&dt>.0002){
   const dx=player.x-prev.x,dz=player.z-prev.z
   const speed=hypot(dx,dz)/dt
   if(speed<7){
    const mix=min(1,dt*22)
    player.vx=prev.vx*(1-mix)+(dx/dt)*mix
    player.vz=prev.vz*(1-mix)+(dz/dt)*mix
   }
  }
  this.lastPlayer=player
  this.sync(player,dt)
  if(!this.stats.routes){
   if(this.cars.length){this.cars.length=0;this.models?.clear();wake()}
   return
  }
  const cp=camera.position,dir=camera.getWorldDirection(this.look)
  const cone=1/hypot(1,Math.tan(camera.fov*Math.PI/360)*camera.aspect)
  if(api.cd_traffic_walker)for(const p of streets.walkers?.people??[]){
   if(p.opacity>.16)api.cd_traffic_walker(p.x,p.y,p.z,p.vx,p.vz)
  }
  const v=api.cd_traffic_tick(dt,player.x,player.y,player.z,player.u,player.v,player.a,player.b,
   player.vx,player.vz,cp.x,cp.z,dir.x,dir.z,cone)
  const count=v&255,phase=v>>8
  const prior=this.cars
  const rows=new Float64Array(api.memory.buffer,api.cd_traffic_result(),count*16)
  const next=[]
  for(let i=0;i<rows.length;i+=16){
   const id=rows[i+10],u=rows[i+3],w=rows[i+4],angle=Math.atan2(w,u)
   const c=prior.find(c=>c.id===id)??roadCar('T:'+id,rows[i],rows[i+1],rows[i+2],angle,rows[i+7])
   const distance=rows[i+12]-(c.travel??rows[i+12])
   if(distance>.001){
    const heading=Math.atan2(w*c.u-u*c.v,u*c.u+w*c.v)
    const target=max(-.54,min(.54,Math.atan(2.785*c.lengthScale*heading/distance)))
    const old=c.steer??0
    c.steer=old+max(-1.53*dt,min(1.53*dt,(target-old)*(1-Math.exp(-dt*12))))
   }
   c.id=id;c.x=rows[i];c.y=rows[i+1];c.z=rows[i+2];c.t=angle;c.u=u;c.v=w
   c.pitch=rows[i+5];c.roll=rows[i+6];c.speed=rows[i+8];c.acceleration=rows[i+9]
   c.reason=rows[i+11];c.travel=rows[i+12];c.lane=rows[i+13];c.s=rows[i+14];c.room=rows[i+15]
   c.braking=c.acceleration<-.85||c.speed<.21
   c.stopLight=c.braking?1:(c.stopLight??0)*Math.exp(-dt*12)
   const turn=this.turns.get(c.lane)
   c.indicating=!!turn&&(c.x-turn.x)**2+(c.z-turn.z)**2<28**2
   c.flash=c.indicating?((c.flash??0)+dt)%.77:0
   next.push(c)
  }
  this.cars=next
  const state=api.cd_traffic_signal_state?.()??0
  if(phase!==this.phase||state!==this.signalState){
   this.phase=phase
   this.signalState=state
   let changed=false
   for(const lamp of this.signals)if(this.paint(lamp,true))changed=true
   if(changed)wake()
  }
  if(!prior.length&&!next.length)return
  this.models??=new TrafficModels(scene,this.limit)
  this.models.write(next,cp)
  wake()
 }
}
