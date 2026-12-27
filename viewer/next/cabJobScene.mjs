import * as T from 'three'
import {WalkGrid,worldMeshes} from './walknet.mjs'
import {Obstacles} from './solids.mjs'
import {Crowd} from './walkersRender.mjs'
import {outfit} from './walkersBody.mjs'

const {max,min,hypot,atan2}=Math
const {smoothstep,clamp,lerp}=T.MathUtils
function person(style){
 const id=[112,177,58,27][style]
 const points=[{x:0,z:0,s:0},{x:0,z:2,s:2}]
 for(const p of points)Object.assign(p,{dx:0,dz:1,l:null,r:null,y:0})
 return {id,style,dir:1,s:1,route:{points,length:2,width:0},side:0,scale:style===1?.94:1,
  width:.98,colors:outfit(id,style),seed:style,phase:0,stride:1.18,age:0,
  motion:0,alpha:1,pitch:0,look:0,greet:0}
}
function point(q,forward,right){
 return [q.x+q.dx*forward+q.dn*right,-q.n-q.dn*forward+q.dx*right]
}

// Locate a real sidewalk patch beside the door. Reject trunk, fence,
// façade, vehicle and stair-like height changes on the boarding path.
function landing(goal,grid,objects,y){
 const clear=(x,z,h)=>grid.clear(x,z,h,.264)&&!objects.overlaps(x,z,h+.26,h+1.84,.275)
 for(const u of [-.8,-1.52,.1,-2.18,.89,-3.05,1.73,-3.85,2.75,4.14])
  for(const v of [2.78,3.24,3.72,4.21,2.36,4.65]){
   const [x,z]=point(goal,u,v)
   const ground=grid.floor(x,z,y-.38,y+.5,true)
   if(!ground||ground.kind===3||ground.kind===5||!clear(x,z,ground.y))continue
   let h=ground.y,good=true
   for(let i=1;i<8;i++){
    const [a,b]=point(goal,lerp(u,-.8,i/8),lerp(v,1.41,i/8))
    const p=grid.floor(a,b,h-.37,h+.297,true)
    if(!p||!clear(a,b,p.y)){good=false;break}
    h=p.y
   }
   if(good)return {x,z,y:ground.y}
  }
 return null
}

function marking(goal,grid,y,material){
 const vertices=[]
 function v(u,r){
  const [x,z]=point(goal,u,r)
  const p=grid.floor(x,z,y-.66,y+.66,false)
  return [x,(p?.y??y)+.092,z]
 }
 const quad=(a,b,c,d)=>vertices.push(...a,...b,...c,...c,...d,...a)
 const rect=(a,b,c,d)=>quad(v(a,c),v(a,d),v(b,d),v(b,c))
 for(const s of [-1,1]){
  rect(s*3.4,s*3.22,-1.42,1.42)
  for(const side of [-1,1]){
   rect(s*3.4,s*2,side*1.45,side*1.29)
   for(const f of [.51,1.49])rect(s*f,s*(f-.57),side*1.42,side*1.35)
   quad(v(2.48,0),v(1.92,.77*side),v(1.68,.77*side),v(2.24,0))
   rect(0,s*.095,side*1.38,side*.94)
  }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
 const mesh=new T.Mesh(g,material)
 mesh.name='出租车 · 路边停靠区'
 return mesh
}

function label(text,drop){
 const canvas=document.createElement('canvas')
 canvas.width=384;canvas.height=139
 const ctx=canvas.getContext('2d')
 ctx.fillStyle=drop?'#11554b':'#ffca61'
 ctx.beginPath();ctx.roundRect(3,3,378,112,34);ctx.fill()
 ctx.lineWidth=6;ctx.strokeStyle='#fff5cd';ctx.stroke()
 ctx.beginPath();ctx.moveTo(167,114);ctx.lineTo(192,138);ctx.lineTo(217,114);ctx.fill()
 ctx.fillStyle=drop?'white':'#352b19'
 ctx.font='700 55px "Microsoft YaHei",sans-serif'
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,192,61,332)
 const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace
 const mat=new T.SpriteMaterial({map,transparent:true,depthWrite:false,toneMapped:false,fog:false})
 mat.userData.drivePreview=true
 const sprite=new T.Sprite(mat)
 sprite.name='出租车 · 停靠提示'
 return sprite
}

