const set=(el,t)=>{if(el.textContent!==t)el.textContent=t}
const clip=(v,a,b)=>Math.max(a,Math.min(v,b))
export class BusPanel{
 constructor(ride){
  this.ride=ride
  this.controls=new AbortController()
  const root=this.root=document.createElement('section')
  root.id='busRide'
  root.setAttribute('aria-label','1 路区间乘车')
  root.innerHTML=`
   <div class="busPanel glass">
    <div class="busBrief">
     <div class="busNumber"><b>1</b> 路</div>
     <div class="busHead"><small>游戏班次 · 往盐市口</small><strong aria-live="polite"></strong></div>
     <button class="busClose" type="button" title="结束乘车，返回上次停靠站  Esc" aria-label="结束乘车">×</button>
    </div>
    <div class="busLine"><i></i></div>
    <div class="busFoot"><span></span><b></b></div>
   </div>
   <div class="busActions glass">
    <button class="busCamera" type="button" title="切换视角  C"><kbd>C</kbd><span></span></button>
    <button class="busNext" type="button" title="继续乘坐  Enter">继续</button>
    <button class="busRate" type="button" title="游戏时间倍率">1×</button>
   </div>`
  document.body.appendChild(root)
  const get=q=>root.querySelector(q)
  this.heading=get('strong')
  this.line=get('.busLine i')
  this.text=get('.busFoot span')
  this.badge=get('.busFoot b')
  this.next=get('.busNext')
  this.camera=get('.busCamera')
  this.name=get('.busCamera span')
  this.rate=get('.busRate')
  const action=this.action=document.getElementById('useNearby')
  this.container=action.parentNode
  this.sibling=action.nextSibling
  this.camera.after(action)
  document.body.classList.add('busRide')
  get('.busClose').onclick=()=>ride.exit()
  this.next.onclick=()=>ride.resume()
  this.camera.onclick=()=>{ride.changeView();this.camera.blur()}
  this.rate.onclick=()=>{
   ride.rate=ride.rate===4?1:ride.rate*2
   this.rate.blur()
   ride.host.wake()
  }
  this.bind()
  this.update()
 }
 bind(){
  const r=this.ride,{canvas,wake}=r.host
  const add=(el,key,fn)=>el.addEventListener(key,fn,{signal:this.controls.signal,passive:false})
  // After a fast look gesture, mobile browsers can suppress the next
  // synthetic mouse click. Consume a short, single-finger button tap here
  // so exactly one action reaches the existing mouse/keyboard handler.
  add(this.root,'touchstart',e=>{
   const button=e.target.closest('button'),t=e.touches[0]
   this.tap=button&&e.touches.length===1?{button,x:t.clientX,y:t.clientY}:null
  })
  add(this.root,'touchcancel',()=>{this.tap=null})
  add(this.root,'touchend',e=>{
   const tap=this.tap,t=e.changedTouches[0]
   this.tap=null
   if(!tap||!t||e.touches.length||!e.cancelable)return
   e.preventDefault()
   if(Math.hypot(t.clientX-tap.x,t.clientY-tap.y)>15||tap.button.hidden)return
   if(tap.button.contains(document.elementFromPoint(t.clientX,t.clientY)))tap.button.click()
  })
  add(window,'keydown',e=>{
   if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.isComposing||document.querySelector('dialog[open]')||document.activeElement?.matches('input,textarea,select'))return
   if(e.code==='KeyC'){e.preventDefault();r.changeView()}
   if(e.code==='Enter'&&!document.activeElement?.matches('button')){e.preventDefault();r.resume()}
  })
  add(canvas,'pointerdown',e=>{
   if(this.drag||!r.seated||e.button===1)return
   this.drag={x:e.clientX,y:e.clientY,id:e.pointerId,sign:e.pointerType==='touch'||e.button===0?-1:1}
   try{canvas.setPointerCapture(e.pointerId)}catch{}
  })
  add(canvas,'pointermove',e=>{
   const d=this.drag
   if(!d||d.id!==e.pointerId)return
   const k=d.sign*1.84/Math.max(340,innerHeight)
   r.pan=clip(r.pan+(e.clientX-d.x)*k,-2.32,2.32)
   r.tilt=clip(r.tilt-(e.clientY-d.y)*k,-.92,.92)
   d.x=e.clientX;d.y=e.clientY
   wake()
  })
  for(const k of ['pointerup','pointercancel','lostpointercapture'])add(canvas,k,e=>{
   if(this.drag?.id===e.pointerId)this.drag=null
  })
  add(window,'blur',()=>{this.drag=null;r.host.keys.clear()})
  add(canvas,'wheel',e=>{
   if(!r.seated)return
   e.preventDefault()
   r.zoom=clip(r.zoom+e.deltaY*.028,-22,10)
   wake()
  })
 }
 update(){
  const r=this.ride
  set(this.heading,r.hint);set(this.text,r.detail)
  set(this.badge,r.ticket?'车票已收下':r.badge)
  set(this.name,['靠窗','车厢','跟车'][r.view])
  this.next.hidden=r.stage!=='dwell'||r.terminal
  this.camera.hidden=!r.seated
  this.rate.hidden=!r.seated
  set(this.rate,r.rate+'×')
  this.line.style.transform='scaleX('+r.progress.toFixed(4)+')'
 }
 dispose(){
  this.controls.abort()
  this.container.insertBefore(this.action,this.sibling?.isConnected?this.sibling:null)
  this.action.hidden=true
  this.root.remove()
  document.body.classList.remove('busRide')
 }
}
