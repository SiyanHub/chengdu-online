import {Vector3} from 'three'
import {EYE} from './walknet.mjs'

const {sin,cos,tan,atan,atan2,min,max,hypot,abs,round,PI}=Math
const rad=PI/180,clamp=(t,l,h)=>max(l,min(h,t))
const wrap=a=>atan2(sin(a),cos(a))
const names=['迎风','俯冲','扶摇','展翼','转弯','远翔']
const key='cd.wing.observations.v1'
const lookKeys=['KeyW','KeyA','KeyS','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown']
const srcOK=s=>typeof s==='string'&&s.length<128000&&/^data:image\/jpeg;base64,[a-z0-9+/]+=*$/i.test(s)
function restore(){
 const empty=Array(6).fill(null)
 try{
  const record=JSON.parse(localStorage.getItem(key))
  if(!Array.isArray(record)||record.length!==6)return empty
  return record.map(p=>p&&Number.isInteger(p.score)&&p.score>0&&p.score<=100&&srcOK(p.src)?p:null)
 }catch{return empty}
}
// Same lens as src/wing_watch.rs, for the source-only WebGL preview.
export function wingFocus(x,y,z,span,yaw,tilt,fov,aspect){
 if(![x,y,z,span,yaw,tilt,fov,aspect].every(Number.isFinite)||span<=0||aspect<=0||fov<.01||fov>=3.13)return 0
 const flat=sin(yaw)*x-cos(yaw)*z,depth=flat*cos(tilt)+y*sin(tilt)
 if(depth<.05)return 0
 const screen=2*depth*tan(fov*.5)*min(1,aspect),cover=span/screen
 const miss=hypot(cos(yaw)*x+sin(yaw)*z,y*cos(tilt)-flat*sin(tilt))/screen
 const radius=clamp(.12*cover,.042,.092)
 if(!Number.isFinite(miss)||miss>radius)return 0
 return cover<.20?-1:round(100-42*(miss/radius)**2)
}
const score=photos=>round(photos.reduce((a,b)=>a+(b?.score||0),0)/6)
export class WingWatch{
 constructor(play){
  this.play=play;this.host=play.host;this.foot=play.foot
  this.photos=restore();this.keys=new Set()
  this.zoom=1;this.nextShot=null
 }
 get found(){return this.photos.filter(Boolean).length}
 get progress(){return this.round?this.round.size:this.found}
 has(i){return this.round?this.round.has(i):!!this.photos[i]}
 get openNow(){return !!this.d?.open}
 probe(){
  if(!this.host.wingPose||this.foot.pending||!this.foot.active||this.openNow)return
  const g=this.host.places.groups.get('nature')
  if(!g?.visible)return
  if(this.g!==g){
   this.g=g;this.data=g.children.find(m=>m.userData.place?.natureGame)?.userData.place.natureGame
  }
  if(!this.data||this.data.targets?.length!==6)return
  const [x,n,y]=this.data.start
  const f=this.foot,dist=hypot(f.eye.x-x,f.eye.z+n)
  if(dist>3.42||abs(y-f.floor)>.7)return
  return {label:this.progress===6?'翻看手记':'举起望远镜',title:'观翼手记',distance:dist,point:new Vector3(x+1.54,y+1.31,-n-1.64)}
 }
 use(){
  if(!this.probe())return
  if(!this.d)this.mount()
  this.foot.release();this.host.keys.clear();this.keys.clear()
  this.original=this.host.camera.fov
  const [x,n,y]=this.data.start
  this.origin=new Vector3(x,y+EYE,-n)
  this.subjects=this.data.targets.map(([u,v,h,w],i)=>{
   const dir=new Vector3(u,h,-v).sub(this.origin)
   return {dir,w,i,yaw:atan2(dir.x,-dir.z),tilt:atan2(dir.y,hypot(dir.x,dir.z))}
  })
  this.yaw=73*rad;this.tilt=27*rad;this.zoom=1
  this.frame();this.renderPhotos()
  this.d.showModal();document.body.classList.add('inScope')
  this.album(this.progress===6)
  this.say('拖动画面找翼龙，瞄准后拍照',3300)
 }
 mount(){
  const {icon}=this.host
  const d=this.d=document.createElement('dialog')
  d.id='wingScope'
  d.setAttribute('aria-label','观翼手记')
  d.innerHTML=`
   <div class="lensWorld">
    <div class="lensGlass"></div>
    <div class="lensTouch" tabindex="0" role="application" aria-label="拖动或用方向键转动镜头，按加减键缩放，按 F 拍照"></div>
    <div class="lensTop"><div><b>观翼手记</b><span>成都自然博物馆</span></div>
     <button data-album aria-label="查看手记">${icon('book')}<span data-count></span></button>
     <button data-leave title="收起望远镜  Esc" aria-label="收起望远镜">${icon('x')}</button>
    </div>
    <div class="lensAim"><i></i></div>
    <div class="lensCompass"><div>${icon('up')}</div></div>
    <div class="lensFocus" role="status"></div>
    <div class="lensFoot">
     <div class="lensControls">
      <button data-less aria-label="缩小">${icon('minus')}</button>
      <output>1.0×</output>
      <button data-more aria-label="放大">${icon('plus')}</button>
     </div>
     <button data-shot aria-label="拍照" title="拍照  F">${icon('photo')}</button>
     <button data-guide title="下一只的大致方向" aria-label="下一只的大致方向">${icon('nav')}<span>找方向</span></button>
    </div>
    <div class="lensMessage" role="status" aria-live="polite"></div>
    <div class="lensFlash"></div>
   </div>
   <div class="wingScrap" hidden>
    <div class="wingPaper">
     <div class="wingTitle"><div><small>成都自然博物馆　/　中庭</small><h2>观翼手记</h2></div>
      <div class="wingMark">翼</div><button data-leave aria-label="收起手记">${icon('x')}</button>
     </div>
     <div class="wingGrid"></div>
     <div class="wingBottom"><p></p><button data-export>${icon('download')}保存</button><button data-back>继续观察</button></div>
     <div class="wingWarn" aria-live="polite"></div>
    </div>
   </div>`
  document.body.append(d)
  const el=this.el=s=>d.querySelector(s)
  const pad=this.pad=el('.lensTouch')
  for(const b of d.querySelectorAll('[data-leave]'))b.onclick=()=>this.close()
  el('[data-album]').onclick=()=>this.album(true)
  el('[data-back]').onclick=()=>{
   if(this.found===6&&!this.round){
    this.round=new Set()
    this.renderPhotos()
   }
   this.album(false)
  }
  el('[data-shot]').onclick=()=>this.shoot()
  el('[data-guide]').onclick=()=>this.guide()
  el('[data-export]').onclick=()=>this.export()
  el('[data-less]').onclick=()=>this.zoomBy(-1)
  el('[data-more]').onclick=()=>this.zoomBy(1)
  d.oncancel=e=>{e.preventDefault();if(this.review)this.album(false);else this.close()}
  d.onclose=()=>{if(!d.open)this.restore()}
  d.oncontextmenu=e=>e.preventDefault()
  // Chromium can suppress the synthetic click immediately after a drag.
  // Resolve a single tap at touchend. Keep native clicks for keyboard,
  // mouse, cancelled gestures and the scrolling album.
  const controls=el('.lensWorld')
  controls.addEventListener('touchend',e=>{
   const b=e.target.closest('button')
   if(!b||b.disabled||e.touches.length||!e.cancelable||e.changedTouches.length!==1)return
   const p=e.changedTouches[0],r=b.getBoundingClientRect()
   if(p.clientX<r.left||p.clientX>r.right||p.clientY<r.top||p.clientY>r.bottom)return
   e.preventDefault();b.click()
  },{passive:false})
  pad.onpointerdown=e=>{
   if(this.drag||(e.button!==0&&e.button!==2))return
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,look:e.button===2&&e.pointerType!=='touch'}
   pad.focus({preventScroll:true});pad.setPointerCapture(e.pointerId)
  }
  pad.onpointermove=e=>{
   const p=this.drag
   if(!p||p.id!==e.pointerId||this.nextShot)return
   const scale=(p.look?-1:1)*this.host.camera.fov*rad/max(180,innerHeight)
   this.turn((p.x-e.clientX)*scale,(e.clientY-p.y)*scale)
   p.x=e.clientX;p.y=e.clientY
  }
  pad.onlostpointercapture=()=>this.drag=null
  pad.onwheel=e=>{e.preventDefault();this.zoomBy(e.deltaY>0?-.5:.5)}
  d.addEventListener('keydown',e=>{
   // A new F can arrive before the asynchronous close event removes focus.
   if(!d.open)return
   if(e.metaKey||e.altKey||e.ctrlKey||e.isComposing||e.code==='Tab')return
   if(e.code==='Escape'){e.stopPropagation();return}
   e.stopPropagation()
   if(this.review)return
   if(lookKeys.includes(e.code)){this.keys.add(e.code);e.preventDefault();return}
   if(e.repeat)return
   if(['Space','Enter'].includes(e.code)&&e.target.closest('button'))return
   if(['KeyF','Space','Enter'].includes(e.code))this.shoot()
   else if(['Equal','NumpadAdd'].includes(e.code))this.zoomBy(1)
   else if(['Minus','NumpadSubtract'].includes(e.code))this.zoomBy(-1)
   else if(e.code==='KeyR')this.guide()
   else return
   e.preventDefault()
  })
  d.addEventListener('keyup',e=>this.keys.delete(e.code))
  window.addEventListener('blur',()=>{this.keys.clear();this.drag=null})
  window.addEventListener('resize',()=>{if(this.openNow)requestAnimationFrame(()=>{if(this.openNow)this.frame()})})
 }
 tick(dt){
  if(!this.keys.size||this.review||this.nextShot)return
  const k=(a,b)=>Number(this.keys.has(a)||this.keys.has(b))
  const x=k('ArrowRight','KeyD')-k('ArrowLeft','KeyA')
  const y=k('ArrowUp','KeyW')-k('ArrowDown','KeyS')
  const step=min(.06,dt)*1.64/this.zoom
  if(x||y)this.turn(x*step,y*step)
 }
 turn(x,y){
  this.yaw=wrap(this.yaw+x/max(.48,cos(this.tilt)))
  this.tilt=clamp(this.tilt+y,-6*rad,87*rad)
  this.frame()
 }
 zoomBy(step){
  if(this.nextShot)return
  this.zoom=clamp(this.zoom*2**(step*.47),1,5)
  this.frame()
 }
 frame(){
  const {camera,aim,wake}=this.host
  camera.position.copy(this.origin)
  const c=cos(this.tilt)
  aim.set(sin(this.yaw)*c,sin(this.tilt),-cos(this.yaw)*c).multiplyScalar(14).add(this.origin)
  const fov=2*atan(.733/(this.zoom*max(.44,min(camera.aspect,1))))
  camera.fov=fov/rad;camera.updateProjectionMatrix()
  camera.lookAt(aim);camera.updateMatrixWorld()
  const api=this.host.engine?.()
  const evaluate=api?.cd_wing_focus||wingFocus
  this.xform=api?.cd_wing_focus?'rust':'js'
  let best=null,nearest=null
  const completed=this.progress===6
  for(const p of this.subjects){
   const {dir:{x,y,z},w}=p
   p.quality=evaluate(x,y,z,w,this.yaw,this.tilt,fov,camera.aspect)
   p.offset=hypot(wrap(p.yaw-this.yaw)*max(.41,cos(p.tilt)),p.tilt-this.tilt)
   if(p.quality&&(!best||p.offset<best.offset))best=p
   if((completed||!this.has(p.i))&&(!nearest||p.offset<nearest.offset))nearest=p
  }
  this.focus=best;this.nearest=nearest
  const hit=best?.quality>0
  const hint=hit?(this.has(best.i)?'已收录 · 可重拍':'已对焦 · '+names[best.i]):best?'放大一点':''
  this.d.classList.toggle('hasFocus',!!hit)
  this.el('.lensFocus').textContent=hint
  this.el('output').textContent=this.zoom.toFixed(1)+'×'
  const compass=this.el('.lensCompass')
  compass.hidden=!!best&&!this.has(best.i)||completed
  const xy=atan2(wrap(nearest.yaw-this.yaw)*max(.41,cos(nearest.tilt)),nearest.tilt-this.tilt)
  compass.style.transform='rotate('+xy+'rad)'
  this.el('[data-less]').disabled=this.zoom<=1;this.el('[data-more]').disabled=this.zoom>=5
  wake()
 }
 guide(){
  if(!this.nearest||this.nextShot)return
  const p=this.nearest
  this.yaw=wrap(p.yaw-.105);this.tilt=clamp(p.tilt-.051,-.1,1.52)
  this.zoom=clamp(.71*p.dir.length()/p.w,1,4)
  this.frame()
  this.say('沿箭头微调，瞄准翼龙身体')
 }
 shoot(){
  if(this.nextShot||this.review)return
  const p=this.focus
  if(p==null)return this.say('还没对准，沿箭头转动镜头')
  if(p.quality<0)return this.say('再放大一点，等对焦圈变绿')
  this.nextShot={i:p.i,score:p.quality}
  this.keys.clear();this.drag=null
  this.host.wake()
 }
 captureFrame(){
  if(!this.nextShot||!this.openNow)return
  const {i,score:s}=this.nextShot
  this.nextShot=null
  const canvas=this.host.canvas
  const frame=document.createElement('canvas')
  frame.width=420;frame.height=314
  const ctx=frame.getContext('2d')
  const w=min(canvas.width,canvas.height*frame.width/frame.height)
  const h=w*frame.height/frame.width
  ctx.drawImage(canvas,(canvas.width-w)*.5,(canvas.height-h)*.5,w,h,0,0,frame.width,frame.height)
  const first=!this.has(i),before=this.progress
  if(!first&&this.photos[i].score>=s)return this.say('已收录，手记保留得分较高的照片')
  this.round?.add(i)
  if(!this.photos[i]||this.photos[i].score<s)this.photos[i]={score:s,src:frame.toDataURL('image/jpeg',.86)}
  try{localStorage.setItem(key,JSON.stringify(this.photos));this.temporary=false}catch{this.temporary=true}
  this.renderPhotos();this.frame()
  this.el('.lensFlash').animate([{opacity:.58},{opacity:0}],{duration:230})
  this.say(names[i]+'　'+s+' 分 · '+(first?'已收录':'已更新'))
  if(before<6&&this.progress===6){
   this.round=null
   this.host.emit('wings',{score:score(this.photos)})
   this.album(true)
  }
 }
 say(text,ms=2050){
  const t=this.el('.lensMessage')
  t.textContent=text;t.hidden=false
  clearTimeout(this.timer);this.timer=setTimeout(()=>t.hidden=true,ms)
 }
 album(open){
  this.review=open;this.keys.clear();this.drag=null
  this.el('.wingScrap').hidden=!open
  this.el('.lensWorld').hidden=open
  if(open){
   this.renderPhotos();this.el('[data-back]').focus({preventScroll:true})
  }else{this.pad.focus({preventScroll:true});this.frame()}
 }
 renderPhotos(){
  const n=this.found
  this.el('[data-count]').textContent=this.progress+' / 6'
  this.el('.wingMark').classList.toggle('faded',n<6)
  this.el('.wingGrid').innerHTML=names.map((name,i)=>{
   const p=this.photos[i]
   return '<figure>'+(p?'<img alt="'+name+'">':'<div>'+this.host.icon('photo')+'</div>')+'<figcaption><span>0'+(i+1)+'　'+name+'</span><b>'+(p?p.score+' 分':'待观察')+'</b></figcaption></figure>'
  }).join('')
  for(const [i,q]of Array.from(this.el('.wingGrid').children).entries())if(this.photos[i])q.querySelector('img').src=this.photos[i].src
  this.el('.wingBottom p').textContent=n===6?'六只集齐 · '+score(this.photos)+' 分':'已收录 '+n+' / 6 只'
  this.el('.wingWarn').textContent=this.temporary?'存储空间不足，请在离开前保存手记':''
  this.el('[data-export]').disabled=!n
  this.el('[data-back]').textContent=n===6&&!this.round?'再拍一轮':'继续观察'
 }
 async export(){
  const paper=document.createElement('canvas')
  paper.width=1428;paper.height=1032
  const ctx=paper.getContext('2d')
  ctx.fillStyle='#f4f0e7';ctx.fillRect(0,0,paper.width,paper.height)
  ctx.fillStyle='#213934';ctx.font='bold 48px serif';ctx.fillText('观翼手记',50,82)
  ctx.font='26px sans-serif';ctx.fillText('成都自然博物馆　/　中庭',1030,78)
  const data=this.photos.slice()
  for(const [i,p]of data.entries()){
   const x=50+(i%3)*454,y=132+Math.floor(i/3)*399
   ctx.fillStyle='#dbded3';ctx.fillRect(x,y,420,314)
   if(p){
    const img=new Image;img.src=p.src
    await img.decode()
    ctx.drawImage(img,x,y,420,314)
   }
   ctx.fillStyle='#244a41';ctx.fillText('0'+(i+1)+'　'+names[i],x+2,y+355)
   ctx.fillText(p?p.score+' 分':'待观察',x+325,y+355)
  }
  ctx.fillStyle='#7b3a28';ctx.fillText('蓉　/　成都 Online　　　　　　　　　　　　　　　　游戏内摄影　·　展陈为创作还原',50,985)
  const a=document.createElement('a')
  a.download='成都 Online · 观翼手记.jpg';a.href=paper.toDataURL('image/jpeg',.95)
  a.click()
 }
 close(){
  if(!this.openNow)return
  this.d.close();this.restore()
 }
 restore(){
  if(this.original==null)return
  const {camera,wake,keys}=this.host
  this.keys.clear();keys.clear();this.nextShot=null;this.drag=null;clearTimeout(this.timer)
  document.body.classList.remove('inScope')
  camera.fov=this.original;camera.updateProjectionMatrix();this.original=null
  if(this.foot.active)this.host.canvas.focus({preventScroll:true})
  this.foot.face();this.play.last=0;wake()
 }
}
