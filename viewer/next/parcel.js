import {canFabricate} from './engine.mjs'
import {surfaceMap,outdoors} from './outdoors.js'
import {Archive} from './workshop.mjs'
import {Builder,delta,pivot,wallPaint} from './mill.mjs'
import {getStructure} from './instances.js'
import {sampler} from './level.mjs'
import {wgs} from './geo.mjs'
import {saveFeature} from './save.js'
import {saveBlock} from './block.js'

const safe=s=>s.replace(/[\\/:*?"<>|]/g,'-').slice(0,126)
const at=m=>m.position.toArray()
const label=r=>(r[2]?r[2]+' · ':'')+r[1]
const wait=()=>new Promise(resolve=>setTimeout(resolve,12))
const save=(blob,name)=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(blob);a.download=safe(name)+'.glb'
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),90000)
}
const localOrigin=([e,y,z],cfg)=>({
 east_m:e,north_m:-z,elevation_EGM2008_m:500+y,origin_WGS84:wgs(e,-z,cfg.origin),
 crs:cfg.crs,axes:'X east, Y up, Z south',units:'metre'
})
function attrs(row,mesh,h,lod,cfg){
 const [,id,title,height,min,source,levels,kind,area,base,east,north,parent,link,work,original,hold]=row
 const place=mesh.userData.place
 const meta={sourceId:id,title,kind,east_m:east,north_m:north,height_m:height,minHeight_m:min,baseEGM2008:base,
  footprint_m2:area,height_method:source,height_basis:place?.basis||cfg.sources[source],
  source_storeys:levels||undefined,display_storeys:h?.floors||undefined,
  parent:parent||undefined,cbmf:link||undefined,progress:work||undefined,baseline:original||undefined,
  review:hold||undefined,address:h?.label,estate:h?.estate||undefined,detailLevel:lod}
 if(place){meta.description=place.detailText;meta.model=place.file;meta.replaces=place.replaces;meta.references=place.links}
 return meta
}
function addHouse(builder,parent,mesh,i,origin,cfg,lod,isBlock){
 const file=builder.file,rows=mesh.userData.rows,row=rows[i]
 const pos=pivot(row)
 const h=mesh.parent?.userData.style&&mesh.name.startsWith('Buildings_')?getStructure(mesh.parent,i):null
 const n=file.node(parent,label(row),attrs(row,mesh,h,lod,cfg),delta(pos,origin))
 const shell=file.node(n,'建筑体块')
 const start=i?rows[i-1][0]*3:0
 file.mesh(shell,mesh.geometry,start,3*row[0],delta(at(mesh),pos),
  {floor:!isBlock&&!row[16]&&!row[14]&&row[7]!=='bridge',top:row[3],wall:wallPaint(h)})
 file.total.buildings++
 if(h&&lod!=null)builder.detail(n,h,pos,lod)
}
function bounds(m){
 if(!m.geometry.boundingBox)m.geometry.computeBoundingBox()
 return m.geometry.boundingBox
}
function intersects(m,origin){
 const box=bounds(m),[x,,z]=delta(at(m),origin)
 return !(x+box.min.x>256||z+box.min.z>256||x+box.max.x< -256||z+box.max.z< -256)
}
function place(file,mesh,origin,cfg,block){
 const p=mesh.userData.place,pos=at(mesh),row=mesh.userData.rows?.[0]
 const off=delta(pos,origin)
 const id=file.node(0,mesh.name,row?attrs(row,mesh,undefined,4,cfg):{model:p.file},off)
 const g=mesh.geometry
 const crop=block&&(!p.oid||p.groundonly)
 const opts={clip:crop?256:0,origin:off}
 let first=0
 for(const [end,name] of p.sections||[]){
  const stop=3*end
  if(stop<=first||stop>g.index.count)continue
  const node=file.node(id,name)
  file.mesh(node,g,first,stop,[0,0,0],opts);first=stop
 }
 if(first<g.index.count)file.mesh(id,g,first,g.index.count,[0,0,0],opts)
 file.total.landmarks++
}
function sites(tiles,x,n){
 const found=[]
 for(const [key,t] of Object.entries(tiles.cfg.tiles)){
  const [i,j]=key.split('_').map(Number)
  if(Math.abs(i*4096-x)>=2304||Math.abs(j*4096-n)>=2304)continue
  const tile=tiles.tiles.get(key)
  if(!tile?.land||(t[3]&&!tile.blocks))throw Error('请先居中查看，等周围建筑加载完成再导出')
  found.push(tile)
 }
 if(!found.length||tiles.places.busy||tiles.canopy.pending||tiles.grounds.busy||tiles.sport.busy||tiles.streets.busy)throw Error('请等周围模型加载完成')
 return found
}
async function terrain(file,tiles,center){
 await surfaceMap(file,tiles,center)
 for(const t of tiles){
  for(const [i,m] of t.land.children.entries()){
   if(!m.visible||m.userData.rows||!intersects(m,center))continue
   const node=file.node(0,i===0?'地形与路网':'桥梁与高架')
   file.mesh(node,m.geometry,0,m.geometry.index.count,delta(at(m),center),{clip:256,ground:i===0,land:i>0})
  }
 }
}
function family(obj,i,all,replaced){
 const rows=obj.userData.rows,r=rows[i],key=r[12]||r[1],list=[]
 for(let k=0;k<rows.length;k++){
  const a=rows[k]
  if(k===i||all&&(a[12]||a[1])===key&&!replaced.has(a[1]))list.push(k)
 }
 return list
}
function single(tiles,obj,i,all){
 const rows=obj.userData.rows,r=rows[i],name=r[2]||'成都建筑'
 const origin=pivot(r)
 const members=family(obj,i,all,tiles.places.replaced)
 const file=new Archive(name,{...localOrigin(origin,tiles.cfg),sourceId:r[1],height_m:r[3],method:r[5],
  records:members.map(k=>rows[k][1]),detail:'外立面、设备、招牌和室外陈设为复原示意。楼高依据见各分部。'})
 if(obj.userData.place)place(file,obj,origin,tiles.cfg,false)
 else{
  const builder=new Builder(file,tiles.cfg.fonts,sampler(tiles))
  for(const j of members)addHouse(builder,0,obj,j,origin,tiles.cfg,4,false)
 }
 return {file,name:name+'_'+(all&&r[12]||r[1])}
}
async function neighbourhood(tiles,obj,i,progress){
 const r=obj.userData.rows[i],x=Math.round(r[10]/32)*32,n=Math.round(r[11]/32)*32
 const around=sites(tiles,x,n),origin=[x,r[9]-500,-n],cfg=tiles.cfg
 const centers=(e,q)=>e>=x-256&&e<x+256&&q>=n-256&&q<n+256
 const houses=[],selected=r[12]||r[1]
 const detailed=[...tiles.places.groups.values()].filter(a=>a.visible).flatMap(g=>g.children.filter(m=>m.visible&&intersects(m,origin)))
 const scan=m=>{
  const rows=m.userData.rows;if(!rows)return
  for(let i=0;i<rows.length;i++){
   const row=rows[i]
   if(!centers(row[10],row[11])||tiles.places.replaced.has(row[1]))continue
   const pick=(row[12]||row[1])===selected
   const dist=pick?-1:Math.hypot(row[10]-r[10],row[11]-r[11])
   houses.push({m,i,dist})
  }
 }
 for(const t of around){for(const m of t.blocks?.children||[])scan(m);for(const m of t.land.children)if(m.visible)scan(m)}
 for(const m of tiles.inProgress?.children||[])if(m.visible)scan(m)
 houses.sort((a,b)=>a.dist-b.dist)
 const file=new Archive('成都 · 512 米街区',{...localOrigin(origin,cfg),width_m:512,selected:r[1],
  selection:'地形裁切至 512 米正方形，普通建筑按中心纳入。保留相交地标的完整建筑。外观细节为推算，重点建筑最精细。'})
 const builder=new Builder(file,cfg.fonts,sampler(tiles))
 progress('正在裁切地面')
 await terrain(file,around,origin)
 progress('道路与树木')
 await wait()
 outdoors(file,tiles,origin)
 let checkpoint=performance.now()
 for(const [k,m] of detailed.entries()){
  if(performance.now()-checkpoint>46){progress('地标 '+(k+1)+' / '+detailed.length);await wait();checkpoint=performance.now()}
  place(file,m,origin,cfg,true)
 }
 for(const [k,{m,i,dist}] of houses.entries()){
  if(performance.now()-checkpoint>51){progress('楼栋 '+(k+1)+' / '+houses.length);await wait();checkpoint=performance.now()}
  const size=file.bytes/1048576
  const lod=dist<0?4:dist<55&&size<38?3:dist<165&&size<76?2:dist<310&&size<112?1:0
  addHouse(builder,0,m,i,origin,cfg,lod,true)
 }
 return {file,name:'成都_E'+x+'_N'+n+'_512m'}
}

