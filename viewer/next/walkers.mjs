import {Vector3} from 'three'
import {arcade,gateX,gateZ} from './walkerFrame.mjs'
import {StreetFlow} from './walkersFlow.mjs'

const compass=['北','东北','东','东南','南','西南','西','西北']
const relative=['正前方','右前方','右手边','右后方','背后','左后方','左手边','左前方']
function greeting(host,p){
 const {foot,places,streets}=host
 const eye=foot.eye
 let best
 function near(name,x,z,r,tip){
  const d=Math.hypot(x-eye.x,z-eye.z)
  if(d<r&&(!best||d<best.d))best={d,name,x,z,tip}
 }
 // Aim the advice at the currently loaded furniture, including any new
 // landmark tables. Bearings are from the player, distances are air-line.
 for(const site of places.groups.values())if(site.visible){
  for(const m of site.children)if(m.visible&&m.userData.place?.teaSeats){
   for(const [x,n] of m.userData.place.teaSeats)near('茶摊',x,-n,64,'前头有盖碗茶，坐下歇一哈嘛。')
  }
 }
 if(places.groups.get('east')?.visible&&p.route.kind==='station'){
  const side=p.x<gateX?-1:1
  const a=-22.22*Math.PI/180
  near(side<0?'西广场进站口':'东广场进站口',gateX+side*217*Math.cos(a),gateZ-side*217*Math.sin(a),300,'进站口就在前面，慢走！')
 }
 if((host.lantern||places.groups.get('wuhou')?.visible)&&!best){
  const x=arcade?1467:0,z=arcade?-1442:0
  near('汉昭烈庙大门',x-1573.96,z+1409.24,95,'红墙中间这道门，就是汉昭烈庙的大门。')
  near('锦里南门',x-1515,z+1400.53,85,'看那排红灯笼，锦里南门就在这儿。')
  near('刘备殿',x-1568.82,z+1299.96,47,'走到大殿跟前，记得抬头看看匾额。')
  near('诸葛亮殿',x-1566.14,z+1243.48,57,'到诸葛亮殿了，屋脊上的双龙看见没？')
 }
 if(!arcade&&places.groups.get('ifsmall')?.visible&&p.route.kind==='plaza')
  near('爬墙熊猫',1422.1,268.4,146,'抬头看，熊猫在外墙上。')
 if(!best)for(const q of streets.streetLife?.source||[]){
  if(q.k===12||q.k===14||q.k===19)
   near(q.k===12?'候车亭':q.k===14?'街边长椅':'休息亭',q.x,q.z,39,'有地方坐，歇一哈再走嘛。')
 }
 if(!best)return ['你好哇，慢慢逛！','今天过得咋样？','你好，耍开心点！'][p.id%3]
 const a=Math.atan2(best.x-eye.x,eye.z-best.z)
 if(best.name==='茶摊'&&best.d<7.5){
  const where=relative[(Math.round((a-foot.yaw)*4/Math.PI)%8+8)%8]
  return '茶摊在'+where+'，坐下喝碗茶嘛。'
 }
 if(best.d<7.5)return best.tip
 const dir=compass[(Math.round(a*4/Math.PI)+8)%8]
 return '你好哇！'+best.name+'在'+dir+'边，直线约 '+Math.round(best.d)+' 米。'
}

// Ambient visitors are never collision bodies. Walking, greeting and
// yielding can only change the visitor, never the player's path or camera.
export class Walkers {
 constructor(host,{enabled=true}={}){
  this.host=host
  host.streets.walkers=this
  this._enabled=enabled
  this.people=[]
  this.viewPoint=new Vector3()
  this.elapsed=0
  this.nextGreeting=0
 }
 get enabled(){return this._enabled}
 set enabled(on){
  this._enabled=!!on
  if(!this._enabled)this.reset()
  this.host.wake()
 }
 reset(){
  this.people.length=0
  this.elapsed=this.nextGreeting=0
  this.runtime?.reset()
 }
 tick(dt,drive){
  // EarlyFrames temporarily replaces every custom vertex shader. Wait
  // until the clothing and rig can be drawn together before fading in.
  if(!this._enabled||(!this.runtime&&this.host.photoReady===false))return
  this.elapsed+=dt
  this.runtime??=new StreetFlow(this.host,this.people)
  this.runtime.tick(dt,drive)
 }
 probe(){
  if(!this._enabled||this.elapsed<this.nextGreeting)return null
  const {foot}=this.host
  if(!foot.active||foot.pending||!foot.cache)return null
  const x=foot.eye.x,z=foot.eye.z,ux=Math.sin(foot.yaw),uz=-Math.cos(foot.yaw)
  let best,score=Infinity
  for(const person of this.people){
   if(person.alpha<.9||person.retiring||Math.abs(person.y-foot.floor)>.56)continue
   const dx=person.x-x,dz=person.z-z,r=Math.hypot(dx,dz)
   if(r>2.74||r<.52)continue
   const dot=(dx*ux+dz*uz)/r,rank=r+(1-dot)*3
   if(dot<.774||rank>=score)continue
   const point=person.marker??=new Vector3(person.x,person.y+1.39*person.scale,person.z)
   const ndc=this.viewPoint.copy(point).project(this.host.camera)
   if(ndc.z<0||ndc.z>1||Math.abs(ndc.x)>.79||Math.abs(ndc.y)>.74)continue
   // Keep walls, railings and vehicles between two people meaningful.
   let clear=true
   for(let a=.2/r;a<.94;a+=.155/r){
    const px=x+a*dx,pz=z+a*dz,y=foot.floor+a*(person.y-foot.floor)
    if(!foot.cache.clear(px,pz,y,.126)||foot.objects.overlaps(px,pz,y+.44,y+1.77,.13)||
       this.host.streets.traffic?.overlaps(px,pz,y,.12)){
     clear=false;break
    }
   }
   if(!clear)continue
   best={title:'路人',label:'打招呼',distance:r,point,person}
   score=rank
  }
  return best
 }
 use({person}){
  if(!this._enabled||!this.people.includes(person)||this.elapsed<this.nextGreeting)return
  this.nextGreeting=this.elapsed+3.1
  person.greet=2.92
  this.host.flash(greeting(this.host,person),3210)
  this.host.emit('greet',{x:person.x,n:-person.z})
  this.host.wake()
 }
}
