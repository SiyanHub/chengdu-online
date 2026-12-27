import * as T from 'three'
import {body,styleCount,dyeCount} from './walkersBody.mjs'
import {boneCount,bakePose} from './walkersRig.mjs'
import {poolUniforms,poolGLSL} from './pools.js'

const stride=4*boneCount+dyeCount
const vertex=`
 attribute vec4 jointDye;
 attribute float clothAO;
 attribute vec2 castIndex;
 uniform highp sampler2D walkerRows;
 varying vec3 walkerColor,walkerSite;
 varying float walkerFade;
 mat4 rigPose(int joint){
  int x=joint*4,row=int(castIndex.x);
  return mat4(texelFetch(walkerRows,ivec2(x,row),0),texelFetch(walkerRows,ivec2(x+1,row),0),
              texelFetch(walkerRows,ivec2(x+2,row),0),texelFetch(walkerRows,ivec2(x+3,row),0));
 }
`
const start=`
  mat4 skeleton=rigPose(int(jointDye.x));
  if(jointDye.z>0.)skeleton=(1.-jointDye.z)*skeleton+jointDye.z*rigPose(int(jointDye.y));
  walkerFade=castIndex.y;
`
const discard=`
  // Interleaved gradient noise makes a passing silhouette dissolve without
  // sorting the body parts or changing their occlusion when fully opaque.
  float dith=fract(52.982*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));
  if(walkerFade<.998&&dith>walkerFade)discard;
`
function skin(mat,texture,depth){
 mat.onBeforeCompile=sh=>{
  sh.uniforms.walkerRows={value:texture}
  sh.vertexShader=vertex+sh.vertexShader
   .replace('void main() {','void main() {'+start)
   .replace('#include <begin_vertex>',`
    vec3 transformed=(skeleton*vec4(position,1.)).xyz;
    walkerSite=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
    walkerColor=clothAO*texelFetch(walkerRows,ivec2(${boneCount*4}+int(jointDye.w),int(castIndex.x)),0).rgb;
   `)
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n objectNormal=mat3(skeleton)*objectNormal;')
  sh.fragmentShader='varying float walkerFade;\n'+sh.fragmentShader.replace('void main() {','void main() {'+discard)
  if(depth)return
  Object.assign(sh.uniforms,poolUniforms)
  sh.fragmentShader='varying vec3 walkerColor,walkerSite;\n'+poolGLSL+sh.fragmentShader
   .replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.rgb*=walkerColor;')
   .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    totalEmissiveRadiance+=localLamps(walkerSite,diffuseColor.rgb);
   `)
 }
 return mat
}
const vec=new T.Vector3(),matrix=new T.Matrix4()
function batch(geometry,material,cap,name,size=2){
 const m=new T.InstancedMesh(geometry,material,cap)
 const attrs=new T.InstancedBufferAttribute(new Float32Array(cap*size),size)
 geometry.setAttribute('castIndex',attrs.setUsage(T.DynamicDrawUsage))
 m.instanceMatrix.setUsage(T.DynamicDrawUsage)
 m.name=name;m.count=0;m.visible=false;m.frustumCulled=false
 // Streaming, placement and building identification never consider people.
 m.raycast=()=>{}
 return m
}
function shade(cap){
 const g=new T.PlaneGeometry(2,2).rotateX(-Math.PI/2)
 const mat=new T.MeshBasicMaterial({color:0x221b1b,transparent:true,depthWrite:false,
    polygonOffset:true,polygonOffsetFactor:-1.3,polygonOffsetUnits:-3})
 mat.onBeforeCompile=sh=>{
  sh.vertexShader='attribute float castIndex;varying vec2 coord;varying float strength;\n'+sh.vertexShader
    .replace('#include <begin_vertex>','#include <begin_vertex>\n coord=position.xz;strength=castIndex;')
  sh.fragmentShader='varying vec2 coord;varying float strength;\n'+sh.fragmentShader
    .replace('#include <color_fragment>',`#include <color_fragment>
     diffuseColor.a=strength*pow(max(0.,1.-dot(coord,coord)),2.);
    `)
 }
 return batch(g,mat,cap*3,'行人 · 脚底接触阴影',1)
}
function stamp(ao,m,x,z,height,w,d,alpha){
 const k=ao.count++,e=m.elements
 matrix.makeRotationY(Math.atan2(e[8],e[10])).scale(vec.set(w,1,d))
 matrix.setPosition(e[12]+x*e[0]+z*e[8],height+.008,e[14]+x*e[2]+z*e[10])
 ao.setMatrixAt(k,matrix);ao.geometry.attributes.castIndex.setX(k,alpha)
}
function flush(m){
 m.visible=m.count>0
 if(!m.visible)return
 for(const a of [m.instanceMatrix,m.geometry.attributes.castIndex]){
  a.clearUpdateRanges();a.addUpdateRange(0,m.count*a.itemSize);a.needsUpdate=true
 }
}

export class Crowd {
 constructor(scene,cap,small,makeBody=body,styles=styleCount){
  this.makeBody=makeBody
  this.styles=styles
  this.threshold=small?12:18
  this.actors=new T.Group()
  this.actors.name='街头行人'
  scene.add(this.actors)
  const texture=this.texture=new T.DataTexture(new Float32Array(4*stride*cap),stride,cap,T.RGBAFormat,T.FloatType)
  texture.name='行人 · 骨架和衣物颜色'
  this.material=skin(new T.MeshLambertMaterial({side:T.DoubleSide}),texture,false)
  this.depth=skin(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking}),texture,true)
  this.matrix=new T.Matrix4()
  this.batches=[]
  this.shadow=shade(cap)
  this.actors.add(this.shadow)
  this.actors.visible=false
  this.info={draws:0,triangles:0}
 }
 // Build each reusable body only when needed. The same rig and colour row
 // move from one level to another, with hysteresis at the switching point.
 mesh(style,far){
  const i=style+(far?this.styles:0)
  let m=this.batches[i]
  if(m)return m
  const g=this.makeBody(style,far)
  m=batch(g,this.material,this.texture.image.height,g.name)
  m.receiveShadow=true;m.castShadow=!far;m.customDepthMaterial=this.depth
  this.actors.add(m)
  this.batches[i]=m
  return m
 }
 hide(){
  this.actors.visible=false
  for(const m of this.actors.children){m.visible=false;m.count=0}
  this.info.draws=this.info.triangles=0
 }
 render(people,camera){
  if(!people.length){this.hide();return}
  const {texture,matrix,shadow,info}=this
  for(const m of this.actors.children)m.count=0
  const raw=texture.image.data
  const view=camera.matrixWorldInverse,e=view.elements,sy=Math.tan(camera.fov*Math.PI/360),sx=sy*camera.aspect
  let slot=0
  for(const p of people){
   if(p.alpha<.01)continue
   // Continue simulating the other side of the street, without uploading
   // its poses. Leave a margin for shadows arriving just ahead of a walker.
   const x=p.x,y=p.y+.89,z=p.z
   const depth=-(x*e[2]+y*e[6]+z*e[10]+e[14])
   if(depth<-2.6||Math.abs(x*e[0]+y*e[4]+z*e[8]+e[12])>sx*depth+2.2||
      Math.abs(x*e[1]+y*e[5]+z*e[9]+e[13])>sy*depth+2.38)continue
   p.far=p.distance>this.threshold+(p.far?-1.8:1.8)
   const m=this.mesh(p.style,p.far),index=m.count++,s=p.scale
   const offset=4*stride*slot
   const feet=bakePose(p,raw,offset)
   p.gesture?.(raw,offset,p)
   for(let i=0;i<dyeCount;i++)p.colors[i].toArray(raw,offset+boneCount*16+i*4)
   matrix.makeRotationY(p.yaw).scale(vec.set(s*p.width,s,s)).setPosition(p.x,p.y,p.z)
   m.setMatrixAt(index,matrix)
   m.geometry.attributes.castIndex.setXY(index,slot++,p.alpha)
   stamp(shadow,matrix,0,0,p.y,.382*s,.514*s,.28*p.alpha)
   if(!p.far)for(let i=0;i<2;i++){
    const f=feet[i]
    stamp(shadow,matrix,i?.092:-.092,f.z+.036,p.y+(f.y-f.lift-.073)*s,
           .145*s,.245*s,p.alpha*.45*Math.max(0,1-5*f.lift))
   }
  }
  this.actors.visible=!!slot;texture.needsUpdate=!!slot
  info.draws=info.triangles=0
  for(const m of this.actors.children){
   flush(m)
   if(m.count){info.draws++;info.triangles+=m.count*m.geometry.index.count/3}
  }
 }
}
