/** Independent checks of project-space housing geometry.
 * Requires the local Rust city service. No files are read outside that
 * service, and no changes are made to buildings or resident data.
 */
import assert from 'node:assert/strict'
import {footprint,decorate} from '../viewer/next/envelope.mjs'
import {linkPorch} from '../viewer/next/foyer.mjs'
import {matchFronts} from '../viewer/next/storefront.mjs'
import {fitting} from '../viewer/next/fittings.mjs'
import {variant} from '../viewer/next/roofs.mjs'
import {coat} from '../viewer/next/aptstyle.mjs'
import {opening} from '../viewer/next/homes.mjs'
import {casing,balcony,machine,houseDetail,regular,mailboxPier,dwellingView} from '../viewer/next/dwelling.mjs'
import {rack,rainhood} from '../viewer/next/alley.mjs'

const endpoint=process.env.CITY||'http://127.0.0.1:18763/city/v2/'
const get=async path=>{
 const response=await fetch(endpoint+path)
 if(!response.ok)throw Error(path+' returned '+response.status)
 return response
}
async function shapes(k,fronts){
 const base='solid/'+k
 const binary=async path=>(await get(path)).arrayBuffer()
 const rows=await (await get(base+'.json')).json()
 const buf=await binary(base+'.glb')
 const attrs=new Uint8Array(await binary(base+'.bin'))
 const form=new Uint8Array(await binary(base+'.form'))
 const porches=new Uint16Array(await binary('porches/'+k+'.bin'))
 const data=new DataView(buf),size=data.getUint32(12,true)
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,size)))
 function attribute(i){
  const a=doc.accessors[i],v=doc.bufferViews[a.bufferView]
  const T={5126:Float32Array,5125:Uint32Array,5123:Uint16Array}[a.componentType]
  return new T(buf,28+size+(v.byteOffset||0)+(a.byteOffset||0),v.byteLength/T.BYTES_PER_ELEMENT)
 }
 const {attributes,indices}=doc.meshes[0].primitives[0]
 const vertices=attribute(attributes.POSITION),index=attribute(indices),[x,,z]=doc.nodes[0].translation
 assert.equal(form.length,rows.length)
 assert.equal(porches.length,4*rows.length)
 const result=[]
 for(let i=0;i<rows.length;i++){
  const m=attrs[i*6]
  if(m!==2&&m!==3)continue
  const h=footprint(rows[i],i,index,vertices,attrs,i?rows[i-1][0]:0,x,z)
  if(!h)continue
  linkPorch(h,porches,i)
  h.form=form[i]
  matchFronts(h,fronts[k]?.[h.id])
  result.push(h)
 }
 return result
}
const report={tiles:0,houses:0,eligible:0,older:0,explicitLevels:0,excluded:0,mailboxSlots:0,
 samples:0,batches:0,maxDesktop:0,maxCompact:0,parts:0,fronts:0,links:0,
 distanceChecks:0,doorChecks:0,classes:{}}
