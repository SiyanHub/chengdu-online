import {lightTick} from './pools.js';
import * as T from 'three';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import {Composer} from './post.js';

const v=(x,y,z)=>new T.Vector3(x,y,z);
const phases={
 day:   {light:[-.62,.93,.5],sun:0xffefd4,ev:3.6,sky:0xd0e8ff,bounce:0xb4ad93,ambient:1.71,fog:0xb7cdda,mist:5900,exposure:1.08,gold:0,night:0},
 gold:  {light:[-.775,.365,-.593],sun:0xffb56d,ev:4.52,sky:0xaccbff,bounce:0xb4a191,ambient:1.24,fog:0xe9cbb8,mist:4650,exposure:1.05,gold:1,night:0},
 night: {light:[-.42,.81,-.67],sun:0x93bcff,ev:.52,sky:0x7596d4,bounce:0x8f7274,ambient:.5,fog:0x344969,mist:3700,exposure:.86,gold:0,night:1}
};
const pixel=new T.DataTexture(new Uint8Array([130,168,210,255]),1,1);
pixel.needsUpdate=true;
export const env={
 uRaySteps:{value:14},uSky:{value:pixel},uSkyLive:{value:0},uSun:{value:v(0,1,0)},uHorizon:{value:new T.Color()},
 uGold:{value:0},uNight:{value:0},uLightDir:{value:0},uStreet:{value:1},uTime:{value:0}
};
export const envGLSL=`
uniform sampler2D uSky;
uniform float uSkyLive,uGold,uNight,uLightDir,uStreet,uTime;
uniform vec3 uSun,uHorizon;
vec3 dome(vec3 d){
 float v=max(d.y,0.);
 float az=atan(d.z,d.x);
 float glow=pow(max(0.,dot(d,uSun)),6.);
 float elev=asin(min(1.,v));
 float y=0.5+elev*.3183099;
 vec2 uv=vec2(fract(.5996+(az-uLightDir)*.15915494),max(.501,y));
 // atan wraps at the meridian. Implicit derivatives there sampled a solar-polluted mip.
 vec3 e=textureLod(uSky,uv,.43).rgb;
 e=clamp(e,vec3(0.),vec3(9.));
 vec3 cool=e*vec3(1.01,1.17,1.31);
 vec3 pink=vec3(1.15,.58,.31);
 vec3 dusk=e*mix(vec3(.65,.60,.68),vec3(.27,.4,.65),smoothstep(.0,.51,v));
 dusk*=mix(vec3(.86,1.,1.14),vec3(1.5,.98,.66),glow);
 dusk+=glow*pink*(.29+.37*pow(1.-v,3.));
 vec3 c=mix(cool,dusk,uGold);
 vec3 night=mix(vec3(.032,.075,.179),vec3(.004,.012,.037),pow(v,.39));
 night+=e*vec3(.014,.016,.03)*smoothstep(.0,.25,v)+vec3(.11,.034,.014)*glow;
 c=mix(c,night,uNight);
 c=mix(mix(uHorizon,vec3(.10,.25,.55)*(1.-.94*uNight),v),c,uSkyLive);
 c=mix(uHorizon,c,smoothstep(.002,.17,v)*.74+smoothstep(.0,.062,v)*.26);
 return c;
}
`;
function skyDome(scene){
 const sky=new T.Mesh(new T.SphereGeometry(1,32,24),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,depthTest:false,uniforms:env,
  vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:envGLSL+`
   varying vec3 dir;
   void main(){
    vec3 d=normalize(dir),c=dome(d);
    float a=dot(d,normalize(vec3(uSun.x,mix(.165,uSun.y,1.-uGold),uSun.z)));
    c+=vec3(1.,.61,.27)*(.4*pow(max(a,0.),85.)+7.*smoothstep(.99992,.999986,a))*(1.-uNight);
    gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
   }
  `
 }));
 sky.renderOrder=-999;sky.frustumCulled=false;scene.add(sky);return sky
}
const photos=new Map();
export function initScene(host,wake){
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',alpha:false,preserveDrawingBuffer:false});
 const low=innerWidth<740||!renderer.extensions.has('EXT_color_buffer_float');
 renderer.setPixelRatio(Math.min(devicePixelRatio,low?1.6:1.8));
 renderer.setSize(innerWidth,innerHeight,false);
 host.appendChild(renderer.domElement);
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,1,500000);
 const sky=skyDome(scene);
 scene.fog=new T.FogExp2(0xe4eff0,.00012);
 const sun=new T.DirectionalLight(0xfff1de,3.2);sun.castShadow=true;
 const size=low?2048:4096;
 sun.shadow.mapSize.set(size,size);sun.shadow.bias=-.000022;sun.shadow.normalBias=.28;sun.shadow.radius=1.55;
 const fill=new T.HemisphereLight(0xe4f1ff,0xc6c1b3,1.37);scene.add(fill,sun,sun.target);
 const pass=new Composer(renderer,camera,scene,env,low);
 let phase=phases.gold,mode='';
 const direction=v(0,1,0);
 function setTime(t){
  mode=t;phase=phases[t]||phases.gold;
  direction.fromArray(phase.light).normalize();
  sun.color.setHex(phase.sun);sun.intensity=phase.ev;
  fill.color.setHex(phase.sky);fill.groundColor.setHex(phase.bounce);fill.intensity=phase.ambient;
  scene.fog.color.setHex(phase.fog);
  env.uHorizon.value.copy(scene.fog.color);env.uGold.value=phase.gold;env.uNight.value=phase.night;
  env.uSun.value.copy(direction);env.uLightDir.value=Math.atan2(direction.z,direction.x);
  pass.exposure=phase.exposure;
  if(!photos.has(t)){
   const task=new HDRLoader().loadAsync('/city/v2/sky/'+t+'.hdr').then(tex=>{
    tex.wrapS=T.RepeatWrapping;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;return tex
   });
   photos.set(t,task)
  }
  photos.get(t).then(tex=>{
   if(t!==mode)return;
   env.uSky.value=tex;env.uSkyLive.value=1;wake();
  }).catch(e=>{console.warn('环境光未载入',e);photos.delete(t)});
  wake()
 }
 function light(center,dist,shadow){
  const a=Math.max(170,Math.min(2850,dist*1.09)),c=sun.shadow.camera;
  const use=dist<8200&&shadow;
  if(sun.castShadow!==use){sun.castShadow=use;renderer.shadowMap.enabled=use}
  c.left=c.bottom=-a;c.right=c.top=a;c.near=100;c.far=11600;c.updateProjectionMatrix();
  sun.shadow.normalBias=Math.max(.078,Math.min(.65,a/size*1.3));
  sun.position.copy(center).addScaledVector(direction,5600);sun.target.position.copy(center);sun.target.updateMatrixWorld();
  camera.near=camera.userData.eye ? .143 : Math.max(.39,dist*.0023);camera.far=Math.max(23000,dist*2.9+17000);
  camera.updateProjectionMatrix();sky.position.copy(camera.position);sky.scale.setScalar(camera.far*.4);
  scene.fog.density=dist>22500?0:1/Math.max(phase.mist,dist*4.2);
 }
 const draw=(motion=false)=>{lightTick(env.uNight.value+env.uGold.value*.081);pass.render(-1,motion)};
 return {renderer,scene,camera,light,setTime,draw,pass}
}
