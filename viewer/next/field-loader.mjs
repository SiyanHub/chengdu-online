import {get,fieldData,fieldTexture} from './render.js'
import {fieldModule} from './engine.mjs'
import {fieldBitmap} from './field-packet.mjs'
let slot=null,sequence=0,disabled=typeof Worker==='undefined'
export const surfaceStats={rust:0,compatible:0,failover:0}
const waiting=new Map()
const failed=()=>{
 disabled=true
 const active=Array.from(waiting.values())
 waiting.clear()
 slot?.terminate()
 slot=null
 for(const q of active)q.retry()
}
function worker(){
 if(slot)return slot
 slot=new Worker(new URL('./field-worker.mjs',import.meta.url),{type:'module'})
 slot.onerror=failed
 slot.onmessageerror=failed
 slot.onmessage=({data:{id,image,rust,error}})=>{
  const task=waiting.get(id)
  if(!task){image?.close?.();return}
  waiting.delete(id)
  if(error){task.reject(Error(error));return}
  surfaceStats[rust?'rust':'compatible']++
  task.resolve(fieldTexture(image))
 }
 return slot
}
async function fetchPacket(path){
 const value=await (await get(path)).arrayBuffer()
 if(value.byteLength>13*1024*1024)throw Error('地表数据过大')
 return value
}
export async function sampleField(base,encoding){
 if(encoding!=='CDF1')return fieldData(base+'.png')
 const src=base+'.bin'
 const buf=await fetchPacket(src)
 if(disabled){
  surfaceStats.compatible++
  return fieldTexture(await fieldBitmap(buf))
 }
 return new Promise((resolve,reject)=>{
  const id=++sequence
  const retry=async()=>{
   surfaceStats.failover++
   try{
    resolve(fieldTexture(await fieldBitmap(buf.byteLength?buf:await fetchPacket(src))))
   }catch(e){reject(e)}
  }
  waiting.set(id,{resolve,reject,retry})
  try{worker().postMessage({id,buf,module:id===1?fieldModule():null},[buf])}
  catch{failed()}
 })
}