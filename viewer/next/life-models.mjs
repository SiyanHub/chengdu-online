// Close-up props for street play. These meshes are cosmetic and never
// participate in picking a spawn or in baking the source city geometry.
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

const {sin,cos,PI}=Math,tau=2*PI
const mesh=(g,m)=>new T.Mesh(g,m)
const matte=opts=>new T.MeshLambertMaterial(opts)
function texture(w,h,paint){
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 paint(canvas.getContext('2d'),w,h)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
 return map
}
const cylinder=(r,h,n=32)=>new T.CylinderGeometry(r,r,h,n)
const box=(w,h,d)=>new T.BoxGeometry(w,h,d)
const lathe=profile=>new T.LatheGeometry(profile.map(([x,y])=>new T.Vector2(x,y)),48)
const ring=(r,t)=>new T.TorusGeometry(r,t,6,48).rotateX(PI*.5)
class Pieces{
 parts=[]
 add(g,color,x=0,y=0,z=0){
  const c=new T.Color(color),a=new Float32Array(g.attributes.position.count*3)
  for(let i=0;i<a.length;i+=3){a[i]=c.r;a[i+1]=c.g;a[i+2]=c.b}
  g.setAttribute('color',new T.BufferAttribute(a,3))
  this.parts.push(g.translate(x,y,z))
 }
 build(emit=0x191512){
  const g=mergeGeometries(this.parts)
  for(const part of this.parts)part.dispose()
  return mesh(g,matte({vertexColors:true,emissive:emit,side:T.DoubleSide}))
 }
}

export function basketball(){
 const group=new T.Group()
 group.name='街头投篮 · 篮球'
 const map=texture(1024,512,(c,w,h)=>{
  c.fillStyle='#ce531d';c.fillRect(0,0,w,h)
  for(let y=0;y<h;y+=5)for(let x=0;x<w;x+=5){
   const u=x+(y%2)*2.5
   c.fillStyle='#a131127a';c.beginPath();c.arc(u,y,1.93,0,tau);c.fill()
   c.fillStyle='#fc94483d';c.beginPath();c.arc(u-.16,y+.67,1.35,0,tau);c.fill()
  }
  for(let x=0;x<w;x+=w/2){
   c.fillStyle='#512612';c.textAlign='center'
   c.font='900 italic 29px Manrope, sans-serif'
   c.fillText('CHENGDU',x+.252*w,h*.37)
   c.font='600 14px sans-serif';c.fillText('街 头 篮 球',x+.252*w,h*.412)
  }
 })
 group.add(mesh(new T.SphereGeometry(.119,56,36),matte({map,emissive:0x431805})))
 const seams=new Pieces()
 for(let j=0;j<4;j++){
  const points=[]
  for(let i=0;i<72;i++){
   const t=i*tau/72
   const y=(j===2?1:-1)*(.70-.458*Math.cos(2*t))
   const v=j===0?[sin(t),cos(t),0]:j===1?[sin(t),0,cos(t)]:[sin(t),y,cos(t)]
   points.push(new T.Vector3(...v).setLength(.1187))
  }
  seams.add(new T.TubeGeometry(new T.CatmullRomCurve3(points,true),90,.00166,6,true),0x2e1910)
 }
 group.add(seams.build(0x100a06))
 return group
}

