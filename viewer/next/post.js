import * as T from 'three';
const vertexShader=`varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const basic=`
 varying vec2 p;
 uniform sampler2D image;
 uniform vec2 px;
 uniform float uNight,uGold;
`;
const down=basic+`
 uniform float first;
 vec3 choose(vec2 d){
  vec3 c=texture2D(image,p+d*px).rgb;
  float br=max(max(c.r,c.g),c.b);
  return first<.5?c:min(vec3(5.),c)*smoothstep(.70-uNight*.43,1.9-uNight*.82,br);
 }
 void main(){
  vec3 c=choose(vec2(0.))*4.+choose(vec2(1.5,1.5))+choose(vec2(-1.5,1.5))+choose(vec2(1.5,-1.5))+choose(vec2(-1.5,-1.5));
  gl_FragColor=vec4(c*.125,1.);
 }
`;
const fragmentShader=basic+`
 uniform sampler2D zTex,glow,fineGlow,history,picked;
 uniform float highlight;
 uniform int taps;
 uniform float sampleIndex,collect;
 uniform vec2 clip,principal;
 uniform float focal,exposure,amount;
 float distAt(vec2 q){
  float z=textureLod(zTex,q,0.).r;
  return (clip.x*clip.y)/(clip.y-z*(clip.y-clip.x));
 }
 float marked(vec2 q){
  return 1.-step(.99999994,textureLod(picked,q,0.).r);
 }
 vec3 outline(vec3 result){
  if(highlight<.5)return result;
  float depth=textureLod(picked,p,0.).r;
  float z=(clip.x*clip.y)/(clip.y-depth*(clip.y-clip.x));
  float here=marked(p),rim=0.,glowR=0.;
  if(here<.5)return result;
  vec2 d=vec2(.9834,.1816);
  for(int i=0;i<8;i++){
   rim=max(rim,1.-marked(p+d*(1.75*highlight)*px));
   glowR+=1.-marked(p+d*(4.6*highlight)*px);
   d=mat2(.7071,.7071,-.7071,.7071)*d;
  }
  float occ=smoothstep(2.+z*.0028,3.+z*.0045,z-distAt(p));
  vec3 fill=vec3(1.,.47,.22),ink=vec3(1.,.71,.41);
  float crease=smoothstep(.1,.7,rim);
  result=mix(result,fill,(.096+.048*uNight)*(1.-occ));
  result=mix(result,fill,(1.-occ)*glowR*.055);
  return mix(result,ink,crease*(.98-occ*.70));
 }
 vec3 pos(vec2 q){
  float z=distAt(q);
  return vec3((q-principal)*z/(px*focal),-z);
 }
 float grain(vec2 v){
  return fract(52.982*.99999*fract(dot(v,vec2(.06711056,.00583715))));
 }
 float occlusion(){
  vec3 c=pos(p);
  if(-c.z>3600.||amount<.01)return 1.;
  vec2 dx=vec2(px.x,0.),dy=vec2(0.,px.y);
  vec3 l=c-pos(p-dx),r=pos(p+dx)-c,t=pos(p+dy)-c,b=c-pos(p-dy);
  vec3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t));
  float phi=grain(gl_FragCoord.xy)*6.283185+sampleIndex*2.400494;
  vec2 d=vec2(cos(phi),sin(phi));
  float radius=clamp(-c.z*.014+2.15,2.15,22.);
  float cap=clamp(focal*radius/max(1.,-c.z),4.,63.);
  float total=0.;
  for(int i=0;i<taps;i++){
   float s=(float(i)+.65)/float(taps);
   vec2 tap=p+floor(d*(1.5+cap*s*s)+.5)*px;
   vec3 delta=pos(tap)-c;
   float v2=dot(delta,delta)+.000001;
   float scale=1.-smoothstep(.05,1.,v2/(radius*radius));
   total+=max(0.,dot(n,delta)*inversesqrt(v2)-.11)*scale;
   d=mat2(-.7373689,.6754903,-.6754903,-.7373689)*d;
  }
  return 1.-clamp(total*(.158*amount)*(15./float(taps)),0.,.62)*(1.-smoothstep(850.,3600.,-c.z));
 }
 vec3 grade(vec3 c){
  c=max(c,vec3(0.))*exposure;
  float l=dot(c,vec3(.2126,.7152,.0722));
  vec3 pre=mix(vec3(l),c,1.12-.09*uGold+.04*uNight);
  pre*=mix(vec3(.92,.98,1.07),vec3(1.06,1.,.96),smoothstep(.036,.56,l));
  pre=max(vec3(.0005),pre-.003);
  vec3 q=(pre*(1.89*pre+.106))/(pre*(1.74*pre+.63)+.179);
  return mix(q,vec3(dot(q,vec3(.3,.62,.08))),.12*smoothstep(.7,3.,l));
 }
 void main(){
  vec3 c=texture2D(image,p).rgb;
  c*=occlusion();
  vec3 bloom=texture2D(glow,p).rgb*.64+texture2D(fineGlow,p).rgb*.36;
  c+=bloom*(.095+.045*uGold+.33*uNight);
  float vign=dot(p-.5,p-.5);
  c*=1.-.40*vign;
  vec3 result=outline(grade(c));
  if(collect>.5){
   vec3 prev=texture2D(history,p).rgb;
   // Average after highlight roll-off in linear light. Preserve precision in dim lanes.
   if(sampleIndex>.5)result=mix(prev*prev,result,1./(1.+sampleIndex));
   gl_FragColor=vec4(sqrt(clamp(result,vec3(0.),vec3(1.))),1.);
   return;
  }
  gl_FragColor=vec4(result,1.);
  #include <colorspace_fragment>
  gl_FragColor.rgb+=(grain(gl_FragCoord.xy)-.5)/294.;
 }`;
function make(mat){return new T.ShaderMaterial({...mat,vertexShader,depthWrite:false,depthTest:false})}
// Rotated subpixel pattern. One sample per idle frame, never reuse history
// across a camera move, changed tile, light change or selection.
const pattern=[[1,-3],[-1,3],[-3,-1],[3,1],[-1,-1],[1,1],[3,-3],[-3,3],[0,-2],[0,2],[2,0],[-2,0],[2,2],[-2,-2],[2,-2],[-2,2]];
const present=basic+`
 void main(){
  vec3 rgb=texture2D(image,p).rgb;
  gl_FragColor=vec4(rgb*rgb,1.);
  #include <colorspace_fragment>
 }`;
export class Composer{
 get settled(){return !this.enabled||!this.moving&&this.done>=this.budget}
 progress(time){
  if(this.settled||time<this.since+125)return;
  this.render(this.done++);
 }
 constructor(renderer,camera,scene,env,low){
  this.camera=camera;this.scene=scene;this.renderer=renderer;this.exposure=1;
  const params=new URLSearchParams(location.search);
  this.enabled=!params.has('basic')&&renderer.extensions.has('EXT_color_buffer_float');
  if(!this.enabled)return;
  this.scene2=new T.Scene();this.cam2=new T.OrthographicCamera(-1,1,1,-1,0,1);
  this.size=new T.Vector2();
  const newRT=()=>new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false});
  this.sceneRT=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),samples:low?0:Math.min(4,renderer.capabilities.maxSamples)});
  // Separate storage keeps MSAA and subpixel sampling for stationary views.
  this.quick=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)})
  this.fast=!params.has('fixedQuality')
  this.moving=false;this.shadowAge=-Infinity;this.shadowAt=new T.Vector3()
  this.maxPixels=low?1230000:2270000
  this.pickScene=new T.Scene();
  this.mask=new T.WebGLRenderTarget(1,1,{depthBuffer:true,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),format:T.RedFormat,type:T.UnsignedByteType});
  this.done=0;this.since=0;
  this.count=params.has('aa')?Math.min(16,Math.max(0,Math.floor(+params.get('aa'))||0)):low?3:8;
  this.swap=[0,1].map(()=>new T.WebGLRenderTarget(1,1,{depthBuffer:false,type:T.UnsignedByteType}));
  this.present=make({uniforms:{image:{value:null}},fragmentShader:present});
  this.bright=newRT();this.wide=newRT();this.blur=newRT();
  const uniforms={px:{value:new T.Vector2()},uGold:env.uGold,uNight:env.uNight,image:{value:this.sceneRT.texture}};
  this.bm=make({uniforms:{...uniforms,first:{value:1}},fragmentShader:down});
  this.out=make({uniforms:{...uniforms,taps:{value:15},highlight:{value:0},picked:{value:null},image:{value:this.sceneRT.texture},zTex:{value:this.sceneRT.depthTexture},glow:{value:this.blur.texture},fineGlow:{value:this.bright.texture},principal:{value:new T.Vector2(.5,.5)},clip:{value:new T.Vector2()},focal:{value:0},exposure:{value:1},history:{value:null},collect:{value:0},sampleIndex:{value:0},amount:{value:params.has('noao')?0:1}},fragmentShader});
  this.quad=new T.Mesh(new T.PlaneGeometry(2,2),this.out);this.quad.frustumCulled=false;this.scene2.add(this.quad);
  renderer.info.autoReset=false;
 }
 render(idx=-1,motion=false){
  const r=this.renderer,c=this.camera;
  if(!this.enabled){r.render(this.scene,c);return}
  r.getDrawingBufferSize(this.size);
  this.moving=!!(this.fast&&motion&&idx===-1)
  const rt=this.moving?this.quick:this.sceneRT
  const k=this.moving?Math.min(1,Math.sqrt(this.maxPixels/(this.size.x*this.size.y))):1
  const w=Math.max(1,Math.round(this.size.x*k)),h=Math.max(1,Math.round(this.size.y*k))
  if(w!==rt.width||h!==rt.height)rt.setSize(w,h)
  this.bright.setSize(Math.max(1,w>>2),Math.max(1,h>>2))
  this.wide.setSize(Math.max(1,w>>3),Math.max(1,h>>3))
  this.blur.setSize(Math.max(1,w>>4),Math.max(1,h>>4))
  this.out.uniforms.image.value=rt.texture;this.out.uniforms.zTex.value=rt.depthTexture
  this.out.uniforms.taps.value=this.moving?9:15
  const tmp=r.shadowMap.autoUpdate;
  if(idx===-1){
   this.since=performance.now();this.done=0;
   if(this.moving&&this.since-this.shadowAge<32&&c.position.distanceToSquared(this.shadowAt)<3.24)r.shadowMap.autoUpdate=false
   else {this.shadowAge=this.since;this.shadowAt.copy(c.position)}
   this.budget=w*h>9e6?0:w*h>4.6e6?Math.min(this.count,4):this.count;
  }else{
   const [x,y]=pattern[idx],e=c.projectionMatrix.elements;
   e[8]+=x*.244/w;e[9]+=y*.244/h;
   c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
   r.shadowMap.autoUpdate=false;
  }
  r.info.reset();r.setRenderTarget(rt);
  try{
   r.render(this.scene,c)
   const active=this.pickScene.children.length>0;
   this.out.uniforms.highlight.value=active?Math.min(1.8,r.getPixelRatio()):0;
   this.out.uniforms.picked.value=active?this.mask.depthTexture:null;
   if(active){
    this.mask.setSize(w,h);
    r.setRenderTarget(this.mask);r.clear();r.render(this.pickScene,c)
   }
  }
  finally{if(idx!==-1)c.updateProjectionMatrix();r.shadowMap.autoUpdate=tmp}
  this.quad.material=this.bm;
  for(const [src,dest] of [[rt,this.bright],[this.bright,this.wide],[this.wide,this.blur]]){
   this.bm.uniforms.image.value=src.texture;this.bm.uniforms.first.value=src===rt?1:0;
   this.bm.uniforms.px.value.set(1/src.width,1/src.height);
   r.setRenderTarget(dest);r.render(this.scene2,this.cam2)
  }
  const u=this.out.uniforms;
  u.principal.value.set(.5-.5*c.projectionMatrix.elements[8],.5-.5*c.projectionMatrix.elements[9]);
  u.px.value.set(1/w,1/h);u.clip.value.set(c.near,c.far);u.focal.value=h/(2*Math.tan(c.fov*Math.PI/360));u.exposure.value=this.exposure;
  u.collect.value=idx===-1?0:1;u.sampleIndex.value=Math.max(idx,0);
  this.quad.material=this.out;
  if(idx!==-1){
   const dst=this.swap[idx%2],prev=this.swap[1-idx%2];
   dst.setSize(w,h);u.history.value=prev.texture;
   r.setRenderTarget(dst);r.render(this.scene2,this.cam2);
   this.present.uniforms.image.value=dst.texture;this.quad.material=this.present;
   if(idx%2===0&&idx+1<this.budget){r.setRenderTarget(null);return}
  }else u.history.value=null;
  r.setRenderTarget(null);r.render(this.scene2,this.cam2)
 }
}