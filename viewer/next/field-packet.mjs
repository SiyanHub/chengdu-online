// CDF1. Keep a compatible decoder for the Python preview and browsers without
// WebAssembly. Values are passed directly to the shader as unmodified bytes.
const invalid=()=>{throw new Error('地表数据格式无效')}
export function decodeField(buf, wasm){
 const data=new Uint8Array(buf)
 if(data.length<12||new DataView(buf).getUint32(0)!==0x43444631||data[7]!==3)invalid()
 const side=data[4]+256*data[5],log=data[6]
 if(![512,1024,2048].includes(side)||![4,5].includes(log))invalid()
 if(wasm?.cd_unpack_field){
  const start=wasm.cd_alloc(data.length)
  if(!start)invalid()
  new Uint8Array(wasm.memory.buffer,start,data.length).set(data)
  const at=wasm.cd_unpack_field()
  if(!at)invalid()
  return {side,rgba:new Uint8ClampedArray(wasm.memory.buffer,at,side*side*4)}
 }
 const w=1<<log,cols=side>>log,count=cols*cols
 let at=12
 const rgba=new Uint8ClampedArray(side*side*4)
 rgba.fill(255)
 for(let ch=0;ch<3;ch++){
  const fill=data[at++],mask=at
  at+=count>>3
  if(at>data.length)invalid()
  if(fill!==255)for(let j=ch;j<rgba.length;j+=4)rgba[j]=fill
  for(let k=0;k<count;k++){
   if(!(data[mask+(k>>3)]&(128>>(k&7))))continue
   if(at+w*w>data.length)invalid()
   const start=(Math.floor(k/cols)*side+k%cols)*w
   for(let r=0;r<w;r++){
    let j=(start+r*side)*4+ch
    for(let x=0;x<w;x++,j+=4)rgba[j]=data[at++]
   }
  }
 }
 if(at!==data.length)invalid()
 return {side,rgba}
}
export async function fieldBitmap(buf,api){
 const {side,rgba}=decodeField(buf,api)
 return createImageBitmap(new ImageData(rgba,side,side),{premultiplyAlpha:'none',colorSpaceConversion:'none'})
}