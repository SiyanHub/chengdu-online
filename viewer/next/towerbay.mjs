/* At each level, casements and metal intake screens sit on the same module
   as the procedural aperture in homes.mjs. These are architectural study
   variants, not surveyed window positions. Use actual metres throughout. */
import {finishes} from './aptstyle.mjs'
import {allow} from './dwelling.mjs'
export const late=c=>c>=20&&c<=23
export function modernGrid(code,stairs,bay,slot,span,k){
 const air=!stairs&&slot===span
 const stone=code===20,fine=code===23
 const start=stairs?.152:fine?.074:code===22?.103:bay?.183:stone?.209:.267
 const end=stairs?.856:fine?.932:code===22?.895:stone?.831:.872
 const width=stairs?(fine?.285:stone?.211:.246):air?(fine?.307:.285):fine?.421:code===22?.394:bay?.368:.334
 return {air,start,end,width,shift:air?-.093:0}
}
export function newBay(args){
 const {h,e,j,lod,at,eye,k,q,D,low,high,fd,near,close,distance,walk,overlap,slot,code}=args
 const [edge,stone,metal,base,pale]=finishes[code]
 const {stairs,bayWindow:bay}=slot
 const ochre=code===20,ash=code===21,snow=code===22,fine=code===23
 const {air,start,end,width,shift}=modernGrid(code,stairs,bay,slot.slot,slot.span,k)
 const c=q+D*shift,w=2*D*width,L=c-w*.5,R=c+w*.5
 const lo=h.base+fd*low,highY=h.base+fd*high,H=highY-lo
 if(H<1.1)return
 const trim=fine?0x373838:ochre?0x604537:snow?0x3e505d:0x707574
 const intake=ash?0x797e81:ochre?0x6e5845:snow?0x4d5251:0x424742
 const bright=fine?0xa5957e:ochre?0xb08a58:snow?0x778690:0x9aa5a7
 const p=air?q+D*.349:q
 const capW=air?D*(fine?.177:.201):0
 const groundFree=walk||overlap
 const first=low===0&&groundFree?1:low
 const bottom=h.base+fd*first,T=highY-bottom
 const middle=.5*(bottom+highY)
 if(T<.33)return
 // Keep all fixed jambs clear of the entrance and retail zone below.
 if(stairs){
  const a=ochre?edge:snow?stone:fine?metal:edge
  for(let s of [-1,1]){
   at(q+s*D*.389,middle,.151,D*(fine?.107:.134),T,.345,a,16)
   if(near)at(q+s*D*.304,middle,.258,.044,T,.126,trim,23)
   if(ochre&&near)at(q+s*D*.418,middle,.327,.095,T,.141,pale,16)
  }
  at(q,highY-.092,.172,D*.928,.284,.527,stone,16)
 }else if(snow&&!air&&bay||fine&&bay){
  for(const s of [-1,1])at(c+s*(w*.5+.062),middle,.146,.135,T,.357,fine?edge:stone,16)
 }
 if(air){
  const extent=snow?.321:ochre?.518:ash?.273:.426
  if(lod>=2){
   at(p,middle,extent*.432,capW+.059,T,extent*.962,intake,54,0,0,[0,0,capW+.059,T])
   for(const s of [-1,1])at(p+s*capW*.505,middle,extent*.501,.052,T,extent+.055,trim,23)
  }else at(p,middle,.084,capW+.048,T,.226,intake,54)
 }
 if(lod<2||!near&&!bay&&distance>316)return
 const stood=fd*start,cap=fd*end,winH=cap-stood
 const length=bay?(fine?.338:snow?.423:ochre?.469:.377):stairs?.162:fine?.163:snow?.195:.184
 const rim=ochre?stone:fine?metal:snow?bay?metal:stone:stone
 for(let f=first;f<high;f++){
  const y=h.base+fd*f,l=y+stood,t=y+cap
  const diff=Math.abs((eye?.y??y)-y)
  const detail=near&&diff<(close?108:75),focused=close&&diff<57&&distance<80
  if(air&&(near||f%3===0)){
   const ext=snow?.348:ochre?.532:ash?.278:.427
   at(p,y+.033,ext*.506,capW+.119,.105,ext+.076,ash?stone:trim,23)
   if(detail)at(p,y+fd*.478,ext-.036,capW+.039,.027,.046,bright,23)
  }
  if(!detail&&!bay&&!stairs&&f>1)continue
  const wide=stairs?w+.218:air?w+.127:w+.215
  const fH=fine?.087:ochre?.142:ash?.112:.123
  at(c,l-.5*fH,length*.5,wide,fH,length+.052,rim,16)
  if(stairs){
   if(ochre||ash)at(q,l-fH-.075,.091,wide,.141,.27,ochre?edge:trim,16)
   else at(q,y+.09,.072,w+.198,.167,.194,metal,23)
  }
  if(!detail)continue
  if(!stairs&&(bay||fine||snow)){
   at(c,t+fH*.479,length*.498,wide,fH,length+.047,rim,16)
   for(const s of [-1,1])at(c+s*(w*.5+.031),(l+t)*.5,.381*length,.076,winH,length*.893,trim,23)
   if(focused&&bay){
    const band=ash?.64:ochre?.55:.895
    // A separate, transparent corner light on the projecting sill.
    if(!snow&&!fine){
     for(const s of [-1,1])at(c+s*(w*.5-.013),(l+t)*.5,length*.421,.037,winH,.883*length,0x758993,41)
    }
    at(c,l+band,length-.031,w+.031,.046,.062,trim,23)
    for(const s of [-1,1])at(c+s*(w*.5-.015),l+.5*winH,length-.026,.061,winH,.065,trim,23)
    if(ochre)at(c,t+.117,length,wide+.018,.038,.095,pale,16)
   }
  }
  if(focused){
   const d=args.detailWall
   if(d&&Math.hypot(distance,diff)<d.near*17.3){
    if(air&&capW>.302&&allow(d.b,9)){
     // Fins are fastened to the projected intake, not to the window.
     const span=snow?.321:ochre?.518:ash?.273:.426
     const z=.917*span,run=capW+.012,H=Math.min(1.37,fd*.435)
     at(p,y+.517*fd,z+.011,run,H,.058,intake,66)
     for(let i=0;i<6;i++)at(p,y+.517*fd+H*((i+.5)/6-.5),z+.047,
       run,.019,.098,trim,62,0,-.041)
     for(const s of [-1,1])at(p+s*(capW*.5-.024),y+.517*fd,z+.057,.043,H+.084,.09,bright,62)
    }
    if(!bay&&!stairs&&stood<.66&&allow(d.b,6)){
     for(const s of [-1,1]){
      const a=c+s*(w*.5-.093)
      at(a,l+.096,.178,.081,.151,.093,bright,62)
      at(a,l+.015,.112,.074,.075,.237,trim,62)
      at(a,l+.102,.224,.037,.031,.036,metal,62)
     }
    }else if(!stairs&&winH>1.112&&allow(d.b,4)){
     const col=ash||ochre?bright:trim
     const handle=bay&&!snow&&!fine?c+.1667*w:c
     const y0=l+.417*winH
     at(handle,y0,.094,.036,.232,.082,col,62)
     for(const s of [-1,1])at(handle,y0+s*.086,.042,.032,.036,.123,trim,62)
     at(c,l+.064,.053,w+.023,.032,.124,col,62)
    }
   }
   const hh=(l+t)*.5
   for(const s of [-1,1])at(c+s*(w*.5-.018),hh,.048,.052,winH,.137,trim,23)
   if(fine||snow||stairs){
    at(c,t-.02,.052,w,.051,.148,trim,23)
    at(c,hh,.056,.064,winH,.153,trim,23)
    if(fine&&!stairs)at(c,l+.211,.092,w,.024,.042,bright,23)
   }
   if(!bay&&!stairs&&stood<.66){
    // A flush Juliet guard with two stainless brackets.
    const ht=fine?1.161:1.197
    at(c,y+ht,.184,w+.092,.059,.067,metal,23)
    at(c,(l+y+ht)*.5,.173,w+.039,ht-stood-.078,.034,0x9aafb3,41)
   }
  }
 }
}
