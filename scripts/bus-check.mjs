/** Reconstruct the local road, fixture and clearance checks. No output
 * assets. The four traffic tiles and concrete Decks mesh stay in memory. */
import * as T from 'three'
import {strict as assert} from 'node:assert'
import {root,tile,get} from './traffic-local.mjs'
import {stops,poseAt,advance,service,corridor,frontDoor} from '../viewer/next/busTrack.mjs'
import {BusSurface} from '../viewer/next/busSurface.mjs'
import {alignStreet,alignGround} from '../viewer/next/busClearance.mjs'
import {roadJoints,groundJoints} from '../viewer/next/navigatorCrossing.mjs'
import {prop} from '../viewer/next/streetobjects.mjs'
const {abs,min,max}=Math
const keys=['-1_-1','0_-1','-1_0','0_0']
await Promise.all(keys.map(tile))
for(const [key,g]of root.streets.loaded)roadJoints(key,g)

const file=await get('/city/v2/ground/0_0.glb')
const length=new DataView(file).getUint32(12,true),doc=JSON.parse(new TextDecoder().decode(new Uint8Array(file,20,length)))
const part=doc.nodes.find(p=>p.name==='Decks'),m=doc.meshes[part.mesh].primitives[0]
const a=doc.accessors[m.attributes.POSITION],b=doc.bufferViews[a.bufferView]
const xyz=new Float32Array(file,28+length+(b.byteOffset||0)+(a.byteOffset||0),a.count*3)
const geom=new T.BufferGeometry();geom.setAttribute('position',new T.BufferAttribute(xyz,3))
const deck=new T.Mesh(geom),land=new T.Group()
deck.name='Decks'
if(part.translation)deck.position.fromArray(part.translation)
land.add(deck)
groundJoints('0_0',land)
const core=root.streets.loaded.get('0_0'),geometry=core.children[0].geometry
const surf=new BusSurface(root.streets)

// Index the underside of the actual concrete decks. Query in the same
// local metres as the bus model. Ground/deck supports are below the floor.
function roof(){
 const index=doc.accessors[m.indices],view=doc.bufferViews[index.bufferView]
 const Type=index.componentType===5123?Uint16Array:Uint32Array
 const ids=new Type(file,28+length+(view.byteOffset||0)+(index.byteOffset||0),index.count)
 const bins=new Map(),key=(x,z)=>x*8192+z
 const bucket=x=>Math.floor(x/12)
 for(let i=0;i<ids.length;i+=3){
  const a=ids[i]*3,b=ids[i+1]*3,c=ids[i+2]*3
  const x=xyz[a],y=xyz[a+1],z=xyz[a+2]
  const u=xyz[b]-x,v=xyz[b+2]-z,w=xyz[c]-x,t=xyz[c+2]-z
  const det=u*t-v*w
  if(Math.abs(det)<1e-5)continue
  const bin={x,y,z,ax:t/det,az:-w/det,bx:-v/det,bz:u/det,dy:xyz[b+1]-y,ey:xyz[c+1]-y}
  for(let j=bucket(x+Math.min(0,u,w));j<=bucket(x+Math.max(0,u,w));j++)
   for(let l=bucket(z+Math.min(0,v,t));l<=bucket(z+Math.max(0,v,t));l++){
    const k=key(j,l)
    if(!bins.has(k))bins.set(k,[])
    bins.get(k).push(bin)
   }
 }
 return (x,y,z)=>{
  let gap=Infinity
  const rows=bins.get(key(bucket(x),bucket(z)))
  if(!rows)return gap
  for(const p of rows){
   const dx=x-p.x,dz=z-p.z
   const a=dx*p.ax+dz*p.az,b=dx*p.bx+dz*p.bz
   if(a< -1e-5||b< -1e-5||a+b>1.00001)continue
   const h=p.y+a*p.dy+b*p.ey-y
   if(h>1.08)gap=Math.min(gap,h)
  }
  return gap
 }
}
function headroom(from,to){
 const deck=roof()
 let at=0,gap=Infinity
 for(let s=from;s<to;s+=.075){
  const p=poseAt(s)
  surf.fit(p)
  for(const a of [-4.25,0,4.25])for(const b of [-1.244,-.622,0,.622,1.244]){
   const h=deck(p.x+p.u*a-p.v*b,p.y+p.pitch*a+p.roll*b,p.z+p.v*a+p.u*b)
   if(h<gap){gap=h;at=s}
  }
 }
 return {gap,at}
}

