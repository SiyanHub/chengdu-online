// Validate visits against exactly the same masks, triangles and solid
// instances as Walking. Keep the finished metre profiles, never a second
// neighbourhood collision mesh. A dense gate or alley runs over many frames.
import {WalkGrid,worldMeshes,prepare,pickChunk} from './walknet.mjs'
import {Obstacles} from './solids.mjs'
import {footways,trafficSurface} from './walkersPaths.mjs'

const {abs,min,max,hypot,floor,ceil}=Math
const clamp=(x,a=0,b=1)=>max(a,min(b,x))
const step=.325
const radius=.238

// A sparse coverage mask around just the candidate walks. Its summed area
// table rejects entire bounds without rasterising a distant tile again.
function coverage(g,paths,range){
 const n=g.n+1,B=new Int32Array(n*n),x=g.offsetX,z=g.offsetZ
 const cell=x=>clamp(floor(x*g.inv),0,n-2)
 const box=(a,b,u,v)=>[cell(a-x),cell(b-z)*n,cell(u-x)+1,(cell(v-z)+1)*n]
 const samples=[]
 for(const path of paths){
  const pts=path.points
  let line=null
  for(let k=1;k<pts.length;k++){
   const [a,b,h]=pts[k-1],[u,v,t]=pts[k],d=hypot(u-a,v-b)
   if(d<.03)continue
   const total=ceil(d/step)
   for(let j=0;j<total;j++){
    const q=j/total,px=a+(u-a)*q,pz=b+(v-b)*q
    if((px-g.x)**2+(pz-g.z)**2>range**2){line=null;continue}
    if(!line)samples.push(line={id:path.id,kind:path.kind,width:path.width,points:[]})
    line.points.push({x:px,z:pz,h:h===undefined?null:h+(t-h)*q})
    const r=path.width+.6
    const [l,m,i,w]=box(px-r,pz-r,px+r,pz+r)
    for(let z=m+n;z<=w;z+=n)B.fill(1,z+l+1,z+i+1)
   }
  }
 }
 for(let i=n+1;i<n*n;i++)if(i%n)B[i]+=B[i-1]+B[i-n]-B[i-n-1]
 function covered(a,b,u,v){
  if(a>x+2*g.span||b>z+2*g.span||u<x||v<z)return false
  const i=cell(a-x),j=cell(b-z)*n,k=cell(u-x)+1,l=(cell(v-z)+1)*n
  return B[k+l]-B[i+l]-B[k+j]+B[i+j]>0
 }
 return {samples,covered}
}

function* collect(grid,meshes,covered){
 const indices=new Uint32Array(3072)
 for(const [m,kind] of meshes){
  const {geometry:g,position}=m,{x,y,z}=position
  const p=g.attributes.position.array,I=g.index.array,B=prepare(g)
  const low=grid.y-y-grid.depth,high=grid.y-y+grid.sky
  let n=0
  function flush(){
   const geometry={index:{array:indices,count:n,version:0},attributes:g.attributes}
   grid.fill({position,geometry},kind)
   n=0
  }
  // Filtering ahead of WalkGrid is important around shopfronts. In Jinli
  // a full 34 m radius also contains over a hundred thousand roof, window
  // and merchandise triangles. They do not affect a person in the lane.
  for(let i=0,w=0;i<B.length;i+=6,w+=3*pickChunk){
   if(!(i%12288))yield
   if(B[i+4]<low||B[i+1]>high||!covered(x+B[i],z+B[i+2],x+B[i+3],z+B[i+5]))continue
   const end=min(w+3*pickChunk,I.length)
   for(let j=w;j<end;j+=3){
    const a=I[j]*3,b=I[j+1]*3,c=I[j+2]*3
    if(a===b||a===c||b===c||max(p[a+1],p[b+1],p[c+1])<low||min(p[a+1],p[b+1],p[c+1])>high)continue
    if(!covered(x+min(p[a],p[b],p[c]),z+min(p[a+2],p[b+2],p[c+2]),
                x+max(p[a],p[b],p[c]),z+max(p[a+2],p[b+2],p[c+2])))continue
    indices[n++]=I[j];indices[n++]=I[j+1];indices[n++]=I[j+2]
    if(n===indices.length){flush();yield}
   }
  }
  if(n)flush()
  yield
 }
}

import {gateX,gateZ} from './walkerFrame.mjs'
function elevation(host,kind,x,z,h){
 if(h!==null)return h
 if(host.lantern)return .176
 const ground=host.ht(x,-z)+.176
 if(kind!=='station')return ground
 // Same raised forecourt and blend as east_square.forecourt_height.
 const a=-22.22*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
 const u=(x-gateX)*c+(gateZ-z)*s,v=(gateZ-z)*c-(x-gateX)*s
 const target=u<0?7:17.1
 const r=clamp(u<0?(-u-248)/112:(u-275)/54),edge=clamp((abs(v)-(u<0?87:76))/20)
 return max(ground,target+(ground-target)*max(r,edge))
}

