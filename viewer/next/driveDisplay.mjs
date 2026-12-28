// Two surfaces of the same instrument atlas. The map uses only the
// loaded street mesh, never a request to an external map service.
import * as T from 'three'
import {prepare,pickChunk} from './walknet.mjs'
const {sin,cos,PI,hypot,min,max,round,abs}=Math
const compass=['北','东北','东','东南','南','西南','西','西北']

function mapPatch(streets,car){
 const bins=new Map(),r=380
 for(const group of streets.loaded.values()){
  if(!group.visible)continue
  const m=group.children[0],g=m.geometry,{x:dx,z:dz}=m.position
  if(!g.attributes.lane||!g.index)continue
  const p=g.attributes.position.array,l=g.attributes.lane.array,uv=g.attributes.uv.array
  const indices=g.index.array,box=prepare(g),span=3*pickChunk,x=car.x-dx,z=car.z-dz
  for(let j=0,q=0;j<box.length;j+=6,q+=span){
   if(box[j]>x+r||box[j+2]>z+r||box[j+3]<x-r||box[j+5]<z-r)continue
   const end=min(q+span,indices.length)
   for(let k=q;k<end;k+=3){
    const a=indices[k],b=indices[k+2],d=b-a,rank=l[4*a]
    if(rank<2||rank>9||indices[k+1]!==a+1||d!==2&&d!==3&&d!==7)continue
    if(uv[a*2+1]+uv[b*2-1]!==0||uv[2*b]<=uv[2*a])continue
    const ax=(p[3*a]+p[3*(b-1)])*.5,az=(p[3*a+2]+p[3*b-1])*.5
    if(abs(ax-x)>r||abs(az-z)>r)continue
    const bx=(p[3*b]+p[3*(b+d-1)])*.5,bz=(p[3*b+2]+p[3*(b+d)-1])*.5
    const key=rank>=6?2:rank>=4?1:0
    if(!bins.has(key))bins.set(key,new Path2D())
    const path=bins.get(key)
    path.moveTo(dx+ax,dz+az)
    path.lineTo(dx+bx,dz+bz)
   }
  }
 }
 return {x:car.x,z:car.z,token:streets.token,bins}
}

function surface(vertices,uv,x,y,z,h,w,tilt,left){
 const point=(v,u)=>[x+v*tilt,y+v,z+u]
 const a=point(-h*.5,-w*.5),b=point(-h*.5,w*.5),c=point(h*.5,w*.5),d=point(h*.5,-w*.5)
 vertices.push(...a,...b,...c,...a,...c,...d)
 const l=left+.002,r=left+.498
 uv.push(l,.004,r,.004,r,.996,l,.004,r,.996,l,.996)
}

function text(g,msg,x,y,size,ink,align='center',maxWidth=460){
 g.fillStyle=ink;g.textAlign=align;g.textBaseline='middle'
 g.font='650 '+size+'px "Segoe UI","Microsoft YaHei",sans-serif'
 g.fillText(msg,x,y,maxWidth)
}

function cluster(g,speed,gear,light){
 const back=g.createLinearGradient(0,0,0,256)
 back.addColorStop(0,'#122633');back.addColorStop(1,'#050e16')
 g.fillStyle=back;g.fillRect(0,0,512,256)
 g.lineCap='round'
 for(const side of [-1,1]){
  const cx=256+side*110
  for(let i=0;i<28;i++){
   const angle=side>0?-1.17+i*.086:PI+1.17-i*.086
   const dx=cos(angle),dy=sin(angle)
   const r=i%3===0?72:80
   g.beginPath();g.moveTo(cx+r*dx,129+r*dy);g.lineTo(cx+90*dx,129+90*dy)
   g.lineWidth=i%3===0?5:3
   g.strokeStyle=i>=27-27*speed/120?'#62e3c8':i<3?'#d88255':'#446272'
   g.stroke()
  }
 }
 text(g,speed,256,111,136,'#f6faf9')
 text(g,'km/h',256,207,32,'#94b1ba')
 text(g,gear,133,130,53,gear==='R'?'#ff9967':'#62e3c8')
 g.strokeStyle=light?'#74e9ba':'#42616e'
 g.lineWidth=5
 g.beginPath();g.moveTo(383,112);g.bezierCurveTo(410,112,410,143,383,143);g.closePath();g.stroke()
 for(let j=0;j<3;j++){
  g.beginPath();g.moveTo(375,115+12*j);g.lineTo(359,120+12*j);g.stroke()
 }
}

