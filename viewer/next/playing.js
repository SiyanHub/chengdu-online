import {readGLB,dispose} from './render.js'
import {poolUniforms,poolGLSL} from './pools.js'
import {textures} from './land.js'
import {noise} from './facade.js'
import {env} from './atmosphere.js'

function outdoor(mesh){
 const mat=mesh.material
 mesh.castShadow=mesh.name==='Equipment'
 mesh.receiveShadow=mat.vertexColors=true
 if(mesh.name==='Markings'){
  mat.polygonOffset=true;mat.polygonOffsetFactor=-.56;mat.polygonOffsetUnits=-2
 }
 if(mesh.name!=='Pitches')return
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,poolUniforms,{uRubber:textures.road,uTurf:textures.field})
  sh.vertexShader='varying vec3 vPitch;\n'+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vPitch=position+modelMatrix[3].xyz;`)
  sh.fragmentShader=noise+poolGLSL+'varying vec3 vPitch; uniform sampler2D uRubber, uTurf;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   vec2 q=vPitch.xz;
   vec3 c=diffuseColor.rgb;
   float lawn=step(max(c.b*1.42,c.r*1.495),c.g);
   float field=smoothstep(.042,.39,texture2D(uTurf,q*.156).g);
   float asphalt=smoothstep(.04,.44,texture2D(uRubber,q*.318).g);
   float variation=grain2(q*.115)*.234+grain2(q*.53)*.146+grain2(q*7.1)*.049;
   vec3 grass=vec3(.682+.445*field+variation*.685);
   vec3 rubber=vec3(.84+.32*asphalt+.45*variation);
   diffuseColor.rgb=c*mix(rubber,grass,lawn);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=localLamps(vPitch,diffuseColor.rgb);`)
 }
}
// Sports grounds and fittings. These are supplementary geometry. Original areas
// remain in the vector database even when they do not support a standard layout.
export class Playing {
 constructor(tiles,catalog){
  this.tiles=tiles;this.catalog=catalog;this.loaded=new Map()
  this.wait=new Set();this.bad=new Set();this.want=new Set()
 }
 get busy(){return this.wait.size}
 async acquire(key){
  this.wait.add(key)
  try{
   const glb=await readGLB('/city/v2/sport/'+key+'.glb')
   if(!this.want.has(key)){dispose(glb);return}
   for(const m of glb.children)outdoor(m)
   this.tiles.scene.add(glb);this.loaded.set(key,glb)
  }catch(e){console.error(e);this.bad.add(key);this.tiles.errors.push('运动场 '+key)}
  finally{this.wait.delete(key);this.tiles.update()}
 }
 update(center,camera,d,on,moving){
  if(moving&&on)return
  const active=new Set()
  this.want=active
  if(on&&d<4300)for(const key of this.tiles.tiles.keys()){
   if(!this.catalog[key])continue
   const [x,y]=key.split('_').map(Number)
   function dist(p){return Math.hypot(Math.max(0,Math.abs(p.x-x*4096)-2048),Math.max(0,Math.abs(p.z+y*4096)-2048))}
   const off=Math.min(dist(center),dist(camera))
   if(off>Math.max(1190,2240-d*.27))continue
   active.add(key)
   const g=this.loaded.get(key)
   if(g){
    for(const m of g.children){
     if(m.name==='Equipment')m.visible=off<940&&d<1080
     if(m.name==='Markings')m.visible=off<1570&&d<1810
    }
   }else if(!this.wait.has(key)&&!this.bad.has(key))this.acquire(key)
  }
  for(const [key,g]of this.loaded)if(!active.has(key)){dispose(g);this.loaded.delete(key)}
 }
}
