// The playing.py layout tool gives each rim and its mounting bracket a
// distinct vertex colour. Measure the geometry that is actually visible,
// including terrain elevation, instead of fetching a second court index.
import {Vector3,Color,MathUtils} from 'three'
const {clamp}=MathUtils
const packed=c=>new Color(c).toArray().map(v=>Math.round(255*v))
const ring=packed(0xf15012),bracket=packed(0xc8421f)
const cached=new WeakMap()
const nets=new WeakMap()
export function hoops(mesh){
 if(mesh.userData.hoops)return mesh.userData.hoops
 const g=mesh.geometry
 if(cached.has(g))return cached.get(g)
 const result=[],p=g.attributes.position,c=g.attributes.color
 if(!c||c.itemSize!==4)return result
 const rgb=c.array
 function has(i,col){
  return rgb[4*i]===col[0]&&rgb[4*i+1]===col[1]&&rgb[4*i+2]===col[2]
 }
 const center=(i,end)=>{
  let x=0,y=0,z=0,n=end-i
  for(;i<end;i++){x+=p.getX(i);y+=p.getY(i);z+=p.getZ(i)}
  return new Vector3(x/n,y/n,z/n).add(mesh.position)
 }
 for(let i=1;i<c.count;){
  if(!has(i,ring)||!has(i-1,bracket)){i++;continue}
  const a=i
  let b=i
  while(b>0&&has(b-1,bracket))b--
  while(i<c.count&&has(i,ring))i++
  if(i-a<16||a-b<4)continue
  const point=center(a,i),normal=point.clone().sub(center(b,a))
  normal.y=0
  if(normal.length()<.20||normal.length()>.32)continue
  const hoop={point,normal:normal.normalize()}
  // The anchored, middle and free ends of each thread are joined pairs.
  // Ignore any other mesh layout rather than deforming unrelated equipment.
  let net=i
  while(net+6<=c.count&&net<i+120){
   const h=point.y-mesh.position.y
   if(Math.abs(p.getY(net)-h)>.005||Math.abs(p.getY(net+2)-h+.22)>.005||Math.abs(p.getY(net+4)-h+.4)>.005)break
   net+=6
  }
  if(net-i===60)nets.set(hoop,{p,i,base:p.array.slice(3*i,3*net)})
  result.push(hoop)
 }
 cached.set(g,result)
 return result
}

// Damped displacement after the ball crosses the hoop. Keep each strand
// attached at the top. Only the active net's vertex subrange needs uploading.
export function flexNet(hoop,t){
 const net=nets.get(hoop)
 if(!net)return
 const {p,i,base}=net,k=i*3
 if(t===null)p.array.set(base,k)
 else{
  const n=hoop.normal
  for(let j=0;j<base.length;j+=3){
   const a=Math.floor(j/6)%3*.5
   const phase=Math.max(0,t-a*.043)
   const side=.163*a*Math.sin(phase*16)*Math.exp(-4.4*phase)
   const sag=.108*a*Math.sin(phase*24)*Math.exp(-5*phase)
   p.array[k+j]=base[j]-side*n.x
   p.array[k+j+1]=base[j+1]-sag
   p.array[k+j+2]=base[j+2]-side*n.z
  }
 }
 p.clearUpdateRanges();p.addUpdateRange(k,base.length);p.needsUpdate=true
}

const gravity=9.81,ball=.119,rim=.225,rimTube=.016
// Fixed 180 Hz collision steps keep the ball from skipping the iron at low fps.
// Score only a downward crossing inside the actual ring, including bank shots.
export class Shot {
 constructor(start,hoop,error){
  this.p=start.clone()
  this.hoop=hoop
  this.velocity=hoop.point.clone().sub(start)
  const v=this.velocity
  const distance=Math.hypot(v.x,v.z)
  const t=Math.sqrt(2*(Math.max(.25,v.y)+distance*.68+.43)/gravity)+.19
  this.targetTime=t
  const err=clamp(error,-6,6),late=Math.max(0,Math.abs(err)-1)
  const factor=1+.03*err*(1+late*.91)/distance
  const side=.012*err*late/distance,dx=v.x
  v.x=(v.x*factor+v.z*side)/t;v.z=(v.z*factor-dx*side)/t;v.y=v.y/t+.5*gravity*t
  this.time=0;this.step=0;this.made=false;this.touched=false
 }
 advance(dt){
  this.time+=dt
  while(this.step<Math.min(630,Math.floor(this.time*180+1e-8))){
   this.step++;this.integrate(1/180)
  }
 }
 bounce(x,y,z,overlap,elasticity){
  const p=this.p,v=this.velocity
  p.x+=x*overlap;p.y+=y*overlap;p.z+=z*overlap
  const incoming=x*v.x+y*v.y+z*v.z
  if(incoming<0){
   v.x-=(1+elasticity)*incoming*x;v.y-=(1+elasticity)*incoming*y;v.z-=(1+elasticity)*incoming*z
  }
  this.touched=true
 }
 integrate(dt){
  const {point:q,normal:n}=this.hoop
  const p=this.p,v=this.velocity,previous=p.y
  p.x+=v.x*dt;p.z+=v.z*dt;p.y+=v.y*dt-.5*gravity*dt*dt;v.y-=gravity*dt
  let x=p.x-q.x,z=p.z-q.z,y=p.y-q.y
  const front=x*n.x+z*n.z,lateral=x*n.z-z*n.x
  if(front<-.3525+ball&&front>-.374&&Math.abs(lateral)<.91+ball&&y>-.15-ball&&y<.90+ball){
   this.bounce(n.x,0,n.z,ball-.3525-front,.72)
   x=p.x-q.x;z=p.z-q.z
  }
  const r=Math.hypot(x,z),dist=Math.hypot(r-rim,y)
  if(dist<ball+rimTube&&dist>1e-6&&r>1e-6){
   const scale=(r-rim)/(r*dist)
   this.bounce(x*scale,y/dist,z*scale,ball+rimTube-dist,.61)
  }
  if(!this.made&&previous>=q.y&&p.y<q.y&&r<rim){this.made=true;this.madeAt=this.step/180}
  if(this.made&&y<0&&y>-.43){
   // The net catches lateral motion and slows the ball.
   v.x*=.86;v.z*=.86;v.y*=.989
  }
  const floor=q.y-3.05+ball
  if(p.y<floor&&v.y<0){
   p.y=floor;v.y*=-.64;v.x*=.77;v.z*=.77;this.landed=true
  }
 }
}
