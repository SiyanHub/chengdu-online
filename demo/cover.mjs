const stages=SCENES
const $=id=>document.getElementById(id)
const cards=$('cards'),background=document.querySelector('.backdrop')
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const stories={
 jinli:'沿着灯笼逛一圈。走累了，进茶馆喝碗茶，试试三手川麻听牌。',
 town:'在洛带穿过客家民居的院子，登楼看檐下的灯火。',
 home:'穿过七一城市森林花园的门楼，抬头看树木从层层阳台探出来。',
 kuanzhai:'沿宽巷子去恺庐，拐进二号院的展厅，坐下来喝一碗茶。',
 daci:'从朱红山门走进古寺，再沿着太古里的石巷去看夜景。',
 east:'从 B15 检票进站，等动车停稳。选一个靠窗的位置，看城市掠过。',
 caotang:'沿着金色的银杏叶，从正门走过石桥，拾八句杜诗，回茅屋拓一方印。',
 nature:'到中庭的地形沙盘前，举起望远镜，拍下六只展翅的翼龙。',
 resblock24:'在路边坐进车里，绕街区开一圈，再去八栋的门廊走走。',
 resblockflamenco:'从小径走进红瓦洋房之间，在茶廊前坐下，等一杯盖碗茶。'
}
const count=n=>String(n).padStart(2,'0')
const link=(key,val)=>'play.html?district='+key+(val?'&'+val:'')+'&v='+GAME_VERSION
const hash=location.hash.slice(1)
let current=-1,seq=0
$('count').textContent='/ '+count(stages.length)
function show(index,save=true){
 const n=(index+stages.length)%stages.length
 if(current===n)return
 current=n
 const d=stages[n],ticket=++seq
 const next='./covers/'+d.id+'.jpg'
 if(!background.lastElementChild.src.endsWith('/covers/'+d.id+'.jpg')){
  const img=new Image()
  img.alt=''
  img.onload=async()=>{
   try{await img.decode()}catch{}
   if(ticket!==seq)return
   const previous=background.lastElementChild
   background.append(img)
   if(!reduced.matches)await img.animate([{opacity:0},{opacity:1}],{duration:370,easing:'ease-out'}).finished.catch(()=>{})
   previous.remove()
  }
  img.src=next
 }
 $('name').textContent=d.title
 $('where').textContent=d.place
 $('story').textContent=stories[d.id]||d.story
 $('pos').textContent=count(n+1)
 $('size').textContent='模型 '+(d.size/1000000).toFixed(1)+' MB'
 const start=d.id==='caotang'?'play=poems':d.id==='nature'?'play=wings':d.id==='east'?'play=rail':d.spot?'spot='+d.spot:''
 $('enter').href=link(d.id,start);$('map').href=link(d.id,'play=map')
 Array.from(cards.children).forEach((b,i)=>{
  b.setAttribute('aria-pressed',String(i===n))
  b.tabIndex=i===n?0:-1
 })
 const b=cards.children[n]
 if(b.offsetLeft-cards.scrollLeft<0||b.offsetLeft+b.offsetWidth>cards.scrollLeft+cards.clientWidth)
  cards.scrollTo({left:b.offsetLeft-(cards.clientWidth-b.offsetWidth)/2,behavior:reduced.matches?'instant':'smooth'})
 if(save)history.replaceState(null,'','#'+d.id)
}
for(const [i,d]of stages.entries()){
 const b=document.createElement('button')
 b.type='button';b.className='tile'
 const picture=new Image()
 picture.alt='';picture.src=d.photo
 const title=document.createElement('span');title.textContent=d.title
 b.append(picture,title)
 b.onclick=()=>show(i)
 cards.append(b)
}
$('previous').onclick=()=>show(current-1)
$('next').onclick=()=>show(current+1)
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'||e.key==='Home'||e.key==='End'){
  e.preventDefault()
  show(e.key==='Home'?0:e.key==='End'?stages.length-1:current+(e.key==='ArrowRight'?1:-1))
  if(cards.contains(e.target))cards.children[current].focus({preventScroll:true})
 }else if(!e.repeat&&e.key==='Enter'&&!e.target.closest('button,a'))$('enter').click()
})
show(Math.max(0,stages.findIndex(d=>d.id===hash)),false)
