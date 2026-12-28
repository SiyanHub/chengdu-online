const {sin,cos,abs,max,min,atan2,exp}=Math
const clamp=(x,a,b)=>min(b,max(a,x))
const angle=d=>atan2(sin(d),cos(d))
export class ChaseCamera{
 constructor(driver){
  this.driver=driver
  this.zoom=0
  this.drag=null
 }
 start(car){
  this.x=this.lag=0;this.y=0;this.drag=null
  this.level=car.y;this.grade=car.pitch
  this.arm=10;this.heading=car.t
 }
 bind(canvas){
  const {driver}=this
  window.addEventListener('resize',()=>{if(driver.active)driver.reframe()})
  canvas.addEventListener('pointerdown',e=>{
   if(!driver.active||this.drag||e.button===1)return
   this.drag={id:e.pointerId,px:e.clientX,py:e.clientY,x:this.x,y:this.y}
   canvas.setPointerCapture(e.pointerId)
   e.stopImmediatePropagation()
  },true)
  canvas.addEventListener('pointermove',e=>{
   const d=this.drag
   if(!driver.active||d?.id!==e.pointerId)return
   const gain=2.75/Math.max(350,innerHeight)
   if(driver.mode===3){
    this.x=clamp(d.x+(e.clientX-d.px)*gain,-1.86,1.86)
    this.y=clamp(d.y+(d.py-e.clientY)*gain*.67,-.55,.37)
   }else{
    this.x=angle(d.x-(e.clientX-d.px)*gain)
    this.y=clamp(d.y+(d.py-e.clientY)*gain*.52,-.17,.51)
   }
   this.lag=.77;driver.reframe()
   e.stopImmediatePropagation()
  },true)
  for(const key of ['pointercancel','pointerup','lostpointercapture'])canvas.addEventListener(key,e=>{
   if(this.drag?.id===e.pointerId)this.drag=null
  },true)
  canvas.addEventListener('wheel',e=>{
   if(!driver.active)return
   e.preventDefault();e.stopImmediatePropagation()
   this.zoom=clamp(this.zoom+e.deltaY*.004,-1.3,2.9)
   driver.reframe()
  },{capture:true,passive:false})
 }
 update(dt,snap=false){
  const {car,host,mode,world}=this.driver,{camera,aim,foot}=host
  const speed=abs(car.speed)
  const ease=k=>snap?1:1-exp(-k*dt)
  this.lag=max(0,this.lag-dt)
  if(!this.drag&&this.lag<=0&&speed>.76){
   this.x*=1-ease(4.4);this.y*=1-ease(4.4)
  }
  this.level+=(car.y-this.level)*ease(16.1)
  this.grade+=(car.pitch-this.grade)*ease(9)
  this.heading+=angle(car.t-this.heading)*ease(mode===1?15:7.5)
  const portrait=camera.aspect<.88,high=mode===2,seated=mode===3
  const t=this.heading+this.x
  const offset=portrait?.89:0
  const back=7.98+this.zoom+offset+speed*.035
  const pitch=clamp((high?.89:.272)+this.y-this.grade,.086,1.32)
  const x=-cos(t)*cos(pitch),z=-sin(t)*cos(pitch),y=sin(pitch)
  const base=this.level+car.height*.76
  const length=high?10.1+this.zoom:back
  let available=length
  // Sweep from the focal point, checking the camera near-plane radius.
  if(mode!==1&&!seated){
   for(let d=.56;d<=length+.24;d+=.267){
    if(!world.viewClear(car.x+d*x,base+d*y,car.z+d*z)){
     available=max(.3,d-.32);break
    }
   }
   this.arm=min(available,this.arm+(available-this.arm)*ease(6.1))
  }
  const hood=mode===1||this.arm<4.86
  let yaw=t+Math.PI*.5,up=0,lens=0
  this.driver.model.seat(this.driver,camera.position)
  if(seated){
   yaw=car.t+Math.PI*.5+this.x
   up=clamp(Math.atan(this.grade)*cos(this.x)+Math.atan(car.roll)*sin(this.x)-.17+this.y,-.71,.38)
   lens=(portrait?79:68.5)+this.zoom*3.1+min(3.8,speed*.14)
  }else if(hood){
   const distance=car.lengthScale*.943
   camera.position.set(car.x+car.u*distance+car.v*.223,this.level+1.354+this.grade*distance+(car.model===8?.16:0),car.z+car.v*distance-car.u*.223)
   yaw=car.t+Math.PI*.5+clamp(this.x,-.91,.91)
   up=clamp(this.grade-.093-this.y,-.288,.237)
   lens=(portrait?77:67)+speed*.192
  }else{
   const dist=this.arm
   camera.position.set(car.x+x*dist,base+y*dist,car.z+z*dist)
   const ahead=(high?1.34:1.27)+speed*.052
   up=atan2(-y*dist-.412+this.grade*ahead,dist*cos(pitch)+ahead)
   // Keep the bumper and the road visible when the boom retracts in a
   // narrow lane. An intentional wheel zoom does not trigger compensation.
   const compression=clamp((length-dist)/3,0,1)
   lens=(portrait?71:55.5)+(high?4:0)+speed*.183+compression*(portrait?13:24)
  }
  foot.yaw=yaw;foot.up=up
  foot.eye.set(car.x,car.y+1.64,car.z);foot.floor=car.y
  aim.set(sin(yaw)*cos(up),sin(up),-cos(yaw)*cos(up)).multiplyScalar(14).add(camera.position)
  camera.fov=lens;camera.userData.eye=true
  camera.updateProjectionMatrix()
  camera.lookAt(aim);camera.updateMatrixWorld()
  host.wake()
 }
}
