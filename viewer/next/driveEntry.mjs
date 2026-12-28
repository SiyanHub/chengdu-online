// Pick a start in the same east / north frame as the 3D world. Use the
// detailed street mesh for the final pose and actual car collision tests.
import {boardAtRoad} from './streetCar.mjs'
import {groundLevel} from './navigator.mjs'
import {landings} from './landings.mjs'
import {metres} from './driveMap.mjs'

const {min,max,hypot,sin,cos,atan2,PI}=Math
const clamp=(v,a,b)=>min(b,max(a,v))
const deg=180/PI
const forward=(road,heading)=>road.heading+(!(road.flags&16)&&cos(heading-road.heading)<0?PI:0)
const tip='选一处街道或建筑，步行或驾车出发'

export class DriveEntry{
 constructor(guide){
  this.guide=guide
  const {host,el}=guide
  const b=document.createElement('button')
  b.type='button'
  b.id='streetPlan'
  b.title='地图选点  N'
  b.innerHTML=host.icon('map')+'地图<kbd>N</kbd>'
  b.onclick=()=>guide.open()
  document.getElementById('cancelDrop').before(b)
  const fromWalk=document.createElement('button')
  fromWalk.type='button'
  fromWalk.id='walkPlan'
  fromWalk.title='换个位置  N'
  fromWalk.setAttribute('aria-label','地图选点')
  fromWalk.innerHTML=host.icon('map')
  fromWalk.onclick=()=>guide.open()
  document.getElementById('walkLink').before(fromWalk)
  const walk=this.walk=document.createElement('button')
  walk.type='button'
  walk.dataset.onFoot=''
  walk.innerHTML=host.icon('foot')+'在此步行'
  walk.onclick=()=>this.enter(false)
  el('[data-begin]').before(walk)
 }
 open(){
  const g=this.guide
  const {host:h,drive,el}=g
  const foot=g.play.foot
  this.choosing=!drive.active
  g.span=0
  g.dialog.classList.toggle('mapStart',this.choosing)
  this.walk.hidden=!this.choosing
  el('#driveGuideTitle').textContent=this.choosing?'从哪里出发':'开车去哪儿'
  el('[data-center]').title=this.choosing?'回到当前位置':'回到车辆'
  el('[data-center]').setAttribute('aria-label',el('[data-center]').title)
  if(!this.choosing)return
  this.heading=foot.active?foot.yaw:atan2(h.aim.x-h.camera.position.x,h.camera.position.z-h.aim.z)
  const pos=foot.active?foot.eye:h.aim
  const centre={x:pos.x,n:-pos.z}
  const safe=g.inside(centre)
  this.origin={x:safe?centre.x:0,z:safe?-centre.n:0,u:sin(this.heading),v:-cos(this.heading)}
  if(!foot.active)g.span=clamp(h.camera.position.distanceTo(h.aim)*1.6,1250,185000)
 }
 show(){
  const g=this.guide
  const {el,selected:p}=g
  if(!this.choosing)return
  const btn=el('[data-begin]')
  this.walk.disabled=!p||g.computing
  this.link=p?g.map.roadPoint(p):null
  let note=g.play.trip.active?'切换位置将退出当前任务，已得印章会保留':''
  if(!p){
   el('.guidePick strong').textContent='点地图或搜索地点'
   el('.guidePick small').textContent=tip
  }else if(this.link){
   el('.guidePick small').textContent=this.link.dist>14?'最近车道距离约 '+metres(this.link.dist):this.link.deck>2.5?'可从高架车道出发':'附近可驾车出发'
  }else{
   el('.guidePick small').textContent=g.map.graph?'附近没有可用车道':'正在确认道路'
  }
  btn.disabled=!this.link||g.computing
  el('[data-begin] span').textContent='驾车出发'
  g.notice(note)
 }
 enter(driving){
  const g=this.guide
  const {host:h,selected:p}=g
  if(!this.choosing||!p||!g.openNow||g.computing||driving&&!this.link)return
  const road=this.link
  const entry=g.index.entries.find(a=>a.id===p.id&&hypot(p.x-a.x,p.n-a.n)<2)
  const pose=entry&&landings[p.id]
  let spawn
  if(driving){
   const yaw=forward(road,this.heading)
   spawn=[road.x,road.n,yaw*deg,3.5,road.deck,68]
  }else if(pose)spawn=pose.slice()
  else{
   let {x,n,deck}=p
   let yaw=this.heading
   if(road&&road.dist<=min(9,road.width*.5+2)){
    yaw=forward(road,yaw)
    const side=(x-road.x)*cos(yaw)-(n-road.n)*sin(yaw)<0?-1:1
    const curb=(road.deck>2.5?max(0,road.width*.5-.91):road.width*.5+1.2)*side
    x=road.x+curb*cos(yaw);n=road.n-curb*sin(yaw);deck=road.deck
   }else if(road&&road.dist<64&&p.origin!=='pin'&&p.icon!=='road'){
    // A named building point is frequently at the centre of its roof.
    // Use the near roadside unless there is an authored walk-in pose.
    const dir=atan2(x-road.x,n-road.n)
    const curb=min(road.dist,road.width*.5+1.3)
    x=road.x+curb*sin(dir);n=road.n+curb*cos(dir);yaw=dir;deck=road.deck
   }
   spawn=[x,n,yaw*deg,4,deck,innerWidth<innerHeight?73:68]
  }
  g.remember(p)
  g.close()
  h.cancel()
  document.body.classList.remove('clean')
  h.travel(spawn,p.title)
  // go() may first end a previous outing. Arm only *after* that reset.
  this.pending=driving?{road,p}:null
  h.wake()
 }
 tick(){
  const task=this.pending
  if(!task)return
  const g=this.guide
  const {play,drive,host:h}=g
  const {foot}=play
  if(foot.pending||!foot.active)return
  this.pending=null
  if(drive.active||play.life.active||play.rail?.active||play.trip.active)return
  boardAtRoad(play,task.road,(x,n)=>groundLevel(h,x,n))
 }
}
