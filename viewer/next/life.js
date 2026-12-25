import * as T from 'three'
import {refreshPools} from './pools.js'
import {hoops,Shot,flexNet} from './life-court.mjs'
import {basketball,Gaiwan,SwitchBox,SeatDetail,nearestCup} from './life-models.mjs'

const {sin,cos,hypot,atan2,PI}=Math
const {clamp,smoothstep}=T.MathUtils
const vec=(x,y,z)=>new T.Vector3(x,y,z)
const delta=(b,a)=>atan2(sin(b-a),cos(b-a))
const id=(x,z)=>Math.round(100*x)+'/'+Math.round(100*z)
const isDark=()=>document.body.dataset.hour!=='day'
const lamp=(on)=>new T.Color(on?0xffdda1:0x565e62)
const still=(keys,axes)=>!['KeyW','KeyS','KeyA','KeyD'].some(k=>keys.has(k))&&hypot(...axes)<.08

// One context at a time. The walking grid and start point remain intact while
// seated, so leaving a chair always restores a valid stance on the same floor.
export class StreetLife {
 constructor(host){
  this.host=host;this.foot=host.foot;this.active=false;this.capture=false
  this.results=[];this.streak=0;this.total=0
  this.switches=new Map()
  this.items=[]
  this.controls=[];this.seats=[]
  host.streets.streetLife=this
 }
 // Streets calls these hooks only for geometry accepted by its exclusions,
 // distance filter and instance budget. Indices never outlive their batch.
 beginFrame(cam){
  this.items.length=0;this.focus=cam
 }
 place(x,y,z,a,k,first,end){
  const light=k===4||k===13
  if(!light&&k!==12&&k!==14&&k!==19)return
  const {lamps:f}=this.host.streets
  const key=id(x,z)
  let bulb=-1
  if(light){
   for(let i=first;i<end;i++)if(f.tag.array[i]===4||f.tag.array[i]===1){bulb=i;break}
   if(bulb<0)return
   if(this.switches.has(key)){
    const on=this.switches.get(key)
    if(!on)f.tag.array[bulb]=0
    f.object.setColorAt(bulb,lamp(on))
   }
  }
  if(Math.abs(x-this.focus.x)>68||Math.abs(z-this.focus.z)>68)return
  const item={x,y,z,key,a,co:cos(a),si:sin(a),k,bulb}
  if(light){
   const m=f.object.instanceMatrix.array,i=bulb*16
   item.head=vec(m[i+12],m[i+13],m[i+14])
  }
  this.items.push(item)
 }
 get source(){return this.host.streets.lamps.object.visible?this.items:[]}
 lit(item){return this.switches.get(item.key)??isDark()}
 switch(item){
  const obj=this.source.find(p=>p.key===item.key&&p.bulb>=0)
  if(!obj)return
  const {streets,emit,wake}=this.host
  const on=!this.lit(obj),{bulb,x,z}=obj,f=streets.lamps
  this.switches.set(obj.key,on)
  f.tag.array[bulb]=on?4:0
  f.object.setColorAt(bulb,lamp(on))
  f.tag.needsUpdate=true;f.object.instanceColor.needsUpdate=true
  this.pulse={key:item.key,t:0}
  this.detailKey=''
  refreshPools();wake()
  emit('lamp',{on,x,n:-z})
 }
 details(dt){
  const {scene,streets,wake}=this.host
  const {eye}=this.foot
  const key=[streets.lamps.object.instanceMatrix.version,streets.lamps.object.visible,Math.floor(eye.x/3),Math.floor(eye.z/3),document.body.dataset.hour].join('/')
  if(this.detailKey!==key){
   this.detailKey=key
   const sorted=this.source.filter(q=>hypot(q.x-eye.x,q.z-eye.z)<17&&Math.abs(q.y-eye.y)<5)
   sorted.sort((a,b)=>hypot(a.x-eye.x,a.z-eye.z)-hypot(b.x-eye.x,b.z-eye.z))
   let n=0,j=0
   for(const item of sorted){
    if(item.bulb>=0&&n<5){
     const m=this.controls[n++]??=new SwitchBox(scene)
     m.show(item,this.lit(item))
    }else if(item.bulb<0&&j<5){
     const m=this.seats[j++]??=new SeatDetail(scene)
     m.show(item)
    }
   }
   for(;n<this.controls.length;n++)this.controls[n].root.visible=false
   for(;j<this.seats.length;j++)this.seats[j].root.visible=false
   wake()
  }
  if(this.pulse){
   const s=this.pulse;s.t+=dt
   this.controls.find(m=>m.key===s.key)?.press(Math.min(1,s.t/.36))
   if(s.t>=.36)this.pulse=null
   wake()
  }
 }
 teaTargets(add){
  const {groups}=this.host.arch.fittings
  const tables=groups.get('teatable'),chairs=groups.get('chair')
  if(!tables?.visible||!chairs?.visible)return
  const e=this.foot.eye,t=tables.instanceMatrix.array,c=chairs.instanceMatrix.array
  for(let i=0;i<tables.count*16;i+=16){
   const tx=t[i+12],ty=t[i+13],tz=t[i+14]
   if(hypot(tx-e.x,tz-e.z)>3.8||Math.abs(ty-this.foot.floor)>.59)continue
   for(let j=0;j<chairs.count*16;j+=16){
    const x=c[j+12],y=c[j+13],z=c[j+14]
    const d=hypot(tx-x,tz-z)
    if(d<.45||d>.89||Math.abs(y-ty)>.28)continue
    const eye=vec(x,y+.438*c[j+5]+.72,z)
    const serving=nearestCup(groups.get('teabowl'),tx,ty+.771*t[i+5],tz,eye)
    if(!serving)continue
    const point=serving.at.clone();point.y+=.07
    add({title:'盖碗茶',label:'坐下喝茶',point,eye,serving,yaw:atan2(tx-x,z-tz),mode:'tea'},2.86)
   }
  }
 }
 probe(){
  if(this.active){
   if(this.mode==='court')return {title:'街头投篮',label:this.shot?'收球离开':'出手',distance:0}
   if(this.rising)return {title:this.item.title,label:'回到街上',distance:0}
   return {title:this.item.title,label:'起身',distance:0}
  }
  const f=this.foot
  if(!f.active||f.pending)return
  const e=f.eye,forwardX=sin(f.yaw),forwardZ=-cos(f.yaw)
  let best=Infinity,choice=null
  const add=(item,range)=>{
   const {point:p,eye:seat}=item
   const dx=p.x-e.x,dz=p.z-e.z,d=hypot(dx,dz)
   if(d>range||d<.04)return
   const normal=(forwardX*dx+forwardZ*dz)/d
   if(normal<(d<1.12?-.07:.32))return
   const score=d+.99*(1-normal)
   if(score>=best)return
   if(seat&&hypot(seat.x-e.x,seat.z-e.z)>3.08)return
   if(seat&&f.objects?.overlaps(seat.x,seat.z,seat.y-.09,seat.y+.21,.127))return
   if(!this.reachable(p,seat))return
   item.distance=d;choice=item;best=score
  }
  for(const obj of this.source){
   const {x,y,z,si,co,k}=obj
   if(Math.abs(y-f.floor)>.76||hypot(x-e.x,z-e.z)>5.5)continue
   if(obj.bulb>=0){
    add({title:'路灯 · 模拟',label:this.lit(obj)?'关灯':'开灯',point:vec(x,y+1.22,z),obj,mode:'lamp'},2.64)
   }else{
    // Local front points towards -Z. Sliding along a long seat avoids
    // snapping to its middle or through a shelter support.
    const along=(e.x-x)*co+(e.z-z)*si
    const front=(e.x-x)*si-(e.z-z)*co
    if(k!==14&&front<-.33)continue
    const l=k===14?.73:2.05
    const a=clamp(along,-l,l),s=k===14?-.061:.141
    const u=x+a*co-s*si,v=z+a*si+s*co,h=k===14?.617:.573
    const seat=vec(u,y+h+.711,v)
    add({title:k===12?'公交候车亭':k===14?'街边长椅':'休息亭',label:'坐下',point:vec(u,y+h+.04,v),eye:seat,yaw:atan2(si,co),mode:'sit'},2.85)
   }
  }
  this.teaTargets(add)
  for(const group of this.host.sport.loaded.values()){
   if(!group.visible)continue
   const mesh=group.children.find(m=>m.visible&&m.name==='Equipment')
   if(!mesh)continue
   for(const hoop of hoops(mesh)){
    const {point:p,normal:n}=hoop,x=e.x-p.x,z=e.z-p.z
    const dist=hypot(x,z)
    if(dist<2.18||dist>11.5||Math.abs(p.y-3.05-f.floor)>.8)continue
    if(x*n.x+z*n.z<.54||Math.abs(x*n.z-z*n.x)>7.28)continue
    if(-x*forwardX-z*forwardZ<.597*dist)continue
    add({title:'街头投篮',label:'准备投篮',point:p,hoop,yaw:atan2(-x,z),mode:'court'},11.5)
   }
  }
  return choice
 }
 reachable(p,seat){
  const f=this.foot,g=f.cache,e=f.eye
  if(!g)return false
  const dest=seat||p
  const d=hypot(dest.x-e.x,dest.z-e.z)
  const n=Math.ceil(d/.23)
  for(let j=1;j<n;j++){
   const x=e.x+(dest.x-e.x)*j/n,z=e.z+(dest.z-e.z)*j/n
   if(!g.at(x,z))break
   if(!g.clear(x,z,f.floor+.23,.075))return false
   if(j<n-1&&f.objects?.overlaps(x,z,f.floor+1.04,f.floor+1.64,.067))return false
  }
  return true
 }
 use(item){
  if(this.active){
   if(this.mode==='court'&&!this.shot)this.throwBall()
   else if(this.mode!=='court'&&!this.rising){
    const f=this.foot
    f.release()
    this.rising={eye:f.eye.clone(),up:f.up,yaw:f.yaw,time:0}
    this.capture=true
    this.cup?.putBack()
   }
   else this.exit()
   return
  }
  if(!item||!this.foot.active||this.foot.pending)return
  if(item.mode==='lamp'){this.switch(item.obj);return}
  const f=this.foot,{camera,emit}=this.host
  f.release();this.host.keys.clear()
  this.active=true;this.mode=item.mode;this.item=item;this.elapsed=0
  this.previous={eye:f.eye.clone(),yaw:f.yaw,up:f.up,fov:camera.fov}
  this.capture=item.mode==='court'
  if(this.capture)this.prepare()
  else{
   emit('sit',{x:item.eye.x,n:-item.eye.z})
   if(this.mode==='tea')this.cup??=new Gaiwan(this.host.scene)
  }
  this.host.wake()
 }
 tick(dt){
  if(!this.foot.active||this.foot.pending)return
  this.details(dt)
  if(!this.active)return
  this.elapsed+=dt
  const f=this.foot,{keys}=this.host
  if(!still(keys,f.axes)){this.exit(true);return}
  if(this.mode==='court'){this.play(dt);return}
  const {item,elapsed:t,previous:p}=this
  if(this.rising){
   const a=this.rising
   a.time+=dt
   const k=smoothstep(a.time,0,.44)
   f.eye.lerpVectors(a.eye,p.eye,k)
   f.yaw=a.yaw+delta(p.yaw,a.yaw)*k
   f.up=T.MathUtils.lerp(a.up,p.up,k)
   f.face()
   if(k===1)this.exit()
   return
  }
  if(!this.settled){
   const k=smoothstep(t,0,.50+.106*Math.abs(delta(item.yaw,p.yaw)))
   f.eye.lerpVectors(p.eye,item.eye,k)
   f.eye.y+=.05*sin(k*PI)
   if(f.drag||keys.has('ArrowLeft')||keys.has('ArrowRight')||keys.has('ArrowUp')||keys.has('ArrowDown'))this.steering=true
   if(!this.steering){
    f.yaw=p.yaw+delta(item.yaw,p.yaw)*k
    f.up=T.MathUtils.lerp(p.up,this.mode==='tea'?-.387:-.055,k)
   }
   this.settled=k===1;f.face()
  }
  const turn=+keys.has('ArrowRight')-+keys.has('ArrowLeft')
  const tilt=+keys.has('ArrowUp')-+keys.has('ArrowDown')
  if(turn||tilt){
   f.yaw+=turn*dt*1.22;f.up=clamp(f.up+tilt*dt,-1.33,1.46);f.face()
  }
  if(this.mode==='tea'&&t<6){
   this.cup.update(this.host.camera,t-.57,item.serving)
   if(!this.drank&&t>2.77){
    this.drank=true;this.host.emit('tea',{x:item.eye.x,n:-item.eye.z})
   }
   this.host.wake()
  }
 }
 prepare(){
  const {camera,scene}=this.host
  const {item,previous:p}=this
  if(!this.ball){
   this.ball=basketball();scene.add(this.ball)
   const panel=this.panel=document.createElement('section')
   panel.id='lifeCourt'
   panel.setAttribute('aria-label','投篮挑战')
   panel.innerHTML='<div><strong></strong><span></span></div><div class="lifeTrack"><i></i><b></b></div><p aria-live="polite"></p>'
   document.body.appendChild(panel)
   this.marker=panel.querySelector('b')
   this.target=panel.querySelector('i')
   this.result=panel.querySelector('p')
  }
  camera.fov=clamp(camera.fov,66,80)
  camera.updateProjectionMatrix()
  const d=item.distance
  const incline=atan2(item.point.y-p.eye.y,d)
  this.pitch=incline-.055
  this.center=.508+.193*sin(1.58*this.total+item.point.x*.5)
  this.margin=clamp(.152-d*.005-Math.min(this.streak,4)*.009,.069,.145)
  this.cursor=0
  this.ball.visible=true;this.panel.hidden=false
  this.panel.dataset.made=''
  this.panel.querySelector('strong').textContent=d.toFixed(1)+' m · '+(d>=6.75?'三分':'两分')
  this.panel.querySelector('span').textContent='连中 '+this.streak+' 球'
  this.target.style.left=(this.center-this.margin)*100+'%'
  this.target.style.width=this.margin*200+'%'
  this.marker.style.left='0%'
  this.result.textContent='指针进入绿色区域时出手'
  this.shot=null;this.done=false
  this.positionBall()
 }
 positionBall(){
  const {camera}=this.host
  const lens=Math.tan(camera.fov*PI/360)
  const depth=clamp(.35/(camera.aspect*lens),.76,1.3)
  const side=Math.min(.31,depth*camera.aspect*lens-.145)
  const v=this.ball.position
  v.set(side,-depth*lens*(camera.aspect<.86?.185:.315),-depth)
  v.applyQuaternion(camera.quaternion).add(camera.position)
  this.ball.rotation.set(.4,.47,-.17)
 }
 throwBall(){
  const {item,foot:f}=this
  f.yaw=item.yaw;f.up=this.pitch;f.face()
  this.error=(this.cursor-this.center)/this.margin
  // The release is just above eye height and in front of the player's face.
  const start=f.eye.clone().add(vec(.55*sin(f.yaw),.15,-.55*cos(f.yaw)))
  this.shot=new Shot(start,item.hoop,this.error)
  this.startBall=this.ball.position.clone()
  this.result.textContent='出手'
  this.lift=0
 }
 play(dt){
  const {foot:f,ball,item,shot,previous:p}=this
  if(!shot){
   // No 3D draw while waiting for the timing input. In particular, keep
   // the timing bar smooth on hardware with a low scene rendering rate.
   if(!this.settled){
    const k=smoothstep(this.elapsed,0,.39)
    f.yaw=p.yaw+delta(item.yaw,p.yaw)*k
    f.up=T.MathUtils.lerp(p.up,this.pitch,k);f.face()
    this.positionBall();this.settled=k===1
   }
   const t=Math.max(0,this.elapsed-.19)*(.79+.039*Math.min(5,this.streak))
   this.cursor=1-Math.abs(t%2-1)
   this.marker.style.left=(100*this.cursor).toFixed(2)+'%'
   return
  }
  if(this.lift<.14){
   this.lift+=dt
   this.ball.position.lerpVectors(this.startBall,shot.p,smoothstep(this.lift,0,.14))
  }else{
   shot.advance(dt)
   if(shot.made)flexNet(item.hoop,shot.time-shot.madeAt)
   ball.position.copy(shot.p)
   ball.rotation.x=.4+shot.time*9.3
   const h=shot.time/shot.targetTime
   f.up=this.pitch+.30*Math.sin(Math.min(1,h)*PI)-.087*smoothstep(h,.77,1.18)
   f.face()
   if(!this.done&&(shot.made||shot.landed||shot.time>shot.targetTime+.47))this.resolve()
   if(shot.time>shot.targetTime+1.23)this.exit()
  }
  this.host.wake()
 }
 resolve(){
  this.done=true;this.total++
  const {made,touched}=this.shot
  const {point:p,distance:d}=this.item
  const score=made?(d>=6.75?3:2):0
  this.streak=made?this.streak+1:0
  this.results.push(score)
  if(this.results.length>5)this.results.shift()
  this.panel.dataset.made=made?'yes':'no'
  this.panel.querySelector('span').textContent='连中 '+this.streak+' 球'
  const title=made?(touched?'进球':'空心入网')+' +'+score:this.error<0?'出手偏早':'出手偏晚'
  this.result.textContent=title+' · 近 '+this.results.length+' 投 '+this.results.filter(Boolean).length+' 中'
  this.host.emit('shoot',{score,x:p.x,n:-p.z})
 }
 exit(walkAway=false){
  if(!this.active){
   this.hideDetails()
   return
  }
  const {foot:f,previous:p}=this
  if(!walkAway)f.release()
  else f.drag=null
  f.eye.copy(p.eye);f.yaw=p.yaw;f.up=p.up
  this.host.camera.fov=p.fov;this.host.camera.updateProjectionMatrix()
  this.active=this.capture=this.settled=this.drank=this.steering=false
  this.cup?.putBack()
  if(this.ball)this.ball.visible=false
  if(this.panel)this.panel.hidden=true
  if(this.shot?.made)flexNet(this.item.hoop,null)
  this.shot=this.item=this.rising=this.mode=this.previous=null
  this.hideDetails()
  f.face();this.host.wake()
 }
 hideDetails(){
  for(const w of [...this.controls,...this.seats])w.root.visible=false
  this.detailKey='';this.pulse=null
 }
}
