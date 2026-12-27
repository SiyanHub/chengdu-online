import * as T from 'three'
import {castFirst} from './picking.mjs'
import {cityEngine} from './engine.mjs'
const {max,min,hypot,sin,cos,atan2}=Math
const clamp=T.MathUtils.clamp
const $=id=>document.getElementById(id)
export let originKey=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE?'':'0_-1:52440'
export function setRoutes(key,options){
 if(typeof key!=='string'||options.length!==3||options.some(o=>o.points.length<3))throw Error('无效的路线')
 originKey=key
 rides.splice(0,rides.length,...options)
}
const start=[-586.876,-3095.15,6.5]
export const rides=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE?[]:[
 {title:'玉林东路',name:'直行停靠',turn:0,points:[start,[-571,-3094.7,6.5],[-551,-3094.1,6.8],[-532,-3093.6,6.2]]},
 {title:'玉林北街',name:'路口左转',turn:-1,points:[start,[-567,-3094.62,6.2],[-558.12,-3085.31,6.7],[-559.47,-3049.33,6.4],[-561.2,-3013,6.2]]},
 {title:'玉林五巷',name:'右转穿巷',turn:1,points:[start,[-566,-3094.56,6.4],[-557.6,-3103,6.9],[-557,-3158.55,6.8],[-556.1,-3214,6.9],[-555.31,-3252.33,6.45]]}
]
const dist=(a,b)=>hypot(a[0]-b[0],a[1]-b[1])
function segment(cur,a,b){
 const dx=b[0]-a[0],dn=b[1]-a[1]
 const v=clamp(((cur[0]-a[0])*dx+(cur[1]-a[1])*dn)/max(1.e-16,dx*dx+dn*dn),0,1)
 return dist(cur,[a[0]+dx*v,a[1]+dn*v])
}
// Match the pure Rust implementation in file-only preview mode.
export function fallback(state,gates,prev,cur,kmh,dt){
 const last=gates.length-1
 let [next,wait,off,far,near,travel,time]=state
 if(next>last)return state
 dt=clamp(dt,0,.12)
 const d=dist(prev,cur)
 if(d>.72+42*dt)return [next,0,1,far,near,travel,time]
 if(!next&&dist(gates[0],prev)>gates[0][2]&&dist(gates[0],cur)>gates[0][2])return [0,wait,1,far,dist(gates[0],cur),travel,time]
 travel+=d
 if(travel>.075)time+=dt
 if(next<last&&segment(gates[next],prev,cur)<=gates[next][2])next++
 const g=gates[next]
 near=dist(g,cur);far=dist(gates[last],cur)
 off=+(segment(cur,gates[max(0,next-1)],g)>g[2]+7.4)
 if(next===last&&near<=g[2]&&Math.abs(kmh)<=1.5){
  wait+=dt
  if(wait>=.95)next++
 }else wait=0
 return [next,wait,off,far,near,travel,time]
}
export class Run{
 constructor(gates,kernel=cityEngine()){
  this.points=gates;this.api=kernel?.cd_ride_clear?kernel:null
  this.state=[0,0,0,0,0,0,0]
  this.prev=gates[0]
  const a=this.api
  if(a){
   a.cd_ride_clear()
   for(const [i,p]of gates.entries())if(a.cd_ride_gate(...p)!==i+1)throw Error('路线坐标无效')
  }
 }
 advance(x,n,kmh,dt){
  const a=this.api,v=this.prev
  if(a){
   const ptr=a.cd_ride_step(v[0],v[1],x,n,kmh,dt)
   this.state=Array.from(new Float64Array(a.memory.buffer,ptr,7))
  }else this.state=fallback(this.state,this.points,v,[x,n],kmh,dt)
  this.prev=[x,n]
  return this.state
 }
}
const pathFor=plan=>{
 const list=plan.points.map(([x,n])=>new T.Vector3(x,0,-n))
 if(plan.turn){
  const dir=plan.turn
  const fillet=[[-562.32,3094.45],[-559.55,3094.35+dir*1.9],[-558.15,3094.35+dir*4.46]]
  list.splice(2,0,...fillet.map(([x,z])=>new T.Vector3(x,0,z)))
 }
 return new T.CatmullRomCurve3(list)
}
export const metres=p=>Math.round(pathFor(p).getLength())
// Paint a temporary guide in world space. Use triangle heights so the guide
// follows the actual road grade. These markers are hidden outside a challenge.
export class Guidance{
 constructor(host,i){
  this.host=host;this.plan=rides[i];this.run=new Run(this.plan.points)
  this.paths=[];this.index=0;this.last='';this.driven=0;this.seconds=0
  this.make()
 }
 make(){
  const plan=this.plan,curve=pathFor(plan),len=curve.getLength(),samples=Math.floor(len/3.88)
  const ray=new T.Raycaster(),street=[]
  for(const g of this.host.streets.loaded.values())if(g.visible)
   for(const m of g.children)if(m.visible&&m.name!=='Markings')street.push(m)
  const down=new T.Vector3(0,-1,0)
  const ground=(x,z)=>{
   const base=this.host.ht(x,-z)
   ray.set(new T.Vector3(x,base+4,z),down)
   const h=castFirst(ray,street,{floor:true})
   return h&&h.distance<7?h.point.y:base+.14
  }
  this.len=len
  const pos=[],colors=[],boundaries=[]
  const mint=new T.Color(0x67f5dd),warm=new T.Color(0xffad60),cap=new T.Color(0xffeee1)
  let shade=mint
  const triangle=(p1,p2,p3)=>{
   pos.push(...p1,...p2,...p3)
   for(let k=0;k<3;k++)colors.push(shade.r,shade.g,shade.b)
  }
  const quad=(a,b,c,d)=>{triangle(a,b,c);triangle(c,d,a)}
  const piece=(t,parking)=>{
   const p=curve.getPointAt(t),v=curve.getTangentAt(t)
   const cx=p.x,cz=p.z
   const h=ground(cx,cz)
   function q(x,y,dy=0){return [cx+x*v.x-y*v.z,h+.089+dy,cz+x*v.z+y*v.x]}
   if(!parking){
    shade=mint
    for(const side of [-1,1])quad(q(.47,0),q(-.11,side*.562),q(-.397,side*.562),q(.189,0))
    boundaries.push([cx,-cz,pos.length/3])
   }else{
    // A shallow landing rectangle plus stop bars that stay visible from
    // both the overhead camera and the driver's seat.
    shade=warm
    for(const y of [-1.54,1.54])quad(q(-3.7,y-.072),q(3.7,y-.072),q(3.7,y+.072),q(-3.7,y+.072))
    for(const x of [-3.7,3.7])quad(q(x-.086,-1.54),q(x+.086,-1.54),q(x+.086,1.54),q(x-.086,1.54))
    shade=cap
    for(const x of [-3.08,3.08])for(const y of [-1.04,-.35,.35,1.04])quad(q(x-.09,y-.2),q(x+.09,y-.2),q(x+.09,y+.2),q(x-.09,y+.2))
   }
  }
  for(let i=1;i<samples;i++)if(i*len/samples<len-4.5)piece(i/samples,false)
  piece(1,true)
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  g.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  const m=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,transparent:true,opacity:.91,depthWrite:false,toneMapped:false,fog:false,polygonOffset:true,polygonOffsetUnits:-3,polygonOffsetFactor:-3})
  this.mesh=new T.Mesh(g,m);this.mesh.name='游玩 · 驾驶指引'
  this.host.scene.add(this.mesh)
  this.boundaries=boundaries
  this.gates=plan.points.map(([x,n])=>new T.Vector3(x,ground(x,-n)+2.23,-n))
  this.host.wake()
 }
 update(driver,dt){
  const car=driver.car,idx=this.plan.points.length-1
  if(!car)return
  const [next,dwell,off,far,near,travel,time]=this.run.advance(car.x,-car.z,driver.speed,dt)
  this.index=next;this.seconds=time;this.driven=travel
  if(next>idx){this.complete=true;return}
  const host=this.host
  const park=next===idx&&near<this.plan.points[idx][2]
  const turn=this.plan.turn
  let hint,small
  if(off){
   hint='回到路线';small='朝标记方向行驶'
  }else if(park){
   hint=dwell?'保持停稳':'停车入位'
   small=dwell?'即将到站':'按住手刹'
  }else if(next===idx&&near<18){
   hint='前方停靠';small='缓慢刹车'
  }else if(turn&&next<3){
   hint=turn===1?'路口右转':'路口左转';small='低速转向'
  }else{
   hint='沿箭头直行';small=next===idx?'驶向停车区':'前往下一标记'
  }
  const pin=$('roadPin')
  const p=this.gates[next].clone().project(host.camera)
  pin.hidden=!!(this.complete||park)
  if(!pin.hidden){
   const visible=p.z<1&&p.z>0&&Math.abs(p.x)<.86&&Math.abs(p.y)<.7
   const lead=this.gates[next],cr=host.camera.position
   const delta=atan2(lead.x-cr.x,cr.z-lead.z)-host.foot.yaw
   const side=sin(delta)<0?-1:1
   const sx=visible?(1+p.x)*innerWidth/2:innerWidth/2+side*innerWidth*.33
   const sy=visible?(1-p.y)*innerHeight/2:innerHeight*.475
   pin.style.transform='translate('+Math.round(sx)+'px,'+Math.round(sy)+'px) translate(-50%,-100%)'
   const desc=visible?(next===idx?'停靠':''):(side>0?'向右':'向左')
   const name=(desc?desc+' · ':'')+Math.round(near)+' m'
   if(pin.textContent!==name)pin.textContent=name
   pin.classList.toggle('last',next===idx)
  }
  for(let h=0;h<this.boundaries.length;h++){
   const [x,n,first]=this.boundaries[h]
   if((x-car.x)**2+(n+car.z)**2<2.9**2){this.mesh.geometry.setDrawRange(first,Infinity);this.visited=h+1}
  }
  this.meter=park?.953+.047*min(1,dwell/.95):clamp((this.visited||0)/(this.boundaries.length+1),.01,.94)
  this.hint=hint;this.desc=small+' · '+Math.ceil(far)+' 米'
  if(park)this.desc=dwell?'保持 '+max(0,.95-dwell).toFixed(1)+' 秒':'在橙色区域内停稳'
 }
 remove(){
  $('roadPin').hidden=true
  this.mesh.removeFromParent();this.mesh.geometry.dispose();this.mesh.material.dispose();this.host.wake()
 }
}