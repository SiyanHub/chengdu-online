// Local axes in metres. +X points ahead, +Y up and +Z right.
import * as T from 'three'

export class Parts{
 pos=[];colors=[];styles=[]
 color=new T.Color()
 tri(a,b,c,k,style=0){
  this.pos.push(...a,...b,...c)
  const {r,g,b:blue}=this.color.setHex(k)
  this.colors.push(r,g,blue,r,g,blue,r,g,blue)
  this.styles.push(style,style,style)
 }
 quad(a,b,c,d,k,style){
  this.tri(a,b,c,k,style);this.tri(a,c,d,k,style)
 }
 join(a,b,k,style){
  for(let i=0;i<a.length;i++){
   const j=(i+1)%a.length
   this.quad(a[i],a[j],b[j],b[i],k,style)
  }
 }
 cap(r,k,style){
  for(let j=1;j<r.length-1;j++)this.tri(r[0],r[j],r[j+1],k,style)
 }
 box(x,y,z,w,h,d,k,style){
  const r=s=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>[x+u*w*.5,y+v*h*.5,z+s*d*.5])
  const a=r(-1),b=r(1)
  this.cap(a.slice().reverse(),k,style);this.cap(b,k,style);this.join(a,b,k,style)
 }
 // Rounded trim faces lie in the Y/Z plane. Cab components face -X.
 fascia(x,y,z,depth,h,w,r,color,style=0,tilt=0){
  r=Math.min(r,.495*h,.495*w)
  const points=[]
  for(let i=0;i<4;i++){
   const u=i===0||i===3?w*.5-r:r-w*.5,v=i<2?h*.5-r:r-h*.5
   for(let j=0;j<=2;j++){
    const angle=(i+j*.5)*Math.PI*.5
    points.push([v+r*Math.sin(angle),u+r*Math.cos(angle)])
   }
  }
  const end=d=>points.map(([v,u])=>[x+d+v*tilt,y+v,z+u])
  const a=end(-depth*.5),b=end(depth*.5)
  this.cap(a,color,style)
  this.cap(b.slice().reverse(),color,style)
  this.join(a,b,color,style)
 }
 // One draw for curved rails, welt seams and small cylindrical details.
 tube(points,r,color,style=0,steps=6,closed=false){
  let previous,start
  const up=new T.Vector3(0,1,0),along=new T.Vector3(),across=new T.Vector3(),other=new T.Vector3()
  const n=points.length
  for(let i=0;i<n;i++){
   const a=points[i?i-1:closed?n-1:0],b=points[i+1<n?i+1:closed?0:n-1]
   const [x,y,z]=points[i]
   along.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize()
   if(i===0&&Math.abs(along.y)>.85)up.set(0,0,1)
   across.crossVectors(along,up).normalize()
   other.crossVectors(across,along).normalize()
   up.copy(other)
   const ring=[]
   for(let j=0;j<steps;j++){
    const t=Math.PI*2*j/steps,c=Math.cos(t)*r,s=Math.sin(t)*r
    ring.push([x+c*across.x+s*other.x,y+c*across.y+s*other.y,z+c*across.z+s*other.z])
   }
   if(previous)this.join(previous,ring,color,style)
   else start=ring
   previous=ring
  }
  if(closed)this.join(previous,start,color,style)
  else{
   this.cap(start,color,style)
   this.cap(previous.slice().reverse(),color,style)
  }
 }
 geometry(){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(this.pos,3))
  g.setAttribute('color',new T.Float32BufferAttribute(this.colors,3))
  g.setAttribute('finish',new T.Float32BufferAttribute(this.styles,1))
  g.computeVertexNormals()
  // Smooth just the outer shell. Keep cut lines, grilles and trim crisp.
  if(this.smoothUntil){
   const p=g.attributes.position,n=g.attributes.normal,groups=new Map()
   for(let i=0;i<this.smoothUntil;i++){
    const style=this.styles[i]
    if(style!==1&&style!==2)continue
    const key=[style,p.getX(i),p.getY(i),p.getZ(i)].join(',')
    let q=groups.get(key)
    if(!q)groups.set(key,q={sum:new T.Vector3(),ids:[]})
    q.sum.x+=n.getX(i);q.sum.y+=n.getY(i);q.sum.z+=n.getZ(i)
    q.ids.push(i)
   }
   for(const {sum,ids} of groups.values()){
    if(sum.lengthSq()<.1)continue
    sum.normalize()
    for(const i of ids)n.setXYZ(i,sum.x,sum.y,sum.z)
   }
  }
  return g
 }
}
