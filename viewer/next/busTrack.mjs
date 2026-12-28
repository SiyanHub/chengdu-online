// Local metres east, up and south. One-way, outbound service. Longitudinal
// +X points forward in the vehicle, and +Z is its door / pavement side.
import {alignment,platforms} from './busLine.mjs'
const {min,max,abs,hypot,atan2,sin,cos,tan}=Math
export const clamp=(n,a,b)=>min(b,max(a,n))
export const wrap=t=>atan2(sin(t),cos(t))
export const frontDoor=3.384
export const wheelbase=4.76
const half=wheelbase/2
export const ease=v=>(v=clamp(v,0,1),v*v*(3-2*v))

// Replace corners with tangential circular arcs. Give a sharp turn more
// of the shared straight than a small change of heading on the next way.
function path(line){
 const q=line.map(([x,z])=>({x,z,r:0,d:0,k:0}))
 for(let i=0;i<q.length-1;i++){
  const p=q[i],next=q[i+1]
  p.t=atan2(next.z-p.z,next.x-p.x)
  p.len=hypot(p.x-next.x,p.z-next.z)
  if(!i)continue
  p.k=wrap(p.t-q[i-1].t)
  p.d=min(24,abs(tan(.5*p.k))*(abs(p.k)>.47?13.4:35))
 }
 for(let i=0;i<q.length-1;i++){
  const a=q[i],b=q[i+1],sum=a.d+b.d
  if(sum>a.len-.1){
   const f=(a.len-.1)/sum
   a.d*=f;b.d*=f
  }
 }
 const out=[]
 function point(x,z){
  const p=out.at(-1)
  const d=p?hypot(x-p.x,z-p.z):0
  if(!p||d>.005)out.push({x,z,s:p?p.s+d:0})
 }
 for(let i=0;i<q.length;i++){
  const p=q[i]
  if(p.d<.05){point(p.x,p.z);continue}
  const t=q[i-1].t,r=p.d/tan(.5*p.k)
  const x=p.x-cos(t)*p.d-r*sin(t),z=p.z-sin(t)*p.d+r*cos(t)
  const n=max(3,Math.ceil(abs(r*p.k)/.43))
  for(let j=0;j<=n;j++){
   const a=t+p.k*j/n
   point(x+r*sin(a),z-r*cos(a))
  }
 }
 return out
}

const points=path(alignment)
const distance=points.at(-1).s
export function pointAt(s){
 s=clamp(s,0,distance)
 let lo=0,hi=points.length-1
 while(lo+1<hi){
  const mid=(lo+hi)>>>1
  if(points[mid].s<=s)lo=mid
  else hi=mid
 }
 const a=points[lo],b=points[lo+1],t=(s-a.s)/(b.s-a.s)
 return {x:a.x+(b.x-a.x)*t,z:a.z+(b.z-a.z)*t}
}
function tangent(s){
 const a=pointAt(s-half),b=pointAt(s+half)
 return atan2(b.z-a.z,b.x-a.x)
}
export function poseAt(s){
 const {x,z}=pointAt(s),t=tangent(s)
 const curvature=wrap(tangent(s+1.2)-tangent(s-1.2))/2.4
 return {s,x,z,t,u:cos(t),v:sin(t),curvature,rack:Math.atan(curvature*wheelbase)}
}
function station([name,x,z,u,v],index){
 let best=Infinity,s=0
 for(let i=1;i<points.length;i++){
  const a=points[i-1],b=points[i],d=b.s-a.s
  const t=clamp(((b.x-a.x)*(x-a.x)+(b.z-a.z)*(z-a.z))/(d*d),0,1)
  const err=hypot(x-a.x-t*(b.x-a.x),z-a.z-t*(b.z-a.z))
  if(err<best){s=a.s+t*d;best=err}
 }
 const stop=poseAt(s-frontDoor)
 const gap=(z-stop.z)*stop.u-(x-stop.x)*stop.v
 return {name,index,x,z,u,v,t:atan2(v,u),s:stop.s,gap,stop}
}
export const stops=platforms.map(station)

// Index the swept lane once. Check twelve metre bins when filling the street
// instance buffers, only during an active trip.
export function corridor(){
 const bins=new Map()
 const key=(x,z)=>Math.floor(x/12)*8192+Math.floor(z/12)
 for(let s=stops[0].s-35;s<=stops.at(-1).s+7;s+=2){
  const p=pointAt(s)
  for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
   const k=key(p.x+i*12,p.z+j*12)
   if(!bins.has(k))bins.set(k,[])
   bins.get(k).push({...p,s})
  }
 }
 return (x,z,r,a=-Infinity,b=Infinity)=>{
  const rows=bins.get(key(x,z))
  return rows?.some(p=>p.s>=a&&p.s<=b&&(p.x-x)**2+(p.z-z)**2<r*r)||false
 }
}

// Solve a speed envelope backwards through the curves and the platform.
// Each knot is one metre apart. Interpolate squared speeds, then take a
// midpoint step. This keeps the braking distance independent of frame rate.
export function service(from,to){
 const length=to-from,count=Math.ceil(length),ds=length/count
 const cap=new Float32Array(count+1)
 for(let i=count-1;i>=0;i--){
  const p=poseAt(from+ds*i)
  cap[i]=min(11.3**2,1.68/max(.0001,abs(p.curvature)),cap[i+1]+2*1.53*ds)
 }
 function target(s){
  const u=clamp((s-from)/ds,0,count),i=min(count-1,Math.floor(u))
  return Math.sqrt(cap[i]+(cap[i+1]-cap[i])*(u-i))
 }
 return {from,to,cap,target}
}

export function advance(profile,s,speed,dt){
 let a=0
 while(dt>0&&s<profile.to){
  const h=min(1/60,dt)
  const goal=profile.target(s+.5*h*speed)
  a=clamp((goal-speed)/h,-1.87,1.25)
  const v=max(0,speed+a*h)
  s=min(profile.to,s+(speed+v)*.5*h)
  speed=v;dt-=h
  if(profile.to-s<.002){s=profile.to;speed=0}
 }
 return {s,speed,a,arrived:s===profile.to}
}
