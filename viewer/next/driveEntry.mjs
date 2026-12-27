// Pick a start in the same east / north frame as the 3D world. Use the
// detailed street mesh for the final pose and actual car collision tests.
import {DriveWorld} from './driveWorld.mjs'
import {groundLevel} from './navigator.mjs'
import {roadCar} from './driveFleet.mjs'
import {landings} from './landings.mjs'
import {metres} from './driveMap.mjs'

const {min,max,hypot,sin,cos,atan2,PI,abs}=Math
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
  const prefer=task.road
  const world=new DriveWorld(h)
  const {x,z}=foot.eye,y=foot.floor
  const start=groundLevel(h,prefer.x,prefer.n)+prefer.deck
  const edge=hypot(prefer.x-x,prefer.n+z)
  if(edge>12||abs(start-y)>2){
   h.flash('落点与道路之间有遮挡，已移到空地。可到路边按 V 叫车',3800)
   return
  }
  world.refresh(x,z,y,true)
  const road=world.roadAt(prefer.x,-prefer.n,start)
  const seed=.74231
  if(road){
   const {half,a,b,one,lanes}=road
   const dir=one||((a*sin(foot.yaw)-b*cos(foot.yaw))>=0?1:-1)
   const w=(2*half-.47)/lanes
   // Right-hand traffic. Choose the lane with the least conflict, verify
   // wheel support, body clearance and at least one usable door.
   for(const s of one?[one]:[dir,-dir]){
    const inner=one?(lanes%2?0:-.5*w):lanes<=1?0:lanes%2?w:.5*w
    const outer=lanes<=1?0:half-.235-w*.5
    for(const shift of new Set([inner,outer])){
     const lateral=s*clamp(shift,1.3-half,half-1.3)
     for(const step of [0,3,-3,6,-6,9,-9,12,-12]){
      const px=road.x+a*s*step-b*lateral,pz=road.z+b*s*step+a*lateral
      const car=roadCar('street-start',px,groundLevel(h,px,-pz)+prefer.deck,pz,atan2(b*s,a*s),seed)
      if(hypot(px-x,pz-z)>15||!world.settle(car,true)||car.ground!==5)continue
      const door=world.door(car)
      if(!door)continue
      drive.garage.park(car)
      h.streets.refreshCars(h.aim,h.camera)
      foot.eye.set(door.x,foot.eye.y-foot.floor+door.y,door.z)
      foot.floor=door.y
      foot.yaw=atan2(car.x-door.x,door.z-car.z)
      foot.build(door.x,door.z);foot.face()
      if(drive.use({key:car.key})){
       play.update()
       return
      }
      // If the final live check fails, leave a usable parked car and feet.
      h.flash('车辆已停在路边，走到车门附近按 F 上车')
      return
     }
    }
   }
  }
  if(drive.call()&&drive.use()){play.update();return}
  h.flash('此处车道被占用。已在街道落地，靠近路边可按 V 叫车',3600)
  play.update()
 }
}
