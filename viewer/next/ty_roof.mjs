// Upper terraces interpreted from northern aerial (2022). Outer balconies
// face the long edge of each pavilion. Cast stone piers and copper vents.
import {variant} from './roofs.mjs'
const clay=0xac745b,sand=0xd2a879,cap=0xc18a6b,rim=0x925e49,stone=0xd8b68e,ivory=0xe6caa9,wood=0x85634c
const north=(x,z)=>[
 [x-.24,z,11.26,10.68,1],[x+41.54,z+.15,9.181,10.71,1],
 [x-11.02,z-8.12,8.77,8.345,0],[x+53.81,z-7.712,7.964,7.978,0],
 [x-2.84,z+11.418,13.83,7.238,2],[x+45.595,z+11.644,12.775,7.21,2],
 [x+20.63,z+.162,18.272,3.069,3]]
export const tyTops={
 w479409319:north(-1114.32,10805.84),
 w479409318:north(-1016.07,10805.62),
 w479409320:[[-1191.73,10805.91,12.48,11.58,1],[-1192.4,10852.015,12.32,12.173,1],
  [-1189.89,10795.02,14.683,6.15,0],[-1191.61,10862.703,11.89,6.951,0],
  [-1176.5,10807.839,9.467,9.991,2],[-1175.63,10848.531,8.726,8.651,2]],
 w398480329:[[-924.24,10823.36,8.844,10.39,1],[-923.64,10871.5,10.604,11.115,1],
  [-913.32,10823.949,8.398,9.817,0],[-923.44,10883.31,9.919,8.183,0],
  [-931.57,10830.716,8.735,6.913,2],[-934.358,10870.613,7.731,8.125,2]],
 w398481470:[[-922.44,10917.604,12.205,10.583,1],[-921.41,10956.932,11.712,11.458,1],
  [-923.04,10905.81,10.329,7.916,0],[-918.46,10969.484,15.398,9.69,0],
  [-934.94,10917.691,7.87,10.033,2],[-933.357,10956.931,8.394,9.411,2]]
}
export function crowns(h,lod,put){
 const r=h.random||(h.random=variant(h.id))
 for(const [x,z,w,d,kind] of tyTops[h.id]||[]){
  const B=(a,b,y,W,H,D,c,m=0)=>put(x+a,h.top+y,z+b,1,0,W,H,D,c,m)
  if(kind===3){
   B(0,0,1.27,w,.196,d,0xbdb4a0,22)
   if(lod)for(const sign of [-1,1]){
    B(0,d*sign*.45,.274,w,.547,.291,rim,16)
    for(let j=0;j<=7;j++)B(w*(j/7-.5),d*sign*.461,.632,.132,1.263,.136,stone,23)
   }
   continue
  }
  if(!kind||kind===2){
   const green=kind===0
   B(0,0,.012,w,.144,d,green?0x808655:0xc8ba9c,green?21:22)
   for(let k=0;k<4;k++){
    const us=[1,0,-1,0][k],vs=[0,1,0,-1][k],W=us?w:d,D=us?d:w
    const place=(q,y,t,b,H,a,c,m=0)=>put(x+us*q-vs*t,h.top+y,z+vs*q+us*t,us,vs,b,H,a,c,m)
    place(0,.247,.48*D,W,.457,.4,stone,16)
    if(lod){
     place(0,.493,.48*D,W+.139,.093,.478,ivory)
     place(0,.72,.48*D,W+.071,.386,.081,wood,20)
     place(0,.947,.48*D,W+.105,.091,.119,wood)
    }
    if(green){
     place(0,.337,.48*D-.744,W-1,.41,1.212,0x647039,21)
     if(lod>0)for(let j=0;j<5;j++){
      const col=[0x899652,0x627935,0x71864c][(k+j)%3]
      place((j-2)*(W-1.8)/5,.359,.48*D-.76,(W-1.746)*.212,.62+r(k,j)*.894,1.14,col,21)
     }
    }
   }
   if(lod>=1){
    const col=green?ivory:stone,dx=w*.319,dz=d*.24
    for(const s of [-1,1]){
     B(s*dx,0,2.372,.27,.192,dz*2+.842,col)
     B(0,s*dz,2.261,dx*2+.821,.262,.233,col)
     for(const t of [-1,1])B(s*dx,t*dz,1.126,.249,2.281,.25,sand,16)
    }
    const m=Math.round(dx*2/.793)
    for(let j=0;j<=m;j++)B(dx*(2*j/m-1),0,2.527,.145,.159,dz*2+.94,wood)
    if(green)for(let j=0;j<3;j++)B((j-1)*1.197,-.55,.124,1.17,.173,d*.512,0xc8b898,22)
   }
   continue
  }
  B(0,0,1.56,w*.54,3.165,d*.558,0x986653,16)
  B(0,0,3.237,w*.59,.242,d*.604,0x928478,22)
  if(lod){
   B(0,-d*.113,3.48,w*.375,.283,d*.246,0xb08b73,22)
   B(w*.161,d*.277,1.16,1.27,2.28,.19,0x4d3c37,24)
   for(const sign of [-1,1])B(sign*w*.347,sign*d*.269,.641,1.125,1.221,1.403,0x9a8f83,12)
  }
  for(let k=0;k<4;k++){
   const ux=[1,0,-1,0][k],uz=[0,1,0,-1][k],W=ux?w:d,D=ux?d:w
   const p=(a,y,t,l,b,e,c,m=0)=>put(x+ux*a-uz*(D/2+t),h.top+y,z+uz*a+ux*(D/2+t),ux,uz,l,b,e,c,m)
   p(0,4.011,0,W+.616,.942,.667,clay,16)
   p(0,.651,0,W+.448,1.315,.561,clay,16)
   p(0,2.272,-.231,W,2.612,.094,rim,24)
   if(lod>0){
    p(0,4.548,.062,W+.837,.113,.9,cap,23)
    p(0,3.451,.15,W+.739,.167,.8,rim)
    p(0,1.343,.106,W+.564,.199,.761,cap,23)
   }
   const count=Math.max(3,Math.round(W/3.3))
   for(let j=0;j<count;j++){
    const o=W*(j/count-.5)
    p(o,2.168,0,j?.723:.861,3.126,j?.471:.672,clay,16)
    if(lod>1){
     p(o,2.317,.273,j?.169:.511,2.303,.179,0xb6785e)
     p(o,3.261,.001,j?.815:.969,.237,.729,cap)
    }
   }
  }
 }
}
