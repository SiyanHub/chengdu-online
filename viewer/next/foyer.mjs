/* Exterior vestibules are an interpretation. Public entrance observations
   are resolved by storefront.mjs first and suppress this layout. The camera
   is a model viewpoint placed on the street, not a pedestrian itinerary. */
import {coat,earlier,finishes} from './aptstyle.mjs'
import {styleEntrance} from './vestibules.mjs'
import {threshold,sampleWall,steps} from './level.mjs'
import {mountAlong} from './fittings.mjs'
import {variant} from './roofs.mjs'
import {portal,slimLobby} from './dwellingDoor.mjs'
export function linkPorch(h,data,i=0){
 if(!h||!data)return
 h.porch=null
 if(h.mode<1||h.mode>3||h.foot>h.base+.17)return
 const j=data[i*4]-1
 if(j<0)return
 const e=h.edge[j]
 const x=data[i*4+1]*.01
 const clear=data[i*4+2]*.01,sight=data[i*4+3]*.01
 if(!e||x<1.21||x>e.len-1.21)return false
 const u=e.ux,v=e.uz
 const w=Math.min((Math.min(x,e.len-x)-.375)*2,h.mode===3?3.66:h.mode===2?2.412:1.784)
 if(w<1.32||clear<.399)return false
 h.porch={e,j,x,w,clear,sight,cx:e.sx+u*x,cz:e.sz+v*x,ux:u,uz:v}
 return true
}
export function outside(h,aspect=1.42,adjust=0,tilt=0){
 const p=h?.porch
 if(!p||p.sight<3.6)return
 const {e,x,w,clear,sight,ux:u,uz:v}=p
 const depth=Math.min(h.mode===3?2.16:h.mode===2?1.652:1.05,clear-.04)
 const distance=Math.max(2.93,Math.min(sight-1.05,(h.mode===1?h.form>=7?9.77:7.392:h.mode===2?9.079:10.982)*Math.max(.82,Math.min(1.35,1.1/aspect))+adjust))
 const X=p.cx-v*distance,N=-p.cz-u*distance
 const yaw=(360+Math.atan2(v,u)*180/Math.PI)%360
 const head=Math.min(2.66,(h.top-h.base)/Math.max(1,h.floors)-.113)
 const rise=Math.max(-1.3,Math.min(2.05,sampleWall(h,e,x,0)-sampleWall(h,e,x,distance)))
 const angle=Math.atan2(1.13+rise+(h.mode===3?.594:0),distance-.436*depth)*180/Math.PI
 return [X,N,yaw,Math.max(-8,Math.min(26,angle+tilt)),undefined,(aspect<.8?77:64)]
}
const nickel=0xa5aaa6,iron=0x364442,ash=0x746e66,stone=0xaaa394,brick=0x914a37
const chalk=0xe0dbca,teak=0x633f28,brass=0xc6a47a,blue=0x115d9d,bronze=0x594334
const sky=0x9bc3c8,honey=0xffdfac,clay=0x916347
export function nameplate(h,e,at,mark,x,y,d,w=.712,H=.36,modern=false){
 const label=h.label
 if(!label||!mark||!w||H<.136)return
 const ink=modern?0xffe4b4:0xf4f6ed
 const chroma=modern?0x363f44:blue
 const bh=Math.min(H,w/(.56+.674*label.length))
 const trim=modern?brass:0xd8e3e4
 at(x,y,d,w+.04,bh+.039,.052,trim,23)
 at(x,y,d+.029,w,bh,.018,chroma)
 for(const side of [-1,1])at(x+side*(.5*w-.031),y,d+.041,.017,.017,.014,nickel)
 mark(e.sx+x*e.ux-e.uz*(d+.041),y,e.sz+x*e.uz+e.ux*(d+.041),e.ux,e.uz,label,w-.115,bh*.728,ink,modern?.326:.13,.009,false,.074,false,1.58)
}
export function foyer(h,e,j,lod,at,eye,mark,d,pier){
 const p=h.porch
 if(!p||p.j!==j||lod<2)return
 const {x,w,clear,cx,cz,ux:u,uz:v}=p
 const r=h.random||(h.random=variant(h.id))
 const tower=h.mode===3,tiny=h.mode===1,multi=h.mode===2
 const town=h.form===7||h.form===8
 const code=coat(h),recent=code>=20&&code<=23
 const elder=!tower&&!town&&!recent&&(earlier(code)||code===19||h.epoch===1||h.epoch===0&&h.height<18&&r(103)<.43)
 const dist=eye?Math.hypot(cx-eye.x,cz-eye.z,h.base+1.85-eye.y):0
 const near=lod>2&&dist<109,close=lod>3&&dist<52
 const fd=(h.top-h.base)/Math.max(1,h.floors)
 const door=threshold(h,e,x,w+.236,.25)
 const depth=Math.min(clear-.041,tiny?town?1.568:1.042:tower?2.149:elder?1.34:1.726)
 const pavement=sampleWall(h,e,x,depth+.07)
 const base=Math.min(pavement+.456,Math.max(pavement+.074,door.y+.076))
 const canopy=Math.min(tower?3.174:elder?2.67:2.831,h.base+fd-.201-base)
 // A basement on a slope may require its own design. Do not force an entrance
 // through a floor line, or put a half-height door on an unwalkable verge.
 if(base<h.base-1.153||Math.abs(door.grade)>.748||Math.abs(base-door.y)>.523)return
 if(canopy<1.81)return slimLobby(h,e,at,mark,lod,door,pavement,fd,nameplate,d)
 const height=Math.max(1.817,canopy)
 const hd=base+height
 const modern=tower||town||recent||h.epoch>1&&!elder
 const wood=tiny&&!town,quartz=modern&&h.seed%2===0
 const cap=recent?finishes[code][1]:elder?0xcdc0ac:wood?0x6f6a5c:modern?quartz?0xb9ac96:0x706558:0x9e8c72
 const casing=recent?finishes[code][2]:wood?teak:elder?0x555c59:modern?0x3f423f:0x545950
 const joins=code===23||code===20?brass:code===21||code===22?nickel:wood?brass:modern?0xb9af96:nickel
 const jamb=Math.min(.25,w*.137)
 const bay=w-jamb*1.78
 const span=Math.min(tiny?1.34:1.848,bay-.105)
 const front=wood?.22:modern?.38:.339
 const onCol=code!==22&&clear>1.331&&(modern||!tiny&&!elder&&r(382)>.412)
 const trimW=w+Math.min(.655,(e.len-w)*.74)
 // A rectangular apron covers the old procedural base, including its sill.
 const down=Math.min(h.base,pavement,door.left,door.right,base)-.286
 at(x,(hd+down)*.5,.064,w+.318,hd-down+.052,.154,modern?0x514c43:elder?0x786859:cap,16)
 at(x,base+height*.478,.114,bay,height*.959,.23,wood?0x563825:elder?0x354c47:0x395054,wood?40:36)
 // Main glass recess with perimeter frame, transom and paired leaves.
 const transom=base+Math.min(height*.849,2.167)
 at(x,transom,.254,bay+.037,.076,.109,casing,23)
 at(x,base+height-.095,.188,w,.21,.422,cap,16)
 at(x,(base+transom)*.5,.264,.062,transom-base,.122,casing,23)
 if(near){
  const leafH=(transom-base)
  at(x,base+.128,.259,span,.251,.093,casing,wood?40:23)
  if(bay-span>.22)for(const side of [-1,1]){
   at(x+side*span*.5,base+leafH*.499,.258,.069,leafH,.145,casing,23)
   if(!wood){
    at(x+side*(span+bay)*.25,base+.95,.237,(bay-span)*.5,.041,.033,joins,23)
    at(x+side*(span+bay)*.25,base+.304,.235,(bay-span)*.5,.532,.032,casing,16)
   }
  }
  if(!wood){
   at(x,base+1.02,.237,span,.067,.021,elder?0xb0aa94:0xc7c3ae,23)
   if(elder){
    // Metal grille above the solid kick panels of an older lobby.
    at(x,base+.394,.27,span,.702,.091,0x446261,42)
    at(x,base+.753,.261,span,.048,.088,iron,23)
    if(close)for(let k=-5;k<=5;k++){
     if(!k)continue
     at(x+k*span/11,base+.378+leafH*.49,.274,.026,leafH-.8,.032,0x3e524f,23)
    }
   }
  }else if(close){
   for(const s of [-1,1])for(const f of [.285,.714]){
    const o=x+s*span*.245,m=base+leafH*f
    at(o,m,.262,span*.372,leafH*.345,.116,0x55341d,40)
    at(o,m,.319,span*.307,leafH*.287,.055,0x83573a,40)
   }
  }
  for(const side of [-1,1]){
   const t=x+side*(wood?.069:.107),H=modern?.702:elder?.396:.491
   at(t,base+1.104,.394,.047,H,.051,joins,23)
   if(close)for(const q of [-1,1])at(t,base+1.104+q*H*.408,.35,.047,.049,.114,joins,23)
  }
 }
 for(const side of [-1,1]){
  const px=x+side*(w-jamb*.568)*.5
  at(px,(base+hd)*.5,front*.476,jamb+.107,height+.044,front+.046,cap,16)
  if(near){
   at(px,base+.196,front*.54,jamb+.141,.417,front+.101,casing,16)
   at(px-side*jamb*.411,base+height*.541,front+.032,.033,height*.91,.051,casing,23)
  }
  if(onCol){
   const cy=depth-.177
   const z=sampleWall(h,e,px,cy)
   const low=Math.min(z-.14,base-.161)
   at(px,(low+hd)*.5,cy,.229,hd-low,.23,cap,16)
   at(px,base+.103,cy,.27,.274,.261,casing,16)
   if(near)at(px,hd-.156,cy,.281,.277,.299,cap,16)
   if(close&&modern)at(px+side*.043,base+height*.503,cy+.125,.022,height-.47,.036,joins,23)
  }
 }
 // Roof plates and drip edge, a lit soffit on a separate underside.
 const top=hd+.063
 at(x,top,depth*.5,trimW,.163,depth+.203,wood?0x595a4e:cap,16)
 at(x,top+.079,depth*.5,trimW+.046,.067,depth+.228,wood?0x485052:chalk)
 at(x,top-.043,depth+.113,trimW+.019,.077,.064,modern?joins:elder?0x8a7962:0x746b5e,23)
 if(near){
  at(x,hd-.053,.48*depth,trimW-.116,.064,depth*.886,modern?0x695445:0xa5957d,modern?32:23)
  if(modern&&close&&depth>.979){
   for(let k=.218;k<depth-.132;k+=.156)at(x,hd-.089,k,trimW-.256,.033,.061,0x49352b,32)
  }
  for(const s of [-1,1]){
   at(x+s*bay*.321,hd-.118,.703*depth,.204,.054,.119,honey,1)
   if(close&&!onCol&&depth>.742){
    const h1=Math.min(.583,depth*.426),ext=depth*.722
    at(x+s*w*.432,hd-.149-h1/2,.44*depth,.063,.057,ext,casing,23,0,h1)
   }
  }
 }else at(x,hd-.064,.771*depth,Math.min(1.07,w*.6),.079,.201,honey,1)
 if(!tiny)styleEntrance({h,e,x,w,at,code,base,height,hd,cap,trimW,transom,span,bay,depth,front,near,close,elder,r,onCol,pier})
 if(close&&d)portal({d,h,at,x,w,front,hd,depth,base,transom,span,height,elder,trimW})
 if(mark?.lamp&&near)mark.lamp(cx-v*depth*.679,hd-.187,cz+u*depth*.679,w+.369,u,v,modern?1:0,modern?.338:.211)
 const len=Math.min(clear-.02,depth+.245)
 const t=steps(h,e,at,x,base+.016,w+.241,.027,len,modern?0x928d81:0xaaa391,near)
 if(near&&t?.count>1){
  for(const s of [-1,1]){
   const h1=Math.min(.17,base-pavement),raise=.709
   const py=base+raise,px=x+s*(w*.5+.086),ld=Math.max(.19,len-.677)
   if(close&&depth>1.394&&!onCol&&h1>.097){
    for(const [pos,dh]of [[.437,0],[len-.183,h1]]){
     at(px,py-raise*.5-dh,pos,.058,raise+.032,.059,nickel,23)
    }
    at(px,py-h1*.5,(len+.254)*.5,.076,.057,ld+.135,nickel,23,0,-h1)
   }
  }
 }
 if(!near&&!h.label)return
 const lint=hd-.247
 if(h.label){
  const width=Math.min(.874,bay*.8,.305+.142*h.label.length)
  nameplate(h,e,at,mark,x,lint,Math.min(.563,depth+.031),width,.319,modern)
  if(depth>.646){
   at(x,hd-.181,.446,width+.082,.364,.194,modern?casing:cap,16)
  }
 }
 if(!near)return
 if(close){
  // Intercom, path light and small access strip. No apartment or household IDs.
  const ox=x+(w*.47)
  at(ox,base+1.317,front+.036,.146,.268,.113,0x373b38,23)
  at(ox,base+1.372,front+.09,.098,.071,.02,0x788d87,14)
  for(let i=0;i<3;i++)at(ox,base+1.322-.037*i,front+.09,.09,.013,.022,nickel,23)
  if(modern||!tiny)at(ox,base+1.413,front+.101,.032,.01,.017,0x93c5a6,5)
  if(!tiny&&height>2.126){
   for(const side of [-1,1]){
    const pos=x+side*(w*.468)
    at(pos,base+height*.754,front+.058,.104,.247,.093,modern?bronze:iron,23)
    at(pos,base+height*.754,front+.115,.071,.158,.062,honey,1)
   }
  }
 }
 if(clear>1.42&&close&&r(762)>(modern?.12:.273)){
  const furnish=mountAlong(e,mark),side=r(873)>.5?1:-1
  const edge=Math.min(x,e.len-x)
  const m=w*.5+(elder?.978:recent?.723:.521)
  if(furnish&&edge>m+.39){
   for(const s of [side,-side]){
    if(s!==side&&!town&&r(551)<.54)continue
    const xx=x+s*(m+.023*r(128,s))
    const depth2=.426+Math.min(clear-.928,1.017)*(.275+.683*r(245,s))
    const y=sampleWall(h,e,xx,depth2)
    if(Math.abs(y-base)<.536&&!e.vendors?.some(o=>Math.abs(o.x-xx)<o.w*.5+.361)){
     const items=recent?(code===22||code===21?['orchid','cycad']:['cycad','vase']):modern?['cycad','jade','jade','orchid']:['jade','terracotta','cycad','orchid','vase']
     const k=Math.min(items.length-1,Math.floor(r(173,town?0:s)*items.length))
     const size=town?1.083:recent?1.37+.392*r(918,s):.799+.392*r(621,s)
     furnish(xx,y+.003,depth2,items[k],size,r(s)*6.24)
    }
   }
  }
 }
}
