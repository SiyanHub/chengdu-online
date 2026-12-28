import {Vector3} from 'three'
import {readPoems} from './poemTrail.mjs'
import {LeafTrail} from './poemLeaves.mjs'
import {PoemBook} from './poemBook.mjs'
const key='cd.poems.walk.v1'
const ids=['gate','stream','hall','brush','shrine','stone','pine','desk']
export class Poems{
 constructor(play){
  this.play=play
  this.host=play.host
  this.foot=play.foot
  this.collected=new Set()
  try{
   const saved=JSON.parse(localStorage.getItem(key))
   if(saved&&Array.isArray(saved.ids)){
    this.collected=new Set(saved.ids.filter(id=>ids.includes(id)))
    this.sealed=!!(saved.sealed===true&&this.all)
   }
  }catch{}
 }
 get count(){return this.collected.size}
 get all(){return this.count===ids.length}
 get openNow(){return !!this.book?.open}
 has(s){return this.collected.has(s.id)}
 // Practising again leaves the completed scroll in storage.
 replay(){
  if(!this.sealed||!this.all)return
  this.close()
  this.rehearsing=true
  this.collected.clear()
  this.sealed=false
  this.play.trip.start('poems')
 }
 canRead(q){return this.all&&this.sealed&&(q.id==='desk'||q.id==='gate')}
 save(){
  if(this.rehearsing&&!this.sealed)return
  try{localStorage.setItem(key,JSON.stringify({ids:[...this.collected],sealed:!!this.sealed}));this.ephemeral=false}
  catch{this.ephemeral=true}
 }
 take(q){this.collected.add(q.id);this.save()}
 finish(){
  if(!this.all||this.sealed)return
  this.sealed=true;this.rehearsing=false;this.save()
  this.leaves?.hide()
  this.host.emit('poems',{count:this.count})
 }
 get next(){
  return this.trail?.stops.find(s=>!this.has(s))||this.trail?.stops.at(-1)
 }
 get active(){return this.play.trip.active?.id==='poems'&&!this.play.trip.finished}
 load(){
  if(!this.host.poemPose)return
  const g=this.host.places.groups.get('caotang')
  if(!g?.visible)return
  if(this.group!==g){
   this.group=g
   const data=g.children.find(m=>m.userData.place?.caotangGame)?.userData.place.caotangGame
   this.trail=readPoems(data)
  }
  return this.trail
 }
 near(){
  const f=this.foot
  if(!this.load()||f.pending||!f.active)return
  let best,distance=Infinity
  for(const q of this.trail.stops){
   const [x,n,h]=q.stand,dist=Math.hypot(f.eye.x-x,f.eye.z+n)
   const radius=q.id==='desk'?1.75:2.72
   if(dist>=distance||dist>radius||Math.abs(f.floor-h)>1.02)continue
   distance=dist;best=q
  }
  return best
 }
 probe(){
  if(this.openNow)return
  const q=this.near()
  if(!q)return
  const done=this.has(q),desk=q.id==='desk'&&this.all||this.canRead(q)
  if(this.active&&done&&!desk)return
  const label=desk?(this.sealed?'翻看长卷':'在书案拓印'):done?'重读诗句':'接下一句'
  const [x,n,h]=q.stand,a=q.yaw*Math.PI/180
  const point=new Vector3(x+Math.sin(a)*1.46,h+1.37,-n-Math.cos(a)*1.46)
  return {label,title:q.name,distance:Math.hypot(this.foot.eye.x-x,this.foot.eye.z+n),point,stop:q}
 }
 use(){
  const q=this.probe()?.stop
  if(!q)return
  if(!this.book)this.book=new PoemBook(this)
  this.leaves?.hide()
  this.book.show(q)
  if(this.canRead(q)&&this.active&&!this.play.trip.stamps.poems)this.play.trip.complete('八笺合卷')
 }
 tick(){
  const j=this.play.trip,f=this.foot
  const paint=(a,b)=>j.paint(a,b,this.count/8)
  if(!f.active||f.pending||this.openNow)return this.leaves?.hide()
  if(this.play.drive.active||this.play.life.active||this.play.bus?.active||this.play.rail?.active){
   this.leaves?.hide()
   paint('返回草堂步行','离开当前互动，继续拾句');return
  }
  if(document.body.classList.contains('clean'))return this.leaves?.hide()
  const trail=this.load()
  if(!trail){
   this.leaves?.hide()
   const [x,n]=this.host.poemPose,far=Math.hypot(f.eye.x-x,f.eye.z+n)>370
   paint(far?'回到杜甫草堂':'正在展开诗笺',far?'点重试回到正门':'沿金叶小径走到正门');return
  }
  const q=this.next,a=this.near(),isThere=a===q
  if(!this.leaves)this.leaves=new LeafTrail(this.host)
  const r=this.leaves.follow(trail,q,[f.eye.x,-f.eye.z,f.floor],this.host.engine?.(),isThere)
  if(!r)return
  const label=this.all?(this.sealed?'翻看长卷':'书案拓印'):q.name
  if(a&&(!this.has(a)||a.id==='desk'&&this.all||this.canRead(a))){
   paint(a.name+'　'+this.count+'/8',this.all?(this.sealed?'按 F 翻开长卷':'按 F 拓印成卷'):'按 F 或点「接下一句」');return
  }
  paint(label+'　'+this.count+'/8',r.far?'离小径较远 · 可点重试回到正门':r.hint+'　'+r.distance+' m　·　沿金叶前行')
 }
 close(){
  this.book?.close()
  this.leaves?.remove();this.leaves=null
  this.group=null
 }
}
