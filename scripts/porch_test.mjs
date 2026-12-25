// Confirm side indices on exported meshes. Locate purely inferred trees
// overlapping the stepped landing or the central 4 m strip in front of it.
// Trees from mapped tree nodes or tree rows are kept.
import fs from 'node:fs'
import {buildingSet} from './plates.mjs'
import {outside} from '../viewer/next/foyer.mjs'
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const prefix='city/v2/',town=read(prefix+'precinct/guide.json'),keys=Object.keys(read(prefix+'geometry.json'))
const count={candidate:0,subdivision:0,shortWall:0,mapped:0,active:0,numbered:0,inReach:0,stems:0,prune:0,observed:0,near:0}
const examples=[],labels={},rows={},prune={},reject=[],size=13
const fix=v=>+v.toFixed(4),now=Date.now()
const parts=process.argv.slice(2);let y=0
const byTree=new Map
const pruners=new Map
function pickStems(key){
 if(byTree.has(key))return byTree.get(key)
 const file=prefix+'wood/'+key+'.bin'
 if(!fs.existsSync(file)){byTree.set(key,null);return null}
 const d=fs.readFileSync(file),v=new Int16Array(d.buffer,d.byteOffset,d.byteLength/2)
 const [a,b]=key.split('_').map(n=>+n*4096-2048)
 const dict=new Map
 for(let j=0;j<v.length;j+=6){
  if(v[j+3]<1)continue
  const x=a+v[j]*.2,z=-(b+4096)+v[j+1]*.2,f=v[j+5]>>8
  const id=Math.floor(x/size)*50000+Math.floor(z/size)
  if(!dict.has(id))dict.set(id,[])
  dict.get(id).push([j/6,x,z,f])
 }
 if(byTree.size>18)byTree.delete(byTree.keys().next().value)
 byTree.set(key,dict)
 return dict
}
function clip(name,dict,p){
 if(!dict)return
 const ix=Math.floor(p.cx/size),iz=Math.floor(p.cz/size)
 const d=Math.min(p.clear+.17,2.52)
 for(let x=ix-1;x<=ix+1;x++)for(let z=iz-1;z<=iz+1;z++){
  const area=dict.get(x*50000+z);if(!area)continue
  for(const [j,X,Z,source]of area){
   const dx=X-p.cx,dz=Z-p.cz
   const u=p.ux*dx+p.uz*dz,v=p.ux*dz-p.uz*dx
   if(v<-.173||v>Math.min(5.94,p.sight))continue
   if(Math.abs(u)>(v<d?p.w*.5+.499:.695))continue
   if(source===1||source===2){count.observed++;continue}
   if(!pruners.has(name))pruners.set(name,new Set)
   pruners.get(name).add(j)
  }
 }
}
for(const key of (parts.length?parts:keys)){
 const pp=prefix+'porches/'+key+'.bin'
 if(!fs.existsSync(pp))throw Error('Missing '+pp)
 const {shapes,rows:meta,doors,precinct}=buildingSet(key)
 if(doors.length!==meta.length*4)throw Error('Mismatch '+key)
 let good=0,total=0,available=0
 const trees=pickStems(key)
 const [i,j]=key.split('_').map(Number)
 for(let k=0;k<shapes.length;k++){
  if(!doors[k*4])continue
  total++;count.candidate++
  const h=shapes[k],p=h?.porch
  if(!p||!Number.isFinite(p.cx)||p.x<1.21||p.x>p.e.len-1.21){
   reject.push([key,meta[k][1],meta[k][2],h?.mode,h?.edge.length,doors[k*4],doors[k*4+1]])
   if(!h)count.subdivision++;else count.shortWall++
   continue
  }
  good++;count.active++
  const a=town[h.estate]
  if(h.label)count.numbered++
  const loc=outside(h)
  if(loc){
   available++;count.inReach++
   if(h.label)labels[h.id]=[key,h.label,a?.[2]||'',...loc.slice(0,4).map(fix),fix(p.clear),fix(p.sight),h.mode,h.epoch,h.pitch,h.floors]
  }
  const loX=p.cx-4096*i,loZ=p.cz+4096*j
  clip(key,trees,p)
  if(Math.max(Math.abs(loX),Math.abs(loZ))>2041){
   const a=Math.floor((p.cx+2041)/4096),b=Math.floor((p.cx+2055)/4096)
   const c=Math.floor((-p.cz+2041)/4096),d=Math.floor((-p.cz+2055)/4096)
   for(let x=a;x<=b;x++)for(let n=c;n<=d;n++)if(x!==i||n!==j)clip(x+'_'+n,pickStems(x+'_'+n),p)
  }
 }
 rows[key]=[total,good,available]
 if(y++%80===0)console.log(y,key,good,count.active,'missing',reject.length,Math.round((Date.now()-now)/100)/10)
}
for(const [k,set]of pruners){
 prune[k]=[...set].sort((a,b)=>a-b)
 count.prune+=set.size
}
const tag=parts.length?'sample':'city'
fs.writeFileSync('checks/v2/porches-'+tag+'.json',JSON.stringify({count,reject,labels,rows},null,1))
if(!parts.length)fs.writeFileSync(prefix+'porches/trim.json',JSON.stringify(prune))
console.log('Total',count,'missing',reject.length,reject.slice(0,4),'seconds',(Date.now()-now)/1000)