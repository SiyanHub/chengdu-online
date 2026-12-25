/** Ascend and descend the inset walking steps at the sides of the 1.35 m seat tiers. */
import {WalkGrid} from '../viewer/next/walknet.mjs'
import {strict as assert} from 'node:assert'
import * as T from 'three'
import {glb} from './plates.mjs'
const {doc,attr}=glb(process.argv[2]?'cache/zqcheck.glb':'city/v2/places/zhanqi.glb')
const meshes=doc.nodes.map(n=>{
 const p=doc.meshes[n.mesh].primitives[0],g=new T.BufferGeometry
 g.setAttribute('position',new T.BufferAttribute(attr(p.attributes.POSITION),3))
 g.setAttribute('lamp',new T.BufferAttribute(attr(p.attributes._LUMEN),4))
 g.setIndex(new T.BufferAttribute(attr(p.indices),1))
 const m=new T.Mesh(g)
 m.position.fromArray(n.translation)
 return [m,4]
})
const a=Math.PI/15,u=Math.cos(a),v=Math.sin(a)
const [E,Z,N]=doc.nodes.at(-1).translation
const local=(x,y)=>[E+u*x-v*y,N-v*x-u*y]
let ok=0
for(let s of [-1,1]){
 const x=2.937+s*26.008
 const [x0,z0]=local(x,46)
 const check=new WalkGrid(meshes,x0,Z,z0)
 if(s===1&&process.argv.includes('debug'))for(let i=0;i<72;i++){
  let y=44+i*.051
  const [e,n]=local(x,y)
  const q=check.floor(e,n,Z-1,Z+3)
  console.log(+y.toFixed(3),q?+(q.y-Z).toFixed(3):'?',q?.kind,q&&check.clear(e,n,q.y))
 }
 function test(x,y0,y1){
  const [X,Y]=local(x,y0)
  let h=check.floor(X,Y,Z-.18,Z+3)?.y
  if(!h||!check.clear(X,Y,h))return [false,'spawn',y0,h-Z]
  let heights=[],last=h,largest=0
  for(let f=0;f<=240;f++){
   const y=y0+(y1-y0)*f/240
   const [e,n]=local(x,y)
   const next=check.tryAt(e,n,h)
   if(next==null)return [false,'blocked',x,y,h-Z,heights]
   if(Math.abs(next-h)>.11)heights.push([+y.toFixed(3),+(next-h).toFixed(3)])
   largest=Math.max(largest,Math.abs(h-next));h=next
  }
  return [Math.abs(h-last)>1.18&&largest<.225,'walk',x,+Math.abs(h-last).toFixed(3),+largest.toFixed(3),heights.length]
 }
 let found=false
 for(let i=0;i<=16;i++){
  let d=x+s*(i%2?-1:1)*.11*i
  const start=19.23+(Math.abs(d-2.937))*.885
  let path=[[start,53],[53,start]].map(([a,b])=>test(d,a,b))
  if(path.every(q=>q[0])){
   console.log('both directions',s,path,local(d,start))
   found=true;break
  }else if(i<2)console.log('fail',JSON.stringify(path))
 }
 if(found)ok++
}
assert.equal(ok,2)
