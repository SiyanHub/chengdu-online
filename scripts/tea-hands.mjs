// Compare the browser compatibility solver with the released Rust WebAssembly
// core. Test the actual generated puzzles and also hands sampled from a full wall.
import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {deal,evaluate,occurrences,waitMask} from '../viewer/next/teaHands.mjs'
const binary=readFileSync(process.env.DEMO_WASM||'viewer/next/engine.wasm')
const {instance:{exports:api}}=await WebAssembly.instantiate(binary,{})
assert(api.cd_tea_waits)
const checks=[0,0,0],samples=[0,0,0],different=[0,0,0],rank=[0,0,0]
let total=0
function compare(q){
 const plain=evaluate(q.hand,q.missing)
 assert.deepEqual(q,plain)
 const n=occurrences(q.hand)
 for(const r of q.results){
  const m=waitMask(n,q.missing,r.discard)
  for(const t of r.waits){
   assert(m>>t.id&1)
   assert.equal(t.count+n[t.id],4)
   assert.notEqual(Math.floor(t.id/9),q.missing)
   assert(t.count>0)
  }
  total++
 }
}
for(let seed=0;seed<512;seed++){
 for(let k=0;k<3;k++){
  const q=deal(seed,k,api)
  assert(q.max>0)
  compare(q)
  assert.deepEqual(q,deal(seed,k))
  checks[k]++
  rank[k]+=q.max
  if(new Set(q.results.filter(x=>x.score).map(x=>x.score)).size>1)different[k]++
  if(q.best[0].waits.length>=3)samples[k]++
 }
}
let k=23
for(let i=0;i<900;i++){
 const wall=Array.from({length:108},(_,j)=>Math.floor(j/4))
 const hand=[]
 while(hand.length<14){
  k=(Math.imul(k,1664525)+1013904223)>>>0
  hand.push(wall.splice(k%wall.length,1)[0])
 }
 compare(evaluate(hand,k%3,api))
}
const word=(xs)=>Array.from(xs,x=>1<<((Number(x)-1)*3)).reduce((a,b)=>a+b)
assert.equal(api.cd_tea_waits(word('1112345678999'),1,0,1,9),511)
assert.equal(api.cd_tea_waits(word('1112345678999'),1,0,1,8),0)
console.log({checks,samples,different,average:rank.map((n,i)=>n/checks[i]),discards:total})
