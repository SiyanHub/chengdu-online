import {sampleField} from './field-loader.mjs'
import {groundJoints,roadJoints} from './navigatorCrossing.mjs'
import {castFirst} from './picking.mjs'
import {fieldData,dispose,get,readGLB,texture} from './render.js';
import {applyLand} from './land.js';
import {plan,unpackCity} from './engine.mjs';
const loose=new URLSearchParams(location.search).has('loose');
async function packed(key){
 const buf=await (await get('/engine/tile/'+key)).arrayBuffer()
 const fields=unpackCity(buf)
 fields[3]=await fieldData(fields[3])
 return fields
}
const size=4096;
export class Tiles{
 constructor(scene,cfg,update){
  this.roadJoints=roadJoints
  this.scene=scene;this.cfg=cfg;this.update=update;this.tiles=new Map;
  this.want=new Set;this.busy=0;this.jobs=[];this.bg=null;this.coarse={};this.mode='normal';this.on=true;
  this.errors=[];this.active=new Set;
  this.showSites=true;this.review=false;this.reviewBusy=0;this.inProgress=null;
  readGLB('/city/Construction.glb').then(group=>{
   this.inProgress=group;this.scene.add(group);this.siteVisibility();this.update()
  }).catch(e=>{console.error(e);this.errors.push('在建示意');this.update()})
 }
 siteVisibility(){
  if(this.inProgress)for(const obj of this.inProgress.children){
   obj.visible=this.showSites&&this.on&&this.want.has(obj.userData.rows[0][14].key)
  }
 }
 async background(){
  if(this.bg||this.farPending)return;
  this.farPending=true
  try{this.bg=await readGLB('/city/v2/panorama.glb')}
  finally{this.farPending=false}
  for(const mesh of this.bg.children){
   const key=mesh.name.slice(2);this.coarse[key]=mesh;
   mesh.visible=!this.tiles.get(key)?.land;
  }
  this.scene.add(this.bg);
  if(this.mode==='sat')this.styles(this.mode,this.on);
  this.update()
 }
 async reviewTile(k,t){
  if(t.review){t.review.visible=this.review&&this.on;return}
  if(!this.review||!this.on||t.reviewLoading||!this.cfg.detail?.[k]?.[7])return;
  t.reviewLoading=true;this.reviewBusy++;
  try{
   const prefix='/city/v2/review/'+k;
   const [group,rows]=await Promise.all([readGLB(prefix+'.glb'),get(prefix+'.json').then(r=>r.json())]);
   if(this.tiles.get(k)!==t){dispose(group);return}
   for(const item of group.children){
    item.userData.rows=rows;item.material.color.setHex(0xff476f);item.material.emissive.setHex(0x961d48);
    item.material.transparent=true;item.material.opacity=.8;item.material.depthWrite=false;
    item.renderOrder=6
   }
   t.review=group;this.scene.add(group);group.visible=this.review&&this.on;
  }catch(e){console.warn(e);this.errors.push(k+' 待核查')}
  finally{this.reviewBusy--;t.reviewLoading=false;this.update()}
 }
 async styleTile(k,t){
  this.reviewTile(k,t);
  if(!t.land)return;
  const obj=t.land,ground=obj.children[0],data=obj.userData;
  const aerial=this.mode==='sat'&&this.cfg.aerial;
  if(aerial&&!data.satellite&&!t.wait){
   t.wait=true;
   try{
    const map=await texture('/city/aerial/'+k+'.jpg');
    if(!obj.parent){map.image.close();map.dispose();return}
    data.satellite=map;
   }catch(e){console.warn(e)}
   t.wait=false
  }
  ground.material.map=this.mode==='sat'&&data.satellite?data.satellite:data.street;
  this.update()
 }
 styles(m,on){
  this.mode=m;this.on=on;
  this.siteVisibility();
  for(const [key,t] of this.tiles){if(t.blocks)t.blocks.visible=on;this.styleTile(key,t)}
  if(this.bg&&this.cfg.aerial){
   const data=this.bg.userData,obj=this.bg;
   if(m==='sat'&&!data.satellite&&!data.wait){
    data.wait=true;
    texture('/city/aerial.jpg').then(map=>{
     data.satellite=map;obj.children[0].material.map=this.mode==='sat'?map:data.street;
     this.update()
    }).catch(e=>console.warn(e))
   }
   obj.children[0].material.map=m==='sat'&&data.satellite?data.satellite:data.street
  }
  this.update()
 }
 async fetchTile(key){
  const t=this.tiles.get(key)||{};this.tiles.set(key,t);
  try{
   if(!t.land){
    const prefix='/city/v2/ground/'+key;
    const [land,control]=await Promise.all([readGLB(prefix+'.glb'),sampleField(prefix,this.cfg.fieldEncoding)]);
    groundJoints(key,land)
    this.bus?.alignGround(key,land)
    applyLand(land,control);t.land=land;
    this.scene.add(t.land);if(this.coarse[key])this.coarse[key].visible=false;
    if(this.mode==='sat'||this.review)this.styleTile(key,t);
    this.update()
   }
   if(this.on&&this.cfg.tiles[key][3]&&!t.blocks&&this.want.has(key)){
    const base='/city/v2/solid/'+key;
    const usePack=this.cfg.kernel==='rust-201'&&!loose
    const [rows,tint,attrs,field,subform,precinct,porches,provided]=usePack?await packed(key):await Promise.all([
     get(base+'.json').then(r=>r.json()),
     get(base+'.tint').then(r=>r.arrayBuffer()).then(b=>new Uint8Array(b)).catch(()=>null),
     get(base+'.bin').then(r=>r.arrayBuffer()).then(a=>new Uint8Array(a)),
     fieldData('/city/v2/field/'+key+'.png'),
     get(base+'.form').then(r=>r.arrayBuffer()).then(a=>new Uint8Array(a)),
     get('/city/v2/precinct/'+key+'.bin').then(r=>r.arrayBuffer()).then(a=>new Uint16Array(a)),
     get('/city/v2/porches/'+key+'.bin').then(r=>r.arrayBuffer()).then(a=>new Uint16Array(a))
    ]);
    if(rows.length*6!==attrs.length||rows.length!==subform.length||rows.length!==precinct.length||rows.length*4!==porches.length)throw Error('建筑索引与模型不匹配 '+key)
    t.blocks=await readGLB(base+'.glb',rows,tint,attrs,field,subform,provided);
    Object.assign(t.blocks.userData,{subform,precinct,porches,numbers:this.cfg.numbers});
    t.blocks.userData.fronts=this.cfg.fronts?.[key];
    t.blocks.visible=this.on;
    this.scene.add(t.blocks);this.update()
   }
  }catch(err){console.error(err);this.errors.push(key)}
 }
 tick(){
  while(this.busy<3&&this.jobs.length){
   const key=this.jobs.shift();
   if(this.active.has(key))continue;
   this.active.add(key);this.busy++;
   this.fetchTile(key).finally(()=>{this.active.delete(key);this.busy--;this.clean();this.tick();this.update()})
  }
 }
 clean(){
  for(const [key,t] of this.tiles){
   if(this.want.has(key)||this.active.has(key))continue;
   if(t.land)dispose(t.land);
   if(t.review)dispose(t.review);
   if(t.blocks)dispose(t.blocks);
   if(this.coarse[key])this.coarse[key].visible=true;
   this.tiles.delete(key)
  }
 }
 select(center,dist,cam){
  const rust=plan(center.x,-center.z,dist,cam.x,-cam.z)
  if(rust)this.want=new Set(rust)
  else{
  const near=[];
  const dx=center.x-cam.x,dz=center.z-cam.z,res=Math.hypot(dx,dz)||1;
  if(dist<23500){
   const x=Math.round(center.x/size),y=Math.round(-center.z/size);
   for(let i=x-4;i<=x+4;i++)for(let j=y-4;j<=y+4;j++){
    const key=i+'_'+j;
    if(!this.cfg.tiles[key])continue;
    const a=i*size-center.x,b=-j*size-center.z;
    const edge=Math.hypot(Math.max(0,Math.abs(a)-2048),Math.max(0,Math.abs(b)-2048));
    const along=(a*dx+b*dz)/res;
    if(edge>Math.min(9400,Math.max(3550,dist*1.24))||along<-dist-2650)continue;
    near.push([key,edge+.1*Math.hypot(a,b)-.06*along])
   }
  }
  near.sort((a,b)=>a[1]-b[1]);
  this.want=new Set(near.slice(0,dist<3600?10:14).map(v=>v[0]));
  }
  this.siteVisibility();
  this.jobs=Array.from(this.want).filter(k=>{
   const t=this.tiles.get(k);
   return !t?.land||(!t.blocks&&this.on&&this.cfg.tiles[k][3]>0)
  });
  this.clean();this.tick();this.update()
 }
 intersect(ray,land=false,opt={}){
  const meshes=opt.extra?[...opt.extra]:[];
  if(!land)this.places?.hit(meshes);
  if(!land&&this.inProgress)meshes.push(...this.inProgress.children.filter(m=>m.visible));
  for(const t of this.tiles.values()){
   if(t.land){meshes.push(t.land.children[0]);if(!land)meshes.push(...t.land.children.filter(obj=>obj.visible&&obj.userData.rows))}
   if(!land&&this.on&&t.review?.visible)meshes.push(...t.review.children);
   if(!land&&this.on&&t.blocks)meshes.push(...t.blocks.children)
  }
  const hit=castFirst(ray,meshes,opt);
  if(hit)return hit;
  if(!this.bg)return;
  return castFirst(ray,this.bg.children,opt)
 }
}
