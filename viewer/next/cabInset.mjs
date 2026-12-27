// A small heading-up plan of the next intersection, in the driver's frame.
// Rebuild the road paths only when the car leaves the centre of a cached patch.
const {hypot,round,min,max,abs}=Math
const clip=(v,a,b)=>min(b,max(a,v))
function segment(list,s){
 let lo=0,hi=list.length
 while(lo+1<hi){
  const mid=(hi+lo)>>1
  if(list[mid].s<=s)lo=mid
  else hi=mid
 }
 return lo
}
const store='cd.drive.inset.v1'
export class CabInset{
 constructor(guide){
  this.guide=guide
  const cv=this.canvas=document.createElement('canvas')
  cv.setAttribute('aria-hidden','true')
  cv.className='cabInset'
  guide.hud.querySelector('.guideDetail').prepend(cv)
  this.g=cv.getContext('2d',{alpha:false})
  const label=document.createElement('label')
  label.className='cabInsetToggle'
  label.innerHTML='<input type="checkbox" checked><span>显示路口小地图</span>'
  guide.el('.guideCommit').before(label)
  const box=label.querySelector('input')
  try{box.checked=localStorage.getItem(store)!=='off'}catch{}
  this.enabled=box.checked
  box.onchange=()=>{
   this.enabled=box.checked
   try{localStorage.setItem(store,this.enabled?'on':'off')}catch{}
   this.last=null
  }
  cv.hidden=true
  this.media=matchMedia('(min-width: 810px) and (min-height: 573px) and (pointer:fine)')
 }
 cache(x,n){
  const {map}=this.guide
  const {points:p,offset,flags,width,deck}=map.graph
  const paths=new Map()
  const box={a:x-320,b:n-320,c:x+320,y:n+320}
  for(const i of map.nearLinks(box,3)){
   const w=clip(round(width[i]/4),3,26)
   const key=(flags[i]&32?100:0)+w
   if(!paths.has(key))paths.set(key,{path:new Path2D(),bridge:key>99,w})
   const q=paths.get(key).path
   const k=offset[i]
   if(!Number.isFinite(deck[k]))continue
   q.moveTo(p[2*k],p[2*k+1])
   for(let j=k+1;j<offset[i+1];j++)q.lineTo(p[2*j],p[2*j+1])
  }
  this.patch={x,n,paths:Array.from(paths.values()).sort((a,b)=>a.bridge-b.bridge||a.w-b.w)}
 }
 tick(){
  const {nav,map,car}=this.guide
  const hide=!this.enabled||!this.media.matches||!map.graph||!car||nav.route.length<2||nav.state?.status!=='driving'
  const cv=this.canvas
  if(cv.hidden!==hide)cv.hidden=hide
  if(hide)return
  const {x,z,u,v,speed}=car,n=-z,now=performance.now()
  const last=this.last
  if(last&&last.route===nav.route&&last.inner===innerWidth&&last.r===devicePixelRatio){
   if(now-last.time<72||hypot(last.x-x,last.n-n)<.32&&abs(last.u-u)+abs(last.v-v)<.012)return
  }
  this.last={time:now,x,n,u,v,route:nav.route,inner:innerWidth,r:devicePixelRatio}
  if(!this.patch||hypot(x-this.patch.x,n-this.patch.n)>92)this.cache(x,n)
  const g=this.g,w=cv.clientWidth,h=cv.clientHeight
  if(!w||!h){this.last=null;return}
  const dpi=min(2,devicePixelRatio||1)
  if(cv.width!==round(w*dpi)||cv.height!==round(h*dpi)){
   cv.width=round(w*dpi);cv.height=round(h*dpi)
  }
  const ox=w*.5,oy=h*.72
  const scale=clip(w/(157+abs(speed)*3.35),1.06,1.78)
  g.setTransform(dpi,0,0,dpi,0,0)
  g.fillStyle='#162d30';g.fillRect(0,0,w,h)
  g.save()
  g.translate(ox,oy)
  g.transform(-v*scale,-u*scale,-u*scale,v*scale,0,0)
  g.translate(-x,-n);g.lineJoin=g.lineCap='round'
  for(const {path,w:road,bridge} of this.patch.paths){
   if(bridge){
    g.lineWidth=road+2.6/scale
    g.strokeStyle='#0f2629'
    g.stroke(path)
   }
   g.lineWidth=road
   g.strokeStyle=bridge?'#54676a':road>10?'#43595a':'#374f51'
   g.stroke(path)
  }
  const {route,progress:s}=nav
  const first=segment(route,s-130),lastPoint=min(route.length-1,segment(route,s+315)+1)
  const ink=(path,col,width)=>{
   g.lineWidth=width/scale;g.strokeStyle=col;g.stroke(path)
  }
  const line=new Path2D()
  for(let i=first;i<=lastPoint;i++){
   const a=route[i]
   if(i===first)line.moveTo(a.x,a.n)
   else line.lineTo(a.x,a.n)
  }
  ink(line,'#072724',7.2)
  ink(line,'#44e4bc',4.4)
  const way=nav.path?.turns.find(t=>t.s>s-2)
  if(way&&way.s<s+160){
   const a=route[segment(route,way.s)]
   g.beginPath();g.arc(a.x,a.n,4.7/scale,0,Math.PI*2)
   g.fillStyle='#ffad61';g.fill()
  }
  if(lastPoint===route.length-1){
   const end=route.at(-1)
   g.beginPath();g.arc(end.x,end.n,6/scale,0,Math.PI*2)
   g.lineWidth=2/scale;g.strokeStyle='#fff';g.stroke()
   g.fillStyle='#f27d43';g.fill()
  }
  g.restore()
  g.lineJoin='round'
  g.translate(ox,oy)
  g.beginPath();g.moveTo(0,-11);g.lineTo(8,8);g.lineTo(0,5);g.lineTo(-8,8);g.closePath()
  g.strokeStyle='#123f40';g.lineWidth=3;g.stroke()
  g.fillStyle='#fff';g.fill()
 }
}
