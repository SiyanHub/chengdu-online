// Work from the exact triangles that are visible after landmark masks. A
// carriageway has two, three or seven samples across each cross-section.
// The lane attributes and metre UVs are written by scripts/transport.py.
import {prepare,pickChunk,worldMeshes,hitPrism,sequence} from './walknet.mjs'
import {Obstacles} from './solids.mjs'
const {min,max,abs,floor,hypot,ceil}=Math

function along(p,uv,lane,i,n,side,sign,o){
 const width=uv[2*(i+n-1)+1]-uv[2*i+1]
 const t=(side-uv[2*i+1])*(n-1)/width
 const j=min(n-2,max(0,floor(t))),f=t-j,a=(i+j)*3
 const x=p[a+3]-p[a],y=p[a+4]-p[a+1],z=p[a+5]-p[a+2]
 return [o.x+p[a]+f*x,o.y+p[a+1]+f*y,o.z+p[a+2]+f*z,
   sign*y/max(.1,hypot(x,z)),(lane[i*4+3]-74)/6]
}

// A dedicated layer can replace a street or provide special junction
// controls, such as the Tianfu Square or Jiaozi Avenue reconstructions.
function excluded(x,z,areas,active){
 for(const [a,b,w,h,u,v] of areas)if(abs((x-a)*u-(z+b)*v)<w+5&&abs((x-a)*v+(z+b)*u)<h+5)return true
 return active.has('avenue')&&abs(x+547)<40&&abs(z-8303)<39
}

export function localRoads(streets,x,y,z,radius){
 const out=[],areas=[],places=streets.tiles.places
 for(const group of places.groups.values())if(group.visible)for(const m of group.children){
  const e=m.userData.place?.roadspace
  if(e)areas.push(e)
 }
 for(const root of streets.loaded.values()){
  if(!root.visible)continue
  const mesh=root.children[0],g=mesh.geometry,o=mesh.position
  const px=x-o.x,pz=z-o.z,r=radius+36
  if(abs(px)>2048+r||abs(pz)>2048+r||!g.index||!g.attributes.lane)continue
  const box=prepare(g),I=g.index.array,p=g.attributes.position.array
  const uv=g.attributes.uv.array,L=g.attributes.lane.array
  const chunk=3*pickChunk
  for(let b=0,start=0;b<box.length;b+=6,start+=chunk){
   if(box[b]>px+r||box[b+2]>pz+r||box[b+3]<px-r||box[b+5]<pz-r)continue
   const end=min(I.length,start+chunk)
   for(let j=start;j<end;j+=3){
    const i=I[j],rank=L[i*4],next=I[j+2],d=next-i
    if(rank<4||rank>9||I[j+1]!==i+1||d!==2&&d!==3&&d!==7)continue
    if(uv[i*2+1]+uv[(next-1)*2+1]!==0||uv[next*2]<=uv[i*2])continue
    if(abs(p[3*i]-px)>r||abs(p[3*i+2]-pz)>r||abs(p[3*i+1]+o.y-y)>24)continue
    const flags=L[i*4+1],n=flags&15,one=!!(flags&16),width=L[i*4+2]*.25,lw=(width-.47)/n
    // Some arterials briefly change class where the mapped ways split.
    // Include only broad connectors and two-lane streets with room on
    // both sides of the centreline. Keep narrow residential lanes quiet.
    const pair=!one&&rank>=5&&n===2&&width>=10.5&&width<=11.5
    if(rank===4&&(n<3||width<9.4))continue
    if(!pair&&((one?n<2:n<4||n%2)||lw<2.65||lw>4.7))continue
    // Leave the rightmost lane in each direction available for parked cars.
    // In a two-way street, right-hand traffic uses the positive half-width.
    const surface=pair&&!(flags&32)?{mesh,j,d,half:width*.5}:null
    for(const sign of one?[flags&64?-1:1]:[1,-1]){
     const side=sign*lw*(one?(n%2?0:-.5):.5)
     const a=along(p,uv,L,i,d,side,sign,o),b=along(p,uv,L,next,d,side,sign,o)
     const mx=(a[0]+b[0])*.5,mz=(a[2]+b[2])*.5
     if((mx-x)**2+(mz-z)**2>radius*radius||excluded(mx,mz,areas,places.active))continue
     out.push(sign>0?{rank,a,b,surface}:{rank,a:b,b:a,surface})
    }
   }
  }
 }
 return out
}

