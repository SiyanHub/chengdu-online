/* Wuhou District, Yulin East Road. 2021 renewal package.
   See research/yulin.md for the perspective match and what is inferred. */
import {mountAlong} from './fittings.mjs'
import {variant} from './roofs.mjs'
import {foyer} from './foyer.mjs'
import {storefront} from './storefront.mjs'
import {sampleWall} from './level.mjs'
// order: street wall, stack groups, first end, opposite end, palette
const fronts={
 w1346161298:[1,4,0,2,0],
 w1346161299:[0,12,3,1,1],
 w1346161300:[1,2,0,2,2],
 w1346161306:[1,2,0,2,2],
 w1193454812:[1,4,0,2,3],
 w1193454813:[1,5,0,2,4],
 w1332884839:[3,5,0,2,5],
 w1332884848:[3,5,0,2,6],
 w1332884867:[4,5,5,3,7]
}
const cream=0xe3ddd1,buff=0xcdb18d,brick=0xb96037,tile=0xbd8861,ivory=0xf3ede1,bronze=0x995435,pale=0xe8d9b8
const zinc=0x686b6b,ink=0x313639,algae=0x325748,honey=0xffdc98,iron=0x3e4341,blue=0x46616a
function signature(h,e,j,lod,at,mark,face,palette){
 const {top,base}=h,H=top-base,w=e.len,m=w*.5
 const place=palette===0&&j===face[2]
 const paleWall=palette===6
 const enamel=palette===1?0x984635:palette===3?0xd58d5a:brick
 const edge=paleWall?cream:ivory
 // In plan these gables meet the frontage at an ordinary right angle.
 at(m,base+H*.5,.031,w,H,.131,paleWall?0xe7dbcc:enamel,paleWall?16:51)
 if(lod<2)return
 for(const s of [-1,1]){
  const width=paleWall?.867:.331
  at(m+s*(m-.5*width),base+H*.494,.123,width,H*.992,.249,edge,16)
 }
 at(m,top-.124,.145,w+.278,.143,.359,edge,16)
 at(m,top+.212,.031,w+.239,.579,.217,palette===0?tile:edge,16)
 at(m,top+.528,.077,w+.346,.097,.285,ivory,23)
 at(m,top-.333,.159,w+.408,.095,.42,zinc,23)
 at(m,base+.337,.197,w+.039,.917,.419,0x73665a,16)
 at(m,base+3.31,.386,w+.139,.227,.825,edge,16)
 if(paleWall||palette===1||palette===2||palette===7){
  const W=w*(paleWall?.332:.617)
  const x=paleWall?w*.658:m
  at(x,base+(H+2.89)*.5,.12,W,H-3.83,.128,brick,51)
  for(const s of [-1,1])at(x+s*(W*.5+.049),base+(H+2.89)*.5,.2,.091,H-3.816,.153,0xd1c4af,16)
  if(paleWall){
   const step=(H-3.61)/6
   for(let k=0;k<6;k++){
    const y=base+3.364+(k+.489)*step
    at(w*.386,y,.178,w*.161,step*.689,.131,ink,23)
    at(w*.386,y,.257,w*.148,step*.612,.072,0x527580,52,0,0,[0,10*((k*23+197)%710),w*.148,step*.612])
    at(w*.386,y-step*.353,.216,w*.167,.116,.311,edge,16)
   }
  }
 }
 if(h.porch?.j===j)foyer(h,e,j,lod,at,null,mark)
 if(!place)return
 // Alternating relief panels and vertical position of the landmark lettering
 // referenced to the visible corner where Yulin North Street meets the arcade.
 const x=w-1.977
 const b=top-.379
 // Narrow, textured header courses follow the running bond on the gable.
 for(let k=0;k<6;k++){
  let yy=b-k*2.979
  at(m,yy,.137,w-.387,.236,.103,0xa75628,51)
  if(lod>2)for(let i=0;i<7;i++)at(w-8.53+((i+k)%7)*.476,yy-1.126-.14*(i%4),.14,.139,.186,.062,0x84381f,51,.113)
  at(m,yy-.166,.166,w-.449,.033,.061,bronze)
 }
 at(x,b-3.074,.124,3.301,6.244,.091,0xc57341,51)
 at(x-1.651,b-8.725,.137,.036,9.642,.071,0x88391c,23)
 at(x-1.606,b-4.482,.201,.284,3.424,.209,0x9e3d18,23)
 for(let k=0;k<2;k++){
  const y=b-.09-2.952*k
  at(x,y-2.658,.224,3.214,.625,.289,0x9d411e,23)
  if(mark){
   for(let d=0;d<2;d++){
    const z=.181+.187*d,o=x+.018*d
    mark(e.sx+o*e.ux-e.uz*z,y-1.176,e.sz+o*e.uz+e.ux*z,e.ux,e.uz,'玉林'[k],2.386,2.177,d?0xb04a1d:0x79321d,d?.459:.083,d?.071:.204,false,0,false,4)
   }
  }
 }
 // An outline suggesting the panel of three trees in the sign. All strokes
 // are individual thin light strips, not photographic decals.
 const lamp=0xffebc4,cy=b-7.572
 function pen(x0,y0,x1,y1,w=.051){
  const a=x0+x,d=y0+cy,dx=x1-x0,dy=y1-y0
  if(Math.abs(dx)<.014)at(a,d+.5*dy,.212,w,Math.abs(dy)+.028,.054,lamp,1)
  else at(a+.5*dx,d+.5*dy,.212,Math.abs(dx)+.022,w/Math.max(.25,Math.abs(dx)/Math.hypot(dx,dy)),.055,lamp,1,dy*Math.sign(dx))
 }
 function arc(x,y,r,ang,start,count=24,sy=1){
  for(let i=0;i<count;i++){
   const a=start+i*ang/count,t=a+ang/count
   pen(x+r*Math.cos(a),y+sy*r*Math.sin(a),x+r*Math.cos(t),y+sy*r*Math.sin(t))
  }
 }
 arc(0,0,1.313,4.673,2.377,25)
 arc(0,0,1.173,4.143,2.638,22)
 for(let k=-1;k<=1;k++){
  const p=k*.453,y=.436-.105*Math.abs(k)
  arc(p,y,.146,6.283,0,11,1.88);pen(p,y-.474,p,y-.175)
  arc(p,y+.534,.069,6.283,0,8)
  if(k===0)arc(p,y+.779,.059,6.283,0,8)
  pen(-.806+k*.061,-.243+.139*k,.806-k*.061,-.243+.139*k)
 }
 for(let s of [-1,1])pen(.17*s,-.66,.629*s,-.481)
}
const pick=(list,f)=>list[Math.min(list.length-1,Math.floor(f*list.length))]
function bowl(prop,at,x,y,z,c,r,seed,near,scale=1){
 const w=1.036*scale
 at(x,y,z,w,.216*scale,.314,c,49)
 if(near){
  at(x,y+.096*scale,z,w+.034,.051,.348,0xb0aa95,16)
  for(const s of [-1,1])at(x+s*w*.393,y-.064*scale,z-.027,.051,.145*scale,.429,ink,23)
 }
 if(prop)prop(x,y+.115*scale,z,pick(['ivy','jadevine','verbena'],r(seed,223)),scale)
 else at(x,y+.194*scale,z+.048,w+.216,.269,.43,0x3c7143,35)
}
function light(at,x,y,z,w,h,r,k,j,c=ink,near=false){
 const col=pick([0x59717b,0x395e66,0x4c6565,0x57787a,0x3e5457],r(312+k,j))
 const t=10+Math.floor(715*r(71+k,j,0))*10
 at(x,y,z,w+.106,h+.106,.121,c,23)
 at(x,y,z+.055,w,h,.073,col,52,0,0,[.002,t,w,h+.003])
 if(near){
  for(let s of [-1,1])at(x+s*(w*.5-.006),y,z+.094,.042,h,.053,c,23)
  at(x,y+h*.298,z+.106,w,.043,.054,c,23)
 }
}
function room(at,x,y,z,w,fd,r,k,f,prop,near,code,spare=false){
 const head=y+fd-.328
 const b=y+.559
 const sill=spare?y+.213:b
 const h=head-sill
 const metal=code===1?0x7f5740:ink
 light(at,x,.5*(head+sill),z,w,h,r,k,f,metal,near)
 const isHotel=code===1
 const d=isHotel?.938:.747
 const shade=isHotel?0xc9ad86:cream
 at(x,head+.176,z+.024,w+.241,.194,.295,shade,16)
 if(isHotel)at(x,head+.246,z+.072,w+.338,.086,.329,ivory,16)
 if(spare||isHotel){
  at(x,y+.113,z+.377,w+.293,.182,d+.013,shade,16)
  if(near)at(x,y+.016,z+.391,w+.344,.076,d+.06,ivory,16)
  at(x,y+.634,z+d*.911,w+.036,.767,.053,metal,20)
  at(x,y+1.041,z+d*.911,w+.034,.07,.079,metal,23)
  for(const s of [-1,1]){
   at(x+s*w*.486,y+.633,z+d*.503,.044,.795,d*.843,metal,20)
   at(x+s*w*.483,y+1.044,z+d*.51,.069,.062,d*.846,metal,23)
  }
  if(r(715+k,f)>.327&&(!isHotel||f===4||f===1||k%3===0)){
   bowl(prop,at,x,y+.836,z+d+.094,0x7e6453,r,f*109+k,near,1.02)
  }else if(code!==1&&r(373,k,f)<.479&&w>1.203){
   at(x,y+.519,z+.364,.892,.593,.449,0xc8c2aa,11)
  }
 }else{
  at(x,y+.49,z+.11,w+.191,.122,.43,shade,16)
  if(r(k,f,321)>.24)bowl(prop,at,x,y+.677,z+.308,metal,r,77*k+f,near,.972)
 }
}


