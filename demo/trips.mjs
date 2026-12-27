// Scene switches use the local game URL. Each new scene owns its renderer,
// collision lists and vehicle fleet. The album survives across the scenes.
const titles=[
 ['jinli','灯下锦里','锦里、武侯祠、安顺廊桥','逛灯市 · 驾车挑战',0,'灯'],
 ['town','客家老街','洛带古镇','进院登楼 · 灯笼夜景',4,'院'],
 ['home','空中花园','新都 · 七一城市森林花园','空中庭院 · 茶台听牌',2,'林'],
 ['kuanzhai','宽巷慢行','宽窄巷子','穿过院门 · 逛展喝茶',0,'巷'],
 ['daci','寺里寺外','大慈寺与太古里','古寺庭院 · 石巷街铺',0,'寺'],
 ['east','东站发车','成都东站','检票登车 · 车窗夜景',3,'旅']
]
export const thumbnail=(key,n)=>{
 const file=key==='jinli'?n+'.jpg':key+'/'+n+'.jpg'
 return STAGE_THUMBS.includes(file)?'url("/city/v2/thumb/'+file+'")':'none'
}
const $=id=>document.getElementById(id)
const storage='chengdu.stages.v1'
export function mountTrips({host,id,title,visit}){
 const {icon}=host
 let seen=new Set()
 try{
  const old=JSON.parse(localStorage.getItem(storage))
  if(Array.isArray(old))seen=new Set(old.filter(s=>titles.some(t=>t[0]===s)))
  seen.add(id)
  localStorage.setItem(storage,JSON.stringify([...seen]))
 }catch{seen.add(id)}
 const link=(key,p={})=>{
  const url=new URL(location.href)
  url.search='';url.hash=''
  url.searchParams.set('district',key)
  for(const [field,value] of Object.entries(p))url.searchParams.set(field,value)
  const params=new URLSearchParams(location.search)
  for(const name of ['aa','qa','traffic','walkers','fast','noao'])if(params.has(name))url.searchParams.set(name,params.get(name))
  return url.href
 }
 const button=$('episode')
 button.innerHTML=icon('map')+'<strong>'+title+'</strong><span>换街区</span>'+icon('down')
 button.setAttribute('aria-label','切换街区 · '+title)
 const modal=document.createElement('dialog')
 modal.id='travelBook'
 modal.setAttribute('aria-labelledby','travelTitle')
 modal.innerHTML='<div class="travelHead"><div><h2 id="travelTitle">这回去哪儿</h2><p>已到访 '+seen.size+' / '+titles.length+' 处</p></div><button class="closeTrips" title="关闭" aria-label="关闭街区选择">'+icon('x')+'</button></div><div class="travelList"></div>'
 const grid=modal.querySelector('.travelList')
 for(const [key,name,place,action,n,mark]of titles){
  const b=document.createElement('a')
  b.href=link(key,key==='east'?{play:'rail'}:key==='home'?{spot:2}:{})
  b.className='postcard'
  b.dataset.districtTo=key
  if(key===id)b.setAttribute('aria-current','location')
  const picture=thumbnail(key,n)
  b.innerHTML='<div class="travelArt"><b>'+mark+'</b>'+(seen.has(key)?'<span>'+(id===key?'当前位置':'已到访')+'</span>':'')+'</div><div class="travelCaption"><small>'+place+'</small><strong>'+name+'</strong><span>'+action+'</span>'+icon('arrow')+'</div>'
  b.querySelector('.travelArt').style.backgroundImage=picture
  if(key===id)b.onclick=e=>{e.preventDefault();modal.close();visit(key==='home'?2:0)}
  grid.append(b)
 }
 document.body.append(modal)
 modal.querySelector('.closeTrips').onclick=()=>modal.close()
 modal.addEventListener('click',e=>{
  if(e.target!==modal)return
  const r=modal.getBoundingClientRect()
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()
 })
 modal.addEventListener('close',()=>{host.keys.clear();host.wake();button.blur()})
 host.dispatchJourney=(task,route)=>{
  if(task==='table'&&host.teaCorner)return false
  const dest=task==='rail'?'east':'jinli'
  if(id===dest)return false
  if(!['drive','tea','bench','lamp','hoop','photo','rail','table'].includes(task))return false
  location.assign(link(dest,{play:task,route:([0,1,2].includes(+route)?Number(route):0)}))
  return true
 }
 let session
 const open=()=>{
  if(document.querySelector('dialog[open]'))return
  host.cancel()
  host.foot.release()
  const d=session?.drive
  if(d?.active){
   d.panel.reset()
   d.chase.drag=null
   d.sound.stop(false)
  }
  modal.showModal()
  modal.querySelector('.closeTrips').focus({preventScroll:true})
 }
 document.addEventListener('keydown',e=>{
  if(e.code!=='KeyB'||e.ctrlKey||e.altKey||e.metaKey||e.isComposing||e.repeat||e.target.closest('input,textarea'))return
  e.preventDefault();e.stopPropagation()
  if(modal.open)modal.close()
  else open()
 })
 button.onclick=open
 return {bind(p){session=p},open,get visible(){return modal.open}}
}
