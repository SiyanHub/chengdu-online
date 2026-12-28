import {Vector3} from 'three'
import {journeys} from './journeys.mjs'
import {Guidance,rides,metres,originKey} from './ride.mjs'
const $=id=>document.getElementById(id)
const storeName=document.documentElement.dataset.album||'chengdu.journal.v1'
const routeIndex=r=>[0,1,2].includes(Number(r))?Number(r):0
const distance=(j,x,n)=>Math.hypot(j.pose[0]-x,j.pose[1]-n)
const ready=()=>!document.querySelector('dialog[open]')&&!document.activeElement?.matches('input,textarea,select,[contenteditable=true]')
const stamp=(j)=>'<b class="inkSeal">'+j.mark+'</b>'
const image=j=>'/city/v2/journal/'+j.id+'.jpg'
const count=n=>('0'+n).slice(-2)
const title=(j,i)=>j.id==='drive'?rides[i].title:j.title
function load(){
 try{
  const v=JSON.parse(localStorage.getItem(storeName))
  return v&&typeof v==='object'&&!Array.isArray(v)?v:{}
 }catch{return {}}
}
const stampMetric=(record,key,max)=>Math.min(max,Math.max(0,Math.round(Number(record?.[key])||0)))
const special=id=>['rail','table','cab','wings','bus','poems'].includes(id)
const keyFor=(j,i)=>j.id==='drive'?'drive'+i:j.id
const icons=(h,n)=>'<i>'+h.icon(n)+'</i>'
// The stage picker is shared. City-only line and taxi data never reach
// the portable edition. Reuse the gallery pictures already in each build.
const arcade=typeof CHENGDU_ARCADE!=='undefined'&&CHENGDU_ARCADE
const photos=arcade?{rail:'east/3',table:'daci/2',wings:'nature/1',poems:'caotang/4'}:{rail:'75',table:'73',wings:'110',poems:'122'}
function tripArt(key){
 const shot=photos[key]
 return shot?'/city/v2/thumb/'+shot+'.jpg':'/city/v2/journal/'+key+'.jpg'
}
function sidePages(h,play,marks){
 const line=arcade?null:h.busJourney
 const cab=arcade?null:h.cabJourney
 const entries=[
  ['poems','草堂拾句','杜甫草堂','接诗与拓印',marks.poems?'已合卷':play.poems.count?play.poems.count+' / 8':''],
  ['wings','观翼手记','自然博物馆','拍摄六只翼龙',marks.wings?'最佳 '+stampMetric(marks.wings,'score',100)+' 分':''],
  ...(h.railJourney?[['rail','东站发车','成都东站','检票上动车',marks.rail?'已收车票':'']]:[]),
  ['table','盖碗听牌','街边茶馆','三手川麻',marks.table?'最佳 '+stampMetric(marks.table,'perfect',3)+' / 3':''],
  ...(cab?[['cab','的士接客','玉林东路','接送四单',marks.cab?'最佳 '+stampMetric(marks.cab,'score',100)+' 分':'']]:[]),
  ...(line?[['bus','搭乘 1 路','武侯祠','过桥到盐市口',marks.bus?'已收车票':'']]:[])
 ]
 const art=([key,name,place,action,stamp])=>'<button class="extraTrip" data-journey="'+key+'"><img src="'+tripArt(key)+'" alt=""><span><strong>'+name+'</strong><small>'+place+' · '+action+'</small></span>'+(stamp?'<b>'+stamp+'</b>':'')+icons(h,'arrow')+'</button>'
 return '<section class="dailyTrips"><h3>特别行程</h3><div id="sideTrips">'+entries.map(art).join('')+'</div></section>'
}
export class Journal{
 constructor(play){
  this.play=play
  this.host=play.host
  this.foot=play.foot
  this.stamps=load()
  this.dialog=$('journal')
  this.card=$('fieldTask')
  this.panel=$('journalPane')
  this.trigger=$('book')
  this.trigger.onclick=()=>this.open()
  this.dialog.addEventListener('click',e=>{
   const code=e.target.closest('button')?.dataset
   if(!code){
    if(e.target===this.dialog){
     const r=this.dialog.getBoundingClientRect()
     if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)this.close()
    }
    return
   }
   if('closeBook' in code)return this.close()
   if('backBook' in code)return this.menu()
   if(code.journey==='drive')return this.routes()
   if(code.journey)this.start(code.journey)
   if(code.route)this.start('drive',code.route)
  })
  this.dialog.addEventListener('close',()=>{this.host.keys.clear();this.host.wake();this.trigger.blur()})
  $('endQuest').onclick=()=>this.clear()
  $('retryQuest').onclick=()=>this.restart()
  $('advanceQuest').onclick=()=>this.advance()
  document.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||e.repeat||e.isComposing||e.code!=='KeyM')return
   if(this.dialog.open){e.preventDefault();this.close();return}
   if(!ready())return
   e.preventDefault();e.stopPropagation();this.open()
  })
  this.count()
 }
 get openNow(){return this.dialog.open}
 count(){
  let total=0
  for(const j of journeys){
   if(j.id==='drive'?rides.some((r,i)=>this.stamps['drive'+i]):this.stamps[j.id])total++
  }
  this.trigger.dataset.earned=String(total)
  this.trigger.setAttribute('aria-label','成都游记 · 已得 '+total+' 枚印章')
  $('bookTotal').textContent=total?total+' / '+journeys.length:''
  return total
 }
 open(){
  if(this.dialog.open)return
  const h=this.host
  h.cancel?.()
  this.foot.release()
  h.keys.clear();h.ctr.stop()
  if(this.play.drive.active){
   const d=this.play.drive
   d.sound.stop(false);d.panel.reset();d.chase.drag=null
  }
  this.menu()
  this.dialog.showModal()
  $('bookClose').focus({preventScroll:true})
 }
 close(){this.dialog.close()}
 menu(){
  const h=this.host
  const n=this.count()
  const progress=journeys.map((j,i)=>{
   const driven=j.id==='drive'
   const unlocked=driven?rides.filter((r,i)=>this.stamps['drive'+i]).length:this.stamps[j.id]
   const label=driven?'3 条路线':j.place
   return '<button class="leaf" data-journey="'+j.id+'"><span class="leafPic"><img src="'+image(j)+'" alt=""><span class="leafNum">'+count(i+1)+'</span>'+(unlocked?stamp(j):'')+'</span><span class="leafMeta">'+icons(h,j.icon)+'<strong>'+j.title+'</strong>'+icons(h,'arrow')+'</span><span class="leafPlace">'+label+'</span></button>'
  }).join('')
  $('journalName').textContent='成都游记'
  $('bookLead').textContent=n===journeys.length?'六枚印章已集齐，随时可以再逛一圈':'选一处出发，集齐六枚成都印章'
  $('bookCounter').innerHTML='<strong>'+n+'</strong> / '+journeys.length
  this.panel.innerHTML='<div class="journalSpread"><section class="dailyStamps"><h3>街头集章</h3><button type="button" class="jumpBonus">特别行程 '+icons(h,'down')+'</button><div id="journalGrid">'+progress+'</div></section>'+sidePages(h,this.play,this.stamps)+'</div>'
  this.panel.querySelector('.jumpBonus').onclick=()=>{
   const list=$('sideTrips')
   this.dialog.scrollTop+=list.getBoundingClientRect().top-this.dialog.getBoundingClientRect().top-this.dialog.querySelector('.bookHead').offsetHeight-41
   list.firstElementChild?.focus({preventScroll:true})
  }
  this.dialog.scrollTop=0
 }
 routes(){
  const h=this.host
  $('journalName').textContent=journeys[0].title
  $('bookLead').textContent='跟随路面箭头，在终点停稳一秒'
  $('bookCounter').innerHTML='<strong>'+rides.filter((r,i)=>this.stamps['drive'+i]).length+'</strong> / 3'
  this.panel.innerHTML='<div class="routeDetail"><div class="driveArt"><img src="'+image(journeys[0])+'" alt="'+journeys[0].place+'"><button data-back-book>'+icons(h,'left')+'全部游记</button></div><div id="driveRoutes">'+rides.map((r,i)=>{
   const record=this.stamps['drive'+i]
   const best=Number.isFinite(record?.seconds)?'个人最佳 '+Number(record.seconds).toFixed(1)+' 秒':r.name
   return '<button class="routeRow" data-route="'+i+'"><span class="routeBadge">'+(record?'✓':count(i+1))+'</span><span class="driveDesc"><strong>'+r.title+'</strong><small>'+best+'</small></span><b>'+metres(r)+' m</b>'+icons(h,'right')+'</button>'
  }).join('')+'</div></div>'
  this.dialog.scrollTop=0
  this.panel.querySelector('[data-route]').focus({preventScroll:true})
 }
 restart(){
  if(!this.active)return
  this.start(this.active.id,this.route)
  $('retryQuest').blur()
 }
 advance(){
  if(!this.active)return
  if(special(this.active.id))return this.open()
  if(this.active.id==='drive'&&this.route<2)return this.start('drive',this.route+1)
  const i=journeys.indexOf(this.active)
  for(let k=1;k<journeys.length;k++){
   const j=journeys[(i+k)%journeys.length]
   if(!this.stamps[keyFor(j,0)])return this.start(j.id)
  }
  this.open()
 }
 start(id,route=0){
  if(this.host.dispatchJourney?.(id,route))return true
  const corner=this.host.teaCorner||journeys[1]
  const j=id==='poems'&&this.host.poemPose?{
   id,mark:'诗',title:'草堂拾句',place:'杜甫草堂 · 正门',icon:'book',hour:'day',
   pose:this.host.poemPose,hint:'沿金叶走近正门',desc:'从正门走到书案，接八句杜诗',range:3
  }:id==='wings'&&this.host.wingPose?{
   id,mark:'翼',title:'观翼手记',place:'自然博物馆 · 地形沙盘',icon:'photo',hour:'day',
   pose:this.host.wingPose,hint:'在沙盘前举起望远镜',desc:'按 F 或点望远镜，收集六张照片',range:3.5
  }:id==='cab'?this.host.cabJourney:id==='rail'?this.host.railJourney:id==='bus'?this.host.busJourney:id==='table'?{
   id,mark:'牌',title:'盖碗听牌',place:corner.place,icon:'tea',hour:corner.hour,
   pose:corner.pose,hint:'在茶桌边坐下',desc:'喝一口茶，试试三手川麻',range:10
  }:journeys.find(q=>q.id===id)
  if(!j)return false
  const host=this.host
  this.close()
  host.cancel()
  if(this.foot.active)this.foot.stop(false)
  this.clear()
  document.body.classList.remove('clean')
  this.active=j;this.route=routeIndex(route)
  this.lamp=null;this.attempts=0;this.focus=false;this.delay=0;this.nextShot=false
  this.finished=false
  if(j.id==='drive'){
   const d=this.play.drive
   d.garage.moved.delete(originKey)
   d.blockedKey=null
   host.streets.key=''
  }
  $('goalName').textContent=title(j,this.route)
  $('questGlyph').innerHTML=icons(host,j.icon)
  this.card.hidden=false
  document.body.classList.add('journey')
  this.paint(j.hint,j.desc,0)
  host.setTime(j.hour)
  host.travel(j.pose,j.place)
  if(j.id==='cab')this.play.cab.start()
  host.wake()
  return true
 }
 clear(){
  if(this.active?.id==='bus'&&this.play.bus?.active)this.play.bus.exit()
  this.play.cab?.clear()
  this.play.poems?.close()
  this.guide?.remove();this.guide=null
  this.active=null;this.focus=false;this.nextShot=false;this.wish=false;this.recording=null
  this.finished=false;this.last=''
  this.card.hidden=true
  $('sightFrame').hidden=true
  $('questOutcome').hidden=true
  $('tripSave').hidden=true
  this.card.classList.remove('earned')
  document.body.classList.remove('journey','framing')
  if(this.preview)URL.revokeObjectURL(this.preview)
  this.preview=null
  $('tripSave').removeAttribute('href')
  $('tripImage').removeAttribute('src')
  this.play.last=0
  this.host.wake()
 }
 paint(hint,desc,value){
  const v=hint+'|'+desc
  if(this.last!==v){
   this.last=v
   $('goalStep').textContent=hint
   $('goalDesc').textContent=desc
  }
  const k=Math.round(value*1000)/1000
  if(this.paintValue!==k){$('goalBar').style.transform='scaleX('+k+')';this.paintValue=k}
 }
 complete(summary,record={}){
  const j=this.active
  if(!j||this.finished)return
  this.guide?.remove();this.guide=null
  this.finished=true;this.focus=false
  const key=keyFor(j,this.route),prior=this.stamps[key]
  const better=!prior||record.seconds>0&&record.seconds<prior.seconds
   ||j.id==='table'&&record.perfect>stampMetric(prior,'perfect',3)
   ||j.id==='wings'&&record.score>stampMetric(prior,'score',100)
   ||j.id==='cab'&&record.score>stampMetric(prior,'score',100)
  const best=better?record:prior
  this.stamps[key]={...best,count:Math.min(99999,(Number(prior?.count)||0)+1)}
  try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{this.host.flash('当前仅在本次游玩中保留记录')}
  const total=this.count()
  $('questGlyph').innerHTML=stamp(j)
  $('sightFrame').hidden=true
  document.body.classList.remove('framing')
  this.card.classList.add('earned')
  this.paint(better?(prior?'刷新纪录':'获得「'+j.mark+'」章'):'再次完成',summary,1)
  $('questOutcome').hidden=false
  if(special(j.id)){
   if(j.id==='rail')this.paint('收下成都东站车票',summary,1)
   if(j.id==='bus')this.paint(j.ticket,summary,1)
   $('advanceQuest').textContent='查看游记'
   $('totalSeals').textContent='番外'
   this.play.last=0;this.host.wake()
   return
  }
  $('advanceQuest').textContent=j.id==='drive'&&this.route<2?'下一条路线':total===journeys.length?'查看游记':'下一站'
  $('totalSeals').textContent=total+' / '+journeys.length
  this.play.last=0
  this.host.wake()
 }
 signal(type,info){
  if(type==='poems'&&info.count===8){
   if(this.active?.id==='poems'&&!this.finished)this.complete('八笺合卷 · 草堂拾句')
   else if(!this.stamps.poems){
    this.stamps.poems={count:1}
    try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{}
   }
   return
  }
  if(type==='wings'){
   const score=stampMetric(info,'score',100)
   if(this.active?.id==='wings'&&!this.finished)this.complete('六张照片 · 取景 '+score+' 分',{score})
   else{
    const old=this.stamps.wings
    this.stamps.wings={score:Math.max(score,stampMetric(old,'score',100)),count:Math.min(99999,stampMetric(old,'count',99999)+1)}
    try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{}
   }
   return
  }
  if(type==='table'){
   const {perfect}=info
   if(!perfect)return
   if(this.active?.id==='table'&&!this.finished)this.complete('三手听牌 · 最优 '+perfect+' / 3',{perfect})
   else{
    const old=this.stamps.table
    this.stamps.table={perfect:Math.max(perfect,Number(old?.perfect)||0),count:Math.min(99999,(Number(old?.count)||0)+1)}
    try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{}
   }
   return
  }
  if(type==='bus'&&info.phase==='arrive'&&info.first&&this.host.busJourney){
   if(this.active?.id==='bus'&&!this.finished)this.complete(info.from+' → '+info.stop)
   else{
    const count=Number(this.stamps.bus?.count)||0
    this.stamps.bus={count:Math.min(99999,count+1)}
    try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{}
    this.host.flash(this.host.busJourney.saved,2500)
   }
   return
  }
  if(type==='rail'&&info.phase==='arrive'&&this.host.railJourney){
   // A spontaneous trip from the departure hall also earns a ticket.
   if(this.active?.id==='rail'&&!this.finished)this.complete('成都东 · 03 车 · 靠窗')
   else{
    const count=Number(this.stamps.rail?.count)||0
    this.stamps.rail={count:Math.min(99999,count+1)}
    try{localStorage.setItem(storeName,JSON.stringify(this.stamps))}catch{}
    this.host.flash('成都东站车票已收入游记',3300)
   }
   return
  }
  const j=this.active
  if(!j||this.finished)return
  if(j.id==='drive'){
   if(type==='leaveCar'&&this.guide){
    this.paint('回到驾驶座','走近刚停下的车',this.guide.meter||0)
   }
   if(type==='enterCar'&&this.play.drive.car.key===originKey&&!this.guide&&distance(j,info.x,info.n)<j.range){
    this.guide=new Guidance(this.host,this.route)
   }
   return
  }
  if(type==='drive'||!Number.isFinite(info.x)||!Number.isFinite(info.n)||distance(j,info.x,info.n)>j.range)return
  const mode=this.play.life.mode
  if(j.id==='tea'){
   if(type==='sit'&&mode==='tea')this.paint('等茶香飘起来','稍坐片刻',.32)
   if(type==='tea')this.complete(j.place+' · 一杯盖碗茶')
  }
  if(j.id==='hoop'&&type==='shoot'){
   this.attempts++
   if(info.score===3)this.complete('三分命中 · 第 '+this.attempts+' 次出手',{attempts:this.attempts})
   else this.paint(info.score?'再退到三分线外':'再试一球',info.score?'刚才投进了两分球':'本次出手 '+this.attempts+' 次',.24)
  }
  if(j.id==='lamp'&&type==='lamp'){
   const at=[info.x,info.n]
   if(!info.on){this.lamp=at;this.paint('重新点亮这盏灯','同一个开关',.5)}
   else if(this.lamp&&Math.hypot(at[0]-this.lamp[0],at[1]-this.lamp[1])<.23)this.complete(j.place+' · 路灯已点亮')
  }
  if(j.id==='bench'&&type==='sit'&&mode==='sit'&&this.play.life.item.title==='公交候车亭'){
   this.delay=.001
  }
 }
 tick(dt){
  const j=this.active
  if(!j||this.finished)return
  if(j.id==='poems'){this.play.poems.tick();return}
  if(j.id==='cab'){this.play.cab.tick(dt);return}
  const d=this.play.drive,l=this.play.life
  if(j.id==='drive'){
   if(d.active&&this.guide&&d.car.key===originKey){
    const g=this.guide
    g.update(d,dt)
    if(g.complete){
     this.complete(Math.round(g.driven)+' m · '+g.seconds.toFixed(1)+' 秒',{seconds:g.seconds,driven:g.driven})
    }else this.paint(g.hint,g.desc,g.meter)
   }else if(d.active){
    this.paint('换到起点的车','点重试返回'+j.place,0)
    $('roadPin').hidden=true
   }else if(!this.guide)this.paint('上车出发',rides[this.route].name+' · '+metres(rides[this.route])+' m',0)
   return
  }
  const dist=distance(j,this.foot.eye.x,-this.foot.eye.z)
  if(j.id==='bus'){
   const ride=this.play.bus
   if(ride.active)this.paint(ride.hint,ride.detail,ride.progress)
   else this.paint(j.hint,dist>j.range?'距起点 '+Math.round(dist)+' m · 可点重试':j.desc,0)
   return
  }
  if(j.id==='rail'){
   if(!this.play.rail.active){
    if(dist>j.range)this.paint('回到 B15 检票口','距起点 '+Math.round(dist)+' m · 可点重试',0)
    else this.paint(j.hint,j.desc,0)
   }
   return
  }
  if(j.id==='wings'){
   const n=this.play.wings.progress
   if(!this.play.wings.probe())this.paint('回到地形沙盘前','距起点 '+Math.round(dist)+' m · 可点重试',n/6)
   else this.paint(n?'已拍 '+n+' / 6 张':j.hint,n?'按 F 继续观察或翻看手记':j.desc,n/6)
   return
  }
  if(j.id==='photo'){this.frame(dist);return}
  if(j.id==='table'){
   if(this.play.table.canPlay())this.paint('开始听牌挑战','按 T 或点下方的听牌挑战',.36)
   else if(l.mode==='tea'&&!l.rising)this.paint('先喝口茶','稍坐片刻，茶到就开牌',.32)
   else if(dist>j.range)this.paint('回到茶桌边','距茶座 '+Math.round(dist)+' m · 可点重试',0)
   else this.paint(j.hint,j.desc,0)
   return
  }
  if(dist>j.range){this.paint('返回'+j.place,'距起点 '+Math.round(dist)+' m · 可点重试',0);return}
  if(j.id==='bench'){
   if(this.delay&&l.active&&!l.rising&&l.mode==='sit'){
    this.delay+=dt
    this.paint('坐一会儿','在'+j.place+'等下一班车',Math.min(1,this.delay/3.25))
    if(this.delay>=3.25)this.complete(j.place+' · 候车亭小憩')
   }else{this.delay=0;this.paint(j.hint,j.desc,0)}
  }
  if(j.id==='tea'){
   if(l.mode==='tea'&&!l.rising)this.paint('品一口盖碗茶','慢慢享受这杯茶',Math.min(.98,l.elapsed/2.77))
   else this.paint(j.hint,j.desc,0)
  }
  if(j.id==='lamp'){
   this.paint(this.lamp?'重新点亮这盏灯':j.hint,this.lamp?'找到刚才的开关':j.desc,this.lamp ? .5 : 0)
  }
  if(j.id==='hoop'&&l.mode==='court'&&!l.shot)this.paint('指针对准绿色区','再按一次出手',.45)
 }
 frame(dist){
  const h=this.host
  const [x,n,lift]=this.active.focus
  const p=new Vector3(x,h.ht(x,n)+lift,-n).project(h.camera)
  const ok=Math.abs(p.x)<.66&&Math.abs(p.y)<.58&&p.z<1&&p.z>0&&dist<=this.active.range&&!this.play.drive.active&&!this.play.life.active
  const dark=document.body.dataset.hour==='night'
  const refining=h.photoReady===false
  if(!ok||!dark)this.wish=false
  const box=$('sightFrame')
  if(this.focus!==!!(ok&&dark))this.play.last=0
  this.focus=!!(ok&&dark)
  box.hidden=!!(this.play.drive.active||this.play.life.active)
  box.classList.toggle('locked',this.focus)
  document.body.classList.toggle('framing',!box.hidden)
  if(refining&&this.focus){
   this.paint(this.wish?'已按下快门':'准备夜景',this.wish?'灯光就绪后自动拍摄，转开视角可取消':'正在载入灯光和桥面细节',this.wish?.65:.4)
   return
  }
  if(this.wish&&this.focus){
   this.wish=false;this.nextShot=true;this.play.last=0;h.wake()
  }
  this.paint(this.focus?'拍下'+this.active.title:dark?'让桥拱入镜':'先切到夜景',this.focus?'取景就绪':dist>this.active.range?'回到江边取景点':'转动视角，对准廊桥',this.focus?.8:0)
 }
 probe(){
  if(this.active?.id==='photo'&&this.focus&&!this.nextShot&&!this.finished&&!this.recording){
   const label=this.wish?'取消拍摄':this.host.photoReady===false?'灯亮后拍照':'拍照'
   return {priority:true,label,title:this.active.place,distance:0}
  }
 }
 use(){
  if(!this.probe())return
  if(this.host.photoReady===false)this.wish=!this.wish
  else this.nextShot=true
  this.host.wake()
 }
 captureFrame(){
  if(!this.nextShot)return
  if(!this.focus||this.active?.id!=='photo'){this.nextShot=false;this.play.last=0;return}
  this.nextShot=false
  const mark=this.active,card=this.card,id=this.recording={}
  this.host.canvas.toBlob(blob=>{
   if(this.recording!==id)return
   this.recording=null;this.play.last=0
   if(this.active!==mark||this.finished||card.hidden)return
   if(!blob){this.host.flash('没有拍到画面，再试一次');return}
   const a=$('tripSave')
   this.preview=URL.createObjectURL(blob)
   a.href=this.preview
   a.download='成都游记-'+mark.place+'.jpg'
   $('tripImage').src=this.preview
   a.hidden=false
   this.complete(mark.place+' · 点击照片保存')
  },'image/jpeg',.968)
 }
}
