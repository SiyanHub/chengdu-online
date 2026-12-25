import * as T from 'three'
import {env} from './atmosphere.js'
import {poolGLSL,poolUniforms} from './pools.js'
import {fitting} from './fittings.mjs'

function polished(){
 const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
 m.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,poolUniforms)
  const code='varying float vLum;varying vec3 vAnchor;\n'
  sh.vertexShader='attribute float power;'+code+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vLum=power;
   vAnchor=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;`)
  sh.fragmentShader=code+'uniform float uGold,uNight;\n'+poolGLSL+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=localLamps(vAnchor,diffuseColor.rgb);
   totalEmissiveRadiance+=vLum*(diffuseColor.rgb+vec3(.147,.068,.008))*(uNight+uGold*.248+.102);
  `)
 }
 return m
}
export class Fixtures{
 constructor(scene){
  this.scene=scene;this.material=polished();this.groups=new Map
  this.records=[];this.volume=0
  this.prop=(...a)=>this.records.push(a)
 }
 begin(){this.records.length=0;this.volume=0}
 obscure(){for(const group of this.groups.values())group.visible=false}
 flush(eye){
  const groups=this.groups,small=innerWidth<720
  for(const m of groups.values()){m.visible=false;m.count=0}
  const list=this.records.map(a=>[Math.hypot(a[0]-eye.x,a[1]-eye.y,a[2]-eye.z),a])
  list.sort((a,b)=>a[0]-b[0])
  const limit=small?131000:411000
  for(const [dist,[x,y,z,u,v,label,k]] of list){
   if(dist>(label==='crimson'?98:Math.min(96,k*78))||this.volume>=limit)continue
   let m=groups.get(label)
   if(!m){
    const geometry=fitting(label)
    m=new T.InstancedMesh(geometry,this.material,small?256:512)
    m.instanceMatrix.setUsage(T.DynamicDrawUsage)
    m.name='街沿 · '+label;m.count=0;m.visible=false;m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true
    this.scene.add(m)
    groups.set(label,m)
   }
   if(m.count>=m.instanceMatrix.count)continue
   const matrix=m.instanceMatrix.array,i=16*m.count++
   matrix[i]=u*k;matrix[i+1]=0;matrix[i+2]=v*k;matrix[i+3]=0
   matrix[i+4]=0;matrix[i+5]=k;matrix[i+6]=0;matrix[i+7]=0
   matrix[i+8]=-v*k;matrix[i+9]=0;matrix[i+10]=u*k;matrix[i+11]=0
   matrix[i+12]=x;matrix[i+13]=y;matrix[i+14]=z;matrix[i+15]=1
   this.volume+=m.geometry.index.count/3;m.visible=true
  }
  for(const m of groups.values()){
   if(!m.count)continue
   m.instanceMatrix.clearUpdateRanges()
   m.instanceMatrix.addUpdateRange(0,m.count*16);m.instanceMatrix.needsUpdate=true
  }
 }
}