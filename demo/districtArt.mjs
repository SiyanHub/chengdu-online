// Optional, offline art preparation. Public builds read the prebuilt .br files
// instead. Keep the handmade meshes and the interaction anchors only.
import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {brotliCompressSync,brotliDecompressSync,constants} from 'node:zlib'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {strict as assert} from 'node:assert'
import {extraScenes,extraInfo,extraTimes,extraFov} from '../viewer/next/itinerary.mjs'
import {landings} from '../viewer/next/landings.mjs'

const art='demo/art/'
const transforms={
 east:[7247,-3169,0,[]],
 home:[10240,18176,-7.4,[91,92,93,94]],
 town:[25168,-2208,10,[95,96,97,98,99,100,101]],
 daci:[1728,-448,-8,[86,87,88,89,90]],
 kuanzhai:[-1184,704,-1.5,[82,83,84,85,77]],
 resblock24:[5088,-864,-5.4,[106,107,108]],
 nature:[7520,2304,6.25,[109,110,111,112,113,114]],
 caotang:[-3712,320,8,[118,119,120,121,122,123,124,125]],
 resblockflamenco:[-16608,15424,54.8,[115,116,117]]
}
const round=t=>+t.toFixed(5)
const hash=data=>createHash('sha256').update(data).digest('hex')
const packed=entry=>brotliCompressSync(entry,{params:{[constants.BROTLI_PARAM_QUALITY]:7}})
function saveGlb(name){
 const file=read('city/v2/places/'+name+'.glb')
 const [left,north,y]=transforms[name]
 const n=file.readUInt32LE(12)
 const doc=JSON.parse(file.subarray(20,20+n).toString())
 const shift=([x,n,h])=>[x-left,n-north,h-y].map(round)
 const group=list=>list?.map(a=>[...shift(a),...a.slice(3)])
 const seats=list=>list?.map(a=>[...shift(a),...shift(a.slice(3)),...a.slice(6)])
 doc.asset={version:'2.0',generator:'Chengdu Online / local stage',copyright:'Chengdu Online. Data attribution and adaptations in SOURCES.md'}
 delete doc.extras
 assert(!doc.images&&!doc.textures&&!doc.cameras&&!doc.buffers.some(b=>b.uri))
 for(const [i,node]of doc.nodes.entries()){
  const r=node.extras
  const [x,h,z]=node.translation
  const [e,u,v]=shift([x,-z,h])
  assert(Math.abs(e)<660&&Math.abs(u)<660&&Math.abs(v)<262)
  node.translation=[e,v,-u]
  node.extras={detail:true,use:r.use,groundonly:r.groundonly,eastTrain:r.eastTrain,
   natureGame:r.natureGame?{start:shift(r.natureGame.start),targets:group(r.natureGame.targets)}:undefined,
   caotangGame:r.caotangGame?{
    entry:shift(r.caotangGame.entry),paths:r.caotangGame.paths.map(p=>p.map(shift)),
    stops:r.caotangGame.stops.map(({id,name,title,verse,point,stand,yaw,tilt})=>({
     id,name,title,verse,point:shift(point),stand:shift(stand),yaw,tilt
    }))
   }:undefined,
   mirror:name==='caotang'?r.mirror?.map(([x,z,h])=>[x-left,z+north,h-y].map(round)):undefined,
   teaSeats:seats(r.teaSeats),planting:group(r.planting),pools:group(r.pools)}
  doc.meshes[node.mesh].name='prop-'+i
 }
 doc.materials.forEach((m,i)=>m.name='surface-'+i)
 const d=Buffer.from(JSON.stringify(doc)),size=(d.length+3)&~3
 assert(!/replaces|elevation|https?:|[owr]\d{7,}|EPSG|latitude|longitude|georeference|[\\/]Users[\\/]/i.test(d.toString()))
 const header=Buffer.alloc(size+20,32)
 file.copy(header,0,0,20)
 d.copy(header,20)
 header.writeUInt32LE(size,12)
 const glb=Buffer.concat([header,file.subarray(n+20)])
 glb.writeUInt32LE(glb.length,8)
 const data=packed(glb)
 assert.equal(hash(brotliDecompressSync(data)),hash(glb))
 console.log(name,doc.nodes.length,'local objects',glb.length,'->',data.length)
 return data
}
function placeCards(){
 const [L,U,R,W,H,M]=JSON.parse(read('city/elevation.json'))
 const grid=read('city/elevation.bin')
 const ht=(x,n)=>{
  const c=(x-L)/R,r=(U-n)/R,i=Math.floor(c),j=Math.floor(r),u=c-i,v=r-j
  const point=(a,b)=>grid.readInt16LE(2*(i+a+(j+b)*W))/M
  return (point(0,0)*(1-u)+point(1,0)*u)*(1-v)+(point(0,1)*(1-u)+point(1,1)*u)*v
 }
 const result={}
 for(const [key,[x0,n0,y0,ids]] of Object.entries(transforms)){
  if(!ids.length)continue
  const card=i=>{
   const j=i-23
   const [title,x,n,d,b,p,y]=extraScenes[j]
   const [u,v,angle,tilt,floor,lens]=landings[i]
   const orbit=[x-x0,n-n0,d,b,p,ht(x,n)+y-y0,extraFov[j]].map(round)
   const foot=[u-x0,v-n0,angle,tilt,ht(u,v)+floor-y0,lens].map(round)
   return [title,extraInfo[j][1],extraTimes[j],orbit,foot]
  }
  result[key]=ids.map(card)
 }
 write('demo/starts.json',JSON.stringify(result,null,1)+'\n')
}
export function produce(save,targets=Object.keys(transforms)){
 for(const key of targets){
  assert(Object.hasOwn(transforms,key),'Unknown scene')
  save(key+'.glb.br',saveGlb(key))
 }
 placeCards()
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const manifest=JSON.parse(read(art+'manifest.json'))
 const targets=process.argv.slice(2)
 produce((k,d)=>{
  write(art+k,d)
  manifest[k]={size:d.length,sha256:hash(d)}
 },targets.length?targets:undefined)
 write(art+'manifest.json',JSON.stringify(manifest,null,2)+'\n')
}
