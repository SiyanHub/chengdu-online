// Primary roads are projected from the same OSM ways as the street meshes.
// Only a short local strip is drawn, at the height of the active carriageway.
import * as T from 'three'
import {castFirst} from './picking.mjs'
import {originKey} from './ride.mjs'
import {Obstacles} from './solids.mjs'
import {worldMeshes,WalkGrid,hitPrism} from './walknet.mjs'

const {abs,min,max,sin,cos,hypot,ceil,floor,round}=Math
const clamp=T.MathUtils.clamp
const dist=(a,b)=>hypot(b.x-a.x,b.n-a.n)
const mix=(a,b,t)=>a+(b-a)*t
const lerp=(a,b,t)=>({x:mix(a.x,b.x,t),n:mix(a.n,b.n,t),deck:mix(a.deck,b.deck,t)})
const ROAD_ERRORS={
 '-1':'本地路网没有载入，请确认全城版资源完整',
 '-2':'车辆未在可通行路面，请开回附近道路重试',
 '-3':'目的地附近没有可驶入的道路，请改选临近街道',
 '-4':'道路没有连通，或受单行和限转影响，请换一个落点',
 '-5':'目的地坐标不可用，请重新选择'
}

// The city-wide flying camera samples a 128 m DEM. At street level the
// ground and road meshes use 32 m triangles, whose height can differ by
// several metres even in the centre. Sample the original grid directly
// (ground.py mesh and terrain.py sample) when the fine tile is resident.
export function groundLevel(host,x,n){
 const i=round(x/4096),j=round(n/4096)
 const land=host.tiles.tiles.get(i+'_'+j)?.land?.children[0]
 const data=land?.geometry.attributes.position.array
 if(data?.length!==129*129*3||data[0]!==-2048||data[2]!==-2048||data[3]!==-2016)
  return host.ht(x,n)
 const col=clamp((x-i*4096+2048)/32,0,128),row=clamp((j*4096-n+2048)/32,0,128)
 const a=min(127,floor(col)),b=min(127,floor(row)),u=col-a,v=row-b
 const k=(a+b*129)*3+1
 const l=data[k],r=data[k+3],m=data[k+387],h=data[k+390]
 return u+v<=1?l+(r-l)*u+(m-l)*v:h+(m-h)*(1-u)+(r-h)*(1-v)
}

function laneOffset(flags,width){
 const lanes=flags>>8
 if(lanes<=1)return 0
 const lane=(width-.47)/lanes
 // Use a right-hand through lane on two-way roads, and avoid the edge
 // nearest parked vehicles on one-way streets. An elevated road with a
 // separate median busway has better clearance in an outer lane.
 const inner=(flags&16)&&(!(flags&32)||lanes===2)
 const shift=inner?(lanes%2?0:-lane*.5):lane*(lanes%2?1:.5)
 const limit=max(0,width*.5-1.38)
 return clamp(shift,-limit,limit)
}

function unit(a,b){
 const l=max(.001,dist(a,b))
 return {x:(b.x-a.x)/l,n:(b.n-a.n)/l}
}
function move(p,v,d){
 return {x:p.x+v.x*d,n:p.n+v.n*d,deck:p.deck}
}
function join(a,b){
 const p=lerp(a.end,b.start,.5)
 const cross=a.v.x*b.v.n-a.v.n*b.v.x
 if(abs(cross)<.14)return p
 const t=((b.start.x-a.end.x)*b.v.n-(b.start.n-a.end.n)*b.v.x)/cross
 // Limit offset-line mitres at near U-turns and lane merges.
 if(abs(t)>min(5.3,.45*dist(a.start,a.end),.45*dist(b.start,b.end)))return p
 const q=move(a.end,a.v,t)
 q.deck=p.deck
 return q
}

function turnName(angle){
 if(abs(angle)>150)return 'uturn'
 if(abs(angle)<49)return angle>0?'slightRight':'slightLeft'
 return angle>0?'right':'left'
}

