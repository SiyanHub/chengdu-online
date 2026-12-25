import {wallIndex} from './wall.mjs'
// Parcels from OSM landuse/amenity features. Keep selection and statistics
// distinct from the buildings' own type and height evidence.
import * as T from 'three'
import {esc,icon} from './atlas.js'
import {foldTitle} from './find.js'
const family={residential:'住宅用地',industrial:'工业用地',school:'学校',university:'大学校园',college:'学院',hospital:'医院',research_institute:'研究机构',education:'教育用地',commercial:'商业用地',retail:'零售用地',marketplace:'市场',bus_station:'客运站',railway:'铁路用地',sports_centre:'体育场地',kindergarten:'幼儿园',place_of_worship:'宗教场所'}
const loc=t=>[t[7],family[t[1]]||'用地'].filter(Boolean).join(' · ')
const osm=(oid)=>'https://www.openstreetmap.org/'+({w:'way',r:'relation',n:'node'}[oid[0]])+'/'+oid.slice(1)
const caption=(t)=>t[2]||('未命名'+family[t[1]])
const idLabel=x=>x[0]==='c'?'CBMF '+x.slice(1):'OSM '+x
const collator=new Intl.Collator('zh-Hans',{numeric:true})
// Use the exact wall segments of the currently loaded, selectable mesh,
// keeping inner rings and avoiding a second outline simplification step.
function collect(tiles,z,rings,x,n){
 const p=new Path2D(),shape=new Map,points=new Map,at=[Infinity,Infinity,-Infinity,-Infinity]
 for(const loop of rings)for(let j=0;j<loop.length;j+=2){
  at[0]=Math.min(at[0],loop[j]);at[1]=Math.min(at[1],loop[j+1])
  at[2]=Math.max(at[2],loop[j]);at[3]=Math.max(at[3],loop[j+1])
 }
 const px=149,py=82
 const scale=Math.min(246/Math.max(.1,at[2]-at[0]),139/Math.max(.1,at[3]-at[1]))
 const u=t=>px+(t-x)*scale,v=t=>py-(t-n)*scale
 for(const loop of rings){
  p.moveTo(u(loop[0]),v(loop[1]))
  for(let j=2;j<loop.length;j+=2)p.lineTo(u(loop[j]),v(loop[j+1]))
  p.closePath()
 }
 for(const t of tiles){
  const obj=t?.blocks?.children[0];if(!obj)continue
  const {rows}=obj.userData,Z=t.blocks.userData.precinct
  if(!rows||!Z)continue
  const idx=obj.geometry.index.array,pos=obj.geometry.attributes.position.array
  const dx=obj.position.x,dz=obj.position.z
  for(let i=0;i<Z.length;i++){
   if(Z[i]!==z||rows[i][12])continue
   const path=new Path2D();let prior=-1
   for(let j=i?3*rows[i-1][0]:0;j<rows[i][0]*3-3;j+=3){
    const k=wallIndex(idx,j,pos);if(k===-1)continue
    const o=k*3
    if(prior<0||Math.abs(pos[prior]-pos[o])+Math.abs(pos[prior+2]-pos[o+2])>.02){
     if(prior>=0)path.closePath()
     path.moveTo(u(dx+pos[o]),v(-dz-pos[o+2]))
    }
    path.lineTo(u(dx+pos[o+3]),v(-dz-pos[o+5]));prior=o+3;j+=3
   }
   if(prior>=0){
    path.closePath();shape.set(rows[i][1],path)
    points.set(rows[i][1],[u(rows[i][10]),v(rows[i][11]),rows[i][3],rows[i][8]])
   }
  }
 }
 return {shape,points,p,u,v,scale}
}
// Drape the line over the actual triangulation; its width scales with the site.
function ribbon(rings,sample,ht,span){
 const pos=[],idx=[],w=Math.max(.39,Math.min(4.4,span*.0039))
 for(const loop of rings){
  let last=null
  for(let i=2;i<loop.length;i+=2){
   const x0=loop[i-2],y0=loop[i-1],dx=loop[i]-x0,dy=loop[i+1]-y0,l=Math.hypot(dx,dy)
   if(l<.005)continue
   const nx=-dy*w/l,ny=dx*w/l,m=Math.ceil(l/Math.max(3,w*3.2))
   for(let j=0;j<=m;j++){
    const x=x0+dx*j/m,n=y0+dy*j/m,o=pos.length/3
    const level=(x,n)=>(sample(x,-n)??ht(x,n))+.29+Math.min(1,span*.0006)
    pos.push(x+nx,level(x+nx,n+ny),-n-ny,x-nx,level(x-nx,n-ny),-n+ny)
    if(last!=null)idx.push(last,last+1,o,o,last+1,o+1)
    last=o
   }
  }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx)
 const m=new T.Mesh(g,new T.MeshBasicMaterial({color:0x79f4d0,toneMapped:false,side:T.DoubleSide,depthWrite:false,transparent:true,opacity:.87,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}))
 m.name='用地范围 · 来源 OpenStreetMap';m.renderOrder=11
 return m
}
export class Precincts {
 constructor({book,numbers,tiles,ht,scene,sample,json,follow,open,wake,closed,frame,flash,card}){
  Object.assign(this,{book,numbers,tiles,ht,scene,sample,json,follow,open,wake,closed,frame,flash,card})
  this.names=[];this.lookup=new Map()
  for(let z=1;z<book.length;z++){
   const r=book[z]
   if(!r[8])continue
   this.lookup.set(r[0],z)
   if(r[2])this.names.push([z,foldTitle(r[2]),foldTitle(r[7])])
  }
  this.close()
 }
 close(){
  if(this.line){this.line.removeFromParent();this.line.geometry.dispose();this.line.material.dispose();this.line=null}
  this.id=0;this.loading=false;this.data=null;this.hovered=null;this.content=null;this.revision=''
  this.card.removeAttribute('data-zone')
  this.plan=null;this.cv=null;this.ctx=null;this.lookupRow=null
  this.badges?.forEach(b=>b.remove());this.badges=[]
 }
 matches(q,x,n){
  const a=foldTitle(q);if(!a)return []
  const candidates=[]
  for(const [k,t,d] of this.names){
   if(t.length<2||!t.includes(a)&&!(a.length>d.length&&(d+t).includes(a)))continue
   const r=this.book[k],w=Math.hypot(r[3]-x,r[4]-n)
   const score=(t===a||d+t===a?0:t.startsWith(a)?2500:5100)+Math.sqrt(w)+t.length*5-Math.min(24,Math.sqrt(r[8]))
   candidates.push([k,score,t===a||d+t===a])
  }
  return candidates.sort((a,b)=>a[1]-b[1])
 }
 result(button,z){
  const r=this.book[z]
  button.className='shop estate'
  button.innerHTML='<i>'+icon(r[1]==='residential'?'house':'map')+'</i><span>'+esc(caption(r))+'<em>'+esc(loc(r))+'</em></span><small>看分布 '+icon('right')+'</small>'
  button.onclick=()=>{this.open(z);const s=document.getElementById('search');s.value='';s.blur();document.getElementById('clear').hidden=true}
 }
 attach(card,z){
  const zone=this.book[z];if(!zone||!zone[8])return
  const details=card.querySelector('details')
  const b=document.createElement('button')
  b.className='zoneLink'
  b.innerHTML=icon('map')+'<span>'+esc(zone[2]||family[zone[1]])+'</span>看分布'+icon('right')
  b.title='查看'+caption(zone)+'内的建筑轮廓'
  b.onclick=()=>this.open(z)
  card.querySelector('h2').after(b)
  details.querySelector('dl').insertAdjacentHTML('beforeend','<dt>用地类型</dt><dd>'+esc(family[zone[1]])+'</dd><dt>范围依据</dt><dd><a class="zoneSource" href="'+osm(zone[0])+'" target="_blank" rel="noopener">OSM '+zone[0]+'</a></dd>')
 }
 async show(z){
  this.close()
  this.id=z
  const info=this.book[z],card=this.card
  const [oid,kind,name,x,n,span,area,district,count,mean,high,keys]=info
  const size=area>=10000?(area/10000).toFixed(2)+' 公顷':Math.round(area).toLocaleString('zh-CN')+' m²'
  card.hidden=false;card.dataset.zone=oid;card.dataset.current=''
  card.innerHTML='<button class="x" title="关闭用地信息">'+icon('x')+'</button><em>'+esc(loc(info))+'</em><h2>'+esc(caption(info))+'<button class="copyMini" aria-label="复制本地链接" title="复制本地链接">'+icon('copy')+'</button></h2>'+
   '<div class="zoneFig"><canvas width="894" height="492" aria-label="楼栋平面图，可点选建筑"></canvas><span>'+icon('nav')+' 北</span><div class="planState">正在读取建筑…</div></div>'+
   '<div class="zoneFacts"><div><b>'+count.toLocaleString('zh-CN')+'</b>建筑轮廓</div><div><b>'+size+'</b>用地范围</div><div><b>'+mean+' m</b>平均模型高</div></div>'+
   '<div class="zoneContent"></div>'+
   '<details><summary>边界与统计口径'+icon('down')+'</summary><p class="note">按原始轮廓面积与用地范围重叠超过 61.6% 关联。嵌套区域优先取较小范围，建筑分部不另计数。范围内可含配套用房。平均高度含估值，尚未逐栋测量。</p><a class="zoneSource" href="'+osm(oid)+'" target="_blank" rel="noopener">OpenStreetMap · '+oid+' '+icon('arrow')+'</a></details>'
  if(oid==='w398484123'){
   const el=document.createElement('p')
   el.className='note estateStudy'
   el.textContent='五组相连高层共十个楼号，另有十八栋洋房。根据两张航拍推演立面、院路和球场，楼高按层数估算。'
   card.querySelector('details').prepend(el)
   card.querySelector('summary').insertAdjacentElement('afterend',el)
  }
  card.querySelector('.x').onclick=this.closed
  card.querySelector('.copyMini').onclick=async()=>{
   const u=new URL(location.href);u.search='';u.hash='';u.searchParams.set('estate',oid)
   try{await navigator.clipboard.writeText(u.href);this.flash('已复制本地链接')}
   catch{const t=document.createElement('input');t.className='privateUrl';t.readOnly=true;t.value=u.href;card.querySelector('h2').after(t);t.select()}
  }
  card.scrollTop=0;this.frame();this.wake()
  const el=card.querySelector('.zoneContent')
  this.loading=true
  try{
   const data=(await this.json('v2/precinct/parts/'+(z%128)))[z]
   if(this.id!==z||!el.isConnected)return
   this.data=data;this.content=el
   this.populate()
  }catch(e){el.textContent='范围数据读取失败。请重试。';console.warn(e)}
  finally{
   if(z===this.id&&el.isConnected){this.loading=false;this.frame();this.wake()}
  }
 }
 populate(){
  const [rings,rows,gates]=this.data,el=this.content,card=this.card
  const nums=this.numbers,info=this.book[this.id]
  const tag=r=>nums[r[0]]||r[1]||idLabel(r[0])
  const named=rows.filter(r=>nums[r[0]]&&nums[r[0]]!==info[2])
  const choices=rows.slice().sort((a,b)=>!!nums[b[0]]-!!nums[a[0]]||(nums[a[0]]&&nums[b[0]]?collator.compare(tag(a),tag(b)):0)||!!b[1]-!!a[1]||b[2]-a[2]||b[4]-a[4])
  this.lookupRow=new Map(rows.map(r=>[r[0],r]))
  el.innerHTML='<div class="zoneSearch">'+icon('search')+'<input aria-label="在此范围内找楼" placeholder="'+(named.length?'找楼号、名称或图源编号':'找名称或图源编号')+'" type="search" autocomplete="off"></div><div class="zoneList"></div>'
  const result=el.querySelector('.zoneList'),find=el.querySelector('input')
  let amount=12
  const render=()=>{
   const str=foldTitle(find.value),matches=str?choices.filter(r=>foldTitle([r[0],r[1],tag(r),idLabel(r[0])].join(' ')).includes(str)):choices
   result.replaceChildren()
   for(const r of matches.slice(0,amount)){
    const b=document.createElement('button')
    b.innerHTML='<i>'+icon('detail')+'</i><span>'+esc(tag(r))+'</span><small>'+Math.round(r[2]*10)/10+' m</small>'+icon('right')
    if(!r[1]&&!nums[r[0]])b.className='generic'
    b.dataset.oid=r[0];b.title=[r[1],idLabel(r[0])].filter(Boolean).join(' · ')
    b.onmouseenter=b.onfocus=()=>this.hover(r[0])
    b.onmouseleave=b.onblur=()=>this.hover(null)
    b.onclick=()=>this.jump(r)
    result.append(b)
   }
   if(!matches.length)result.innerHTML='<p class="note">这个范围内暂未收录该标注</p>'
   if(matches.length>amount){
    const b=document.createElement('button')
    b.className='moreRows';b.textContent='再看 '+Math.min(50,matches.length-amount)+' 条'
    b.onclick=()=>{amount+=50;render()}
    result.append(b)
   }
  }
  find.oninput=()=>{amount=12;render()}
  find.onkeydown=e=>{
   if(e.key==='Enter'){e.preventDefault();result.querySelector('button')?.click()}
   if(e.key!=='Escape')e.stopPropagation()
  }
  render()
  if(gates.length){
   const box=document.createElement('details')
   box.innerHTML='<summary>邻近出入口 · '+gates.length+' 处'+icon('down')+'</summary><p class="note">取边界旁 3.6 米内的地图标注，不能据此判断通行权限。</p>'+gates.map(r=>'<a class="zoneSource" href="'+osm(r[0])+'" target="_blank" rel="noopener">'+esc(r[1]||'出入口')+' · '+r[0]+' '+icon('arrow')+'</a>').join('')
   el.append(box)
  }
  const cv=card.querySelector('canvas'),ctx=cv.getContext('2d')
  const hit=e=>{
   const plan=this.plan;if(!plan)return
   const rc=cv.getBoundingClientRect(),cx=(e.clientX-rc.x)/rc.width*298,cy=(e.clientY-rc.y)/rc.height*164
   let best=null,size=Infinity
   for(const [oid,path]of plan.shape){
    const m=plan.points.get(oid)
    if(m[3]<size&&ctx.isPointInPath(path,cx*3,cy*3,'evenodd')){best=oid;size=m[3]}
   }
   if(best)return best
   let gap=4
   for(const [oid,m]of plan.points){
    const d=Math.hypot(cx-m[0],cy-m[1])
    if(d<gap){best=oid;gap=d}
   }
   return best
  }
  cv.onpointermove=e=>{const k=hit(e);this.hover(k);cv.style.cursor=k?'pointer':'default'}
  cv.onpointerleave=()=>this.hover(null)
  cv.onclick=e=>{const k=hit(e);if(k)this.jump(this.lookupRow.get(k))}
  this.plan=null;this.cv=cv;this.ctx=ctx
  this.update()
 }
 jump(row){
  if(!row)return
  const [id,name,h,src,area,x,n,key]=row
  const t=this.book[this.id][2]
  this.follow({id,title:t?(this.numbers[id]?t+' · '+this.numbers[id]:name||t):name||this.numbers[id]||idLabel(id),h,x,n,key,r:Math.sqrt(area)})
 }
 hover(oid){
  if(!this.content||this.hovered===oid)return
  this.hovered=oid
  this.content.querySelectorAll('[data-oid]').forEach(b=>b.classList.toggle('over',b.dataset.oid===oid))
  this.shade();this.wake()
 }
 shade(){
  if(!this.plan)return
  const ctx=this.ctx,{shape,p,points,scale,u,v}=this.plan,info=this.book[this.id]
  const hm=Math.max(5,info[10]),numbers=this.numbers
  ctx.setTransform(3,0,0,3,0,0);ctx.clearRect(0,0,298,164)
  ctx.lineJoin='round'
  ctx.lineWidth=.54;ctx.strokeStyle='#7da18f14'
  for(let a=-4;a<310;a+=16){
   ctx.beginPath();ctx.moveTo(a,0);ctx.lineTo(a,164);ctx.stroke()
   ctx.beginPath();ctx.moveTo(0,a);ctx.lineTo(298,a);ctx.stroke()
  }
  ctx.fillStyle='#8ed9c11c';ctx.fill(p,'evenodd')
  ctx.lineWidth=1.17;ctx.strokeStyle='#94d4bc';ctx.stroke(p)
  const placing=[]
  for(const [k,path]of shape){
   const [x,y,h,area]=points.get(k)
   ctx.fillStyle=this.hovered===k?'#ff9566':'rgba(239,239,220,'+(.31+.65*h/hm)+')'
   ctx.fill(path,'evenodd')
   ctx.strokeStyle='#1e302d';ctx.lineWidth=.6;ctx.stroke(path)
   if(numbers[k])placing.push([x,y,area*scale*scale,numbers[k].replace(/[栋幢号座]楼?$|楼$/,'')])
  }
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='600 10px Manrope, sans-serif'
  const placed=[]
  for(const [x,y,sz,name]of placing.sort((a,b)=>b[2]-a[2])){
   const w=ctx.measureText(name).width
   if(sz<98||w>27||placed.some(([a,b,l])=>Math.abs(a-x)<(w+l)/2+5&&Math.abs(b-y)<14))continue
   ctx.strokeStyle='#1e262bee';ctx.lineWidth=3.9;ctx.strokeText(name,x,y)
   ctx.fillStyle='#fff7e7';ctx.fillText(name,x,y);placed.push([x,y,w])
  }
  for(const g of this.data[2]){
   ctx.fillStyle='#ffb287';ctx.beginPath();ctx.arc(u(g[2]),v(g[3]),2.55,0,2*Math.PI);ctx.fill()
  }
  const inf=this.card.querySelector('.planState'),it=this.lookupRow.get(this.hovered)
  inf.hidden=!it&&!!shape.size
  inf.textContent=it?(this.numbers[it[0]]||it[1]||idLabel(it[0]))+' · '+it[2]+' m':'正在读取建筑…'
 }
 project(camera,moving){
  if(!this.id||!this.plan)return
  let n=0
  if(!moving){
   const list=[]
   const mobile=innerWidth<=764,rect=this.card.getBoundingClientRect(),bottom=rect.width>innerWidth*.68
   const cap=bottom?rect.top-19:innerHeight-89,max=bottom?innerWidth-31:rect.left-28
   for(const [k,p]of this.plan.points){
    const item=this.lookupRow.get(k),focus=k===this.hovered
    if(!item||!focus&&!this.numbers[k])continue
    const [id,name,h,src,area,x,y]=item
    const caption=this.numbers[id]||name||idLabel(id)
    const point=new T.Vector3(x,(this.sample(x,-y)??this.ht(x,y))+h+.96,-y).project(camera)
    const cx=innerWidth*(point.x+1)*.5,cy=innerHeight*(1-point.y)*.5-4
    if(point.z>=1||point.z<=0||cx<31||cx>max||cy<(mobile?144:120)||cy>cap||(!bottom&&cx<250&&cy>innerHeight-224))continue
    list.push({k,focus,x:cx,y:cy,z:point.z,caption,item})
   }
   const chosen=[]
   for(const p of list.sort((a,b)=>b.focus-a.focus||a.z-b.z)){
    if(chosen.some(i=>Math.abs(i.x-p.x)<56&&Math.abs(i.y-p.y)<40))continue
    chosen.push(p)
    let b=this.badges[n]
    if(!b){
     b=document.createElement('button');b.className='unitNo'
     document.getElementById('pins').append(b);this.badges.push(b)
     b.onclick=()=>this.jump(this.lookupRow?.get(b.dataset.key))
     b.onmouseenter=()=>this.hover(b.dataset.key)
     b.onmouseleave=()=>this.hover(null)
    }
    b.hidden=false
    if(b.dataset.key!==p.k){b.dataset.key=p.k;b.textContent=p.caption;b.title='查看 '+p.caption}
    b.classList.toggle('over',p.focus)
    b.style.left=Math.round(p.x)+'px';b.style.top=Math.round(p.y)+'px'
    n++
    if(n>=(mobile?9:25))break
   }
  }
  for(;n<this.badges.length;n++)this.badges[n].hidden=true
 }
 update(){
  if(!this.data||!this.id||!this.content||!this.cv)return
  const z=this.id,[rings,rows,gates]=this.data,info=this.book[z]
  const tiles=info[11].map(k=>this.tiles.tiles.get(k)),v=tiles.map(t=>(t?.blocks?.id||0)+'.'+(t?.land?.id||0)).join()
  if(v===this.revision)return
  this.revision=v;this.plan=collect(tiles,z,rings,info[3],info[4]);this.shade()
  if(this.line){this.line.removeFromParent();this.line.geometry.dispose();this.line.material.dispose()}
  this.line=ribbon(rings,this.sample,this.ht,info[5])
  this.scene.add(this.line);this.wake()
 }
}