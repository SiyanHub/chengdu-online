// All city solids are indexed triangle meshes, rigidly translated per tile.
// Coarse phase uses per-house bounds built while the Rust decoder reads the
// vertices. Small terrain strips and street panels share the pedestrian cache.
import * as T from 'three'
import {prepare,pickChunk} from './walknet.mjs'
const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
const local=new T.Ray(),temp=new T.Vector3(),normal=new T.Vector3()
const sphere=new T.Sphere(),matrix=new T.Matrix4()
const first=(list,obj,ray)=>{
 const {geometry:g,matrixWorld:transform}=obj
 if(!obj.visible||!g?.attributes.position)return
 if(!g.boundingSphere)g.computeBoundingSphere()
 sphere.copy(g.boundingSphere).applyMatrix4(transform)
 if(!ray.intersectsSphere(sphere))return
 const t=temp.copy(sphere.center).sub(ray.origin).dot(ray.direction)
 list.push([obj,t-sphere.radius])
}
export function castFirst(query,meshes,opt={}){
 const list=[],r=query.ray
 for(const m of meshes)first(list,m,r)
 list.sort((a,b)=>a[1]-b[1])
 let best=query.far,answer=null
 for(const [obj,start] of list){
  if(start>best)break
  const {geometry:g,userData,material:mat}=obj
  if(!g.index||Array.isArray(mat)||obj.isInstancedMesh||opt.reference){
   const h=query.intersectObject(obj,false)[0]
   if(h&&h.distance<best){answer=h;best=h.distance}
   continue
  }
  matrix.copy(obj.matrixWorld).invert()
  local.copy(r).applyMatrix4(matrix)
  if(!g.boundingBox)g.computeBoundingBox()
  if(!local.intersectsBox(g.boundingBox))continue
  const rows=userData.rows,al=g.userData.picking
  const bounds=al||prepare(g),idx=g.index.array,p=g.attributes.position.array
  const {x,y,z}=local.origin,dir=local.direction
  const ix=1/(dir.x||1.e-22),iy=1/(dir.y||1.e-22),iz=1/(dir.z||1.e-22)
  const l=ix<0?3:0,m=iy<0?4:1,n=iz<0?5:2
  const k=3-l,t=5-m,j=7-n
  const culling=mat.side!==T.DoubleSide,reverse=mat.side===T.BackSide
  for(let f=0,u=0;f<bounds.length;f+=6,u++){
   const low=Math.max(0,(bounds[f+l]-x)*ix,(bounds[f+m]-y)*iy,(bounds[f+n]-z)*iz)
   const high=Math.min(best,(bounds[f+k]-x)*ix,(bounds[f+t]-y)*iy,(bounds[f+j]-z)*iz)
   if(high<low-1.e-6)continue
   const off=al?(u?3*rows[u-1][0]:0):u*3*pickChunk
   const end=al?3*rows[u][0]:Math.min(idx.length,off+3*pickChunk)
   for(let s=off;s<end;s+=3){
    const aa=idx[s],bb=idx[s+1],cc=idx[s+2]
    if(aa===bb||bb===cc||aa===cc)continue
    a.fromArray(p,3*aa);b.fromArray(p,3*bb);c.fromArray(p,3*cc)
    if(!local.intersectTriangle(reverse?c:a,b,reverse?a:c,culling,temp))continue
    temp.applyMatrix4(obj.matrixWorld)
    const d=r.origin.distanceTo(temp)
    if(d>=best||d<query.near)continue
    T.Triangle.getNormal(a,b,c,normal)
    if(opt.floor&&Math.abs(normal.y)<.72)continue
    answer={distance:d,point:temp.clone(),object:obj,faceIndex:s/3,face:{a:aa,b:bb,c:cc,normal:normal.clone(),materialIndex:0}}
    best=d
   }
  }
 }
 return answer
}