// Only low walls or structures spanning a candidate lane can obstruct it.
// Reuse the walker's chunk bounds, then test a sparse lane sample lattice
// against actual triangles. This avoids constructing a 400 m pedestrian grid.
export function obstacles(host,x,z,r){
 const meshes=worldMeshes(host.tiles,host.streets,host.sport,x,z,r)
   .filter(([,kind])=>kind===3||kind===4||kind===6)
 return {meshes,key:sequence(meshes)}
}
function streetObjects(host,x,z,r){
 const {arch,canopy,streets}=host
 return new Obstacles({arch,canopy,streets:{lamps:streets.lamps,park:streets.park,fleet:{vehicles:new Map()}}},x,z,r)
}
function clip(roads,meshes,objects,x,z,r){
 const bins=new Map(),unit=10
 let bottom=Infinity,top=-Infinity
 for(const road of roads){
  const {a,b}=road,steps=ceil(hypot(b[0]-a[0],b[2]-a[2])/1.36)
  for(let j=0;j<steps;j++){
   const t=(j+.5)/steps
   const px=a[0]+(b[0]-a[0])*t,h=a[1]+(b[1]-a[1])*t,pz=a[2]+(b[2]-a[2])*t
   if(objects.overlaps(px,pz,h+.27,h+1.84,1.26)){
    road.blocked=true
    break
   }
   const id=floor(px/unit)*65536+floor(pz/unit)
   let bin=bins.get(id)
   if(!bin)bins.set(id,bin=[])
   bin.push({px,pz,h,road})
   bottom=min(bottom,h+.24);top=max(top,h+1.84)
  }
 }
 if(!bins.size)return
 // Constant-time occupancy lookup for a whole triangle chunk. Most blocks
 // contain facades or details outside the handful of through lanes.
 const chunk=3*pickChunk,margin=1.27
 const left=floor((x-r)/unit)-2,low=floor((z-r)/unit)-2,n=ceil(r*2/unit)+6
 const sums=new Uint16Array(n*n)
 for(let j=1;j<n;j++)for(let i=1;i<n;i++){
  const k=n*j+i
  sums[k]=sums[k-1]+sums[k-n]-sums[k-n-1]+Number(bins.has((left+i)*65536+low+j))
 }
 for(const [m,kind] of meshes){
  const g=m.geometry,box=prepare(g),I=g.index.array,P=g.attributes.position.array
  const lamp=kind===4?g.attributes.lamp?.array:null
  const dx=m.position.x,dy=m.position.y,dz=m.position.z
  const l=x-dx-r,h=x-dx+r,s=z-dz-r,north=z-dz+r,f=bottom-dy,c=top-dy
  for(let q=0,start=0;q<box.length;q+=6,start+=chunk){
   if(box[q]>h||box[q+1]>c||box[q+2]>north||box[q+3]<l||box[q+4]<f||box[q+5]<s)continue
   const x0=max(0,floor((box[q]+dx-margin)/unit)-left-1),x1=min(n-1,floor((box[q+3]+dx+margin)/unit)-left)
   const z0=n*max(0,floor((box[q+2]+dz-margin)/unit)-low-1),z1=n*min(n-1,floor((box[q+5]+dz+margin)/unit)-low)
   if(sums[z1+x1]+sums[z0+x0]===sums[z1+x0]+sums[z0+x1])continue
   const end=min(I.length,start+chunk)
   for(let k=start;k<end;k+=3){
    const a=I[k]*3,b=I[k+1]*3,d=I[k+2]*3
    if(a===b||a===d||b===d)continue
    if(lamp){
     const part=lamp[I[k]*4+3]
     if(part===7||part===8||part===10||part===31||part===50)continue
    }
    const ay=P[a+1],by=P[b+1],cy=P[d+1]
    if(max(ay,by,cy)<f||min(ay,by,cy)>c)continue
    const ax=dx+P[a],bx=dx+P[b],cx=dx+P[d],az=dz+P[a+2],bz=dz+P[b+2],cz=dz+P[d+2]
    const west=max(x-r,min(ax,bx,cx)-margin),east=min(x+r,max(ax,bx,cx)+margin)
    const south=max(z-r,min(az,bz,cz)-margin),north=min(z+r,max(az,bz,cz)+margin)
    const i1=floor(west/unit),i2=floor(east/unit)
    const j1=floor(south/unit),j2=floor(north/unit)
    const minH=min(ay,by,cy)+dy-1.84,maxH=max(ay,by,cy)+dy-.24
    for(let i=i1;i<=i2;i++)for(let j=j1;j<=j2;j++){
     const bin=bins.get(i*65536+j)
     if(!bin)continue
     for(const {px,pz,h,road} of bin){
      if(road.blocked||px<west||px>east||pz<south||pz>north||h<minH||h>maxH)continue
      if(hitPrism(ax-px,ay,az-pz,bx-px,by,bz-pz,cx-px,cy,cz-pz,h+.24-dy,h+1.84-dy,margin))road.blocked=true
     }
    }
   }
  }
 }
}

