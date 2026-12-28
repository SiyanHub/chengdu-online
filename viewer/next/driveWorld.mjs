import {WalkGrid,worldMeshes,sequence,hitPrism,EYE} from './walknet.mjs'
import {Obstacles,obstacleKey,vehicleDistance} from './solids.mjs'
import {roadCar} from './driveFleet.mjs'

const {abs,min,max,floor,hypot,sin,cos}=Math
const clamp=(x,a,b)=>min(b,max(a,x))

// Triangle vs an oriented car body. Work in its sloping local frame. Test
// three box axes, then the face normal and nine edge cross-products. This
// also catches a thin wall with neither a wheel nor the centre behind it.
function separated(a,b,x,y,u,v,r,s){
 const p=a*y-b*x,q=a*v-b*u,h=r*abs(b)+s*abs(a)
 return min(p,q)>h||max(p,q)<-h
}
function edge(x,y,z,a,b,c,u,v,w,l,h,d){
 return separated(a,b,x,y,u,v,l,h)||separated(b,c,y,z,v,w,h,d)||separated(c,a,z,x,w,u,d,l)
}
function triangle(x,y,z,u,v,w,a,b,c,l,h,d){
 if(min(x,u,a)>l||max(x,u,a)<-l||min(y,v,b)>h||max(y,v,b)<-h||min(z,w,c)>d||max(z,w,c)<-d)return false
 const p=u-x,q=v-y,r=w-z,e=a-x,f=b-y,g=c-z
 const nx=q*g-r*f,ny=r*e-p*g,nz=p*f-q*e
 if(abs(x*nx+y*ny+z*nz)>l*abs(nx)+h*abs(ny)+d*abs(nz))return false
 return !edge(x,y,z,p,q,r,a,b,c,l,h,d)&&!edge(a,b,c,-e,-f,-g,u,v,w,l,h,d)&&!edge(u,v,w,a-u,b-v,c-w,x,y,z,l,h,d)
}
function solid(c,o){
 if(o.foliage)return false
 const x=o.x-c.x,z=o.z-c.z
 if(x*x+z*z>(o.r+2.63)**2)return false
 const X=x*c.u+z*c.v,Z=z*c.u-x*c.v
 let y=c.y+c.pitch*clamp(X,-c.a,c.a)+c.roll*clamp(Z,-c.b,c.b)
 if(!o.a){
  return o.lo<y+c.height&&o.hi>y+.23&&vehicleDistance(o.x,o.z,c)<o.r*o.r
 }
 const p=x*o.u+z*o.v,q=z*o.u-x*o.v
 if(o.dx||o.dz)y+=o.dx*clamp(p,-o.a,o.a)+o.dz*clamp(q,-o.b,o.b)
 if(o.lo>y+c.height||o.hi<y+.23)return false
 const co=abs(o.u*c.u+o.v*c.v),si=abs(o.u*c.v-o.v*c.u)
 return abs(X)<c.a+co*o.a+si*o.b&&abs(Z)<c.b+co*o.b+si*o.a&&
  abs(p)<o.a+co*c.a+si*c.b&&abs(q)<o.b+co*c.b+si*c.a
}

