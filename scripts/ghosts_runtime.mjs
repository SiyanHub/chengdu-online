// Sparse preview. scripts/ghosts_export.py fills guarded records locally.
// Row and indexed triangle checks opt out on a changed model build.
import {DataTexture,Vector2} from 'three'
const records=/*PROPOSALS*/ []
const checked=new WeakMap()
function unique(rows,a,b){
 let seen=checked.get(rows)
 if(!seen){
  const ids=new Set(),twice=new Set()
  for(const row of rows){
   const id=row?.[1]
   if(ids.has(id))twice.add(id)
   else ids.add(id)
  }
  seen=twice
  checked.set(rows,seen)
 }
 return !seen.has(a)&&!seen.has(b)
}
function verify(mesh,[id,j,checksum]){
 const rows=mesh.userData.rows,row=rows[j],ix=mesh.geometry?.index?.array
 const points=mesh.geometry?.attributes?.position?.array
 if(row?.[1]!==id||!ix||!(points instanceof Float32Array))return false
 const first=j?rows[j-1]?.[0]:0,lo=first*3,hi=row[0]*3
 if(!Number.isInteger(lo)||!Number.isInteger(hi)||lo<0||lo>=hi||hi>ix.length)return false
 const saved=mesh.userData.disabled?.find(([start,v])=>start===lo&&v.length===hi-lo)?.[1]
 const xyz=new Uint32Array(points.buffer,points.byteOffset,points.length)
 let h=2166136261
 const mix=x=>{h=Math.imul(h^x,16777619)}
 const meta=JSON.stringify([first,row])
 for(let i=0;i<meta.length;i++)mix(meta.charCodeAt(i))
 for(let i=lo;i<hi;i++){
  if(saved&&ix[i]!==saved[0])return false
  const idx=saved?saved[i-lo]:ix[i],p=3*idx
  if(p+2>=xyz.length)return false
  mix(idx);mix(xyz[p]);mix(xyz[p+1]);mix(xyz[p+2])
 }
 return (h>>>0)===checksum
}
// The grey outline is a cosmetic wall-distance channel in the garden field.
// Upload a few rows only while one of these exact buildings is folded. The
// original image stays immutable, so a later restore needs no retained copy.
const linked=new WeakSet(),applied=new WeakMap()
function signature(values){
 let h=2166136261
 for(const b of values)h=Math.imul(h^b,16777619)
 return h>>>0
}
function readWindow(image,x,y,w,h){
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 const context=canvas.getContext('2d',{willReadFrequently:true})
 if(!context)return
 context.drawImage(image,x,y,w,h,0,0,w,h)
 return new Uint8Array(context.getImageData(0,0,w,h).data.buffer)
}
function tileBytes(image,[x,y,w,h,old,updated,encoded],enabled){
 if(image.width!==2048||image.height!==2048)return
 const bytes=readWindow(image,x,y,w,h)
 if(!bytes||signature(bytes)!==old)return
 if(enabled){
  const text=atob(encoded)
  let ptr=0
  for(let i=0;i<text.length;){
   let red=text.charCodeAt(i++),run=1
   if(!red){run=text.charCodeAt(i++);red=text.charCodeAt(i++)}
   for(let n=0;n<run;n++,ptr+=4)if(red)bytes[ptr]=red
  }
  if(ptr!==bytes.length||signature(bytes)!==updated)return
 }
 return bytes
}
// surface_model.py multiplies class colours by two blurred footprint masks.
// Undo only this outline's contribution. Keep the original neighbours and
// all real-time lighting. The satellite texture never enters this function.
function groundBytes(image,[x,y,w,h,n,expected,hash,W,H,ox,oy,encoded],enabled){
 if(image.width!==n||image.height!==n)return
 const bytes=readWindow(image,x,y,w,h)
 if(!bytes||!enabled)return bytes
 const pairs=atob(encoded),scale=n/2048,mask=new Uint8Array(W*H)
 for(let i=0;i<mask.length;i++)mask[i]=(pairs.charCodeAt(i>>2)>>(2*(i&3)))&3
 const total=new Uint16Array(W*H),remain=new Uint16Array(W*H)
 // 5/2700 per cell in the 9x9 box, with another 93/2700 in the inner 3x3.
 for(let v=4;v<H-4;v++)for(let u=4;u<W-4;u++){
  const at=v*W+u
  for(let b=-4;b<=4;b++)for(let a=-4;a<=4;a++){
   const c=mask[at+b*W+a]
   if(!c)continue
   const weight=Math.abs(b)<2&&Math.abs(a)<2?98:5
   total[at]+=weight
   if(c===2)remain[at]+=weight
  }
 }
 const values=new Uint8Array(w*h),sums=[0,0,0]
 let count=0
 for(let v=0,s=0;v<h;v++)for(let u=0;u<w;u++,s++){
  const a=(u+ox+.5)/scale-.5,b=(v+oy+.5)/scale-.5,i=Math.floor(a),j=Math.floor(b)
  const dx=a-i,dy=b-j,k=j*W+i
  const interp=p=>(p[k]*(1-dx)+p[k+1]*dx)*(1-dy)+(p[k+W]*(1-dx)+p[k+W+1]*dx)*dy
  const old=interp(total),next=interp(remain)
  values[s]=Math.round(510*(old-next)/(2700-next))
  if(values[s]>=175){
   for(let c=0;c<3;c++)sums[c]+=bytes[s*4+c]
   count++
  }
 }
 if(!count||signature(values)!==hash||sums.some((s,i)=>Math.abs(s/count-expected[i])>2))return
 for(let s=0;s<values.length;s++)if(values[s]){
  const gain=510/(510-values[s])
  for(let i=s*4;i<s*4+3;i++)bytes[i]=Math.min(255,Math.round((bytes[i]+.5)*gain))
 }
 return bytes
}
function updateRegion(renderer,texture,region,enabled,convert){
 if(!texture?.image||texture.flipY||!renderer.copyTextureToTexture)return
 const last=applied.get(texture)
 if(last?.version===texture.version&&last?.context===renderer.properties){
  if(last.enabled===enabled||last.unsupported)return
 }else if(!enabled)return
 const state={enabled,version:texture.version,context:renderer.properties}
 applied.set(texture,state)
 try{
  const data=convert(texture.image,region,enabled)
  if(data){
   const [x,y,w,h]=region,small=new DataTexture(data,w,h)
   try{renderer.copyTextureToTexture(small,texture,null,new Vector2(x,y))}
   finally{small.dispose()}
   return
  }
 }catch{
  // Environments without canvas readback keep the unmodified layer.
 }
 state.unsupported=true
 if(!enabled)texture.needsUpdate=true
}
function attachCourt(land,aliases,id,region){
 const mesh=land?.children?.[0]
 if(!mesh||!aliases||!region||linked.has(mesh))return
 linked.add(mesh)
 const previous=mesh.onBeforeRender
 mesh.onBeforeRender=function(renderer){
  previous.apply(this,arguments)
  const enabled=aliases.has(id),data=land.userData
  updateRegion(renderer,data.court?.uCourt.value,region[0],enabled,tileBytes)
  updateRegion(renderer,data.street,region[1],enabled,groundBytes)
 }
}
export function ghostPairs(tiles,enabled=true){
 const pairs=[]
 if(!enabled||!tiles.on||tiles.review||tiles.mode!=='normal')return pairs
 for(const [key,count,source,keep,region]of records){
  const tile=tiles.tiles.get(key),blocks=tile?.blocks,m=blocks?.children?.[0],rows=m?.userData?.rows
  if(!rows||rows.length!==count||blocks.visible===false||m.visible===false)continue
  if(!unique(rows,source[0],keep[0])||!verify(m,source)||!verify(m,keep))continue
  attachCourt(tile.land,tiles.places?.ghosts,source[0],region)
  pairs.push([source[0],keep[0]])
 }
 return pairs
}
