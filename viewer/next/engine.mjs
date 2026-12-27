/* Shared Rust core. No long-lived typed views into WebAssembly.Memory.
 * Rebinding after memory.grow is mandatory on large mixed residential tiles. */
let api,moduleCore,ready=false
export const usage={tiles:0,rows:0,faces:0,vertices:0,walls:0,queries:0,projections:0,dem:0,layouts:0,packets:0}
export const runtime=()=>api?'rust-'+api.cd_version():'compatible'
function upload(bytes){
 const start=api.cd_alloc(bytes.byteLength)
 if(!start&&bytes.byteLength)throw Error('模型数据超过单次容量')
 new Uint8Array(api.memory.buffer,start,bytes.byteLength).set(new Uint8Array(bytes.buffer??bytes,bytes.byteOffset||0,bytes.byteLength))
 return start
}
export async function installCore(payload){
 const {instance,module}=await WebAssembly.instantiate(payload,{})
 const engine=instance.exports
 if(engine.cd_version()!==201)throw Error('三维引擎版本不匹配')
 api=engine;moduleCore=module
}
export const canFabricate=()=>!!api?.cd_write
export const fieldModule=()=>moduleCore
export const workshop=()=>new WebAssembly.Instance(moduleCore,{}).exports
export async function startCore(native,config,metadata,relief){
 if(!native||new URLSearchParams(location.search).has('compat'))return
 const r=await fetch('./engine.wasm')
 if(!r.ok)throw Error('无法加载三维引擎')
 await installCore(await r.arrayBuffer())
 configure(config,metadata,relief)
}
export function configure(config,metadata,relief){
 upload(relief)
 if(!api.cd_relief(...metadata))throw Error('地形元数据不匹配')
 const tiles=Object.keys(config.tiles)
 const keys=new Int16Array(2*tiles.length)
 for(const [i,k] of tiles.entries()){
  const pair=k.split('_');keys[i*2]=Number(pair[0]);keys[i*2+1]=Number(pair[1])
 }
 upload(keys)
 if(api.cd_set_tiles()!==tiles.length)throw Error('分块索引不匹配')
 ready=true
}
export function project(inverse,a,b,origin){
 if(!api)return
 const at=api.cd_project(inverse?1:0,a,b,origin[0],origin[1])
 const q=new Float64Array(api.memory.buffer,at,2)
 usage.projections++
 return [q[0],q[1]]
}
export function level(x,n){
 if(!ready)return
 usage.dem++
 return api.cd_height(x,n)
}
export function plan(x,n,d,cx,cn){
 if(!ready)return
 const ptr=api.cd_select(x,n,d,cx,cn)
 const grid=new Int32Array(api.memory.buffer,ptr)
 const keys=[]
 for(let i=0;i<grid[0];i++)keys.push(grid[1+2*i]+'_'+grid[2+2*i])
 usage.layouts++
 return keys
}
export function address(buf,id){
 if(!api)return
 if(!Number.isInteger(id)||id<0||id>4294967295)return -1
 upload(buf);usage.queries++
 return api.cd_lookup(id)
}
export function citySurface(rows,style,tint,forms,ix,p,n,u,sourceCode,homeClass){
 if(!api)return
 if(!(p instanceof Float32Array)||!(n instanceof Float32Array)||!(u instanceof Float32Array))throw Error('模型属性格式有误')
 const v=p.length/3,count=rows.length,total=16+v*32+count*18+ix.byteLength
 const ptr=api.cd_alloc(total)
 if(!ptr)throw Error('分块过大')
 const memory=api.memory.buffer
 const view=new DataView(memory,ptr,total),bytes=new Uint8Array(memory,ptr,total)
 view.setUint32(0,v,true);view.setUint32(4,ix.length,true)
 view.setUint32(8,count,true);view.setUint32(12,ix.BYTES_PER_ELEMENT,true)
 let at=16
 function insert(a){bytes.set(new Uint8Array(a.buffer,a.byteOffset,a.byteLength),at);at+=a.byteLength}
 insert(p);insert(n);insert(u);insert(style)
 if(tint)insert(tint);else{bytes.fill(0,at,at+count*4);at+=count*4}
 for(let j=0;j<count;j++,at+=8){
  const r=rows[j]
  view.setUint32(at,r[0],true)
  bytes[at+4]=r[1]==='w475895964'||r[1]==='w475895965'?0:sourceCode(r[5])
  bytes[at+5]=r[7]==='cbResidential'?1:homeClass.has(r[7])?2:0
  bytes[at+6]=forms?.[j]||0
  bytes[at+7]=Math.imul(Math.round(r[10]*3.7),569)^Math.imul(Math.round(r[11]*2.8),737)
 }
 insert(ix)
 if(at!==total)throw Error('分块尺寸有误')
 const res=api.cd_surface()
 if(!res)throw Error('楼体网格与索引不一致')
 const edgeStart=api.cd_edges(),edgeLength=api.cd_edge_len()
 const data=new Uint8Array(api.memory.buffer,res,v*15).slice()
 const edges=new Uint32Array(api.memory.buffer,edgeStart,edgeLength).slice()
 usage.rows+=count;usage.tiles++;usage.vertices+=v;usage.faces+=ix.length/3;usage.walls+=edges[count]
 const boxes=api.cd_boxes?new Float32Array(api.memory.buffer,api.cd_boxes(),count*6).slice():null
 return {boxes,arch:data.subarray(0,4*v),units:data.subarray(4*v,8*v),roof:data.subarray(8*v,12*v),klass:data.subarray(12*v,13*v),form:data.subarray(13*v,14*v),housing:data.subarray(14*v,15*v),wallOffsets:edges.subarray(0,count+1),wallBases:edges.subarray(count+1)}
}

export function unpackCity(payload){
 const head=new DataView(payload)
 if(head.byteLength<40||head.getUint32(0,true)!==0x324d4443)throw Error('建筑分块格式无法识别')
 const total=head.getUint32(4,true)
 let pos=40
 const groups=[]
 for(let k=0;k<8;k++){
  const size=head.getUint32(8+k*4,true)
  if(pos+size>payload.byteLength)throw Error('建筑分块未读完')
  // Subtables live with their tile. A compact copy avoids keeping a full
  // concatenated response alive when only a small metadata table is in use.
  groups.push(payload.slice(pos,pos+size))
  pos+=Math.ceil(size/4)*4
 }
 if(pos!==payload.byteLength)throw Error('建筑分块长度有误')
 const [data,tint,attributes,field,form,zone,porch,glb]=groups
 const rows=JSON.parse(new TextDecoder().decode(data))
 if(total!==rows.length||tint.byteLength!==total*4||attributes.byteLength!==total*6||form.byteLength!==total||zone.byteLength!==total*2||porch.byteLength!==total*8)throw Error('对应表已变更')
 usage.packets++
 return [rows,new Uint8Array(tint),new Uint8Array(attributes),new Blob([field],{type:'image/png'}),new Uint8Array(form),new Uint16Array(zone),new Uint16Array(porch),glb]
}


export const cityEngine=()=>api
export function flightStep(...input){
 if(!api?.cd_fly)return
 const at=api.cd_fly(...input)
 usage.flight=(usage.flight||0)+1
 return new Float64Array(api.memory.buffer,at,8).slice()
}
