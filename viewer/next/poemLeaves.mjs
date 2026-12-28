import {BufferGeometry,Float32BufferAttribute,InstancedMesh,MeshBasicMaterial,DoubleSide,Object3D,Color,Vector3} from 'three'
import {at,ahead,nearest} from './poemTrail.mjs'
const {cos,sin,abs,atan2,hypot,floor,PI}=Math

// Trail markers sit above the authored floor heights, never on the far side
// of the depth buffer. Both lobes and the stem are drawn in a single batch.
function fan(){
 const vertices=[],colors=[]
 function tri(a,b,c,tint){
  const color=new Color(tint)
  for(const point of [a,b,c]){
   vertices.push(...point);colors.push(...color.toArray())
  }
 }
 const root=[0,0,.055]
 for(let j=-8;j<8;j++){
  const end=j=>{
   const a=j*.142,r=.144+(Math.cos(j*5)+1)*.005-(j===0?.037:0)
   return [sin(a)*r,.009+abs(j)*.002,.055-cos(a)*r]
  }
  const p=end(j),q=end(j+1)
  const scale=p=>[p[0]*.78,p[1]*.78,.055+(p[2]-.055)*.78]
  tri(root,p,q,j%2?0xfab139:0xffc854)
  tri(scale(p),p,q,0xffe89c)
  tri(scale(p),q,scale(q),0xffe89c)
 }
 tri([-.009,0,.052],[.01,0,.052],[.009,.008,.13],0xb27729)
 const geo=new BufferGeometry()
 geo.setAttribute('position',new Float32BufferAttribute(vertices,3))
 geo.setAttribute('color',new Float32BufferAttribute(colors,3))
 return geo
}
export class LeafTrail{
 constructor(host){
  this.host=host
  this.pin=document.createElement('div')
  this.pin.id='poemPin'
  this.pin.innerHTML='<span></span><i></i>'
  this.pin.hidden=true
  this.pin.setAttribute('aria-hidden','true')
  document.body.append(this.pin)
  this.mesh=new InstancedMesh(fan(),new MeshBasicMaterial({vertexColors:true,side:DoubleSide,transparent:true,opacity:.94,toneMapped:false,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}),30)
  this.mesh.name='金叶小径'
  this.mesh.frustumCulled=false
  this.mesh.count=0
  this.item=new Object3D()
  this.v=new Vector3()
  host.scene.add(this.mesh)
 }
 hide(){
  this.pin.hidden=true;this.mesh.visible=false
 }
 remove(){
  this.pin.remove()
  this.mesh.removeFromParent()
  this.mesh.dispose();this.mesh.material.dispose();this.mesh.geometry.dispose()
 }
 follow(trail,goal,eye,api,close){
  const {foot,camera}=this.host
  const r=nearest(trail,eye,goal.distance,api?.cd_poem_path)
  if(!r){this.hide();return}
  const dir=r.sign,offset=dir>0?0:PI
  const start=dir*floor(dir*r.s/.98)
  const distance=Math.ceil(r.total)
  const mesh=this.mesh,obj=this.item
  let count=0
  if(!close&&r.dist<13){
   for(let j=-2;j<28;j++){
    const k=start+j*dir,s=k*.98
    if(s<0||s>trail.length||(goal.distance-s)*dir<.05)continue
    const a=at(trail,s),b=at(trail,s-.15),c=at(trail,s+.15)
    const angle=atan2(c[0]-b[0],c[1]-b[1])
    const drift=sin(k*4.4)*.064
    obj.position.set(a[0]+cos(angle)*drift,a[2]+.115,-a[1]+sin(angle)*drift)
    obj.rotation.set(.085,-angle+offset+.11*cos(k*1.67),.03,'YXZ')
    obj.scale.setScalar((1+.06*cos(k*2.87))*Math.max(.24,Math.min(1,(27-j)*.22)))
    obj.updateMatrix()
    mesh.setMatrixAt(count++,obj.matrix)
   }
  }
  mesh.count=count;mesh.visible=count>0;mesh.instanceMatrix.needsUpdate=!!count
  const [x,n,y]=ahead(trail,r,4.2)
  const diff=atan2(x-eye[0],n-eye[1])-foot.yaw
  const az=atan2(sin(diff),cos(diff))
  const hint=abs(az)>2.55?'转身':abs(az)<.52?'向前':az>0?'右转':'左转'
  const [e,v,h]=goal.stand
  const final=r.rest<13&&r.dist<2.6
  const loc=final?[e,v,h]:[x,n,y]
  const p=this.v.set(loc[0],loc[2]+(final?1.45:.63),-loc[1]).project(camera)
  this.pin.hidden=close||p.z<0||p.z>1||abs(p.x)>.72||abs(p.y)>.60||distance>58||(!final&&abs(az)<.4&&r.dist<2.6)
  if(!this.pin.hidden){
   const name=final?goal.name:'金叶小径'
   if(this.pin.firstChild.textContent!==name)this.pin.firstChild.textContent=name
   this.pin.style.left=(p.x+1)*50+'%'
   this.pin.style.top=(1-p.y)*50+'%'
  }
  return {distance,hint,far:r.dist>14}
 }
}
