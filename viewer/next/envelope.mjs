import {yulinSchool} from './yulinSchool.mjs'
import {yulinRoad} from './yulin.mjs'
import {wallIndex} from './wall.mjs'
import {ridgeLines,capHips} from './ridgeline.mjs'
import {tianyue} from './ty.mjs'
import {storefront,overlaps,publicDoor} from './storefront.mjs'
import {cottage as atHome} from './cottage.mjs'
import {domestic} from './homes.mjs';
import {roofDetail,variant,TAG} from './roofs.mjs';
/* Shared by the real-time city, neighborhood exporter, and offline Blender scene builder.
   All offsets below are metres. Rows describe footprint solids. Roof equipment, rails, blades,
   air conditioners and canopy assemblies are separate inferred objects, never counted as houses. */
export const faces = {
 coping:0xbdbab1, edge:0xebe4d4,stone:0xa8a596,copper:0xa58261, metal:0x8e9393,
 seam:0x767979,steel:0x535d60,grey:0x737875,ink:0x343f42,coal:0x30373a,
 stucco:0xd6cfc0,white:0xebeae4, tile:0x535552, dark:0x253941,glass:0x45616b,
 blue:0x628290,solar:0x324757,red:0x9e4833,lamp:0xffe0a6,wood:0x765038
};
const C=faces;
const fract=x=>x-Math.floor(x),rng=(v,n)=>fract(Math.sin(v*28.2158+n*2.7134)*4385.769);
export function footprint(row,index,indices,positions,style,prev,dx=0,dz=0,walls=null){
 const k=index*6,mode=style[k],epoch=style[k+1],pitch=style[k+2],seed=style[k+3],floors=style[k+4],rise=style[k+5]/50;
 const [stop,id,title,height,base,src,levels,kind,area,elev,x,n,parent]=row;
 if(!mode||height<2.85||area<9||height-base<2||mode===9||mode===10||mode===11||id==='w430060724')return;
 const edge=[];let longest=0,lengths=0,main,top=-1e6;
 const saved=walls?.wallOffsets
 const begin=saved?saved[index]:prev*3,end=saved?saved[index+1]:stop*3-3
 for(let a=begin;a<end;a+=saved?1:3){
  const f=saved?walls.wallBases[a]:wallIndex(indices,a,positions);if(f===-1)continue;
  const i=f*3;
  const sx=positions[i]+dx,sz=positions[i+2]+dz,vx=positions[i+3]-positions[i],vz=positions[i+5]-positions[i+2],len=Math.hypot(vx,vz);
  top=Math.max(top,positions[i+7],positions[i+10]);
  if(len>.001){
   const e={sx,sz,len,ux:vx/len,uz:vz/len,bays:Math.max(1,Math.round(len/2.65))};
   edge.push(e);lengths+=len;
   if(len>longest){longest=len;main=e}
  }
  if(!saved)a+=3
 }
 if(!main||longest<1||edge.length>490)return;
 const ridges=pitch===4?ridgeLines(indices,positions,prev,stop,dx,dz,top):null;
 return {ridges,x,z:-n,id,title,parent,foot:elev-500+base,base:elev-500,levels,src,height,top,area,kind,mode,epoch,pitch,seed,floors,rise,edge,main,longest,lengths}
}
// put(x,y,z,ux,uz,width,height,depth,24bitMaterial,illuminationClass)
export function decorate(h,lod,put,viewer,pass=0,mark=null){
 if(h&&pass!==2&&h.pitch===4&&lod>0)capHips(h,lod,put)
 if(h&&h.form>=9&&h.form<=11)return tianyue(h,lod,put,viewer,pass,mark);
 if(h&&lod>=0&&pass!==2&&!(h.form===27&&h.height<8.2))roofDetail(h,lod,put,viewer);
 if(pass===1)return;
 if(!h||lod<0)return;
 const {x,z,id,mode,epoch,pitch,seed,floors,rise,edge,main,longest,area,foot,top,base,height}=h;
 const glass=mode===4,home=mode===2||mode===3,walkup=mode===2,cottage=mode===1,temple=mode===6,shop=mode===8,work=mode===5,school=mode===7;
 const fd=(top-base)/Math.max(1,floors);
 const pick=n=>rng(seed,n);
 const frame=glass?0x95a5ad:home?seed%2?0xd9d3c5:0xbcb3a2:C.coping;
 const basecolor=temple?C.red:epoch===1?0x918273:seed%3===0?0x8e8474:0x969593;
 const light=seed%3===0?1:0;
 const projecting=lod>=2&&fd>=2.1;
 const minFloor=Math.max(1,Math.ceil((foot-base)/fd));
 for(let j=0;j<edge.length;j++){
  const {sx,sz,ux,uz,len,bays}=edge[j];
  if(len<.5)continue;
  const mid=len*.5;
  const at=(o,y,t,b,a,d,c,m=0,slope=0,fall=0,suite=null,theta=0,shear=0)=>{
   const x=sx+ux*o-uz*t,z=sz+uz*o+ux*t;
   if(!theta)return put(x,y,z,ux,uz,b,a,d,c,m,slope,fall,suite,shear);
   const C=Math.cos(theta),S=Math.sin(theta);
   return put(x,y,z,ux*C-uz*S,uz*C+ux*S,b,a,d,c,m,slope,fall,suite,shear);
  };
  const visible=!viewer||((viewer.x-sx)*(-uz)+(viewer.z-sz)*ux>-.4);
  if(!pitch){
   if(lod>=1||height>52){
    if(len>1.15){
     at(mid,top+.29,-.12,len+.12,.62,.26,glass?C.metal:C.coping);
     if(lod>=2)at(mid,top+.62,-.12,len+.18,.105,.36,glass?C.edge:C.stucco)
    }
   }
  }else if(lod>=1){
   const ridge=temple?.66:.34;
   at(mid,top-.10,.04,len+2*ridge,.24,ridge*2,temple?C.coal:C.tile);
   if(lod>=2)at(mid,top-.29,.11,len+.51,.16,ridge*1.13,temple?C.wood:C.seam)
  }
  if(lod===0||len<2.143||!visible)continue;
  if(h.form===27){yulinSchool(h,edge[j],j,lod,at,viewer,mark);continue}
  if(h.form===19&&yulinRoad(h,edge[j],j,lod,at,viewer,mark))continue
  const faced=edge[j].vendors?.length>0;
  if(faced||shop)storefront(h,edge[j],j,lod,at,viewer,mark);
  if(len<2.7)continue;
  if(cottage&&h.form>=7){atHome(h,edge[j],j,lod,at,viewer,mark);continue}
  if(home||cottage){domestic(h,edge[j],j,lod,at,viewer,mark);continue}
  if(temple){
   at(mid,top-.52,.14,len+.8,.32,.41,0x8c3322);
   at(mid,top-.37,.38,len+.78,.075,.16,0xe2b363,light);
   at(mid,foot+.28,.41,len,.67,.84,C.coping);
   for(let l=0;l<=bays;l++){
    at(l*len/bays,(top+foot)*.5,.14,.32,top-foot,.34,C.red);
    if(lod>=2){
     at(l*len/bays,top-.74,.18,.66,.31,.76,C.wood);
     at(l*len/bays,foot+.77,.18,.44,.3,.48,C.metal)
    }
   }
   continue
  }
  if(work){
   if(len>10&&lod>=2){
    at(mid,foot+1.56,.04,4,3.1,.16,C.steel);
    at(mid,foot+3.34,.59,4.7,.16,1.2,C.metal)
   }
   continue
  }
  if(glass){
   const side=seed%3;
   const strip=lod>=3?1:lod>=2?2:5;
   for(let t=0;t<=bays;t+=strip){
    const edge=t===0||t===bays;
    const bottom=faced&&overlaps(h.edge[j],t*len/bays,.55)?Math.min(top-.027,foot+Math.max(fd,2.79)):foot;
    at(t*len/bays,(bottom+top)*.5,.13,edge?.46:side===1?.27:.165,top-bottom,edge?.55:.31,side===2?C.metal:C.coping,edge&&height>92&&seed%3===0?1:0)
   }
   for(const y of [3.9,top-foot-.85])if(y<height&&y>0)at(mid,foot+y,.24,len+.2,.42,.61,C.metal,light);
   if(lod>=2)for(let f=1;f<floors;f++)if(lod>2||f%5===0)at(mid,base+fd*f,.09,len,.17,.24,C.seam);
   if(len>9&&lod>=2&&!faced){
    at(mid,foot+Math.min(4.9,fd),1.4,Math.min(len*.55,11),.37,3.24,C.metal);
    at(mid,foot+Math.min(4.8,fd)-.09,2.91,Math.min(len*.55,11),.10,.09,C.lamp,1)
   }
   continue
  }
  if(lod===1){
   if(len>9&&height>18){
    at(mid,foot+fd,.16,len+.1,.34,.43,basecolor);
    if(mode===3&&len>15)for(let n=1;n<=2;n++)at(len*n/3,(top+foot)*.5,.18,.62,top-foot,.44,frame)
   }
   continue
  }
  const bay=len/bays;
  const mainSide=len>=longest*.48||len>12;
  const opaque=seed%2;
  if(len>=5){
   at(mid,foot+.45,.057,len,1.02,.14,basecolor);
   at(mid,foot+Math.min(fd,height*.65),.17,len+.16,.22,.44,frame);
   at(mid,top-.47,.113,len+.14,.235,.31,frame)
  }
  if(!projecting||bays<2||bay<1.5||fd>7.8)continue;
  if(school||shop){
   for(let f=1;f<floors;f++)at(mid,base+fd*f,.124,len,.28,.32,frame)
  }
  if(lod>=3&&mainSide){
   for(let t=0;t<bays;t++){
    const o=bay*(t+.5);
    for(let f=0;f<floors;f++){
     const y=base+(f+.52)*fd;
     if(f===0&&(shop||home||faced&&overlaps(edge[j],o,bay)))continue;
     at(o,y-.275*fd,.112,.69*bay,.14,.34,frame);
     if(lod>=4){
      at(o,y,.063,.078,.54*fd,.16,C.metal);
      at(o,y+.123*fd,.058,.59*bay,.062,.15,C.steel);
      at(o,y+.293*fd,.11,.72*bay,.15,.37,basecolor);
     }
    }
   }
  }
  if(school&&len===longest&&!faced&&!publicDoor(h,edge[j])){
   const width=Math.min(len*.46,3.65);
   at(mid,base+1.31,.1,width,2.68,.24,C.glass);
   at(mid,base+2.73,.87,width+.88,.24,2.02,C.coping);
   at(mid,base+2.62,1.87,width+.65,.061,.07,C.lamp,1);
   for(let i=0;i<3;i++)at(mid,base+.04+i*.14,.87-i*.28,width+.53,.16,1.75-i*.54,C.stone);
   for(const k of [-1,1])at(mid+k*width*.43,base+1.3,1.52,.17,2.65,.24,C.steel);
  }
 }
}
const qOk=len=>len>8.8;
