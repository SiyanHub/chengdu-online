import {Batch,sign,rng,amber,windowGold,windowPearl} from './kit.mjs'
import {nearest} from './stops.mjs'
import {waterAt} from './roads.mjs'
const pitches=[0xbbb4a4,0xbca88f,0x9f7050,0xefddc1,0xe3ddd2,0xac715c,0xa99982]
const trims=[0x423b35,0x1b373b,0x28383d,0x813c2c,0x214b43]
const shops=[
 ['抄手铺子','922a1d'],['石巷茶社','1b4440'],['川西小馆','4d3022'],['卤味坊','982e1e'],['鲜花与茶','3b5644'],['竹影书舍','2f4146'],
 ['盖碗儿','613f29'],['钟水饺','a34720'],['一碗甜水面','812c21'],['酥饼铺','b05c2d'],['映竹照相馆','1a393d'],['冰粉凉糕','497566']]
const p=Math.PI
export function neighborhood(blocks,details,plants,pools){
 const random=rng(4299),pick=values=>values[Math.floor(random()*values.length)]
 const kiosk=new Batch('牌坊 · 檐下')
 let nshop=0
 function building(x,z,w,d,h,front,quality=1,business=false){
  const b=new Batch('邻里楼'),wall=pick(pitches),t=pick(trims)
  const height=3.06,base=business?4.03:1.01
  const floors=Math.max(1,Math.floor((h-base)/height)),H=base+floors*height
  b.box(x,H*.5,z,w,H,d,wall,1)
  b.box(x,H+.255,z,w+.246,.51,d+.246,0x8a8b85,1)
  b.box(x,H+.546,z,w-.5,.1,d-.5,0x686c67)
  b.box(x-.22*w,H+1.44,z,w*.259,2.048,d*.328,0xaca898,1)
  b.box(x-.22*w,H+2.47,z,w*.26,.16,d*.33,0x78776d)
  const m=Math.max(3,Math.round(w/3.31)),step=w/m,side=front>0?1:-1
  for(const s of [1,-1]){
   const plane=z+d*s*.5
   const facet=(a,h,f,wid,ht,depth,col,m=0,light)=>b.box(x+a,h,plane+s*f,wid,ht,depth,col,m,light)
   for(let l=0;l<floors;l++){
    const y=base+l*height
    facet(0,y+.07,.113,w+.142,.156,.27,0xc5c0ad,1)
    for(let j=0;j<m;j++){
     const ox=-w/2+(j+.5)*step,dark=random()<.65
     const glass=dark?0x253a42:0x5f747c,light=random()>.65?pick([windowGold,windowGold,windowPearl]):undefined
     const g=step*.681
     facet(ox,y+1.55,.081,g,1.76,.143,glass,6,light)
     if(!quality)continue
     facet(ox,y+1.54,.173,.065,1.77,.063,t,9)
     facet(ox,y+.639,.192,g+.114,.1,.333,0xd6cebb,1)
     if(j%3===1&&s===side){
      facet(ox,y+.54,.565,g+.26,.88,1.046,0xb1a89b,1)
      facet(ox,y+1.08,1.083,g+.32,.112,.095,t,9)
      if(l%3===0)for(const k of [-.41,0,.38])facet(ox+k,y+1.2,1.031,.4,.31,.355,0x507447,7)
     }else if(j%3===0){
      facet(ox+step*.352,y+2.08,.269,.686,.56,.465,0xbab8ab,9)
      facet(ox+step*.352,y+2.08,.513,.416,.378,.031,0x636961,9)
     }
    }
   }
   if(business&&s===side){
    const bays=Math.max(2,Math.floor(w/5.2)),stride=w/bays
    facet(0,1.93,.152,w,3.84,.26,0x4f463e,4)
    for(let j=0;j<bays;j++){
     const a=-w/2+(j+.5)*stride,board=shops[nshop++%shops.length]
     facet(a,1.68,.369,stride-.25,3.02,.11,0x39484c,6,random()<.75?[69,47,29]:undefined)
     for(const x of [-.457,-.16,.16,.457])facet(a+x*stride,1.68,.476,.083,3.05,.16,0x2f2d29,4)
     facet(a,3.32,.64,stride-.16,.92,.45,t,4,windowGold)
     facet(a,2.814,.854,stride-.07,.142,1.46,0x636762,2)
     facet(a,2.706,1.36,stride*.845,.043,.056,0xffe5bd,0,amber)
     if(Math.abs(z)<60&&Math.abs(x)<185)sign(details,board[0],x+a,3.339,plane+s*.887,stride-.32,.81,board[1],'ffe5b9',s>0?0:p)
     pools.push([x+a,-plane-s*1,2.68,5.85,.84,1])
    }
   }
  }
  for(const s of [-1,1])for(let i=0;i<floors;i++){
   for(const j of [-.255,0,.255]){
    b.box(x+s*w*.5,base+i*height+1.47,z+j*d,.14,1.63,1.46,0x435a60,6,random()<.27?windowGold:undefined)
   }
   b.box(x+s*w*.5,base+i*height+.117,z,.236,.168,d+.055,0xc7bea9,1)
  }
  b.mesh(blocks)
 }
 function row(a,b,z,front,quality=1,business=true){
  let x=a
  while(x<b-10){
   const w=Math.min(b-x,13+random()*17),d=10.8+random()*3.5
   building(x+w/2,z,w,d,10.5+random()*13,front,quality,business)
   x+=w+1.15+random()*3.75
  }
 }
 const bands=[[-232,-180],[-148,15],[44,137],[166,246]]
 for(const [a,b]of bands){
  row(a,b,20,-1)
  row(a,b,76,1,0)
  row(a,b,117,-1,0)
  row(a,b,173,1,0,false)
 }
 row(-231,-180,-20,1)
 row(-36,15,-21,1)
 row(-35,16,-58,-1,1,false)
 row(44,133,-20,1)
 row(186,246,-21,1)
 row(-229,-178,48,-1,0,false)
 row(-134,-12,47,-1,1,false)
 row(168,243,51,1,0,false)
 row(-34,14,-110,1,0,false)
 row(45,107,-148,1,1,false)
 row(125,230,-159,1,0,false)
 row(-43,14,-167,1,0,false)
 // More distant skyline behind the walkable blocks. Use a simple rhythmic
 // window grid so the towers still read as separate buildings after dusk.
 const skyline=new Batch('远处天际线')
 for(let i=0;i<138;i++){
  const a=i*p*2/138+random()*.015,r=375+random()*310
  const x=Math.cos(a)*r,z=Math.sin(a)*r,w=13+random()*21,d=18+random()*17
  const h=32+random()**2.5*120,tone=pick([0x847f79,0x977962,0x717773,0xa9a89d,0x6e838b])
  skyline.box(x,h*.5,z,w,h,d,tone,1)
  skyline.box(x,h+1.07,z,w*.47,2.4,d*.54,tone)
  for(let l=3;l<h-1;l+=3.78){
   const lit=random()>.73?windowGold:undefined
   skyline.box(x,l,z,w+.13,1.96,d+.13,0x364956,6,lit)
  }
 }
 skyline.mesh(details,'city',false)
 // Local neighbourhood trees. Additional plantings are embedded in the two
 // authored landmarks and share the main game's foliage renderer.
 for(let i=0;i<1850;i++){
  const x=-271+random()*549,z=-222+random()*440
  if(nearest(x,-z,0,9.6)||waterAt(x,z))continue
  if(x> -151&&x< -38&&z< -8&&z> -205||x>=55&&x<=99&&z>26&&z<65||x>126&&x<240&&z< -30&&z> -150)continue
  if(x> -211&&x< -132&&z< -102)continue
  if(Math.abs(z)<36&&x> -150&&x<150)continue
  plants.push([x,-z,.032,5.78+random()*8.7,3.4+random()*4.7,Math.floor(random()*4),Math.floor(random()*251)])
 }
 for(const [x,z]of [[-71,-26],[-81,-34],[-93,-24],[-36,-36],[-40,-30],[-62,-32],[-124,-18],[-129,-25],[-118,-47],[-91,-55],[-73,-85],[-46,-155],[-53,-171],[203,-34],[216,-37],[228,-35]]){
  plants.push([x,-z,.12,12.15,6.3,0,Math.floor(random()*255)])
 }
 // Traditional covered stalls face the street and end before the south arch.
 for(const begin of [-92,-40])for(let i=0;i<(begin===-92?4:1);i++){
  const x=begin+i*5.3,z=-15.5
  kiosk.box(x,1,z,4.81,1.8,2.72,0x7b4936,4)
  kiosk.box(x,1.19,z+1.18,5.037,.17,1.1,0x462e23,4)
  for(const side of [-1,1]){
   kiosk.box(x+side*2.39,1.51,z,.2,3,.21,0x80361f,4)
   kiosk.box(x,3.14,z+side*.81,5.49,.22,2.28,0x42403f,2,undefined,0,side*.37)
   kiosk.box(x+side*2.02,2.234,z+1.16,.35,.63,.35,0xc63217,0,amber)
  }
  kiosk.box(x,3.62,z,5.55,.15,.27,0x525453,2)
  sign(details,['小吃','糖画','川绣','茶点'][i],x,2.22,z+1.15,1.69,.527,'492d24','ffdb9c')
  pools.push([x,-z-1.5,2.5,6.61,1,1])
 }
 kiosk.mesh(blocks)
 // Low walls make the physical stage boundary legible from the ground.
 const walls=new Batch('街区边界')
 for(const side of [-1,1]){
  walls.box(5.5,1.75,side*221,567,3.5,.62,0x83796b,1)
  walls.box(side>0?289:-278,1.75,0,.62,3.5,443,0x83796b,1)
 }
 walls.mesh(blocks)
}