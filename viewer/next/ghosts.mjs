// Sparse preview. scripts/ghosts_export.py fills guarded records locally.
// Row and indexed triangle checks opt out on a changed model build.
import {DataTexture,Vector2} from 'three'
const records=[["-1_-4",3610,["c672276",1333,566153466],["w1352577583",583,3213190948],[[1955,1770,49,37,1174153333,549089930,"AAQA+ewALwD37NbAAC0A9+3XwasAJADv/wAFAOT68dvFr5mDAA8AgwAPALLI3vT//wAEAOn89uDKtJ6LegAMAHqLi3pqAAsAkqO2zOL4////AAMA7f765M+7qpiJfHYAB3MAAQB2fImYmIl8dgAFc3R4gYaSoLHC1Of7////AAIA3fH//ezaybeompGMAAiJjJGaqKiakYwABYmKjpSco7G+z+Hy/v///AACAOr6///559bHua2nogAIn6Knrbm5raeiAAWfoKSpsbbCz93u/f///vAAAgD3AAT/9eXYy8G9uAAItbi9wcvLwb24AAW1trq/xczU4e77/vz69AACAPX+AAT//vfq3dfTzgAIy87T193d19POAAXLzNDV2eHn8vjx7enk4QACAAAI//rx7enkAAjh5Ont8fHt6eQABeHi5uvv9fr26t3X084AAgAAC//+/PoACPf6/P7///78+gAF9/j7/f/+9OXYy8G9AAMAACf/9+XVx7mtAAQAACb/+urYx7eomgAFAAAk//7w3cu5qJgABgAAJP/149G/rZqJAAYAACP/+urXxbOhjwAHAAAi//7w3cu5p5SCAAgAACH/9ePRv62aiQAKAAAf//rq18WzoY98AAoAAB//8d3LuaeUgnEACwAAHf/+7dfBrZqJdwALAAAe//zp072nkXxqAAsAAB7/+uTOuKKMdmAACwAAHv/34cu1n4lzAAwAAB7/+uTOuKKMdgANAAAd//zp072nkXwADQAAHf/+7dfBrZqJeQAMAAAe//Hdy7momIkADAAAHf/++urYx7eomgAMAAAY//77+PTv7fHy5dXFtaMADQAAFv/98ufi3tnX2+Ddz8CtAA8AABT/++7h1MzIw8HFysu+ABIAABL//e4AHgAAEP/+ACQAAAz/ACwA/wAdAA=="],[1961,1773,38,28,2048,[75,77,71],1400069613,50,40,6,6,"AAAAoKoKAKCqAgAAAAAAAKqqAACqKgAAAAAAAKCqCgCgqgIAAAAAAACqqgAAqioAAAAAAACgqgoAoKoCAAAAAAAAKgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAABUVQAAVVUBAAAAAABQVVVVUVVVVQAAAAAAVVVVVVVVVQUAAAAAUFVVVVVVVVUAAAAAAFVVVVVVVVUBAAAAAFBVVVVVVVUVAAAAAAAAVRUAQFVVAQAAAAAAUFUBAFRVFQAAAAAAAFUVAEBVVQEAAAAAAFBVAQBUVRUAgAAAAABVFQBAVVUBACoAAABQVQAAVFUFAKAKAAAAVQUAQFVVAICqAAAAVFUAAFVVBQCoCgAAQFUFAFBVVQCgqgAAAFRVAABVVQWAqgoAAEBVBQBQVVUAqKoAAABUVQAAAFQFAKoKAAAAQAUAAAAAAICqAAAAAAAAAAAAAACACgAAAAAAAAAAAAAAoAAAAAAAAAAAAAAAAAoAAAAAAAAAAAAAAKgAAAAAAAAAAAAAAKAKAAAAAAAAAAAAAACqAAAAAAAAAAAAAACoCgAAAAAAAAAAAACgqgAAAAAAAAAAAAAAqgoAAAAAAAAAAAAAgKo="]]],["1_-1",7627,["c504413",3661,4124360423],["w1357138780",2415,1984475024],[[1980,90,43,22,2289140936,4037254154,"ACEAori2samkngAjAJGnvcvFv7q0raEABAD/9uAAGQCDma3B19nVz8WynAADAP//+uTPu6oAFQB0iZ60yd3t6dnDrZcAAgD////97NrJt6eYiwARAGR4jqS6z+T47NbAqpQAAgAABP/559bGt6qemZGMhoF4dG5pYF1WUAACAExbboKUqb/V6vvs1sCqlAACAAAF//Xl1sm7tK2nopyUjomDfHZxa2ReXWBqeouessXZ7/7t18GrlQABAAAG//7159rPycG9trGppJ6ZkYyGgXh0c3Z8iZiqu8/i9fvw28WvmYMABv/9+/Tr5N3X0szFv7q0raeinJSOiomMkZqot8na5+vm4t3KtJ6I/////vXv6+bi4ubo6Ofh2dXPycG9trGppKCfoqetucfU19bV0MzLyLWfif//+vDj2dXQzMzQ1dnj7e/q5N3X0szFv7q2tbi9wcbKxcHAv7q2tbSuoIr+9+rd0cW/ura2ur/F0d/t9urd19POy8rGwsDAvbi1tK+rqqmkoJ+emZWNAAEA5djLv7OppKCgpKmzwM7d5djLwb24tbWyraqqp6KfnpmVlJOOiomIg39+AAMAua2hlI6Kio6Uoa++ztbHua2nop+fnJeUlJGMiYiDf35+eHRzc25pAAcAgnh0dHiCkKCvwMm3qJqRjImJhoF+fnx2c3NuaWhoZF5dXQAMAF5kcYGQobO7qpiJfHZzc3FraGhnYF1dABUAU2JxgpSptJ6LempgXV1dAB0AU2R4jqSvmYNuACQAdIqgq5V/ACYAiqCqlAAoAKStACoAsgAaAA=="],[3970,182,77,39,4096,[69,73,65],2952424433,51,32,12,12,"AAAAAKoCAAAAAKiqKgAAAKCqKgAAAAAAqgoAAACoqqoKAAAAAIACAAAAqqqqKgAAAAAAAAAAoKqqqgIAAAAAAAAAAKiqqqoAAAAAAAAAAACAqqoqAAAAAAAAAAAAAKCqAgAAAAAAAAAAAAAAqgAAAAAAAAAAAAAAACAAAAAAoAoAAAAAAAAAAAABAKgCAAAAAAAAAFVVAACqAAAAAAAAVVVVFQCAKgAAAABVVVVVVRUAoAoAAFVVVVVVVVUFAKACAABVVVVVVVVVAQAAAABAVVVVVVVVVQAAAAAAUFVVVVVVVQEAAAAAAEBVVVVVAAAAAAAAAABQVVUAAAAAAAAAAAAAVAAAAAAAAAAAAAAAAAAAAAAAAACqCgAAAAAAAAAAgKqqqgIAAKgAAACgqqqqqqoAAIAqAACAqqqqqqoqAACgAAAAoKqqqqqqKgAAAAAAAKiqqqqqqgoAAAAAAACoqqqqqqoCAAAAAAAAqqqqqgoAAAAAAAAAgKqqAgAAAAAAAAAAAKAAAAAAAAAAAAAAAAAAAAAAAAAA"]]],["2_0",9178,["c1614184",2871,1966650926],["w1588214169",1549,1289613016],[[268,298,36,23,4267123396,820545070,"ABwAngAiAImcjgAQAFcADwBziZqKdAAKAGpgXV1gXkgABgBSAAUATGB2jJuJcwAHAKqYiXx2c3N0ZFNIR0dDPkxTPgADAD5TaXyRnop0XgAGALeompGMiYmCcWReXV1WU1tbTEdHR0xbboOZo454ZAAFAMLHua2nop+ekIJ4dHNxa2luamBdXV1ganqLnqmUgnFkAAQAz9jLwb24ta+hlI6KiYaBf4N8dnNzc3Z8iZiqs6GQgngAAwDO3ejd19POysCzqaSgn5yXlZiRjImJiYyRmqi3wK+hlI6KAAIA3Oz48e3p5N7Rxb+6trWyrausp6Kfn5+ip625x87As6mkmQACANnv///+/Prw49nV0MzLyMPBwb24tbW1uL3By9jf0cW/s54AAgDV6/0ABP/+9e/r5uLh3tnX19POy8vLztPX2+Dh3tnOu6qYAAEA0Ob7AAf//fv49/Tv7e3p5OHh4NvX087Ly8zQ08m3qAACAOL4AA3//v78+vHl2MvBvbi1tba6v8C+uK0AAQDk+gAQ//nn1se5raein5+gpKmqqqoAAgDp/AAP//3s2sm3qJqRjImJio6TlJQAAwDt/gAP//rkz7uqmIl8dnNzdHh+fgAEAPEAEP/24Mq0not6amAACgD6ABD/8dvFr5mDAA0A/gAK//7+/v///u3XwauVAA4AAAf//fr28e3s7fH2+ezWwKoAEAAABf/57OTg29fW19vg5OfWwAASAP///vXnAAoA2gARAA=="],[543,597,62,38,4096,[71,75,60],1816049510,44,32,13,13,"qgKAAqqAKgAAAACqAIACqoAqAAAAACoAgAKqgCoAAAAAKgCAAqqAKgAAoKoKAKAAKoAKAACgqgIAoAAqgAoAAKCqAgCgACqACgAAoKoAAAAAKoAKAAAAAAAAAAAqgAoAAKgqAAAAACqACgAAqKoAAAAAAAAAAACoqgAAQFVVVVVVAQAAAABAVVVVVVUBAAAAAEBVVVVVVQEAqAAAQFVVVVVVAQCoAABAVVVVVVUBAAAAAEBVVVVVVQEAAAAAQFVVVVVVAQAAAABAVVVVVVUAAAAAAEBVVVVVVQAAAAAAAABQVVVVAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACgqqqqAAAAAAAAAKCqqqoAAAAAAAAAoKqqqgAAAAAAAACgqqqqAAAAAAAAAKCqqqoAAAAAAAAAoKqqqg=="]]],["5_-2",3617,["c3450687",3083,1299462100],["w1354148249",406,3368921949],[[852,2000,26,34,1161267865,733873305,"AAgAmQAYAIOZlAAWAGl/lZcAFQBTaX+VnIYAEwBLW26DmaOQABIAUVtqeoueq5qGAA8ASFNibnqImKq0o5B8AA0AU1tkcYCLmKe3wK2ahgANAGlueIKQnqq3xsq2o5B8AA0Ag4uUoa+7ydbUwK2ahnMADACZnqizwM3a593KtqOSgQANALS7xdHf7Pbn1MKxoJKGgQAMAM/Z4/D8/vLhz76xo5yXlJcACgDP4/D9///97t3Pwrayraqtsq0ACQDV5ff////77uHUzMjDwMPEsgAKANjq+v////3y5+Le2dbZzLajAAkAy93w/v////77+PTv7ObUwK0ACgDR4/UACP/+8d3KtqMACQDF2ez9AAj/+ufUwK2aAAkAzuHy/gAH//7x3cq2owAKANTm+QAI//rn1MCtmgAKANrs/QAH//7x3cu5qAAKAM7h8v4AB//66tjHtqQACgDU5vkACP/14sy2AAwA2uz9AAf/+uTOuAANAOHy/gAG//zp070ADQDU5vkABv/+7dfBAA4A2uz9AAb/8d3KAA8A4vUABv/659QADwDZ7P0ABf/+8d0AEADk+gAE//768eQAEQD2///++vHnABMA8f/68efdABUA9+rdAAYA"],[849,2001,27,30,2048,[63,68,61],3833720631,39,42,6,6,"qKoAgAAAAACAKqiqAAAAAACAqgqoKgAAAAAAqqoCqCoAAAAAqKqqAKoqAAAAoKqqKgCqCgAAgKqqqgoAqgoAAKiqqqoCgKoKAACqqqoqAICqAgAAqqqqAACACgAAgKqqAgAAoAAFAICqCgAAAABQAQCgKgAAAABAVQEAoAAAAAAAVFUBAAAAACAAAFRVAQAAAAAoAABUVQAAAACACgAAVVUAAAAAqgoAAFVVAAAAoKoKAABVVQAAAKiqAgAAVVUAAACoqgIAQFUVAAAAqqoCAEBVFQAAAKoqAABAVRUAAACqAgAAQFUVAAAACoAAAFBVBQAAgAAqAABQVQUAAACgKgAAUFUFAACAqioAAFBVBQAAoKoKAABUVQEAAKCqCgAAVAUAAACoqgoAAFQAAAAAqKoCAAAEAAAAAKiqAgAAAAAAAACqqgIAAAAAAAAAqqoAAAAAAAAAAKqqAAAAAAAAAICqqgAAAAAAgACAqioAAAAAACAAgKoqAAAAAAAoAKCqAgAAAAAAKgCgCgAAAAAAgAoAoAAAAAAAAAA="]]]]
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