export function exportsFor(card,obj,i,tiles,icon,flash){
 const rows=obj.userData.rows,r=rows[i],parent=r[12],supported=canFabricate()
 const row=r[1],full=supported&&!r[16]
 const actions=[]
 async function run(btn,kind){
  for(const action of actions)action.disabled=true
  const old=btn.innerHTML,progress=s=>{btn.textContent=s}
  progress('准备模型…')
  try{
   await wait()
   if(!supported){
    if(kind==='block')await saveBlock(tiles,r,tiles.cfg.crs)
    else saveFeature(obj,rows,i,kind!=='part')
    return
   }
   const {file,name}=kind==='block'?await neighbourhood(tiles,obj,i,progress):single(tiles,obj,i,kind!=='part')
   const blob=file.end()
   save(blob,name)
   flash('已生成 GLB · '+(blob.size/1048576).toFixed(1)+' MB',3700)
  }catch(e){console.error(e);flash(e.message,5000)}
  finally{btn.innerHTML=old;for(const action of actions)action.disabled=false}
 }
 function button(kind,title,glyph='download'){
  const btn=document.createElement('button')
  btn.className='action';btn.innerHTML=icon(glyph)+title
  btn.dataset.save=kind;btn.onclick=()=>run(btn,kind)
  card.append(btn);actions.push(btn)
 }
 const together=parent||obj.parent?.userData.groups?.has(row)
 const detail=full&&(obj.userData.place||obj.parent?.userData.style)
 button('house',together?'导出整栋建筑 · GLB':detail?'导出分层模型 · GLB':'导出当前体块 · GLB')
 if(parent)button('part','只导出所选分部')
 button('block','导出周边 512 米街区 · GLB','block')
 if(detail)actions[0].title='以米为单位。体块和推算的外观细节分开保存。'
}
