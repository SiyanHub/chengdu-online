import {poolUniforms,poolGLSL} from './pools.js';
import * as T from 'three';
import {env,envGLSL} from './atmosphere.js';
import {greens} from './grounds.js';
import {noise} from './facade.js';
export const ocean={
 uMir:{value:null},uMirrorMode:{value:0},uPlane:{value:0},uPV:{value:new T.Matrix4()},uReflect:{value:0},
 uAerial:{value:0},uStreet:{value:1}
};
export const textures={};
export function groundTextures(wake){
 const L=new T.TextureLoader();
 for(const k of ['field','walk','road','slab','tile','brick','roadN','walkN']){
  const tex=L.load('/city/v2/material/'+k+'.jpg',()=>wake());
  if(!k.endsWith('N'))tex.colorSpace=T.SRGBColorSpace;
  tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4;
  textures[k]={value:tex}
 }
}
export function groundStyle(aerial,streets){
 ocean.uAerial.value=+aerial;
 ocean.uStreet.value=+streets;
 env.uStreet.value=+streets
}
const common=`
 varying vec3 vSurface;
`;
export const lakeGLSL=`
 uniform float uMirrorMode,uPlane,uReflect,uAerial;
 uniform sampler2D uMir;
 uniform mat4 uPV;
 vec3 ripples(vec3 p){
  vec2 xy=p.xz;
  float fine=grain2(xy*vec2(4.7,12.3));
  float b=grain2(xy*vec2(1.7,4.6)+fine*.1);
  float w1=grain2(xy*vec2(.87,1.88)+b*.24);
  float w2=grain2(mat2(.52,-.85,.85,.52)*xy*vec2(.43,1.89));
  return vec3(w1-.5,w2-.5,b-.5)*.042+vec3(fine-.5)*.017;
 }
 vec3 lake(vec3 p,vec3 eye,float farMix){
  vec3 waves=ripples(p);
  vec3 st=normalize(vec3(waves.x,1.,waves.y+waves.z*.69));
  vec3 toSky=reflect(eye,st);
  float fl=pow(1.-clamp(-dot(st,eye),0.,1.),3.7);
  vec3 sky=dome(toSky);
  vec3 glitter=mix(vec3(1.04,.86,.57),vec3(1.22,.47,.14),uGold);
  float sun=pow(max(0.,dot(uSun,toSky)),380.);
  vec3 rf=sky*.61;
  if(uReflect>.5){
   vec4 clip=uPV*vec4(p.x,uPlane,p.z,1.);
   vec2 uv=(clip.xy/clip.w)*.5+.5;
   uv+=mix(vec2(.12,.235),vec2(.045,.09),farMix)*(waves.xy+waves.z*.38);
   float edgeFade=smoothstep(.0,.06,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
   vec3 close=texture2D(uMir,clamp(uv,.005,.995)).rgb;
   rf=mix(rf,close,edgeFade*(1.-smoothstep(1.,7.,abs(p.y-uPlane)))*(1.-farMix));
  }
  vec3 bed=mix(vec3(.02,.085,.068),vec3(.013,.056,.049),uGold);
  bed=mix(bed,vec3(.003,.015,.025),uNight);
  vec3 c=bed+rf*mix(.178,.914,fl)*(1.-.38*farMix);
  c*=vec3(.67,.85,.89)+vec3(.19)*uNight;
  c+=glitter*sun*2.32*(1.-uNight);
  c+=vec3(.018,.023,.025)*(waves.z*5.)*(1.-.65*uNight);
  return max(c,vec3(.0001));
 }
`;
const groundCode=common+noise+envGLSL+poolGLSL+greens+lakeGLSL+`
 uniform sampler2D uControl,uGrass,uPave,uRoad;
 vec3 surfaceGlow=vec3(0.);
 vec3 mapColor(vec3 c,vec2 texCoord){
  if(uAerial>.5)return c;
  vec3 marks=texture2D(uControl,texCoord).rgb;
  vec3 eye=vSurface-cameraPosition;
  float dist=length(eye);
  vec2 q=vSurface.xz;
  float high=1.-smoothstep(150.,2100.,dist);
  float farMix=smoothstep(540.,1900.,dist);
  float water=smoothstep(.28,.71,marks.r);
  float isPark=smoothstep(.08,.59,marks.g);
  float crops=smoothstep(.704,.957,marks.g);
  float hill=smoothstep(1100.,3138.,vSurface.y);
  float paved=1.-smoothstep(.077,.19,c.r);
  vec3 wp=texture2D(uPave,q*.175).rgb;
  vec3 turf=texture2D(uGrass,q*.063).rgb;
  vec3 scrub=texture2D(uGrass,mat2(.8,.6,-.6,.8)*q*.009).rgb;
  vec3 rock=texture2D(uGrass,mat2(-.47,.883,-.883,-.47)*vec2(q.x+vSurface.y*.19,q.y+vSurface.y*.43)*.00168).rgb;
  vec3 cliff=texture2D(uPave,vec2(q.x+q.y*.529,vSurface.y+q.x*.032)*.00612).rgb;
  vec3 asph=texture2D(uRoad,q*.137).rgb;
  float soft=grain2(q*.20)*.123+grain2(q*.042)*.112+grain2(q*.0132)*.119;
  vec3 hard=mix(mix(vec3(.69),vec3(1.18),smoothstep(.05,.48,wp)),vec3(.81)+asph*.84,paved);
  vec3 green=mix(vec3(.65),vec3(1.35),smoothstep(vec3(.04),vec3(.31),turf));
  c*=mix(vec3(1.),mix(hard,green,isPark),high);
  float moss=smoothstep(.041,.28,scrub.g);
  c*=.843+soft;
  c*=mix(vec3(1.),vec3(.943,.974,.913)*(.856+moss*.32),isPark);
  // Furrow shading stays inside the mapped agricultural class. Orientation
  // and spacing are a visual approximation, no cadastral lines are implied.
  float field=grain2(q*.0026);
  float dir=field*.382;
  vec2 coords=mat2(.911,.413,-.413,.911)*q;
  float st=coords.x*.917+field*.921;
  float width=fwidth(st);
  float furrows=stripes(st,.168,width);
  float plots=grain2(vec2(coords.x*.055,coords.y*.017));
  float cropTone=grain2(vec2(coords.x*.024,coords.y*.004));
  c*=mix(vec3(1.),mix(vec3(.82,.795,.79),vec3(1.18,1.138,1.06),plots)*vec3(.731+.666*cropTone,1.012,.991)*(1.-.202*furrows*(1.-smoothstep(.26,.89,width))),crops);
  // The surface varies continuously in world coordinates through tile edges.
  float brok=dot(rock,vec3(.42,1.45,.41))+cliff.r*.32;
  float cliffLight=.817+smoothstep(.12,.64,brok)*.453;
  c*=mix(1.,cliffLight,hill*.76+.22*isPark);
  c=garden(c,q,texCoord,marks,wp,turf,dist);
  float riverbank=1.-smoothstep(.061,.33,abs(marks.r-.301));
  c=mix(c,c*vec3(.601,.639,.592),.61*riverbank);
  if(uStreet>.5&&marks.b>.005){
   float occ=grain2(q*.035);
   vec3 lamp=mix(vec3(1.,.476,.175),vec3(1.,.87,.52),smoothstep(.55,.87,occ));
   surfaceGlow+=lamp*(marks.b*marks.b*.43+marks.b*.127)*(.27+.46*occ)*(uNight+.08*uGold);
  }
  if(water>.001){
   if(uMirrorMode>.5)discard;
   vec3 wet=lake(vSurface,eye/dist,farMix);
   c=mix(c,vec3(.005,.012,.012),water);
   surfaceGlow=mix(surfaceGlow,wet,water);
  }
  return c;
 }
`;
export function applyLand(group,control){
 group.userData.control=control;
 const court=group.userData.court={uCourt:{value:null},uCourtOn:{value:0}};
 const mesh=group.children[0],mat=mesh.material;
 control.minFilter=T.LinearMipmapLinearFilter;control.magFilter=T.LinearFilter;control.generateMipmaps=true;control.needsUpdate=true;
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,poolUniforms,ocean,court,{uControl:{value:control},uGrass:textures.field,uRoad:textures.road,uPave:textures.walk});
  sh.vertexShader=common+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vSurface=position+modelMatrix[3].xyz;
  `);
  sh.fragmentShader=groundCode+sh.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
   diffuseColor.rgb=mapColor(diffuseColor.rgb,vMapUv);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=surfaceGlow+localLamps(vSurface,diffuseColor.rgb)*(1.-uAerial);`);
 };
}
export class River {
 constructor(renderer,camera,scene,tiles,water){
  this.r=renderer;this.camera=camera;this.scene=scene;this.tiles=tiles;this.points=water;
  this.mirror=new T.PerspectiveCamera();
  this.rt=new T.WebGLRenderTarget(960,512,{type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType});
  this.rt.texture.name='锦江 · 近水倒影';
  this.tmp=new T.Vector3();
 }
 update(target,d,enabled){
  ocean.uReflect.value=0;
  if(!enabled||d>1700||ocean.uAerial.value>.5)return;
  const c=this.camera,r=this.r,m=this.mirror;
  const east=target.x,south=target.z;
  let best=Infinity,surf=null;
  const cutoff=Math.max(210,Math.min(900,d*1.15));
  // A landscaped pond can sit below the raw DEM samples. Its exact
  // height takes precedence when its detailed shoreline is actually drawn.
  if(this.tiles.places){
   for(const g of this.tiles.places.groups.values())if(g.visible)
   for(const mesh of g.children)if(mesh.userData.place?.mirror){
    for(const [x,z,y] of mesh.userData.place.mirror){
     const dx=east-x,dz=south-z,dist=dx*dx+dz*dz;
     if(dist>=best||dist>cutoff*cutoff)continue;
     this.tmp.set(x,y,z).project(c);
     if(this.tmp.z>1||this.tmp.z<-1||Math.abs(this.tmp.x)>1.23||Math.abs(this.tmp.y)>1.32)continue;
     best=dist;surf=y
    }
   }
  }
  const bias=surf!==null?Math.min(98,cutoff*.3):0;
  if(bias)best=Math.max(0,Math.sqrt(best)-bias)**2;
  for(const k of this.tiles.want){
   const a=this.points[k];if(!a)continue;
   for(const p of a){
    const dx=east-p[0],dz=south-p[1],dist=dx*dx+dz*dz;
    if(dist>=best||dist>cutoff*cutoff)continue;
    this.tmp.set(p[0],p[2],p[1]).project(c);
    if(this.tmp.z>1||this.tmp.z<-1||Math.abs(this.tmp.x)>1.4||Math.abs(this.tmp.y)>1.46)continue;
    best=dist;surf=p[2]
   }
  }
  if(Math.hypot(east-1926,south-1732)<180)surf=-12.44;
  if(surf===null||surf>=c.position.y-1)return;
  const step=innerWidth>1700?1280:innerWidth<740?512:960;
  this.rt.setSize(step,Math.round(step/c.aspect));
  const look=c.getWorldDirection(new T.Vector3());
  m.position.copy(c.position);m.position.y=2*surf-c.position.y;
  m.up.set(0,1,0).applyQuaternion(c.quaternion);m.up.y*=-1;
  look.y*=-1;m.lookAt(look.add(m.position));m.updateMatrixWorld(true);
  m.near=c.near;m.far=c.far;m.projectionMatrix.copy(c.projectionMatrix);
  ocean.uPlane.value=surf;ocean.uPV.value.multiplyMatrices(m.projectionMatrix,m.matrixWorldInverse);
  // Oblique near clipping, adapted from the MIT three.js Reflector by the Three.js authors.
  const plane=new T.Plane(new T.Vector3(0,1,0),-surf+.09).applyMatrix4(m.matrixWorldInverse);
  const a=plane.normal,b=new T.Vector4(a.x,a.y,a.z,plane.constant);
  const p=m.projectionMatrix.elements,q=new T.Vector4((Math.sign(b.x)+p[8])/p[0],(Math.sign(b.y)+p[9])/p[5],-1,(1+p[10])/p[14]);
  b.multiplyScalar(2/b.dot(q));p[2]=b.x;p[6]=b.y;p[10]=b.z+1;p[14]=b.w;
  m.projectionMatrixInverse.copy(m.projectionMatrix).invert();
  const old=r.getRenderTarget(),auto=r.shadowMap.autoUpdate;
  r.shadowMap.autoUpdate=false;ocean.uMirrorMode.value=1;ocean.uMir.value=null;
  try{
   r.setRenderTarget(this.rt);r.render(this.scene,m);
   ocean.uReflect.value=1
  }finally{
   ocean.uMirrorMode.value=0;ocean.uMir.value=this.rt.texture;
   r.setRenderTarget(old);r.shadowMap.autoUpdate=auto
  }
 }
}