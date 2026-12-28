// Independent streets, approaches and skyline for the station set.
import * as T from 'three'
import {Batch,rng,sign,windowGold,windowPearl,amber} from './kit.mjs'
import {place,point,local,box,yardHeight} from './stationRails.mjs'
import {angle} from '../viewer/next/eastRideTrack.mjs'
const {hypot,abs,cos,sin,max,min,ceil,floor,PI}=Math
const {clamp,smoothstep,lerp}=T.MathUtils
// The inner curb follows the entrance apron. Keep the outer curb and
// streetlights clear of the canopy edge (119 m) and its columns (121 m).
const west=-476,east=354,over=110.9
const links=[
 ['迎宾西路',west,-378,0,1,785],
 ['东站东街',east,-424,0,1,844],
 ['北出发层',west,over,1,0,east-west],
 ['南出发层',west,-over,1,0,east-west]
].map(([name,x,y,a,b,d])=>({
 name,x,y,a,b,d,at:(s,r)=>[x+s*a+r*b,y+s*b-r*a],
 yaw:angle-Math.atan2(b,a)
}))
function near(x,n,yaw=0,r=24,street){
 const [a,b]=local(x,-n)
 let road
 for(const e of links){
  if(street&&e.name!==street)continue
  const t=clamp((a-e.x)*e.a+(b-e.y)*e.b,0,e.d),[u,v]=e.at(t,0)
  const d=hypot(a-u,b-v)
  if(d>=r)continue
  const axis=e.yaw+PI*.5,p=place(u,v,0)
  road={x:p.x,n:-p.z,axis:axis+(cos(yaw-axis)<0?PI:0),width:14.4,deck:streetY(u,v,e.a===1),
   name:e.name,item:{name:e.name,rank:6},distance:d}
  r=d
 }
 return road
}
export const roads={edges:links.map(e=>{
 const a=place(e.x,e.y,0),b=place(...e.at(e.d,0),0)
 return {name:e.name,x:a.x,z:a.z,d:e.d,a:(b.x-a.x)/e.d,b:(b.z-a.z)/e.d}
}),ready:Promise.resolve(),records:[],locate:()=>Promise.resolve(),
 closest:near,near:(x,n)=>near(x,n,0,15)}

export function grade(x,y){
 const s=abs(y)
 const north=smoothstep(y,-90,135)
 const centre=yardHeight(x,y)
 if(x<-133){
  const border=lerp(7.73,4.36,north)
  const street=lerp(7.97,border,smoothstep(s,56,194))
  const court=lerp(street,5.39,(1-smoothstep(s,95,131))*smoothstep(x,-461,-434))
  return lerp(centre,court,smoothstep(-x,134,197))
 }
 const outside=lerp(14.25,10.46,north)
 const plaza=lerp(16.5,outside,smoothstep(s,46,163))
 const eastY=lerp(plaza,9.23,(1-smoothstep(s,100,125))*(1-smoothstep(x,312,331)))
 return lerp(centre,eastY,smoothstep(x,165,207))
}
function streetY(x,y,cross){
 if(!cross)return grade(x,y)+.096
 const approach=lerp(10.96,12.72,smoothstep(x,21,176))+.31*sin(.024*x)
 const s=Math.sign(y)*over
 const ground=grade(x,s)+.1
 return lerp(ground,approach,smoothstep(min(x-west,east-x),11,167))
}