function porcelain(){
 return texture(1024,256,(c,w,h)=>{
  c.fillStyle='#fff9e9';c.fillRect(0,0,w,h)
  // Blue underglaze. The repeated sprays wrap around the flared bowl.
  for(let i=0;i<8;i++){
   c.save()
   c.translate(i*w/8+13,206);c.rotate(.15*sin(i))
   c.lineWidth=2;c.strokeStyle='#315589';c.fillStyle='#265690'
   c.beginPath();c.moveTo(0,0);c.bezierCurveTo(30,-23,71,-76,65,-160);c.stroke()
   for(let k=0;k<5;k++){
    c.save()
    c.translate(59-k*6,-121+19*k)
    c.scale(k%2?-1:1,1)
    c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(37,-7,46,-42);c.quadraticCurveTo(15,-29,0,0);c.fill()
    c.restore()
   }
   for(let j=0;j<5;j++){
    const t=tau*j/5
    c.fillStyle='#537ba4';c.beginPath();c.arc(66+12*cos(t),-152+12*sin(t),9,0,tau);c.fill()
   }
   c.fillStyle='#e4ab48';c.beginPath();c.arc(66,-152,5,0,tau);c.fill();c.restore()
  }
  for(const y of [9,18,226,238]){c.fillStyle='#254a77';c.fillRect(0,y,w,y===18?7:3)}
 })
}
// Only consider bowls actually rendered on this table.
export function nearestCup(group,x,y,z,seat){
 if(!group?.visible)return
 let best=Infinity,choice
 const m=group.instanceMatrix.array
 for(let j=0;j<group.count*16;j+=16){
  const a=m[j+12],h=m[j+13],b=m[j+14]
  if(Math.abs(h-y)>.04||Math.hypot(a-x,b-z)>.32)continue
  const d=Math.hypot(a-seat.x,b-seat.z)
  if(d<best){best=d;choice={group,at:new T.Vector3(a,h,b),scale:m[j+5]}}
 }
 return choice
}
// Landmark authors supply absolute east/north/elevation triples for each
// seat and saucer. One lightweight bowl belongs to the landmark mesh, so it
// follows scene visibility and is disposed with that landmark.
export function tableBowl(parent,at,scale){
 const parts=new Pieces()
 parts.add(lathe([[0,.001],[.036,.001],[.039,.005],[.077,.019],[.078,.023],[.034,.023],
                  [.041,.046],[.062,.092],[.061,.096],[.053,.097],[.024,.107],[.014,.109],[.014,.121],[.022,.126],[0,.127]]),0xfff9e9)
 for(const [r,h] of [[.076,.022],[.042,.045],[.059,.086],[.053,.099],[.018,.122]]){
  parts.add(ring(r,.0019),0x244e7a,0,h)
 }
 for(let i=0;i<10;i++){
  const a=tau*i/10
  parts.add(new T.SphereGeometry(.006,6,4).scale(1,1.51,1),0x325a85,.0497*cos(a),.066,.0497*sin(a))
 }
 const cup=parts.build(0x3a3026)
 cup.name='席上盖碗'
 cup.position.copy(at).sub(parent.position)
 cup.scale.setScalar(scale)
 parent.add(cup)
 return cup
}
export class Gaiwan{
 constructor(scene){
  const root=this.root=new T.Group()
  root.name='盖碗茶 · 体验茶具'
  const white=0xfff8e4,blue=0x215186,gold=0xd09b47
  const foot=new Pieces()
  foot.add(lathe([[0,0],[.037,0],[.039,.005],[.061,.009],[.077,.019],[.079,.022],[.075,.023],[.059,.015],[.029,.01],[.026,.019],[.032,.022]]),white)
  foot.add(ring(.076,.0016),blue,0,.022);foot.add(ring(.066,.001),gold,0,.017)
  foot.add(lathe([[.062,.092],[.063,.095],[.060,.096],[.057,.092],[.047,.065],[.033,.04],[0,.026]]),white)
  foot.add(ring(.0618,.001),gold,0,.095)
  const wall=lathe([[.032,.022],[.037,.033],[.046,.049],[.055,.069],[.062,.092]])
  root.add(foot.build(),mesh(wall,matte({map:porcelain(),emissive:0x241d15})))
  const lid=new Pieces()
  lid.add(lathe([[.052,0],[.055,.003],[.048,.008],[.041,.013],[.02,.018],[.013,.018],[.012,.025],[.021,.033],[.019,.036],[.011,.032],[0,.031]]),white)
  for(const [r,h] of [[.054,.003],[.044,.011],[.018,.018],[.015,.028],[.02,.034]])lid.add(ring(r,.0015),blue,0,h)
  this.lid=lid.build();root.add(this.lid)
  const liquid=this.liquid=new T.Group()
  liquid.add(mesh(cylinder(1,.003,48),matte({color:0x946928,emissive:0x4c2d08})))
  for(let i=0;i<7;i++){
   const t=i*2.39
   const leaf=mesh(new T.SphereGeometry(1,8,5).scale(.042,.00143,.128).rotateY(t),matte({color:i%2?0x5e6825:0x7a7b25}))
   leaf.position.set(.65*sin(t),.002,.65*cos(t));liquid.add(leaf)
  }
  root.add(liquid)
  const steam=texture(64,64,(c,w,h)=>{
   const g=c.createRadialGradient(32,32,0,32,32,32)
   g.addColorStop(0,'#ffffffce');g.addColorStop(.44,'#ffffff66');g.addColorStop(1,'#ffffff00')
   c.fillStyle=g;c.fillRect(0,0,w,h)
  })
  this.wisps=Array.from({length:12},()=>{
   const puff=new T.Sprite(new T.SpriteMaterial({map:steam,transparent:true,depthWrite:false}))
   root.add(puff);return puff
  })
  root.visible=false;scene.add(root)
 }
 // Borrow just one instance. If the fixture batch was rebuilt while
 // turning the camera, reacquire it by position and discard the old index.
 take({group,at,display}){
  if(display){
   if(this.loan?.display===display)return
   this.putBack()
   display.visible=false
   this.loan={display}
   return
  }
  const m=group.instanceMatrix
  if(this.loan?.version===m.version&&this.loan.group===group)return
  this.putBack()
  if(!group.visible)return
  const a=m.array
  for(let i=0;i<group.count;i++){
   const j=i*16
   if(a[j+12]!==at.x||a[j+13]!==at.y||a[j+14]!==at.z)continue
   const saved=a.slice(j,j+16)
   const last=--group.count
   if(i!==last){
    a.copyWithin(j,last*16,last*16+16)
    m.needsUpdate=true
   }
   this.loan={group,j,last,saved,version:m.version}
   return
  }
 }
 putBack(){
  this.root.visible=false
  if(!this.loan)return
  const {group,j,last,saved,version,display}=this.loan
  this.loan=null
  if(display){display.visible=true;return}
  const m=group.instanceMatrix
  if(!group.visible||m.version!==version||group.count!==last)return
  group.count++
  if(j!==last*16){m.array.set(saved,j);m.needsUpdate=true}
 }
 update(camera,t,serving){
  const {root,lid,liquid}=this
  const ease=(a,b)=>T.MathUtils.smootherstep(t,a,b)
  const open=ease(.66,1.46)-ease(3.89,4.39)
  const sip=ease(1.56,2.34)-ease(3.14,3.9)
  const rise=ease(0,.86)-ease(4.37,5.12)
  if(t<0||t>=5.12){this.putBack();return}
  this.take(serving)
  root.visible=true
  const lens=Math.tan(camera.fov*PI/360)/.68
  const fit=lens*Math.min(1,camera.aspect*1.8)
  const depth=.45-.155*sip
  root.scale.setScalar(T.MathUtils.lerp(serving.scale,fit,rise))
  const side=.078*fit*Math.min(1,camera.aspect*1.25)
  root.position.set(side*(1-sip),-depth*lens*(.135+.045*sip)-.044*fit,-depth)
  root.position.applyQuaternion(camera.quaternion).add(camera.position)
  root.position.lerp(serving.at,1-rise)
  root.position.y+=.05*Math.sin(rise*PI)
  root.quaternion.copy(camera.quaternion)
  const pitch=Math.asin(camera.getWorldDirection(new T.Vector3()).y)
  root.rotateX(T.MathUtils.lerp(-pitch,.234+.255*sip,rise))
  root.rotateY(.17*rise*sin(t*1.4))
  lid.position.set(-.074*open,.09+.045*open,-.037*open)
  lid.rotation.z=.72*open
  const drink=ease(2.3,3.22)
  liquid.position.y=.082-.022*drink
  liquid.scale.x=liquid.scale.z=.054-.0098*drink
  liquid.rotation.x=-.19*sip
  this.wisps.forEach((m,i)=>{
   const k=(t*.575+i*.621)%1
   m.position.set(.024*sin(i*3+k*5),.098+.174*k,.022*cos(i+k*3))
   m.scale.set(.026+.043*k,.045+.06*k,1)
   m.material.opacity=.263*Math.sin(k*PI)*open
  })
 }
}
let switchModel,buttonShape,glowMap
export class SwitchBox{
 constructor(scene){
  const root=this.root=new T.Group()
  root.name='路灯 · 体验开关'
  if(!switchModel){
   const body=new Pieces()
   body.add(box(.163,.245,.162),0x30413f)
   body.add(box(.181,.021,.184),0x273431,0,.123)
   for(const y of [-.092,.095])body.add(box(.171,.015,.168),0x99a2a0,0,y)
   for(const k of [-1,1]){
    body.add(cylinder(.056,.024).rotateX(PI/2),0x16221d,0,.004,k*.083)
    body.add(cylinder(.049,.026).rotateX(PI/2),0x9faaa6,0,.004,k*.085)
    for(const i of [-1,1])body.add(box(.013,.006,.008),0x65736e,.054*i,-.079,k*.084)
   }
   switchModel=body.build()
   buttonShape=cylinder(.042,.212).rotateX(PI/2)
   glowMap=texture(128,128,(c,w,h)=>{
    const g=c.createRadialGradient(64,64,0,64,64,64)
    g.addColorStop(0,'#fffde5fa');g.addColorStop(.15,'#ffdda999');g.addColorStop(.49,'#ffc87833');g.addColorStop(1,'#ffce9300')
    c.fillStyle=g;c.fillRect(0,0,w,h)
   })
  }
  this.button=mesh(buttonShape,matte())
  const glow=this.glow=new T.Sprite(new T.SpriteMaterial({map:glowMap,blending:T.AdditiveBlending,depthWrite:false}))
  root.add(switchModel.clone(),this.button,glow)
  scene.add(root)
 }
 show(o,on){
  this.key=o.key;this.root.visible=true
  this.root.position.set(o.x,o.y+1.22,o.z);this.root.rotation.y=-o.a
  const s=o.head.clone().sub(this.root.position).applyAxisAngle(new T.Vector3(0,1,0),o.a)
  this.glow.position.copy(s);this.glow.position.y-=.094
  this.glow.visible=on
  this.button.material.color.setHex(on?0xffb961:0x37544e)
  this.button.material.emissive.setHex(on?0xff8f25:0x102e2a)
  this.press(0)
 }
 press(t){
  const k=Math.sin(t*PI)
  this.button.scale.z=1-.062*k
  this.glow.scale.setScalar(2.48+.76*k)
 }
}

