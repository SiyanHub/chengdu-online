import {readGLB} from '../viewer/next/render.js'

// The portable edition serves GLB directly from a local Rust library.
// Static hosts support neither the library nor content negotiation. Fetch
// only the current stage's small gzip streams and decode before parsing.
export async function loadStage(keys,label){
 if(typeof PACKED_SCENES==='undefined')return Promise.all(keys.map(k=>readGLB('/city/v2/places/'+k+'.glb')))
 if(!('DecompressionStream' in window))throw Error('请使用支持网页解压的新版浏览器')
 const total=keys.reduce((n,k)=>n+PACKED_SCENES[k].size,0)
 let bytes=0
 const startup=document.getElementById('startup'),status=document.getElementById('startMsg')
 const progress=()=>{
  const percent=Math.min(100,Math.floor(bytes/total*100))
  startup.style.setProperty('--loaded',percent+'%')
  status.textContent=percent===100?'正在布置街区…':label+'　'+percent+'%　/　'+(total/1000000).toFixed(1)+' MB'
 }
 progress()
 return Promise.all(keys.map(async k=>{
  const source=PACKED_SCENES[k]
  const r=await fetch(source.url)
  if(!r.ok||!r.body)throw Error(label+' 下载失败，刷新页面重试')
  let read=0
  const counter=new TransformStream({transform(chunk,ctl){
   read+=chunk.byteLength;bytes+=chunk.byteLength
   if(read>source.size)throw Error('场景数据长度不符')
   progress()
   ctl.enqueue(chunk)
  }})
  const stream=r.body.pipeThrough(counter).pipeThrough(new DecompressionStream('gzip'))
  const reader=stream.getReader(),raw=new Uint8Array(source.raw)
  let offset=0
  for(;;){
   const {done,value}=await reader.read()
   if(done)break
   if(offset+value.length>raw.length){await reader.cancel();throw Error('场景解压长度不符')}
   raw.set(value,offset);offset+=value.length
  }
  if(read!==source.size||offset!==raw.length)throw Error('街区数据不完整，刷新页面重试')
  return readGLB(k,undefined,undefined,undefined,undefined,undefined,raw.buffer)
 }))
}
