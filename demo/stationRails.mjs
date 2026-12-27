// The playable set is attached to the station model's own datum. All
// coordinates are stage metres across and along the platforms, then up.
import * as T from 'three'
import {Batch,rng,amber} from './kit.mjs'
import {angle,C,S,platformHeights,TrackProfile} from '../viewer/next/eastRideTrack.mjs'
const {min,max,abs,round,sin}=Math
const {clamp,smoothstep}=T.MathUtils
export function place(x,s,h,out=new T.Vector3()){
 return out.set(x*C+s*S,h,x*S-s*C)
}
export function local(x,z){return [x*C+z*S,x*S-z*C]}
export function point(x,s,h){return [x*C+s*S,h,x*S-s*C]}
export function box(target,x,s,h,w,d,t,color,code=0,light,spin=0,slope=0){
 target.box(x*C+s*S,h,x*S-s*C,w,t,d,color,code,light,angle+spin,slope)
}

// These are the fourteen island outlines built into the local station
// model. Place a pair of independent simulation tracks between each two.
const islands=[[-127.5,-116.5],[-104.3,-94.2],[-82.1,-73],[-61.8,-50.6],
 [-39.5,-30.7],[-19,-8.9],[3,12.2],[24.4,33.2],[45.1,54.6],[66.7,78],
 [89.7,98.7],[110.9,119.9],[132.8,140.9],[154,164]]
const profileKey=new WeakMap()
function readIslands(deck){
 const P=deck.geometry.attributes.position,o=deck.position
 const sections=islands.map(()=>new Map())
 const entries=[]
 for(let i=0;i<P.count;i++){
  const [x,y]=local(P.getX(i)+o.x,P.getZ(i)+o.z)
  const height=P.getY(i)+o.y,s=round(y)
  if(height>12.4||abs(y-s)>.002||abs(s)>226||s%15&&abs(s)!==226)continue
  const k=islands.findIndex(([a,b])=>x>=a-.01&&x<=b+.01)
  if(k<0)continue
  const edge=min(abs(x-islands[k][0]),abs(x-islands[k][1]))
  const samples=sections[k]
  if(edge<.01)samples.set(s,max(samples.get(s)??-Infinity,height))
  if(edge<.76&&abs(s)<135)entries.push({i,s,k,height})
 }
 if(sections.some(a=>a.size!==31))throw Error('站台边缘缺失')
 // The new track bed is a continuous vertical curve through the covered
 // hall. Keep the outdoor ends and clearance under both passenger bridges.
 const top=(k,s)=>4.96+(sections[k].get(s<0?-135:135)-4.96)*(abs(s)/135)**3.2
 for(const {i,s,k,height}of entries){
  const h=sections[k].get(s)
  if(abs(h-height)>.058&&abs(h-height-1.53)>.006)continue
  P.setY(i,height+top(k,s)-h-o.y)
 }
 P.needsUpdate=true
 deck.geometry.computeBoundingBox()
 deck.geometry.computeBoundingSphere()
 for(let k=0;k<sections.length;k++)for(const s of sections[k].keys())
  if(abs(s)<135)sections[k].set(s,top(k,s))
 const rows=sections.map(a=>[...a].sort(([a],[b])=>a-b))
 return (k,s)=>{
  const idx=clamp(Math.floor(s/15)+15,0,29)
  const [a,h]=rows[k][idx],[b,y]=rows[k][idx+1]
  return h+(y-h)*clamp((s-a)/(b-a),0,1)
 }
}
export function readTrain(host){
 const station=host.places.groups.get('east')
 return station?.visible?profileKey.get(station):null
}
export const yardOnly=(x,z)=>{
 const [u,s]=local(x,z)
 return abs(u-17)<157&&abs(s)<504
}

// A small repeating texture keeps the gravel legible through the train
// windows without building, shipping or drawing thousands of tiny pebbles.
function ballast(){
 const size=256,cell=4,n=size/cell,random=rng(310)
 const map=new Uint8Array(size*size*4)
 const stones=Array.from({length:n*n},()=>[random(),random(),.46+random()*.5])
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const a=x/cell,b=y/cell
  let best=2,second=2,shade=.5
  for(let u=Math.floor(a)-1;u<=a+1;u++)for(let v=Math.floor(b)-1;v<=b+1;v++){
   const p=stones[((u+n)%n)+((v+n)%n)*n],dx=u+p[0]-a,dy=v+p[1]-b
   const d=dx*dx+dy*dy
   if(d<best){second=best;best=d;shade=p[2]+.32*dy-.12*dx}
   else second=min(second,d)
  }
  const value=clamp(round(246*shade*(.52+.48*smoothstep(second-best,.015,.25))),26,255)
  const i=(x+y*size)*4
  map[i]=value;map[i+1]=value;map[i+2]=value;map[i+3]=255
 }
 const tex=new T.DataTexture(map,size,size)
 tex.wrapS=tex.wrapT=T.RepeatWrapping
 tex.generateMipmaps=true;tex.anisotropy=4
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter
 tex.needsUpdate=true
 return tex
}

