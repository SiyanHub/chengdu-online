// Match scripts/east_station.py exactly. Local coordinates are east across
// the platforms, north along the tracks, height above the city datum.
import {Vector3} from 'three'
export const angle=22.22*Math.PI/180
export const C=Math.cos(angle),S=Math.sin(angle)
export const gatePose=[7255.858,-3218.528,202.22,15,18.46,71]
export const marker=[31.35,-180.4]
export const carIndex=2,doorZ=-9.1,seatZ=-3.25
export function world(x,y,h,out=new Vector3()){
 return out.set(7247+C*x+S*y,h,3169+S*x-C*y)
}
export function local(x,z){
 return [C*(x-7247)+S*(z-3169),S*(x-7247)-C*(z-3169)]
}
const {abs,max,min,floor,hypot}=Math

// Recover the actual centre of the rank-10 rail ribbon in the currently
// loaded street panel. Nothing is fetched or decoded at app startup.
export function railProfile(mesh){
 const g=mesh.geometry,o=mesh.position
 const I=g.index.array,p=g.attributes.position.array,L=g.attributes.lane.array,uv=g.attributes.uv.array
 const points=[]
 function mid(i,n){
  const a=i*3,b=(i+n-1)*3
  const [x,y]=local(o.x+(p[a]+p[b])*.5,o.z+(p[a+2]+p[b+2])*.5)
  return [x,y,o.y+(p[a+1]+p[b+1])*.5]
 }
 for(let i=0;i<I.length;i+=3){
  const j=I[i],next=I[i+2],n=next-j
  if(L[4*j]!==10||I[i+1]!==j+1||n!==2&&n!==3&&n!==7||uv[2*j+1]+uv[2*(next-1)+1]!==0)continue
  const a=mid(j,n)
  if(abs(a[0]-36.1)>6||abs(a[1])>480)continue
  const b=mid(next,n)
  if(abs(a[1]-b[1])<.02)continue
  points.push(a[1]<b[1]?[a,b]:[b,a])
 }
 // Follow the continuous alignment outwards from the known centre of
 // w503095773. A missing panel or gap cancels the experience cleanly.
 const profile=new Array(905)
 for(const direction of [1,-1]){
  let prev=[36.1,0,0]
  for(let i=0;i<=452;i++){
   const y=i*direction
   let pick=null,nearest=.67
   for(const [a,b] of points){
    if(y<a[1]||y>b[1])continue
    const t=(y-a[1])/(b[1]-a[1]),x=a[0]+t*(b[0]-a[0])
    const h=a[2]+t*(b[2]-a[2]),d=abs(x-prev[0])
    if(d>=nearest||i>0&&abs(h-prev[2])>.37)continue
    pick=[x,y,h];nearest=d
   }
   if(!pick)return null
   profile[452+y]=pick;prev=pick
  }
 }
 return profile
}

export function platformHeights(mesh,toLocal){
 const data=new Map()
 const p=mesh.geometry.attributes.position.array,o=mesh.position
 // The existing island spans x=24.4..33.2. Read its actual top edge so
 // the yellow line, arrow, feet and boarding bridge follow every ramp.
 for(let i=0;i<p.length;i+=3){
  const h=o.y+p[i+1]
  if(h>12.4)continue
  const [x,y]=toLocal(o.x+p[i],o.z+p[i+2])
  if(abs(x-33.2)>.035||abs(y-Math.round(y))>.012)continue
  data.set(Math.round(y),max(h,data.get(Math.round(y))??-Infinity))
 }
 return [...data].sort((a,b)=>a[0]-b[0])
}

export class TrackProfile{
 constructor(rows,platform,train,x=0,z=0){
  this.originX=x;this.originZ=z
  this.rows=rows
  this.platform=platform
  this.staticTrain=train
 }
 // Interpolate in longitudinal metres. Height denotes the existing top of
 // the rails. Avoid pitching a whole coach by a single triangle's normal.
 at(y){
  const v=max(0,min(this.rows.length-1,y+452)),i=min(this.rows.length-2,floor(v)),t=v-i
  const a=this.rows[i],b=this.rows[i+1]
  return {x:a[0]+(b[0]-a[0])*t,y,h:a[2]+(b[2]-a[2])*t}
 }
 top(y){
  const rows=this.platform
  let i=1
  while(i<rows.length-1&&rows[i][0]<y)i++
  const [u,a]=rows[i-1],[v,b]=rows[i]
  return a+(b-a)*max(0,min(1,(y-u)/(v-u)))
 }
 pose(y){
  const a=this.at(y-8.54),b=this.at(y+8.54),d=b.x-a.x
  const h=(a.h+b.h)*.5
  return {x:(a.x+b.x)*.5,y,h,pitch:Math.atan2(b.h-a.h,hypot(17.08,d)),yaw:Math.atan2(-d,17.08)}
 }
}

export class EastTrack extends TrackProfile{
 static read(host){
  const station=host.places.groups.get('east')
  const rail=host.streets.loaded.get('2_-1')
  if(!station?.visible||!rail?.visible)return null
  const train=station.children.find(m=>m.userData.place?.eastTrain===15)
  const deck=station.children.find(m=>m.name.includes('站台与无柱雨棚'))
  if(!train||!deck)return null
  const rows=railProfile(rail.children[0]),platform=platformHeights(deck,local)
  if(!rows||platform.length<20)return null
  return new EastTrack(rows,platform,train,7247,3169)
 }
}
