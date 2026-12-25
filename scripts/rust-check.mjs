/** Exercise the actual compiled geometry core and compare to the legacy renderer.
 * This checks all samples including unmapped classes, long commercial blocks and temples. */
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {strict as assert} from 'node:assert'
import {glb} from './plates.mjs'
import {wallIndex} from '../viewer/next/wall.mjs'
import {apartmentCode} from '../viewer/next/aptstyle.mjs'
import {usage,installCore,configure,runtime,plan,level,address,citySurface,project} from '../viewer/next/engine.mjs'
const root='city/v2/',file=k=>JSON.parse(read(k,'utf8')),tiles=file('city/index.json'),stats=file(root+'summary.json')
await installCore(read('viewer/next/engine.wasm'))
configure(tiles,file('city/elevation.json'),read('city/elevation.bin'))
assert.equal(runtime(),'rust-201')
assert(Math.hypot(...project(false,...tiles.origin,tiles.origin))<1e-6)
let q=plan(0,0,700,-506,639)
assert.equal(q[0],'0_0')
for(const [e,n] of [[0,0],[1800,-7500],[909,-68244],[40674,2256],[-72195,18063]]){
 const ll=project(true,e,n,tiles.origin),en=project(false,...ll,tiles.origin)
 assert(Math.hypot(e-en[0],n-en[1])<.00001)
 assert(Number.isFinite(level(e,n)))
}
const source=s=>['doc','osm'].includes(s)?1:['cb','match','grid'].includes(s)?2:s==='floor'?3:['blend','narrow','thin','near','sky'].includes(s)?5:4
const house=new Set(['apartments','house','residential','detached','bungalow','semidetached_house','terrace','dormitory'])
const start=performance.now()
const snapshot=file('checks/v2/addresses.json')
let queries=0,refs=0,ms=0,walltime=0
for(const [k,n]of Object.entries(snapshot.shards)){
 const data=read(root+'find/'+k+'.bin')
 assert.equal(data.length,18*n)
 for(const idx of [0,n>>1,n-1]){
  const id=data.readUInt32LE(idx*18)
  assert.equal(address(data,id),idx*18);queries++
 }
 assert.equal(address(data,4294967295),-1)
}
const selected=process.argv.slice(2)
const chosen=selected.length?selected:Object.keys(file(root+'geometry.json'))
let unreferenced=0
for(const key of chosen){
 const base=root+'solid/'+key
 const {doc,attr}=glb(base+'.glb'),obj=doc.meshes[0].primitives[0],ptr=obj.attributes
 const p=attr(ptr.POSITION),ix=attr(obj.indices),N=attr(ptr.NORMAL),U=attr(ptr.TEXCOORD_0)
 const rows=file(base+'.json'),forms=read(base+'.form'),style=read(base+'.bin'),tone=read(base+'.tint')
 const t=performance.now()
 const a=citySurface(rows,style,tone,forms,ix,p,N,U,source,house)
 const ts=performance.now();ms+=ts-t
 assert.equal(a.wallOffsets.length,rows.length+1)
 const visited=new Uint8Array(p.length/3)
 let j=0,wall=0
 for(let r=0;r<rows.length;r++){
  const row=rows[r],lim=row[0]*3,code=6*r,off=4*r
  assert.equal(a.wallOffsets[r],wall)
  const fc=apartmentCode(forms[r],style[code],style[code+3],style[code+1])
  const S=(row[1]==='w475895964'||row[1]==='w475895965')?0:source(row[5])
  const H=row[7]==='cbResidential'?1:house.has(row[7])?2:0
  const unit=(Math.imul(Math.round(row[10]*3.7),569)^Math.imul(Math.round(row[11]*2.8),737))&255
  let max=0,theta=0
  for(let i=j;i<lim-5;i+=3){
   const id=wallIndex(ix,i,p)
   if(id<0)continue
   if(a.wallBases[wall++]!==id)throw Error('Wall drift '+key+' '+row[1])
   const o=id*3,dx=p[o+3]-p[o],dz=p[o+5]-p[o+2],l=dx*dx+dz*dz
   if(l>max){max=l;theta=Math.atan2(dz,dx)}
   i+=3
  }
  if(a.wallOffsets[r+1]!==wall)throw Error('Offset '+row[1])
  const span=Math.max(1,Math.round(Math.sqrt(max)/2.65)),angle=Math.round(255*((theta/Math.PI+2)%1))
  for(;j<lim;j++){
   const v=ix[j],k=v*4
   if(visited[v])continue
   visited[v]=1;refs++
   if(a.form[v]!==fc||a.klass[v]!==S||a.housing[v]!==H)throw Error('Style '+row[1])
   const y=N[3*v+1],t=2*(v-v%6+3)
   const bay=Math.abs(y)<.01&&v%6>=2&&U[t]>0?Math.min(255,Math.round(U[t])):0
   if(a.units[k]!==bay||a.units[k+1]!==style[code+4]||a.units[k+2]!== (bay?unit:style[code+5])||a.units[k+3]!==(bay?Math.min(255,Math.round(255*bay/span)):angle))throw Error('Dimensions '+key+' '+row[1]+' v='+v+' bay='+bay+' angle='+angle+' '+a.units.subarray(k,k+4))
   for(let i=0;i<4;i++)if(a.arch[k+i]!==style[code+i]||a.roof[k+i]!== (tone[off+3]&&y>.4?tone[off+i]:0))throw Error('Color '+row[1])
  }
 }
 unreferenced+=p.length/3-visited.reduce((a,b)=>a+b,0)
 assert.equal(ix.length,j);walltime+=performance.now()-ts
 if(usage.tiles%100===1)console.log(usage.tiles,key,usage.rows,usage.walls,Math.round(performance.now()-start))
}
if(!selected.length){assert.equal(usage.rows,stats.entries);assert.equal(usage.faces,stats.triangles);assert.equal(usage.tiles,stats.tiles)}
const report={...usage,engine:runtime(),verified:refs,unreferenced,addressHits:queries,surfaceMs:Math.round(ms),compareMs:Math.round(walltime),elapsedMs:Math.round(performance.now()-start)}
console.log(report)
write('checks/v2/rust-equivalence'+(selected.length?'-sample':'')+'.json',JSON.stringify(report,null,1))