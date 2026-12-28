import {poolUniforms,poolGLSL} from './pools.js';
import {ghostPairs} from './ghosts.mjs';
import * as T from 'three';
import {readGLB,dispose} from './render.js';
import {env,envGLSL} from './atmosphere.js';
import {noise,rayfield} from './facade.js';
import {cascade} from './cascade.js';
import {natureSurface} from './natureSurface.mjs';
import {waveMaterials} from './wave.js';
import {masonry} from './masonry.js';
import {textures,ocean,lakeGLSL} from './land.js';

import {rooms,handmade} from './domestic.js';
import {screens,towerLight} from './screens.js';
import ceilingGroups from './gates.json';
const refs=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE?[]:[
 ['kuanzhai',-1172,703,975],
 ['daci',1720,-429,1170],
 ['home',10239,18193,1310],
 ['town',25167,-2206,1470],
 ['oppochengdu',1417,-15795,2850],
 ['shimaochengdu',2739,1454,2550],
 ['shawan',-1622,3852,3550],
 ['tianxiang',197,-11654,2840],
 ['jinchengyi',1094,-15247,1860],
 ['resblock24',5095,-875,2080],
 ['resblockflamenco',-16612,15440,2150],
 ['nature',7520,2300,2250],
 ['caotang',-3710,311,2270],
 ['wuhou',-1568,-1315,1360],
 ['east',7247,-3169,1500],
 ['garden2',7691.77436,-6910.68594,921],
 ['garden3',7812.50116,-6724.83715,921],
 ['shangfu',-2290.21219,-12617.58420,992],
 ['yulin',-347.42,-3085.49,1091],
 ...ceilingGroups.map(([name,pts,r])=>[name,...pts[0],r,pts]),
 ['zhanqi',-25930,31331,2086],
 ['queqiao',-13622,22410,2600],
 ['skp',433,-9830,2320],
 ['jincheng',-210,-9799,3080],
 ['globalcenter',-294,-9799,3720],
 ['tygarden',-1056,-10882,1392],
 ['bay339',2752.59,543.03,1560],
 ['ribbon339',2923.05,621.23,2500],
 ['offices339',2817.49,574.8,2250],
 ['mall339',2691,463,2240],
 ['tower339',2752.59,543.03,4400],
 ['nsuzone',-44819,25735,2060],
 ['nsufield',-44564,25505,1890],
 ['nsueast',-44692,25796,2110],
 ['nsunorthd',-44518,25803,1960],
 ['nsusouthd',-44703,25564,1890],
 ['nsusouth',-45043,25644,2060],
 ['nsuhalls',-44894,25729,2150],
 ['nsuentry',-44960,25750,2310],
 ['nsulawn',-44920,25713,2260],
 ['nsucore',-44812,25841,2250],
 ['wangjiang',1717,-3188,1830],
 ['yard',-1154,-145,995],
 ['longcourt',-1154,-145,1460],
 ['avenue',-547,-8303,1870],
 ['jiaozi',-547,-8303,1670],
 ['petals',-25,-8282,2340],
 ['twins',-100,-8287,3400],
 ['ifstowers',1492,-263,3050],
 ['ifsmall',1460,-280,1950],
 ['doubleloop',-22045,15165,3960],
 ['citymuseum',-208,-14,2350],
 ['science',0,230,2450],
 ['tianfu',0,0,2050],
 ['riverhotel',1940,-1599,2880],
 ['anshun',1926.35,-1732.16,1650],
 ['jinjiang',1926.35,-1732.16,1325]
];
const data=`
 varying vec4 vLight;
 varying vec2 vFilm;
 varying vec3 vPlace,vNormalWorld;
`;
const surfaces=data+noise+envGLSL+poolGLSL+rayfield+screens+rooms+lakeGLSL+`
 uniform sampler2D uFieldTurf,uCampusRoad;
 uniform vec3 uCentre;
 uniform sampler2D uPaved,uClay,uBrick,uSlab;
 vec3 placeLum=vec3(0.);
 vec3 materialSurface(vec3 c){
  float kind=vLight.w;
  vec3 p=vPlace;vec3 n=normalize(vNormalWorld);
  vec3 an=abs(n),eye=normalize(p-cameraPosition);
  float dt=distance(p,cameraPosition);
  if(dot(eye,n)>0.)n=-n;
  vec3 bounce=reflect(eye,n);
  vec2 planeUV=an.y>.62?p.xz:an.x>an.z?p.zy:p.xy;
  float close=1.-smoothstep(85.,980.,dt);
  float tex=grain2(planeUV*3.5)*.10+grain2(planeUV*1.1)*.147+grain2(planeUV*.23)*.084;
  vec3 surf=vec3(.83+tex);
  // All glass, metal and interior materials share one height-field ray.
  // Inlining the march in every material branch made driver compilation dominate startup.
  vec3 district=vec3(0.);
  if((kind>5.5&&kind<6.5)||(kind>7.5&&kind<8.5)||(kind>10.5&&kind<11.5)||(kind>12.5&&kind<13.5)||
     (kind>16.5&&kind<19.5)||abs(kind-24.)<.46||abs(kind-33.)<.5||(kind>35.5&&kind<37.5)||
     (kind>51.5&&kind<52.5)||(kind>55.5&&kind<56.5)){
    vec3 ray=bounce,fromP=p;
    if(kind<6.5||abs(kind-13.)<.5){
     vec2 panel=floor(planeUV*vec2(.627,.309));
     float diff=hash21(panel);
     ray=normalize(ray+vec3(.001*(diff-.5),.011*(grain2(panel*1.2)-.5),.003*diff));
    }else if(kind<8.5){
     bounce+=.026*vec3(grain2(planeUV*vec2(.5,2.1)),grain2(planeUV*3.8),grain2(planeUV*vec2(6.3,14.)));
     ray=bounce;
    }else if(abs(kind-33.)<.5){
     vec3 tv=p-vec3(2752.59,-7.0323,-543.03);
     float shift=hash21(floor(vec2(atan(tv.z,tv.x)*11.459,tv.y/4.52)));
     ray=normalize(ray+vec3(.006*shift,.01*shift,0.));
    }else if(abs(kind-36.)<.5){
     float diff=hash21(floor(planeUV*vec2(.612,.318)));
     ray=normalize(ray+vec3(.004*(diff-.5),.009*(diff-.5),0.));
    }else if(abs(kind-37.)<.5){
     vec2 geo=mat2(-.0279216,-.99961,-.99961,.0279216)*(p.xz-vec2(-294.,9799.));
     vec2 g=vec2((an.x>an.z?geo.x:geo.y)/1.429,(p.y+17.58776-34.026)/3.939);
     ray=normalize(ray+vec3(.002,.009,.004)*(hash21(floor(g)+.91)-.5));
     fromP+=vec3(n.x,0.,n.z)*34.;
    }
    district=reflectDistrict(fromP,fromP-uCentre,ray,1.,close);
  }
  float refl=0.,glint=0.;
  vec2 grainUV=planeUV*vec2(.969,.972);
  vec2 sd=max(fwidth(grainUV),vec2(.0001));
  vec2 joints=vec2(stripes(grainUV.x,.006,sd.x),stripes(grainUV.y,.006,sd.y));
  placeLum=8.*vLight.rgb*vLight.rgb*(uNight+.095*uGold);
  if(kind>.5&&kind<5.5){
   vec3 sampleStone=texture2D(uSlab,planeUV*.197).rgb;
   vec3 sampleBrick=texture2D(uBrick,planeUV*.381).rgb;
   vec3 sampleTile=texture2D(uClay,planeUV*.175).rgb;
   vec3 samplePave=texture2D(uPaved,planeUV*.159).rgb;
   if(kind<1.5)surf*=mix(vec3(.68),vec3(1.49),smoothstep(.052,.346,sampleStone));
   else if(kind<2.5){surf*=mix(vec3(.72),vec3(1.21),smoothstep(.04,.38,sampleTile));glint=.34;}
   else if(kind<3.5){
     float shade=hash21(floor(grainUV))-.5;
     surf*=mix(vec3(.775),vec3(1.257),smoothstep(.07,.432,samplePave));
     surf*=1.+.109*shade*(1.-smoothstep(.27,1.,max(sd.x,sd.y)))-.278*max(joints.x,joints.y);
     glint=.082;
   }
   else if(kind<4.5)surf*=vec3(.90+.16*grain2(planeUV*vec2(14.,1.7)));
   else {refl=.119;glint=.609;}
   placeLum*=mix(vec3(1.),surf,.57*close);
  }else if((kind<6.5&&kind>5.5)||(kind>12.5&&kind<13.5)){
   glint=.48;
   vec3 neutral=c;
   float fres=pow(1.-clamp(dot(-eye,n),0.,1.),3.);
   vec2 panel=floor(planeUV*vec2(.627,.309));
   float diff=hash21(panel);
   vec3 sky=district*(.314+.213*fres);
   vec3 tint=mix(vec3(.744,.811,.882),normalize(max(vec3(.006),neutral))*1.35,.54);
   placeLum+=sky*tint*(.863+.165*diff);
   surf*=.462+.185*diff;
  }
  else if(kind>6.5&&kind<7.5){surf*=.783+.323*grain2(planeUV*9.)+.14*grain2(planeUV*.443);}
  else if(kind>7.5&&kind<8.5){
   refl=.075;glint=.56;
   placeLum+=district*.273*vec3(.73,.813,.875);
  }else if(kind>8.5&&kind<9.5){refl=.074;glint=.352;}
  else if(kind>9.5&&kind<10.5)placeLum+=vLight.rgb*vLight.rgb*.96;
  else if(kind>10.5&&kind<11.5){
   // Woven bronze screen. Area-average the filaments below pixel size.
   vec2 uv=planeUV*vec2(4.03,8.3),aa=max(fwidth(uv),vec2(.0001));
   vec2 fade=1.-smoothstep(.335,1.6,aa);
   float weft=.165+fade.x*(stripes(uv.x,.083,aa.x)-.165);
   float warp=.114+fade.y*(stripes(uv.y,.057,aa.y)-.114);
   vec3 opaline=vec3(.69,.488,.317);
   vec3 tower=district*.232;
   float wires=dot(vec2(weft,warp),vec2(.754,.53));
   c=mix(c*.81,opaline*.76,wires);refl=.039;glint=.295;
   placeLum+=tower*vec3(.76,.787,.826)*(.71-.54*wires);
   placeLum*=1.-.443*wires;
  }
  if(kind>11.5&&kind<14.5){
   if(kind<12.5){
    float thin=smoothstep(111.,557.,dt);
    refl=.127;glint=.615;
    c=mix(c,vec3(.214,.257,.283),.78*thin);
    placeLum+=thin*dome(normalize(bounce))*.118;
   }else if(kind<13.5){
    c+=smoothstep(141.,548.,dt)*vec3(.123,.153,.176);
   }
   else if(kind>13.5){refl=.114;glint=.207;}
   if(uNight*uShow>.01){
    vec3 artwork=jinRiver(p);
    float factor=kind<12.5?1.006:kind<13.5?.712:.685;
    placeLum=mix(placeLum,artwork*factor,smoothstep(.14,.964,uNight)*uShow);
   }
  }
  if(kind>14.5&&kind<15.5){
   // Welded diamond mesh. At a distance the small gaps become a film.
   vec2 local=p.xz-vec2(-547.0317,8302.725);
   float arc=atan(local.x,local.y)*length(local);
   vec2 uv=vec2(arc*18.1+p.y*11.53,arc*18.1-p.y*11.53);
   vec2 width=max(fwidth(uv),vec2(.0001));
   float farMask=smoothstep(.65,2.9,max(width.x,width.y));
   float lines=max(stripes(uv.x,.129,width.x),stripes(uv.y,.129,width.y));
   if(mix(lines,.64,farMask)<.293)discard;
   refl=.037;glint=.231;
  }
  ${handmade}
  ${masonry}
  ${waveMaterials}
  ${cascade}
  ${natureSurface}
  if(kind>49.5&&kind<50.5){
    if(uMirrorMode>.5)discard;
    c=vec3(.003,.007,.01);
    placeLum=lake(p,eye,smoothstep(335.,1344.,dt))*vec3(.81,.925,.965);
    glint=.51;
  }else if(kind>50.5&&kind<51.5){
    // Courses of grey masonry, in local scales fixed to each wall.
    vec2 q=planeUV/vec2(.588,.261);
    float joint=stripes(q.y,.042,max(fwidth(q.y),.0001));
    float X=q.x+.5*mod(floor(q.y),2.);
    joint=max(joint,stripes(X,.022,max(fwidth(q.x),.0001)));
    surf*=vec3(.74+.296*hash21(floor(vec2(X,q.y)))+.209*grain2(planeUV*12.5)-.281*joint);
    glint=.036;
  }
  if(kind>51.5&&kind<52.5){
    // Lacquered timber lattice with dark glazing behind the arcade.
    vec3 sky=district*.301;
    placeLum+=sky*(.112+.177*pow(1.-clamp(-dot(n,eye),0.,1.),2.));
    surf*=vec3(.72,.86,.94);
    glint=.21;
  }
  if(kind>52.5&&kind<56.5){
   vec2 uv=planeUV;
   vec2 uvIFS=p.xz-vec2(1427.,271.5);
   vec2 local=vec2(dot(uvIFS,vec2(-.538718,.842486)),dot(uvIFS,vec2(.842486,.538718)));
   if(kind<53.5){
    vec3 turf=texture2D(uFieldTurf,uv*.097).rgb;
    float stripe=sin(local.x*1.37+local.y*1.61)*.056;
    float hairs=.31*grain2(uv*vec2(29.,21.))+.14*grain2(uv*1.226);
    surf=vec3(.655+hairs+stripe)*mix(vec3(.732),vec3(1.239),smoothstep(vec3(.019),vec3(.327),turf));
   }else if(kind<54.5){
    float coverage=grain2(uv*vec2(12.77,14.882));
    float branches=grain2(uv*vec2(3.317,3.177));
    surf*=vec3(.603+.534*coverage+branches*.285);
   }else if(kind<55.5){
    vec2 tile=local/vec2(1.2345,1.237);
    float joint=max(stripes(tile.x,.008,max(.0001,fwidth(tile.x))),stripes(tile.y,.008,max(.0001,fwidth(tile.y))));
    vec3 texel=texture2D(uSlab,uv*.115).rgb;
    surf=(vec3(.891)+.108*hash21(floor(tile))-.275*joint)*mix(vec3(.847),vec3(1.191),smoothstep(.049,.391,texel));
    glint=.153;refl=.038;
   }else{
    float grille=.041*hash21(floor(local*.32));
    surf*=vec3(.792+grille);
    placeLum+=district*.374*vec3(.199,.286,.315);
    glint=.365;refl=.063;
   }
  }
  if(kind>48.5&&kind<49.5){
    vec3 bitumen=texture2D(uCampusRoad,planeUV*.137).rgb;
    surf=vec3(.77+.293*grain2(planeUV*.518)+.183*grain2(planeUV*.075))*(vec3(.781)+smoothstep(.019,.281,bitumen)*.473);
    glint=.067;
  }
  if(kind>84.5&&kind<96.5){
   vec2 local=mat2(.999641,.026796,-.026796,.999641)*(p.xz-vec2(-347.42,3085.49));
   if(kind>87.5){
    vec2 off=kind<90.5?vec2(7691.774,6910.686):kind<93.5?vec2(7812.501,6724.837):vec2(-2290.212,12617.584);
    float a=radians(kind<90.5?55.47:kind<93.5?56.22:-69.94);
    local=mat2(cos(a),sin(a),-sin(a),cos(a))*(p.xz-off);
    kind=85.+mod(floor(kind+.5)-85.,3.);
   }
   vec2 scale=kind<85.5?vec2(.544,.364):vec2(.324,.332);
   vec2 cells=local/scale,ww=max(fwidth(cells),vec2(.00001));
   if(kind<85.5)cells.x+=mod(floor(cells.y),2.)*.5;
   vec2 key=floor(cells);
   float random=hash21(key+4.655);
   float fine=1.-smoothstep(.163,1.187,max(ww.x,ww.y));
   float grime=grain2(local*vec2(2.007,7.31));
   float line=max(stripes(cells.x,.0091,ww.x),stripes(cells.y,.0147,ww.y));
   float sand=grain2(local*83.);
   vec3 granite=vec3(.73)+texture2D(uPaved,local*.269).rgb*1.104;
   if(kind<85.5){
    float style=hash21(floor(key/vec2(4.,5.)));
    granite*=.873+.342*(random-.5)*fine+.117*style;
    granite=mix(granite,granite*vec3(.597,.611,.662),fine*step(.953,random));
   }else{
    vec2 ribs=(local+.418)*vec2(14.6,14.6);
    float mask=kind>86.5?1.-smoothstep(.148,.342,length(fract(ribs+.5)-.5)):stripes(ribs.y,.215,ww.y*4.861);
    float ridge=kind>86.5?1.-smoothstep(.119,.311,length(fract(ribs+.459)-.5)):stripes(ribs.y-.064,.187,ww.y*4.861);
    granite=vec3(.96+.04*random+fine*(ridge*.417-mask*.337));
   }
   surf=granite*(.883+.181*grime+.132*(sand-.5)*fine-.242*line*fine);
   glint=.041;
  }
  if(refl>0.)placeLum+=dome(normalize(bounce))*refl*(.65+.55*pow(1.-max(0.,dot(-eye,n)),2.));
  if(glint>0.)placeLum+=vec3(1.,.78,.43)*glint*pow(max(0.,dot(bounce,uSun)),175.)*(1.-.94*uNight);
  return c*mix(vec3(1.),surf,close);
 }
`;
// All place meshes use one double-sided, four-channel color declaration.
 // Warm that exact material even if the first camera faces an ordinary street.
 // Keeping the small unattached sample alive prevents deleting and recompiling
 // the shared program when the last landmark tile streams out.
