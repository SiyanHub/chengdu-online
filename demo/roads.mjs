import * as T from 'three'
import {Batch,rng,line,amber} from './kit.mjs'
import {roads} from './stops.mjs'
const pi=Math.PI
const half=6.6
export const waterAt=(x,z)=>x>65&&x<251&&z< -45&&z> -125
export function base(land,visible){
 const deck=new Batch('石板铺地')
 // Separate riverbed, raised promenades and the bridge approaches.
 for(const [x,z,r,b] of [[-280,-223,65,223],[65,-223,251,-125],[65,-45,251,223],[251,-223,291,223]]){
  for(let a=x;a<r;a+=14)for(let k=z;k<b;k+=14){
   deck.rect(a,k,Math.min(r,a+14),Math.min(b,k+14),.082,0xe5ded1,0,3.5)
  }
 }
 deck.mesh(land,'walk',false)
 const edge=new Batch('石岸')
 for(const z of [-45,-125]){
  edge.box(158,-4,z,186,8,.35,0x766f66,1)
  edge.box(158,.085,z,186,.205,.79,0xaaa597,1)
  for(let x=65;x<250.1;x+=2){
   if(x>=151&&x<=171)continue
   edge.box(x,.64,z,.18,1.09,.2,0x9b9082,1)
   edge.box(x,1.212,z,.25,.105,.27,0xc5b89d,1)
   if(x<249&&x!==149)for(const h of [.49,1.02])edge.box(x+1,h,z,2,.12,.14,0xb4a895,1)
  }
 }
 for(const x of [65,251]){
  edge.box(x,-4,-85,.41,8,80,0x726c65,1)
  edge.box(x,.92,-85,.22,.29,80,0x968979,1)
  for(let z=-45;z>-125;z-=2.5)edge.box(x,.54,z,.24,1.3,.24,0x82796e,1)
 }
 edge.mesh(land)
 const water=new Batch('锦水')
 water.rect(65,-125,251,-45,-7.19,0x49756e,50)
 water.mesh(visible,'city',false)
 const trees=new Batch('花圃')
 for(const [x,z,w,d] of [[-217,-154,59,92],[-200,-55,44,66],[-158,-164,21,99],[-23,-110,26,134],[104,-156,95,25],[203,-158,61,26],[91,-28,58,8],[-101,-206,98,16]]){
  trees.rect(x-w/2,z-d/2,x+w/2,z+d/2,.12,0xabc595,0,2.4)
 }
 trees.mesh(land,'field',false)
}
export function street(group,plants){
 const p=[],lines=new Batch('Markings'),ribbon=new Batch('锦里南街'),random=rng(328)
 const car=(x,z,a,seed)=>p.push(x,.119,z,a,1,seed,0,0)
 const prop=(x,z,a,k,u=0,w=1,s=6)=>p.push(x,.105,z,a,k,u,w,s)
 car(0,1.94,0,.527)
 for(const [x,z,t,seed] of [[-24,4.91,0,.07],[-45,-4.95,pi,.216],[-93,4.94,0,.672],[71,4.82,0,.78],[79,-4.89,pi,.571],[61,-4.82,pi,.497],[24.2,-47,pi/2,.193],[33.79,70,-pi/2,.808]])car(x,z,t,seed)
 // The same ribbon representation as the main transport tool. The metre
 // chainage and signed cross-section let the driving module locate a lane.
 const roadAttrs=[]
 for(const [name,px,pn,ux,un,start,end] of roads){
  const uz=-un,ang=Math.atan2(uz,ux)
  const at=(d,w)=>[px+d*ux-w*uz,-pn+d*uz+w*ux]
  const entries=[]
  for(const [other,x,n,a,b,s,e]of roads){
   if(a===ux)continue
   const along=(x-px)*ux+(n-pn)*un,lateral=(px-x)*a+(pn-n)*b
   if(lateral>=s-8&&lateral<=e+8&&along>start-10&&along<end+10)entries.push(along)
  }
  const open=(t,gap)=>!entries.some(q=>Math.abs(q-t)<gap)
  const first=ribbon.p.length/3,steps=Math.ceil((end-start)/5.9)
  for(let j=0;j<=steps;j++){
   const d=start+(end-start)*j/steps
   for(const w of [-half,half]){
    const [x,z]=at(d,w)
    ribbon.vertex(x,ux?.119:.116,z,d+320,w,0xadb3b6,0)
    roadAttrs.push(6,4,53,110)
   }
   if(j){
    const i=first+(j-1)*2
    ribbon.i.push(i,i+1,i+2,i+2,i+1,i+3)
   }
  }
  const mark=(d,w,a,b,c,m=.135)=>{
   const [x,z]=at(d,w)
   lines.box(x,m,z,a,.009,b,c,0,undefined,ang)
  }
  for(let d=start+1.5;d<end;d+=3){
   if(!open(d,9.7))continue
   for(const s of [-1,1]){
    mark(d,s*.092,3,.072,0xf3b841)
    mark(d,s*6.37,3,.103,0xd2d0bd)
    if(open(d,13.1))mark(d,s*3.25,1.55,.096,0xeeeadd)
   }
  }
  for(const t of new Set(entries))for(const side of [-1,1]){
   const d=t+side*8.2
   if(d<start||d>end)continue
   for(let i=-8;i<=8;i++)mark(d,i*.692,2.16,.329,0xeae7d8,.138)
   mark(d+side*1.66,-side*3.21,.25,6.15,0xeee9d3,.136)
   const [x,z]=at(t+side*9.77,-side*7.17)
   prop(x,z,ang+(side===1?pi:0),11,.236,12.6)
  }
  for(let d=start+4;d<end;d+=8){
   if(!open(d,13))continue
   for(const side of [-1,1]){
    const [x,z]=at(d,side*7.65)
    if((Math.abs(z)<12&&x> -18&&x<19)||(x< -44&&x> -116&&z<0&&z> -23)||waterAt(x,z))continue
    if(random()<.35)prop(x,z,ang,4,0,side)
    else plants.push([x,-z,.142,6.35+3.7*random(),3.35+1.68*random(),Math.floor(random()*3),Math.floor(256*random())])
    if(random()>.48&&open(d,19)&&!(Math.abs(z)<16&&x> -136&&x<88)&&!(Math.abs(x-29)<9&&z> -110&&z<171)){
     const [a,b]=at(d,side*4.96)
     car(a,b,side>0?ang:ang+pi,random())
    }
   }
  }
 }
 prop(-36,-7.99,0,4,.35,-1,6)
 prop(-8,8.95,0,12,.23,1,7)
 for(const [x,z,t]of [[-65,-15,pi],[-71,-15,pi],[-112,-15,pi],[192,-43,pi],[203,-43,pi],[67,34,-pi/2],[192,-127,0]])prop(x,z,t,14,.31)
 for(let x=79;x<244;x+=16){
  if(Math.abs(x-162)<13)continue
  for(const z of [-43.9,-126.1])prop(x,z,0,13,.6,z< -90?-1:1)
 }
 const mesh=ribbon.mesh(group,'road',false)
 // Lane coordinates are in metres. This also fixes asphalt grain scale.
 mesh.geometry.setAttribute('lane',new T.Uint8BufferAttribute(roadAttrs,4))
 const t=mesh.material.map.clone();t.repeat.set(1/4,1/4);t.needsUpdate=true;mesh.material.map=t
 lines.mesh(group,'plain',false)
 group.userData.props=new Float32Array(p)
}
export function basketball(group){
 const floor=new Batch('球场'),paint=new Batch('Markings'),kit=new Batch('Equipment')
 const x=76.5,z=47,off=0xeee8d1
 const stripe=(a,b,c,d)=>line(paint,x+a,z+b,x+c,z+d,.164,.072,off,.01)
 floor.rect(x-16,z-9.45,x+16,z+9.45,.151,0x397474,0)
 floor.rect(x-14,z-7.5,x+14,z+7.5,.155,0x407d7d,0)
 for(const s of [-1,1]){
  floor.rect(x+s*8.2,z-2.44,x+s*14,z+2.44,.158,0xb36344,0)
  stripe(-14,s*7.5,14,s*7.5);stripe(s*14,-7.5,s*14,7.5)
  stripe(s*8.2,-2.44,s*8.2,2.44)
  stripe(s*8.2,2.44,s*14,2.44);stripe(s*8.2,-2.44,s*14,-2.44)
  paint.ring(x+s*8.2,.177,z,1.76,.075,off)
  const a=s===1?pi:0
  paint.ring(x+s*12.42,.178,z,6.75,.077,off,a-pi*.5,a+pi*.5)
  for(const k of [-1,1])stripe(s*12.42,k*6.78,s*14,k*6.78)
  const pole=x+s*14.63,board=x+s*12.85,ring=x+s*12.42
  kit.box(pole,.41,z,.88,.58,1.52,0x155860)
  kit.box(pole,1.99,z,.23,3.6,.25,0x176466)
  kit.box((pole+board)/2,3.398,z,1.84,.14,.15,0x216761)
  kit.box(board,3.64,z,.092,1.05,1.79,0xe0e8dc)
  for(const k of [-1,1]){
   kit.box(board-s*.052,3.585+k*.195,z,.018,.024,.61,0xb43620)
   kit.box(board-s*.052,3.585,z+.299*k,.018,.41,.025,0xb43620)
  }
  kit.box(board-s*.164,3.21,z,.311,.076,.17,0xd8431e)
  for(let i=0;i<24;i++){
   const a=pi*i/12
   kit.box(ring+.23*Math.cos(a),3.21,z+.23*Math.sin(a),.071,.027,.022,0xe74616,0,undefined,a+pi/2)
   if(i%2===0)kit.box(ring+.211*Math.cos(a),3,z+.211*Math.sin(a),.009,.412,.009,0xedeada,0,undefined,a-pi/2,.144)
  }
  for(let j=1;j<4;j++)kit.ring(ring,3.22-j*.127,z,.236-j*.02,.013,0xf3e7cf,0,pi*2,20)
 }
 stripe(0,-7.5,0,7.5)
 paint.ring(x,.177,z,1.75,.078,off)
 floor.mesh(group,'plain',false)
 paint.mesh(group,'plain',false)
 kit.mesh(group,'plain').userData.hoops=[-1,1].map(s=>({point:new T.Vector3(x+s*12.42,3.21,z),normal:new T.Vector3(-s,0,0)}))
}