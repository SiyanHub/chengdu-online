/* Details at eye height. Door position is constrained by the sampled forecourt.
   No personal data or fabricated apartment numbers are printed here. */
import {sampleWall} from './level.mjs'
import {finishes} from './aptstyle.mjs'
import {enamel} from './dwellingDoor.mjs'
const black=0x293638,brass=0xba9661,lamp=0xffe3b8,chalk=0xd7d3c7
export function styleEntrance(a){
 const {h,e,x,w,at,code,base,height,hd,cap,trimW,transom,span,bay,depth,front,near,close,elder,r,onCol,pier}=a
 const t=transom-base
 const ochre=code===20,round=code===21,snow=code===22,fine=code===23
 const modern=ochre||round||snow||fine
 const rev=code===19
 const size=trimW,L=depth
 const top=hd+.051
 if(!modern&&!elder&&!rev)return
 const [edge,frame,metal,plinth,light]=finishes[code]||[0x79362d,0xd5c9ab,0x586463,0x79726a,chalk]
 if(modern){
  // Different structures: an ochre ashlar portico, a granite lintel with
  // two open sunbreakers, a white cantilever or a bronze blade canopy.
  const black=round?0x444943:fine?0x262927:snow?0x353f42:0x4f453e
  if(ochre||round){
   const c=round?0x868a87:0xbe9364
   at(x,top-.029,L+.124,size+.073,.261,.191,c,16)
   at(x,top+.099,L+.127,size+.131,.093,.237,frame,16)
   at(x,top-.145,L+.209,size+.082,.054,.087,black,23)
   if(ochre)at(x,top-.185,L+.156,size-.129,.041,.121,brass,23)
   for(let s of [-1,1]){
    if(!onCol)continue
    const xx=x+s*(w*.5-.066),z=L-.166
    const y0=Math.min(sampleWall(h,e,xx,z)-.064,base)
    const width=ochre?.418:.377
    at(xx,(y0+hd)*.5,z,width,hd-y0,.384,c,16)
    at(xx,base+.259,z,width+.077,.551,.448,plinth,16)
    at(xx,hd-.21,z,width+.079,.194,.471,frame,16)
    if(ochre){
     at(xx,hd-.31,z,width+.108,.082,.522,frame,16)
     at(xx,base+.517,z,width+.134,.081,.535,cap,16)
     if(near)for(let i=0;i<3;i++){
      at(xx+(i-1)*.088,base+height*.528,z+.208,.037,height-.867,.036,light,16)
     }
    }else{
     at(xx,base+height*.54,z+.207,.151,.697,.056,black,23)
     at(xx,base+height*.54,z+.237,.107,.558,.027,lamp,1)
     if(close)for(const dy of [-.191,0,.191])at(xx,base+height*.54+dy,z+.259,.145,.017,.021,black,23)
    }
    if(near)for(let i=0;i<4;i++)at(xx,base+.663+.38*i,z,width+.017,.019,.403,plinth,23)
   }
   if(round&&near)for(let i=0;i<2;i++){
    const z=L+.294+i*.151
    at(x,top+.047,z,size+.105,.113,.097,black,23)
    for(let s of [-1,1])at(x+s*w*.391,top-.024,z-.189,.092,.098,.461,c,16)
   }
  }else{
   const c=fine?0x34332d:frame
   at(x,top-.023,L*.518,size+.113,.229,L+.339,c,16)
   at(x,top+.074,L*.526,size+.129,.038,L+.357,fine?0xb09667:metal,23)
   at(x,top-.092,L+.217,size+.167,.097,.063,fine?0x836844:edge,23)
   if(near)at(x,hd-.123,L+.097,size-.182,.019,.038,lamp,1)
   for(const s of [-1,1]){
    const width=fine?.375:.453
    const xx=x+s*(w*.5-.061)
    const length=onCol?L-.094:Math.min(L-.055,.613)
    const z=length*.5
    const low=Math.min(base-.14,sampleWall(h,e,xx,z)-.081)
    at(xx,(low+hd)*.5,z,width,hd-low,length,fine?0x383630:0x495255,16)
    if(snow){
     at(xx,(low+hd)*.5,length*.84,width+.021,hd-low,length*.37,frame,16)
     if(near){
      at(xx,base+.699,length+.037,.152,1.332,.049,black,23)
      at(xx,base+.816,length+.071,.062,1.016,.026,lamp,1)
     }
    }
    if(fine){
     const cc=L-.076
     if(close){
      for(let b=0;b<7;b++)at(xx+(b-3)*.051,base+height*.499,cc,.022,height-.046,.093,b===1?brass:0x8e7959,23)
     }
     at(xx-s*.157,base+height*.524,cc+.038,.034,height-.341,.072,lamp,1)
    }
   }
  }
  if(near){
   for(let s of [-1,1]){
    const colour=fine||ochre?brass:0x959c97
    at(x+s*.11,base+1.061,.402,.051,Math.min(1.329,t*.642),.071,colour,23)
    at(x+s*span*.273,base+.712,.28,span*.447,.027,.035,colour,23)
   }
  }
 }else{
  const tints=rev?[0x1b5440,0x234e49,0x457568]:code===24?[0x314136,0x75503b,0x615046]:[0x203e41,0x444e60,0x405a4d]
  const tint=pier===undefined?tints[h.seed%3]:enamel(h)
  const panel=code===24?0x846754:rev?0x43614a:0x59767b
  at(x,base+.394,.306,span,.703,.057,tint,42)
  at(x,base+.112,.334,span,.158,.044,metal,23)
  for(let s of [-1,1])at(x+s*(w*.5-.087),base+height*.471,front+.023,.156,height*.957,.116,code===24?0x995940:tint,rev?42:23)
  if(rev){
   const len=Math.max(.31,L-.07)
   at(x,hd+.022,.52*L,size+.135,.061,len+.152,tint,38,0,-.245)
   at(x,hd-.11,L+.096,size+.128,.207,.063,tint,38)
   for(const s of [-1,1])at(x+s*size*.49,hd-.227,.539*L,.055,.062,len,metal,23,0,.189)
  }else{
   at(x,top-.026,L+.08,size+.051,.171,.127,panel,49)
   at(x,top-.137,L+.118,size+.082,.071,.119,metal,23)
   if(code===24||code===26){
    for(let s of [-1,1])at(x+s*w*.438,hd-.189,.34*L,.204,.258,L*.779,cap,49)
   }
  }
  if(!near)return
  if(t>1.37){
   const wd=Math.min(span*.837,1.433)
   const cy=base+(t+.719)*.5,hh=t-.799
   if(code===24||rev){
    at(x,cy,.295,wd,hh,.073,tint,44)
    for(const s of [-1,1])at(x+s*.244*wd,cy,.34,wd*.409,.044,.049,tint,23)
   }else for(let i=0;i<3;i++)at(x,base+.787+(i+.51)*hh/3,.318,span,.023,.049,metal,23)
   at(x,base+.771,.34,span+.028,.044,.041,tint,23)
   at(x,base+t-.053,.344,span+.019,.077,.044,tint,23)
   at(x,base+.444,.343,.042,.597,.052,metal,23)
  }
  if(!close)return
  // A bank of anonymous mailboxes on one side, in the solid part of the wall.
  const s=(x>e.len*.499?-1:1),x0=pier?.x??x+s*(w*.5+.504)
  if(pier||pier===undefined&&x0>.466&&x0<e.len-.466&&!e.vendors?.some(v=>Math.abs(x0-v.x)<.434+v.w*.5)){
   const width=pier?.width??.781,cols=width<.562?1:2,unit=pier?(width-.073)/cols:.352
   const bottom=base+(pier?.624:.453)
   at(x0,bottom+.332,pier?.153:.221,width-.039,.873,pier?.341:.411,0x565f5b,23)
   at(x0,bottom+(pier?.781:.771),pier?.184:.228,width,.039,pier?.411:.475,tint,23,0,-.046)
   for(let k=0;k<cols;k++)for(let i=0;i<5;i++){
    const cx=x0+(k-(cols-1)*.5)*unit,cy=bottom+i*.166
    at(cx,cy,pier?.333:.442,pier?unit-.011:.343,.158,pier?.042:.04,r(517+k,i)>.36?panel:0x7c8680,23)
    at(cx,cy+.033,pier?.355:.462,pier?unit*.681:.236,.024,.017,black,23)
    at(cx+(pier?unit*.321:.114),cy-.031,pier?.363:.47,.023,.024,.032,brass,23)
   }
  }
 }
}
