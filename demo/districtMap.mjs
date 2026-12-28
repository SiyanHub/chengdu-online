import {boardAtRoad} from '../viewer/next/streetCar.mjs'
import {DistrictCanvas,sceneDistance,shortName} from './districtCanvas.mjs'
import {thumbnail} from './trips.mjs'
const {min,max,sin,cos,PI,hypot,atan2,abs}=Math
const deg=180/PI
const $=id=>document.getElementById(id)

function typeOf(title){
 if(/茶/.test(title))return 'tea'
 if(/球/.test(title))return 'ball'
 if(/路边|南街/.test(title))return 'car'
 if(/站台|检票|车站|铁道/.test(title))return 'rail'
 if(/广场|院|门|寺|巷|楼|廊|馆/.test(title))return 'site'
 return 'pin'
}
const iconButton=(label,id,icon,text='')=>{
 const b=document.createElement('button')
 b.type='button';b.id=id;b.title=label;b.setAttribute('aria-label',label)
 b.innerHTML=icon+(text?'<span>'+text+'</span>':'')
 return b
}

export class StageMap{
 constructor(cfg){
  Object.assign(this,cfg)
  const {host,title,play,spots}=cfg,{icon}=host
  const open=()=>this.open()
  const button=this.button=iconButton('打开街区地图  N','stageMap',icon('pin'),'地图')
  button.className='glass';button.setAttribute('aria-haspopup','dialog')
  button.onclick=open
  $('episode').after(button)
  const choose=iconButton('从地图选择落点','stagePlan',icon('map'),'地图')
  choose.onclick=open;$('cancelDrop').before(choose)
  const car=iconButton('打开街区地图  N','stageRoute',icon('map'),'地图')
  car.onclick=open;play.drive.panel.root.querySelector('.carSwitches').prepend(car)
  const modal=this.modal=document.createElement('dialog')
  modal.id='districtGuide';modal.setAttribute('aria-labelledby','stageTitle')
  modal.innerHTML=`
   <div class="stageGrid">
    <div class="stageHeading">
     <div><h2 id="stageTitle">${title}</h2><span>街区地图</span></div>
     <button id="stageClose" aria-label="收起地图" title="收起地图  N">${icon('x')}</button>
    </div>
    <div class="stageMapPanel">
     <canvas tabindex="0" aria-label="选落点。按方向键平移，加减键缩放，回车选择中心点"></canvas>
     <div id="stageLoading" role="status">正在绘制街区</div>
     <div class="stageZoom">
      <button title="街区全图" aria-label="街区全图" id="stageHome">${icon('fit')}</button>
      <button title="回到当前位置" aria-label="回到当前位置" id="stageHere">${icon('center')}</button>
      <button title="放大" aria-label="放大" id="stagePlus">${icon('plus')}</button>
      <button title="缩小" aria-label="缩小" id="stageMinus">${icon('minus')}</button>
     </div>
     <span class="stageCompass" aria-hidden="true">${icon('nav')}<b>北</b></span>
    </div>
    <div class="stageChoices" role="group" aria-label="可落脚的位置"></div>
    <div class="stageConfirm">
     <div class="stagePin"><i>${icon('pin')}</i><strong id="stageWhere"></strong><b id="stageRange"></b></div>
     <div class="stageHint"><p id="stageNote" aria-live="polite"></p><button id="stageSwap" hidden></button></div>
     <div class="stageButtons">
      <button id="stageGo">${icon('foot')}在此步行</button>
      <button id="stageCar">${icon('car')}上车出发</button>
     </div>
    </div>
   </div>`
  document.body.append(modal)
  this.cards=spots.map((s,i)=>{
   const b=document.createElement('button')
   b.type='button';b.dataset.stop=i;b.title=s[0];b.setAttribute('aria-pressed','false')
   b.innerHTML='<b>'+(i+1)+'</b><span class="stageThumb"></span><span class="stageName">'+shortName(s[0])+'</span>'+icon(typeOf(s[0]))
   b.querySelector('.stageThumb').style.backgroundImage=thumbnail(host.district,i)
   b.onclick=()=>this.select(i,true)
   modal.querySelector('.stageChoices').append(b)
   return b
  })
  this.map=new DistrictCanvas(modal.querySelector('canvas'),this)
  $('stageClose').onclick=()=>modal.close()
  $('stageHere').onclick=()=>{
   const q=this.here()
   if(q)this.map.center(q.x,q.n,true)
   else this.map.fit()
  }
  $('stageHome').onclick=()=>this.map.fit()
  $('stagePlus').onclick=()=>this.map.zoom(1.5)
  $('stageMinus').onclick=()=>this.map.zoom(1/1.5)
  $('stageGo').onclick=()=>this.enter(false)
  $('stageSwap').onclick=()=>this.swap()
  $('stageCar').onclick=()=>this.enter(true)
  document.addEventListener('keydown',e=>{
   if(e.code!=='KeyN'||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||e.repeat||e.target.closest('input,textarea,select'))return
   e.preventDefault();e.stopPropagation()
   if(this.visible)modal.close()
   else this.open()
  })
  modal.addEventListener('click',e=>{
   if(e.target!==modal)return
   const r=modal.getBoundingClientRect()
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()
  })
  modal.addEventListener('close',()=>{
   host.keys.clear();this.map.touches.clear();this.map.canvas.classList.remove('dragging')
   host.wake();button.blur();car.blur();choose.blur()
  })
 }
 get visible(){return this.modal.open}
 here(){
  const {foot,aim,ctr}=this.host,d=this.play.drive
  if(d.active)return {x:d.car.x,n:-d.car.z,yaw:atan2(d.car.u,-d.car.v)}
  if(foot.active)return {x:foot.eye.x,n:-foot.eye.z,yaw:foot.yaw}
  return {x:aim.x,n:-aim.z,yaw:-ctr.bearing}
 }
 open(){
  if(document.querySelector('dialog[open]'))return
  const {host,play}=this,d=play.drive
  host.cancel();host.foot.release()
  if(d.active){d.panel.reset();d.chase.drag=null;d.sound.stop(false)}
  this.modal.showModal()
  $('stageClose').focus({preventScroll:true})
  if(this.map.base)this.map.fit()
  const current=this.here()
  let choice=host.foot.active?-1:this.pose()
  if(choice<0){
   const [x,n]=[current.x,current.n]
   const nearest=this.nearest(x,n)
   if(nearest.dist<14||play.rail?.active)choice=nearest.index
  }
  if(choice>=0)this.select(choice,false)
  else this.choose({index:-1,title:'当前位置',pose:[current.x,current.n,current.yaw*deg,3.5,host.foot.active?host.foot.floor-host.ht(current.x,current.n):undefined,68]})
  $('stageLoading').hidden=!!this.map.paper
  requestAnimationFrame(()=>{
   if(!this.visible)return
   try{
    this.map.prepare()
    $('stageLoading').hidden=true
    if(choice<0&&!host.foot.active)this.dropAt(current.x,current.n)
   }catch(error){
    $('stageLoading').textContent='可从地点列表选择落脚位置'
    this.modal.dataset.fallback='1'
    console.warn('Map preview unavailable',error)
   }
  })
 }
 nearest(x,n){
  let dist=Infinity,index=0
  for(let i=0;i<this.spots.length;i++){
   const [u,v]=this.spots[i][4]
   const d=hypot(u-x,v-n)
   if(d<dist){dist=d;index=i}
  }
  return {index,dist}
 }
 select(index,center){
  const s=this.spots[index]
  if(!s){if(index===-1&&this.choice?.index===-1)this.map.center(...this.choice.pose.slice(0,2),true);return}
  const [x,n]=s[4]
  this.choose({index,title:s[0],pose:s[4].slice()})
  const off=this.map.x(x)<12||this.map.z(-n)<16||this.map.x(x)>this.map.w-18||this.map.z(-n)>this.map.h-18
  if(center||off)this.map.center(x,n,true)
 }
 swap(){
  const {pin,other}=this.choice
  if(pin&&other)this.dropAt(pin[0],pin[1],other.name)
 }
 dropAt(x,n,street){
  const {host,map}=this
  if(!map.paper)return
  const here=this.here()
  const at=map.paper.sample(x,n)
  if(!at){
   $('stageNote').textContent='请点街区内的道路、院落或编号'
   return
  }
  const site=this.nearest(x,n)
  const road=host.wayfinding.closest(x,n,here.yaw,26,street)
  const pin=[x,n]
  let title='自选位置',tip='',chosenRoad=null,height=at.y-host.ht(x,n),yaw=here.yaw
  if(road&&(at.road||road.distance<road.width*.5+1.6)){
   title=road.name;yaw=road.axis;chosenRoad=road
   const sign=(x-road.x)*cos(yaw)-(n-road.n)*sin(yaw)<0?-1:1
   const side=sign*(road.width*.5+(host.district==='east'?-1.22:1.31))
   x=road.x+cos(yaw)*side;n=road.n-sin(yaw)*side
   // Displacing the walker to a curb must not switch the driver's street at a junction.
   height=road.deck??.12
   tip=host.district==='east'?'沿道路外侧落地':'沿路边落地'
  }else if(host.district==='jinli'&&host.foot.mask.water(x,-n)){
   if(abs(x-162)<15)return this.select(8,false)
   const west=abs(x-65),east=abs(x-251),north=abs(n-125),south=abs(n-45)
   const bank=min(west,east,north,south)
   if(bank===west){x=63.3;yaw=PI/2}
   else if(bank===east){x=252.6;yaw=-PI/2}
   else if(bank===north){n=126.8;yaw=PI}
   else{n=43.4;yaw=0}
   title='河岸步道';height=.08;tip='水面不可站立，已移至最近的岸边'
  }else if(host.district==='east'&&(host.foot.mask.water(x,-n)||at.obstacle||at.type===9&&at.y>18)){
   return this.select(site.index,false)
  }else if(at.obstacle){
   if(site.dist<21)return this.select(site.index,false)
   let p
   for(let d=1.8;!p&&d<=48;d+=1){
    const N=ceilSteps(d)
    for(let i=0;i<N;i++){
     const a=2*PI*i/N,u=x+sin(a)*d,v=n+cos(a)*d
     const q=map.paper.sample(u,v)
     if(q&&!q.obstacle&&!q.road&&q.type!==10&&abs(q.y-host.ht(u,v))<2.2){p=q;break}
    }
   }
   if(!p)return this.select(site.index,false)
   title='建筑旁';tip='已在附近选择空地'
   yaw=atan2(x-p.x,n-p.n);x=p.x;n=p.n;height=p.y-host.ht(x,n)
  }else if(site.dist<5)return this.select(site.index,false)
  this.choose({index:-1,title,pose:[x,n,yaw*deg,3.3,height,innerWidth<innerHeight?74:68],tip,road:chosenRoad,pin})
 }
 choose(choice){
  const {host,play}=this
  const [x,n,bearing]=choice.pose
  const road=choice.road||host.wayfinding.closest(x,n,bearing/deg,1900)
  if(road)road.deck??=host.district==='jinli'?.117:.1
  choice.road=road
  if(choice.pin&&road){
   const [u,v]=choice.pin
   for(const e of host.wayfinding.edges){
    if(e.name===road.name)continue
    const other=host.wayfinding.closest(u,v,bearing/deg,9,e.name)
    if(!other||other.distance>other.width*.5+1.42)continue
    choice.other=other;break
   }
  }
  const swap=$('stageSwap')
  swap.hidden=!choice.other
  swap.textContent=choice.other?'换到'+choice.other.name:''
  this.choice=choice
  const at=this.here(),dist=hypot(x-at.x,n-at.n)
  for(const [i,b] of this.cards.entries())b.setAttribute('aria-pressed',i===choice.index?'true':'false')
  if(choice.index>=0)this.cards[choice.index].scrollIntoView({block:'nearest',inline:'nearest'})
  $('stageWhere').textContent=choice.title
  $('stageRange').textContent=dist<2?'当前位置':sceneDistance(dist)
  $('stageCar').disabled=!road
  const name=road?road.name+(road.distance>9?' · '+sceneDistance(road.distance):''):'附近无可用道路'
  const tip=play.trip.active?'换位置会结束当前任务':choice.tip
  $('stageNote').textContent=(tip?tip+'。':'')+(road?'上车点在':'')+name
  this.map.draw()
 }
 enter(driving){
  const {choice:p,host}=this
  if(!p||!this.visible||driving&&!p.road)return
  const r=p.road
  const pose=driving?[r.x,r.n,r.axis*deg,3.5,r.deck,68]:p.pose
  this.modal.close();host.cancel()
  document.body.classList.remove('clean')
  host.travel(pose,driving?r.name:p.title)
  this.pending=driving?r:null
  host.wake()
 }
 finish(){
  const {host,play,pending:r}=this
  if(!r||host.foot.pending)return
  this.pending=null
  if(!host.foot.active||play.drive.active||play.trip.active||play.rail?.active||play.life.active)return
  this.lastBoarded=boardAtRoad(play,r,host.ht)
  host.wake()
 }
}
const ceilSteps=d=>Math.ceil(3.8*d)
