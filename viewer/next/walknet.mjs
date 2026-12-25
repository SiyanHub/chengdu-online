// Local collision queries for an eye-level visit. Keep the 3D floors of
// bridges and sunken squares separate from the terrain. All positions here
// are in renderer axes, metres, east / up / south.
const max=Math.max,min=Math.min,abs=Math.abs,floor=Math.floor
export const EYE=1.64,HEIGHT=1.83,STEP=.305,DROP=.711,RAD=.228
const FAT=.246
const bounds=new WeakMap(),chunk=64
export {chunk as pickChunk}
export function prepare(g){
 const I=g.index,P=g.attributes.position.array,n=I.count,A=I.array
 const old=bounds.get(g)
 if(old&&old.rev===I.version)return old.box
 const box=new Float32Array(Math.ceil(n/(3*chunk))*6)
 for(let j=0,b=0;j<n;j+=3*chunk,b+=6){
  let l=Infinity,m=Infinity,f=Infinity,r=-Infinity,u=-Infinity,t=-Infinity
  const end=min(j+3*chunk,n)
  for(let i=j;i<end;i++){
   const ix=3*A[i],x=P[ix],y=P[ix+1],z=P[ix+2]
   if(x<l)l=x;if(x>r)r=x;if(y<m)m=y;if(y>u)u=y;if(z<f)f=z;if(z>t)t=z
  }
  box[b]=l;box[b+1]=m;box[b+2]=f;box[b+3]=r;box[b+4]=u;box[b+5]=t
 }
 bounds.set(g,{rev:I.version,box})
 return box
}
export function worldMeshes(tiles,streets,sport,x,z,r=120){
 let a=[]
 function from(group,kind){
  if(!group?.visible)return
  for(const mesh of group.children){
   const g=mesh.geometry
   if(!mesh.visible||!g?.index||mesh.name==='Markings')continue
   if(!g.boundingBox)g.computeBoundingBox()
   const b=g.boundingBox,k=mesh.position
   if(k.x+b.min.x>x+r||k.z+b.min.z>z+r||k.x+b.max.x<x-r||k.z+b.max.z<z-r)continue
   a.push([mesh,mesh===group.children[0]?kind:(kind===1?2:kind)])
  }
 }
 for(const t of tiles.tiles.values()){from(t.land,1);from(t.blocks,3)}
 from(tiles.inProgress,3)
 for(const g of tiles.places.groups.values())from(g,4)
 for(const g of streets.loaded.values())from(g,5)
 for(const g of sport.loaded.values())from(g,6)
 return a
}
export function sequence(meshes){return meshes.map(([m])=>m.id+'-'+m.geometry.index.version).join(':')}
// A uniform grid covers the visitor's neighbourhood only. It caches face
// numbers instead of making a second copy of the entire city.
class Cell{
 constructor(){
  this.X=[];this.Y=[];this.Z=[];this.kind=[];this.D=[];this.n=[];this.low=[];this.high=[]
 }
 add(ax,ay,az,bx,by,bz,cx,cy,cz,kind){
  this.X.push(ax,bx,cx);this.Y.push(ay,by,cy);this.Z.push(az,bz,cz)
  this.kind.push(kind)
  this.low.push(min(ay,by,cy));this.high.push(max(ay,by,cy))
  const det=(bx-ax)*(cz-az)-(bz-az)*(cx-ax)
  this.D.push(abs(det)<1e-9?0:1/det)
  const u=(by-ay)*(cz-az)-(bz-az)*(cy-ay),w=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
  this.n.push(det*det>=.44*(det*det+u*u+w*w)&&abs(det)>1e-9)
 }
}
export class WalkGrid{
 constructor(meshes,x,y,z,span=12,depth=5,sky=5){
  this.x=x;this.y=y;this.z=z;this.span=span;this.depth=depth;this.sky=sky
  this.key=sequence(meshes)
  this.n=max(8,Math.round(span*2))
  this.offsetX=x-span;this.offsetZ=z-span;this.inv=this.n/(2*span)
  this.cells=new Array(this.n*this.n)
  this.count=0
  this.meshes=meshes
  for(const [m,type] of meshes)this.fill(m,type)
 }
 fill(m,type){
  const g=m.geometry,box=prepare(g),I=g.index.array,P=g.attributes.position.array
  const x0=m.position.x,y0=m.position.y,z0=m.position.z
  const s=this.span+FAT
  const lo=this.x-x0-s,hi=this.x-x0+s,b=this.z-z0-s,t=this.z-z0+s
  const floorY=this.y-y0-this.depth,topY=this.y-y0+this.sky
  const L=x0-this.offsetX,B=z0-this.offsetZ,N=this.n,M=this.inv
  const lamp=g.attributes.lamp?.array
  for(let v=0,j=0;v<box.length;v+=6,j+=3*chunk){
   if(box[v]>hi||box[v+1]>topY||box[v+2]>t||box[v+3]<lo||box[v+4]<floorY||box[v+5]<b)continue
   const end=min(I.length,j+3*chunk)
   for(let i=j;i<end;i+=3){
    const a=I[i]*3,r=I[i+1]*3,k=I[i+2]*3
    if(a===r||r===k||k===a)continue
    const A=P[a],D=P[r],G=P[k],X=min(A,D,G),U=max(A,D,G)
    if(X>hi||U<lo)continue
    const C=P[a+2],F=P[r+2],J=P[k+2],Z=min(C,F,J),V=max(C,F,J)
    if(Z>t||V<b)continue
    const H=P[a+1],Q=P[r+1],W=P[k+1]
    if(min(H,Q,W)>topY||max(H,Q,W)<floorY)continue
    const code=lamp?lamp[I[i]*4+3]:0
    if(type===4&&[7,10].includes(code))continue // leaf clouds and light strips
    const kind=type===4&&[8,31,50].includes(code)?0:type
    const u1=max(0,floor((X+L-FAT)*M)),u2=min(N-1,floor((U+L+FAT)*M))
    const v1=max(0,floor((Z+B-FAT)*M)),v2=min(N-1,floor((V+B+FAT)*M))
    const index=this.count++
    for(let jz=v1;jz<=v2;jz++)for(let ix=u1+jz*N;ix<=u2+jz*N;ix++){
     const cell=this.cells[ix]??=[]
     cell.push(index)
    }
    if(!this.data)this.data=new Cell()
    this.data.add(A+x0,H+y0,C+z0,D+x0,Q+y0,F+z0,G+x0,W+y0,J+z0,kind)
   }
  }
 }
 at(x,z){
  let u=floor((x-this.offsetX)*this.inv),v=floor((z-this.offsetZ)*this.inv)
  return u<0||v<0||u>=this.n||v>=this.n?null:this.cells[v*this.n+u]
 }
 floor(x,z,low,high,open=false,mask=null){
  const a=this.at(x,z)
  if(!a?.length)return null
  const {X,Y,Z,D,n,kind,low:bottom,high:top}=this.data
  let best=-Infinity,mode=-1,shade=Infinity
  for(let j=0;j<a.length;j++){
   const id=a[j],u=id*3,v=u+1,w=v+1
   if(!D[id]||top[id]<low||top[id]<best-.005||(!open&&bottom[id]>high))continue
   const dx=x-X[u],dz=z-Z[u]
   const p=(dx*(Z[w]-Z[u])-dz*(X[w]-X[u]))*D[id]
   if(p<-.000001||p>1.000001)continue
   const q=((X[v]-X[u])*dz-(Z[v]-Z[u])*dx)*D[id]
   if(q<-.000001||p+q>1.000001)continue
   const y=Y[u]+p*(Y[v]-Y[u])+q*(Y[w]-Y[u])
   if(open&&y>high&&(kind[id]===3||open==='sky'&&kind[id]===4))shade=min(shade,y)
   if(!n[id]||y<low||y>high||y<best-.0001)continue
   if(y<=best+.0001&&kind[id]<mode)continue
   best=y;mode=kind[id]
  }
  if(mode<=0||mode===3&&open||shade<Infinity||mode===1&&mask?.water(x,z))return null
  return {y:best,kind:mode}
 }
 clear(x,z,h,r=RAD){
  const a=this.at(x,z)
  if(!a?.length)return false
  const {X,Y,Z,low,high,kind}=this.data,b=h+STEP+.015,t=h+HEIGHT
  for(let j=0;j<a.length;j++){
   let i=a[j],q=i*3
   if(high[i]<b||low[i]>t||kind[i]===0)continue
   let ax=X[q]-x,bx=X[q+1]-x,cx=X[q+2]-x
   if(max(ax,bx,cx)<-r||min(ax,bx,cx)>r)continue
   let az=Z[q]-z,bz=Z[q+1]-z,cz=Z[q+2]-z
   if(max(az,bz,cz)<-r||min(az,bz,cz)>r)continue
   if(hitPrism(ax,Y[q],az,bx,Y[q+1],bz,cx,Y[q+2],cz,b,t,r))return false
  }
  return true
 }
 tryAt(x,z,h,mask=null){
  const p=this.floor(x,z,h-DROP,h+STEP,false,mask)
  return p&&this.clear(x,z,p.y)?p.y:null
 }
}
// Clip each triangle to the vertical torso interval. A point-in-polygon
// test plus the closest projected edge catches railings and vertical walls.
// Reuse short arrays even in a dense column arcade.
const xx=new Float64Array(7),zz=new Float64Array(7)
let N=0
function edge(x,y,z,X,Y,Z,b,t){
 if(y>=b&&y<=t){xx[N]=x;zz[N++]=z}
 if(y<b&&Y>b||y>b&&Y<b){const f=(b-y)/(Y-y);xx[N]=x+(X-x)*f;zz[N++]=z+(Z-z)*f}
 if(y<t&&Y>t||y>t&&Y<t){const f=(t-y)/(Y-y);xx[N]=x+(X-x)*f;zz[N++]=z+(Z-z)*f}
}
export function hitPrism(ax,ay,az,bx,by,bz,cx,cy,cz,b,t,r){
 N=0
 if(max(ay,by,cy)<b||min(ay,by,cy)>t)return false
 edge(ax,ay,az,bx,by,bz,b,t);edge(bx,by,bz,cx,cy,cz,b,t);edge(cx,cy,cz,ax,ay,az,b,t)
 let interior=false
 for(let j=0,k=N-1;j<N;k=j++){
  const u=xx[k],v=zz[k],dx=xx[j]-u,dz=zz[j]-v
  const d=dx*dx+dz*dz
  const m=d?max(0,min(1,-(u*dx+v*dz)/d)):0
  if((u+m*dx)**2+(v+m*dz)**2<=r*r)return true
  if((v>0)!==(zz[j]>0)&&u-v*dx/dz>0)interior=!interior
 }
 return interior
}
export class WaterMask{
 constructor(tiles){this.tiles=tiles;this.image=null}
 water(x,z){
  const i=Math.round(x/4096),j=Math.round(-z/4096)
  const t=this.tiles.tiles.get(i+'_'+j)?.land?.userData.control?.image
  if(!t?.width)return false
  const factor=t.width/4096,u=floor((x-i*4096+2048)*factor),v=floor((z+j*4096+2048)*factor)
  if(this.image!==t||this.a>u||this.b>v||this.a+64<=u||this.b+64<=v){
   this.image=t;this.a=u-32;this.b=v-32
   this.canvas??=document.createElement('canvas')
   const c=this.canvas;c.width=c.height=64
   const g=c.getContext('2d',{willReadFrequently:true})
   g.drawImage(t,this.a,this.b,64,64,0,0,64,64)
   this.pixels=g.getImageData(0,0,64,64).data
  }
  return this.pixels[4*((v-this.b)*64+u-this.a)]>142
 }
}
