/** Wall assignment and triangulated footprint level test across every match. */
import fs from 'node:fs'
import {buildingSet,glb} from './plates.mjs'
import {matchFronts} from '../viewer/next/storefront.mjs'
import {Level,threshold} from '../viewer/next/level.mjs'
import {Lettering,readType} from '../viewer/next/letters.mjs'
import {decorate} from '../viewer/next/envelope.mjs'
const filter=process.argv.includes('--filter')
const fronts=JSON.parse(fs.readFileSync(filter?'cache/fronts.all.json':'city/v2/fronts.json'))
const release={},removed=[]
const font=new Lettering(...['type','ink'].map(f=>readType(fs.readFileSync('city/v2/'+f+'.bin'))),104000)
const issues=[],far=[],types={},missing=[],ties={},floating=[],stats={buildings:0,wallMatches:0,placements:0,entries:0,validSigns:0,exposed:0,blocks:0,letterFaces:0}
let grades=[]
const fix=a=>+a.toFixed(3)
const terrain=new Map
function tile(key){
 let g=terrain.get(key)
 if(!g){
  if(!fs.existsSync('city/v2/ground/'+key+'.glb'))return
  let {doc,attr}=glb('city/v2/ground/'+key+'.glb')
  const p=doc.meshes[0].primitives[0],r=doc.nodes[0].translation
  g=new Level(attr(p.attributes.POSITION),attr(p.indices),r[0],r[2])
  terrain.set(key,g)
  if(terrain.size>7)terrain.delete(terrain.keys().next().value)
 }
 return g
}
const sample=(x,z)=>tile(Math.floor(x/4096+.5)+'_'+Math.floor(.5-z/4096))?.sample(x,z)
for(const [key,byObj]of Object.entries(fronts)){
 const b=buildingSet(key)
 const dict=new Map(b.rows.map((r,i)=>[r[1],i]))
 for(const [oid,shops]of Object.entries(byObj)){
  const i=dict.get(oid),h=b.shapes[i]
  stats.buildings++
  stats.placements+=shops.length
  let got=matchFronts(h,shops)||0
  if(filter){
   const clean=[]
   if(h)h.sample=sample
   for(const v of shops){
    const e=h?.edge?.find(k=>k.vendors?.some(t=>t.oid===v[5]))
    const slot=e?.vendors.find(t=>t.oid===v[5])
    if(!slot){removed.push([key,oid,v[5],'no_wall']);continue}
    const f=threshold(h,e,slot.x,slot.w),q=f.y-h.base
    if(Math.abs(q)>1.67||Math.abs(f.grade)>.61||h.top-f.y<2.61||Math.abs(q)>.47&&h.floors>1&&q>h.height/h.floors-.98){
     removed.push([key,oid,v[5],'grade',fix(q),fix(f.grade)]);continue
    }
    clean.push(v)
   }
   if(clean.length)(release[key]??={})[oid]=clean
   continue
  }
  if(!h||got!==shops.length)issues.push([key,oid,h?.mode,b.rows[i]?.[7],shops.length,got,shops.map(f=>f[4])])
  if(!got)continue
  stats.wallMatches+=got
  types[h.mode]=(types[h.mode]||0)+got
  h.sample=sample
  font.clear()
  const box=(x,y,z,u,v,w,H,d,c,m,r,s)=>{
   if(!Number.isFinite(x+y+z+u+v+w+H+d+c)||w<=0||H<=0||d<=0)throw Error(JSON.stringify([key,oid,x,y,z,u,v,w,H,d,c,m]))
   stats.blocks++
  }
  decorate(h,4,box,null,2,font.add.bind(font))
  const shown=font.words.map(a=>a.text)
  for(const e of h.edge)for(const slot of e.vendors||[]){
   if(slot.use==='entry')stats.entries++
   const f=threshold(h,e,slot.x,slot.w),q=f.y-h.base
   if(Math.abs(q)>1.6)far.push([oid,slot.oid,fix(q),slot.title])
   grades.push(Math.abs(q))
   if(Math.abs(f.grade)>.53)floating.push([key,oid,slot.title,fix(f.grade)])
   if(slot.title&&!shown.includes(slot.title)){missing.push([key,oid,slot.title,fix(q)]);continue}
   if(!slot.title)continue
   font.v=0;font.k=0
   const a=font.words.find(a=>a.text===slot.title)
   if(!font.stamp({...a,dist:0,rank:1}))throw Error(slot.title+' glyph')
   stats.letterFaces+=font.k/3
   stats.validSigns++
   if(font.k===0||!Number.isFinite(font.position[3*(font.v-1)]))throw Error(slot.title+' geometry')
  }
 }
}
if(filter){
 fs.writeFileSync('city/v2/fronts.json',JSON.stringify(release))
 fs.writeFileSync('checks/v2/steep-fronts.json',JSON.stringify(removed,null,2))
 console.log('Excluded placements with unsuitable slopes or geometry',removed.length)
 process.exit(0)
}
grades.sort((a,b)=>a-b)
const quantiles=[0,.5,.9,.95,.99,1].map(p=>fix(grades[Math.round((grades.length-1)*p)]))
const r={stats,types,absCorrection:quantiles,notOnWall:issues.length,notRendered:missing.length,crossSlope:floating.length,steep:far.length}
console.log(JSON.stringify(r),issues.slice(0,4),missing.slice(0,3))
fs.writeFileSync('checks/v2/front-check.json',JSON.stringify({...r,issues,missing,far,floating},null,2))
