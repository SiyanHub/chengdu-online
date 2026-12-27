/** Optional authoring tool. The public build already contains its output.
 * Translate two hand-modelled landmarks into an isolated stage. The arena has
 * no geographic datum, city tiles, imagery, address catalogue or map layer.
 * Run after generating city/v2/places/{wuhou,anshun}.glb with their scripts.
 */
import {readFileSync as read,writeFileSync as write,mkdirSync,copyFileSync as copy} from 'node:fs'
import {brotliCompressSync,constants} from 'node:zlib'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {produce} from './districtArt.mjs'
const dir='demo/art/'
mkdirSync(dir,{recursive:true})
const digest=b=>createHash('sha256').update(b).digest('hex')
const record={}
function save(name,data){
 write(dir+name,data)
 record[name]={size:data.length,sha256:digest(data)}
}
for(const name of ['wuhou','anshun']){
 const file=read('city/v2/places/'+name+'.glb')
 const n=file.readUInt32LE(12),start=n+28
 const doc=JSON.parse(file.subarray(20,20+n).toString())
 const bridge=name==='anshun'
 const shift=([x,n,h])=>[x+1467,n+1442,h+1.47].map(t=>+t.toFixed(5))
 const group=list=>list?.map(a=>[...shift(a),...a.slice(3)])
 const seats=list=>list?.map(a=>[...shift(a),...shift(a.slice(3)),...a.slice(6)])
 doc.asset.copyright='Chengdu Online. Data attribution and adaptations in ATTRIBUTION.md'
 doc.asset.generator='Chengdu Online / Jinli theatre'
 delete doc.extras
 for(const node of doc.nodes){
  const r=node.extras
  if(bridge){
   // Rotate the arcade to a north-south axis over the fictional waterway.
   node.translation=[162,-7.445,-85]
   const a=doc.accessors[doc.meshes[node.mesh].primitives[0].attributes.POSITION]
   const b=doc.bufferViews[a.bufferView]
   const data=new Float32Array(file.buffer,file.byteOffset+start+(b.byteOffset||0)+(a.byteOffset||0),a.count*3)
   const si=.2975,co=Math.sqrt(1-si*si)
   a.min=[1e7,1e7,1e7];a.max=[-1e7,-1e7,-1e7]
   for(let i=0;i<data.length;i+=3){
    const x=data[i],z=data[i+2]
    data[i]=x*co+z*si;data[i+2]=-x*si+z*co
    for(let j=0;j<3;j++){
     a.min[j]=Math.min(a.min[j],data[i+j])
     a.max[j]=Math.max(a.max[j],data[i+j])
    }
   }
   node.extras={detail:true,use:'bridge',arcade:true}
  }else{
   const [x,y,z]=node.translation,[e,n,h]=shift([x,-z,y])
   node.translation=[e,h,-n]
   node.extras={detail:true,teaSeats:seats(r.teaSeats),planting:group(r.planting),pools:group(r.pools)}
  }
 }
 const d=Buffer.from(JSON.stringify(doc)),dlen=(d.length+3)&~3
 const header=Buffer.alloc(dlen+20,32)
 file.copy(header,0,0,20)
 d.copy(header,20)
 header.writeUInt32LE(dlen,12)
 const glb=Buffer.concat([header,file.subarray(20+n)])
 glb.writeUInt32LE(glb.length,8)
 const br=brotliCompressSync(glb,{params:{[constants.BROTLI_PARAM_QUALITY]:7}})
 save(name+'.glb.br',br)
 console.log(name,doc.nodes.length,'objects',glb.length,'bytes ->',br.length)
}
for(const kind of ['material','sky']){
 mkdirSync(dir+kind,{recursive:true})
 const source='city/v2/'+kind+'/'
 const refs=JSON.parse(read(source+'sources.json')).filter(t=>t.phase!=='haze')
 for(const r of refs){
  const path=r.file||r.phase+'.hdr',data=read(source+path)
  assert.equal(createHash('md5').update(data).digest('hex'),r.md5)
  save(kind+'/'+path,data)
 }
 save(kind+'/sources.json',Buffer.from(JSON.stringify(refs,null,2)+'\n'))
}
produce(save)
write(dir+'manifest.json',JSON.stringify(record,null,2)+'\n')
console.log('Exported',Object.keys(record).length,'assets')
