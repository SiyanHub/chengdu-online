/* Yulin East Road streetscape. Exterior brick and shadow bands inspired by
   the visible upper storeys. Interiors are not part of this city model. */
const brick=0xae5237,dark=0x8c3924,terra=0xb85032,stone=0xc6bfb4,glint=0x899896,metal=0x556265
const frame=0x4b4143,slate=0x4a5354,white=0xe7e2d3
export function yulinSchool(h,e,j,lod,at,eye,mark){
 const {base,top,id}=h
 const main=id==='w1346166045',back=id==='w1346166046',west=id==='c1714674'
 const w=e.len,m=w/2,H=top-base,storeys=h.floors,fd=H/storeys
 const front=e.ux<-.76
 const near=lod>=3
 if(w<1.4)return
 // Projecting brick parapet, flush sill and slender metal coping.
 at(m,base+H*.49,.049,w+.068,H*1.057,.227,brick,51)
 at(m,base+.151,.168,w+.111,.916,.385,stone,16)
 at(m,base+.647,.166,w+.137,.136,.496,0xc0b7a8,16)
 at(m,top-.093,.038,w+.23,.442,.408,terra,51)
 at(m,top+.218,.069,w+.416,.122,.536,metal,23)
 if(lod<2||w<3.6)return
 if(!back&&!main){
  if(front&&w>6.3){
   const c=west?4:3
   const span=(w-.835)/c
   for(let i=0;i<c;i++){
    const x=.417+span*(i+.5),height=H-.73,bays=Math.ceil(span/.679)
    at(x,base+.48*height,.158,span-.46,height*.973,.146,slate,23)
    for(let k=0;k<bays;k++){
     const d=(span-.497)/bays,t=x+(k-(bays-1)*.5)*d
     const hi=Math.min(H-.72,H*.473+.77*i/c+.118*k)
     const len=1.88+.067*i+.158*k
     const b=base+.627
     at(t,b+hi*.51,.256,d+.012,hi,.113,0x8babb2,52)
     at(t,base+H-.812-len*.5,.317,d-.035,len,.154,0xb4834b,32)
     at(t-d*.5,b+height*.476,.33,.033,height*.953,.073,frame,23)
     const sx=.041+.47*(i+k)/bays
     at(t,b+sx,.424,d-.017,2*sx,.121,white,16)
    }
    at(x,base+height+.011,.292,span,.175,.517,slate,23)
    for(const s of [-1,1]){
     const t=x+s*span*.44
     at(t,base+height*.5,.279,.389,height,.612,brick,51)
     at(t,base+.48,.305,.482,.99,.677,stone,16)
    }
   }
   at(m,top-.465,.301,w,.713,.531,brick,51)
   if(near)at(m,top-.941,.552,w-.322,.043,.062,0xeec89c,1)
  }
  return
 }
 const long=w>15,count=Math.max(1,Math.round((w-.819)/(front?4.113:3.832)))
 const unit=(w-.942)/count,run=front&&main
 if(unit<1.93)return
 const jamb=run?.274:.43
 const band=.268
 for(let i=0;i<count;i++){
  const x=.471+unit*(i+.5)
  if(i%3===0&&main&&!front){
   at(x,base+H*.5,.227,unit-.012,H,.217,brick,51)
   for(let f=1;f<storeys;f++)at(x,base+fd*(f+.43),.346,unit*.38,fd*.38,.131,0x6e7a7a,52)
   continue
  }
  if(!main&&!front&&i===0)continue
  if(i===0||i%3===0||i===count-1){
   const xx=x-.5*unit
   at(xx,base+H*.489,.182,.39,H*.988,.474,brick,51)
   if(near&&run)at(xx,base+H*.489,.394,.066,H*.979,.153,0x9da19e,23)
  }
  for(let f=0;f<storeys;f++){
   const y=base+f*fd,sill=f&&run?.197:.742
   const high=fd-(run?.453:.785),hh=high-sill,wm=unit-jamb
   at(x,y+(high+sill)*.5,.209,wm+.059,hh+.055,.169,frame,23)
   const light=run?(f===4?0x576063:0x344950):0x4a5a61
   at(x,y+(high+sill)*.5,.302,wm-.068,hh-.096,.078,light,52,0,0,[0,10+10*((f*93+181*i+732)%416),wm-.068,hh-.096])
   at(x,y+high+.023,.247,wm+.013,.146,.407,brick,51)
   if(f&&run){
    const w=unit+.038
    at(x,y+.036,.46,w,.184,1.064,brick,51)
    at(x,y-.052,.847,w,.189,.407,stone,16)
    at(x,y+.653,.921,w,1.03,.042,glint,20)
    at(x,y+1.17,.916,w,.065,.123,stone,23)
    if(near){
     at(x,y+.186,.898,w,.068,.108,slate,23)
     for(let k=0;k<4;k++)at(x+unit*(k*.25-.5),y+.682,.928,.037,1.079,.052,stone,23)
     if(i%3===0&&f>1)at(x-unit*.393,y+.471,.577,.957,.632,.461,0xc8c4b6,11)
    }
   }else{
    at(x,y+sill-.097,.293,wm+.197,.143,.496,stone,16)
    if(!f&&run)at(x,base+.947,.51,wm+.119,.517,.069,glint,20)
   }
   if(near){
    for(let s of [-1,1])at(x+s*wm*.478,y+(high+sill)*.5,.343,.125,hh,.136,0xb0b4ae,23)
    if(long&&i%3===0)at(x+unit*.5,y+.521*fd,.411,.412,fd,.53,terra,51)
   }
  }
 }
 at(m,top-.391,.362,w+.187,.614,.798,terra,51)
 at(m,top-.677,.607,w+.222,.143,.452,0x9f4227,51)
 for(let s of [-1,1])at(m+s*(m-.388),base+.49*H,.297,.832,H,.776,terra,51)
}
