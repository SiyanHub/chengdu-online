import {board} from './roadboards.mjs'
import {Wordmarks} from './wordmarks.js'
import {streetPools,erasePools} from './pools.js';
import * as T from 'three';
import {readGLB,get,dispose} from './render.js';
import {Forms,linear} from './instances.js';
import {vehicle,paint,modelOf,carLengthScale,carWidthScale} from './car.mjs';
import {Garage} from './driveFleet.mjs';
import {curbModel} from './driveModel.mjs';
import {prop} from './streetobjects.mjs';
import {routeMaterial} from './pavement.js';
import {env} from './atmosphere.js';

function carrosserie(){
 const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
 m.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env);
  sh.vertexShader='attribute float accent,emission; varying float vLamp;\n'+sh.vertexShader.replace('#include <color_vertex>',`#include <color_vertex>
    vLamp=emission;
    vColor.xyz=color.xyz*mix(vec3(1.),instanceColor,accent);`);
  sh.fragmentShader='varying float vLamp;uniform float uNight,uGold;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    vec3 bulb=vLamp<0.?vec3(3.24,.067,.003):vLamp<2.?vec3(3.51,3.62,3.73):vec3(.535,.429,.203);
    if(abs(vLamp)>.5)totalEmissiveRadiance+=bulb*(uNight+.112*uGold+.055);`);
 };
 return m
}
class Fleet{
 constructor(scene,small,stationary=false){
  this.scene=scene;this.small=small;this.stationary=stationary;
  this.vehicles=new Map;this.t=new T.Matrix4();this.amount=0;
  const mat=carrosserie();
  for(const id of (stationary?[1,8]:[1,2,3,8]))for(const near of [false,true]){
   const max=stationary?(id===1?near?97:1170:near?47:552):(id===1?near?230:1420:id===8?near?97:533:near?41:107);
   const m=new T.InstancedMesh(vehicle(id,near),mat,Math.ceil(small?max*.51:max));
   if(stationary)m.geometry.getAttribute('emission').array.fill(0);
   m.name=(stationary?'停车场':near?'近景':'车流')+' · '+({1:'轿车',2:'公交车',3:'厢式货车',8:'SUV'})[id];
   m.instanceMatrix.setUsage(T.DynamicDrawUsage);
   m.count=0;m.visible=false;m.frustumCulled=false;m.castShadow=m.receiveShadow=true;
   this.vehicles.set(id+(near?10:0),m);scene.add(m)
  }
 }
 reset(){this.amount=0;for(let v of this.vehicles.values())v.count=0}
 add(x,y,z,t,id,u,near,pitch=0,roll=0,curb=false){
  id=modelOf(id,u);
  let m=this.vehicles.get(id+(near?10:0));
  if(curb&&(id===1||id===8)){
   let detailed=this.vehicles.get(id+20)
   if(!detailed){
    detailed=curbModel(id,this.stationary,this.small?12:25)
    this.vehicles.set(id+20,detailed);this.scene.add(detailed)
   }
   if(detailed.count<detailed.instanceMatrix.count)m=detailed
  }
  if(m.count>=m.instanceMatrix.count)m=this.vehicles.get(id);
  if(m.count>=m.instanceMatrix.count)return;
  const a=carLengthScale(u),b=carWidthScale(a);
  this.t.makeRotationY(-t).scale(new T.Vector3(a,1.,b)).setPosition(x,y+.03,z);
  if(pitch||roll){
    const e=this.t.elements;
    e[1]=pitch*a;e[9]=roll*b;
   }
   m.setMatrixAt(m.count,this.t);m.setColorAt(m.count,linear(paint(id,u)));m.count++;this.amount++
   return true
 }
 write(){
  for(const m of this.vehicles.values()){
   m.visible=m.count>0;if(!m.count)continue;
   for(let a of [m.instanceMatrix,m.instanceColor]){
    a.clearUpdateRanges();a.addUpdateRange(0,a.itemSize*m.count);a.needsUpdate=true
   }
  }
 }
}
export class Streets{
 constructor(tiles,catalog,book){
  this.wordmarks=new Wordmarks(tiles.scene,tiles.cfg.fonts,innerWidth<720?58000:142000,'街道 · 路名及方向')
  this.wordmarks.clear()
  this.plates={}
  this.book=book
  this.boardReady=Promise.all([book.ready,get('/city/v2/roadboards.json').then(r=>r.json())]).then(([,m])=>{
   this.plates=m;this.token++;tiles.update()
  }).catch(e=>console.warn('路名牌',e))

  tiles.streets=this;this.tiles=tiles;this.catalog=catalog;this.loaded=new Map;
  this.queue=new Set;this.failed=new Set;this.desired=new Set;this.key='';
  this.garage=new Garage();
  this.fleet=new Fleet(tiles.scene,innerWidth<720);this.lamps=new Forms(tiles.scene,innerWidth<720?13000:35400,'街道 · 护栏与设施');
  this.pending=false;this.token=0;this.timer=null;
  const f=this.lamps;
  this.ramp=(x,y,z,co,si,len,h,d,c,b,delta)=>{
   const index=f.box(x,y,z,co,si,len,h,d,c,b);
   if(index!==undefined)f.object.instanceMatrix.array[index*16+1]=delta;
  }
 }
 async load(k){
  this.queue.add(k);
  const root='/city/v2/streets/'+k;
  try{
   const [g,buf]=await Promise.all([readGLB(root+'.glb'),get(root+'.bin').then(r=>r.arrayBuffer())]);
   const m=g.children[0];routeMaterial(m);
   g.userData.props=new Float32Array(buf);
   this.tiles.roadJoints?.(k,g)
   this.bus?.align(k,g)
   if(!this.desired.has(k)){dispose(g);return}
   this.tiles.scene.add(g);this.loaded.set(k,g);this.token++;
  }catch(e){console.error(e);this.failed.add(k);this.tiles.errors.push('街道 '+k)}
  finally{this.queue.delete(k);this.tiles.update()}
 }
 get busy(){return this.queue.size||this.pending}
 erase(){
  if(!this.key)return;
  erasePools();this.wordmarks.clear();this.wordmarks.flush();
  clearTimeout(this.timer);this.key='';this.pending=false;
  this.garage.nearby.clear();
  this.fleet.reset();this.fleet.write();this.park?.reset();this.park?.write();this.lamps.begin();this.lamps.flush()
 }
 update(aim,d,camera,on,anim,fixtures=true){
  const x=aim.x,z=aim.z;
  const cam=camera.position,sets=[];
  if(on&&d<6800){
   for(const key of this.tiles.want){
    if(!this.catalog[key])continue;
    let [i,j]=key.split('_').map(Number);
    const gap=Math.hypot(Math.max(0,Math.abs(x-i*4096)-2048),Math.max(0,Math.abs(z+j*4096)-2048));
    if(gap<Math.max(1050,Math.min(4650,1.38*d)))sets.push([key,gap])
   }
  }
  const req=sets.sort((a,b)=>a[1]-b[1]).slice(0,9).map(a=>a[0]);
  this.desired=new Set(req);
  for(const [k,g] of this.loaded){
   if(this.desired.has(k)){g.visible=true;this.tiles.places.maskPanel(g.children[0]);continue}
   g.visible=false;
   if(!this.tiles.want.has(k)||d>7200){dispose(g);this.loaded.delete(k);this.token++}
  }
  for(const k of req){
   if(this.queue.size>=3)break;
   if(!this.loaded.has(k)&&!this.queue.has(k)&&!this.failed.has(k))this.load(k)
  }
  if(!on||d>=2900||!fixtures){this.erase();return}
  if(anim)return;
  const grid=Math.min(123,Math.max(28,d*.08));
  const id=this.tiles.places.key+'@'+[x,z,cam.x,cam.z,cam.y].map(u=>Math.floor(u/grid)).join(',')+';'+Math.round(Math.log(d)*11)+':'+this.token+'#'+req.join(',');
  if(id===this.key)return;
  this.key=id;this.pending=true;clearTimeout(this.timer);
  const cp=cam.clone();
  this.timer=setTimeout(()=>{this.populate(x,z,d,cp);this.pending=false;this.tiles.update()},65)
 }
 // Rebuild the visible instances synchronously on a handover. This retires
 // the old collision body and light pool in the same frame as the transfer.
 refreshCars(aim,camera){
  if(!this.key)return
  const cam=camera.position
  this.populate(aim.x,aim.z,Math.max(.5,cam.distanceTo(aim)),cam)
  this.tiles.update()
 }
 populate(x,z,d,cam){
  const garage=this.garage;garage.begin(cam.x,cam.z)
  const f=this.lamps,v=this.fleet;f.begin();v.reset();
  this.streetLife?.beginFrame(cam)
  this.traffic?.beginSignals()
  const spots=[],exclusions=[];
  for(const area of this.tiles.places.groups.values())if(area.visible)for(const obj of area.children){
   const entry=obj.userData.place?.roadspace;
   if(entry)exclusions.push(entry);
  }
  const bins=Array.from({length:18},()=>[]),batches=[];
  const range=Math.min(1610,Math.max(849,1.24*d));
  const fx=(x-cam.x)/d,fz=(z-cam.z)/d;
  for(const [key,g] of this.loaded){
   if(!g.visible)continue;
   const buf=g.userData.props,p=g.children[0].position,dx=p.x,dz=p.z,ix=batches.length;
   batches.push([buf,dx,dz,key]);
   for(let i=0;i<buf.length;i+=8){
    let kind=buf[i+4];
    if(kind===0||kind===10)continue;
    const a=dx+buf[i],b=dz+buf[i+2],C=(a-x)**2+(b-z)**2;
    if(C>range*range)continue;
    if(!allowedStreet(a,b,kind,exclusions,this.tiles.places))continue
    const l=(a-cam.x)*fx+(b-cam.z)*fz;
    if(l< -44)continue;
    const ds=(cam.x-a)**2+(cam.z-b)**2+(cam.y-buf[i+1])**2;
    const cost=Math.sqrt(Math.min(ds,C+d*d*.35));
    if((kind<=3&&cost>1100)||(kind>=7&&cost>680)||(kind===4&&cost>1050))continue;
    bins[Math.min(17,Math.floor(cost*18/1650))].push(i*16+ix);
   }
  }
  for(let n=0;n<bins.length;n++)for(let ref of bins[n]){
   const [b,x0,z0,key]=batches[ref%16],i=ref>>4;
   const x=x0+b[i],y=b[i+1],z=z0+b[i+2],angle=b[i+3],kind=b[i+4],u=b[i+5];
   if(kind<=3){
    const id=kind===1?key+':'+i:null
    if(id&&garage.hidden(id))continue
    if(this.traffic?.reserved(b,i,x,y,z))continue
    if(this.navigation?.reserved(b,i,x,y,z,id))continue
    if(this.bus?.reserved(x,y,z,kind))continue
    if(!v.add(x,y,z,angle,kind,u,n<=2&&d<610,0,0,d<62&&(x-cam.x)**2+(z-cam.z)**2<37**2))continue
    if(id)garage.observe(id,x,y,z,angle,u)
    spots.push([x,y,z,6.47,10,kind===1?5.08:7.73,angle])
   }
   else if(f.p+20<f.limit){
    const first=f.p
    prop(x,y,z,angle,kind,u,b[i+6],b[i+7],n<6?1:0,f.box,this.ramp)
    if(kind===11&&f.p-first>=10)this.traffic?.signal(angle,first,x,y,z,f.p-first)
    this.streetLife?.place(x,y,z,angle,kind,first,f.p)
   }
  }
  const ink=this.wordmarks;ink.clear()
  if(d<848){
   const list=[]
   for(const [key,g]of this.loaded){
    if(!g.visible)continue
    for(const row of this.plates[key]||[]){
     const [x,n,e,c,s,id]=row
     const distance=Math.hypot(x-cam.x,n+cam.z,e+2.75-cam.y)
     if(distance>271||!this.book.records[id])continue
     if(exclusions.some(([a,b,w,h,u,v])=>Math.abs((x-a)*u+(n-b)*v)<w&&Math.abs((x-a)*v-(n-b)*u)<h))continue
     list.push([distance,row])
    }
   }
   list.sort((a,b)=>a[0]-b[0])
   for(const [d,row]of list)if(f.p+18<f.limit)board(f.box,d<161?ink.write:null,row,this.book.records[row[5]],d<48)
  }
  ink.flush(cam)
  v.write();f.flush();
  this.park?.reset();
  for(const car of garage.moved.values()){
   const {key,x,y,z,t,seed,pitch,roll}=car
   const dist2=(x-cam.x)**2+(z-cam.z)**2+(y-cam.y)**2
   if(dist2>1770**2)continue
   this.park??=new Fleet(this.tiles.scene,innerWidth<720,true)
   if(this.park.add(x,y,z,t,1,seed,dist2<199**2,pitch,roll,d<62&&dist2<37**2))garage.observe(key,x,y,z,t,seed,pitch,roll)
  }
  for(const cell of this.tiles.places.groups.values()){
   if(!cell.visible)continue;
   for(const m of cell.children){
    const pos=m.userData.place;
    if(pos.parked){
     if(!this.park)this.park=new Fleet(this.tiles.scene,innerWidth<720,true);
     for(const [px,pn,h,t,seed,pitch,roll] of pos.parked){
      const dx=px-cam.x,dz=-pn-cam.z;
      const dist2=dx*dx+dz*dz+(h-cam.y)**2;
      if(dx*fx+dz*fz< -17||dist2>1770**2)continue;
      const id='P:'+px+':'+pn+':'+seed
      if(!garage.hidden(id)&&this.park.add(px,h,-pn,t,1,seed,dist2<199**2,pitch,roll,d<62&&dist2<37**2))
       garage.observe(id,px,h,-pn,t,seed,pitch,roll)
     }
    }
    for(const [x,n,y,r,intensity,k] of pos.pools||[])spots.push([x,y,-n,r,k,intensity])
   }
  }
  this.park?.write();
  streetPools(x,z,d,f,spots)
 }
}

export function allowedStreet(a,b,kind,exclusions,places){
    if(exclusions.length&&exclusions.some(([e,n,w,h,c,s])=>Math.abs((a-e)*c-(b+n)*s)<w&&Math.abs((a-e)*s+(b+n)*c)<h))return false;
    if(kind===17&&a>288&&a<334&&b>9722&&b<9963&&places.active.has('skp'))return false;
    if((kind===17||kind===23||kind===4)&&Math.abs(a)<139&&Math.abs(b)<95&&places.active.has('tianfu'))return false;
    if((kind===4||kind===5||kind===6||kind===11)&&(a+547)**2+(b-8303)**2<79**2&&places.active.has('jiaozi'))return false;
    if(kind<=3&&places.active.has('avenue')){
     const diff=-b+8302.725-.021*(a+547),norm=a+547+.021*(-b+8302.725);
     if(Math.abs(diff-2.52)<(kind===1?21:24.6)&&Math.abs(norm+1.32)<(kind===1?26.77:31.2))return false
    }
 return true
}