// Use visible, indexed carriageway faces, including any local masks. The
// mesh also contains the pavement outside the kerb. Metre UVs separate
// asphalt from that pavement even on a tapered or banked intersection.
function asphalt(roads,x,z){
 const triangles=[],seen=new Set()
 for(const {a,surface,blocked} of roads){
  if(!surface||blocked||seen.has(surface)||abs(a[0]-x)>35||abs(a[2]-z)>35)continue
  seen.add(surface)
  const {mesh,j,d,half}=surface,{geometry:g,position:o}=mesh
  const I=g.index.array,P=g.attributes.position.array,U=g.attributes.uv.array
  for(let k=j;k<j+6*(d-1);k+=3){
   const a=I[k],b=I[k+1],c=I[k+2]
   if(a===b||b===c||a===c||a<I[j]||b<I[j]||c<I[j]||max(a,b,c)>=I[j]+d*2)continue
   const X=P[3*a],Y=P[3*a+1],Z=P[3*a+2],W=U[2*a+1]
   const dx=P[3*b]-X,dz=P[3*b+2]-Z,ex=P[3*c]-X,ez=P[3*c+2]-Z
   const det=dx*ez-dz*ex
   if(abs(det)<.01)continue
   triangles.push({x:o.x+X,y:o.y+Y,z:o.z+Z,w:W,half,
    u:ez/det,v:-ex/det,s:-dz/det,t:dx/det,
    du:P[3*b+1]-Y,dv:P[3*c+1]-Y,wu:U[2*b+1]-W,wv:U[2*c+1]-W})
  }
 }
 return (x,y,z)=>{
  for(const p of triangles){
   const dx=x-p.x,dz=z-p.z,a=dx*p.u+dz*p.v
   if(a<-.000001||a>1.000001)continue
   const b=dx*p.s+dz*p.t
   if(b<-.000001||a+b>1.000001)continue
   if(abs(y-p.y-a*p.du-b*p.dv)<.14&&abs(p.w+a*p.wu+b*p.wv)<p.half-.08)return true
  }
  return false
 }
}