export class DriveWorld{
 constructor(host){
  this.host=host
  this.mask=host.foot.mask
  this.stamp=0
 }
 refresh(x,z,y,force=false){
  const {tiles,streets,sport}=this.host,old=this.grid,now=performance.now()
  const build=force||!old||abs(old.x-x)>9.5||abs(old.z-z)>9.5||abs(old.y-y)>3.3
  if(!build&&now-this.probed<180)return
  this.probed=now
  const meshes=worldMeshes(tiles,streets,sport,x,z,26)
  if(build||sequence(meshes)!==old.key){
   this.grid=new WalkGrid(meshes,x,y,z,20,5,8.7)
   this.tested=new Uint32Array(this.grid.count)
   this.objects=new Obstacles(this.host,x,z,23)
  }else if(this.objects.key!==obstacleKey(this.host)){
   this.objects=new Obstacles(this.host,x,z,23)
  }
 }
 clearBody(car){
  if(this.host.streets?.traffic?.intersects(car))return false
  const {x,z,y,u,v,a,b,height,pitch,roll}=car
  const sx=a*abs(u)+b*abs(v),sz=a*abs(v)+b*abs(u)
  const obs=this.objects.cells
  for(let i=floor((x-sx)/6);i<=floor((x+sx)/6);i++)for(let j=floor((z-sz)/6);j<=floor((z+sz)/6);j++){
   const bin=obs.get(i*4096+j)
   if(bin)for(const obj of bin)if(solid(car,obj))return false
  }
  const g=this.grid,s=this.tested,stamp=++this.stamp
  const {X,Y,Z,kind,low,high}=g.data
  const l=floor((x-sx-g.offsetX)*g.inv),r=floor((x+sx-g.offsetX)*g.inv)
  const bot=floor((z-sz-g.offsetZ)*g.inv),top=floor((z+sz-g.offsetZ)*g.inv)
  if(l<0||bot<0||r>=g.n||top>=g.n)return false
  const tilt=abs(pitch)*a+abs(roll)*b,base=y+.253-tilt,roof=y+height+tilt
  const h=.5*(height-.253),m=y+height-h
  for(let i=l;i<=r;i++)for(let j=bot;j<=top;j++){
   const cell=g.cells[i+j*g.n]
   if(!cell)continue
   for(let k=0;k<cell.length;k++){
    const id=cell[k]
    if(s[id]===stamp)continue
    s[id]=stamp
    if(high[id]<base||low[id]>roof||kind[id]===0)continue
    const p=3*id,q=p+1,t=p+2
    const ax=X[p]-x,bx=X[q]-x,cx=X[t]-x
    if(min(ax,bx,cx)>sx||max(ax,bx,cx)<-sx)continue
    const az=Z[p]-z,bz=Z[q]-z,cz=Z[t]-z
    if(min(az,bz,cz)>sz||max(az,bz,cz)<-sz)continue
    const xa=ax*u+az*v,za=az*u-ax*v,xb=bx*u+bz*v,zb=bz*u-bx*v,xc=cx*u+cz*v,zc=cz*u-cx*v
    if(triangle(xa,Y[p]-m-xa*pitch-za*roll,za,xb,Y[q]-m-xb*pitch-zb*roll,zb,xc,Y[t]-m-xc*pitch-zc*roll,zc,a,h,b))return false
   }
  }
  return true
 }
 // Track a single height layer throughout, including overpasses over water.
 // The tyres must have support on this layer and fit a plausible road plane.
 settle(car,first=false){
  const g=this.grid,{x,y,z,u,v}=car
  const base=g.floor(x,z,y-(first?.58:.307),y+(first?.45:.228),false,this.mask)
  if(!base||base.kind===3)return false
  const wheelbase=2.785*car.lengthScale,track=1.67*car.widthScale
  const wheel=(f,r)=>{
   const h=base.y+car.pitch*f+car.roll*r
   const p=g.floor(x+u*f-v*r,z+v*f+u*r,h-(first?.44:.319),h+(first?.4:.242),false,this.mask)
   return p&&p.kind!==3?p.y:NaN
  }
  const front=wheelbase*.494,rear=front-wheelbase,w=track*.5
  const fl=wheel(front,-w),fr=wheel(front,w),rl=wheel(rear,-w),rr=wheel(rear,w)
  if(!Number.isFinite(fl+fr+rl+rr))return false
  const pitch=(fl+fr-rl-rr)*.5/wheelbase,roll=(fr+rr-fl-rl)*.5/track
  const level=(fl+fr+rl+rr)*.25-pitch*(front+rear)*.5
  if(abs(pitch)>.24||abs(roll)>.162||abs(level-base.y)>.197||abs(fl+rr-fr-rl)>.43)return false
  car.y=level;car.pitch=pitch;car.roll=roll
  car.road=base.kind===5||base.kind===2
  car.ground=base.kind
  return this.clearBody(car)
 }
 // A camera boom can pass over a parked hatchback but must retract before
 // reaching the face of a building, a bridge, a bus or a dense tree crown.
 viewClear(x,y,z,leaves=true){
  if(this.objects.overlaps(x,z,y-.19,y+.19,.215,leaves))return false
  const g=this.grid,cell=g.at(x,z)
  if(!cell)return false
  const {X,Y,Z,low,high,kind}=g.data
  for(const i of cell){
   if(!kind[i]||low[i]>y+.19||high[i]<y-.19)continue
   const a=i*3,b=a+1,c=a+2
   if(hitPrism(X[a]-x,Y[a],Z[a]-z,X[b]-x,Y[b],Z[b]-z,X[c]-x,Y[c],Z[c]-z,y-.19,y+.19,.215))return false
  }
  return true
 }
 // Look for an accessible side door. Also test the path from the door so
 // a very thin wall can never put the player in an adjacent apartment.
 door(car){
  const {x,y,z,u,v}=car
  for(const distance of [1.59,1.34,1.91,2.27])for(const station of [.421,-.744,.93,-1.47])for(const side of [-1,1]){
   const r=distance*side,f=station*car.lengthScale
   const a=x+u*f-v*r,b=z+v*f+u*r,h=y+car.pitch*f+car.roll*r
   const p=this.grid.floor(a,b,h-.58,h+.28,true,this.mask)
   if(!p||!this.grid.clear(a,b,p.y)||this.objects.overlaps(a,b,p.y+.32,p.y+1.86,.265)||this.host.streets?.traffic?.overlaps(a,b,p.y,.43))continue
   let safe=true
   for(let t=car.b+.1;t<distance-.08;t+=.23){
    const dx=x+u*f-v*side*t,dz=z+v*f+u*side*t
    if(!this.grid.clear(dx,dz,h,.137)||this.objects.overlaps(dx,dz,h+.34,h+1.64,.134)||this.host.streets?.traffic?.overlaps(dx,dz,h,.19)){safe=false;break}
   }
   if(safe)return {x:a,y:p.y,z:b}
  }
  return null
 }
 // For a delivery, align the car with the local road ribbon when there is
 // one. UV.x is chainage in metres. It also works on roads without a name.
 roadAt(x,z,y,axis){
  let best=Infinity,road=null
  for(const [mesh,type] of this.grid.meshes){
   if(type!==5||!mesh.geometry.attributes.lane)continue
   const {index,attributes}=mesh.geometry,p=attributes.position.array,uv=attributes.uv.array
   const lane=attributes.lane.array,X=x-mesh.position.x,Z=z-mesh.position.z
   for(let i=0;i<index.count;i+=3){
    const j=index.array[i],k=index.array[i+1],q=index.array[i+2]
    if(k===j||q===k||q===j||lane[4*j]<3||lane[4*j]>9)continue
    const l=j*3,dx=p[l]-X,dz=p[l+2]-Z,dy=p[l+1]-y
    if(abs(dx)>20||abs(dz)>20||abs(dy)>1.6)continue
    // Either end of the ribbon's diagonal can share the same chainage.
    // Pick the edge with matching lateral coordinate instead.
    const near=abs(uv[2*k+1]-uv[2*j+1])<=abs(uv[2*q+1]-uv[2*j+1])?k:q
    let a=p[near*3]-p[l],b=p[near*3+2]-p[l+2]
    const length=hypot(a,b),increasing=uv[2*near]>uv[2*j]
    if(length<.008)continue
    a/=length;b/=length
    if(!increasing){a=-a;b=-b}
    // Recover the centre from the actual cross-road texture coordinate.
    // Using the closest ribbon vertex alone can select the oncoming lane.
    const cx=dx+uv[2*j+1]*b,cz=dz-uv[2*j+1]*a
    const along=clamp(-cx*a-cz*b,increasing?0:-length,increasing?length:0)
    const px=cx+a*along,pz=cz+b*along,dist=hypot(px,pz)
    const half=lane[4*j+2]*.125,flags=lane[4*j+1]
    // The map can specify which of two overlapping ribbons was selected.
    // Keep opposite headings equivalent. A more distant street must still lose.
    const tie=Number.isFinite(axis)?.4*(1-abs(a*sin(axis)-b*cos(axis))):0
    const cost=max(0,dist-half)**2+.053*dist*dist+2.2*dy*dy+tie
    if(cost>=best||half<1.47)continue
    road={x:x+px,z:z+pz,a,b,half,lanes:max(1,flags&15),one:flags&16?(flags&64?-1:1):0}
    best=cost
   }
  }
  return road
 }
 delivery(foot,seed){
  const {x,z}=foot.eye,y=foot.floor,facing=foot.yaw-Math.PI*.5
  this.refresh(x,z,y,true)
  const road=this.roadAt(x,z,y)
  const visible=(a,b)=>{
   const radius=hypot(a-x,b-z)
   for(let d=.24;d<radius-.3;d+=.27){
    if(!this.viewClear(x+d*(a-x)/radius,y+EYE-.58*d/radius,z+d*(b-z)/radius,false))return false
   }
   return true
  }
  let best=Infinity,choice=null
  let heading=facing
  if(road){
   const {a,b,half,lanes,one}=road
   const forward=one||(a*cos(facing)+b*sin(facing)>=0?1:-1)
   heading=Math.atan2(b*forward,a*forward)
   // A right-hand traffic lane closest to the curb, with the player on the
   // outside of the collision volume and the door within walking reach.
   for(const s of one?[one]:[forward,-forward]){
    const lateral=lanes>1?s*max(0,half-.235-(2*half-.47)/lanes*.5):0
    for(const station of [3.54,2.97,1.96,.74,0,-1.75,-3.15]){
     const px=road.x+a*station*s-b*lateral,pz=road.z+b*station*s+a*lateral
     const radius=hypot(px-x,pz-z)
     if(radius>5.35||radius<1.95)continue
     const c=roadCar('delivery',px,y,pz,Math.atan2(b*s,a*s),seed)
     const gap=Math.sqrt(vehicleDistance(x,z,c))
     if(gap<.885||gap>2.67)continue
     const alignment=((px-x)*cos(facing)+(pz-z)*sin(facing))/radius
     const score=abs(gap-1.61)+1.36*(1-alignment)+(s===forward?0:.69)
     if(score>=best||!this.settle(c,true)||c.ground!==5||!this.door(c)||!visible(px,pz))continue
     best=score;choice=c
    }
   }
   if(choice)return choice
  }
  for(const radius of [3.56,2.76,4.38,2.08,5.5,6.9]){
   for(const side of [0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,7,-7,8]){
    const t=facing+side*Math.PI/8,a=x+radius*cos(t),b=z+radius*sin(t)
    const p=this.grid.floor(a,b,y-.68,y+.48,true,this.mask)
    if(!p||p.kind===3||p.kind===4&&abs(p.y-foot.ht(a,-b))>1.22)continue
    const score=abs(side)*.373+abs(radius-3.56)*1.2+(p.kind===5?0:2.7)
    if(score>=best)continue
    for(const orientation of !road?[t,t+Math.PI*.5]:[heading,t,t+Math.PI*.5]){
     const car=roadCar('delivery',a,p.y,b,orientation,seed)
     const gap=vehicleDistance(x,z,car)
     if(gap<.826**2||!this.settle(car,true)||!this.door(car))continue
     if(!visible(a,b))continue
     best=score;choice=car
     if(score===0)return car
     break
    }
   }
  }
  return choice
 }
}
