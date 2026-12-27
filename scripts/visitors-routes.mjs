/** Bake pedestrian profiles from the five shared landmark meshes.
 * Node 22+. The local Rust service provides city geometry one file at a
 * time. Only the output of --write goes into the browser bundle.
 */
import {readFileSync,writeFileSync} from 'node:fs'
import {brotliDecompressSync} from 'node:zlib'
import {strict as assert} from 'node:assert'
import {WalkGrid,hitPrism} from '../viewer/next/walknet.mjs'
import {footways,trafficSurface} from '../viewer/next/walkersPaths.mjs'
import {layout} from './visitors-sites.mjs'

const {abs,min,max,hypot,ceil,round,cos,sin,PI}=Math
const root='http://127.0.0.1:18763/city/v2/'
async function get(name){
 const f=await fetch(root+name)
 if(!f.ok)throw Error(name+' '+f.status)
 return Buffer.from(await f.arrayBuffer())
}
const file='viewer/next/visitorsPaths.mjs'
const opts=process.argv.slice(2)
const keys=opts.filter(q=>q[0]!=='-')
const sites=['wuhou','kuanzhai','town','daci','home']
const packs={}
function glb(buf,kind,ids=null,rows=null){
 const size=buf.readUInt32LE(12),bin=buf.subarray(28+size)
 const doc=JSON.parse(buf.subarray(20,20+size))
 const take=(i,n)=>{
  const a=doc.accessors[i],v=doc.bufferViews[a.bufferView]
  const Type={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
  return {array:new Type(bin.buffer,bin.byteOffset+(v.byteOffset||0)+(a.byteOffset||0),n*a.count),count:a.count,version:0}
 }
 const meshes=[]
 for(const [i,n]of doc.nodes.entries()){
  if(n.name==='Markings'||kind===1&&i)continue
  const p=doc.meshes[n.mesh].primitives[0],a=p.attributes
  const attributes={position:take(a.POSITION,3)},index=take(p.indices,1)
  if(a._LUMEN!=null)attributes.lamp=take(a._LUMEN,4)
  if(a._LANE!=null)attributes.lane=take(a._LANE,4)
  if(a.TEXCOORD_0!=null)attributes.uv=take(a.TEXCOORD_0,2)
  if(rows&&!i){
   let start=0
   for(const row of rows){
    const end=3*row[0]
    if(ids.has(row[1]))index.array.fill(0,start,end)
    start=end
   }
  }
  const [x,y,z]=n.translation||[0,0,0]
  const pos=doc.accessors[a.POSITION],position={x,y,z}
  const point=q=>({x:q[0],y:q[1],z:q[2]})
  const boundingBox={min:point(pos.min),max:point(pos.max)}
  const geometry={attributes,index,boundingBox}
  meshes.push([{position,geometry,visible:true,extras:n.extras||{},id:i},kind])
 }
 return {buf,bin,meshes}
}
function nearby(o,x,z,r){
 const p=o.position,b=o.geometry.boundingBox
 return p.x+b.min.x<=x+r&&p.x+b.max.x>=x-r&&p.z+b.min.z<=z+r&&p.z+b.max.z>=z-r
}
const tileKeys={
 wuhou:['0_0'],kuanzhai:['0_0'],town:['6_0','6_-1'],daci:['0_0'],home:['2_4','3_4']
}
const angle=PI*(3-Math.sqrt(5))
const gap=(a,b)=>hypot(a[0]-b[0],a[1]-b[1])
const lerp=(a,b,s)=>a.map((x,j)=>x+(b[j]-x)*s)
// Preserve corners and the height of uneven flagstones to 11 mm. A second
// independent pass checks the *rounded* endpoints and interpolated joins.
function reduce(points){
 const keep=[points[0]]
 function split(i,j){
  if(j-i>1){
   const a=points[i],b=points[j],dx=b[0]-a[0],dz=b[1]-a[1],d=dx*dx+dz*dz
   let best=1,k0=0
   for(let k=i+1;k<j;k++){
    const p=points[k],r=((p[0]-a[0])*dx+(p[1]-a[1])*dz)/max(d,1e-7)
    const error=max(abs(p[2]-a[2]-r*(b[2]-a[2]))/.011,hypot(p[0]-a[0]-r*dx,p[1]-a[1]-r*dz)/.019)
    if(error>best){best=error;k0=k}
   }
   if(k0){split(i,k0);split(k0,j);return}
  }
  keep.push(points[j])
 }
 split(0,points.length-1)
 return keep
}
function* samples(points,delta){
 yield points[0]
 for(let j=1;j<points.length;j++){
  const a=points[j-1],b=points[j],n=max(1,ceil(gap(a,b)/delta))
  for(let i=1;i<=n;i++)yield lerp(a,b,i/n)
 }
}
// The ordinary player probe has a smaller radius. Visit every covered cell
// and test the whole swept prism (shoe, opening fan, parcel, extended arms)
// with the same mesh exclusions and triangle clipping as WalkGrid.
function clearance(grid,x,z,y,r){
 const {X,Y,Z,high,low,kind}=grid.data
 const stamp=grid.mark??=new Uint32Array(grid.count)
 const tick=grid.tick=(grid.tick||0)+1,top=y+1.97,bottom=y+.096
 const left=Math.floor((x-r-grid.offsetX)*grid.inv),right=Math.floor((x+r-grid.offsetX)*grid.inv)
 const near=Math.floor((z-r-grid.offsetZ)*grid.inv),far=Math.floor((z+r-grid.offsetZ)*grid.inv)
 if(left<0||near<0||right>=grid.n||far>=grid.n)return false
 for(let j=near;j<=far;j++)for(let k=left;k<=right;k++){
  const cell=grid.cells[j*grid.n+k]
  if(!cell)continue
  for(let t=0;t<cell.length;t++){
   const i=cell[t]
   if(stamp[i]===tick)continue
   stamp[i]=tick
   if(high[i]<bottom||low[i]>top||!kind[i])continue
   const q=i*3
   if(hitPrism(X[q]-x,Y[q],Z[q]-z,X[q+1]-x,Y[q+1],Z[q+1]-z,
     X[q+2]-x,Y[q+2],Z[q+2]-z,bottom,top,r))return false
  }
 }
 return true
}
const border=Array.from({length:8},(_,i)=>[.382*cos(PI*i/4),.382*sin(PI*i/4)])
async function collect(key){
 const source=glb(await get('places/'+key+'.glb'),4)
 const publicMesh=glb(brotliDecompressSync(readFileSync('demo/art/'+key+'.glb.br')),4)
 assert(source.bin.equals(publicMesh.bin),key+' stage vertices differ')
 const models=source.meshes,anchor=models[0][0].position
 const delta=publicMesh.meshes[0][0].position
 const shift={x:delta.x-anchor.x,y:delta.y-anchor.y,z:delta.z-anchor.z}
 for(const [j,[m]]of models.entries()){
  const p=publicMesh.meshes[j][0].position
  for(const k of ['x','y','z'])assert(abs(p[k]-m.position[k]-shift[k])<.000018,key+' stage shape moved')
 }
 const trees=[],seats=[],ids=new Set()
 for(const [m]of models){
  for(const id of m.extras.replaces||[])ids.add(id)
  for(const [x,n,y,h,r]of m.extras.planting||[])trees.push({x,z:-n,y,h,r:max(.16,.046*r)})
  for(const [x,n,y,a,b]of m.extras.teaSeats||[]){
   const d=hypot(x-a,n-b)
   seats.push({x,z:-n,y,r:1.35},{x:a,z:-b,y,r:1.08},
    {x:x+1.07*(x-a)/d,z:-n-1.07*(n-b)/d,y,r:.83})
  }
 }
 const terrain=[],building=[],streets={loaded:new Map()}
 for(const tile of tileKeys[key]){
  terrain.push(...glb(await get('ground/'+tile+'.glb'),1).meshes)
  const rows=JSON.parse(await get('solid/'+tile+'.json'))
  building.push(...glb(await get('solid/'+tile+'.glb'),3,ids,rows).meshes)
  const street=glb(await get('streets/'+tile+'.glb'),5)
  streets.loaded.set(tile,{visible:true,children:[street.meshes[0][0]]})
 }
 const host={streets,places:{groups:new Map()},foot:{wayfinding:{near:()=>null}}}
 const center=key==='home'?-6.391:key==='town'?20:key==='daci'?-6:1
 const r={models:models.length,seats:seats.length/3,trees:trees.length,
  attempts:0,road:0,blocked:0,gap:0,tree:0,tea:0,stops:0,paths:0,m:0,n:0,retest:0,rejected:0,maxDrift:0}
 const fixed=key==='home',permit=[]
 const groundCache=new Map()
 function ground(x,z){
  if(fixed)return center
  const k=round(x/54)+'_'+round(z/54)
  let grid=groundCache.get(k)
  if(!grid){
   grid=new WalkGrid(terrain,round(x/54)*54,center,round(z/54)*54,28,34,34)
   groundCache.set(k,grid)
  }
  return (grid.floor(x,z,center-33,center+33)?.y??center)+.211
 }
 const cache=[]
 function region(x,z,y){
  for(const a of cache)if(abs(x-a.x)<11.45&&abs(z-a.z)<11.45&&abs(y-a.y)<1.52)return a
  const meshes=models.concat(building).filter(([m])=>nearby(m,x,z,12.6))
  const grid=new WalkGrid(meshes,x,y,z,12.61,2.63,5)
  const roads=footways(host,x,z,y,12.57).roads
  const close=o=>abs(o.x-x)<15&&abs(o.z-z)<15
  const out={x,z,y,grid,roads,trees:trees.filter(close),seats:seats.filter(close)}
  if(cache.length===4)cache.pop()
  cache.unshift(out)
  return out
 }
 // Height is inferred from the public paving, never the top of a table.
 function sample(x,z,w){
  const y=ground(x,z)
  const group=region(x,z,y),{grid,roads}=group
  const point=grid.floor(x,z,y-(fixed?.123:.45),y+(fixed?.18:.354))
  r.attempts++
  if(!point||point.kind!==4){r.gap++;return null}
  const floor=point.y
  if(group.seats.some(q=>abs(q.y-floor)<1.4&&hypot(q.x-x,q.z-z)<q.r+.093)){r.tea++;return null}
  if(group.trees.some(q=>q.y<floor+1.95&&q.y+q.h>floor+.05&&hypot(q.x-x,q.z-z)<w+q.r)){r.tree++;return null}
  if(trafficSurface(roads,x,z,floor)||border.some(([u,v])=>trafficSurface(roads,x+u,z+v,floor))){r.road++;return null}
  if(!clearance(grid,x,z,floor,w)){r.blocked++;return null}
  // Both sides of the stance need a floor. Some shops have a narrow
  // back ledge, and a column capital should not pass as a landing.
  for(const [u,v]of [[-.207,0],[.207,0],[0,-.207],[0,.207]]){
   const q=grid.floor(x+u,z+v,floor-.071,floor+.071)
   if(!q||q.kind!==4){r.gap++;return null}
  }
  return floor
 }
 const {lanes,places}=layout(key)
 const q=(a,n)=>round(a*n)
 const encode=([x,z,y])=>[q(x-anchor.x,1000),q(z-anchor.z,1000),q(y-anchor.y,1000)]
 const decode=([a,b,c])=>[anchor.x+a/1000,anchor.z+b/1000,anchor.y+c/1000]
 const stops=[],paths=[]
 for(const p of places){
  const [cx,cz]=p.point
  for(let i=0;i<48;i++){
   const rad=Math.sqrt(i/47)*p.search
   const x=cx+cos(angle*i)*rad,z=cz+sin(angle*i)*rad
   if(permit.some(a=>gap(a,[x,z])<1.26))continue
   const y=sample(x,z,.699)
   if(y==null)continue
   const encoded=encode([x,z,y]),[a,b,c]=decode(encoded)
   const final=sample(a,b,.674)
   if(final==null||abs(final-c)>.015)continue
   stops.push([p.role,...encoded,q(p.yaw,1000)])
   permit.push([a,b]);r.stops++
   break
  }
 }
 const clear=(x,z)=>!permit.some(a=>hypot(x-a[0],z-a[1])<1.172)
 function finish(points,spacing){
  if(points.length<27)return
  const coords=reduce(points).map(encode),line=coords.map(decode)
  let len=0
  for(let i=1;i<line.length;i++)len+=gap(line[i],line[i-1])
  if(len<5.61)return
  let maxDrift=0
  for(const [x,z,y]of samples(line,.113)){
   r.retest++
   const h=sample(x,z,.727)
   if(h==null||!clear(x,z)||abs(y-h)>.032){
    r.rejected++
    // One steep joint or projecting bollard should not cost an entire
    // arcade. Leave a gap at the cut and retest each half from scratch.
    if(points.length>80){
     const mid=Math.floor(points.length/2)
     finish(points.slice(0,mid-3),spacing)
     finish(points.slice(mid+3),spacing)
    }
    return
   }
   maxDrift=max(maxDrift,abs(y-h))
  }
  r.paths++;r.m+=len;r.n+=coords.length;r.maxDrift=max(r.maxDrift,maxDrift)
  paths.push([spacing,...coords.flat()])
 }
 for(const lane of lanes){
  let points=[]
  for(const [x,z]of samples(lane.p,.177)){
   const h=clear(x,z)?sample(x,z,.752):null
   if(h==null||points.length&&abs(h-points.at(-1)[2])>.041){
    finish(points,lane.spacing)
    points=[]
   }
   if(h!=null)points.push([x,z,h])
  }
  finish(points,lane.spacing)
 }
 r.m=round(r.m);r.maxDrift=q(r.maxDrift,1000)
 const roles={}
 for(const [role]of stops)roles[role]=(roles[role]||0)+1
 console.log(key,JSON.stringify({...r,roles}))
 assert(paths.length>4&&stops.length>3,key+' lacks safe paths')
 return {nodes:models.length,indices:models.reduce((s,[m])=>s+m.geometry.index.count,0),paths,stops}
}
for(const key of keys.length?keys:sites)packs[key]=await collect(key)
if(!keys.length){
 const rows=['// Generated by scripts/visitors-routes.mjs --write. Local millimetres from',
  '// the first mesh pivot, ordered X, Z, height. Headings are milliradians.',
  'export const visits={']
 for(const [key,v]of Object.entries(packs)){
  const lines=a=>a.map(t=>'   '+JSON.stringify(t)).join(',\n')
  rows.push(' '+key+':{nodes:'+v.nodes+',indices:'+v.indices+',paths:[',lines(v.paths),'  ],stops:[',lines(v.stops),'  ]},')
 }
 rows.push('}','')
 const output=rows.join('\n')
 if(opts.includes('--write'))writeFileSync(file,output)
 else assert.equal(readFileSync(file,'utf8').replaceAll('\r\n','\n'),output,'Visitor profiles have changed')
 console.log(file,output.length,'bytes')
}