// The worker returns two centreline samples at each junction. Intersect
// the offset lanes there, then fit a short tangent curve entirely inside
// the local road widths. Keep the original road names for turn prompts.
export function routeGeometry(rows,names,height,car){
 const parts=[]
 let initial=null
 for(let i=0;i+15<rows.length;i+=8){
  const a={x:rows[i],n:rows[i+1],deck:rows[i+2]}
  const b={x:rows[i+8],n:rows[i+9],deck:rows[i+10]}
  if(rows[i+11]<=rows[i+3]+.009||dist(a,b)<.025)continue
  const v=unit(a,b),flags=rows[i+4],width=rows[i+5]
  const r={x:v.n,n:-v.x}
  let side=laneOffset(flags,width)
  if(car){
   if(!parts.length&&(flags&16)&&(flags>>8)>=2){
    // Keep a driver already on a divided highway in the current lane
    // instead of instructing an immediate lane change across a ramp.
    const lanes=flags>>8,pitch=(width-.47)/lanes
    const across=(car.x-a.x)*r.x+(-car.z-a.n)*r.n
    const lane=clamp(round((lanes-1)*.5+across/pitch),0,lanes-1)
    initial={side:(lane-(lanes-1)*.5)*pitch,lanes}
   }
   if(!(flags&16)||(flags>>8)!==initial?.lanes||abs(rows[i+7])>22)initial=null
   if(initial){
    // Stay in the selected lane on departure. A raised central strip may
    // become a segregated bus platform, so move towards the through lane
    // well upstream instead of following its narrowing left-hand edge.
    const merge=(flags&32)&&initial.lanes>=3?T.MathUtils.smoothstep(rows[i+3],32,151):0
    side=clamp(mix(initial.side,side,merge),1.36-width*.5,width*.5-1.36)
   }
  }
  parts.push({start:move(a,r,side),end:move(b,r,side),v,width,side,
   flags,road:names[rows[i+6]]||'',angle:rows[i+7]})
 }
 if(!parts.length){
  const [x,n,deck]=rows
  return {points:[{x,n,deck,y:height(x,n)+deck,width:rows[5],s:0,road:names[rows[6]]||''}],turns:[],total:0}
 }
 const nodes=[parts[0].start]
 for(let i=1;i<parts.length;i++)nodes.push(join(parts[i-1],parts[i]))
 nodes.push(parts.at(-1).end)
 const points=[],turns=[]
 let total=0
 function append(point,road){
  const prev=points.at(-1)
  const gap=prev?dist(prev,point):0
  if(prev&&gap<.03)return
  total+=gap
  const {x,n,deck}=point
  points.push({x,n,deck,y:height(x,n)+deck,s:total,width:road.width,road:road.road,flags:road.flags,side:road.side})
 }
 function instruction(angle,part){
  if(abs(angle)<22)return
  const last=turns.at(-1)
  const road=part.road
  // Multiple very short links frequently describe a single turn into a
  // ramp. Describe the actual change of heading instead of counting twice.
  if(last&&total-last.s<18&&last.angle*angle>0){
   last.angle=clamp(last.angle+angle,-180,180)
   last.turn=turnName(last.angle)
   if(road)last.road=road
  }else{
   turns.push({s:total,angle,turn:turnName(angle),road})
  }
 }
 append(nodes[0],parts[0])
 instruction(parts[0].angle,parts[0])
 for(let i=1;i<parts.length;i++){
  const prev=nodes[i-1],p=nodes[i],next=nodes[i+1]
  const before=parts[i-1],after=parts[i]
  const a=dist(prev,p),b=dist(p,next)
  const av=unit(prev,p),bv=unit(p,next)
  const angle=Math.acos(clamp(av.x*bv.x+av.n*bv.n,-1,1))
  const radius=clamp(.48*(before.width+after.width),6.5,12)
  const cut=min(.45*a,.45*b,radius*Math.tan(angle*.5),13)
  if(cut<.35||angle<.13||angle>2.78){
   append(p,after)
   instruction(after.angle,after)
   continue
  }
  const l=lerp(p,prev,cut/a),r=lerp(p,next,cut/b)
  const count=2*ceil(cut/1.18)
  for(let k=0;k<=count;k++){
   const t=k/count
   append(lerp(lerp(l,p,t),lerp(p,r,t),t),k<count/2?before:after)
   if(k===count/2)instruction(after.angle,after)
  }
 }
 append(nodes.at(-1),parts.at(-1))
 return {points,turns,total}
}

function segment(points,s){
 let left=0,right=points.length-1
 while(right-left>1){
  const k=left+((right-left)>>1)
  if(points[k].s<=s)left=k
  else right=k
 }
 return left
}