function countChanges(prev,arr){
 let n=0
 for(let i=0;i<prev.length;i++)n+=Number(prev[i]!==arr[i])
 return n
}
const old=headroom(1740,1990)
const positions=geometry.attributes.position.array,props=core.userData.props
const before=positions.slice(),raw=xyz.slice(),objects=props.slice()
assert(!alignStreet('-1_0',core)&&!alignGround('-1_0',land))
assert.equal(countChanges(before,positions)+countChanges(raw,xyz)+countChanges(objects,props),0)
assert(alignStreet('0_0',core)&&alignGround('0_0',land))
assert(geometry.userData.nanmenJoint&&geometry.userData.shangnanClearance)
assert(!alignStreet('0_0',core)&&!alignGround('0_0',land),'idempotent after a reload callback')
assert.equal(countChanges(raw,xyz),88)
assert.equal(countChanges(objects,props),49)
assert(countChanges(before,positions)<=31)
surf.grid.clear()
const under=headroom(1740,1990),all=headroom(stops[0].s-27,stops.at(-1).s)
assert(old.gap<3.2&&under.gap>4&&all.gap>4)
console.log('Headroom in m',old.gap.toFixed(3),'to',under.gap.toFixed(3),'minimum on route',all.gap.toFixed(3))

// Oriented slabs for all permanent fixtures, including the small steel
// railings and bus shelters. Supplement the actual shell with an envelope
// wide enough for both mirrors. The separate lane reserve covers cars.
const near=corridor(),obs=[]
for(const [k,g] of root.streets.loaded){
 const b=g.userData.props,o=g.children[0].position
 for(let i=0;i<b.length;i+=8){
  const x=o.x+b[i],z=o.z+b[i+2],y=b[i+1],kind=b[i+4]
  if(!near(x,z,9)||kind<4||kind===10)continue
  const box=(x,y,z,u,v,w,h,d,c,t,r=0)=>obs.push({x,y,z,u,v,a:w*.5,b:d*.5,lo:y-h*.5,hi:y+h*.5,r:r/w,id:kind,key:k+':'+i})
  prop(x,y,z,b[i+3],kind,b[i+5],b[i+6],b[i+7],1,box,box)
 }
}
function overlaps(p,q){
 const dx=q.x-p.x,dz=q.z-p.z
 if(abs(dx)>16||abs(dz)>16)return false
 const a=4.33,b=1.47,c=abs(p.u*q.u+p.v*q.v),s=abs(p.u*q.v-p.v*q.u)
 const d=dx*p.u+dz*p.v,l=dz*p.u-dx*p.v,r=dx*q.u+dz*q.v
 const y=p.y+p.pitch*max(-a,min(a,d))+p.roll*max(-b,min(b,l))
 const o=q.r*max(-q.a,min(q.a,-r))
 return q.hi+o>y+.18&&q.lo+o<y+3.19&&abs(d)<a+c*q.a+s*q.b&&abs(l)<b+s*q.a+c*q.b&&abs(r)<q.a+c*a+s*b&&abs(dx*q.v-dz*q.u)<q.b+s*a+c*b
}

assert(obs.length>1100)
let total=0,step=0,warp=0,grade=0,bank=0,steer=0
let prev
for(let s=stops[0].s-30;s<=stops.at(-1).s+3;s+=.05){
 const p=poseAt(s)
 if(!surf.fit(p,true))assert.fail('Road support at s='+s)
 const hit=obs.find(q=>overlaps(p,q))
 if(hit)assert.fail(hit.key+' (type '+hit.id+') at s='+s)
 if(prev)step=max(step,abs(p.y-prev.y))
 warp=max(warp,p.warp);grade=max(grade,abs(p.pitch));bank=max(bank,abs(p.roll));steer=max(steer,abs(p.rack))
 total++;prev=p
}
assert(grade<.13&&bank<.08&&warp<.04&&step<.022&&steer<.56)
console.log('Road support',total,'poses',total*4,'wheel centres',obs.length,'fixture boxes')
console.log({maxGrade:grade,maxBank:bank,maxWarp:warp,largestStep:step,maxRack:steer})
// Front doorway to the usable motor road edge (the shader has a narrow
// stripe beyond). A broad pedestrian apron can separate this and the bench.
function kerb(p){
 for(let d=1;d<3;d+=.01){
  const y=surf.floor(p.x+p.u*frontDoor-p.v*d,p.z+p.v*frontDoor+p.u*d)
  if(!Number.isFinite(y))return d-1.212
 }
 return Infinity
}
for(const q of stops){
 const p=poseAt(q.s)
 assert(surf.fit(p,true)&&near(p.x,p.z,2.2))
 const edge=kerb(p)
 assert(edge>.13&&edge<.53,q.name+' kerb '+edge)
 assert(q.gap>3&&q.gap<7.5)
 assert(abs((q.x-p.x)*p.u+(q.z-p.z)*p.v-frontDoor)<.25)
 assert(1-(q.u*p.u+q.v*p.v)<.02)
 console.log(q.name,q.s.toFixed(2),'m, door clearance',edge.toFixed(2),'m')
}