function panel(g,driver,patch){
 const car=driver.car,{x,z,u,v}=car
 const heading=compass[(round(4*car.t/PI)+10)%8]
 g.fillStyle='#11202b';g.fillRect(512,0,512,256)
 g.save()
 g.beginPath();g.rect(512,0,283,256);g.clip()
 g.fillStyle='#203a42';g.fillRect(512,0,283,256)
 g.translate(653,147)
 const scale=.87
 g.save();g.transform(-v*scale,-u*scale,u*scale,-v*scale,0,0);g.translate(-x,-z)
 g.lineCap='round';g.lineJoin='round'
 for(let i=0;i<3;i++){
  const path=patch.bins.get(i)
  if(!path)continue
  g.lineWidth=[2.8,5,9][i]
  g.strokeStyle=['#38535b','#51707b','#89a3aa'][i]
  g.stroke(path)
 }
 const route=driver.host.streets.navigation?.route
 if(route?.length){
  const current=driver.host.streets.navigation.progress??0
  const track=new Path2D()
  let lo=0,hi=route.length
  while(lo<hi){
   const mid=(lo+hi)>>>1
   if(route[mid].s<current-44)lo=mid+1
   else hi=mid
  }
  // Keep the endpoints of long street segments crossing this window.
  const start=Math.max(0,lo-1)
  for(let i=start;i<route.length;i++){
   const point=route[i]
   if(i===start)track.moveTo(point.x,-point.n)
   else track.lineTo(point.x,-point.n)
   if(point.s>current+420)break
  }
  g.lineWidth=7;g.strokeStyle='#53e5c3';g.stroke(track)
 }
 g.restore()
 g.fillStyle='#ff9c64';g.strokeStyle='#ffefd9';g.lineWidth=3
 g.beginPath();g.moveTo(0,-21);g.lineTo(15,14);g.lineTo(0,9);g.lineTo(-15,14);g.closePath()
 g.fill();g.stroke()
 g.restore()
 text(g,driver.road||'成都',909,60,39,'#edf8f7','center',199)
 text(g,'朝向  '+heading,909,117,27,'#86d7c4')
 g.fillStyle='#364b53';g.fillRect(825,153,166,2)
 const dist=driver.trip<1000?round(driver.trip)+' m':(driver.trip/1000).toFixed(2)+' km'
 text(g,dist,907,201,40,'#f7f5ec','center',194)
}

export class Instruments{
 constructor(lift){
  const canvas=document.createElement('canvas')
  canvas.width=1024;canvas.height=256
  this.g=canvas.getContext('2d',{alpha:false})
  this.texture=new T.CanvasTexture(canvas)
  this.texture.colorSpace=T.SRGBColorSpace
  this.texture.generateMipmaps=false
  this.texture.minFilter=T.LinearFilter
  const xyz=[],uv=[]
  surface(xyz,uv,.629,.937+lift,-.362,.134,.374,.23,0)
  surface(xyz,uv,.524,.851+lift,.127,.199,.392,.19,.5)
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
  geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  const material=new T.MeshBasicMaterial({map:this.texture,toneMapped:false,side:T.DoubleSide})
  material.userData.drivePreview=true
  this.mesh=new T.Mesh(geometry,material)
  this.mesh.name='驾驶座 · 仪表与街区图'
 }
 update(driver){
  const {car,host}=driver,{streets}=host
  const kmh=round(abs(car.speed)*3.6),gear=driver.hand&&!kmh?'P':car.speed<-.04?'R':'D'
  const now=performance.now()
  if(!this.patch||this.patch.token!==streets.token||hypot(this.patch.x-car.x,this.patch.z-car.z)>93)
   this.patch=mapPatch(streets,car)
  const previous=this.state,route=streets.navigation?.route
  if(previous&&previous.gear===gear&&previous.on===driver.on&&previous.road===driver.road&&
    previous.route===route&&previous.patch===this.patch&&
    (now-previous.at<82||previous.kmh===kmh&&previous.metres===round(driver.trip)&&abs(previous.t-car.t)<.013))return
  this.state={kmh,gear,on:driver.on,road:driver.road,route,at:now,metres:round(driver.trip),t:car.t,patch:this.patch}
  cluster(this.g,kmh,gear,driver.on)
  panel(this.g,driver,this.patch)
  this.texture.needsUpdate=true
 }
}
