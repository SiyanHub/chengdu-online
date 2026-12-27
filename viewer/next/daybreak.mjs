// While native GPU drivers compile the final façade and landmark programs,
// use the actual streamed geometry, with a single short shader. Reuse the same
// buffers and camera. This leaves hit testing, movement and simulation intact.
import * as T from 'three'
import {env} from './atmosphere.js'
const vs=`
attribute vec4 color;
varying vec3 tint,normalW;
varying vec2 tc;
varying float zEye;
uniform vec3 pigment;
uniform float useColors;
void main(){
 vec3 p=position;
 vec3 n=normal;
 tint=mix(pigment,color.rgb,useColors);
 #ifdef USE_INSTANCING
  p=(instanceMatrix*vec4(p,1.)).xyz;
  n=mat3(instanceMatrix)*n;
 #endif
 #ifdef USE_INSTANCING_COLOR
  tint*=instanceColor;
 #endif
 vec4 v=modelViewMatrix*vec4(p,1.);
 tc=uv;
 normalW=mat3(modelMatrix)*n;
 zEye=length(v.xyz);
 gl_Position=projectionMatrix*v;
}`
const fs=`
varying vec3 tint,normalW;
varying vec2 tc;
varying float zEye;
uniform vec3 uHorizon,uSun;
uniform float uGold,uNight,haze;
uniform float land,house;
uniform sampler2D surface;
void main(){
 vec3 c=tint;
 if(land>.5)c*=texture2D(surface,tc).rgb;
 vec3 n=normalize(normalW+vec3(0.,.0001,0.));
 float direct=max(0.,dot(n,uSun));
 vec3 sky=mix(vec3(.62,.71,.78),vec3(.51,.55,.66),uGold)*(.76+.25*n.y);
 vec3 sun=mix(vec3(1.04,.95,.78),vec3(1.44,.79,.38),uGold);
 c*=mix(sky+direct*sun,vec3(.113,.146,.24)*(1.+direct),uNight);
 if(house>.5&&abs(n.y)<.45){
  vec2 grid=tc/vec2(2.85,3.12);
  vec2 band=abs(fract(grid)-.5);
  vec2 panes=smoothstep(vec2(.32,.25),vec2(.36,.29),band);
  float pane=(1.-panes.x)*(1.-panes.y)*(1.-smoothstep(470.,1300.,zEye));
  c=mix(c,vec3(.054,.094,.119)*(1.-uNight*.81),pane*.76);
  c+=vec3(.85,.55,.26)*pane*step(.756,fract(dot(floor(grid),vec2(.381,.786))))*uNight;
 }
 float fog=1.-exp(-haze*haze*zEye*zEye);
 gl_FragColor=vec4(mix(c,uHorizon,clamp(fog,0.,1.)),1.);
 #include <colorspace_fragment>
}`
export class EarlyFrames{
 constructor(renderer,scene,camera){
  this.r=renderer;this.scene=scene;this.c=camera
  this.items=new Map();this.single=null;this.finished=false
  this.tag=document.getElementById('refining')
 }
 material(m){
  const a=m.material,g=m.geometry
  const map=!!(a.map&&!a.alphaTest)
  const wall=g.hasAttribute('evidence')
  const colored=!!a.vertexColors&&g.hasAttribute('color')
  const key=map?a.map.uuid:(wall?'walls':colored?'color':a.color?.getHexString()||'basic')
  let mat=this.items.get(key)
  if(!mat){
   mat=new T.ShaderMaterial({side:T.DoubleSide,vertexShader:vs,fragmentShader:fs,uniforms:{
    ...env,land:{value:+map},house:{value:+wall},surface:{value:map?a.map:null},
    pigment:{value:a.color||new T.Color(0xb9b1a8)},useColors:{value:+colored},haze:{value:0}
   }})
   this.items.set(key,mat)
  }
  mat.uniforms.haze.value=this.scene.fog.density
  return mat
 }
 paint(){
  const r=this.r,world=this.scene,hidden=[],saved=[]
  world.traverseVisible(o=>{
   if(!o.isMesh||o.renderOrder===-999)return
   const a=o.material
   // The controlled car, contact shadow and route are already interactive
   // during shader warm-up. Preserve only their opted-in materials.
   if(a?.userData?.drivePreview)return
   // Use the orchard atlas and the real leaf cutouts even in preview.
   // Rendering these through a flat, opaque override produces green cards.
   if(a?.isMeshLambertMaterial&&a.alphaTest>0&&a.map&&o.isInstancedMesh)return
   // Shop glyphs and decals depend on specialised shaders.
   if(!a||Array.isArray(a)||a.alphaTest>0||a.transparent||a.isShaderMaterial||o.isInstancedMesh&&o.geometry.hasAttribute('species')){
    o.visible=false;hidden.push(o);return
   }
   saved.push([o,a]);o.material=this.material(o)
  })
  const tmp=r.shadowMap.enabled
  try{
   r.shadowMap.enabled=false;r.info.reset()
   r.setRenderTarget(null);r.render(world,this.c)
  }finally{
   r.shadowMap.enabled=tmp
   for(const [obj,mat] of saved)obj.material=mat
   for(const obj of hidden)obj.visible=true
  }
  this.tag.hidden=false
 }
 finish(){
  if(this.finished)return
  this.finished=true;this.tag.hidden=true
  for(const mat of this.items.values())mat.dispose()
  this.items.clear()
 }
}
