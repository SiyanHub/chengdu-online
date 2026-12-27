import {metres} from './driveMap.mjs'

// One saved game destination can survive the transition from car to feet.
// This is intentionally a bearing, not a path through buildings and fences.
export class WalkBearing{
 constructor(guide){
  this.guide=guide
  const {host,el}=guide
  const ui=this.root=document.createElement('aside')
  ui.id='walkBearing'
  ui.className='glass'
  ui.hidden=true
  ui.innerHTML='<button title="打开地图" aria-label="查看步行目标"><i>'+host.icon('up')+'</i><span><b></b><small></small></span></button><button title="取消标记" aria-label="取消标记">'+host.icon('x')+'</button>'
  document.getElementById('walkMode').append(ui)
  const [open,close]=ui.querySelectorAll('button')
  this.needle=ui.querySelector('i')
  this.title=ui.querySelector('b')
  this.read=ui.querySelector('small')
  open.onclick=()=>guide.open()
  close.onclick=()=>this.set(null)
  const mark=this.link=document.createElement('button')
  mark.type='button';mark.hidden=true
  mark.dataset.mark=''
  mark.innerHTML=host.icon('nav')+'<span>步行指向这里</span>'
  el('.guideCommit').before(mark)
  mark.onclick=()=>{
   if(!guide.selected||!guide.play.foot.active||guide.drive.active)return
   if(guide.play.trip.active)guide.play.trip.clear()
   this.set(guide.selected)
   guide.remember(guide.selected)
   guide.close()
  }
 }
 show(){
  const g=this.guide
  this.link.hidden=!g.entry.choosing||!g.play.foot.active||!!g.play.life.active||!g.selected
 }
 event(type){
  const g=this.guide
  if(type==='enterCar'&&this.point){
   const point=this.point
   this.set(null)
   if(!g.play.trip.active&&g.distance(point)>22)g.nav.start(point)
  }else if(type==='leaveCar'&&g.nav.target&&g.nav.active&&!g.play.trip.active){
   this.set({...g.nav.target})
  }
 }
 set(point){
  this.point=point
  this.root.hidden=!point
  if(point){
   this.title.textContent=point.title
   this.tick()
  }
  this.guide.host.wake()
 }
 tick(){
  if(!this.point)return
  const {play}=this.guide,{foot,drive}=play
  if(!foot.active||drive.active||play.trip.active||play.rail?.active){this.set(null);return}
  const dx=this.point.x-foot.eye.x,dn=this.point.n+foot.eye.z
  const delta=Math.hypot(dx,dn)
  const angle=Math.round(180/Math.PI*(Math.atan2(dx,dn)-foot.yaw))
  const near=delta<6
  if(this.near!==near){
   this.near=near
   this.needle.innerHTML=this.guide.host.icon(near?'pin':'up')
  }
  const applied=near?0:angle
  if(this.applied!==applied){
   this.applied=applied
   this.needle.style.transform='rotate('+applied+'deg)'
  }
  const text=near?'已到标记处':'直线 '+metres(delta)+' · 留意通道'
  if(text!==this.read.textContent)this.read.textContent=text
 }
}
