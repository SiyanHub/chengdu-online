// All three rear views share one low-resolution picture. The centre mirror
// samples the road behind the driver, the two door mirrors sample its edges.
import * as T from 'three'
import {env} from './atmosphere.js'

function faces(lift){
 const xyz=[],uv=[]
 function glass(x,y,z,width,height,r,u0,u1,v0,v1){
  const ring=[]
  for(let corner=0;corner<4;corner++){
   const a=corner<2?1:-1,b=corner===0||corner===3?1:-1
   for(let i=0;i<=5;i++){
    const t=(corner+i/5)*Math.PI*.5
    ring.push([a*(height*.5-r)+r*Math.sin(t),b*(width*.5-r)+r*Math.cos(t)])
   }
  }
  const vertex=(dy,dz)=>{
   xyz.push(x,y+dy,z+dz)
   // World +Z is to the right in the driver's view and to the left in
   // the rear camera. Reverse U, so a car on the left stays on the left.
   uv.push((u0+u1)*.5-dz/width*(u1-u0),(v0+v1)*.5+dy/height*(v1-v0))
  }
  for(let i=0;i<ring.length;i++){
   vertex(0,0);vertex(...ring[i]);vertex(...ring[(i+1)%ring.length])
  }
 }
 glass(.444,1.371+lift,-.078,.241,.068,.015,.258,.742,.248,.733)
 const centerEnd=xyz.length/3
 for(const side of [-1,1]){
  const start=side<0?.668:.014
  glass(.699,1.017,side*1.012,.177,.077,.03,start,start+.318,.191,.715)
 }
 const geo=new T.BufferGeometry()
 geo.userData.centerEnd=centerEnd
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 return geo
}

export class RearView{
 constructor(lift,dash){
  this.lift=lift
  this.low=innerWidth<740
  const w=this.low?320:512
  this.target=new T.WebGLRenderTarget(w,w*9/32,{generateMipmaps:false})
  this.camera=new T.PerspectiveCamera(36,32/9,.16,this.low?78:112)
  const mat=new T.MeshBasicMaterial({map:this.target.texture,side:T.DoubleSide,color:0xdce4e7})
  mat.userData.drivePreview=true
  this.mesh=new T.Mesh(faces(lift),mat)
  this.dash=dash
  this.offset=0
  this.mesh.name='后视镜'
  this.next=0
  this.time=''
  this.frames=0
 }
 // In portrait, slide only the cabin mirror along its mount. Leaving the
 // eye and the side mirrors fixed keeps the steering column centred.
 fit(aspect){
  const offset=Math.max(-.27,Math.min(0,.51*aspect-.42))
  if(this.offset===offset)return
  const dz=offset-this.offset
  this.offset=offset
  const slide=(g,start,end)=>{
   const p=g.attributes.position
   for(let i=start;i<end;i++)p.setZ(i,p.getZ(i)+dz)
   p.needsUpdate=true
  }
  const glass=this.mesh.geometry
  slide(glass,0,glass.userData.centerEnd)
  slide(this.dash,this.dash.userData.mountStart,this.dash.attributes.position.count)
 }
 // Near trees account for almost a million triangles in Yulin. They only
 // span a handful of pixels here. Reuse their existing distant-view atlas
 // with the exact same instance positions, crown sizes and species.
 trees(canopy){
  if(!canopy?.geo||!canopy.near?.length)return
  if(!this.grove){
   const n=canopy.closeMax,geom=new T.PlaneGeometry(1.18,1.18)
   geom.setAttribute('species',new T.InstancedBufferAttribute(new Uint8Array(n),1))
   const m=this.grove=new T.InstancedMesh(geom,canopy.geo.material,n)
   m.name='后视镜 · 路树';m.frustumCulled=false;m.receiveShadow=true
   this.transform=new T.Matrix4()
   this.ink=new T.Color()
  }
  const m=this.grove,species=m.geometry.attributes.species
  let count=0
  for(const [type,mesh] of canopy.near.entries()){
   if(!mesh.visible)continue
   const a=mesh.instanceMatrix.array
   for(let i=0;i<mesh.count&&count<m.instanceMatrix.count;i++){
    const j=i*16,w=Math.hypot(a[j],a[j+2]),h=a[j+5]
    this.transform.makeScale(w,h,w).setPosition(a[j+12],a[j+13]+h*.5,a[j+14])
    m.setMatrixAt(count,this.transform)
    mesh.getColorAt(i,this.ink);m.setColorAt(count,this.ink)
    species.array[count++]=type
   }
  }
  if(!count)return
  m.count=count
  species.needsUpdate=m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true
  return m
 }
 capture(driver){
  const {host,car,chase}=driver,{renderer,scene}=host
  this.fit(host.camera.aspect)
  const now=performance.now()
  if((this.time===driver.hour&&now<this.next)||Math.abs(chase.x)>1.56)return
  const moving=Math.abs(car.speed)>.06
  this.next=now+(this.low?moving?227:525:moving?142:360)
  if(!renderer||renderer.getContext().isContextLost())return
  this.time=driver.hour
  const camera=this.camera
  const back=car.lengthScale*2.29
  const x=car.x-car.u*back,y=car.y+1.211+this.lift-car.pitch*back,z=car.z-car.v*back
  camera.position.set(x,y,z)
  camera.lookAt(x-car.u,y-car.pitch-.039,z-car.v)
  const body=driver.model.root,visible=body.visible,shadow=renderer.shadowMap
  const auto=shadow.autoUpdate,needs=shadow.needsUpdate,bg=scene.background,old=renderer.getRenderTarget()
  const face=renderer.getActiveCubeFace(),mip=renderer.getActiveMipmapLevel()
  const details=host.arch?.forms?.object,limit=details?.count
  const trees=this.trees(host.canopy)
  const near=trees?host.canopy.near.filter(o=>o.visible):[]
  try{
   // Hide the whole player car to avoid reading the texture being drawn.
   body.visible=false
   // The architecture batch is built nearest first. Retain nearby doors,
   // omit tiny distant fittings. The building shells are always rendered.
   if(details)details.count=Math.min(limit,this.low?4000:7500)
   if(trees){
    for(const mesh of near)mesh.visible=false
    scene.add(trees)
   }
   shadow.autoUpdate=shadow.needsUpdate=false
   scene.background=env.uHorizon.value
   renderer.setRenderTarget(this.target)
   renderer.render(scene,camera)
   this.frames++
  }finally{
   renderer.setRenderTarget(old,face,mip)
   shadow.autoUpdate=auto;shadow.needsUpdate=needs
   body.visible=visible
   if(details)details.count=limit
   if(trees){
    trees.removeFromParent()
    for(const mesh of near)mesh.visible=true
   }
   scene.background=bg
  }
 }
 dispose(){
  if(this.grove){
   this.grove.dispose()
   this.grove.geometry.dispose()
  }
  this.mesh.material.map=null
  this.target.dispose()
 }
}
