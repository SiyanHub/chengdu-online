/** Headless metric inputs for Blender and geometry tests, no WebGL required. */
import {readFileSync as read} from 'node:fs'
import {existsSync as exists} from 'node:fs'
import {linkPorch} from '../viewer/next/foyer.mjs'
import {footprint} from '../viewer/next/envelope.mjs'
export function glb(file){
 const buf=read(file),n=buf.readUInt32LE(12),offset=n+28
 const doc=JSON.parse(buf.subarray(20,n+20).toString('utf8'))
 function attr(key){
  const a=doc.accessors[key],v=doc.bufferViews[a.bufferView],C=({5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType]
  return new C(buf.buffer,buf.byteOffset+offset+v.byteOffset+(a.byteOffset||0),v.byteLength/C.BYTES_PER_ELEMENT)
 }
 return {doc,attr,buf}
}
export function buildingSet(k){
 const base='city/v2/solid/'+k,rows=JSON.parse(read(base+'.json','utf8')),style=new Uint8Array(read(base+'.bin')),
  {doc,attr}=glb(base+'.glb'),parts=doc.meshes[0].primitives[0]
 const [x,y,z]=doc.nodes[0].translation,pos=attr(parts.attributes.POSITION),idx=attr(parts.indices),groups=new Map
 const subform=new Uint8Array(read(base+'.form')),ids=read('city/v2/precinct/'+k+'.bin'),precinct=new Uint16Array(ids.buffer,ids.byteOffset,ids.byteLength/2),numbers=JSON.parse(read('city/v2/precinct/numbers.json','utf8'))
 if(rows.length!==subform.length||rows.length!==precinct.length)throw Error('Row index '+k)
 const shapes=rows.map((r,i)=>footprint(r,i,idx,pos,style,i?rows[i-1][0]:0,x,z))
 const file='city/v2/porches/'+k+'.bin',bin=exists(file)?read(file):null
 const doors=bin?new Uint16Array(bin.buffer,bin.byteOffset,bin.byteLength/2):null
 shapes.forEach((h,i)=>{if(h){linkPorch(h,doors,i);h.form=subform[i];h.label=numbers[h.id];h.estate=precinct[i]}})
 for(const h of shapes)if(h?.parent){
  if(!groups.has(h.parent))groups.set(h.parent,[])
  groups.get(h.parent).push(h)
 }
 for(const h of shapes)if(h&&groups.has(h.parent||h.id)){
  h.above=groups.get(h.parent||h.id).filter(o=>o.height>h.height+.05)
 }
 return {rows,shapes,style,idx,pos,x,y,z,attr,doc,precinct,subform,numbers,doors}
}