function ground({land,decor,blocks}){
 const plaza=new Batch('站前街道 · 步行地坪'),field=new Batch('站前街道 · 外缘绿化')
 for(let x=-696;x<660;x+=12)for(let s=-648;s<648;s+=12){
  const near=x>west-32&&x<east+32&&abs(s)<380
  const turf=!near||abs(x-11)<164&&abs(s)>105
  // Keep all trackbed ground in the first land mesh. Only this mesh is
  // subject to the walking exclusion, leaving the elevated hall accessible.
  const yard=x>=-156&&x<=180&&abs(s)<522
  const batch=turf&&!yard?field:plaza,color=yard?0x827d71:turf?0x8a9d71:0xcdcbc0
  const v=(x,y)=>point(x,y,grade(x,y)-.074)
  batch.quad(v(x,s),v(x+12,s),v(x+12,s+12),v(x,s+12),color,0,undefined,3.46,3.46)
 }
 plaza.mesh(land,'walk',false)
 field.mesh(land,'field',false)
 // Continue the ground under the backdrop so the raised plaza does not
 // end at a hard line of sky when seen from the roof or through a window.
 const horizon=new Batch('环城 · 天际线'),windows=new Batch('远景 · 楼层')
 windows.quad(point(-1380,-1380,-.8),point(1380,-1380,-.8),point(1380,1380,-.8),point(-1380,1380,-.8),0x758177)
 const random=rng(77)
 for(let x=-960;x<=1000;x+=71)for(let s=-930;s<=970;s+=76){
  if(x>-602&&x<492&&abs(s)<519||hypot(x,s)>1010||random()<.23)continue
  const w=30+random()*29,d=32+random()*30,h=34+random()*75
  const tint=random()<.6?0x9aa4a4:0xada99f
  box(horizon,x,s,h*.5-2,w,d,h+4,tint)
  box(horizon,x,s,h+1.4,w*.56,d*.54,3,0x929b9d)
  for(let y=19;y<h-1;y+=4.5)for(let i=0;i<4;i++){
   const a=cos(i*PI/2),b=sin(i*PI/2)
   const length=(i%2?d:w)*.46,z=(i%2?w:d)*.5+.29
   const f=(u,h)=>point(x+a*u+b*z,s-b*u+a*z,h)
   windows.quad(f(-length,y),f(length,y),f(length,y+1.82),f(-length,y+1.82),0x56656c,
    0,random()<.13?windowPearl:undefined)
  }
 }
 horizon.mesh(blocks,'plain',false)
 windows.mesh(decor,'city',false)
}

