const lamp='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 4.5C11.1 8 11.1 16 13 19.5 19.5 19 22 16 22 12S19.5 5 13 4.5ZM8 5l-6 2M8 9l-6 2M8 13l-6 2M8 17l-6 2"/></svg>'
const view='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 9l2-4h10l2 4m-14 0h14l2 3v5H3v-5zM5 17v2m14-2v2M6 13h2m8 0h2"/></svg>'
const modes=['跟车','车头','高位','座舱']
const speaker='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M3 9h4l6-5v16l-6-5H3z"/><path class="quiet" d="M17 10l4.5 4.5M21.5 10L17 14.5"/><path class="loud" d="M16.5 8Q20 12 16.5 16M19.5 5Q25 12 19.5 19"/></svg>'
const horn='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><circle cx="5" cy="14" r="3.25"/><path d="M8 13c5.5 0 9.5-3 12-8v14c-2-3-6-4-12-4M16 5l-1-2m-3 6L9 7"/></svg>'
const text=(node,value)=>{if(node.textContent!==value)node.textContent=value}
export class DrivePanel{
 constructor(driver){
  const {icon}=driver.host
  const ui=this.root=document.createElement('section')
  ui.id='driveMode';ui.hidden=true
  ui.setAttribute('aria-label','汽车驾驶')
  ui.innerHTML=`
   <div class="carInstruments">
    <div class="carSound glass">
     <button type="button" id="driveSound" aria-pressed="false" title="开启车辆音效" aria-label="开启车辆音效">${speaker}<span>声音</span></button>
     <button type="button" id="driveHorn" title="鸣笛  J" aria-label="鸣笛" hidden>${horn}<kbd>J</kbd></button>
    </div>
    <div class="carRead">
     <strong>0</strong><span><b>D</b><small>km/h</small></span>
    </div>
    <div class="carScale"><i></i></div>
    <div class="carRoute"><span>成都</span><small>0 m</small></div>
   </div>
   <div class="carActions">
    <div class="carKeys"><kbd>W</kbd> 油门　<kbd>S</kbd> 刹车 / 倒车　<kbd>A D</kbd> 转向　<kbd>空格</kbd> 手刹</div>
    <div class="carSwitches glass">
     <button type="button" id="driveView" aria-label="切换驾驶视角" title="按 C 切换跟车、车头、高位和座舱">${view}<span>跟车</span><kbd>C</kbd></button>
     <button type="button" id="driveLamp" aria-label="开关车灯" title="开关车灯  L" aria-pressed="false">${lamp}<span>车灯</span><kbd>L</kbd></button>
    </div>
   </div>
   <div class="carTouch carDirection"><button aria-label="左转" data-pedal="KeyA">${icon('left')}</button><button aria-label="右转" data-pedal="KeyD">${icon('right')}</button></div>
   <div class="carTouch carPedals"><button aria-label="刹车，长按倒车" data-pedal="KeyS">刹车<small>长按倒车</small></button><button data-pedal="KeyW">油门</button></div>
   <div class="carTouch carHold"><button data-pedal="Space">手刹</button></div>
  `
  document.body.appendChild(ui)
  const el=q=>ui.querySelector(q)
  this.digits=el('.carRead strong');this.gear=el('.carRead b')
  this.road=el('.carRoute span');this.trip=el('.carRoute small')
  this.bar=el('.carScale i');this.view=el('#driveView span')
  this.lamp=el('#driveLamp');this.lamp.onclick=()=>driver.lamp()
  this.audio=el('#driveSound');this.siren=el('#driveHorn')
  this.audio.onclick=()=>{driver.sound.toggle();driver.reframe();this.audio.blur()}
  this.siren.onclick=()=>{driver.horn();this.siren.blur()}
  el('#driveView').onclick=()=>driver.cycle()
  this.pointers=new Map()
  for(const button of ui.querySelectorAll('[data-pedal]')){
   const release=e=>{
    if(this.pointers.delete(e.pointerId))this.highlight()
   }
   button.addEventListener('pointerdown',e=>{
    if(!driver.active)return
    e.preventDefault()
    button.setPointerCapture(e.pointerId)
    this.pointers.set(e.pointerId,button)
    this.highlight()
   })
   button.addEventListener('pointermove',e=>{
    if(!this.pointers.has(e.pointerId))return
    const over=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-pedal]')
    this.pointers.set(e.pointerId,over||null)
    this.highlight()
   })
   for(const type of ['lostpointercapture','pointerup','pointercancel'])button.addEventListener(type,release)
   button.addEventListener('contextmenu',e=>e.preventDefault())
  }
 }
 highlight(){
  const held=new Set(this.pointers.values())
  for(const b of this.root.querySelectorAll('[data-pedal]'))b.classList.toggle('held',held.has(b))
 }
 pressed(code){
  for(const b of this.pointers.values())if(b?.dataset.pedal===code)return true
  return false
 }
 reset(){
  this.pointers.clear()
  this.highlight()
 }
 update(d){
  const v=d.car.speed,kmh=Math.round(Math.abs(v)*3.6)
  text(this.digits,String(kmh));text(this.gear,d.hand&&!kmh?'P':v<-.04?'R':'D')
  text(this.road,d.road||'成都')
  text(this.trip,d.trip<999.5?Math.round(d.trip)+' m':(d.trip/1000).toFixed(2)+' km')
  text(this.view,modes[d.mode])
  if(this.root.dataset.view!==String(d.mode))this.root.dataset.view=String(d.mode)
  const facing=d.mode===3&&Math.abs(d.chase.x)<.37&&d.chase.y<.25
  if(this.root.classList.contains('facingDash')!==facing)this.root.classList.toggle('facingDash',facing)
  if(this.audio.getAttribute('aria-pressed')!==String(d.sound.enabled)){
   this.audio.setAttribute('aria-pressed',String(d.sound.enabled))
   this.audio.title=d.sound.enabled?'关闭车辆音效':'开启车辆音效'
   this.audio.setAttribute('aria-label',this.audio.title)
   this.siren.hidden=!d.sound.enabled
  }
  if(this.lamp.getAttribute('aria-pressed')!==String(d.on))this.lamp.setAttribute('aria-pressed',String(d.on))
  this.bar.style.transform='scaleX('+Math.max(.013,kmh/120)+')'
 }
}