function roofSign(){
 const root=new T.Group()
 root.name='出租车 · 运营灯'
 root.matrixAutoUpdate=false
 root.visible=false
 const plate=new T.Group()
 root.add(plate)
 const support=new T.MeshBasicMaterial({color:0x193032})
 const base=new T.Mesh(new T.BoxGeometry(.316,.043,.98),support)
 base.position.y=.021
 const lamp=new T.Mesh(new T.BoxGeometry(.213,.184,.814),new T.MeshBasicMaterial())
 lamp.position.y=.134
 plate.add(base,lamp)
 const canvas=document.createElement('canvas')
 canvas.width=512;canvas.height=128
 const ink=canvas.getContext('2d')
 const map=new T.CanvasTexture(canvas)
 map.anisotropy=4;map.colorSpace=T.SRGBColorSpace
 const material=new T.MeshBasicMaterial({map,toneMapped:false})
 for(const s of [-1,1]){
  const side=new T.Mesh(new T.PlaneGeometry(.819,.184),material)
  side.position.set(.108*s,.134,0);side.rotation.y=s*Math.PI*.5
  plate.add(side)
 }
 let current
 return {
  root,
  update(driver,occupied){
   const shell=driver.model?.shell
   root.visible=!!shell
   if(!shell)return
   shell.updateWorldMatrix(true,false)
   root.matrix.copy(shell.matrixWorld)
   root.matrixWorldNeedsUpdate=true
   plate.position.set(-.176,driver.car.model===8?1.766:1.516,0)
   if(current===occupied)return
   current=occupied
   const color=occupied?'#6fefce':'#ffc850'
   lamp.material.color.set(color)
   ink.fillStyle=color;ink.fillRect(0,0,512,128)
   ink.textBaseline='middle'
   ink.fillStyle='#1b2426';ink.font='900 108px Arial';ink.fillText('TAXI',24,70)
   ink.fillRect(306,8,5,112)
   ink.font='800 80px "Microsoft YaHei",sans-serif'
   ink.fillText(occupied?'载客':'空车',329,68)
   map.needsUpdate=true
  },
  dispose(){
   root.traverse(m=>m.geometry?.dispose())
   support.dispose();lamp.material.dispose();material.dispose();map.dispose()
   root.removeFromParent()
  }
 }
}

export class CabScene{
 constructor(host){
  this.host=host
  this.group=new T.Group()
  this.group.name='出租车 · 沿街接送'
  host.scene.add(this.group)
  this.crowd=new Crowd(this.group,1,false)
  this.roof=roofSign()
  host.scene.add(this.roof.root)
  this.mat=new T.MeshBasicMaterial({side:T.DoubleSide,depthWrite:false,transparent:true,opacity:.93,
   polygonOffset:true,polygonOffsetFactor:-2.5,polygonOffsetUnits:-2,toneMapped:false,fog:false})
  this.mat.userData.drivePreview=true
 }
 hide(){
  this.crowd.hide()
  if(this.sign){
   this.sign.material.map.dispose();this.sign.material.dispose()
   this.sign.removeFromParent();this.sign=null
  }
  if(this.mesh){
   this.mesh.geometry.dispose();this.mesh.removeFromParent();this.mesh=null
  }
  this.grid=this.patch=null
  this.group.visible=false
 }
 set(order,phase){
  this.hide()
  this.drop=phase==='drop'
  this.rider=person(order.style);this.order=order
  this.goal=order[phase]
 }
 create(y){
  const {goal:g,host}=this
  const meshes=worldMeshes(host.tiles,host.streets,host.sport,g.x,-g.n,12)
  const grid=this.grid=new WalkGrid(meshes,g.x,y,-g.n,8,5,7)
  this.mesh=marking(g,grid,y,this.mat)
  const props=new Obstacles(host,g.x,-g.n,10)
  this.patch=landing(g,grid,props,y)
  this.sign=label(this.drop?'送达点':'接 '+this.order.name,this.drop)
  this.group.add(this.mesh,this.sign)
 }
 update(dt,car,slot,inside,time){
  const {host,goal:g,rider:p,group}=this
  const nearby=slot.gap<84&&!document.body.classList.contains('clean')
  group.visible=nearby
  if(!nearby)return
  if(!this.mesh)this.create(slot.y)
  const landing=this.patch
  const x=landing?.x??g.x+g.dn*1.81,z=landing?.z??-g.n+g.dx*1.81,y=landing?.y??slot.y
  this.mat.color.setHex(inside?0x57ffc3:0xffc95b)
  this.sign.position.set(x,y+2.59+min(1.6,slot.gap*.034),z)
  const size=clamp(host.camera.position.distanceTo(this.sign.position)*.138,1.58,7.8)
  this.sign.scale.set(size,size*139/384,1)
  const service=time!==undefined
  this.sign.visible=!service&&!inside
  if(!landing||this.drop&&!service){this.crowd.hide();return}
  const t=service?smoothstep(time,.04,1.37):0
  const f=this.drop?1-t:t
  const doorX=car.x-car.u*.82-car.v*(car.b+.43)
  const doorZ=car.z-car.v*.82+car.u*(car.b+.43)
  p.x=lerp(x,doorX,f);p.z=lerp(z,doorZ,f)
  p.y=this.grid.floor(p.x,p.z,y-.46,y+.48,false)?.y??lerp(y,car.y,f)
  for(const a of p.route.points)a.y=p.y
  p.age+=min(dt,.09)
  p.alpha=(1-smoothstep(f,.77,.99))*(1-smoothstep(slot.gap,67,83))
  p.motion=service?min(1,t*6,(1-t)*6):0
  p.phase=(p.phase+dt*p.motion*1.08)%1
  const turn=atan2(doorX-x,doorZ-z)+(this.drop?Math.PI:0)
  p.yaw=service?turn:atan2(car.x-x,car.z-z)
  p.greet=!service&&slot.gap>6&&slot.gap<43?max(0,2.92-p.age%5.7):0
  p.distance=hypot(p.x-host.camera.position.x,p.z-host.camera.position.z)
  this.crowd.render([p],host.camera)
  host.wake()
 }
 dispose(){
  this.hide()
  this.roof.dispose()
  const crowd=this.crowd
  for(const m of crowd.actors.children){m.geometry.dispose();m.dispose()}
  crowd.shadow.material.dispose()
  crowd.material.dispose();crowd.depth.dispose();crowd.texture.dispose()
  this.mat.dispose()
  this.group.removeFromParent()
 }
}