// Disallow steep changes and the centres of motor lanes even when a
// walking strip crosses them. Local offsets are usable only where the
// whole step either side of the centreline has also passed these tests.
function* certify(host,grid,solid,roads,samples,routes){
 const mask=host.foot.mask
 let work=0
 function safe(x,z,h,kind,tolerance){
  const p=grid.floor(x,z,h-tolerance,h+tolerance,false,mask)
  if(!p||p.kind===3||p.kind===1||p.kind===6)return null
  if(kind!=='path'&&kind!=='curb'&&p.kind!==4)return null
  // WalkGrid normally lets the player step over low curbs. A narrower
  // shin-level prism also catches small raised lips between samples.
  if(trafficSurface(roads,x,z,p.y)||!grid.clear(x,z,p.y,radius)||!grid.clear(x,z,p.y-.23,.195)||
     solid.overlaps(x,z,p.y+.245,p.y+1.88,.294))return null
  return p.y
 }
 for(const {id,kind,width,points} of samples){
  let seq=[],length=0
  const finish=()=>{
   if(length>4.69)routes.push({id,kind,width,points:seq,length})
   length=0;seq=[]
  }
  for(let i=0;i<points.length;i++){
   if(++work%24===0)yield
   const p=points[i],{x,z}=p
   const base=elevation(host,kind,x,z,p.h)
   if(abs(grid.y-base)>2.01){finish();continue}
   const y=safe(x,z,base,kind,.272)
   if(y===null){finish();continue}
   const last=seq.at(-1)
   if(last){
    if(abs(y-last.y)>.099){finish()}
    else length+=hypot(x-last.x,z-last.z)
   }
   const a=points[max(i-1,0)],b=points[min(i+1,points.length-1)]
   const len=hypot(b.x-a.x,b.z-a.z)
   if(len<.01){finish();continue}
   const dx=(b.x-a.x)/len,dz=(b.z-a.z)/len
   function side(t){
    if(width<.46)return null
    if(safe(x-dz*t*.5,z+dx*t*.5,y,kind,.068)===null)return null
    return safe(x-dz*t,z+dx*t,y,kind,.074)
   }
   seq.push({x,y,z,s:length,dx,dz,l:side(-width),r:side(width)})
  }
  finish()
 }
}

export function* survey(host,x,z,y,range){
 const routes=[],result={x,z,y,routes,range,faces:0,paths:0,roads:[]}
 const {paths,roads}=footways(host,x,z,y,range+2)
 result.paths=paths.length;result.roads=roads
 if(!paths.length)return result
 yield
 const grid=new WalkGrid([],x,y,z,range+2,2.75,4.12)
 const {samples,covered}=coverage(grid,paths,range)
 yield
 const meshes=worldMeshes(host.tiles,host.streets,host.sport,x,z,range+2)
 yield* collect(grid,meshes,covered)
 result.faces=grid.count
 const solid=new Obstacles(host,x,z,range+3)
 yield
 yield* certify(host,grid,solid,roads,samples,routes)
 return result
}

// Evaluate a measured route by distance, not by keyframe. Side room must
// remain free beyond the next step so a passing pedestrian can merge back.
export function along(route,s,side=0,out={}){
 const p=route.points
 let i=0,j=p.length-1
 s=clamp(s,0,route.length)
 while(j-i>1){const k=(i+j)>>1;if(p[k].s<s)i=k;else j=k}
 const a=p[i],b=p[j],f=(s-a.s)/max(.00001,b.s-a.s)
 const dx=a.dx+(b.dx-a.dx)*f,dz=a.dz+(b.dz-a.dz)*f
 const u=side<0?a.l:a.r,v=side<0?b.l:b.r
 const offset=u===null||v===null?0:clamp(side,-route.width,route.width)
 out.x=a.x+(b.x-a.x)*f-dz*offset
 out.z=a.z+(b.z-a.z)*f+dx*offset
 out.y=a.y+(b.y-a.y)*f
 if(offset)out.y+=(u+(v-u)*f-out.y)*abs(offset)/route.width
 out.dx=dx;out.dz=dz;out.index=i
 return out
}
export function passingRoom(route,index,sign,dir){
 const p=route.points,k=sign<0?'l':'r'
 if(!route.width||index<3||index>p.length-4)return false
 for(let j=-2;j<=7;j++)if(p[index+j*dir]?.[k]==null)return false
 return true
}
