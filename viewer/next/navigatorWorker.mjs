// This worker has its own graph and WebAssembly memory. The renderer never
// sees pointers into that memory, and a long search cannot stall driving.
export function install(api,bytes){
 const header=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 const reserved=api.cd_nav_reserve(bytes.byteLength)
 if(!reserved)throw Error('Graph size')
 new Uint8Array(api.memory.buffer,reserved,bytes.byteLength).set(bytes)
 const links=api.cd_nav_install()
 if(links<=0||links!==header.getUint32(8,true))throw Error('Graph version')
 const names=[],read=new TextDecoder()
 let p=24
 for(let i=0,n=header.getUint32(16,true);i<n;i++){
  const length=header.getUint16(p,true)
  p+=2
  names.push(read.decode(bytes.subarray(p,p+length)))
  p+=length
 }
 return {api,names,links,pointCount:header.getUint32(12,true)}
}

export function drawData({api,links,pointCount}){
 const points=new Float32Array(2*pointCount),deck=new Float32Array(pointCount)
 const offset=new Uint32Array(links+1),flags=new Uint8Array(links),width=new Uint8Array(links)
 let i=0
 for(let n=0;n<links;n+=1024){
  const pointer=api.cd_nav_map(n)
  const words=new Uint32Array(api.memory.buffer,pointer),raw=new Float32Array(api.memory.buffer,pointer)
  let j=0
  for(let k=n;k<Math.min(links,n+1024);k++){
   const packed=words[j++],end=i+(packed>>>16)
   flags[k]=packed&255;width[k]=(packed>>>8)&255;offset[k]=i
   for(;i<end;i++){
    points[i*2]=raw[j++];points[i*2+1]=raw[j++];deck[i]=raw[j++]
   }
  }
 }
 if(i!==pointCount)throw Error('Map length')
 offset[links]=i
 return {points,deck,offset,flags,width}
}

export function solve(graph,query){
 const {api,names}=graph
 const count=api.cd_nav_query(...query)
 if(count<1)return {error:count}
 const rows=new Float32Array(api.memory.buffer,api.cd_nav_data(),count*8).slice()
 // Transfer only street names referenced by this particular route.
 const table={}
 for(let i=6;i<rows.length;i+=8)table[rows[i]]=names[rows[i]]||''
 return {rows,names:table}
}

async function load(){
 const [wasm,file]=await Promise.all([fetch('./engine.wasm'),fetch('/city/v2/route/drive.bin')])
 if(!wasm.ok||!file.ok)throw Error('Missing local route assets')
 const [loaded,bytes]=await Promise.all([
  WebAssembly.instantiateStreaming(wasm,{}),
  new Response(file.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 ])
 return install(loaded.instance.exports,new Uint8Array(bytes))
}

if(typeof self!=='undefined'&&typeof document==='undefined'){
 let ready,latest
 self.onmessage=async({data:{id,query,map}})=>{
  if(!map)latest=id
  try{
   const graph=await (ready??=load())
   if(map){
    const data=drawData(graph)
    self.postMessage({map:data},Object.values(data).map(a=>a.buffer))
    return
   }
   if(latest!==id)return
   const response=solve(graph,query)
   self.postMessage({id,...response},response.rows?[response.rows.buffer]:[])
  }catch{
   ready=null
   self.postMessage({id,map,error:-1})
  }
 }
}