// Join a local elevated drop-off road to each existing entrance apron.
function aprons(station,facilities){
 const mesh=station.children.find(m=>m.name.includes('四向进站口'))
 const p=mesh.geometry.attributes.position,o=mesh.position
 for(const side of [-1,1]){
  const levels=new Map()
  for(let i=0;i<p.count;i++){
   const [x,y]=local(o.x+p.getX(i),o.z+p.getZ(i)),h=o.y+p.getY(i)
   if(y*side<98||y*side>105||x< -151||x>165||h>14.5||h<8.38)continue
   const u=Math.round(x)
   if(abs(x-u)>.025)continue
   if(h>(levels.get(u)?.h||0))levels.set(u,{x,y,h})
  }
  const sorted=[...levels.values()].sort((a,b)=>a.x-b.x)
  const rim=v=>point(v.x,v.y,v.h-.013),out=v=>point(v.x,side*(over-7.14),streetY(v.x,side*over,true)+.012)
  for(let i=1;i<sorted.length;i++){
   const a=sorted[i-1],b=sorted[i]
   facilities.quad(rim(a),out(a),out(b),rim(b),0xc9c6bc,1)
  }
 }
}
function streets({strips,decor,plants,pools,groups}){
 const road=new Batch('出发层 · 环行车道'),marks=new Batch('Markings')
 const built=new Batch('出发层 · 桥墩、平台与护栏')
 const attributes=[],props=[],random=rng(1001)
 function prop(x,y,h,heading,kind,u=.5,w=1,level=6){
  const [a,b,c]=point(x,y,h)
  props.push(a,b,c,heading,kind,u,w,level)
 }
 for(const e of links){
  const cross=e.a===1,half=7.2,span=e.d+(cross?0:14)
  const rows=ceil(span/4),base=road.p.length/3
  const open=s=>cross?s>14&&e.d-s>14:abs(abs(e.y+s)-over)>13
  function pos(s,r=0){
   const [x,y]=e.at(s,r)
   return [x,y,streetY(x,y,cross)]
  }
  for(let j=0;j<=rows;j++){
   const s=j*span/rows-(cross?0:7)
   for(const r of [-half,0,half]){
    const [x,y,h]=pos(s,r)
    road.vertex(...point(x,y,h),s+100,r,0x999fa2,0)
    attributes.push(6,cross?36:4,58,125)
   }
   if(!j)continue
   const k=base+(j-1)*3
   road.i.push(k,k+1,k+3,k+1,k+4,k+3,k+1,k+2,k+4,k+2,k+5,k+4)
  }
  function paint(s,r,width,len,color,raise=.018,batch=marks,h=.009,light){
   const [x,y,z]=pos(s,r),slope=Math.atan2(pos(s+len*.5,r)[2]-pos(s-len*.5,r)[2],len)
   const [a,b,c]=point(x,y,z+raise)
   // Rotate a longitudinally sloping box into the local road axis.
   batch.box(a,b,c,width,h,len,color,0,light,e.yaw+PI*.5,slope)
  }
  function stripe(s,r,width,len,col,raise=.02){
   const corners=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>{
    const [x,y,h]=pos(s+u*len*.5,r+v*width*.5)
    return point(x,y,h+raise)
   })
   marks.quad(...corners,col)
  }
  for(let s=1.8;s<e.d-1;s+=3.6){
   if(!open(s))continue
   for(const side of [-1,1]){
    stripe(s,.103*side,.083,3.61,0xecc062)
    stripe(s,6.97*side,.11,3.61,0xdddcd4)
    stripe(s,3.51*side,.122,1.97,0xfaf7ef)
    if(cross){
     const inside=side===Math.sign(e.y)
     if(inside&&abs(s+west)<166)continue
     paint(s,7.04*side,.18,3.68,0x91918b,.39,built,.71)
     paint(s,7.04*side,.108,3.67,0x505e62,.92,built,.11)
     paint(s,7.04*side,.1,.14,0x5d676d,.78,built,.4)
    }
   }
   if(cross){
    paint(s,0,14.35,3.74,0x98958e,-.374,built,.66)
    for(const side of [-1,1]){
     paint(s,7.13*side,.18,3.73,0x6c7878,-.29,built,.43)
     paint(s,7.23*side,.032,3.73,0xffe4b4,-.14,built,.041,amber)
    }
   }
  }
  if(cross){
   for(const x of [-391,-349,-306,-269,-235,-201,-157,-99,-57,-13,28,72,112,159,188,227,265,303]){
    const upper=streetY(x,e.y,true),lower=grade(x,e.y)
    if(upper-lower<1.8)continue
    box(built,x,e.y,(upper+lower)*.5-1.09,1.49,4.59,upper-lower+1.09,0x96948f)
    box(built,x,e.y,upper-1.23,2.26,9.72,1.06,0xb1afa6)
   }
  }else{
   for(const j of [-over,over]){
    for(const side of [-1,1]){
     const s=j-e.y+8.4*side
     for(let i=-9;i<=9;i++)stripe(s,i*.683,.34,2.33,0xf2ebd9)
     prop(...pos(s+side*2.54,side*7.72),e.yaw+(side===1?PI:0),11,.22,14)
    }
   }
  }
  for(let s=15;s<e.d-15;s+=26){
   if(!open(s))continue
   const side=cross?-Math.sign(e.y):random()>.5?1:-1
   const [x,y,h]=pos(s,side*(cross?6.98:7.91))
   prop(x,y,h,e.yaw,4,.425,side)
   const pt=place(x,y,h)
   pools.push([pt.x,-pt.z,h+.11,8.4,.39,1])
   if(!cross){
    for(const r of [-12.1,12.1])for(const gap of [0,8.1,16.2]){
     if(!open(s+gap))continue
     const [a,b]=e.at(s+gap,r),p=place(a,b,grade(a,b))
     plants.push([p.x,-p.z,p.y-.24,6.3+random()*3,3.1+random(),floor(random()*3),floor(random()*255)])
    }
   }
   if(random()<.61){
    const sign=random()>.5?1:-1
    const [a,b,z]=pos(s,sign*5.27)
    prop(a,b,z,e.yaw+(sign<0?PI:0),1,random(),3.5,6)
   }
  }
 }
 aprons(groups[0],built)
 const asphalt=road.mesh(strips,'road',false)
 asphalt.geometry.setAttribute('lane',new T.Uint8BufferAttribute(attributes,4))
 const t=asphalt.material.map?.clone()
 if(t){t.repeat.set(.23,.23);t.needsUpdate=true;asphalt.material.map=t}
 built.mesh(strips,'city',true)
 marks.mesh(strips,'plain',false)
 strips.userData.props=new Float32Array(props)
 for(const s of [-over,over]){
  for(const x of [-70,80]){
   const h=streetY(x,s,true)
   boxAtSign(x,s,h)
  }
 }
 function boxAtSign(x,s,h){
  const dir=Math.sign(s),a=s-dir*6.83
  const signs=new Batch('出发层 · 导向')
  box(signs,x,a,h+2.47,.16,.16,4.9,0x515a5c)
  box(signs,x,s-dir*4.38,h+5.02,.19,4.97,.16,0x545d5d)
  box(signs,x,s-dir*3.81,h+5.43,.17,4.2,1.06,0x0b456e)
  for(const u of [-1,1])sign(decor,(s<0?'南':'北')+'进站口  ↓',...point(x+u*.094,s-dir*3.81,h+5.43),4.04,.98,'0c486e','f7fbf8',u*PI/2-angle)
  signs.mesh(decor)
 }
}

