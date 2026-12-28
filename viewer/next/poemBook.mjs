import {SealPaper,choices,N} from './poemTrail.mjs'
import {numbers,picture,paper,printScroll,seal,shadeSeal} from './poemArt.mjs'

function fill(el,words){
 el.textContent=words
 return el
}
export class PoemBook{
 constructor(game){
  this.game=game
  const host=game.host
  this.host=host
  const d=this.dialog=document.createElement('dialog')
  d.id='poemBook';d.setAttribute('aria-label','草堂拾句')
  d.innerHTML=`<div class="poemWindow">
   <button type="button" class="poemClose" aria-label="合上诗笺">${host.icon('x')}</button>
   <section class="poemLeft">
    <div class="poemGarden"><img alt="游戏中的杜甫草堂茅屋"></div>
    <div class="poemCaption">浣花溪畔<i></i>成都</div>
    <div class="poemHeading">草堂拾句</div>
    <div class="poemDots"></div>
   </section>
   <section class="poemPage"></section>
   <div class="poemPrint"></div>
  </div>`
  document.body.append(d)
  this.el=s=>d.querySelector(s)
  this.img=this.el('.poemGarden img')
  this.img.src=picture
  this.page=this.el('.poemPage')
  this.proof=this.el('.poemPrint')
  this.el('.poemClose').onclick=()=>this.close()
  d.oncancel=e=>{e.preventDefault();this.close()}
  d.onkeydown=e=>this.key(e)
  d.oncontextmenu=e=>e.preventDefault()
  d.onclick=e=>{
   if(e.target!==d)return
   const r=d.getBoundingClientRect()
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)this.close()
  }
  d.addEventListener('close',()=>{if(!d.open)this.restore()})
  this.serial=0;this.first=0
 }
 get open(){return this.dialog.open}
 get stamp(){return this.art||(this.art=seal())}
 get trail(){return this.game.trail}
 show(q){
  if(this.open)return
  this.host.keys?.clear();this.host.foot.release()
  this.original=true;this.q=q
  this.dialog.showModal()
  if(q.id==='desk'&&this.game.all||this.game.canRead(q)){
   if(this.game.sealed)this.print()
   else this.rub()
  }else if(this.game.has(q))this.solved(true)
  else this.quiz()
 }
 view(mode,markup){
  const d=this.dialog,imprint=mode==='print'
  this.serial++;this.mode=mode;this.drag=null;this.primary=null;this.buttons=[]
  d.dataset.page=mode
  if(imprint){this.proof.innerHTML=markup;this.page.replaceChildren()}
  else{this.page.innerHTML=markup;this.proof.replaceChildren()}
  const dots=this.el('.poemDots')
  dots.replaceChildren()
  for(const s of this.trail.stops){
   const b=document.createElement('i')
   b.className=this.game.has(s)?'picked':s.i===this.q.i?'now':''
   dots.appendChild(b)
  }
  dots.setAttribute('aria-label','已拾 '+this.game.count+' 句')
  d.scrollTop=0
 }
 key(e){
  if(!this.open||e.isComposing||e.metaKey||e.ctrlKey||e.altKey)return
  if(e.code==='Tab')return
  e.stopPropagation()
  if(e.code==='Escape'){e.preventDefault();this.close();return}
  if(e.repeat){e.preventDefault();return}
  if(this.mode==='quiz'){
   const n=Number(e.key)
   if(n>=1&&n<=3&&Number.isInteger(n)){
    e.preventDefault();this.buttons[n-1]?.click();return
   }
   if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){
    const b=this.buttons.filter(s=>!s.disabled)
    const k=b.indexOf(document.activeElement)
    const dir=e.code==='ArrowUp'||e.code==='ArrowLeft'?-1:1
    e.preventDefault();b[(k+dir+b.length)%b.length]?.focus({preventScroll:true});return
   }
  }
  if(e.code==='KeyF'&&this.primary){
   e.preventDefault();this.primary.click();return
  }
  if(e.code==='KeyF')e.preventDefault()
 }
 focus(b){b.focus({preventScroll:true})}
 header(){
  const q=this.q
  fill(this.el('.poemNumber'),'第'+numbers[q.i]+'笺　/　'+q.name)
  fill(this.el('h2'),q.title)
  fill(this.el('.poemFirst'),q.first+'，')
 }
 hint(text){fill(this.el('.poemNote'),text)}
 quiz(){
  const q=this.q
  this.view('quiz',`<div class="poemNumber"></div><h2></h2><p class="poemFirst"></p>
    <div class="poemOptions" role="group" aria-label="接下句"></div>
    <div class="poemNote" role="status">选出下一句，或按数字键 1 至 3</div>`)
  this.header()
  const set=choices(this.trail.stops,q,Math.floor(Math.random()*4294967296))
  const box=this.el('.poemOptions')
  this.attempts=0
  for(const [i,option]of set.entries()){
   const b=document.createElement('button')
   b.type='button'
   b.innerHTML='<kbd>'+(i+1)+'</kbd><span></span>'
   fill(b.lastElementChild,option.last)
   b.onclick=()=>{
    if(!this.open||this.mode!=='quiz'||b.disabled)return
    if(q.id===option.id){
     this.game.take(q)
     this.solved(false)
    }else{
     b.disabled=true
     this.hint(++this.attempts===1?'这一句出自《'+option.title+'》，再试一次':'再看一眼剩下的那句')
     const next=this.buttons.find(x=>!x.disabled)
     if(next)this.focus(next)
    }
   }
   box.appendChild(b);this.buttons.push(b)
  }
  this.focus(this.buttons[0])
 }
 solved(review){
  this.view('solved',`<div class="poemNumber"></div><h2></h2><div class="poemLines">
    <p class="poemFirst"></p><p class="poemLast"></p><div class="poemAuthor">唐　杜甫</div>
    </div><div class="poemNote" role="status"></div><button class="poemOk" type="button"></button>`)
  this.header()
  fill(this.el('.poemLast'),this.q.last+this.q.verse.slice(-1))
  const game=this.game,finish=game.all&&this.q.id==='desk'
  this.hint(game.ephemeral?'仅在这次游玩中保留进度':finish?'八笺已齐，可以落印了':(review?'已收录':'收入诗笺')+'　'+game.count+' / 8'+(game.all?'　到茅屋书案落印':''))
  const next=this.primary=this.el('.poemOk')
  const label=finish?(game.sealed?'翻开长卷':'在书案拓印'):review?'合上诗笺':'继续漫步'
  next.innerHTML=label+' '+this.host.icon('arrow')
  next.onclick=()=>finish?(game.sealed?this.print():this.rub()):this.close()
  this.focus(next)
 }
 rub(){
  this.view('rub',`<div class="poemNumber">茅屋书案　/　八笺集齐</div>
    <h2>拓一方印</h2><p class="poemLead">在印面上来回涂抹，让朱印显现。</p>
    <canvas id="poemStamp" width="480" height="480" aria-label="涂抹印面，也可以用下面的按钮拓印"></canvas>
    <div class="poemNote" role="status"></div><button class="poemOk" type="button">轻按拓印</button>`)
  const pad=this.el('#poemStamp'),brush=this.brush||(this.brush=new SealPaper(this.host.engine?.()))
  this.first=this.serial
  const update=(progress=brush.count/(N*N))=>{
   if(!this.open||this.mode!=='rub'||this.serial!==this.first)return
   const ok=progress>=.76
   shadeSeal(pad,this.stamp,brush,ok)
   this.hint(ok?'朱印已成':'已拓 '+Math.floor(progress*100)+'%')
   if(ok){
    this.mode='pressed'
    this.game.finish()
    this.drag=null
    const b=this.primary
    b.textContent='展开长卷'
    b.onclick=()=>this.print()
    this.focus(b)
   }
  }
  const place=e=>{
   const r=pad.getBoundingClientRect()
   return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height].map(t=>Math.min(1.15,Math.max(-.15,t)))
  }
  pad.onpointerdown=e=>{
   if(this.drag||e.button!==0||this.mode!=='rub')return
   e.preventDefault()
   const p=place(e)
   pad.setPointerCapture(e.pointerId);this.drag={id:e.pointerId,p}
   update(brush.sweep(p,p))
  }
  const swipe=e=>{
   if(this.drag?.id!==e.pointerId||this.mode!=='rub')return
   e.preventDefault()
   const point=place(e),prior=this.drag.p
   this.drag.p=point
   update(brush.sweep(prior,point))
  }
  pad.onpointermove=swipe
  pad.onpointerup=e=>{swipe(e);if(e.pointerId===this.drag?.id)this.drag=null}
  pad.onpointercancel=pad.onlostpointercapture=e=>{if(e.pointerId===this.drag?.id)this.drag=null}
  const b=this.primary=this.el('.poemOk')
  let line=0
  b.onclick=()=>{
   if(this.mode!=='rub')return
   const y=[.16,.5,.84][line++%3]
   update(brush.sweep([.01,y],[.99,y]))
  }
  this.focus(b);update()
 }
 async print(){
  this.view('print',`<div class="poemPrintBar"><strong>草堂拾句</strong><span>八笺合卷</span><button class="poemZoom" type="button" aria-pressed="false">放大</button></div>
    <div class="poemPreview"></div><div class="poemFinish">
    <div class="poemNote" role="status">正在装裱…</div>
    <button class="poemOk" disabled type="button">${this.host.icon('download')}保存长卷</button>
    <button class="poemRepeat" type="button" title="保留长卷，再从正门出发">再走一遍</button>
    <button class="poemBack" type="button">回到草堂</button></div>`)
  const show=this.serial
  const close=this.el('.poemBack')
  const save=this.el('.poemOk')
  close.onclick=()=>this.close()
  this.el('.poemRepeat').onclick=()=>this.game.replay()
  this.primary=close
  this.focus(close)
  const page=paper(2048,1320)
  page.setAttribute('aria-label','成都杜甫草堂八句诗笺')
  const display=this.el('.poemPreview')
  display.append(page)
  const zoom=this.el('.poemZoom')
  let drag=null
  const toggle=()=>{
   const on=display.classList.toggle('magnify')
   zoom.setAttribute('aria-pressed',String(on))
   zoom.textContent=on?'还原':'放大'
   display.scrollLeft=display.scrollWidth-display.clientWidth
   display.scrollTop=on?display.scrollHeight-display.clientHeight:0
   if(!save.disabled)this.hint(on?'拖动长卷细读':'长卷已完成　·　2048 × 1320')
  }
  zoom.onclick=toggle
  display.onpointerdown=e=>{
   if(e.button!==0||drag)return
   e.preventDefault()
   display.setPointerCapture(e.pointerId)
   drag={id:e.pointerId,x:e.clientX,y:e.clientY,s:display.scrollLeft,t:display.scrollTop,moved:false}
  }
  display.onpointermove=e=>{
   if(drag?.id!==e.pointerId)return
   const x=drag.x-e.clientX,y=drag.y-e.clientY
   if(Math.hypot(x,y)>4)drag.moved=true
   if(drag.moved){
    display.scrollLeft=drag.s+x;display.scrollTop=drag.t+y
   }
  }
  display.onpointerup=e=>{
   if(drag?.id!==e.pointerId)return
   if(!drag.moved)toggle()
   drag=null
  }
  display.onpointercancel=display.onlostpointercapture=e=>{if(drag?.id===e.pointerId)drag=null}
  display.tabIndex=0
  display.setAttribute('aria-label','诗笺预览，放大后可拖动或按方向键细读')
  // Lazy glyph subsets need to be ready before text is drawn to JPEG.
  const lines=this.trail.stops.map(v=>v.verse+v.title+v.name).join('')+'草堂拾句成都杜甫唐诗选蓉城漫游'
  await Promise.race([Promise.allSettled([this.img.decode(),document.fonts.load('650 36px "Noto Serif SC Variable"',lines)]),new Promise(res=>setTimeout(res,2400))])
  if(!this.open||this.serial!==show)return
  printScroll(page,this.trail,this.img,this.stamp)
  save.disabled=false
  this.hint(this.game.ephemeral?'进度仅保留到退出，请先保存诗笺':'长卷已完成　·　2048 × 1320')
  save.onclick=()=>{
   const a=document.createElement('a')
   a.href=page.toDataURL('image/jpeg',.95)
   a.download='成都 Online · 草堂拾句.jpg'
   a.click()
  }
 }
 close(){
  if(this.open){this.dialog.close();this.restore()}
 }
 restore(){
  if(!this.original)return
  this.original=false;this.serial++;this.drag=null;this.primary=null
  this.proof.replaceChildren()
  this.host.keys?.clear()
  if(this.host.foot.active)this.host.canvas.focus({preventScroll:true})
  this.game.play.last=0
  this.host.wake()
 }
}
