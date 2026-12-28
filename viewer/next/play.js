import {Traffic} from './traffic.mjs'
import {Walkers} from './walkers.mjs'
import {createVisitors} from './visitors.mjs'
import {Journal} from './journal.js'
import {Driving} from './drive.js'
import {StreetLife} from './life.js'
import {WingWatch} from './wingWatch.mjs'
import {Poems} from './poems.mjs'
import {TeaTable} from './teaTable.mjs'
const $=id=>document.getElementById(id)
const free=()=>!document.body.classList.contains('clean')&&!document.querySelector('dialog[open]')&&$('inspect').hidden&&$('matches').hidden
const disabled=()=>document.activeElement?.matches('input,select,textarea,[contenteditable=true]')||document.querySelector('dialog[open]')
const dist=(point,foot)=>point?Math.hypot(point.x-foot.eye.x,point.z-foot.eye.z):0
export class Play{
 constructor(host){
  this.host=host
  this.foot=host.foot
  this.rail=host.rail
  this.bus=host.bus
  host.emit=(type,meta)=>this.emit(type,meta)
  this.events=[]
  this.drive=new Driving(host)
  this.navigator=host.makeNavigator?.(this.drive)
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
  this.cab=host.makeCab?.(this)
  this.table=new TeaTable(this)
  this.wings=new WingWatch(this)
  this.poems=new Poems(this)
  this.walkers=new Walkers(host,{enabled:false})
  this.visitors=createVisitors(host)
  this.traffic=new Traffic(host)
  this.activity={traffic:true,walkers:true}
  const p=new URLSearchParams(location.search)
  for(const name of ['traffic','walkers']){
   const checkbox=$(name),key='cd.motion.'+name
   let value=matchMedia('(prefers-reduced-motion: reduce)').matches?'0':'1'
   try{value=localStorage.getItem(key)??value}catch{}
   if(p.has('qa'))value='0'
   if(p.has(name))value=p.get(name)
   this.activity[name]=value!=='0'
   if(!checkbox)continue
   checkbox.checked=this.activity[name]
   checkbox.addEventListener('change',()=>{
    this.activity[name]=checkbox.checked
    try{localStorage.setItem(key,checkbox.checked?'1':'0')}catch{}
    this.syncStreet()
    host.wake()
   })
  }
  this.syncStreet()
 }
 updateVisitors(dt){
  const id=this.trip.active?.id
  this.visitors.enabled=this.activity.walkers&&id!=='photo'&&id!=='drive'&&!this.rail?.active&&!this.bus?.active&&$('streets')?.checked!==false
  if(!document.hidden&&!document.querySelector('dialog[open]'))this.visitors.update(dt)
 }
 syncStreet(){
  const id=this.trip.active?.id
  const on=this.foot.active&&!this.rail?.active&&!this.bus?.active&&!document.body.classList.contains('clean')&&id!=='photo'&&id!=='drive'&&$('streets')?.checked!==false
  const traffic=on&&id!=='cab'&&this.activity.traffic,walkers=on&&this.activity.walkers
  if(this.traffic.enabled!==traffic){
   this.traffic.enabled=traffic
   if(!traffic)this.traffic.clear()
  }
  if(this.walkers.enabled!==walkers)this.walkers.enabled=walkers
 }
 get capture(){return !!(this.drive.active||this.life.capture||this.rail?.capture||this.bus?.capture)}
 emit(type,meta){
  if(type==='enterCar'||type==='leaveCar')this.navigation?.bearing.event(type)
  if(type!=='drive'){
   this.events.push({type,...meta})
   if(this.events.length>50)this.events.shift()
  }
  this.trip?.signal(type,meta)
  this.last=0
 }
 call(){
  if(!this.foot.active||this.foot.pending||this.drive.active||this.rail?.active||this.bus?.active)return
  if(this.life.active)this.life.exit()
  this.host.dismiss()
  if(this.cab?.returning())return
  this.drive.call()
  this.update()
 }
 probe(){
  const d=this.drive,l=this.life,f=this.foot
  if(!f.active||f.pending)return null
  if(d.active){
   const stop=this.cab?.probe()
   return stop?{owner:this.cab,...stop}:{owner:d,...d.probe()}
  }
  if(l.active)return {owner:l,...l.probe()}
  const train=this.rail?.probe()
  if(train)return {owner:this.rail,...train}
  if(this.rail?.active)return null
  const bus=this.bus?.probe?.(this.trip.active)
  if(bus)return {owner:this.bus,...bus}
  if(this.bus?.active)return null
  const verse=this.poems.probe()
  if(verse)return {owner:this.poems,...verse}
  const watch=this.wings.probe()
  if(watch)return {owner:this.wings,...watch}
  const candidates=[]
  const spec=this.trip?.probe()
  if(spec){
   if(spec?.priority)return {owner:this.trip,...spec}
   if(spec)candidates.push({owner:this.trip,...spec})
  }
  const a=d.probe(),b=l.probe()
  if(a)candidates.push({owner:d,...a})
  if(b)candidates.push({owner:l,...b})
  if(!candidates.length){
   const greeting=this.walkers.probe()
   return greeting?{owner:this.walkers,...greeting}:null
  }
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
   if(this.rail?.active||this.bus?.active)return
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
  this.table.update()
  const a=this.action=this.probe()
  document.body.classList.toggle('driving',!!this.drive.active)
  document.body.classList.toggle('interacting',!!this.life.active)
  document.body.classList.toggle('onCourt',this.life.mode==='court')
  const show=!!(a&&free())
  this.button.hidden=!show
  $('bringCar').hidden=!!(this.life.active||this.rail?.active||this.bus?.active)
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
  if(this.poems.openNow)return true
  if(this.wings.openNow){this.wings.tick(dt);return true}
  if(this.trip.openNow||this.navigation?.openNow||this.table.openNow)return true
  if(!this.foot.active||this.foot.pending)return false
  const d=this.drive
  this.bus?.tick?.(dt)
  if(this.rail?.active)this.rail.tick(dt)
  else if(d.active)d.tick(dt)
  else if(!this.bus?.active)this.life.tick(dt)
  this.navigator?.tick(dt)
  this.navigation?.tick()
  this.syncStreet()
  if(this.traffic.enabled)this.traffic.tick(dt,d)
  if(this.walkers.enabled)this.walkers.tick(dt,d)
  this.trip.tick(dt)
  const now=performance.now()
  if(now-this.last>=84||d.active!==document.body.classList.contains('driving')||this.life.active!==document.body.classList.contains('interacting')){
   this.last=now
   this.update()
  }else if(this.foot.drag||this.foot.keys.size)this.project()
  return d.active||this.life.active||this.rail?.active||this.bus?.active
 }
 escape(){
  if(!this.foot.active||!free())return false
  if(this.rail?.active)this.rail.exit()
  else if(this.bus?.active)this.bus.exit()
  else if(this.drive.active)this.drive.exit()
  else if(this.life.active)this.life.exit()
  else return false
  this.update()
  return true
 }
 reset(){
  this.navigation?.close()
  if(this.navigation){
   this.navigation.entry.pending=null
   if(this.navigation.bearing.point)this.navigation.bearing.set(null)
  }
  if(this.navigator?.state)this.navigation.stop()
  this.wings.close()
  this.poems.close()
  this.table.reset()
  this.walkers.reset()
  this.traffic.clear()
  this.bus?.reset?.()
  if(this.rail?.active)this.rail.exit()
  this.trip?.clear()
  if(this.drive.active)this.drive.exit()
  this.life.exit()
  this.action=null;this.last=0;this.activeType=''
  this.button.hidden=this.marker.hidden=true
  document.body.classList.remove('driving','interacting','onCourt')
 }
}
