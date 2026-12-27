/** Local tests for the exact installed Wasm and the compact car graph.
 * GRID=1 also samples 450 major road points within the central 38 km square.
 */
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {install,drawData,solve} from '../viewer/next/navigatorWorker.mjs'
import {routeGeometry} from '../viewer/next/navigator.mjs'

const compressed=readFileSync('city/v2/route/drive.bin')
const wasm=readFileSync(process.env.WASM||'viewer/next/engine.wasm')
const {instance:{exports:api}}=await WebAssembly.instantiate(wasm,{})
const graph=install(api,gunzipSync(compressed))
const map=drawData(graph)
const {points,offset,flags,deck,width}=map
assert.equal(points.length,deck.length*2)
assert.equal(offset.at(-1),deck.length)
assert.equal(offset.length,flags.length+1)
assert.equal(flags.length,width.length)
assert.ok(flags.length>100000)
assert.ok(compressed.length<8_000_000)
let one=0,raised=0
for(let i=0;i<flags.length;i++){
 const rank=flags[i]&15
 assert.ok(rank>=3&&rank<=9&&width[i]>=12&&offset[i+1]-offset[i]>=2)
 if(flags[i]&16)one++
 if(flags[i]&32)raised++
}
console.log('network',{bytes:compressed.length,links:graph.links,points:deck.length,one,raised})
const origin=[-586.876,-3095.15,.1,1,.028]
function plan(a,b){
 const {error,rows,names}=solve(graph,[...a,...b.slice(0,2),b[2]??NaN])
 assert.equal(error,undefined)
 const result=routeGeometry(rows,names,()=>0,{x:a[0],z:-a[1]})
 assert.ok(result.points.length>0)
 assert.ok(result.points.every((p,i)=>Number.isFinite(p.x+p.n+p.s+p.y)&&(!i||p.s>result.points[i-1].s)))
 return result
}
for(const [x,n,name,turn]of [[-561.2,-3013,'玉林北街','left'],[-555.31,-3252.33,'玉林五巷','right'],[-532,-3093.6,'玉林东路',undefined]]){
 const result=plan(origin,[x,n])
 assert.equal(result.turns[0]?.turn,turn)
 assert.equal(result.points.at(-1).road,name)
 assert.ok(result.total>50&&result.total<195)
}
const highway=plan([-4238.67,1466.526,5.45,0,-1],[-4242,1361,5.45])
assert.ok(highway.points.every(p=>p.y>4.5&&p.road==='二环高架路'))
assert.ok(highway.total>98&&highway.total<119)
const east=plan(origin,[7175,-3150])
assert.ok(east.total>7900&&east.total<15000)
assert.ok(east.turns.length>3)
assert.equal(solve(graph,[...origin,124999,123876,NaN]).error,-3)

function onLink(edge,ratio){
 const i=offset[edge]
 const dx=points[i*2+2]-points[i*2],dn=points[i*2+3]-points[i*2+1]
 const length=Math.hypot(dx,dn)
 return [points[i*2]+dx*ratio,points[i*2+1]+dn*ratio,deck[i]+(deck[i+1]-deck[i])*ratio,
   dx/length,dn/length,length]
}
let direct=0
for(let i=3;i<flags.length;i+=173){
 const [x,n,h,u,v,len]=onLink(i,.23)
 if(len<20||Math.abs(x)>19000||Math.abs(n)>19000)continue
 const {rows}=solve(graph,[x,n,h,u,v,...onLink(i,.8).slice(0,3)])
 assert.ok(rows&&rows.length&&Math.abs(rows.at(-5)-len*.57)<.3)
 assert.ok(Math.abs(rows[7])<5)
 direct++
}
console.log('direct forward',direct,'east terminus',Math.round(east.total))
if(process.env.GRID==='1'){
 const stats={total:0,routed:0,nearby:0,unreachable:0,maxOffset:0,ms:0}
 const t=performance.now()
 for(let i=14;i<flags.length;i+=79){
  const [x,n,h,,,len]=onLink(i,.58)
  if((flags[i]&15)<5||Math.abs(x)>19000||Math.abs(n)>19000||len<10)continue
  stats.total++
  const {rows,error}=solve(graph,[...origin,x,n,h])
  if(error){
   assert.equal(error,-4)
   stats.unreachable++
   continue
  }
  const d=Math.hypot(rows.at(-8)-x,rows.at(-7)-n)
  stats.routed++
  stats.maxOffset=Math.max(stats.maxOffset,d)
  if(d>10)stats.nearby++
 }
 stats.ms=Math.round(performance.now()-t)
 console.log('coverage',stats)
 assert.ok(stats.total>350&&stats.routed/stats.total>.94)
 assert.ok(stats.maxOffset<170)
}