function at(points,s){
 const i=segment(points,s),a=points[i]
 const b=points[i+1]||a
 const p=lerp(a,b,clamp((s-a.s)/max(.001,b.s-a.s),0,1))
 p.y=mix(a.y,b.y,clamp((s-a.s)/max(.001,b.s-a.s),0,1))
 return p
}

function project(host,points,s,car){
 const start=segment(points,s-53),end=segment(points,s+102)
 let hit=null,best=Infinity
 for(let i=start;i<=end;i++){
  const a=points[i],b=points[i+1]||a
  const length=max(.01,b.s-a.s)
  const v=unit(a,b)
  const t=clamp(((car.x-a.x)*v.x+(-car.z-a.n)*v.n)/length,0,1)
  const x=mix(a.x,b.x,t),n=mix(a.n,b.n,t),y=groundLevel(host,x,n)+mix(a.deck,b.deck,t)
  const d=hypot(car.x-x,car.z+n),dy=abs(car.y-y),q=mix(a.s,b.s,t)
  const facing=v.x*car.u-v.n*car.v
  const score=d+2.7*dy+.009*abs(q-s)+1.8*(1-facing)
  if(score>=best)continue
  best=score
  hit={s:q,d,dy,facing,width:a.width,road:a.road}
 }
 return hit
}

// A road can be topologically connected yet have a lamp, trunk or building
// corner in a rendered lane. Sweep only the next few blocks through the
// loaded collision meshes, and ease the line away from such obstacles.
// This does not disable any actual collision volume or adjust the car.
function clearLane(host,path,start,end){
 const {points,total}=path
 const ref=path.reference
 const from=max(0,start-14),to=min(total,end+14)
 const {arch,canopy,streets,tiles,sport}=host
 const centre=at(ref,(from+to)*.5)
 const fixed={lamps:streets.lamps,park:streets.park,fleet:{vehicles:new Map()}}
 const props=new Obstacles({arch,canopy,streets:fixed},centre.x,-centre.n,(to-from)*.5+10)
 const avoid=[]
 let grid,edge=-1
 function solid(x,z,h,r){
  if(props.overlaps(x,z,h+.26,h+1.76,r))return true
  if(!grid?.count)return false
  const {X,Y,Z,low,high,kind}=grid.data
  const left=max(0,floor((x-r-grid.offsetX)*grid.inv))
  const right=min(grid.n-1,floor((x+r-grid.offsetX)*grid.inv))
  const bottom=max(0,floor((z-r-grid.offsetZ)*grid.inv))
  const top=min(grid.n-1,floor((z+r-grid.offsetZ)*grid.inv))
  for(let j=bottom;j<=top;j++)for(let i=left;i<=right;i++){
   const cell=grid.cells[j*grid.n+i]
   if(!cell)continue
   for(const index of cell){
    if(!kind[index]||high[index]<h+.27||low[index]>h+1.77)continue
    const a=3*index,b=a+1,c=a+2
    if(hitPrism(X[a]-x,Y[a],Z[a]-z,X[b]-x,Y[b],Z[b]-z,X[c]-x,Y[c],Z[c]-z,h+.27,h+1.77,r))return true
   }
  }
  return false
 }
 for(let s=from;s<=to;s+=1.1){
  if(s<3.5)continue
  const meta=ref[segment(ref,s)]
  if(s>edge){
   const p=at(ref,min(to,s+30))
   const meshes=worldMeshes(tiles,streets,sport,p.x,-p.n,40)
    .filter(([,kind])=>kind===3||kind===4||kind===6)
   grid=new WalkGrid(meshes,p.x,groundLevel(host,p.x,p.n)+p.deck,-p.n,36,8,9)
   edge=s+60
  }
  const p=at(ref,s),y=groundLevel(host,p.x,p.n)+p.deck
  if(!solid(p.x,-p.n,y,1.21))continue
  const v=unit(at(ref,s-1),at(ref,min(total,s+1)))
  const side=meta.side||0
  const edgeRoom=meta.width*.5-1.08
  const left=meta.flags&16?edgeRoom+side:min(edgeRoom+side,max(1.,side+.35))
  const right=edgeRoom-side
  let shift=0
  for(const r of [1.29,1.077]){
   for(let i=1;i<=8&&!shift;i++)for(const sign of [-1,1]){
    const amount=min(sign>0?right:left,.31*i)
    if(amount<.14)continue
    const d=sign*amount
    if(solid(p.x+v.n*d,-p.n+v.x*d,y,r))continue
    shift=d
    break
   }
   if(shift)break
  }
  if(shift)avoid.push({s,shift})
 }
 if(!avoid.length)return
 const begin=segment(points,start)+1,last=segment(points,end)
 const indexes=new Set()
 for(let i=begin;i<=last;i++)indexes.add(points[i].s)
 for(const {s} of avoid)for(let k=-14;k<=14;k+=2){
  const q=round((s+k)*2)*.5
  if(q>start&&q<end&&q>0&&q<total)indexes.add(q)
 }
 const patch=[]
 for(const s of [...indexes].sort((a,b)=>a-b)){
  if(s-(patch.at(-1)?.s??points[begin-1].s)<.065||points[last+1].s-s<.065)continue
  let moveBy=0
  for(const {s:q,shift}of avoid){
   const d=shift*(1-T.MathUtils.smoothstep(abs(q-s),3.6,13.8))
   if(abs(d)>abs(moveBy))moveBy=d
  }
  const meta=ref[segment(ref,s)],p=at(ref,s)
  const v=unit(at(ref,max(0,s-1.25)),at(ref,min(total,s+1.25)))
  p.x+=v.n*moveBy;p.n-=v.x*moveBy
  p.y=groundLevel(host,p.x,p.n)+p.deck
  patch.push({...meta,...p,s})
 }
 points.splice(begin,last-begin+1,...patch)
}

