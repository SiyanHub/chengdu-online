import {DriveMap,metres} from './driveMap.mjs'
import {DriveEntry} from './driveEntry.mjs'
import {CabInset} from './cabInset.mjs'
import {WalkBearing} from './walkBearing.mjs'

const icons={
 straight:'M12 21V3m-7 7 7-7 7 7',
 right:'M7 21v-8q0-5 5-5h9M15 2l6 6-6 6',
 left:'M17 21v-8q0-5-5-5H3m6-6L3 8l6 6',
 slightRight:'M6 21v-6q0-1 2-3l9-9m-9 0h9v9',
 slightLeft:'M18 21v-6q0-1-2-3L7 3h9M7 3v9',
 uturn:'M18 21V9a6 6 0 0 0-12 0v8m-5-5 5 5 5-5',
 finish:'M5 22V3m0 1c5-5 9 5 16 0v10c-7 5-11-5-16 0',
 heart:'M20.7 5.3a5.45 5.45 0 0 0-7.7 0L12 6.4l-1.1-1.1a5.45 5.45 0 0 0-7.7 7.7l8.8 8.2 8.7-8.2a5.45 5.45 0 0 0 0-7.7Z'
}
const graphic=k=>'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons[k]+'"/></svg>'
const name={straight:'直行',left:'左转',right:'右转',slightLeft:'向左前方',slightRight:'向右前方',uturn:'掉头',finish:'到达'}
function put(el,t){
 if(el.textContent!==t)el.textContent=t
}
const same=(p,q)=>!!(p&&q&&Math.hypot(p.x-q.x,p.n-q.n)<.48&&Math.abs((p.deck||0)-(q.deck||0))<1)
const allowedIcon=new Set(['pin','road','house','detail','store','tea','car','rail'])
const storage='cd.drive.stops.v1'
function snapshot({x,n,title,id,sub,deck,icon}){
 return {x,n,title,id,sub,deck,icon}
}
function recover(inside){
 const data={saved:[],recent:[]}
 try{
  const raw=JSON.parse(localStorage.getItem(storage))
  for(const key of Object.keys(data)){
   if(!Array.isArray(raw?.[key]))continue
   data[key]=raw[key].filter(p=>p&&[p.x,p.n].every(Number.isFinite)&&typeof p.title==='string'&&p.title.length<=150&&inside(p)).slice(0,60).map(snapshot)
  }
 }catch{}
 return data
}
export class DriveGuide{
 constructor(play,index){
  this.play=play
  this.host=play.host
  this.drive=play.drive
  this.nav=play.navigator
  this.index=index
  this.serial=this.attempt=0
  this.stops=recover(index.inside)
  const {icon}=this.host
  const dialog=this.dialog=document.createElement('dialog')
  dialog.id='driveGuide'
  dialog.setAttribute('aria-labelledby','driveGuideTitle')
  dialog.innerHTML=`
   <div class="guideWrap">
    <div class="guidePlace">
     <div class="guideHeading"><h2 id="driveGuideTitle">开车去哪儿</h2><button type="button" data-dismiss title="关闭导航地图  Esc" aria-label="关闭导航地图">${icon('x')}</button></div>
     <div class="guideFind">
      ${icon('search')}
      <input type="search" inputmode="search" autocomplete="off" maxlength="96" placeholder="搜索地点、街道或建筑" aria-label="搜索目的地" spellcheck="false" aria-controls="driveResults">
      <button type="button" data-empty hidden title="清空" aria-label="清空搜索">${icon('x')}</button>
     </div>
    </div>
    <section class="guideOptions">
     <div class="guideTabs" role="group" aria-label="地点分组">
      <button data-tab="nearby" aria-pressed="true">附近</button>
      <button data-tab="saved" aria-pressed="false">收藏</button>
      <button data-tab="recent" aria-pressed="false">最近</button>
     </div>
     <div id="driveResults" aria-label="目的地列表"></div>
    </section>
    <div class="guideView">
     <canvas tabindex="0" aria-label="游戏路网。用方向键移动地图，加减号缩放，回车选中中心点"></canvas>
     <div class="guideRose" aria-hidden="true"><span>北</span><i></i></div>
     <div class="guideZoom">
      <button data-center title="回到车辆" aria-label="回到车辆">${icon('center')}</button>
      <button data-fit title="显示起终点" aria-label="显示起终点" hidden>${icon('fit')}</button>
      <button data-scale="up" title="放大" aria-label="放大">${icon('plus')}</button>
      <button data-scale="down" title="缩小" aria-label="缩小">${icon('minus')}</button>
     </div>
     <span class="driveBar"></span>
     <span class="guideCredits">© OpenStreetMap 贡献者 · 仅供游戏</span>
     <div class="mapWait" role="status" hidden></div>
    </div>
    <div class="guideTo">
     <div class="guidePick" aria-live="polite">
      <i>${icon('pin')}</i><div><strong>在地图上选一个位置</strong><small>也可从左侧列表选择目的地</small></div>
      <button data-save hidden aria-label="收藏目的地" title="收藏目的地">${graphic('heart')}</button>
     </div>
     <div class="guideNote" role="status" hidden></div>
     <div class="guideCommit">
      <button data-stop hidden>结束导航</button>
      <button data-begin disabled>${icon('nav')}<span>开始导航</span></button>
     </div>
    </div>
   </div>`
  document.body.append(dialog)
  const el=this.el=q=>dialog.querySelector(q)
  this.map=new DriveMap(el('.guideView'),this)
  this.entry=new DriveEntry(this)
  this.input=el('input')
  this.results=el('#driveResults')
  this.trigger=document.createElement('button')
  const chip=this.trigger
  chip.id='driveNav'
  chip.title='打开导航地图  N'
  chip.setAttribute('aria-label','打开导航地图')
  chip.setAttribute('aria-haspopup','dialog')
  chip.innerHTML=icon('map')+'<span>导航</span><kbd>N</kbd>'
  this.drive.panel.root.querySelector('.carSwitches').prepend(chip)
  const hud=this.hud=document.createElement('div')
  hud.hidden=true;hud.id='driveTurn'
  hud.innerHTML=`<button class="guideDetail" aria-label="查看导航地图"><i></i><span><b></b><small></small></span></button><button data-end title="结束导航" aria-label="结束导航">${icon('x')}</button><em></em>`
  this.drive.panel.root.append(hud)
  this.turnIcon=hud.querySelector('i')
  this.turnTop=hud.querySelector('b')
  this.turnBottom=hud.querySelector('small')
  this.line=hud.querySelector('em')
  this.inset=new CabInset(this)
  this.bearing=new WalkBearing(this)
  this.input.addEventListener('input',e=>{if(!e.isComposing)this.search()})
  this.input.addEventListener('compositionend',()=>this.search())
  this.input.addEventListener('keydown',e=>{
   if(e.isComposing)return
   if(e.key==='ArrowDown'||e.key==='Enter'){
    e.preventDefault()
    if(e.key==='Enter')this.results.querySelector('button')?.click()
    else this.results.querySelector('button')?.focus()
   }
  })
  this.results.addEventListener('keydown',e=>{
   if(e.key==='ArrowDown'||e.key==='ArrowUp'){
    e.preventDefault()
    if(e.key==='ArrowDown')e.target.nextElementSibling?.focus()
    else (e.target.previousElementSibling||this.input).focus()
   }
  })
  for(const b of dialog.querySelectorAll('[data-tab]')){
   b.onclick=()=>{
    this.tab=b.dataset.tab;this.input.value='';this.search()
   }
  }
  chip.onclick=hud.querySelector('.guideDetail').onclick=()=>this.open()
  hud.querySelector('[data-end]').onclick=()=>this.stop()
  el('[data-dismiss]').onclick=()=>this.close()
  el('[data-empty]').onclick=()=>{
   this.input.value='';this.search();this.input.focus()
  }
  el('[data-save]').onclick=()=>this.star()
  el('[data-begin]').onclick=()=>this.start()
  el('[data-stop]').onclick=()=>{this.stop();this.close()}
  dialog.addEventListener('cancel',e=>{e.preventDefault();this.close()})
  dialog.addEventListener('click',e=>{
   if(e.target!==dialog)return
   const r=dialog.getBoundingClientRect()
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)this.close()
  })
  document.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.altKey||e.metaKey||e.isComposing||e.repeat||e.code!=='KeyN')return
   if(e.target.closest?.('input,textarea,select,[contenteditable=true]'))return
   if(!this.openNow&&document.querySelector('dialog[open]'))return
   e.preventDefault();e.stopPropagation()
   if(this.openNow)this.close()
   else this.open()
  })
 }
 get car(){return this.drive.car||this.entry.origin}
 get openNow(){return this.dialog.open}
 inside(point){return this.index.inside(point)}
 same(){return same(this.nav.target,this.selected)}
 distance(p){return Math.hypot(p.x-this.car.x,p.n+this.car.z)}
 open(){
  if(this.openNow||this.play.rail?.active||this.play.foot.pending||document.querySelector('dialog[open]'))return
  this.entry.open()
  this.host.cancel()
  this.play.foot.release()
  this.drive.panel.reset()
  this.drive.chase.drag=null
  this.drive.sound.stop(false)
  this.input.value=''
  this.tab='nearby'
  this.selected=this.drive.active?this.nav.target||null:this.bearing.point||null
  this.dialog.showModal()
  this.el('[data-dismiss]').focus({preventScroll:true})
  this.map.open(this.selected)
  this.map.job?.then(()=>{if(this.openNow)this.show()})
  this.show()
  this.search()
  this.host.wake()
 }
 remember(p){
  this.stops.recent=[snapshot(p),...this.stops.recent.filter(a=>!same(a,p))].slice(0,14)
  this.store()
 }
 close(){
  if(!this.openNow)return
  if(this.computing){
   this.attempt++
   this.nav.clear()
   this.computing=false
  }
  this.dialog.close()
  this.serial++
  this.trigger.blur()
  this.host.keys.clear()
  this.host.wake()
  this.tick()
 }
 stop(){
  this.attempt++
  this.computing=false
  this.nav.clear()
  this.tick()
  this.host.wake()
 }
 store(){
  try{
   localStorage.setItem(storage,JSON.stringify(this.stops))
  }catch{
   this.notice('当前设备无法保存，记录只在本次游玩中有效')
  }
 }
 star(){
  if(!this.selected||this.computing)return
  const p=this.selected,list=this.stops.saved,was=this.starred()
  this.stops.saved=was?list.filter(a=>!same(a,p)):[snapshot(p),...list].slice(0,60)
  this.show()
  this.store()
  if(this.tab==='saved')this.search()
 }
 starred(){return this.stops.saved.some(a=>same(this.selected,a))}
 async search(){
  const id=++this.serial
  const query=this.input.value.trim(),tab=this.tab
  const {el,results:root}=this
  el('[data-empty]').hidden=!this.input.value
  for(const b of this.dialog.querySelectorAll('[data-tab]')){
   b.setAttribute('aria-pressed',String(!query&&b.dataset.tab===tab))
  }
  root.replaceChildren()
  const empty=t=>{
   const p=document.createElement('p')
   p.textContent=t;root.replaceChildren(p)
  }
  try{
   const {x,z}=this.car
   const list=query?await this.index.search(query,x,-z):tab==='nearby'?await this.index.nearby(this.car):this.stops[tab]
   if(!this.openNow||id!==this.serial)return
   if(!list.length){
    empty(query?'没找到这个地点，试试街道名或点选地图':tab==='saved'?'选中一个地点，点爱心收藏':tab==='recent'?'这里会保留最近去过的目的地':'点选地图，选择你的目的地')
    return
   }
   const frag=document.createDocumentFragment()
   for(const p of list){
    const b=document.createElement('button')
    b.className='guideResult'
    b.innerHTML='<i></i><span><b></b><small></small></span><em></em>'
    const i=b.querySelector('i')
    if(Number.isInteger(p.id)&&this.index.entries.some(a=>a.id===p.id)){
     const im=new Image()
     im.alt='';im.loading='lazy';im.src='/city/v2/thumb/'+p.id+'.jpg'
     im.onerror=()=>{i.innerHTML=this.host.icon('pin')}
     i.append(im)
    }else i.innerHTML=this.host.icon(allowedIcon.has(p.icon)?p.icon:'pin')
    b.querySelector('b').textContent=p.title
    b.querySelector('small').textContent=p.sub||'自选位置'
    b.querySelector('em').textContent=metres(this.distance(p))
    b.setAttribute('aria-pressed',String(same(this.selected,p)))
    b.onclick=()=>this.choose(p)
    b.stopPoint=p
    frag.append(b)
   }
   root.append(frag);root.scrollTop=0;root.scrollLeft=0
  }catch{
   if(id===this.serial)empty('搜索暂时不可用，仍可点选地图')
  }
 }
 choose(item,fit=true){
  if(this.computing||!this.openNow||!this.inside(item))return
  this.input.blur()
  this.selected=item
  this.map.note('')
  if(fit)this.map.fit(item,this.same())
  else this.map.draw()
  this.show()
  for(const b of this.results.querySelectorAll('button'))b.setAttribute('aria-pressed',String(same(b.stopPoint,item)))
 }
 notice(s){
  const el=this.el('.guideNote')
  el.textContent=s;el.hidden=!s
 }
 show(){
  const {selected:p,el,nav}=this,state=nav.state
  const on=this.same()&&nav.active&&state?.status!=='arrived'
  const save=el('[data-save]'),begin=el('[data-begin]')
  el('.guidePick strong').textContent=p?.title||'在地图上选一个位置'
  el('.guidePick small').textContent=!p?'或在列表中选择目的地':on&&nav.route.length?
   '还需行驶 '+metres(state.remaining)+(state.offset>15?' · 距落点 '+metres(state.offset):''):
   '直线 '+metres(this.distance(p))+(p.deck>2.5?' · 高架路段':'')
  save.hidden=!p
  save.setAttribute('aria-pressed',String(this.starred()))
  save.title=this.starred()?'取消收藏':'收藏目的地'
  save.setAttribute('aria-label',save.title)
  el('[data-stop]').hidden=!state||state.status==='error'||this.computing
  el('[data-begin] span').textContent=this.computing?'正在规划':on?'继续导航':'开始导航'
  begin.disabled=!p||this.computing
  this.notice(this.same()&&state?.status==='error'?state.message:this.play.trip.active?'开始导航将退出当前游记任务，保留已得印章':'')
  this.entry.show()
  this.bearing.show()
 }
 async start(){
  const {nav,selected:p}=this
  if(!p||this.computing||!this.openNow)return
  if(this.entry.choosing)return this.entry.enter(true)
  if(this.same()&&nav.active&&nav.state.status!=='arrived'){this.close();return}
  const ticket=++this.attempt
  this.computing=true
  this.show()
  const ok=await nav.start(p)
  if(ticket!==this.attempt)return
  this.computing=false
  if(!this.drive.active||!this.openNow)return
  if(!ok){
   this.show()
   this.notice(nav.state?.message||'请重新选择一个位置')
   this.map.draw()
   return
  }
  if(this.play.trip.active)this.play.trip.clear()
  this.remember(p)
  this.close()
  if(nav.state?.offset>24)this.host.flash(nav.state.message,3600)
 }
 tick(){
  this.entry.tick()
  this.bearing.tick()
  const {nav,drive,hud}=this
  const st=nav.state
  if(!drive.active||!st){
   if(!hud.hidden){hud.hidden=true;this.trigger.removeAttribute('aria-pressed')}
   return
  }
  if(hud.hidden){hud.hidden=false;this.trigger.setAttribute('aria-pressed','true')}
  this.inset.tick()
  const ongoing=st.status==='driving',arrived=st.status==='arrived'
  let icon=st.turn||'straight',top,bottom
  if(ongoing){
   const distance=st.distance
   const end=icon==='finish'
   const act=end?'到达':name[icon]
   if(distance>310){
    icon='straight'
    top='直行 '+metres(distance)
    bottom=(end?st.title:st.nextRoad||act)+' · 剩 '+metres(st.remaining)
   }else{
    top=(distance<4.5?(end?'即将':'现在'):metres(distance)+' 后')+' '+act
    bottom=(end?st.title:st.nextRoad||st.road||st.title)+' · 剩 '+metres(st.remaining)
   }
  }else{
   top=arrived?'已到达':st.status==='error'?'无法规划':st.message
   bottom=arrived?(st.offset>15?'距 '+st.title+' 约 '+metres(st.offset):st.title):st.status==='error'?st.message:st.title
  }
  if(this.turn!==icon){
   this.turn=icon
   this.turnIcon.innerHTML=graphic(icon)
  }
  put(this.turnTop,top)
  put(this.turnBottom,bottom)
  if(hud.dataset.status!==st.status)hud.dataset.status=st.status
  const ratio=arrived?1:st.total?Math.round((1-st.remaining/st.total)*1000)*.001:0
  if(this.ratio!==ratio){
   this.ratio=ratio
   this.line.style.transform='scaleX('+ratio+')'
  }
 }
}
