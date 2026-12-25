import * as T from 'three'
import {vehicle} from './car.mjs'
import {curbModel} from './driveModel.mjs'
import {env} from './atmosphere.js'

// One batch for each body and detail level. Reuse the player's bodywork and
// plate atlas nearby. The last four pieces of the batched model are wheels.
function model(kind,close,limit){
 const obj=close?curbModel(kind,false,limit):
  new T.InstancedMesh(vehicle(kind,true),new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),limit)
 const g=obj.geometry,mat=obj.material
 g.setAttribute('journey',new T.InstancedBufferAttribute(new Float32Array(4*limit),4).setUsage(T.DynamicDrawUsage))
 if(close){
  const flags=new Uint8Array(g.attributes.position.count)
  flags.fill(1,g.userData.wheelStart)
  g.setAttribute('rolling',new T.BufferAttribute(flags,1))
  const base=mat.onBeforeCompile
  mat.customProgramCacheKey=()=> 'traffic-coach-v1'
  mat.onBeforeCompile=(shader,renderer)=>{
   base.call(mat,shader,renderer)
   shader.vertexShader=`attribute vec4 journey;attribute float rolling;
    varying vec2 vMotion;
    mat2 turnTyre(){return mat2(journey.y,journey.x,-journey.x,journey.y);}
    `+shader.vertexShader
     .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
       if(rolling>.5)objectNormal.xy=turnTyre()*objectNormal.xy;`)
     .replace('#include <begin_vertex>',`#include <begin_vertex>
       vMotion=journey.zw;
       if(rolling>.5){
        vec2 centre=vec2(position.x>0.?1.376:-1.409,.323);
        transformed.xy=centre+turnTyre()*(transformed.xy-centre);
       }`)
   shader.fragmentShader='varying vec2 vMotion;\n'+shader.fragmentShader
       .replaceAll('uRunning.x','vMotion.x').replaceAll('uRunning.y','vMotion.y')
  }
 }else{
  mat.customProgramCacheKey=()=> 'traffic-distance-v1'
  mat.onBeforeCompile=shader=>{
   shader.vertexShader=`attribute float accent,emission;attribute vec4 journey;
     varying vec3 vMotion;
     `+shader.vertexShader.replace('#include <color_vertex>',`#include <color_vertex>
       vMotion=vec3(emission,journey.zw);
       vColor.xyz=color.xyz*mix(vec3(1.),instanceColor,accent);`)
   shader.fragmentShader='varying vec3 vMotion;\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>',
    `#include <emissivemap_fragment>
     if(vMotion.x<-.5)totalEmissiveRadiance+=vec3(2.36,.028,.01)*(.17+vMotion.y+vMotion.z*1.68);
     else if(vMotion.x>.5)totalEmissiveRadiance+=vec3(3.27,3.46,3.71)*vMotion.y;`)
  }
 }
 obj.name='模拟车流 · '+(kind===8?'SUV':'轿车')+(close?'近景':'远景')
 obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
 obj.frustumCulled=false;obj.castShadow=close;obj.receiveShadow=true
 obj.count=0;obj.visible=false
 return obj
}

function shadows(limit){
 const mat=new T.ShaderMaterial({
  vertexShader:`varying vec2 point;
   void main(){point=uv-.5;
    gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
   }`,
  fragmentShader:`varying vec2 point;
    void main(){vec2 r=max(vec2(0.),abs(point)-vec2(.276,.195));
    gl_FragColor=vec4(.012,.013,.019,.65*(1.-smoothstep(.01,.205,length(r))));}`,
  transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3
 })
 const m=new T.InstancedMesh(new T.PlaneGeometry(5.68,2.85).rotateX(-Math.PI*.5),mat,limit)
 m.instanceMatrix.setUsage(T.DynamicDrawUsage)
 m.name='模拟车流 · 接地阴影'
 m.count=0;m.visible=false;m.frustumCulled=false
 return m
}

export class TrafficModels{
 constructor(scene,limit){
  this.scene=scene
  this.limit=limit
  this.groups=new Map()
  this.matrix=new T.Matrix4()
  this.paint=new T.Color()
  this.shadow=shadows(limit)
  scene.add(this.shadow)
 }
 clear(){
  for(const obj of this.groups.values()){obj.count=0;obj.visible=false}
  this.shadow.count=0;this.shadow.visible=false
 }
 write(cars,cam){
  this.clear()
  const lights=Math.min(1,.082+.9*env.uNight.value+.17*env.uGold.value)
  const close=this.limit<10?29:46
  const m=this.matrix
  for(const c of cars){
   const near=(cam.x-c.x)**2+(cam.z-c.z)**2<close**2
   const key=c.model+(near?10:0)
   let obj=this.groups.get(key)
   if(!obj){
    obj=model(c.model,near,this.limit)
    this.groups.set(key,obj)
    this.scene.add(obj)
   }
   const {u,v,lengthScale:a,widthScale:b,x,y,z}=c
   const sin=Math.sin(-c.travel/.323),cos=Math.cos(-c.travel/.323)
   const ix=obj.count++
   const lamps=obj.geometry.attributes.journey
   lamps.setXYZW(ix,sin,cos,lights,c.braking?1:0)
   m.set(u*a,0,-v*b,x,c.pitch*a,1,c.roll*b,y+.017,v*a,0,u*b,z,0,0,0,1)
   obj.setMatrixAt(ix,m)
   obj.setColorAt(ix,this.paint.setHex(c.color))
   m.elements[13]=y+.04
   this.shadow.setMatrixAt(this.shadow.count++,m)
  }
  for(const obj of this.groups.values()){
   if(!obj.count)continue
   obj.visible=true
   obj.instanceMatrix.needsUpdate=obj.instanceColor.needsUpdate=obj.geometry.attributes.journey.needsUpdate=true
  }
  this.shadow.visible=this.shadow.count>0
  this.shadow.instanceMatrix.needsUpdate=true
 }
}