export function tracks({land,decor,groups}){
 const station=groups[0]
 const deck=station.children.find(m=>m.name.includes('站台与无柱雨棚'))
 const car=station.children.find(m=>m.userData.place?.eastTrain===15)
 if(!deck||!car)throw Error('未找到 15 道站台')
 const top=readIslands(deck)
 const field=new Batch('站场 · 道砟和路肩'),track=new Batch('站场 · 钢轨和枕木')
 const items=new Batch('站场 · 引导灯和信号'),fence=new Batch('站场围栏')
 const shade=rng(327)
 // The theatre set supplies its own approach curves and a short fan of
 // tracks. They have no dependency on the map or any live transport data.
 function alignment(k,s){
  const i=Math.floor(k/2),side=k%2
  const centre=islands[i+side][side?0:1]+(side?-2.9:2.9)
  const drift=centre>75?-5.8*smoothstep(s,223,359):0
  const sweep=.046*min(0,80-abs(s-10))*smoothstep(abs(s),380,534)
  const x=centre+drift+sweep*(centre/116)+.08*sin(.009*s)
  const rise=smoothstep(abs(s),228,398)
  const grade=(top(i+side,s)-1.133)*(1-rise)+rise*(8.16+.007*centre+.11*sin(.014*s))
  return [x,s,grade]
 }
 const profile=Array.from({length:905},(_,i)=>alignment(14,i-452))
 const platform=platformHeights(deck,local)
 if(platform.length<31)throw Error('候车平台未就绪')
 profileKey.set(station,new TrackProfile(profile,platform,car))
 function cross(k,s,x,h){
  const [u,,y]=alignment(k,s)
  return point(u+x,s,y+h)
 }
 // The visual ballast and rails are not player landing surfaces. Access
 // to the yellow-line waiting area is constrained by the train controller.
 for(let k=0;k<26;k++){
  for(let a=-510;a<510;a+=6){
   const b=a+6
   function strip(x0,x1,y0,y1,col,batch=track){
    batch.quad(cross(k,a,x0,y0),cross(k,a,x1,y1),cross(k,b,x1,y1),cross(k,b,x0,y0),col,0,undefined,1.6,2.27)
   }
   strip(-2.38,2.38,-.235,-.235,0x9c9b98,field)
   if(k<25)field.quad(cross(k,a,2.38,-.235),cross(k+1,a,-2.38,-.235),
    cross(k+1,b,-2.38,-.235),cross(k,b,2.38,-.235),0x918e88,0,undefined,2.14,2.27)
   for(const sign of [-1,1]){
    const x=sign*.7175
    strip(x-.038,x+.038,.0,.0,0xb2b4b2)
    strip(x+.038,x+.038,0,-.15,0x4c3e34)
    strip(x-.038,x-.038,-.15,0,0x5d4634)
    strip(x-.071,x+.071,-.14,-.14,0x513f36)
   }
   const step=k>=10&&k<18?.60:1
   for(let d=a+.15;d<b;d+=step){
    track.quad(cross(k,d,-1.21,-.14),cross(k,d,1.21,-.14),cross(k,d+.248,1.21,-.14),cross(k,d+.248,-1.21,-.14),
     shade()>.32?0x9e998a:0x847e75)
   }
  }
 }
 field.mesh(decor,'plain',false).material.map=ballast()
 track.mesh(decor,'plain',false)
 // Spatial markers on alternating tracks give the window view parallax.
 for(const direction of [-1,1])for(const s of [246,312,384,438]){
  const y=direction*s
  for(let k=0;k<26;k+=2){
   if((s+k)%3)continue
   const [x,,h]=alignment(k,y),edge=x-2.52
   box(items,edge,y,h+1.45,.111,.113,3.96,0x575957)
   box(items,edge,y,h+2.73,.48,.24,1.17,0x162326)
   box(items,edge,y,h+3.06,.61,.62,.05,0x222b2b)
   for(const sign of [-1,1]){
    const go=k===14||k===18
    box(items,edge,y+sign*.129,h+(go?2.47:2.95),.211,.025,.21,go?0x75be96:0xcd533b,0,go?[35,215,123]:[233,29,6])
   }
  }
 }
 // Model a short, enclosed end to the corridor behind the wire portals.
 for(const s of [-486,486]){
  box(items,17,s,13.3,330,39,3.1,0x696958)
  box(items,17,s,15.1,333,41,.7,0x485552)
  for(const x of [-141,-56,14,75,162]){
   box(items,x,s,8.3,1.8,37,9.6,0x86827b)
   box(items,x,s,11.4,3.4,39,.86,0x999184)
   box(items,x,s-Math.sign(s)*19.3,10.86,1.1,.114,.19,0xffe9c2,0,amber)
  }
  box(items,17,s+Math.sign(s)*16,8.3,310,3.9,10.8,0x1f2627)
 }
 for(const x of [-144,171]){
  for(const dir of [-1,1]){
   for(let s=113;s<500;s+=4){
    const base=yardHeight(x,dir*s)
    box(fence,x,dir*s,base+.2,.36,4.09,.69,0x858882)
    box(fence,x,dir*s,base+1.14,.098,.091,2.39,0x465550)
    for(const h of [.65,1.37,2.24])box(fence,x,dir*s,base+h,.095,4.09,.084,0x4e5c58)
    for(let k=1;k<=7;k++)box(fence,x,dir*(s+k*.5),base+1.42,.041,.043,1.69,0x525e5b)
   }
   box(fence,x,dir*298,6.97,.27,380,2.8,0x7d7c72)
  }
 }
 items.mesh(decor)
 fence.mesh(land)
}

export function yardHeight(x,s){
 const edge=smoothstep(abs(s),106,246)
 return 3.38+edge*(3.01+.0036*x)+1.05*smoothstep(abs(s),260,450)
}
