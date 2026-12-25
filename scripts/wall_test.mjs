// Repeat the actual viewer's roof and edge extraction on every retained feature.
// Independent probes measure eave, wall closure, storey UV and historic ambiguity.
import {buildingSet} from './plates.mjs'
import {wallIndex} from '../viewer/next/wall.mjs'
import {writeFileSync,readFileSync} from 'node:fs'
const start=performance.now(),Q=process.argv.slice(2),sample=!!Q.length
if(!sample)Q.push(...Object.keys(JSON.parse(readFileSync('city/v2/geometry.json','utf8'))))
const report={blocks:0,entries:0,decorated:0,sloped:0,simple:0,complex:0,changed:0,rawAliases:0,open:0,wrongEave:0,wrongCount:0,UV:0,errors:0,maxDiff:0,aliases:{},examples:[]}
let i=0
for(const key of Q){
 const {doc,attr,shapes,pos,idx,rows}=buildingSet(key),u=attr(doc.meshes[0].primitives[0].attributes.TEXCOORD_0)
 let from=0,before=0
 report.blocks++
 for(let k=0;k<rows.length;k++){
  const h=shapes[k],r=rows[k],end=r[0]*3
  report.entries++
  if(!h){from=end;continue}
  report.decorated++
  const problem=(reason,extra)=>{
   report[reason]++;report.errors++
   if(report.examples.length<24)report.examples.push([key,h.id,reason,extra])
  }
  let previous=-1,first=-1,gaps=0,alias=0,n=0,uvError=0
  for(let a=from;a<end-3;a+=3){
   const ix=idx[a]
   if(ix%6!==2||idx[a+1]!==ix+1||idx[a+2]!==ix+2||idx[a+3]!==ix||idx[a+4]!==ix+2||idx[a+5]!==ix+3)continue
   if(wallIndex(idx,a,pos)<0){alias++;continue}
   let j=3*ix
   if(first<0)first=j
   if(previous>=0&&(pos[previous]!==pos[j]||pos[previous+2]!==pos[j+2])){
    if(pos[previous]!==pos[first]||pos[previous+2]!==pos[first+2])gaps++
    first=j
   }
   if(h.pitch&&u[(ix+1)*2]>0&&h.mode<=3&&h.mode>=1){
    uvError=Math.max(uvError,Math.abs(u[(ix+2)*2+1]-h.floors),Math.abs(u[(ix+3)*2+1]-h.floors))
   }
   n++;previous=j+3;a+=3
  }
  if(first<0||pos[previous]!==pos[first]||pos[previous+2]!==pos[first+2])gaps++
  if(gaps)problem('open',gaps)
  from=end
  if(alias){report.changed++;report.rawAliases+=alias;before++;report.aliases[h.pitch]=(report.aliases[h.pitch]||0)+1}
  if(!h.pitch)continue
  report.sloped++
  if(h.pitch===4)report.complex++
  else{
   report.simple++
   if(n!==4||h.edge.length!==4)problem('wrongCount',[n,h.edge.length])
  }
  const d=Math.abs(h.top+h.rise-h.base-h.height)
  report.maxDiff=Math.max(report.maxDiff,d)
  if(d>.016)problem('wrongEave',d)
  if(uvError>.007)problem('UV',[uvError,h.height,h.rise,h.floors,h.form,h.kind,h.parent])
 }
 if(!(i++%100))console.log(i,key,report.entries,report.changed,report.errors,Math.round((performance.now()-start)/1000))
}
console.log(report)
writeFileSync('checks/v2/wall-index'+(sample?'-sample':'')+'.json',JSON.stringify(report,null,1))
if(report.errors)process.exitCode=1