import {fieldBitmap} from './field-packet.mjs'
let wasm,chain=Promise.resolve()
// One job at a time per module so a grow or upload can never invalidate the
// ImageData of the preceding call before the browser owns its ImageBitmap.
self.onmessage=({data:{id,buf,module}})=>{
 chain=chain.then(async()=>{
  if(module&&!wasm){
   try{wasm=new WebAssembly.Instance(module,{}).exports}catch{wasm=undefined}
  }
  const image=await fieldBitmap(buf,wasm)
  self.postMessage({id,image,rust:!!wasm?.cd_unpack_field},[image])
 }).catch(e=>self.postMessage({id,error:e.message}))
}