// Four facade families arranged to frame the entrances, with open sight
// lines along the railway. Collisions use only the main architectural mass.
function skyline({blocks,decor,plants}){
 const mass=new Batch('东站街坊 · 建筑'),detail=new Batch('东站街坊 · 窗带与商铺')
 const random=rng(345)
 const stone=[0xd3c4ae,0xb8b7af,0xc4d1cf,0xbfb1a7]
 const glass=[0x536a72,0x4b646d,0x62696a,0x3d5260]
 const dark=0x526265
 function tower(x,s,w,d,floors){
  const edge=grade(x,s),h=floors*3.28+5
  const type=floor(random()*4)
  box(mass,x,s,edge+(h-5)*.5,w,d,h+5,stone[type])
  box(detail,x,s,edge+2.64,w+.28,d+.28,5.12,dark)
  box(detail,x,s,edge+5.18,w+1.19,d+1.19,.48,0xd9ccc0)
  const cap=edge+h
  box(detail,x,s,cap+.25,w+.69,d+.69,.64,dark)
  box(detail,x-2,s+1,cap+1.94,w*.57,d*.54,3.8,0x879190)
  box(detail,x+w*.14,s,cap+4.2,w*.32,d*.37,.84,0x626e78)
  for(let i=0;i<4;i++){
   const turn=i*PI/2,a=cos(turn),b=sin(turn)
   const width=i%2?d:w,depth=i%2?w:d
   function at(y,r,breadth,height,color,light,z=.045,thick=.024){
    box(detail,x+a*r+b*(depth*.5+z),s-b*r+a*(depth*.5+z),y,
     breadth,thick,height,color,0,light,turn)
   }
   // Window bands share one quad per storey, punctuated by fins.
   for(let k=0;k<floors;k++){
    const off=depth*.5+.051,y=edge+6.17+k*3.28
    const p=(r,h)=>point(x+a*r+b*off,s-b*r+a*off,h)
    const l=width*.5-1.38
    detail.quad(p(-l,y),p(l,y),p(l,y+1.85),p(-l,y+1.85),glass[type],0,
     random()<.45?undefined:random()<.63?windowGold:windowPearl)
   }
   const n=ceil(width/(type%2?4.3:6.7))
   for(let k=1;k<n;k++){
    const r=(k/n-.5)*width
    at(edge+(h+5)*.5,r,type%2?.43:.23,h-5,stone[type],undefined,.17,.26)
   }
   if(random()>.45)at(edge+4.37,0,width-.4,.18,0xf4dfbe,amber,.164)
  }
 }
 for(let i=-6;i<=6;i++){
  tower(-539,i*62,41,48,7+floor(random()*19))
  tower(418,i*63,57,42,10+floor(random()*23))
 }
 for(const side of [-1,1]){
  for(let i=0;i<5;i++){
   tower(-415+i*48,side*(398+random()*23),40,44,6+floor(random()*13))
   tower(201+i*48,side*(448+random()*23),41,42,9+floor(random()*14))
  }
  for(let i=0;i<12;i++){
   for(const u of [-171,186]){
    const y=side*(139+i*22),p=place(u,y,grade(u,y))
    plants.push([p.x,-p.z,p.y-.29,5.51+random()*3.85,3.3+random(),floor(random()*3),floor(random()*255)])
   }
  }
 }
 for(let i=0;i<4;i++)tower(-402+i*52,-309,42,47,6+floor(random()*9))
 tower(273,-355,61,69,16)
 tower(213,-346,35,48,12)
 mass.mesh(blocks)
 detail.mesh(decor)
}

export function neighborhood(context){
 ground(context)
 streets(context)
 skyline(context)
}
