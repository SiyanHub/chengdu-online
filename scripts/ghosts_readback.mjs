/** Verify lossless return to the original local pixels in the actual GPU
 * textures. Only test tools need the temporary framebuffer. */
export function checkField({key,src,corrected,ambient,spec}){
 const q=window.cityQA,renderer=q.renderer
 const record=spec||window.ghostSpec.find(r=>r[2][0]===src)
 const [x,y,w,h,old,next]=record[4][ambient?1:0]
 const tile=q.tiles.tiles.get(key)
 const tex=ambient?tile.land.userData.street:tile.land.userData.court.uCourt.value
 const gl=renderer.getContext(),gpu=renderer.properties.get(tex).__webglTexture
 const frame=gl.createFramebuffer()
 const saved=gl.getParameter(gl.READ_FRAMEBUFFER_BINDING)
 const data=new Uint8Array(w*h*4)
 try{
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,frame)
  gl.framebufferTexture2D(gl.READ_FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,gpu,0)
  if(gl.checkFramebufferStatus(gl.READ_FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Incomplete field')
  gl.readPixels(x,y,w,h,gl.RGBA,gl.UNSIGNED_BYTE,data)
 }finally{
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER,saved)
  gl.deleteFramebuffer(frame)
 }
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 const context=canvas.getContext('2d',{willReadFrequently:true})
 context.drawImage(tex.image,x,y,w,h,0,0,w,h)
 const raw=context.getImageData(0,0,w,h).data
 let hash=2166136261,source=2166136261,count=0
 for(let n=0;n<data.length;n++){
  hash=Math.imul(hash^data[n],16777619)
  source=Math.imul(source^raw[n],16777619)
  if(data[n]===raw[n])continue
  if((ambient?n%4===3:n%4!==0)||data[n]<raw[n]||!corrected)throw Error('Unexpected non-wall change '+[src,ambient,n,data[n],raw[n]])
  if(n%4===0)count++
 }
 if(!ambient&&((source>>>0)!==old||(hash>>>0)!==(corrected?next:old)))
  throw Error('Unexpected wall field '+[src,corrected,source>>>0,hash>>>0,old,next])
 if(ambient&&corrected&&!count)throw Error('Ambient pass absent '+src)
 return {changed:count,hash:hash>>>0,bytes:data.length,textures:renderer.info.memory.textures}
}
