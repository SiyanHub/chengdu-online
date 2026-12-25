import {Journal} from './journal.js'
import {Driving} from './drive.js'
import {StreetLife} from './life.js'
const $=id=>document.getElementById(id)
const free=()=>!document.body.classList.contains('clean')&&!document.querySelector('dialog[open]')&&$('inspect').hidden&&$('matches').hidden
const disabled=()=>document.activeElement?.matches('input,select,textarea,[contenteditable=true]')||document.querySelector('dialog[open]')
const dist=(point,foot)=>point?Math.hypot(point.x-foot.eye.x,point.z-foot.eye.z):0
export class Play{
 constructor(host){
  this.host=host
  this.foot=host.foot
  host.emit=(type,meta)=>this.emit(type,meta)
  this.events=[]
  this.drive=new Driving(host)
  this.life=new StreetLife(host)
  this.activeType='';this.last=0;this.action=null
  this.button=$('useNearby')
  this.button.onclick=()=>{this.use();this.button.blur()}
  $('bringCar').onclick=()=>{this.call();$('bringCar').blur()}
  window.addEventListener('keydown',e=>{
   if(disabled()||e.repeat||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||!this.foot.active)return
   if(e.code==='KeyF'){e.preventDefault();this.use()}
   if(e.code==='KeyV'){e.preventDefault();this.call()}
  })
  this.marker=$('usable')
  this.trip=new Journal(this)
 }
 get capture(){return !!(this.drive.active||this.life.capture)}
 emit(type,meta){
  if(type!=='drive'){
   this.events.push({type,...meta})
   if(this.events.length>50)this.events.shift()
  }
  this.trip?.signal(type,meta)
  this.last=0
 }
 call(){
  if(!this.foot.active||this.foot.pending||this.drive.active)return
  if(this.life.active)this.life.exit()
  this.host.dismiss()
  this.drive.call()
  this.update()
 }
 probe(){
  const d=this.drive,l=this.life,f=this.foot
  if(!f.active||f.pending)return null
  if(d.active)return {owner:d,...d.probe()}
  if(l.active)return {owner:l,...l.probe()}
  const candidates=[]
  const spec=this.trip?.probe()
  if(spec){
   if(spec?.priority)return {owner:this.trip,...spec}
   if(spec)candidates.push({owner:this.trip,...spec})
  }
  const a=d.probe(),b=l.probe()
  if(a)candidates.push({owner:d,...a})
  if(b)candidates.push({owner:l,...b})
  if(!candidates.length)return null
  if(candidates.length===1)return candidates[0]
  const rate=action=>{
   const p=action.point
   if(!p)return action.distance
   const delta=((p.x-f.eye.x)*Math.sin(f.yaw)-(p.z-f.eye.z)*Math.cos(f.yaw))/Math.max(dist(p,f),.001)
   return action.distance+1.53*(1-delta)
  }
  return candidates.sort((a,b)=>rate(a)-rate(b))[0]
 }
 use(){
  if(!this.foot.active||this.foot.pending||disabled())return
  const a=this.probe()
  if(!a){
   this.host.flash('走近车门、长椅、茶座或篮筐再试。按 V 可以叫车',2900)
   return
  }
  this.host.dismiss()
  this.foot.release()
  a.owner.use(a)
  this.update()
  this.host.wake()
 }
 update(){
  const a=this.action=this.probe()
  document.body.classList.toggle('driving',!!this.drive.active)
  document.body.classList.toggle('interacting',!!this.life.active)
  document.body.classList.toggle('onCourt',this.life.mode==='court')
  const show=!!(a&&free())
  this.button.hidden=!show
  $('bringCar').hidden=!!this.life.active
  if(!show){this.marker.hidden=true;return}
  const id=a.label+'-'+a.title
  if(id!==this.activeType){
   this.activeType=id
   $('useLabel').textContent=a.label
   $('useDetail').textContent=a.title
   this.button.setAttribute('aria-label',a.title+' · '+a.label)
  }
  this.button.classList.toggle('compact',this.drive.active&&this.drive.speed>5)
  this.project()
 }
 project(){
  const a=this.action
  this.marker.hidden=!(a?.point&&!this.button.hidden&&!this.life.active&&!this.drive.active&&free())
  if(this.marker.hidden)return
  const p=a.point.clone().project(this.host.camera)
  if(p.z>1||p.z<0||Math.abs(p.x)>.943||Math.abs(p.y)>.79){this.marker.hidden=true;return}
  this.marker.style.transform='translate('+Math.round((p.x+1)*innerWidth*.5)+'px,'+Math.round((1-p.y)*innerHeight*.5)+'px)'
 }
 tick(dt){
  if(this.trip.openNow)return true
  if(!this.foot.active||this.foot.pending)return false
  const d=this.drive
  if(d.active)d.tick(dt)
  else this.life.tick(dt)
  this.trip.tick(dt)
  const now=performance.now()
  if(now-this.last>=84||d.active!==document.body.classList.contains('driving')||this.life.active!==document.body.classList.contains('interacting')){
   this.last=now
   this.update()
  }else if(this.foot.drag||this.foot.keys.size)this.project()
  return d.active||this.life.active
 }
 escape(){
  if(!this.foot.active||!free())return false
  if(this.drive.active)this.drive.exit()
  else if(this.life.active)this.life.exit()
  else return false
  this.update()
  return true
 }
 reset(){
  this.trip?.clear()
  if(this.drive.active)this.drive.exit()
  this.life.exit()
  this.action=null;this.last=0;this.activeType=''
  this.button.hidden=this.marker.hidden=true
  document.body.classList.remove('driving','interacting','onCourt')
 }
}