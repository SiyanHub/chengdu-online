import {tile,chrysanthemum} from './teaArt.mjs'
import {deal,title,suits} from './teaHands.mjs'

const $=id=>document.getElementById(id)
const store='cd.tea.three.v1'
const filled=n=>Array.from({length:3},(_,i)=>'<b class="'+(i<n?'hit':'')+'">和</b>').join('')
const showWaits=o=>{
 if(!o?.score)return '<span class="teaNothing">这手还没听牌</span>'
 return o.waits.map(t=>'<span class="teaWait" aria-label="'+title(t.id)+' '+t.count+' 张">'+tile(t.id)+'<b>×'+t.count+'</b></span>').join('')
}
const readBest=()=>{
 try{
  const v=JSON.parse(localStorage.getItem(store))
  if(Number.isInteger(v?.perfect)&&v.perfect>=0&&v.perfect<=3&&Number.isInteger(v?.total)&&v.total>=0&&v.total<=324)return v
 }catch{}
 return null
}
const copy=['先试一手','再斟一碗','收官这手']
export class TeaTable{
 constructor(play){
  this.play=play
  this.host=play.host
  this.best=readBest()
  const icon=this.host.icon
  const open=this.openButton=document.createElement('button')
  open.id='teaPlay'
  open.hidden=true
  open.className='glass'
  open.innerHTML='<kbd>T</kbd><span>听牌挑战</span>'+icon('right')
  open.onclick=()=>this.open()
  $('walkMode').append(open)
  const d=this.dialog=document.createElement('dialog')
  d.id='teaTable'
  d.setAttribute('aria-labelledby','teaTitle')
  d.innerHTML=`<div class="teaCloth">
   <div class="teaTop">
    <div><i>蓉</i><h2 id="teaTitle">盖碗听牌</h2></div>
    <nav><button data-rule aria-label="玩法说明" aria-expanded="false">${icon('info')}<span>玩法</span></button>
    <button data-close-tea aria-label="回到茶座" title="退出牌桌  Esc">${icon('x')}</button></nav>
   </div>
   <section class="teaExplain" hidden>
    <h3>哪一打，能等到更多牌？</h3>
    <p>万、筒、条各有一到九，每种牌四张。这手已定缺，被标记的花色不能用于和牌。</p>
    <p>从手里的 14 张牌打出一张。剩下 13 张，若再摸一张就能和，叫作听牌。</p>
    <div class="teaExample">${[18,19,20].map(tile).join('')}<span>顺子</span>${[11,11,11].map(tile).join('')}<span>刻子</span>${[4,4].map(tile).join('')}<span>对子</span></div>
    <p>凑齐四组顺子或刻子，加一对将牌即可和牌。七对也能和，四张相同的牌可当两对。</p>
    <p>例如手里有两张三筒，还能摸到的三筒就只剩两张。刚打出的牌不会回牌墙。每手选中可和张数最多的打法，就印一枚「和」。三手中至少命中一次即可收进游记。</p>
    <button data-go-back>继续这手</button>
   </section>
   <div class="teaBody">
    <div class="teaFlower">${chrysanthemum}</div>
    <div class="teaProgress"><b data-seq></b><span data-round></span><span data-void></span></div>
    <div class="teaQuestion" aria-live="polite"><h3></h3><p></p></div>
    <div class="teaRack" role="group" aria-label="手牌，选一张打出"></div>
    <div class="teaResult" aria-live="polite"></div>
    <div class="teaActions"><div class="teaStamps"></div><button data-play></button></div>
   </div>
  </div>`
  document.body.append(d)
  this.pick=q=>d.querySelector(q)
  this.pick('[data-close-tea]').onclick=()=>this.close()
  this.pick('[data-rule]').onclick=()=>this.rule(!this.explaining)
  this.pick('[data-go-back]').onclick=()=>this.rule(false)
  this.rack=this.pick('.teaRack')
  this.result=this.pick('.teaResult')
  this.action=this.pick('[data-play]')
  this.action.onclick=()=>this.advance()
  this.rack.onclick=e=>{
   const i=e.target.closest('[data-ix]')?.dataset.ix
   if(i!==undefined)this.select(Number(i))
  }
  d.addEventListener('close',()=>{
   this.openButton.blur()
   this.host.keys.clear();this.host.wake()
   this.play.last=0
  })
  d.addEventListener('cancel',e=>{
   if(this.explaining){e.preventDefault();this.rule(false)}
  })
  d.addEventListener('keydown',e=>{
   e.stopPropagation()
   if(e.repeat||this.explaining||e.ctrlKey||e.metaKey||e.altKey)return
   const index=this.selected??0
   const isTile=!!e.target.closest('[data-ix]')
   if(e.code==='ArrowLeft'||e.code==='ArrowRight'||e.code==='Home'||e.code==='End'){
    if(this.final)return
    e.preventDefault()
    this.select(e.code==='Home'?0:e.code==='End'?13:this.selected===null?0:(index+(e.code==='ArrowLeft'?13:1))%14,true)
   }else if((e.key==='Enter'||e.key===' ')&&(isTile||e.target===d)){
    e.preventDefault()
    if(!this.action.disabled)this.advance()
    else this.select(index,true)
   }
  })
  document.addEventListener('keydown',e=>{
   if(e.code!=='KeyT'||e.isComposing||e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.target.closest('input,textarea')||document.querySelector('dialog[open]')||open.hidden)return
   e.preventDefault();e.stopPropagation();this.open()
  })
 }
 get openNow(){return this.dialog.open}
 canPlay(){
  const {life,foot}=this.play
  return foot.active&&!foot.pending&&life.active&&life.mode==='tea'&&life.drank&&!life.rising
 }
 update(){
  const show=this.canPlay()&&!document.body.classList.contains('clean')
  this.openButton.hidden=!show
  document.body.classList.toggle('atTea',!!show)
 }
 reset(){
  if(this.dialog.open)this.close()
  this.session=null
  this.openButton.hidden=true
  document.body.classList.remove('atTea')
 }
 rule(show){
  this.explaining=show
  this.pick('.teaExplain').hidden=!show
  this.pick('.teaBody').hidden=show
  this.pick('[data-rule]').setAttribute('aria-expanded',show)
  this.dialog.scrollTop=0
  if(show)this.pick('[data-go-back]').focus({preventScroll:true})
  else this.focus()
 }
 close(){this.dialog.close()}
 open(){
  if(!this.canPlay()||document.querySelector('dialog[open]'))return
  this.host.cancel()
  this.play.foot.release()
  const seat=this.play.life.item
  this.dialog.showModal()
  if(this.session!==seat||this.final){
   this.session=seat;this.fresh()
  }
  this.rule(false)
 }
 fresh(){
  const seed=new Uint32Array(1)
  globalThis.crypto.getRandomValues(seed)
  this.seed=seed[0]
  this.turns=[]
  this.round()
 }
 focus(){
  const b=this.action.disabled?this.rack.children[this.selected??0]:this.action
  b?.focus({preventScroll:true})
 }
 round(){
  const k=this.turns.length
  this.q=deal(this.seed,k,this.host.engine())
  this.final=this.review=false
  this.selected=null
  this.pick('[data-seq]').textContent='0'+(k+1)+' / 03'
  this.pick('[data-round]').textContent=copy[k]
  this.pick('[data-void]').textContent='定缺 · '+suits[this.q.missing]
  this.pick('.teaBody').classList.remove('teaFinal','teaReview')
  this.setHeading('这手打哪张？','选一张打出，尽量多留能和的牌')
  this.rack.innerHTML=this.q.hand.map((id,i)=>'<button type="button" data-ix="'+i+'" title="'+title(id)+'" aria-label="'+title(id)+'" aria-pressed="false" tabindex="'+(i?-1:0)+'">'+tile(id)+'</button>').join('')
  this.action.disabled=true;this.action.textContent='选一张牌'
  this.result.innerHTML='<span class="teaSoft">按手里看得见的牌计数，同一种牌共四张</span>'
  this.stamps()
  this.dialog.scrollTop=0
 }
 setHeading(main,detail){
  this.pick('.teaQuestion h3').textContent=main
  this.pick('.teaQuestion p').textContent=detail
 }
 stamps(){
  this.perfect=this.turns.filter(t=>t.hit).length
  this.pick('.teaStamps').innerHTML=filled(this.perfect)+'<span>最优 '+this.perfect+' / 3</span>'
 }
 select(i,keyboard=false){
  if(this.final||!this.rack.children[i])return
  this.selected=i
  for(const [j,b]of Array.from(this.rack.children).entries()){
   b.setAttribute('aria-pressed',j===i)
   b.tabIndex=j===i?0:-1
  }
  if(keyboard)this.rack.children[i].focus({preventScroll:true})
  const id=this.q.hand[i]
  if(this.review)this.inspect(id)
  else{
   this.action.disabled=false
   this.action.textContent='打出'+title(id)
  }
 }
 inspect(id){
  const row=this.q.results.find(r=>r.discard===id)
  this.result.innerHTML='<div class="teaWaitSet"><strong>打'+title(id)+'<small>可和 '+row.score+' 张</small></strong><div>'+showWaits(row)+'</div></div>'
 }
 advance(){
  if(this.final){
   this.fresh();this.focus();return
  }
  if(this.review){
   if(this.turns.length===3)this.summary()
   else this.round()
   this.focus()
   return
  }
  if(this.selected===null)return
  this.review=true
  this.pick('.teaBody').classList.add('teaReview')
  const q=this.q,id=q.hand[this.selected],row=q.results.find(r=>r.discard===id),hit=row.score===q.max
  this.turns.push({hit,score:row.score,max:q.max})
  const winners=q.best.map(r=>title(r.discard)).join('或')
  this.stamps()
  this.setHeading(hit?'好牌！能和 '+q.max+' 张':row.score?'这手能和 '+row.score+' 张':'这手还没听',
   (hit?'已经是最优打法':'打'+winners+'可和 '+q.max+' 张')+' · 点牌比较其他打法')
  for(const [i,b]of Array.from(this.rack.children).entries()){
   b.classList.toggle('teaWin',q.best.some(r=>r.discard===q.hand[i]))
   b.classList.toggle('teaDiscard',this.selected===i)
  }
  this.inspect(id)
  this.action.textContent=this.turns.length===3?'看成绩':'下一手'
  if(this.turns.length===3)this.record()
  this.focus()
 }
 record(){
  const perfect=this.perfect,total=this.turns.reduce((n,v)=>n+v.score,0)
  const better=!this.best||perfect>this.best.perfect||perfect===this.best.perfect&&total>this.best.total
  if(better){
   this.best={perfect,total}
   try{localStorage.setItem(store,JSON.stringify(this.best))}catch{}
  }
  this.host.emit('table',{perfect,total})
 }
 summary(){
  const n=this.perfect
  this.pick('.teaBody').classList.add('teaFinal')
  this.final=true
  this.pick('[data-seq]').textContent='03 / 03'
  this.pick('[data-round]').textContent='茶局小结'
  this.pick('[data-void]').textContent='最佳 '+this.best.perfect+' / 3'
  this.setHeading(n===3?'三手全中':n?'收到一枚「牌」章':'再来一碗茶？',n?'印章已收进成都游记，关掉牌桌就能回到茶座':'至少选中一次最优打法，就能把印章带走')
  this.rack.innerHTML=''
  this.result.innerHTML=this.turns.map((r,i)=>'<div class="teaScore'+(r.hit?' teaHit':'')+'"><span>第'+('一二三'[i])+'手</span><strong>'+r.score+' <small>/ '+r.max+' 张</small></strong><b>'+(r.hit?'和':'–')+'</b></div>').join('')
  this.action.textContent='再来三手'
  this.dialog.scrollTop=0
 }
}
