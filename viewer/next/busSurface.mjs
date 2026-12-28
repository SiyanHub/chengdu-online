// The street mesh is authoritative, including the actual deck on the
// lower Nanmen Bridge. Use metre UVs to reject the pavement and verges.
import {prepare,pickChunk} from './walknet.mjs'
import {wheelbase} from './busTrack.mjs'
const {abs,min,max,floor}=Math
const half=wheelbase*.5,track=1.051,step=18

function triangles(streets,x,z){
 const out=[]
 for(const group of streets.loaded.values()){
  if(!group.visible)continue
  const mesh=group.children[0],g=mesh.geometry,o=mesh.position
  if(!g.index||!g.attributes.lane||abs(x-o.x)>2080||abs(z-o.z)>2080)continue
  const L=g.attributes.lane.array,I=g.index.array,P=g.attributes.position.array,U=g.attributes.uv.array
  const box=prepare(g),px=x-o.x,pz=z-o.z
  for(let b=0,j=0;b<box.length;b+=6,j+=pickChunk*3){
   if(box[b]>px+step||box[b+2]>pz+step||box[b+3]<px||box[b+5]<pz)continue
   const end=min(I.length,j+pickChunk*3)
   for(let i=j;i<end;i+=3){
    const a=I[i],c=I[i+1],d=I[i+2],rank=L[4*a]
    if(rank<4||rank>9)continue
    const X=P[3*a],Z=P[3*a+2],Y=P[3*a+1],h=L[4*a+2]*.125
    const C=P[3*c],D=P[3*d],F=P[3*c+2],G=P[3*d+2]
    if(min(X,C,D)>px+step||max(X,C,D)<px||min(Z,F,G)>pz+step||max(Z,F,G)<pz)continue
    const det=(C-X)*(G-Z)-(D-X)*(F-Z)
    if(abs(det)<.0001)continue
    const w=U[2*a+1]
    out.push({x:o.x+X,y:o.y+Y,z:o.z+Z,h,u:(G-Z)/det,v:(X-D)/det,
     l:(Z-F)/det,m:(C-X)/det,du:P[3*c+1]-Y,dv:P[3*d+1]-Y,w,wu:U[2*c+1]-w,wv:U[2*d+1]-w})
   }
  }
 }
 return out
}

export class BusSurface{
 constructor(streets){
  this.streets=streets
  this.grid=new Map()
  this.stamp=streets.token
 }
 floor(x,z){
  if(this.stamp!==this.streets.token){
   this.grid.clear()
   this.stamp=this.streets.token
  }
  const i=floor(x/step),j=floor(z/step),key=i*8192+j
  let bin=this.grid.get(key)
  if(!bin){
   bin=triangles(this.streets,i*step,j*step)
   if(bin.length)this.grid.set(key,bin)
  }
  let y=Infinity
  for(const p of bin){
   const dx=x-p.x,dz=z-p.z,a=dx*p.u+dz*p.v
   if(a<-.00001||a>1.00001)continue
   const b=dx*p.l+dz*p.m
   if(b<-.00001||a+b>1.00001||abs(p.w+a*p.wu+b*p.wv)>p.h-.04)continue
   const level=p.y+a*p.du+b*p.dv
   if(level<y-.48||level>y&&level-y<.48)y=level
  }
  return y
 }
 // A low-floor vehicle has a long overhang beyond each axle. At the
 // bottom of a ramp, compress the suspension before a bumper can scrape.
 // Keep the four raw contact heights for the individually sprung hubs.
 trim(p){
  const {x,y,z,u,v,pitch,roll}=p
  const lift=(a,b)=>{
   const h=this.floor(x+a*u-b*v,z+a*v+b*u)-y-pitch*a-roll*b
   return h>.142&&h<.5?h-.142:0
  }
  const front=max(lift(4.31,-1.24),lift(4.31,1.24))
  const rear=max(lift(-4.31,-1.24),lift(-4.31,1.24))
  p.y+=(front+rear)*.5
  p.pitch+=(front-rear)/8.62
 }
 fit(p,verify=false){
  const {x,z,u,v}=p
  const at=(a,b)=>this.floor(x+a*u-b*v,z+a*v+b*u)
  const fl=at(half,-track),fr=at(half,track),rl=at(-half,-track),rr=at(-half,track)
  p.y=(fl+fr+rl+rr)*.25
  p.pitch=(fl+fr-rl-rr)*.5/wheelbase
  p.roll=(fr+rr-fl-rl)*.25/track
  p.warp=abs(fl+rr-fr-rl)*.25
  if(verify)p.wheels=[fl,fr,rl,rr]
  if(!Number.isFinite(p.y)||abs(p.pitch)>=.21||abs(p.roll)>=.155||p.warp>=.225)return false
  this.trim(p)
  return true
 }
}