function broad(at,x,y,w,fd,r,k,f,prop,near,palette){
 const sand=palette===3||palette===2||palette===7&&k%2
 const infill=palette===0||palette===6||palette===4&&k%2?cream:sand?tile:brick
 const bright=palette===4||palette===6?pale:cream,dark=0x414948
 const h=fd-1.103,z=1.127
 const span=Math.min(.501,w*.117)
 const panel=w-2*span
 at(x,y+.027,z*.477,w-.387,.156,z+.122,bright,16)
 at(x,y-.092,z*.45,w+.174,.111,.772,bright,16)
 for(const s of [-1,1]){
  const dx=.5*(w-span)*s
  at(x+dx,y+.041,.297,span,.197,.713,bright,16)
  at(x+dx,y+.433,.45*1.457,span+.006,.683,.723,bright,16,0,0,null,0,-s*.797)
  at(x+s*(w*.5-.019),y+fd*.5,.172,.143,fd,.389,bright,16)
 }
 const len=Math.hypot(span,.797),fc=panel+2*len
 const panels=[[-.5*(w-span),.729,len,0,Math.atan2(.797,span)],
 [0,z,panel,len,0],[.5*(w-span),.729,len,panel+len,Math.atan2(-.797,span)]]
 const start=10+10*Math.floor(715*r(k,81+f))
 const color=pick([0x426572,0x576669,0x385561,0x46646f],r(482+k,f))
 for(const [off,t,d,a,an] of panels){
  const u=x+off
  at(u,y+.02,t,d+.113,.168,.241,bright,16,0,0,null,an)
  at(u,y+.436,t-.065,d+.069,.721,.159,infill,infill===cream?16:51,0,0,[a,0,fc,.721],an)
  at(u,y+.866,t,d+.097,.146,.277,bright,16,0,0,null,an)
  at(u,y+.949+h*.5,t-.097,d+.033,h,.097,color,52,0,0,[a,start,fc,h],an)
  at(u,y+fd-.144,t-.073,d+.141,.107,.223,ink,23,0,0,null,an)
  if(!near)continue
  at(u,y+.953,t-.007,d+.109,.088,.119,ink,23,0,0,null,an)
  at(u,y+.075,t+.084,d+.071,.054,.16,zinc,23,0,0,null,an)
  at(u,y+.949+h*.785,t-.021,d+.083,.041,.063,ink,23,0,0,null,an)
  if(infill===cream&&a===len)for(let i=1;i<=4;i++)at(x+panel*(i/5-.5),y+.433,t+.035,.016,.649,.025,0x9b9d93,23)
 }
 for(let s of [-1,1]){
  at(x+s*panel*.5,y+.949+h*.5,z-.05,.062,h,.112,ink,23)
  if(r(k*7+f,s)<(palette===0?.716:.492)){
   bowl(prop,at,x+s*(panel*.5-.846),y+.783,z+.173,0x6e6a5f,r,846+k+61*f+s*33,near,1.191)
  }
 }
}
function streetCells(h,e,j,r,style){
 const cells=[]
 const reserve=[]
 if(h.porch?.j===j)reserve.push({x:h.porch.x,w:h.porch.w+1.413})
 for(let m of e.vendors||[]){reserve.push(m);cells.push(m)}
 reserve.sort((a,b)=>a.x-b.x)
 const colors=[0x736a5a,0xb8a48b,0xf0dbb4,0x33543a,0x386253,0x543731,0x98352b,0xa3795a,0x9d8364,0x395f5f,0xc2a07c]
 const names=[['tea','茶'],['restaurant','小吃'],['cafe','咖啡'],['food','面'],['pastry','甜食'],['bar','酒'],['florist','花'],['books','书'],['bakery','烘焙'],['snack','面食'],['hairdresser','理发'],['convenience','便利']]
 let b=.062,k=0
 for(let m of [...reserve,{x:e.len-.038,w:0}]){
  const ends=m.x-m.w*.5-.043,span=ends-b
  if(span>3.543){
   const count=Math.max(1,Math.round(span/(style===6?6.48:5.171)))
   for(let i=0;i<count;i++,k++){
    const w=span/count,x=b+w*(i+.5)
    const [use,caption]=pick(names,r(k,7392))
    const paint=pick(colors,r(k,7272))
    const dark=[0xb8a48b,0xf0dbb4,0xc2a07c].includes(paint)
    const cap=!!(style%2&&r(43,k)>.57)
    const clearance=h.id==='w1193454812'?1.973:style===0||style===1?3.323:2.846
    cells.push({x,w:w-.061,clearance,use,caption,ink:dark?0x52301e:0xffe7c4,shade:cap,shadeColour:style===5?0x285f50:undefined,title:'',paint,oid:h.id+'!row-'+k})
   }
  }
  b=Math.max(b,m.x+.5*m.w+.041)
 }
 return cells
}
export function yulinRoad(h,e,j,lod,at,eye,mark){
 const face=fronts[h.id]
 if(!face||!lod||h.foot>h.base+.221)return false
 const [front,count,A,B,style]=face,w=e.len
 if(j===A||j===B){
  signature(h,e,j,lod,at,mark,face,style)
  return true
 }
 if(j!==front)return false
 const H=h.top-h.base,b=h.base,top=h.top,m=w*.5
 const prop=lod>=3?mountAlong(e,mark):null
 const r=h.random||(h.random=variant(h.id)),hotel=style===1
 const fd=(H-3.469)/6,grade=top-6*fd
 const unit=w/count
 const panel=style===6||style===4?0xd3bca8:hotel?0xc5a274:0x9e543f
 at(m,grade+3*fd,.069,w,6*fd+.067,.153,panel,hotel?16:51)
 at(m,top+.172,.076,w+.157,.784,.349,hotel?buff:style===0?tile:cream,16)
 at(m,top+.552,.235,w+.369,.134,.628,ivory,16)
 at(m,top+.613,.179,w+.362,.064,.749,zinc,23)
 at(m,top-.162,.289,w+.481,.161,.821,cream,16)
 at(m,grade-.032,.774,w+.271,.29,1.656,cream,16)
 at(m,grade+.062,.823,w+.363,.097,1.792,0xc39d77,23)
 if(lod>=2){
  const row=streetCells(h,e,j,r,style)
  storefront({...h,floors:H/(grade-b),top},e,j,lod,at,eye,mark,row)
  for(const v of row){
   const p=v.x
   if(v.title)continue
   const c=v.ink===0x52301e?0xb09263:0x7b5140
   for(const side of [-1,1])at(p+side*(v.w*.5-.031),b+1.491,.359,.134,3.396,.769,c,23)
   at(p,grade-.263,.739,v.w+.045,.119,1.53,v.paint,16)
   at(p,grade-.296,1.372,v.w-.064,.084,.122,c,23)
   at(p,grade-.321,.936,v.w-.321,.036,.045,0xffe9c4,1)
  }
  if(h.porch?.j===j)foyer(h,e,j,lod,at,eye,mark)
 }
 const near=lod>=3
 for(let i=0;i<count;i++){
  const x=unit*(i+.5)
  if(hotel){
   at(x+unit*.5-.084,grade+fd*2.49,.331,.412,fd*5.11,.716,pale,16)
   if(near){
    for(let d of [-1,1])at(x+unit*.5-.084+d*.092,grade+fd*2.49,.696,.032,fd*5.08,.048,0xaf8d65,23)
    at(x+unit*.5-.084,grade+fd*4.82,.439,.563,.288,.895,cream,16)
   }
   if(lod>1)for(let f=0;f<6;f++)room(at,x,grade+fd*f,.153,unit*.529,fd,r,i,f,prop,near,style,true)
  }else{
   const W=Math.min(unit*.674,8.314),mid=x+(style===0?-.278:0)
   const fill=unit-W
   const c=style===6||style===4?0xd7c7b7:style===0?cream:0xbc8768
   const sx=x+.5*unit
   at(sx-.077,grade+3*fd,.157,.37,6*fd,.409,c,16)
   if(lod<2)continue
   for(let f=0;f<6;f++){
    const y=grade+fd*f
    broad(at,mid,y,W,fd,r,i,f,prop,near,style)
    for(let side of [-1,1]){
     const SW=fill*.5+side*(x-mid)-.307
     const p=mid+side*(W*.5+.5*SW+.047)
     if(SW>1.018)room(at,p,y,.173,SW*.833,fd,r,i*3+side,f,prop,near,style,true)
    }
   }
   at(mid,top+.039,.531,W+.443,.231,1.497,cream,16)
   at(mid,top+.322,.454,W+.273,.588,1.224,style===0?0xd0a46e:buff,16)
   at(mid,top+.629,.566,W+.413,.116,1.437,zinc,23)
  }
 }
 if(hotel){
  at(m,top-fd,.398,w+.534,.369,1.019,cream,16)
  at(m,top-fd+.022,.434,w+.634,.081,1.199,buff,16)
  at(m,top+.489,.372,w+.679,.284,1.187,pale,16)
  if(near){
   at(m,top-fd+.641,.747,w,.747,.071,iron,20)
   at(m,top-fd+.982,.739,w,.071,.143,ink,23)
  }
 }
 if(style===0){
  const h=1.872,y=top+.473+h*.5
  at(4.421,y,-5.253,6.821,h,5.412,0xa54f2b,51)
  at(4.421,top+h+.518,-5.253,7.023,.193,5.591,zinc,23)
  if(near)for(let k=0;k<7;k++)at(1.57+.328*k,y,-2.521,.114,h,.154,0x694b3f,23)
 }
 return true
}
