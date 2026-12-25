// Read the same clipped, triangulated ground that is in the GLB. No raster
// resampling shift at a low doorway or on a steep block. Cache the local
// triangles under their metre-space bounding boxes once for each live tile.
export class Level{
 constructor(p,index,x0,z0){
  this.p=p;this.index=index;this.dx=x0;this.dz=z0
  const cells=this.cells=new Array(16384)
  for(let j=0;j<index.length;j+=3){
   const a=3*index[j],b=3*index[j+1],c=3*index[j+2]
   const X0=Math.max(0,Math.floor((Math.min(p[a],p[b],p[c])+2048)/32))
   const Z0=Math.max(0,Math.floor((Math.min(p[a+2],p[b+2],p[c+2])+2048)/32))
   const X1=Math.min(127,Math.floor((Math.max(p[a],p[b],p[c])+2048.0001)/32))
   const Z1=Math.min(127,Math.floor((Math.max(p[a+2],p[b+2],p[c+2])+2048.0001)/32))
   for(let x=X0;x<=X1;x++)for(let z=Z0;z<=Z1;z++)(cells[z*128+x]??=[]).push(j)
  }
 }
 sample(x,z){
  x-=this.dx;z-=this.dz
  const X=Math.min(127,Math.floor((x+2048)/32)),Z=Math.min(127,Math.floor((z+2048)/32)),items=this.cells[Z*128+X]
  if(!items)return
  const {p,index}=this
  for(const j of items){
   const a=index[j]*3,b=index[j+1]*3,c=index[j+2]*3
   const U=p[b]-p[a],V=p[b+2]-p[a+2],R=p[c]-p[a],S=p[c+2]-p[a+2]
   const den=U*S-R*V
   if(Math.abs(den)<1e-11)continue
   const q=x-p[a],t=z-p[a+2]
   const i=(q*S-t*R)/den,jj=(t*U-q*V)/den
   if(i<-.00001||jj<-.00001||i+jj>1.00001)continue
   return p[a+1]+(p[b+1]-p[a+1])*i+(p[c+1]-p[a+1])*jj
  }
 }
}
export function sampler(tiles){
 const index=new WeakMap
 return (x,z)=>{
  const mesh=tiles.tiles.get(Math.floor(x/4096+.5)+'_'+Math.floor(.5-z/4096))?.land?.children[0]
  if(!mesh)return
  let lookup=index.get(mesh)
  if(!lookup||lookup.revision!==mesh.geometry.index.version){
   const g=mesh.geometry
   index.set(mesh,lookup=new Level(g.attributes.position.array,g.index.array,mesh.position.x,mesh.position.z));lookup.revision=g.index.version
  }
  return lookup.sample(x,z)
 }
}
export function threshold(h,e,t,w,d=.61){
 const fallback={y:h.base,left:h.base,right:h.base,grade:0}
 if(!h.sample)return fallback
 const at=x=>h.sample(e.sx+e.ux*x-e.uz*d,e.sz+e.uz*x+e.ux*d)
 const z=at(t)
 if(!Number.isFinite(z))return fallback
 const l=at(t-w*.47)??z,r=at(t+w*.47)??z
 const cap=Math.min(Math.max(l,r,z),z+.227)
 const y=Math.min(h.top-1.92,cap+.088)
 return {y,left:l,right:r,grade:r-l}
}


// Storefront and residential stairs follow the four corners of the slab.
// Keep a continuous riser below every tread on a sloping frontage.
export function sampleWall(h,e,t,d,fallback=h.base){
 return h.sample?.(e.sx+t*e.ux-d*e.uz,e.sz+t*e.uz+d*e.ux)??fallback
}
export function steps(h,e,at,x,high,w,start,end,col=0xb6b3a7,nose=true){
 if(end-start<.086||w<.353)return
 const reach=end-start
 const toe=sampleWall(h,e,x,end)
 const lower=sampleWall(h,e,x-w*.479,end)
 const upper=sampleWall(h,e,x+w*.479,end)
 const low=Math.min(lower,upper,toe,sampleWall(h,e,x-w*.48,start),sampleWall(h,e,x+w*.48,start))
 const rise=high-toe
 const count=Math.max(1,Math.min(Math.floor(reach/.253),Math.round(rise/.146),5))
 const dh=rise/count
 const tread=(reach-.062)/count
 const bottom=Math.min(low,high)-.082
 for(let i=0;i<count;i++){
  const y=high-i*dh,front=start+.062+(i+1)*tread,back=start+(i===0?0:.062+i*tread)
  at(x,(y+bottom)*.5,(front+back)*.5,w,y-bottom,front-back+.018,col,16)
  if(nose&&count>1)at(x,y-.022,front+.01,w+.015,.044,.059,0xc8c0ac,23)
 }
 return {high,toe,lower,upper,count,front:start+tread+.062}
}