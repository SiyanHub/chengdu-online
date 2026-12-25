import * as T from 'three';
import {get} from './render.js';
import {crown,orchard,palette} from './nursery.mjs';

function impostor(shader){
 shader.vertexShader='attribute float species;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
  vec3 off=normalize(cameraPosition-instanceMatrix[3].xyz);
  vec3 right=normalize(vec3(off.z+.0001,0.,-off.x));
  vec3 up=normalize(cross(off,right));
  float w=instanceMatrix[0].x,h=instanceMatrix[1].y;
  float alpha=asin(clamp(abs(off.y),0.,1.));
  float band=floor(alpha*1.909859+.5);
  float aspect=length(vec2(cos(alpha)*h,sin(alpha)*w));
  vec3 transformed=(right*position.x*w+up*position.y*aspect)/vec3(w,h,w);
  vMapUv=(vec2(species,band)+uv)*.25;`);
}
import {sprig} from './sprigs.mjs';
import {env} from './atmosphere.js';
function closeMaterial(type){
 const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,map:sprig(type),alphaTest:.335,alphaToCoverage:true});
 mat.onBeforeCompile=sh=>{
  sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_begin>',`#include <normal_fragment_begin>
  normal=normalize(vNormal);`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  if(vMapUv.x<.03&&vMapUv.y<.03) diffuseColor.rgb=vec3(.138,.093,.053)*(.62+diffuseColor.g*2.4);else diffuseColor.rgb*=1.045;`);
 };
 return mat;
}
function grove(renderer,scene,n){
 const atlas=orchard(renderer),map=atlas.texture;
 const material=new T.MeshLambertMaterial({map,alphaTest:.245,side:T.DoubleSide});
 const shadowMat=new T.MeshDepthMaterial({map,alphaTest:.35,depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
 shadowMat.onBeforeCompile=impostor;
 material.onBeforeCompile=sh=>{
  impostor(sh);
  sh.uniforms.treeSun=env.uSun;
  // Sample the sunlit surface, not the centre plane. Otherwise the shadow
  // proxy cuts a hard diagonal into every distant tree.
  sh.vertexShader='uniform vec3 treeSun;\n'+sh.vertexShader.replace('#include <shadowmap_vertex>',`
   #if defined(USE_SHADOWMAP)
    worldPosition.xyz+=treeSun*max(.31*w,.28*h);
   #endif
   #include <shadowmap_vertex>`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',`
   vec4 tex=texture2D(map,vMapUv);
   diffuseColor.a=tex.a;
   vec3 packedN=tex.rgb/max(.001,tex.a);
   float bark=1.-step(.149,packedN.z);
   diffuseColor.rgb=mix(diffuseColor.rgb*max(.13,(packedN.z-.136)*1.17),vec3(.109,.07,.037),bark);
  `).replace('#include <normal_fragment_begin>',`#include <normal_fragment_begin>
   vec2 q=clamp(packedN.xy*2.-1.,vec2(-1.),vec2(1.));
   vec3 ns=vec3(q,sqrt(max(.03,1.-dot(q,q))));
   normal=normalize(ns*.918+(viewMatrix*vec4(.0,.429,.0,.0)).xyz);
  `);
 };
 const geom=new T.PlaneGeometry(1.18,1.18);
 geom.setAttribute('species',new T.InstancedBufferAttribute(new Uint8Array(n),1));
 const obj=new T.InstancedMesh(geom,material,n);
 obj.name='树群 · 多角度远景';obj.visible=false;obj.frustumCulled=false;
 obj.castShadow=true;obj.receiveShadow=true;obj.customDepthMaterial=shadowMat;
 scene.add(obj);return obj
}
function replaceRanges(m,n){
 m.count=n;m.visible=n>0;
 if(!n)return;
 for(const a of [m.instanceMatrix,m.instanceColor,m.geometry.attributes.species]){
  if(!a)continue;
  a.clearUpdateRanges();a.addUpdateRange(0,n*a.itemSize);a.needsUpdate=true
 }
}
export class Canopy {
 constructor(scene,wake,renderer,prune={}){
  this.prune=prune;
  this.scene=scene;this.renderer=renderer;this.wake=wake;this.feeds=new Map;this.wanted=new Set;
  this.max=innerWidth<720?31000:63000;
  this.closeMax=innerWidth<720?55:118;
  this.near=[];this.total=0;this.valid='';this.pending=false;
 }
 setup(){
  if(this.geo)return;
  this.geo=grove(this.renderer,this.scene,this.max);
  for(let j=0;j<4;j++){
   const g=crown(j,1),inst=new T.InstancedMesh(g,closeMaterial(j),this.closeMax);
   inst.name=['阔叶乔木','乔木','银杏色乔木','针叶树'][j];inst.castShadow=inst.receiveShadow=true;
   inst.visible=false;inst.frustumCulled=false;inst.count=0;this.scene.add(inst);this.near.push(inst);
  }
 }
 clear(){
  this.wanted.clear();this.feeds.clear();this.valid='';if(this.geo)this.geo.visible=false;
  clearTimeout(this.timer);this.pending=false;for(const m of this.near)m.visible=false;
 }
 update(keys,center,dist,on,cam,anim,places){
  if(!on||dist>=6600){this.clear();return}
  if(anim)return;
  const grid=dist<90?6.5:dist<340?18:dist<1000?67:155;
  const token=places.key+'|'+[center.x,center.z,cam.x,cam.z,cam.y].map(n=>Math.round(n/grid)).join(',')+';'+Math.round(Math.log(dist)*7)+';'+[...keys].join();
  if(token===this.valid)return;
  this.valid=token;
  if(this.models!==places.key){
   this.models=places.key;
   this.openings=[];this.sites=[];
   for(const name of places.active)for(const mesh of places.groups.get(name).children){
    const meta=mesh.userData.place;
    if(meta.openings)this.openings.push(...meta.openings);
    if(meta.planting)this.sites.push(...meta.planting)
   }
  }
  this.view=[center.clone(),dist,cam.clone()];this.wanted=new Set;
  const range=Math.min(3100,Math.max(1120,dist*1.55));
  for(const key of keys){
   const [i,j]=key.split('_').map(Number);
   const x0=i*4096-2048,z0=-j*4096-2048;
   if(Math.hypot(Math.max(0,Math.abs(center.x-i*4096)-2048),Math.max(0,Math.abs(center.z+j*4096)-2048))>range+105)continue;
   this.wanted.add(key);
   if(this.feeds.has(key))continue;
   this.feeds.set(key,null);
   get('/city/v2/wood/'+key+'.bin').then(r=>r.arrayBuffer()).then(buf=>{
    if(!this.wanted.has(key))return;
    const stems=new Int16Array(buf)
    for(const index of this.prune[key]||[])stems[index*6+3]=0
    this.feeds.set(key,[x0,z0,stems]);this.request()
   }).catch(e=>{console.warn(e);this.feeds.delete(key);this.request()})
  }
  for(const k of this.feeds.keys())if(!this.wanted.has(k))this.feeds.delete(k);
  this.request()
 }
 request(){
  this.pending=true;clearTimeout(this.timer);
  this.timer=setTimeout(()=>{this.rebuild();this.pending=[...this.feeds.values()].some(a=>!a);this.wake()},85)
 }
 rebuild(){
  this.setup();
  const [center,d,camera]=this.view;
  const mat=new T.Matrix4(),color=new T.Color(),o=this.geo;
  const buckets=Array.from({length:18},()=>[]);
  const r=Math.min(3100,Math.max(1120,d*1.55)),max=r*r;
  const sx=(center.x-camera.x)/d,sz=(center.z-camera.z)/d;
  const cache=this.feeds,all=[],detailed=[];
  const inferred=[],special=[];
  for(const s of this.sites||[]){
   const [x,n,y,h,w,kind,seed]=s;
   inferred.push(x*5,-n*5,y*5,h*10,Math.round(w*20)+24*256,seed);
   special.push(kind)
  }
  const local=[0,0,inferred];
  const openings=this.openings||[];
  for(const key of [null,...this.wanted]){
   const feed=key===null?local:cache.get(key);if(!feed)continue;
   const [x0,z0,buf]=feed;
   let i=all.length;all.push(feed);
   for(let j=0;j<buf.length;j+=6){
    if(buf[j+3]<=0)continue;
    const x=x0+buf[j]*.2,z=z0+buf[j+1]*.2,dx=x-center.x,dz=z-center.z;
    const ds=dx*dx+dz*dz;
    if(ds>max)continue;
    if(key!==null&&openings.length){
     let inside=false;
     for(let a=0;a<openings.length;a++){
      const b=openings[a],e=x-b[0],n=-z-b[1];
      if(Math.abs(e*b[4]+n*b[5])<b[2]&&Math.abs(n*b[4]-e*b[5])<b[3]){inside=true;break}
     }
     if(inside)continue
    }
    const dist=(x-camera.x)**2+(z-camera.z)**2;
    if(dist>900&&(x-camera.x)*sx+(z-camera.z)*sz< -30)continue;
    const near=Math.min(ds+d*d*.0625,dist);
    const bucket=Math.min(17,Math.floor(Math.sqrt(near)/r*18));
    if(bucket>10&&(buf[j+5]&255)>155)continue;
    const id=j*32+i;
    buckets[bucket].push(id);
    // Favor trees with large projected crowns near the eye, independent of
    // tile or manual site order. A planted roof must not consume the detail
    // allowance for a tree the visitor is standing directly underneath.
    if(dist<170*170){
     const h=.1*buf[j+3],w=.05*(buf[j+4]&255),dy=.2*buf[j+2]+h*.61-camera.y;
     const depth=(x-camera.x)*sx+(z-camera.z)*sz+dy*(center.y-camera.y)/d;
     const sq=dist+dy*dy;
     if(sq>=170*170||depth < -Math.max(3.8,w*1.6))continue;
     const range=Math.max(.8,Math.min(5.3,w)+.45);
     const score=Math.sqrt(sq)/(range**.77);
     const inner=depth+.84*range>Math.sqrt(sq)*.45;
     if(sq<24*24||score<79)detailed.push([score*(inner?1.:5.33),id])
    }
   }
  }
  detailed.sort((a,b)=>a[0]-b[0]);
  const focus=new Set(detailed.slice(0,this.closeMax).map(a=>a[1]));
  let n=0,close=0;
  for(const a of this.near)a.count=0;
  outer:for(const b of buckets)for(const code of b){
   const [x0,z0,buf]=all[code%32],j=code>>5;
   const x=x0+buf[j]*.2,z=z0+buf[j+1]*.2,y=buf[j+2]*.2,h=buf[j+3]*.1;
   const w=(buf[j+4]&255)*.05,nd=(buf[j+4]>>8)/31,rnd=(buf[j+5]&255)/255;
   const hill=y>285||x< -33000;
   const pass=Math.sin(x*.008+z*.0065)+Math.cos(z*.017);
   const kind=buf===inferred?special[j/6]:hill&&rnd>.47?3:pass>.95&&rnd>.778?2:rnd<.57?0:1;
   const t=this.near[kind],ds=(x-camera.x)**2+(z-camera.z)**2+Math.max(0,camera.y-y-h)**2;
   const radius=Math.min(w*1.19,h*.63)/.36;
   color.setHex(palette[kind]);
   const v=.705+.175*nd+.094*Math.sin(rnd*98)+pass*.031;
   color.multiplyScalar(v);color.r*=.96+.23*Math.sin(rnd*12);color.b*=1.08+.27*nd;
   if(focus.has(code)&&close<this.closeMax){
    mat.makeRotationY(rnd*6.27).scale(new T.Vector3(radius,h,radius)).setPosition(x,y,z);
    t.setMatrixAt(t.count,mat);t.setColorAt(t.count,color);t.count++;close++;
   }else{
    mat.makeScale(radius,h,radius).setPosition(x,y+h*.5,z);
    o.setMatrixAt(n,mat);o.setColorAt(n,color);
    o.geometry.attributes.species.array[n]=kind;n++;
    if(n>=this.max)break outer
   }
  }
  replaceRanges(o,n);for(const a of this.near)replaceRanges(a,a.count);
  this.total=n+close;this.closeCount=close;
 }
}