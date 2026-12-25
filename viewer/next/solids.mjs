// Squared distance to a yawed box. Its local axes come directly from
// the rendered instance, including per-vehicle length differences.
const abs=Math.abs,sqrt=Math.sqrt,sq=a=>a*a
const carSizes={1:[2.241,1.51,.923],2:[5.514,3.24,1.219],3:[3.787,3.18,1.16],8:[2.241,1.783,.932]}
export function vehicleDistance(px,pz,obj){
 const x=px-obj.x,z=pz-obj.z
 return sq(Math.max(0,abs(x*obj.u+z*obj.v)-obj.a))+sq(Math.max(0,abs(z*obj.u-x*obj.v)-obj.b))
}
const cell=(x,z)=>(Math.floor(x/6)*4096+Math.floor(z/6))
export class Obstacles{
 constructor(world,x,z,range=19){
  const {streets,canopy,arch}=world
  this.cells=new Map()
  const inside=(a,b,d=0)=>abs(a-x)<range+d&&abs(b-z)<range+d
  const place=t=>{
   if(!inside(t.x,t.z,t.r+1))return
   const r=t.r+.96
   for(let u=Math.floor((t.x-r)/6),A=Math.floor((t.x+r)/6);u<=A;u++)
    for(let v=Math.floor((t.z-r)/6),B=Math.floor((t.z+r)/6);v<=B;v++){
     let a=this.cells.get(u*4096+v)
     if(!a)this.cells.set(u*4096+v,a=[])
     a.push(t)
    }
  }
  const from=(o,fn,ext)=>{
   if(!o?.visible||!o.count)return
   const m=o.instanceMatrix.array
   for(let k=0;k<o.count*16;k+=16){
    const x=m[k+12],z=m[k+14]
    if(inside(x,z,ext))fn(x,m[k+13],z,m,k)
   }
  }
  for(const f of [streets.fleet,streets.park])if(f)for(const [key,m] of f.vehicles){
   const [a,h,b]=carSizes[key%10]
   from(m,(x,y,z,m,k)=>{
    const w=Math.hypot(m[k],m[k+2]),A=a*w,B=b*Math.hypot(m[k+8],m[k+10])
    place({x,z,u:m[k]/w,v:m[k+2]/w,a:A,b:B,lo:y,hi:y+h,r:Math.hypot(A,B)})
   },7)
  }
  // Low furniture and planters share a compact volume with their instanced meshes.
  for(const [label,o] of arch.fittings?.groups??[]){
   const size=({teatable:[.422,.92,.422],chair:[.212,.862,.232],jade:[.194,.997,.197],terracotta:[.186,.72,.178],chalk:[.258,.941,.189]})[label]
   if(!size)continue
   from(o,(x,y,z,m,k)=>{
    const w=Math.hypot(m[k],m[k+2]),a=w*size[0],b=w*size[2]
    place({x,y,z,u:m[k]/w,v:m[k+2]/w,a,b,r:Math.hypot(a,b),lo:y,hi:y+size[1]*w})
   },2)
  }
  // The stem blocks a visitor. A low crown is a penalty only when selecting
  // a start, so walking under an overhanging branch stays possible.
  for(const o of [...canopy.near,canopy.geo])from(o,(x,y,z,m,k)=>{
   const h=m[k+5],w=Math.hypot(m[k],m[k+2])
   if(o===canopy.geo)y-=h*.5
   const r=Math.max(.068,.018*w)
   place({x,z,lo:y-.27,hi:y+h*.78,r})
   if(h<12.6)place({x,z,lo:y+.224*h,hi:y+1.06*h,r:w*.331,foliage:true})
  },6)
  // Exclude roof equipment, paving strips, eave ornaments and high lamps
  // cheaply by testing the vertical interval against the pedestrian's floor.
  for(const o of [streets.lamps?.object,arch.forms?.object])from(o,(x,y,z,m,k)=>{
   const w=Math.hypot(m[k],m[k+2]),d=Math.hypot(m[k+8],m[k+10]),h=m[k+5]
   if(!w||!d||!h||h<.038||Math.max(w,d)>76)return
   const a=w*.5,b=d*.5
   place({x,z,u:m[k]/w,v:m[k+2]/w,a,b,lo:y-h*.5,hi:y+h*.5,r:Math.hypot(a,b),dx:m[k+1]/w,dz:m[k+9]/d})
  },39)
  this.key=obstacleKey(world)
 }
 overlaps(x,z,bottom,top,r=.228,leaves=false){
  const bin=this.cells.get(cell(x,z))
  if(!bin)return false
  for(let i=0;i<bin.length;i++){
   const obj=bin[i],u=x-obj.x,v=z-obj.z
   if(obj.foliage&&!leaves||u*u+v*v>=sq(obj.r+r))continue
   const off=obj.dx||obj.dz?obj.dx*(u*obj.u+v*obj.v)+obj.dz*(v*obj.u-u*obj.v):0
   if(obj.lo+off>top||obj.hi+off<bottom)continue
   if(!obj.a||vehicleDistance(x,z,obj)<r*r)return true
  }
  return false
 }
}
export function obstacleKey({arch,canopy,streets}){
 return [arch.forms.object,...arch.fittings?.groups.values()||[],canopy.geo,...canopy.near,streets.lamps.object,...streets.fleet.vehicles.values(),...streets.park?.vehicles.values()||[]].map(o=>o?.visible?o.instanceMatrix.version+'-'+o.count:'').join(',')
}