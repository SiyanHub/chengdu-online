// Input and typography for a map in game metres. The canvas is a view of the
// installed set. World x points east and z points south, matching the renderer.
import {districtPrint} from './districtPrint.mjs'
const {min,max,floor,ceil,hypot,abs,cos,sin,round,atan2,PI}=Math
const clamp=(v,a,b)=>max(a,min(v,b))
const ink='#233e34',jade='#336854',red='#ae4b2b'
const circle=(c,x,y,r,col)=>{c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,2*PI);c.fill()}
const line=(c,x,y,u,v,color,w=1)=>{
 c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=color;c.lineWidth=w;c.stroke()
}
export const shortName=name=>name.split(' · ').at(-1)
export const sceneDistance=v=>v<1000?round(v)+' m':(v/1000).toFixed(1)+' km'

export class DistrictCanvas{
 constructor(canvas,guide){
  this.canvas=canvas;this.guide=guide
  this.ctx=canvas.getContext('2d',{alpha:false})
  this.touches=new Map()
  this.hits=[]
  const ptr=e=>{const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
  canvas.addEventListener('pointerdown',e=>{
   if(e.button!==0)return
   canvas.setPointerCapture(e.pointerId)
   const p=ptr(e)
   this.touches.set(e.pointerId,p)
   this.tap=this.touches.size===1?p:null
   this.previous=this.analyse()
   canvas.classList.add('dragging')
  })
  canvas.addEventListener('pointermove',e=>{
   if(!this.touches.has(e.pointerId))return
   const pt=ptr(e),[x,y,d]=this.previous
   if(this.tap&&hypot(pt[0]-this.tap[0],pt[1]-this.tap[1])>6)this.tap=null
   this.touches.set(e.pointerId,pt)
   const [u,v,s]=this.previous=this.analyse()
   if(s&&d)this.zoom(s/d,x,y)
   this.pan(x-u,y-v)
  })
  const end=(e,cancel)=>{
   if(!this.touches.has(e.pointerId))return
   const p=this.tap
   this.tap=null;this.touches.delete(e.pointerId)
   if(this.touches.size)this.previous=this.analyse()
   else canvas.classList.remove('dragging')
   if(p&&!cancel)this.pick(...p)
  }
  canvas.addEventListener('pointerup',e=>end(e,false))
  canvas.addEventListener('pointercancel',e=>end(e,true))
  canvas.addEventListener('lostpointercapture',e=>end(e,true))
  canvas.addEventListener('wheel',e=>{
   e.preventDefault()
   this.zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-200,200)*.0029),...ptr(e))
  },{passive:false})
  canvas.addEventListener('keydown',e=>{
   const dir={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.code]
   if(dir)this.pan(dir[0]*36,dir[1]*36)
   else if(e.key==='+'||e.key==='=')this.zoom(1.47)
   else if(e.key==='-')this.zoom(.68)
   else if(e.code==='Home')this.fit()
   else if(e.code==='Enter'||e.code==='Space')this.pick(this.w*.5,this.h*.5)
   else return
   e.preventDefault();e.stopPropagation()
  })
  canvas.addEventListener('focus',()=>this.draw())
  canvas.addEventListener('blur',()=>this.draw())
  this.layout=new ResizeObserver(()=>{if(guide.visible)this.measure()})
  this.layout.observe(canvas)
 }
 analyse(){
  const a=Array.from(this.touches.values())
  if(a.length===1)return [...a[0],0]
  const [[x,y],[u,v]]=a
  return [(x+u)*.5,(y+v)*.5,hypot(x-u,y-v)]
 }
 prepare(){
  if(!this.paper)this.paper=districtPrint(this.guide)
  this.measure(true)
 }
 measure(first=false){
  const {canvas}=this
  const [l,r,b,t]=this.guide.bounds
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  this.w=w;this.h=h;this.dpr=clamp(devicePixelRatio,1,2)
  canvas.width=round(w*this.dpr);canvas.height=round(h*this.dpr)
  const base=min((w-14)/(r-l),(h-24)/(t-b))
  const follow=first||!this.base||this.scale<=this.base*1.045
  const previous=this.base;this.base=base
  if(follow)this.fit()
  else{this.scale=this.scale*base/previous;this.bound();this.draw()}
 }
 fit(){
  const [l,r,b,t]=this.guide.bounds
  this.cx=(l+r)*.5;this.cz=(b+t)*.5;this.scale=this.base
  this.draw()
 }
 bound(){
  const [l,r,b,t]=this.guide.bounds
  this.cx=clamp(this.cx,l,r);this.cz=clamp(this.cz,b,t)
  if(this.scale<=this.base*1.01){this.cx=(l+r)*.5;this.cz=(b+t)*.5}
 }
 center(x,n,show=false){
  if(!show||!this.scale)return
  this.cx=x;this.cz=-n
  this.scale=max(this.base*1.8,this.scale,min(2.66,this.w/135))
  this.bound();this.draw()
 }
 pan(x,y){
  this.cx+=x/this.scale;this.cz+=y/this.scale;this.bound();this.draw()
 }
 zoom(q,x=this.w*.5,y=this.h*.5){
  const k=this.scale
  const next=clamp(k*q,this.base,max(4.5,this.base*8))
  this.scale=next
  this.cx+=(x-this.w/2)*(1/k-1/next);this.cz+=(y-this.h/2)*(1/k-1/next)
  this.bound();this.draw()
 }
 pick(x,y){
  if(!this.paper)return
  let best=null,minD=Infinity
  for(const mark of this.hits){
   const d=hypot(x-mark.x,y-mark.y)
   if(d<=20&&d<minD){best=mark;minD=d}
   if(mark.rect&&x>=mark.rect[0]&&y>=mark.rect[1]&&x<=mark.rect[2]&&y<=mark.rect[3]&&d<minD){best=mark;minD=d}
  }
  if(best)return this.guide.select(best.i,false)
  const u=this.cx+(x-this.w*.5)/this.scale,v=this.cz+(y-this.h*.5)/this.scale
  this.guide.dropAt(u,-v)
 }
 x(u){return (u-this.cx)*this.scale+this.w*.5}
 z(v){return (v-this.cz)*this.scale+this.h*.5}
 draw(){
  if(!this.w||!this.guide.visible||this.queued)return
  this.queued=requestAnimationFrame(()=>{this.queued=0;if(this.guide.visible)this.paint()})
 }
 paint(){
  if(!this.paper)return
  const c=this.ctx,{w,h,dpr,scale:k}=this
  const {bounds:[l,r,b,t],host,spots,choice:sel}=this.guide
  c.setTransform(dpr,0,0,dpr,0,0)
  c.fillStyle='#ebe9dc';c.fillRect(0,0,w,h)
  c.fillStyle='#bdbfa861'
  const jump=clamp(k*20,15,42)
  for(let i=this.x(0)%jump;i<w;i+=jump)for(let j=this.z(0)%jump;j<h;j+=jump)c.fillRect(i,j,1.6,1.6)
  const x=this.x(l),z=this.z(b),dx=(r-l)*k,dz=(t-b)*k
  c.imageSmoothingEnabled=true
  c.imageSmoothingQuality='high'
  c.save();c.beginPath();c.roundRect(x,z,dx,dz,7)
  c.clip();c.drawImage(this.paper.canvas,x,z,dx,dz)
  c.restore()
  c.textAlign='center';c.textBaseline='middle'
  c.lineCap='round';c.lineJoin='round'
  c.font='600 11px "Microsoft YaHei",sans-serif'
  const edges=host.wayfinding.edges||[]
  const road=sel?.road
  for(const e of edges){
   const light=e.name===road?.name
   const a=this.x(e.x),b=this.z(e.z),u=this.x(e.x+e.a*e.d),v=this.z(e.z+e.b*e.d)
   if(light){
    line(c,a,b,u,v,'#d494533b',clamp(k*10,5,25))
    c.setLineDash([7,4]);line(c,a,b,u,v,'#b75b339e',1.7);c.setLineDash([])
   }
   if(e.d*k<96)continue
   let angle=atan2(e.b,e.a)
   if(angle>PI/2||angle< -PI/2)angle+=PI
   const mid=light ? .29 : .39
   c.save();c.translate(a+(u-a)*mid,b+(v-b)*mid);c.rotate(angle)
   c.lineWidth=3.5;c.strokeStyle='#fffdf4e8';c.strokeText(e.name,0,0)
   c.fillStyle=light?'#974522':'#73715f';c.fillText(e.name,0,0);c.restore()
  }
  // One road entrance per chosen destination. The actual car is finally
  // positioned against the live road, which may be occupied.
  if(road){
   const a=this.x(sel.pose[0]),b=this.z(-sel.pose[1]),u=this.x(road.x),v=this.z(-road.n)
   if(hypot(u-a,v-b)>27){
    c.setLineDash([2.5,6]);line(c,a,b,u,v,'#9a5837a3',1.7);c.setLineDash([])
    circle(c,u,v,5,'#fffefa');circle(c,u,v,3.1,'#b36840')
   }
  }
  this.hits=[]
  const occupied=[[0,h-43,138,h],[w-58,0,w,h]]
  const test=(a,b,d,e)=>d<=w-4&&e<=h-4&&a>=4&&b>=4&&!occupied.some(([x,y,r,s])=>a<r+3&&b<s+2&&x<d+3&&y<e+2)
  const at=this.guide.here()
  if(at){
   const x=this.x(at.x),z=this.z(-at.n)
   occupied.push([x-12,z-12,x+12,z+12])
  }
  const points=spots.map((s,i)=>({x:this.x(s[4][0]),y:this.z(-s[4][1]),i,title:shortName(s[0])}))
  if(sel&&sel.index<0)points.push({x:this.x(sel.pose[0]),y:this.z(-sel.pose[1]),i:-1,title:sel.title})
  points.sort((a,b)=>Number(b.i===sel?.index)-Number(a.i===sel?.index))
  for(const p of points){
   if(p.x< -16||p.x>w+16||p.y< -16||p.y>h+16)continue
   const chosen=p.i===sel?.index
   if(!chosen&&this.hits.some(m=>hypot(m.x-p.x,m.y-p.y)<23))continue
   this.hits.push(p)
   occupied.push([p.x-10,p.y-10,p.x+10,p.y+10])
  }
  for(const p of this.hits){
   const active=p.i===sel?.index
   const {x,y,i,title}=p
   const label=active||k>this.base*1.4||this.w>550||i<4
   if(!label)continue
   c.font=(active?'700 13':'600 12')+'px "Microsoft YaHei",sans-serif'
   const tw=ceil(c.measureText(title).width)+15
   for(const [u,v]of [[x,y-29],[x,y+29],[x+tw*.5+16,y],[x-tw*.5-16,y]]){
    const q=u-tw*.5
    if(!test(q,v-12,q+tw,v+12))continue
    p.rect=[q,v-12,q+tw,v+12];occupied.push(p.rect)
    c.fillStyle=active?red:'#fffef6eb';c.beginPath();c.roundRect(q,v-12,tw,24,6);c.fill()
    c.fillStyle=active?'#fffef7':ink;c.fillText(title,u,v+.5)
    break
   }
  }
  for(const p of this.hits){
   const {x,y,i}=p,active=i===sel?.index
   if(active)circle(c,x,y,22,'#ba582b2b')
   circle(c,x+1,y+2,active?14:11.5,'#2639223a')
   circle(c,x,y,active?14:11.5,'#fffdf4')
   circle(c,x,y,active?11.7:9.5,active?red:jade)
   c.fillStyle='white';c.font='bold '+(active?13:11)+'px Arial'
   if(i<0)circle(c,x,y,4,'#fff6e0')
   else c.fillText(String(i+1),x,y+.6)
  }
  if(at){
   const x=this.x(at.x),z=this.z(-at.n)
   if(!this.hits.some(m=>hypot(m.x-x,m.y-z)<24)){
    c.save();c.translate(x,z);c.rotate(at.yaw)
    circle(c,0,0,13,'#26748b29');c.fillStyle='#29718d';c.strokeStyle='#fff';c.lineWidth=2
    c.beginPath();c.moveTo(0,-11);c.lineTo(8,9);c.lineTo(0,5);c.lineTo(-8,9);c.closePath();c.fill();c.stroke();c.restore()
   }
  }
  const metres=[1,2,5,10,20,50,100,200,500].filter(v=>k*v<98).at(-1)||1
  const a=16,bottom=h-18
  c.fillStyle='#fffff2ca';c.beginPath();c.roundRect(8,bottom-21,k*metres+18,31,5);c.fill()
  line(c,a,bottom,a+k*metres,bottom,ink,1.55)
  for(const p of [a,a+k*metres])line(c,p,bottom-4,p,bottom,ink,1.55)
  c.font='600 11px Arial';c.fillStyle=ink;c.fillText(metres+' m',a+k*metres*.5,bottom-10)
  if(this.canvas.matches(':focus-visible')){
   circle(c,w/2,h/2,7,'#fffdf4cb');circle(c,w/2,h/2,3,ink)
  }
 }
}