// Validate each tyre path and the body swept by the actual Rust spline.
// Returning false keeps the unmodified straight lane and its original end.
function supported(rows,roads,meshes,objects,x,z,r){
 const onRoad=asphalt(roads,rows[14*7],rows[14*7+2]),test=[]
 let last
 for(let i=0;i<rows.length;i+=7){
  const [px,y,pz,u,v,grade,bank]=rows.subarray(i,i+7)
  if((px-x)**2+(pz-z)**2>(r-5)**2)return false
  for(const a of [-1.48,0,1.45])for(const b of [-1,1]){
   if(!onRoad(px+a*u-b*v,y+a*grade+b*bank,pz+a*v+b*u))return false
  }
  if(!objects)continue
  const row=[]
  for(let k=-3;k<=3;k++){
   const d=k*.73,b=[px+u*d,y+d*grade,pz+v*d]
   if(last)test.push({a:last[k+3],b})
   row.push(b)
  }
  last=row
 }
 if(!objects)return true
 clip(test,meshes,objects,rows[14*7],rows[14*7+2],16)
 return !test.some(s=>s.blocked)
}

// Protect the mission start, player-parked cars, deliveries and landmarks.
// This function receives only data that the street streaming layer already
// holds in memory. It makes no network requests or filesystem reads.
export function buildNetwork(api,host,observer,limit,collision=null,previous=null){
 const {x,y,z}=observer,{streets}=host,garage=streets.garage
 const radius=limit>=10?237:189
 const roads=localRoads(streets,x,y,z,radius)
 const objects=collision&&roads.length?streetObjects(host,x,z,radius):null
 if(objects)clip(roads,collision.meshes,objects,x,z,radius)
 api.cd_traffic_begin(limit)
 for(const row of roads)if(!row.blocked){
  const outer=row.surface&&api.cd_traffic_bend&&api.cd_traffic_allow_bend&&api.cd_traffic_outer
  const send=outer||api.cd_traffic_strip
  send(row.rank,...row.a,...row.b)
 }
 const count=api.cd_traffic_connect(),props=[null],hidden=new Map()
 const near=(a,b)=>abs(a-x)<radius+28&&abs(b-z)<radius+28
 if(count){
  for(const [key,group] of streets.loaded){
   if(!group.visible)continue
   const buf=group.userData.props,{x:dx,z:dz}=group.children[0].position
   if(abs(dx-x)>2048+radius+32||abs(dz-z)>2048+radius+32)continue
   for(let i=0;i<buf.length;i+=8){
    const k=buf[i+4],a=dx+buf[i],b=dz+buf[i+2]
    if(!k||!near(a,b))continue
    let id=0
    if(k<=3){
     const source=key+':'+i
     if(garage.hidden(source))continue
     if(source!=='0_-1:52440'&&(previous?.get(buf)?.has(i)||(a-x)**2+(b-z)**2>9**2)){
      id=props.length
      props.push([buf,i])
     }
    }
    api.cd_traffic_observe(id,k,a,buf[i+1],b,buf[i+3],buf[i+6],buf[i+5])
   }
  }
  for(const car of garage.moved.values())if(near(car.x,car.z))api.cd_traffic_observe(0,1,car.x,car.y,car.z,car.t,0,car.seed)
  for(const cell of streets.tiles.places.groups.values())if(cell.visible)for(const m of cell.children){
   const list=m.userData.place?.parked
   if(list)for(const [a,n,h,t,seed] of list)if(near(a,-n))api.cd_traffic_observe(0,1,a,h,-n,t,0,seed)
  }
 }
 const turns=new Map()
 if(api.cd_traffic_bend&&api.cd_traffic_allow_bend)for(let i=0;i<count;i++){
  const ptr=api.cd_traffic_bend(i)
  if(!ptr)continue
  const samples=new Float64Array(api.memory.buffer,ptr,32*7)
  if(!supported(samples,roads,collision?.meshes,objects,x,z,radius))continue
  const start={x:samples[0],z:samples[2]}
  if(api.cd_traffic_allow_bend(i))turns.set(i,start)
 }
 const size=api.cd_traffic_commit(),ptr=api.cd_traffic_reserved()
 const ids=new Uint32Array(api.memory.buffer,ptr,size)
 for(const id of ids){
  const [buf,i]=props[id]
  if(!hidden.has(buf))hidden.set(buf,new Set())
  hidden.get(buf).add(i)
 }
 return {hidden,count,size,bends:turns.size,turns,segments:roads.length,blocked:roads.filter(r=>r.blocked).length}
}
