import * as T from 'three'
import {install} from '../viewer/next/places.js'
import {env} from '../viewer/next/atmosphere.js'
import {textures} from '../viewer/next/land.js'
import {poolGLSL,poolUniforms} from '../viewer/next/pools.js'
const colors=new Map(),box=new T.BoxGeometry(1,1,1)
function tint(hex){
 if(!colors.has(hex))colors.set(hex,new T.Color(hex).toArray().map(t=>Math.round(t*255)))
 return colors.get(hex)
}
export function rng(seed){
 let s=seed|0
 return ()=>{s=(Math.imul(s,1664525)+1013904223)|0;return (s>>>0)/4294967296}
}
const off=[0,0,0]
export const amber=[134,80,33],lamp=[190,128,62],windowGold=[58,42,27],windowPearl=[48,53,58]
// Every batch is expressed directly in metres and indexed. Walking, driving,
// line-of-sight checks and rendering query the same geometry.
export class Batch{
 constructor(name){
  this.name=name
  this.p=[];this.u=[];this.c=[];this.l=[];this.i=[]
 }
 vertex(x,y,z,u,v,color,code,lighting=off){
  this.p.push(x,y,z);this.u.push(u,v);this.c.push(...tint(color),255)
  this.l.push(...lighting,code||0)
 }
 box(x,y,z,w,h,d,color,code=0,light=off,yaw=0,slope=0){
  const a=this.p.length/3,X=box.attributes.position.array,U=box.attributes.uv.array
  const co=Math.cos(yaw),si=Math.sin(yaw),tilt=Math.cos(slope),rise=Math.sin(slope)
  for(let j=0;j<X.length;j+=3){
   const l=j/3,f=X[j]*w,up=X[j+1]*h,k=X[j+2]*d
   const g=k*tilt+up*rise
   this.vertex(x+f*co-g*si,y+up*tilt-k*rise,z+f*si+g*co,U[l*2],U[l*2+1],color,code,light)
  }
  for(const ix of box.index.array)this.i.push(a+ix)
 }
 quad(A,B,C,D,color,code=0,light=off,width=1,height=1){
  const i=this.p.length/3
  this.vertex(...A,0,0,color,code,light)
  this.vertex(...B,width,0,color,code,light)
  this.vertex(...C,width,height,color,code,light)
  this.vertex(...D,0,height,color,code,light)
  this.i.push(i,i+1,i+2,i,i+2,i+3)
 }
 rect(x1,z1,x2,z2,h,c,m=1,uv=3.25){
  this.quad([x1,h,z1],[x1,h,z2],[x2,h,z2],[x2,h,z1],c,m,off,(z2-z1)/uv,(x2-x1)/uv)
 }
 ring(x,y,z,radius,w,color,a=0,b=2*Math.PI,n=48){
  const pt=(q,r)=>[x+Math.cos(q)*r,y,z+Math.sin(q)*r]
  for(let i=0;i<n;i++){
   const t=a+(b-a)*i/n,s=a+(b-a)*(i+1)/n
   this.quad(pt(t,radius),pt(s,radius),pt(s,radius+w),pt(t,radius+w),color)
  }
 }
 mesh(group,style='city',shadow=true,roadRepeat=.25){
  if(!this.i.length)return
  const g=new T.BufferGeometry()
  g.setIndex(this.i)
  g.setAttribute('position',new T.Float32BufferAttribute(this.p,3))
  g.setAttribute('uv',new T.Float32BufferAttribute(this.u,2))
  g.setAttribute('color',new T.Uint8BufferAttribute(this.c,4,true))
  g.setAttribute('lamp',new T.Uint8BufferAttribute(this.l,4))
  g.computeVertexNormals()
  const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  const o=new T.Mesh(g,mat)
  o.name=this.name;o.receiveShadow=true
  if(style==='city')install(o)
  else{
   const read=textures[style]?.value
   // A stage has a single road mesh. Keep the loader-owned texture alive
   // while its image streams in. Cloning a pending texture flags a null
   // source for upload. The UVs themselves must stay in metres for cars.
   if(read){
    if(style==='road')read.repeat.set(roadRepeat,roadRepeat)
    mat.map=read
   }
   mat.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,poolUniforms,env)
    shader.vertexShader='varying vec3 vLocal;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vLocal=position;')
    shader.fragmentShader='varying vec3 vLocal;\n'+poolGLSL+shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n totalEmissiveRadiance+=localLamps(vLocal,diffuseColor.rgb);')
   }
  }
  o.castShadow=shadow
  group.add(o)
  return o
 }
}
export const stretch=(x1,z1,x2,z2)=>[Math.hypot(x2-x1,z2-z1),Math.atan2(z2-z1,x2-x1)]
export function line(b,x1,z1,x2,z2,y,width,color,h=.022,m=0){
 const [d,a]=stretch(x1,z1,x2,z2)
 b.box((x1+x2)/2,y,(z1+z2)/2,d,h,width,color,m,off,a)
}
export function sign(target,text,x,y,z,w,h,bg='33403c',ink='ffe1ab',yaw=0){
 const canvas=document.createElement('canvas')
 canvas.width=512;canvas.height=Math.max(85,Math.min(320,Math.round(512*h/w)))
 const ctx=canvas.getContext('2d'),H=canvas.height
 ctx.fillStyle='#'+bg;ctx.fillRect(0,0,512,H)
 ctx.strokeStyle='#'+ink+'ab';ctx.lineWidth=2;ctx.strokeRect(6,6,500,H-12)
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#'+ink
 ctx.font='700 '+Math.min(H*.69,391/text.length)+'px "Noto Serif SC", "Source Han Serif SC", "Microsoft YaHei", serif'
 ctx.fillText(text,256,H*.525,473)
 const t=new T.CanvasTexture(canvas);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4
 const m=new T.MeshBasicMaterial({map:t,side:T.FrontSide})
 const o=new T.Mesh(new T.PlaneGeometry(w,h),m)
 o.position.set(x,y,z);o.rotation.y=yaw
 o.name=text;target.add(o)
}