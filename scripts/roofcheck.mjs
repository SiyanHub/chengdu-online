import {buildingSet} from './plates.mjs'
import {plan} from '../viewer/next/roofs.mjs'
import {writeFileSync,appendFileSync,readFileSync} from 'node:fs'
const path='cache/caps.ndjson'
writeFileSync(path,'')
const keys=process.argv.includes('all')?Object.keys(JSON.parse(readFileSync('city/v2/geometry.json','utf8'))):process.argv.slice(2)
let total=0,checked=0
for(const key of keys){
 let data=[],n=0
 const {shapes}=buildingSet(key)
 for(const h of shapes){
  if(!h||h.pitch||h.area<34)continue
  const {ux,uz}=h.main,roof=plan(h)
  if(!roof.length)continue
  data.push(JSON.stringify([key,h.id,h.above?.map(a=>a.id)||[],h.x,h.z,ux,uz,roof.map(t=>[t.x,t.y,t.w,t.d])]))
  n+=roof.length
 }
 appendFileSync(path,data.join('\n')+'\n')
 total+=n; checked+=data.length
 if(keys.length<40||keys.indexOf(key)%45===0) console.log(key,data.length,n,checked,total)
}
