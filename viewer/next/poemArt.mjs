import {N} from './poemTrail.mjs'
export const picture='/city/v2/journal/poems.jpg'
const serif='"Noto Serif SC Variable","Songti SC","STSong","SimSun",serif'
const ink='#1e342e',rust='#ab3d28',light='#5f6d5d',outline='#b29869'
export const numbers=['一','二','三','四','五','六','七','八']
export function paper(w,h=w){
 const el=document.createElement('canvas')
 el.width=w;el.height=h
 return el
}
function line(c,x,y,x1,y1,color=outline,w=1){
 c.strokeStyle=color;c.lineWidth=w
 c.beginPath();c.moveTo(x,y);c.lineTo(x1,y1);c.stroke()
}
function type(c,v,x,y,size,color=ink,weight=600,align='center'){
 c.font=weight+' '+size+'px '+serif;c.textAlign=align;c.fillStyle=color;c.textBaseline='middle'
 c.fillText(v,x,y)
}
function column(c,v,x,y,size,color=ink,step=1.18,weight=650){
 let j=0
 for(const t of v)type(c,t,x,y+size*step*j++,size,color,weight)
}
function rand(seed){
 return ()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>8)/16777216
}
export function seal(mark='草堂拾句',unit=480){
 const out=paper(unit),c=out.getContext('2d'),r=rand(73)
 c.scale(unit/480,unit/480)
 c.fillStyle='#b53824';c.beginPath();c.roundRect(14,14,452,452,31);c.fill()
 c.globalCompositeOperation='destination-out'
 c.strokeStyle='black';c.lineWidth=7
 c.beginPath();c.roundRect(32,32,416,416,22);c.stroke()
 column(c,mark.slice(0,2),337,133,182,ink,1.09,790)
 column(c,mark.slice(2),141,133,182,ink,1.09,790)
 // A few edge breaks and flecks of dry ink keep the paper grain visible.
 for(let i=0;i<2100;i++){
  c.globalAlpha=.21+.72*r()
  c.fillRect(r()*480,r()*480,1+r()*4,.5+r()*3)
 }
 for(let i=0;i<185;i++){
  c.save();c.translate(240,240);c.rotate((i%4)*Math.PI*.5)
  c.fillRect(r()*458-229,218+r()*12,2+r()*16,3+r()*10);c.restore()
 }
 return out
}
export function shadeSeal(canvas,stamp,coverage,finish=false){
 const c=canvas.getContext('2d'),size=canvas.width,s=size/N
 c.clearRect(0,0,size,size)
 c.globalAlpha=.135
 c.drawImage(stamp,0,0,size,size)
 c.globalAlpha=1
 if(!finish){
  c.save();c.beginPath()
  for(let y=0;y<N;y++)for(let x=0;x<N;x++)if(coverage.bits[y]&(1<<x))c.rect(x*s,y*s,s+.18,s+.18)
  c.clip()
 }
 c.drawImage(stamp,0,0,size,size)
 if(!finish)c.restore()
}
function botanical(c){
 const r=rand(2136)
 for(const [x,y,a]of [[16,341,-.34],[126,213,.17],[280,390,-.34]]){
  c.save();c.translate(x,y);c.rotate(a)
  for(let i=0;i<8;i++){
   c.fillStyle='#25493b';c.globalAlpha=.16
   c.beginPath();c.roundRect(-4,-92,8,90,3);c.fill()
   c.translate(0,-92);c.rotate(.025)
   for(let j=0;j<3;j++){
    c.save()
    c.rotate((1.86+r()*1.2)*(i%2?1:-1))
    c.beginPath();c.moveTo(0,0)
    c.bezierCurveTo(17,32,10,48,16,90+r()*50)
    c.quadraticCurveTo(0,90,0,0)
    c.fill();c.restore()
   }
  }
  c.restore()
 }
}
// A high-resolution souvenir, drawn anew for each save. No external assets
// or user-entered text. The cottage image is an actual in-game render.
export function printScroll(el,trail,img,mark){
 const c=el.getContext('2d'),w=el.width,h=el.height
 c.save();c.scale(w/2048,h/1320)
 c.fillStyle='#f6efdb';c.fillRect(0,0,2048,1320)
 const r=rand(23)
 for(let i=0;i<32000;i++){
  c.fillStyle=r()>.5?'#9067340a':'#ffffff5e'
  c.fillRect(r()*2048,r()*1320,r()*9+.6,r()*2+.2)
 }
 c.strokeStyle=outline;c.lineWidth=2;c.strokeRect(30,30,1988,1260);c.lineWidth=1;c.strokeRect(38,38,1972,1244)
 c.save();c.translate(1468,203);botanical(c);c.restore()
 const l=78,t=77,bw=1434,bh=614
 c.save()
 c.fillStyle='#c3c5a9';c.fillRect(l,t,bw,bh)
 if(img?.naturalWidth){
  const z=Math.max(bw/img.naturalWidth,bh/img.naturalHeight)
  c.beginPath();c.rect(l,t,bw,bh);c.clip()
  c.drawImage(img,l+(bw-img.naturalWidth*z)/2,t+(bh-img.naturalHeight*z)/2,img.naturalWidth*z,img.naturalHeight*z)
 }else{
  c.save();c.translate(470,461);c.scale(2,2);botanical(c);c.restore()
  type(c,'茅屋为秋风所破歌',l+bw*.53,290,53,ink)
  type(c,trail.stops.at(-1).verse,l+bw*.53,411,45,ink)
 }
 c.restore()
 c.strokeStyle=outline;c.lineWidth=1.5;c.strokeRect(l-6,t-6,bw+12,bh+12)
 for(let x of [56,1992])line(c,x,722,x+(x===56?1936:-1936),722)
 column(c,'草堂拾句',1818,152,115,ink,1.12,820)
 line(c,1720,102,1720,663,outline)
 column(c,'唐杜甫诗选',1651,311,36,light,1.21)
 c.save();c.translate(1653,597);c.rotate(-.055)
 c.drawImage(mark,-64,-64,128,128);c.restore()
 for(const s of trail.stops){
  const x=1864-s.i*240
  if(s.i!==7)line(c,x-119,757,x-119,1174,'#daccab',1)
  column(c,s.first,x+65,787,35,ink,1.17)
  column(c,s.last,x+10,787,35,ink,1.17)
  column(c,s.title,x-68,789,21,rust,1.22)
  type(c,s.name,x-17,1191,25,light,690)
 }
 line(c,72,1221,1976,1221)
 type(c,'成 都   ·   杜 甫 草 堂',79,1253,21,light,580,'left')
 type(c,'蓉城漫游　／　成都 Online',1968,1253,21,light,580,'right')
 c.restore()
}
