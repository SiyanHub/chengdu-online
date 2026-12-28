import {readFileSync as read,existsSync} from 'node:fs'
import {brotliDecompressSync} from 'node:zlib'
import {strict as assert} from 'node:assert'
import {readPoems,nearest,ahead,at,SealPaper,inkRow,poemPath,choices,N} from '../viewer/next/poemTrail.mjs'
const keys=process.argv.slice(2)
const files=keys.length?keys:['city/v2/places/caotang.glb','demo/art/caotang.glb.br'].filter(existsSync)
assert.ok(files.length,'Provide the cottage scene')
const wasm=process.env.DEMO_WASM||'viewer/next/engine.wasm'
const engine=existsSync(wasm)?(await WebAssembly.instantiate(read(wasm),{})).instance.exports:null
if(engine)assert.ok(engine.cd_ink_row&&engine.cd_poem_path)
let seed=47
const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)>>>4)/268435456
for(const file of files){
 const data=file.endsWith('.br')?brotliDecompressSync(read(file)):read(file)
 const raw=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12))).nodes[0].extras.caotangGame
 const trail=readPoems(raw)
 assert.ok(trail,file)
 assert.ok(trail.length>200&&trail.length<300)
 const paths=new Set()
 for(const stop of trail.stops){
  const target=stop.distance
  const here=nearest(trail,stop.stand,target)
  assert.ok(here.total<.02)
  assert.ok(Math.hypot(...at(trail,target).map((v,i)=>stop.stand[i]-v))<.02)
  for(let i=0;i<580;i++){
   const pos=rnd()*trail.length,eye=at(trail,pos)
   const js=nearest(trail,eye,target)
   const rust=nearest(trail,eye,target,engine?.cd_poem_path)
   assert.ok(Math.abs(js.total-rust.total)<.000001)
   assert.ok(js.dist<=.41)
   assert.ok(ahead(trail,js,3).every(Number.isFinite))
   const set=choices(trail.stops,stop,i)
   assert.equal(new Set(set.map(s=>s.last)).size,3)
   assert.ok(set.includes(stop))
   paths.add(stop.id+set.indexOf(stop))
  }
 }
 assert.equal(paths.size,24)
 console.log(file,trail.stops.length,'stops,',trail.length.toFixed(2),'m, 4640 projections, all slot indices')
 const disconnected=structuredClone(raw)
 disconnected.paths[1][0][0]+=15
 assert.equal(readPoems(disconnected),undefined)
 assert.equal(readPoems(null),undefined)
}
const brush=new SealPaper(engine)
let count=0
for(let i=0;i<10000;i++){
 const v=Array.from({length:6},()=>rnd()*1.5-.3),args=[i%N,...v.slice(0,4),rnd()*.5]
 if(engine){
  assert.ok(Math.abs(poemPath(...v)-engine.cd_poem_path(...v))<1e-10)
  assert.equal(inkRow(...args),engine.cd_ink_row(...args))
 }
 count++
}
for(const y of [.16,.5,.84])brush.sweep([0,y],[1,y])
assert.equal(brush.count,N*N)
assert.equal(brush.sweep([.16,.16],[.72,.12]),1)
console.log(engine?'Rust + JS':'JS',count,'segments and scanlines, mask',brush.count)