// Follow the real-time and accelerated update paths. Every stop must be
// reached with zero velocity and at the same exact route coordinate.
function run(a,b,initial,dt){
 const profile=service(a,b)
 let s=a,v=min(initial,profile.target(a)),peak=0,t=0,rackRate=0
 while(s<b&&t<200){
  const p=poseAt(s),result=advance(profile,s,v,dt)
  peak=max(peak,abs(p.curvature)*v*v)
  rackRate=max(rackRate,abs(poseAt(result.s).rack-p.rack)/dt)
  assert(result.s>=s&&result.s<=b&&result.speed>=0&&result.speed<11.31)
  assert(result.a>=-1.88&&result.a<=1.26)
  t+=dt;s=result.s;v=result.speed
 }
 assert.equal(s,b);assert.equal(v,0)
 assert(peak<1.86&&rackRate<1)
 return Math.round(t*1000)/1000
}
let duration=0
assert.equal(stops.length,6)
for(let i=1;i<stops.length;i++){
 const a=stops[i-1].s,b=stops[i].s
 const time=run(a,b,0,1/60)
 duration+=time
 assert(abs(time-run(a,b,0,4/25))<.2)
 run(a-27,a,7.9,1/30)
}

// Include both large accelerated render steps and frequent real-time
// frames near the Nanmen grade break. Check compressed hub travel, both
// overhangs and the sloping underfloor on the actual fitted road.
function suspension(){
 let samples=0,overhang=0,travel=0,under=0
 for(const dt of [1/90,1/25,4/35,4/15,.4]){
  const a=stops[2].s,b=stops[3].s,profile=service(a,b)
  let s=a,speed=0,prev=poseAt(a)
  assert(surf.fit(prev,true))
  while(s<b){
   const r=advance(profile,s,speed,dt)
   speed=r.speed;s=r.s
   const p=poseAt(s)
   assert(surf.fit(p,true))
   const blend=1-Math.exp(-dt*14)
   p.pitch=prev.pitch+(p.pitch-prev.pitch)*blend
   p.roll=prev.roll+(p.roll-prev.roll)*blend
   p.y=prev.y+(p.y-prev.y)*(1-Math.exp(-dt*38))
   surf.trim(p)
   let j=0
   for(const f of [2.38,-2.38])for(const t of [-1.051,1.051])
    travel=max(travel,abs(p.wheels[j++]-p.y-f*p.pitch-t*p.roll))
   for(const f of [-4.31,4.31])for(const t of [-1.24,1.24]){
    const rise=surf.floor(p.x+p.u*f-p.v*t,p.z+p.v*f+p.u*t)-p.y-p.pitch*f-p.roll*t
    if(Number.isFinite(rise))overhang=max(overhang,rise)
   }
   for(const f of [-3,0,3])for(const t of [-.71,.71]){
    const rise=surf.floor(p.x+p.u*f-p.v*t,p.z+p.v*f+p.u*t)-p.y-p.pitch*f-p.roll*t
    if(Number.isFinite(rise))under=max(under,rise)
   }
   samples++;prev=p
  }
 }
 assert(overhang<.15&&travel<.18&&under<.17)
 console.log('Suspension', {samples,overhang,travel,under})
}
suspension()
console.log((stops.at(-1).s-stops[0].s).toFixed(2),'m',duration.toFixed(2),'s running time. All checks passed.')
