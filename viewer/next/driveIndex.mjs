import {foldTitle,identify} from './find.js'
import {names} from './atlas.js'

const valid=p=>p&&typeof p.title==='string'&&p.title.trim()&&Number.isFinite(p.x)&&Number.isFinite(p.n)
const distance=(a,x,n)=>Math.hypot(a.x-x,a.n-n)

// A camera target can be well above a building. Prefer its walk-in position,
// provided it really is the same place (distant panoramas are a separate case).
export function driveIndex({landmarks,landings,whole,districts,roads,inside,fromGeo,estates,precincts,book,locations,searchable}){
 const entries=[]
 landmarks.forEach(([title,x,n],id)=>{
  if(id===whole)return
  const [district,english='']=names[id]||[]
  const pair=landings[id]
  if(pair&&Math.hypot(x-pair[0],n-pair[1])<340)[x,n]=pair
  if(inside({x,n}))entries.push({title,x,n,id,match:foldTitle(title+english),sub:district||'地标',icon:'pin'})
 })
 const ready=Promise.all([roads.ready,book.ready,searchable])
 let popular
 const all=()=>{
  if(!popular)popular=locations().map(([title,x,n,en,needle,r])=>({
   title,x,n,sub:r?.street||'地点',icon:r?'store':'pin',
   match:needle,alias:en?.toLowerCase(),hint:r?.id
  }))
  return popular
 }
 async function search(text,x,n){
  const q=text.trim().toLowerCase(),query=foldTitle(q)
  const result=[]
  const push=item=>{
   if(result.length>=30||!valid(item)||!inside(item))return
   if(result.some(it=>it.title===item.title&&distance(it,item.x,item.n)<380))return
   result.push(item)
  }
  const coordinate=q.match(/^(\d{2,3}(?:\.\d+)?)[,，\s]+(\d{2,3}(?:\.\d+)?)$/)
  if(coordinate){
   let [,lon,lat]=coordinate.map(Number)
   if(lon<lat)[lon,lat]=[lat,lon]
   const [u,v]=fromGeo(lon,lat)
   if(lon>102&&lon<106&&lat>29&&lat<32)push({title:'坐标选点',x:u,n:v,sub:lon+'°, '+lat+'°'})
   return result
  }
  if(!query)return []
  await ready
  const code=identify(q)
  if(code){
   const k=precincts.lookup.get(code)
   if(k!==undefined){
    const [,,title,x,n]=estates[k]
    push({title,x,n,sub:'街区',icon:'house'})
   }
   const p=await book.at(code)
   if(p)push({title:p.title,x:p.x,n:p.n,sub:'建筑',icon:'detail'})
   return result
  }
  const sights=entries.filter(a=>a.match.includes(query))
  const street=roads.matches(q,x,n).filter(({a})=>a.rank>=3).slice(0,9)
  const addRoad=({a})=>push({title:a.name,x:a.x,n:a.n,icon:'road',sub:[a.district,a.level>0?'高架':'道路'].filter(Boolean).join(' · ')})
  const areas=precincts.matches(q,x,n).slice(0,5)
  const addArea=([k])=>{
   const [,,title,x,n]=estates[k]
   push({title,x,n,sub:'街区',icon:'house'})
  }
  sights.filter(a=>foldTitle(a.title)===query).forEach(push)
  street.filter(a=>a.exact).forEach(addRoad)
  areas.filter(a=>a[2]).forEach(addArea)
  const places=all().filter(p=>p.match?.includes(query)||p.title.toLowerCase().includes(q)||p.alias?.includes(q)||p.hint===query)
   .sort((a,b)=>(b.title===q)-(a.title===q)||a.title.length-b.title.length||distance(a,x,n)-distance(b,x,n))
  places.filter(a=>foldTitle(a.title)===query).slice(0,4).forEach(push)
  sights.forEach(push)
  street.filter(a=>!a.exact).forEach(addRoad)
  areas.filter(a=>!a[2]).forEach(addArea)
  for(const {title,x:u,n:v} of book.matches(q,x,n).slice(0,8))push({title,x:u,n:v,sub:'建筑',icon:'detail'})
  places.slice(0,35).forEach(push)
  return result
 }
 async function nearby(car){
  await ready
  const x=car.x,n=-car.z
  const result=[]
  const nearby=a=>Math.abs(a.x-x)<2300&&Math.abs(a.n-n)<2300
  const byDistance=(a,b)=>distance(a,x,n)-distance(b,x,n)
  const add=p=>{
   if(!valid(p)||distance(p,x,n)<55||!inside(p))return
   if(!result.some(a=>a.title===p.title||distance(a,p.x,p.n)<124))result.push(p)
  }
  // Use real placenames, not a scripted route, wherever the car was called.
  const local=all().filter(nearby)
  const streets=roads.records.filter(a=>a.rank>=3&&a.rank<9&&nearby(a)).map(a=>({title:a.name,x:a.x,n:a.n,icon:'road',sub:'道路'}))
  const inFront=streets.concat(local).filter(p=>distance(p,x,n)>99&&((p.x-x)*car.u-(p.n-n)*car.v)>distance(p,x,n)*.72).sort(byDistance)
  if(inFront.length)add({...inFront[0],sub:'前方 · '+inFront[0].sub})
  for(const p of local.concat(streets).sort(byDistance)){
   if(result.length>=5)break
   add(p)
  }
  for(const p of [...entries].sort(byDistance)){
   if(result.length>=18)break
   add(p)
  }
  return result
 }
 return {entries,districts,roads,inside,nearby,search}
}
