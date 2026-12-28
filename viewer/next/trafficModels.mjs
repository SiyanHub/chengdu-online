import * as T from 'three'
import {vehicle} from './car.mjs'
import {curbModel} from './driveModel.mjs'
import {env} from './atmosphere.js'

// Identify complete lens triangles in the existing model. A vertex mask
// alone would also catch the right end of the full-width light bar.
function movingParts(g){
 const {position:p,finish:f}=g.attributes
 const flags=new Uint8Array(p.count)
 for(let i=0;i<g.userData.wheelStart;i+=3){
  const type=f.getX(i)
  if(type!==8&&type!==4)continue
  const right=Math.min(p.getZ(i),p.getZ(i+1),p.getZ(i+2))
  if(right<.395)continue
  if(type===4&&Math.min(p.getY(i),p.getY(i+1),p.getY(i+2))<.7)continue
  flags.fill(2,i,i+3)
 }
 flags.fill(1,g.userData.wheelStart)
 g.setAttribute('rolling',new T.BufferAttribute(flags,1))
}

// One batch for each body and detail level. Reuse the player's bodywork and
// plate atlas nearby. The last four pieces of the batched model are wheels.
function model(kind,close,limit){
 const obj=close?curbModel(kind,false,limit):
  new T.InstancedMesh(vehicle(kind,true),new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),limit)
 const g=obj.geometry,mat=obj.material
 g.setAttribute('journey',new T.InstancedBufferAttribute(new Float32Array(4*limit),4).setUsage(T.DynamicDrawUsage))
 g.setAttribute('steering',new T.InstancedBufferAttribute(new Float32Array(4*limit),4).setUsage(T.DynamicDrawUsage))
 if(close){
  movingParts(g)
  const base=mat.onBeforeCompile
  mat.customProgramCacheKey=()=> 'traffic-coach-v2'
  mat.onBeforeCompile=(shader,renderer)=>{
   base.call(mat,shader,renderer)
   shader.vertexShader=`attribute vec4 journey;attribute float rolling;
    attribute vec4 steering;
    varying vec3 vMotion;varying vec4 vPanel;
    mat2 turnTyre(){return mat2(journey.y,journey.x,-journey.x,journey.y);}
    // Inner and outer front tyres steer at different angles on a bend.
    mat2 frontAxle(){
     vec2 d=normalize(vec2(steering.y-sign(position.z)*.304*steering.x,steering.x));
     return mat2(d.x,d.y,-d.y,d.x);
    }
    `+shader.vertexShader
     .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
       if(rolling==1.){
        objectNormal.xy=turnTyre()*objectNormal.xy;
        if(position.x>0.)objectNormal.xz=frontAxle()*objectNormal.xz;
       }`)
     .replace('#include <begin_vertex>',`#include <begin_vertex>
       vMotion=vec3(journey.zw,rolling==2.?steering.z:0.);
       vPanel=vec4(position,steering.w);
       if(rolling==1.){
        vec3 hub=vec3(position.x>0.?1.376:-1.409,.323,sign(position.z)*.847);
        transformed-=hub;
        transformed.xy=turnTyre()*transformed.xy;
        if(position.x>0.)transformed.xz=frontAxle()*transformed.xz;
        transformed+=hub;
       }`)
     .replace('instanceMatrix*vec4(position,1.)','instanceMatrix*vec4(transformed,1.)')
   shader.fragmentShader='varying vec3 vMotion;varying vec4 vPanel;\n'+shader.fragmentShader
       .replaceAll('uRunning.x','vMotion.x').replaceAll('uRunning.y','vMotion.y')
       .replace('outgoingLight=mix(outgoingLight,reflection,amount);',`
        // A broad sky highlight separates curved shoulders and dark windows
        // at grazing angles. Share the same day, sunset and night lighting.
        float band=exp2(-114.*(R.y+.034)*(R.y+.034));
        reflection+=uHorizon*(.11+.14*fresnel)*band*(1.-.41*uNight);
        float seal=0.;
        if(glass){
         // The same side glass runs from the belt to the roof on both
         // bodies. Rubber surrounds and fixed rear quarters break it up.
         float k=vPanel.w;
         float h=mix(.46,.71,k),t=(vPanel.y-.954)/h;
         float z=abs(vPanel.z);
         float brightness=dot(reflection,vec3(.2126,.7152,.0722));
         reflection=mix(vec3(brightness),reflection,.59);
         reflection*=.57+.34*smoothstep(-.15,.87,t);
         if(t>=0.&&t<=1.&&z<.904&&z>mix(.827,.704,t)){
          float front=mix(1.093,.204,t),rear=mix(-1.468,-1.713,k)+mix(.59,.184,k)*t;
          float edge=min(min(front-vPanel.x,vPanel.x-rear),min(t,1.-t)*h);
          float pillar=abs(vPanel.x+mix(.31,.372,t))-.078;
          if(k>.5)pillar=min(pillar,abs(vPanel.x+1.21-.086*t)-.025);
          if(edge>-.048)seal=1.-smoothstep(.011,.025,min(edge,pillar));
          if(vPanel.x<-.32)amount*=.71;
         }
        }
        outgoingLight=mix(outgoingLight,reflection,amount+.042*band);
        outgoingLight=mix(outgoingLight,vec3(.009,.013,.017),seal);`)
       .replace('#include <opaque_fragment>',`
        if(vMotion.z>.01)outgoingLight=mix(outgoingLight,vec3(5.1,1.15,.02),vMotion.z);
        #include <opaque_fragment>`)
  }
 }else{
  mat.customProgramCacheKey=()=> 'traffic-distance-v2'
  mat.onBeforeCompile=shader=>{
   shader.vertexShader=`attribute float accent,emission;attribute vec4 journey;attribute vec4 steering;
     varying vec4 vMotion;
     `+shader.vertexShader.replace('#include <color_vertex>',`#include <color_vertex>
       vMotion=vec4(emission,journey.zw,abs(emission)>.5&&position.z>.26?steering.z:0.);
       vColor.xyz=color.xyz*mix(vec3(1.),instanceColor,accent);`)
   shader.fragmentShader='varying vec4 vMotion;\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>',
    `#include <emissivemap_fragment>
     if(vMotion.w>.5)totalEmissiveRadiance+=vec3(4.1,.95,.02);
     else if(vMotion.x<-.5)totalEmissiveRadiance+=vec3(2.36,.028,.01)*(.17+vMotion.y+vMotion.z*1.68);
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
    float tyre=length((abs(point)-vec2(.245,.297))*vec2(1.52,1.));
    float alpha=.63*(1.-smoothstep(.01,.205,length(r)));
    gl_FragColor=vec4(.012,.013,.019,max(alpha,.83*(1.-smoothstep(.021,.089,tyre))));}`,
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
   lamps.setXYZW(ix,sin,cos,lights,c.stopLight??+c.braking)
   const steer=c.steer??0,lit=c.indicating&&c.flash<.36
   obj.geometry.attributes.steering.setXYZW(ix,Math.sin(steer),Math.cos(steer),+lit,+(c.model===8))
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
   obj.geometry.attributes.steering.needsUpdate=true
  }
  this.shadow.visible=this.shadow.count>0
  this.shadow.instanceMatrix.needsUpdate=true
 }
}
