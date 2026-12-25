import {workshop} from './engine.mjs'
// One private WebAssembly instance per save, freed after the Blob is handed
// to the browser. It never owns the live GPU buffers or changes the camera.
const encode=new TextEncoder()
const text=new TextDecoder()
const byte=v=>Math.round(Math.min(1,Math.max(0,v))*255)
export class Archive{
 constructor(name,extras){
  this.core=workshop();this.bytes=0;this.fragments=[];this.staged=[];this.stage=0
  this.total={boxes:0,windows:0,buildings:0,letters:0,fixtures:0,landmarks:0}
  this.send(1,0,encode.encode(JSON.stringify({name,extras})))
 }
 node(parent,name,extras,translation,links){
  return this.send(2,0,encode.encode(JSON.stringify({parent,name,extras,translation,...links})))
 }
 send(op,id,data){
  const m=this.core
  if(data){
   const ptr=m.cd_alloc(data.byteLength)
   if(!ptr)throw Error('单个部件过大')
   new Uint8Array(m.memory.buffer,ptr,data.byteLength).set(new Uint8Array(data.buffer,data.byteOffset,data.byteLength))
  }
  return this.finishFragment(op,id)
 }
 finishFragment(op,id){
  const m=this.core,reply=m.cd_write(op,id)
  if(!reply){
   const s=text.decode(new Uint8Array(m.memory.buffer,m.cd_error(),m.cd_error_len()))
   console.error('GLB',op,id,s)
   throw Error(s.includes('size limit')?'街区细节过多，请改用单栋导出':'模型写入失败，请检查建筑数据')
  }
  const len=m.cd_fragment_len()
  if(len){
   const view=new Uint8Array(m.memory.buffer,m.cd_fragment(),len)
   if(op===6)return new Blob([view,...this.fragments,...this.staged],{type:'model/gltf-binary'})
   this.staged.push(view.slice());this.bytes+=len;this.stage+=len
   if(this.stage>2048000){this.fragments.push(new Blob(this.staged));this.staged=[];this.stage=0}
  }
  return reply-1
 }
 end(){
  const result=this.send(6,0)
  this.core=null;this.staged=null;this.fragments=null;return result
 }
 // Indexed source span. Keep positions as local f32 and subtract the
 // double precision building origin before casting any city-wide offsets.
 mesh(id,g,first,end,delta,options={}){
  const indices=g.index.array.subarray(first,end)
  if(!indices.length)return
  let start=Infinity,last=-1
  for(let i=0;i<indices.length;i++){
   const ix=indices[i];if(ix<start)start=ix;if(ix>last)last=ix
  }
  if(start>=last)return
  const count=last+1-start
  const {position:p,normal:n,color:c,uv,lane,roofTone}=g.attributes
  const lamp=lane||g.attributes.lamp
  const {ground=false,clip=0,floor=false,top=0,land=false,glow=false,wall,origin=[0,0,0],u=1,v=0,k=1}=options
  const useUV=uv&&!ground
  const flags=(useUV?1:0)|(lamp?2:0)|(ground?4:0)|(floor?8:0)|(land?16:0)|(glow?32:0)|(indices.BYTES_PER_ELEMENT===2?64:0)|(wall!=null?128:0)|(roofTone?256:0)|(lane?512:0)
  const length=64+count*(28+(useUV?8:0)+(lamp?4:0)+(roofTone?4:0))+indices.byteLength
  const m=this.core,ptr=m.cd_alloc(length)
  if(!ptr)throw Error('单个构件文件过大')
  const memory=m.memory.buffer,view=new Uint8Array(memory,ptr,length)
  const header=new DataView(memory,ptr,64)
  const sizes=[count,indices.length,flags,start]
  for(let j=0;j<4;j++)header.setUint32(4*j,sizes[j],true)
  const frame=[...delta,clip,u,v,k,top,0,origin[0],origin[2],0]
  for(let j=0;j<12;j++)header.setFloat32(16+j*4,frame[j],true)
  header.setUint32(48,wall||0,true)
  let pos=64
  const append=a=>{view.set(new Uint8Array(a.buffer,a.byteOffset,a.byteLength),pos);pos+=a.byteLength}
  const plane=(a,size)=>append(a.array.subarray(start*size,(last+1)*size))
  plane(p,3)
  if(n?.array instanceof Float32Array)plane(n,3)
  else{
   const sub=new Float32Array(count*3)
   if(n)for(let j=0;j<count;j++){
    const i=j+start;sub[3*j]=n.getX(i);sub[3*j+1]=n.getY(i);sub[3*j+2]=n.getZ(i)
   }
   append(sub)
  }
  if(c?.itemSize===4&&c.array instanceof Uint8Array)plane(c,4)
  else if(c){
   for(let i=start;i<=last;i++){
    view[pos++]=byte(c.getX(i));view[pos++]=byte(c.getY(i));view[pos++]=byte(c.getZ(i));view[pos++]=255
   }
  }else{view.fill(255,pos,pos+4*count);pos+=4*count}
  if(useUV)plane(uv,2)
  if(lamp)plane(lamp,4)
  if(roofTone)plane(roofTone,4)
  append(indices)
  if(pos!==length)throw Error('模型属性不匹配')
  this.finishFragment(3,id)
 }
 ground(png){this.send(5,0,png)}
}
export class Panels{
 constructor(file,parent,name,offset,lod){
  this.file=file;this.parent=parent;this.name=name;this.offset=offset;this.lod=lod
  this.count=0;this.data=new Float32Array(16*128)
  this.box=this.box.bind(this)
 }
 write(x,y,z,u,v,w,h,d,rgb,lit,grade,fall,shear,panes,accent){
  if(w<=0||h<=0||d<=0)return
  if(this.count===this.data.length){
   if(this.count>=16*4096)this.flush()
   else{const larger=new Float32Array(this.data.length*2);larger.set(this.data);this.data=larger}
  }
  const [cx,cy,cz]=this.offset
  this.data.set([x-cx,y-cy,z-cz,u,v,w,h,d,rgb,lit,grade,fall,shear,panes,this.lod,accent],this.count)
  this.count+=16
  if(panes)this.file.total.windows++;else this.file.total.boxes++
 }
 box(x,y,z,u,v,w,h,d,rgb,lit=0,grade=0,fall=0,suite=null,shear=0){
  this.write(x,y,z,u,v,w,h,d,rgb,lit,grade,fall,shear,0,0)
 }
 light(x,y,z,u,v,w,h,d,rgb,panes,accent){
  this.write(x,y,z,u,v,w,h,d,rgb,0,0,0,0,panes,accent)
 }
 flush(){
  if(!this.count)return
  this.id??=this.file.node(this.parent,this.name,{estimated:true,detailLevel:this.lod})
  this.file.send(4,this.id,this.data.subarray(0,this.count));this.count=0
 }
}