let benchModel,shelterModel
function seatModel(shelter){
 const detail=new Pieces()
 const w=shelter?4.675:1.968,z=shelter?.226:0,h=shelter?.573:.617
 for(let j=0;j<6;j++){
  const v=(j-2.5)*(shelter?.085:.094)+z
  detail.add(box(w,.022,shelter?.08:.088),[0xad7851,0xa37551,0x9b6943][j%3],0,h+.01,v)
  for(const d of [-1,1])detail.add(cylinder(.009,.003,8),0x776659,d*(shelter?1.85:.749),h+.022,v)
 }
 if(!shelter){
  for(let i=0;i<4;i++)detail.add(box(1.96,.104,.022),i%2?0xb98559:0xa16b44,0,.584+i*.116,.226)
  for(const d of [-1,1])detail.add(box(.053,.466,.102),0x424649,d*.749,.75,.29)
 }else{
  for(const z of [-.95,.94])detail.add(box(6.63,.041,.117),0xc4c7bb,0,2.876,z)
  for(const x of [-1.85,1.85]){
   for(const a of [-1,1])detail.add(box(.042,1.44,.142),0x404d4d,x+a*.951,1.636,.721)
   detail.add(box(1.946,.053,.131),0x404d4d,x,.919,.727)
   // Decorative skyline on the blank panel, no invented transit service.
   for(let i=0;i<17;i++){
    const hh=.215+.187*sin(i*.53)+.22*sin(i*2.4)**2
    detail.add(box(.093,hh,.018),i%2?0x587d82:0x6a8988,x+(i-8)*.1,.987+hh*.5,.654)
   }
   detail.add(cylinder(.127,.021,28).rotateX(PI/2),0xd88559,x+.55,1.786,.643)
   for(const a of [-1,1])detail.add(box(.373,.034,.023),0x487273,x-.449,1.784+.065*a,.64)
  }
 }
 return detail.build()
}
export class SeatDetail{
 constructor(scene){
  this.root=new T.Group()
  this.root.name='座椅 · 木纹与构件'
  this.wood=(benchModel??=seatModel(false)).clone()
  this.shelter=(shelterModel??=seatModel(true)).clone()
  this.root.add(this.wood,this.shelter)
  scene.add(this.root)
 }
 show(o){
  this.root.visible=true
  this.root.position.set(o.x,o.y,o.z);this.root.rotation.y=-o.a
  this.wood.visible=o.k===14;this.shelter.visible=!this.wood.visible
 }
}