export function warmLandmarks(renderer,camera,scene,pass){
 const g=new T.BufferGeometry
 g.setAttribute('position',new T.Float32BufferAttribute(9,3))
 g.setAttribute('color',new T.Float32BufferAttribute(12,4))
 g.setAttribute('lamp',new T.Uint8BufferAttribute(12,4))
 g.setAttribute('uv',new T.Float32BufferAttribute(6,2))
 const sample=new T.Mesh(g,new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true}))
 install(sample)
 const old=renderer.getRenderTarget()
 try{
  renderer.setRenderTarget(pass.enabled?pass.sceneRT:null)
  return renderer.compileAsync(sample,camera,scene).catch(err=>console.warn('地标着色器将在首次展示时加载',err))
 }finally{renderer.setRenderTarget(old)}
}
export function install(m){
 const mat=m.material;
 const ix=Math.round(m.position.x/4096),iz=Math.round(m.position.z/4096);
 mat.district=ix+'_'+(-iz);mat.blockMap={uCentre:{value:new T.Vector3(ix*4096,0,iz*4096)},uHasField:{value:0},uField:{value:null}};
 mat.vertexColors=true;m.castShadow=!m.userData.place?.noShadow;m.receiveShadow=true;
 const alpha=m.userData.place?.glazing;
 if(alpha>0&&alpha<1){
  mat.transparent=true;mat.opacity=alpha;mat.depthWrite=false;mat.forceSinglePass=true;
 }
 mat.shadowSide=T.DoubleSide;
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,ocean,poolUniforms,mat.blockMap,{uFieldTurf:textures.field,uCampusRoad:textures.road,uShow:towerLight,uPaved:textures.walk,uClay:textures.tile,uBrick:textures.brick,uSlab:textures.slab});
  sh.vertexShader='attribute vec4 lamp;\n'+data+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    vLight=vec4(lamp.rgb/255.,lamp.a);vFilm=uv;
    vPlace=position+modelMatrix[3].xyz;
    vNormalWorld=normal;
   `);
  sh.fragmentShader=surfaces+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   diffuseColor.rgb=materialSurface(diffuseColor.rgb);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=placeLum+localLamps(vPlace,diffuseColor.rgb);`);
 }
}
// Fold masked source triangles to a point instead of changing feature offsets.
// This preserves picking, unmodified measurements and attribute indexing in all layers.
function restore(m){
 const entries=m.userData.disabled;
 if(!entries?.length)return;
 const index=m.geometry.index;
 for(const [i,base] of entries){
  index.array.set(base,i);index.addUpdateRange(i,base.length);
 }
 index.needsUpdate=true;entries.length=0
}
function omit(m,i,count){
 const index=m.geometry.index;
 if(!m.userData.disabled)m.userData.disabled=[];
 m.userData.disabled.push([i,index.array.slice(i,i+count)]);
 index.array.fill(index.array[i],i,i+count);
 index.addUpdateRange(i,count);index.needsUpdate=true
}
export class Places{
 constructor(tiles,linked=Promise.resolve()){ 
  this.linked=linked;
  this.tiles=tiles;tiles.places=this;this.groups=new Map;this.waiting=new Set;this.failed=new Set;
  this.active=new Set;this.replaced=new Set;this.ghosts=new Map;this.key='';
 }
 maskPanel(obj){
  const panel=obj.userData.panel;
  if(!panel||obj.userData.lastMask===this.key)return;
  restore(obj);
  const pieces=panel.overlaps||Object.fromEntries(Object.entries(panel.slabs).map(([id,[f,n]])=>[id,[[3*f,3*n]]]));
  for(const [name,ranges] of Object.entries(pieces))if(this.active.has(name)){
   for(const [i,n] of ranges)omit(obj,i,n)
  }
  obj.userData.lastMask=this.key
 }
 synchronise(){
  const next=[...this.groups].filter(([k,g])=>g.visible).map(([k,g])=>k).sort();
  const pairs=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE?[]:ghostPairs(this.tiles,this.enabled!==false);
  const token=next.join('.')+(pairs.length?'|'+pairs.map(([id])=>id).join('.'):'');
  if(this.key!==token){
   this.active=new Set(next);this.key=token;this.replaced.clear();
   for(const k of next){
    for(const obj of this.groups.get(k).children){
     const meta=obj.userData.place;
     for(const r of meta.replaces||[])this.replaced.add(r)
    }
   }
   this.ghosts.clear();
   for(const [id,keep]of pairs)if(!this.replaced.has(id)&&!this.replaced.has(keep)){
    this.replaced.add(id);this.ghosts.set(id,keep)
   }
  }
  for(const [k,t] of this.tiles.tiles){
   if(t.land)for(const m of t.land.children)this.maskPanel(m);
   const m=t.blocks?.children[0];if(!m||m.userData.lastMask===token)continue;
   restore(m);
   if(this.replaced.size){
    const rows=m.userData.rows;
    for(let j=0;j<rows.length;j++){
     if(!this.replaced.has(rows[j][1]))continue;
     const i=j?rows[j-1][0]:0;omit(m,3*i,3*(rows[j][0]-i))
    }
   }
   m.userData.lastMask=token
  }
 }
 get busy(){return this.waiting.size}
 update(aim,d,cam){
  const tiles=this.tiles;
  for(const [name,x,n,r,pts] of refs){
   let far=Math.hypot(aim.x-x,aim.z+n),eye=Math.hypot(cam.x-x,cam.z+n,cam.y);
   if(pts)for(let i=1;i<pts.length;i++){
    const [cx,cn]=pts[i];
    far=Math.min(far,Math.hypot(aim.x-cx,aim.z+cn));
    eye=Math.min(eye,Math.hypot(cam.x-cx,cam.z+cn,cam.y))
   }
   const show=tiles.on&&this.enabled!==false&&Math.min(far+d*.69,eye)<r&&tiles.mode!=='source'&&tiles.mode!=='home';
   let group=this.groups.get(name);
   if(group){
    group.visible=show;
    if(show)for(const m of group.children){
     const mat=m.material;const map=tiles.tiles.get(mat.district)?.blocks?.userData.field;
     mat.blockMap.uHasField.value=map?1:0;
     mat.blockMap.uField.value=map||null
    }
    if(!show&&Math.min(far,eye)>r*1.79){this.groups.delete(name);dispose(group);group=null}
   }else if(show&&!this.waiting.has(name)&&!this.failed.has(name)){
    this.waiting.add(name);
    readGLB('/city/v2/places/'+name+'.glb').then(async g=>{
     await this.linked;
     for(const m of g.children){install(m);m.userData.place.file=name}
     tiles.scene.add(g);this.groups.set(name,g)
    }).catch(e=>{console.error(e);this.failed.add(name);tiles.errors.push(name)}).finally(()=>{this.waiting.delete(name);tiles.update()})
   }
   if(name==='anshun'){
    const old=tiles.tiles.get('0_0')?.land?.children.find(m=>m.name==='Anshun_Bridge');
    if(old)old.visible=tiles.on&&!group?.visible
   }
  }
  this.synchronise()
 }
 hit(list){
  for(const g of this.groups.values())if(g.visible)for(const m of g.children)if(m.visible&&m.userData.rows)list.push(m)
 }
}
