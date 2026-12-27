import {railings,updateGlass} from './railings.mjs'
import {partsUniforms,varyParts,variableParts,shaders} from './patterns.js';
import * as T from 'three';
import {env} from './atmosphere.js';
import {Wordmarks} from './wordmarks.js';
import {matchFronts} from './storefront.mjs';
import {Fixtures} from './fixtures.js';
import {windowPools} from './pools.js';
import {sampler} from './level.mjs';
import {linkPorch} from './foyer.mjs'
import {dwellingView} from './dwelling.mjs'
import {footprint,decorate} from './envelope.mjs';
const colorLUT=new Map();
export function linear(k){
 let c=colorLUT.get(k);
 if(!c){c=new T.Color(k);colorLUT.set(k,c)}
 return c
}
export function lamps(mat){
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,partsUniforms);
  sh.uniforms.night=env.uNight;sh.uniforms.golden=env.uGold;
  sh.vertexShader=varyParts+'attribute vec4 shopRoom; attribute float lightTag; varying float vLightTag;\n'+sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLightTag=lightTag;'+variableParts);
  sh.fragmentShader='varying float vLightTag;uniform float night;uniform float golden;\n'+shaders+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    diffuseColor.rgb=partSurface(diffuseColor.rgb,vLightTag);`).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  totalEmissiveRadiance+=falseLight+localLamps(vPack,diffuseColor.rgb);
  if(vLightTag>.5&&vLightTag<7.){
   vec3 bulb=vLightTag>5.5?vec3(.276,.349,.375):vLightTag>4.5?vec3(.012,1.,.35):vLightTag>3.5?vec3(1.23,.78,.37):vLightTag>2.5?vec3(1.,.055,.009):vLightTag>1.5?vec3(.65,.84,1.):vec3(1.,.58,.245);
   totalEmissiveRadiance+=bulb*(night+.17*golden+((vLightTag>4.5&&vLightTag<5.5)||(vLightTag>2.5&&vLightTag<3.5)?.19:0.))*(vLightTag>3.5?3.9:1.37);
  }`);
 };
 return mat
}
export class Forms {
 constructor(scene,limit,name,geo=new T.BoxGeometry(),mat=new T.MeshLambertMaterial()){
  this.tag=new T.InstancedBufferAttribute(new Uint8Array(limit),1);geo.setAttribute('lightTag',this.tag);
  this.suite=new T.InstancedBufferAttribute(new Float32Array(limit*4),4);geo.setAttribute('shopRoom',this.suite);
  this.limit=limit;
  const m=this.object=new T.InstancedMesh(geo,lamps(mat),limit);
  m.instanceMatrix.setUsage(T.DynamicDrawUsage);
  m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(limit*3),3).setUsage(T.DynamicDrawUsage);
  m.name=name;m.castShadow=true;m.receiveShadow=true;m.count=0;m.frustumCulled=false;m.visible=false;
  this.p=0;
  scene.add(m);
  this.box=this.box.bind(this)
 }
 box(x,y,z,ux,uz,w,h,d,rgb,lit=0,grade=0,fall=0,suite=null,shear=0){
  if(this.p>=this.limit||w<=0||h<=0||d<=0)return;
  const glazing=lit===41&&this.glass&&this.glass.count<this.glass.instanceMatrix.count;
  const mesh=glazing?this.glass:this.object;
  const i=glazing?mesh.count++:this.p++,t=mesh.instanceMatrix.array,k=i*16;
  t[k]=w*ux-shear*uz;t[k+1]=grade;t[k+2]=w*uz+shear*ux;t[k+3]=0;
  t[k+4]=0;t[k+5]=h;t[k+6]=0;t[k+7]=0;
  t[k+8]=-uz*d;t[k+9]=fall;t[k+10]=ux*d;t[k+11]=0;
  t[k+12]=x;t[k+13]=y;t[k+14]=z;t[k+15]=1;
  mesh.setColorAt(i,linear(rgb));if(glazing)return i;
  this.tag.array[i]=lit;
  if(suite)this.suite.array.set(suite,4*i);
  else this.suite.array[4*i+2]=0;
  return i
 }
 begin(){this.p=0;if(this.glass)this.glass.count=0}
 flush(){
  if(this.glass)updateGlass(this.glass);
  const m=this.object;m.count=this.p;m.visible=!!this.p;
  if(m.count)for(const a of [m.instanceMatrix,m.instanceColor,this.tag,this.suite]){
   a.clearUpdateRanges();a.addUpdateRange(0,this.p*a.itemSize);a.needsUpdate=true
  }
 }
}
export function getStructure(group,i){
 const m=group.children[0],row=m.userData.rows[i],p=group.userData;
 if(!p.shapes)p.shapes=new Map();
 if(p.shapes.has(i))return p.shapes.get(i);
 const r=footprint(row,i,m.geometry.index.array,m.geometry.attributes.position.array,p.style,i?m.userData.rows[i-1][0]:0,m.position.x,m.position.z,p);
 if(r){linkPorch(r,p.porches,i);r.form=p.subform?.[i]||0;r.label=p.numbers?.[row[1]];r.estate=p.precinct?.[i]||0}
 if(r&&p.fronts)matchFronts(r,p.fronts[row[1]]);
 p.shapes.set(i,r);
 if(r&&p.groups){
  const parent=row[12]||row[1],family=p.groups.get(parent);
  if(family?.highest>row[3]+.05){
   if(!family.parts){
    family.parts=[];
    for(let j=0;j<m.userData.rows.length;j++)if(m.userData.rows[j][12]===parent)family.parts.push(j);
   }
   r.above=family.parts.filter(j=>m.userData.rows[j][3]>row[3]+.05).map(j=>getStructure(group,j)).filter(Boolean);
  }
 }
 return r
}
export class Architecture {
 constructor(scene,tiles,wake){
  this.signs=new Wordmarks(scene,tiles.cfg.fonts,innerWidth<760?137000:311000,'沿街标注 · 店名和入口');this.surface=sampler(tiles);this.fittings=new Fixtures(scene);this.signs.write.prop=this.fittings.prop;
  this.outlets=[];this.signs.write.lamp=(...a)=>this.outlets.push(a);
  this.forms=new Forms(scene,innerWidth<760?55000:112000,'细部 · 屋面设备与立面');
  this.forms.glass=railings(this.forms.object,innerWidth<760?5200:12300)
  this.tiles=tiles;this.key='';this.total=0;this.wake=wake;this.pending=false;
 }
 update(aim,d,cam,enabled,anim){
  const f=this.forms;
  if(!enabled||d>4300){if(this.key){windowPools([]);this.fittings.obscure()}this.signs.mesh.visible=false;f.object.visible=false;this.key='';clearTimeout(this.timer);this.pending=false;return}
  if(anim)return;
  const size=Math.min(180,Math.max(d<135?9:21,d*.113));
  const token=this.tiles.places.key+'@'+[aim.x,aim.z,cam.x,cam.z,cam.y].map(t=>Math.floor(t/size)).join('/')+':'+Math.round(Math.log(d)*7)+'|'+[...this.tiles.tiles].filter(([,t])=>t.blocks).map(([k])=>k).join('.');
  if(token===this.key){f.object.visible=!!f.p;return}
  this.key=token;clearTimeout(this.timer);this.pending=true;
  const x=aim.x,z=aim.z,cx=cam.x,cz=cam.z,cy=cam.y;
  this.timer=setTimeout(()=>{this.build(x,z,d,{x:cx,y:cy,z:cz});this.pending=false;this.wake()},75)
 }
 build(x,z,d,cam){
  const l=this.forms;l.begin();this.total=0;this.signs.clear();this.outlets=[];this.fittings.begin();
  let list=[];
  const r=Math.min(2100,Math.max(720,d*1.46));
  for(const [k,t] of this.tiles.tiles){
   if(!t.blocks||!t.blocks.visible)continue;
   const p=t.blocks.children[0].position;
   if(Math.max(Math.abs(x-p.x),Math.abs(z-p.z))>r+2210)continue;
   const rows=t.blocks.children[0].userData.rows;
   for(let i=0;i<rows.length;i++){
    const e=rows[i],dx=e[10]-x,dz=-e[11]-z,a=e[8];
    const ds=dx*dx+dz*dz;
    if(ds>r*r||a<9||this.tiles.places.replaced.has(e[1]))continue;
    const b=e[9]-500;
    const f=Math.sqrt(ds),vc=Math.hypot(cam.x-e[10],cam.z+e[11],Math.max(0,cam.y-b-e[3]));
    const m=Math.min(vc*.91,f+d*.25)-Math.min(56,Math.sqrt(a)*.38+e[3]*.21);
    const lod=m<105&&d<480?4:m<210&&d<860?3:m<470&&d<1510?2:m<960?1:0;
    list.push([m,t.blocks,i,lod])
   }
  }
  list.sort((a,b)=>a[0]-b[0]);
  const detailView=dwellingView(cam,l.limit)
  for(const [s,g,i,q] of list){
   const h=getStructure(g,i);if(!h)continue;
   const load=l.p/l.limit;
   if(load>.998)break;
   let level=load>.92?0:load>.72?Math.min(1,q):load>.56?Math.min(q,2):q;
   const before=l.p,oldGlass=l.glass.count,oldMarks=this.signs.words.length,oldLamps=this.outlets.length,oldParts=this.fittings.records.length;
   if(level>1)h.sample=this.surface;
   decorate(h,level,l.box,detailView,0,this.signs.write);
   if(l.p>=l.limit){l.p=before;l.glass.count=oldGlass;this.signs.words.length=oldMarks;this.outlets.length=oldLamps;this.fittings.records.length=oldParts;break}
   if(l.p!==before)this.total++
  }
  l.flush();this.signs.flush(cam);this.fittings.flush(cam);windowPools(this.outlets)
 }
}
