/** Audit the terrain binaries served to the WebAssembly engine. Node 22+. */
import {strict as assert} from 'node:assert'
import {readFileSync as read} from 'node:fs'
import {crc32} from 'node:zlib'
import {decodeField} from '../viewer/next/field-packet.mjs'

const source=process.env.VIEWER||'http://127.0.0.1:18763/'
const all=process.argv.includes('--all')
const {instance}=await WebAssembly.instantiate(read('viewer/next/engine.wasm'),{})
const api=instance.exports
assert.equal(typeof api.cd_unpack_field,'function')
let bytes=0,points=0,i=0,compared=0
let rgb=new Uint8Array(0)
const widths=new Set()
async function load(p){
 const r=await fetch(new URL(p,source))
 if(!r.ok)throw Error('Missing '+p)
 return r
}
for(const [group,sheet]of [['ground','city/index.json'],['courts','city/v2/courts/summary.json']]){
 const meta=await (await load(sheet)).json()
 const keys=Object.entries(meta.tiles||meta).filter(([k,v])=>group==='ground'||v[0]).map(([k])=>k)
 const start=performance.now()
 const order=all?keys:Array.from(new Set([...keys.filter((_,n)=>n%103===0),'0_0','1_0','-1_0','2_4','3_4'].filter(k=>keys.includes(k))))
 for(const key of order){
  const data=await (await load('city/v2/'+group+'/'+key+'.bin')).arrayBuffer()
  const {side,rgba}=decodeField(data,api)
  if((i%89===0)||!all||!widths.has(side)){
   const compatible=decodeField(data)
   assert.equal(compatible.side,side)
   assert(!!Buffer.from(rgba.buffer,rgba.byteOffset,rgba.byteLength).equals(Buffer.from(compatible.rgba.buffer)),key+' fallback')
   compared++
  }
  if(rgb.length!==side*side*3)rgb=new Uint8Array(side*side*3)
  for(let a=0,b=0;a<rgba.length;a+=4){
   rgb[b++]=rgba[a];rgb[b++]=rgba[a+1];rgb[b++]=rgba[a+2]
   if(rgba[a+3]!==255)throw Error(key+' not opaque')
  }
  assert.equal(crc32(rgb),new DataView(data).getUint32(8,true),group+'/'+key)
  widths.add(side)
  bytes+=data.byteLength;points+=side*side;i++
 }
 console.log(group,order.length,Math.round(performance.now()-start),'ms')
}
if(all)assert.equal(i,1887)
console.log(JSON.stringify({fields:i,points,bytes,widths:Array.from(widths),compared}))