// Build a single mesh for the next two short blocks. Re-use surveyed road
// heights as the search window for rendered street triangles, avoiding a
// ray cast from the sky that might hit a completely different overpass.
class Ribbon{
 constructor(host,path){
  this.host=host;this.path=path
  this.ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,2.8)
  this.samples=new Map()
  this.material=new T.MeshBasicMaterial({
   side:T.DoubleSide,transparent:true,depthWrite:false,vertexColors:true,
   toneMapped:false,fog:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2
  })
  this.material.userData.drivePreview=true
  this.mesh=new T.Mesh(new T.BufferGeometry(),this.material)
  this.mesh.name='驾驶导航 · 道路指引'
  host.scene.add(this.mesh)
 }
 sample(s){
  const {points,total}=this.path
  const u=clamp(s,0,total)
  if(this.samples.has(u))return this.samples.get(u)
  const p=at(points,u)
  const a=at(points,max(0,u-.84)),b=at(points,min(total,u+.84))
  const v=unit(a,b)
  p.dx=v.x;p.dn=v.n
  p.y=groundLevel(this.host,p.x,p.n)+p.deck
  const i=round(p.x/4096),j=round(p.n/4096)
  const street=this.host.streets.loaded.get(i+'_'+j)
  if(street?.visible&&street.children[0]){
   this.ray.ray.origin.set(p.x,p.y+1.35,-p.n)
   const hit=castFirst(this.ray,[street.children[0]],{floor:true})
   if(hit)p.y=hit.point.y
  }
  this.samples.set(u,p)
  return p
 }
 build(progress){
  const {total,turns}=this.path
  const start=max(0,floor((progress-8)/6)*6),end=min(total,start+192)
  if(this.token!==this.host.streets.token)this.samples.clear()
  else for(const s of this.samples.keys())if(s<start||s>end)this.samples.delete(s)
  const pos=[],tint=[],cuts=[]
  const color=k=>new T.Color(k).toArray()
  const mint=color(0x30f2cb),white=color(0xf0fffd),orange=color(0xff9839)
  const dark=color(0x034c51),shadow=color(0x153943)
  const tri=(a,b,c,rgb,alpha)=>{
   pos.push(...a,...b,...c)
   for(let i=0;i<3;i++)tint.push(...rgb,alpha)
  }
  const quad=(a,b,c,d,rgb,alpha)=>{
   tri(a,b,c,rgb,alpha)
   tri(c,d,a,rgb,alpha)
  }
  const point=(p,w,h=.066,u=0)=>[p.x+w*p.dn+u*p.dx,p.y+h,-p.n+w*p.dx-u*p.dn]
  let a=this.sample(start)
  const turnsNear=turns.filter(t=>t.s>start-13&&t.s<end+18)
  for(let s=start;s<end;s+=3){
   const b=this.sample(min(s+3,end))
   const fade=clamp((end-s)/29,.1,1)
   const corner=turnsNear.some(t=>s>=t.s-13&&s<=t.s+5)||s>total-17
   const ink=corner?orange:mint
   const line=(width,rgb,opacity,up)=>quad(point(a,-width,up),point(a,width,up),point(b,width,up),point(b,-width,up),rgb,opacity*fade)
   if(s<total-3.5){
    line(.196,dark,.48,.061)
    line(.109,ink,.86,.068)
    if(s%6===0){
     // Open arrowheads preserve the road markings and show travel direction.
     const arrow=(scale,y,rgb,opacity)=>{
      for(const side of [-1,1]){
       const v=side*scale
       quad(point(a,0,y,.8*scale),point(a,v*.72,y,-.21*scale),
            point(a,v*.72,y,-.58*scale),point(a,0,y,.36*scale),rgb,opacity*fade)
      }
     }
     arrow(1.08,.079,shadow,.89)
     arrow(.94,.083,ink,1)
     arrow(.61,.09,white,.96)
    }
   }
   cuts.push([s,pos.length/3])
   a=b
  }
  if(end===total){
   const p=this.sample(total)
   const radius=clamp(this.path.points.at(-1).width*.28,1.15,1.67)
   const ring=(r,stroke,col,up)=>{
    const q=(i,d)=>point(p,d*cos(i*Math.PI/24),up,d*sin(i*Math.PI/24))
    for(let i=0;i<48;i++)quad(q(i,r),q(i+1,r),q(i+1,r-stroke),q(i,r-stroke),col,1)
   }
   ring(radius+.05,.31,shadow,.084)
   ring(radius,.19,orange,.091)
   ring(radius-.37,.073,white,.094)
   for(const sign of [-1,1])for(const k of [-1,0,1]){
    const side=(k+.47*sign)*.32
    quad(point(p,side-.16,.11,.32*sign),point(p,side+.16,.11,.32*sign),
     point(p,side+.16,.11,0),point(p,side-.16,.11,0),k?white:orange,.98)
   }
  }
  const mesh=this.mesh,g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  g.setAttribute('color',new T.Float32BufferAttribute(tint,4))
  mesh.geometry.dispose()
  mesh.geometry=g
  this.cuts=cuts
  this.base=progress
  this.token=this.host.streets.token
 }
 update(progress){
  if(!this.cuts||abs(this.base-progress)>35||this.token!==this.host.streets.token)this.build(progress)
  let skip=0
  for(const [s,end]of this.cuts){
   if(s>=progress-2.1)break
   skip=end
  }
  this.mesh.geometry.setDrawRange(skip,Infinity)
 }
 dispose(){
  this.mesh.removeFromParent()
  this.mesh.geometry.dispose();this.material.dispose()
 }
}

