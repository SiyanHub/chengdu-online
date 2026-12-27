// Local, deterministic pedestrian scenes. Only the baked paths and poses
// are active here. No global positions are needed by a public district.
import {Crowd} from './walkersRender.mjs'
import {along} from './walkersNav.mjs'
import {visits} from './visitorsPaths.mjs'
import {roles,visitorBody,wardrobe} from './visitorsWardrobe.mjs'
import {attention,gesture} from './visitorsPose.mjs'

const {abs,min,max,hypot,sin,cos,atan2,exp,PI}=Math
const clamp=(v,a=0,b=1)=>max(a,min(b,v))
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)}
const turn=(a,b)=>atan2(sin(b-a),cos(b-a))
function hash(v){
 v=Math.imul(v^(v>>>16),0x7feb352d)
 v=Math.imul(v^(v>>>15),0x846ca68b)
 return (v^(v>>>16))>>>0
}
const roll=p=>(p.rng=hash(p.rng+8513))/4294967296
const shift=(o,a,b,c)=>({x:o.x+a*.001,z:o.z+b*.001,y:o.y+c*.001})
function build(line,o){
 const points=[]
 let length=0
 for(let i=1;i<line.length;i+=3){
  const q=shift(o,line[i],line[i+1],line[i+2]),a=points.at(-1)
  const l=a?hypot(q.x-a.x,q.z-a.z):0
  if(a&&l<.0009)continue
  q.s=length+=l
  points.push(q)
 }
 for(let i=0;i<points.length;i++){
  const p=points[i],a=points[i-1]||p,b=points[i+1]||p
  let x=(b.x-p.x)/max(.001,b.s-p.s)+(p.x-a.x)/max(.001,p.s-a.s)
  let z=(b.z-p.z)/max(.001,b.s-p.s)+(p.z-a.z)/max(.001,p.s-a.s)
  const norm=max(.0001,hypot(x,z))
  p.dx=x/norm;p.dz=z/norm;p.l=p.r=null
 }
 return {length,points,width:0}
}
const mix=[0,1,5,6,3]
function anchored(name,g){
 const key=name==='stage'?'wuhou':name,data=visits[key]
 if(!data||g.children.length!==data.nodes||
    g.children.reduce((n,m)=>n+(m.geometry?.index?.count||0),0)!==data.indices)return null
 const origin=g.children[0].position,seeds=[]
 const bounds={x0:Infinity,z0:Infinity,y0:Infinity,x1:-Infinity,z1:-Infinity,y1:-Infinity}
 const post=(pos,opts)=>{
  const id=hash(data.indices+14713*seeds.length)
  let style=opts.style
  if(style==null){
   // Different silhouettes beside one another without changing a shop
   // attendant into a passer-by or putting a market tray on a walker.
   const occupied=new Set(seeds.filter(q=>distance(q,pos)<8.73).map(q=>q.style))
   style=mix[id%mix.length]
   for(let j=1;j<mix.length&&occupied.has(style);j++)style=mix[(id+j*3)%mix.length]
  }
  seeds.push({...pos,...opts,id,site:name,style})
  for(const k of ['x','y','z']){
   bounds[k+0]=min(bounds[k+0],pos[k])
   bounds[k+1]=max(bounds[k+1],pos[k])
  }
 }
 for(const [style,x,z,y,yaw]of data.stops)post(shift(origin,x,z,y),{style,yaw:yaw*.001})
 for(const l of data.paths){
  const route=build(l,origin)
  const n=max(1,Math.round(route.length/l[0]))
  // Each walker can stop at a shop and turn back. Adjacent sectors keep
  // separate end points so they never have to pass through one another.
  for(let i=0;i<n;i++){
   const low=i*route.length/n+.671,high=(i+1)*route.length/n-.671
   const q=hash(seeds.length*29127+data.nodes)
   const s=low+(.181+.638*q/4294967296)*(high-low),dir=q&1?1:-1
   const p=along(route,s)
   post(p,{route,low,high,s,dir,yaw:atan2(p.dx*dir,p.dz*dir)})
  }
 }
 return {g,seeds,...bounds}
}
function person(slot){
 const style=slot.style,walk=!!slot.route
 const route=slot.route||{length:0,width:0,points:[{...slot,s:0,l:null,r:null}]}
 const p={...slot,slot,route,rng:slot.id,gesture,stationary:!walk}
 const scale=([.984,.907,.951,.918,1,.929,.972][style])+.081*roll(p)
 const pace=(style===3?.701:style===1?.83:.922)+.391*roll(p)
 const delay=3.37+roll(p)*11.7
 return Object.assign(p,{scale,pace,width:.915+roll(p)*.162,s:slot.s||0,dir:slot.dir||1,
  side:0,age:0,seed:roll(p)*9.33,phase:roll(p),speed:walk?pace:0,look:0,pitch:0,greet:0,
  motion:walk?1:0,stride:clamp(1.093+.493*(pace-1),.93,1.33),
  linger:0,next:delay,waiting:0,turn:0,step:0,scan:0,power:0,
  colors:wardrobe(p.id,style),exposure:0,alpha:0,far:false,valid:true})
}
function distance(a,b){
 return hypot(a.x-b.x,a.z-b.z,a.y-b.y)
}
function room(host,p){
 const {foot,streets}=host,g=foot?.cache,{x,y,z}=p
 if(streets?.traffic?.overlaps(x,z,y,.82))return false
 if(!foot?.active||!g||abs(x-g.x)>g.span-.7||abs(z-g.z)>g.span-.7||abs(y-g.y)>2)return true
 // Recheck nearby objects streamed after baking: the player's latest
 // parked cars, shade trees and furnishings, including any new tea tables.
 if(foot.objects?.overlaps(x,z,y+.121,y+1.9,.665))return false
 const surface=g.floor(x,z,y-.106,y+.116)
 return !!surface&&surface.kind!==3&&surface.kind!==6&&g.clear(x,z,y,.32)
}
const ahead={}
function animate(p,host,people,locals,eye,dt){
 const dx=eye.x-p.x,dz=eye.z-p.z,range=hypot(dx,dz)
 const facing=atan2(dx,dz),fromPlayer=abs(eye.y-p.y)<2.92
 p.distance=hypot(dx,dz,p.y+.94-eye.y)
 p.age+=dt;p.scan-=dt
 if(p.scan<=0){
  p.valid=room(host,p)
  p.scan=.123+.047*roll(p)
 }
 let clear=1
 if(fromPlayer)clear=min(clear,smooth((range-.654)/.817))
 const look=turn(p.yaw,facing)
 p.glance=fromPlayer&&range<4.3&&abs(look)<1.04?look*.52*smooth((4.3-range)/2):0
 let slow=1
 function avoid(o,r,prior){
  const u=o.x-p.x,v=o.z-p.z,d2=u*u+v*v
  if(d2>5.84)return
  const d=Math.sqrt(d2)
  if(prior)clear=min(clear,smooth((d-r+.157)/.279))
  if(p.stationary)return
  const forward=(p.dx*u+p.dz*v)*p.dir
  if(forward<=0||abs(p.dz*u-p.dx*v)>r+.107)return
  slow=min(slow,clamp((forward-r-.16)/.982))
 }
 if(fromPlayer)avoid(eye,.86,false)
 for(const q of people)if(p!==q&&abs(p.y-q.y)<1.54&&q.alpha>.027)
  avoid(q,.868,!p.stationary&&(q.stationary||p.id>q.id))
 for(const q of locals)if(q.alpha>.021&&abs(q.y-p.y)<1.48)avoid(q,.872,true)
 if(!p.stationary){
  const roomLeft=p.dir>0?p.high-p.s:p.s-p.low
  p.linger=max(0,p.linger-dt)
  p.next-=dt
  p.waiting=slow<.28&&!p.linger?p.waiting+dt:0
  if(!p.linger&&(roomLeft<.102||p.waiting>1.08||!p.valid)){
   p.turn=1;p.linger=1.7+roll(p)*2.1;p.next=6+roll(p)*11;p.waiting=0
  }
  if(p.turn&&p.speed<.08){p.dir*=-1;p.turn=0;p.waiting=0}
  if(p.next<0&&!p.linger&&roomLeft>2.04){
   p.linger=2.3+roll(p)*4.1
   p.step=(roll(p)>.5?1:-1)*(.48+.694*roll(p))
   p.next=9+roll(p)*13
  }
  if(p.linger<.72||p.turn)p.step=0
  const heading=atan2(p.dx*p.dir,p.dz*p.dir)+p.step
  const delta=turn(p.yaw,heading)
  p.yaw+=clamp(delta*(1-exp(-dt*6.92)),-2.83*dt,2.83*dt)
  const pace=abs(delta)>.71||p.linger||p.turn?0:p.pace*min(slow,clamp(roomLeft*1.57,.217,1))
  p.speed+=clamp(pace-p.speed,-2.813*dt,1.627*dt)
  const s=clamp(p.s+p.speed*dt*p.dir,p.low,p.high)
  along(p.route,s,0,ahead)
  const advance=hypot(p.x-ahead.x,p.z-ahead.z)
  p.s=s;p.x=ahead.x;p.y=ahead.y;p.z=ahead.z;p.dx=ahead.dx;p.dz=ahead.dz
  p.phase=(p.phase+advance/(p.stride*p.scale))%1
  p.motion+=(smooth(advance/(dt*p.pace))-p.motion)*(1-exp(-dt*9.138))
 }
 attention(p,dt)
 // Any unexpected new blocker can only dissolve a visitor. Neither the
 // player's coordinates nor the model's navigation data are changed.
 const target=p.retiring||!p.valid?0:clear
 p.exposure+=clamp(target-p.exposure,-dt*3.92,dt*1.21)
 p.alpha=min(clear,smooth(p.exposure))
 return p
}
const empty=[]
class Visitors{
 constructor(host){
  this.host=host
  this.enabled=true
  this.people=[]
  this.moving=false
  this.models=new Map()
  const compact=typeof innerWidth==='number'&&innerWidth<760||
   typeof navigator!=='undefined'&&navigator.deviceMemory&&navigator.deviceMemory<=4
  this.compact=!!compact
  this.limit=compact?14:27
  this.radius=compact?59:82
  this.scan=0;this.age=0
  this.stats={count:0,near:0,draws:0,triangles:0,limit:this.limit,site:null}
 }
 clear(){
  for(const p of this.people)p.slot.actor=null
  this.people.length=0
  this.render?.hide()
  this.scan=0
  if(this.moving)this.host.wake()
  this.moving=false
  Object.assign(this.stats,{count:0,near:0,draws:0,triangles:0,site:null})
 }
 dispose(){
  this.clear()
  this.models.clear()
  const r=this.render
  if(!r)return
  r.actors.removeFromParent()
  for(const m of r.actors.children){m.geometry.dispose();m.dispose()}
  for(const mat of [r.shadow.material,r.material,r.depth,r.texture])mat.dispose()
  this.render=null
 }
 select(eye,locals){
  const {camera,places}=this.host
  const a=camera.matrixWorld.elements
  const candidates=[]
  for(const [name,g]of places.groups){
   if(!g.visible||!visits[name==='stage'?'wuhou':name])continue
   if(eye.y>g.children[0]?.position.y+137)continue
   if(this.models.get(name)?.g!==g)this.models.set(name,anchored(name,g))
   const b=this.models.get(name)
   if(!b||eye.y>b.y1+66||eye.y<b.y0-2||eye.x<b.x0-this.radius||eye.x>b.x1+this.radius||
      eye.z<b.z0-this.radius||eye.z>b.z1+this.radius)continue
   for(const slot of b.seeds){
    const p=slot.actor||slot,d=distance(p,eye)
    const span=eye.y-p.y>15?this.radius+9:this.radius
    if(d>span+(slot.actor?3:0)||eye.y>p.y+66||!slot.actor&&d<3.07)continue
    const front=-((p.x-eye.x)*a[8]+(p.y+.9-eye.y)*a[9]+(p.z-eye.z)*a[10])/max(.1,d)
    const score=d+14*(1-front)+(slot.actor?-8:0)+(p.style===2?-1.1:0)
    candidates.push({slot,score,d})
   }
  }
  for(const [k,b]of this.models)if(!b||places.groups.get(k)!==b.g)this.models.delete(k)
  candidates.sort((a,b)=>a.score-b.score)
  for(const person of this.people)person.retiring=true
  let chosen=0
  for(const {slot,d}of candidates){
   if(chosen>=this.limit)break
   if(!slot.actor){
    if(locals.some(q=>distance(q,slot)<2.27)||
      this.people.some(q=>distance(q,slot)<1.147)||!room(this.host,slot))continue
    // Reserve the slot while the old, lower priority person fades out.
    // Otherwise a full pool would ignore better candidates after a turn.
    if(this.people.length>=this.limit){chosen++;continue}
    const p=person(slot)
    p.distance=d
    this.people.push(p);slot.actor=p
   }
   slot.actor.retiring=false
   chosen++
  }
 }
 update(dt){
  const host=this.host,{camera,foot}=host,eye=camera.position
  const body=globalThis.document?.body?.classList
  if(!this.enabled||!this.render&&host.photoReady===false||foot?.pending||body?.contains('framing')||body?.contains('clean')){
   if(this.people.length||this.moving)this.clear()
   this.models.clear()
   return
  }
  dt=clamp(dt||.001,.0001,.091)
  this.age+=dt;this.scan-=dt
  const locals=host.streets?.walkers?.people||empty
  if(this.scan<=0||this.signature!==host.places.key){
   this.signature=host.places.key
   this.select(eye,locals)
   this.scan=this.people.length?.29:.37
  }
  if(!this.people.length&&!this.moving){
   if(this.stats.count)this.clear()
   return
  }
  for(let i=this.people.length-1;i>=0;i--){
   const p=this.people[i],g=host.places.groups.get(p.site)
   if(g?.visible&&g===this.models.get(p.site)?.g&&distance(p,eye)<this.radius+25){
    animate(p,host,this.people,locals,eye,dt)
    if(!p.retiring||p.exposure>.001)continue
   }
   p.slot.actor=null;this.people.splice(i,1)
  }
  if(!this.render){
   this.render=new Crowd(host.scene,this.limit,this.compact,visitorBody,roles.length)
   this.render.actors.name='院落访客'
   this.render.threshold=this.compact?10.7:16
  }
  const r=this.render
  r.render(this.people,camera)
  const near=r.batches.slice(0,roles.length).reduce((n,m)=>n+(m?.count||0),0)
  Object.assign(this.stats,r.info,{count:this.people.length,near,
   site:this.people[0]?.site||null})
  if(this.moving||r.actors.visible)host.wake()
  this.moving=r.actors.visible
 }
}
export function createVisitors(host){
 return new Visitors(host)
}