function review(h){
 report.houses++
 const eye={x:h.x,z:h.z,y:h.base+1.62}
 if(!regular(h)){
  assert.equal(houseDetail(h,h.main,4,dwellingView(eye,112000)),null)
  report.excluded++
  return false
 }
 const code=coat(h)
 report.eligible++;if(h.form===17)report.older++
 if(h.levels>0)report.explicitLevels++
 if(h.fronts?.length)report.fronts++
 report.classes[code]=(report.classes[code]||0)+1
 if(!h.porch)return false
 const {e,x,w}=h.porch
 if(h.mode===2){
  const slot=mailboxPier(h,e,opening)
  if(slot){
   const gap=(u,f)=>Math.abs(slot.x-u)-(slot.width+f)/2
   assert(gap(x,w)>.17,h.id+' doorway')
   for(const v of e.vendors||[])assert(gap(v.x,v.w)>.12,h.id+' frontage')
   const D=e.len/e.bays
   for(let i=0;i<e.bays;i++){
    const s=opening(h,e,i)
    if(!s.blank)assert(gap(D*(i+.5),2*s.shape*D)>.123,h.id+' opening')
   }
   report.mailboxSlots++
  }
 }
 return true
}
function walk(h,limit){
 const {cx,cz,ux,uz,e}=h.porch
 const eye={x:cx-6*uz,z:cz+6*ux,y:h.base+1.64}
 const far=dwellingView({x:cx-101*uz,z:cz+101*ux,y:h.base+1.64},limit)
 assert.equal(houseDetail(h,e,4,far),null)
 const test=dwellingView(eye,limit)
 assert.equal(houseDetail(h,e,3,test),null)
 if(e.len>3.18){
  const sample=d=>houseDetail(h,e,4,dwellingView({x:cx-d*uz,z:cz+d*ux,y:h.base+1.64},limit))
  const near=sample(6)
  assert(near,h.id+' near wall')
  assert.equal(sample(-.7),null,h.id+' rear wall')
  assert(sample(38*near.near-.05),h.id+' inside range')
  assert.equal(sample(38*near.near+.05),null,h.id+' outside range')
  report.distanceChecks+=4
 }
 const run=(camera)=>{
  let count=0,extras=0,fittings=0
  const box=(x,y,z,u,v,w,H,d,c,t=0,grade=0,fall=0)=>{
   if(![x,y,z,u,v,w,H,d,c,t,grade,fall].every(Number.isFinite))throw Error('Non-finite '+h.id)
   if(t>=60){
    if(!(w>0&&H>0&&d>0))throw Error('Degenerate '+[h.id,t,w,H,d])
    assert(Math.abs(u*u+v*v-1)<.00001,h.id+' rotation')
    extras++
   }
   count++
  }
  const mark=()=>{}
  mark.prop=(x,y,z,u,v,label,k=1)=>{
   assert([x,y,z,u,v,k].every(Number.isFinite)&&k>0,h.id+' fixture '+label)
   fittings++
  }
  mark.lamp=()=>{}
  decorate(h,4,box,camera,0,mark)
  return {count,extras,fittings}
 }
 const base=run(eye),after=run(test)
 const b=test.housing
 assert(b.parts>=0&&b.foliage>=0&&b.guards>=0,h.id+' budget')
 assert(after.count-base.count<=b.initial-b.parts,h.id+' unmetered parts '+(after.count-base.count)+' of '+(b.initial-b.parts))
 assert(after.fittings-base.fittings<=b.initialPlants-b.foliage+(b.compact?6:16)-b.guards,h.id+' unmetered fixtures')
 const key=limit===55000?'maxCompact':'maxDesktop'
 report[key]=Math.max(report[key],b.initial-b.parts)
 report.batches++;report.parts+=after.count
 // Simulate budget exhaustion and ensure a second assembly starts clean.
 test.housing.parts=0
 const empty=run(test)
 assert.equal(empty.extras,base.extras)
 assert.equal(empty.count,base.count)
 if(limit!==112000||e.vendors?.length||h.fronts?.length)return
 // Track only the entrance label. A public entry on this building and a
 // shop in the proposed door footprint must each suppress that entrance.
 const countSign=target=>{
  let labels=0
  const mark=(x,y,z,u,v,s)=>{if(s===target.label)labels++}
  decorate(target,4,()=>{},dwellingView(eye,limit),0,mark)
  return labels
 }
 const testBlock={...h,label:'sample'}
 if(!countSign(testBlock))return
 assert.equal(countSign({...testBlock,fronts:[[0,0,1,'entry']]}),0,h.id+' public entry')
 const edge=h.edge.slice()
 const j=h.porch.j
 edge[j]={...e,vendors:[{x:h.porch.x,w:2.8,use:'shop',title:'shop',oid:'sample-shop',clearance:3}]}
 const porch={...h.porch,e:edge[j]}
 const main=h.main===e?edge[j]:h.main
 assert.equal(countSign({...testBlock,edge,porch,main}),0,h.id+' overlapping shop')
 report.doorChecks+=2
}
// Conservative support check in the local wall frame. The wall and the
// existing slab or casing are the roots. Projected boxes must belong to a
// connected component touching one of them, within 3 mm.
function supports(label,model){
 const units=[]
 const box=(x,y,z,w,h,d,c,t,a=0,b=0,_,angle=0)=>{
  const co=Math.abs(Math.cos(angle)),si=Math.abs(Math.sin(angle))
  units.push([x,y,z,(w*co+d*si)/2,(h+Math.abs(a)+Math.abs(b))/2,(d*co+w*si)/2])
 }
 model(box)
 const reached=new Set(units.filter(o=>o[2]-o[5]<=.003))
 for(const p of reached)for(const r of units){
  if(reached.has(r))continue
  if([0,1,2].every(i=>Math.abs(p[i]-r[i])<=p[i+3]+r[i+3]+.003))reached.add(r)
 }
 const disconnected=units.filter(v=>!reached.has(v))
 assert(!disconnected.length,label+' missed '+JSON.stringify(disconnected.slice(0,2)))
 report.links+=units.length
}
function fittings(){
 const guard=fitting('fanGuard')
 guard.computeBoundingBox()
 assert(guard.boundingBox.min.z<=0&&guard.boundingBox.max.z<.07)
 report.guardTriangles=guard.index.count/3
 guard.dispose()
 for(const side of [-1,1])for(let j=0;j<18;j++){
  const d={near:1,b:dwellingView({x:0,y:0,z:0},112000).housing}
  const r=variant('check-'+j)
  const w=.74+.0068*j,h=Math.min(.581,.448+.011*j)
  const done=()=>{}
  supports('condenser '+j,box=>{
   box(0,h/2,.276,w,h,.412)
   const detail=machine(d,box,0,0,w,h,side,0xffffff,4,done)
   rack(box,0,0,w,h,side,0,0xffffff,detail)
  })
  supports('window '+j,box=>casing(d,box,r,j,0,2,0,1.769,.958,2.672,4,j%2?2:3,true,.15,done,false,side===1))
  supports('balcony '+j,box=>{
   box(0,.08,.52,2.487,.218,1.204)
   box(0,.561,1.039,2.441,.816,.149)
   box(0,.983,1.068,2.536,.098,.156)
   box(0,1.979,1,2.364,2.122,.124)
   balcony(d,box,r,j,1,3,0,0,2.436,3.1,1.05,true,true,4,done,true)
  })
  supports('awning '+j,box=>rainhood(box,0,2.77,.612+.033*j,1.99,.33,true))
 }
}
fittings()
const fronts=await (await get('fronts.json')).json()
const args=process.argv.slice(2)
const keys=args.length?args:[
 '0_0','-1_0','0_-1','1_0','2_0','-2_1','3_-1','2_4','1_-2','0_-4',
 '-5_1','-4_4','0_-5','5_-3',
 '-9_-1','-3_9','-6_-7','5_6','8_5',
 '-13_-2','-10_9','9_5','11_-7',
 '-14_-7','-11_-11','-13_-12','-17_-8',
 '-20_-11','-21_-9','-21_-8'
]
for(const k of keys){
 const tile=await shapes(k,fronts)
 const seen=new Map()
 for(const h of tile){
  if(!review(h))continue
  const key=coat(h)+'/'+(h.levels?'tag':'estimate')
  if((seen.get(key)||0)>=3)continue
  seen.set(key,(seen.get(key)||0)+1)
  walk(h,55000);walk(h,112000);report.samples++
 }
 report.tiles++
}
console.log(JSON.stringify(report,null,1))