export class Navigator {
 constructor(host,driver){
  this.host=host
  this.driver=driver
  this.serial=0
  this.route=[]
  this.state=null
  this.retired=new WeakMap()
  this.visible=new T.Vector3()
 }
 get pending(){return this.state?.status==='loading'||this.state?.status==='rerouting'}
 get active(){return !!this.state&&this.state.status!=='error'}
 // Reserve just the short approach occupied by the player's route.
 // This applies only to procedural *stationary traffic* in street tiles.
 // Player parking slots, landmark parking, live cars and the mission car
 // never participate. No source attributes or collision flags are changed.
 corridor(){
  const {total,points}=this.path,{host}=this
  const horizon=min(total,this.progress+275)
  if(points.length>1&&horizon>this.checked+.1){
   clearLane(host,this.path,this.checked,horizon)
   this.checked=horizon
  }
  const start=max(0,this.progress-10),end=min(total+1,this.progress+362)
  const lanes=new Map()
  function reserve(p){
   p.y=groundLevel(host,p.x,p.n)+p.deck
   // Include the footprint of a bus, plus the player's car.
   for(let i=floor((p.x-9)/18);i<=floor((p.x+9)/18);i++)
    for(let j=floor((-p.n-9)/18);j<=floor((-p.n+9)/18);j++){
     const key=i*32768+j
     let list=lanes.get(key)
     if(!list)lanes.set(key,list=[])
     list.push(p)
    }
  }
  for(let s=start;s<=end;s+=1.39)reserve(at(points,s))
  // At a brief curb stop, reserve the next few seconds of the same lane
  // before the player can see parked scenery beyond the current endpoint.
  if(end>=total&&this.path.departure)
   for(const p of this.path.departure)reserve({...p})
  // Allow room to brake or reroute after missing a turn. Apply the
  // extension only to traffic aligned with the incoming lane.
  for(const turn of this.path.turns){
   if(abs(turn.angle)<40||turn.s<max(17,start)||turn.s>end)continue
   const a=at(points,turn.s-16),b=at(points,turn.s-10),v=unit(a,b)
   for(let s=10;s<=106;s+=2){
    const p=move(b,v,s)
    p.incoming=v
    reserve(p)
   }
  }
  this.lanes=lanes
  this.anchor=this.progress
  host.streets.navigation=this
 }
 reserved(buffer,i,x,y,z,key){
  if(key===originKey)return false
  const hidden=this.retired.get(buffer)
  const poses=this.lanes?.get(floor(x/18)*32768+floor(z/18))
  if(!poses&&!hidden?.has(i))return false
  const {camera,streets}=this.host
  const d=(x-camera.position.x)**2+(z-camera.position.z)**2
  if(hidden?.has(i)){
   // On cancel or arrival, never respawn into the player, a car the
   // player left behind, a moving vehicle or the nearby field of view.
   if(d<183**2)return true
   for(const car of streets.garage.moved.values())if((x-car.x)**2+(z-car.z)**2<110&&abs(y-car.y)<2.7)return true
   if(streets.traffic?.overlaps(x,z,y,6.6))return true
   hidden.delete(i)
  }
  if(!poses)return false
  const u=cos(buffer[i+3]),v=sin(buffer[i+3]),kind=buffer[i+4]
  const half=kind===1?4.8:kind===2?8.2:6.4,span=kind===1?2.21:2.55
  for(const p of poses){
   if(abs(p.y-y)>1.55)continue
   if(p.incoming&&u*p.incoming.x-v*p.incoming.n<.952)continue
   const dx=p.x-x,dz=-p.n-z
   if(abs(dx*u+dz*v)>half||abs(dz*u-dx*v)>span)continue
   // A reroute should not make a nearby on-screen vehicle vanish.
   if(d<64**2){
    const point=this.visible.set(x,y+1,z).project(camera)
    if(point.z>0&&point.z<1&&abs(point.x)<1.08&&abs(point.y)<1.08){
     const rect=document.getElementById('driveGuide')?.getBoundingClientRect()
     const sx=(point.x+1)*innerWidth*.5,sy=(1-point.y)*innerHeight*.5
     if(!rect||sx<rect.left+18||sx>rect.right-18||sy<rect.top+18||sy>rect.bottom-18)return false
    }
   }
   let set=this.retired.get(buffer)
   if(!set)this.retired.set(buffer,set=new Set())
   set.add(i)
   return true
  }
  return false
 }
 worker(){
  if(this.thread)return this.thread
  const thread=new Worker(new URL('./navigatorWorker.mjs',document.baseURI),{type:'module',name:'成都 · 驾驶导航'})
  thread.onmessage=({data})=>{
   if(data.map){
    const job=this.mapJob
    this.mapJob=null
    if(data.error){
     this.cachedMap=null
     job?.reject(Error(ROAD_ERRORS['-1']))
    }else job?.resolve(data.map)
    return
   }
   if(data.id!==this.waiting?.id)return
   const job=this.waiting
   this.waiting=null
   job.resolve(data)
  }
  thread.onerror=()=>{
   if(this.thread!==thread)return
   this.waiting?.resolve({error:-1})
   this.waiting=null
   if(this.mapJob){
    this.mapJob.reject(Error(ROAD_ERRORS['-1']))
    this.mapJob=this.cachedMap=null
   }
   thread.terminate()
   this.thread=null
  }
  this.thread=thread
  return thread
 }
 // Lazily expose a read-only drawing cache. The map and all subsequent
 // route requests share the same worker, network and local data transfer.
 map(){
  if(!this.cachedMap){
   const worker=this.worker()
   this.cachedMap=new Promise((resolve,reject)=>{
    this.mapJob={resolve,reject}
    worker.postMessage({map:true})
   })
  }
  return this.cachedMap
 }
 clear(){
  this.serial++
  this.waiting?.resolve(null)
  this.waiting=null
  this.paint?.dispose()
  this.paint=this.path=this.state=this.target=this.lanes=null
  this.route=[]
  this.host.wake()
 }
 start(target){
  return this.plan(target,false)
 }
 async plan(target,reroute){
  const {host,driver}=this
  const car=driver.car
  if(!driver.active||!car||!target)return false
  const {x,n}=target
  const title=String(target.title||'目的地')
  const initial=reroute?this.state:null
  this.clear()
  this.target={...target,title}
  const id=this.serial
  const level=Number.isFinite(target.deck)?target.deck:Number.isFinite(target.y)?target.y-groundLevel(host,x,n):NaN
  const query=[car.x,-car.z,car.y-groundLevel(host,car.x,-car.z),car.u,-car.v,x,n,level]
  this.state={
   title,status:reroute?'rerouting':'loading',message:reroute?'已偏离，重新规划中':'正在规划路线',
   remaining:initial?.remaining||0,total:initial?.total||0,turn:'straight',distance:0,
   road:'',nextRoad:'',offset:0
  }
  host.wake()
  let result
  try{
   const worker=this.worker()
   result=await new Promise(resolve=>{
    this.waiting={resolve,id}
    worker.postMessage({id,query})
   })
  }catch{result={error:-1}}
  if(this.serial!==id||!result)return false
  if(!driver.active||driver.car!==car){this.clear();return false}
  if(result.error){
   this.state.status='error'
   this.state.message=ROAD_ERRORS[result.error]||ROAD_ERRORS['-1']
   host.wake()
   return false
  }
  const path=routeGeometry(result.rows,result.names,(x,n)=>groundLevel(host,x,n),car)
  if(typeof target.approach==='function')target.approach(path,car)
  const last=path.points.at(-1)
  this.path=path
  path.reference=path.points.slice()
  this.checked=0
  this.route=path.points
  this.progress=this.offTime=this.elapsed=0
  const offset=hypot(last.x-x,last.n-n)
  Object.assign(this.state,{
   status:'driving',offset,total:path.total,remaining:path.total,
   message:offset>24?'抵达后距目的地约 '+round(offset)+' 米':''
  })
  this.paint=new Ribbon(host,path)
  this.corridor()
  host.streets.refreshCars(host.aim,host.camera)
  driver.world.refresh(car.x,car.z,car.y,true)
  this.tick(0)
  host.wake()
  return true
 }
 tick(dt){
  if(!this.state)return
  const {driver,state,host}=this
  if(!driver.active||!driver.car){this.clear();return}
  if(state.status!=='driving')return
  const car=driver.car
  const {points,turns,total}=this.path
  const hit=project(host,points,this.progress,car)
  const end=points.at(-1)
  const gap=hypot(end.x-car.x,end.n+car.z)
  const near=gap<clamp(end.width*.58+4,6.5,10.5)&&abs(car.y-groundLevel(host,end.x,end.n)-end.deck)<1.7
  const was=this.progress
  const wrong=hit.d>max(7.6,hit.width*.65+2.2)||hit.dy>1.85
  if(!wrong)this.progress=hit.s
  const left=max(0,total-this.progress)
  state.road=hit.road
  if(!wrong&&hit.road&&driver.road!==hit.road){
   driver.road=hit.road
   driver.panel.update(driver)
  }
  state.remaining=left
  this.elapsed+=dt
  const reverse=hit.facing<-.36&&driver.speed>5&&left>10
  if(wrong||reverse){
   this.offTime+=dt
   if(this.offTime>1.38&&this.elapsed>3.35&&abs(car.speed)>.1){
    this.plan(this.target,true)
    return
   }
  }else this.offTime=0
  const turn=turns.find(t=>t.s>this.progress-2.45)
  state.turn=turn?.turn||'finish'
  state.nextRoad=turn?.road||''
  state.distance=turn?max(0,turn.s-this.progress):left
  if(near&&(left<16||total<12)){
   state.status='arrived'
   state.turn='finish'
   state.distance=state.remaining=0
   state.message=state.offset>20?'已到达附近，距目的地约 '+round(state.offset)+' 米':'已到达目的地'
   this.paint.dispose()
   this.paint=null
   this.lanes=null
   host.wake()
   return
  }
  if(abs(this.anchor-this.progress)>64)this.corridor()
  this.paint.update(this.progress)
  if(abs(was-this.progress)>.005)host.wake()
 }
}
