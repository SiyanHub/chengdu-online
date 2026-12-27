// Original close-range version of the two passenger cars in car.mjs.
// Local axes are longitudinal +X, vertical +Y, passenger side +Z.
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {env,envGLSL} from './atmosphere.js'
import {driveLights} from './driveLights.mjs'

const paint=1,glass=2,metal=3,tail=4,brake=5,head=6,reverse=7,led=8
const white=0xfaf9f6,black=0x151a1e,trim=0x303338,silver=0xb4bdc0,ruby=0xa81310
const pi=Math.PI,cos=Math.cos,sin=Math.sin

// Merge bodywork, seams, trim and lamp lenses into a single draw.
class Parts{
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
 geometry(){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(this.pos,3))
  g.setAttribute('color',new T.Float32BufferAttribute(this.colors,3))
  g.setAttribute('finish',new T.Float32BufferAttribute(this.styles,1))
  g.computeVertexNormals()
  return g
 }
}
function belt(y,back,front,width,rx,rz){
 const points=[]
 for(let i=0;i<4;i++){
  const x=i===1||i===2?back+rx:front-rx,z=i>1?-width+rz:width-rz
  for(let j=0;j<=5;j++){
   const t=(i+j*.2)*pi*.5
   points.push([x+rx*cos(t),y,z+rz*sin(t)])
  }
 }
 return points
}
function coachwork(suv,parked=false){
 const m=new Parts(),top=suv?1.747:1.497
 const ring=(y,lo,hi,w,rx=.224,rz=.219)=>belt(y,lo,hi,w,rx,rz)
 let last=ring(.149,-2.105,2.114,.843)
 m.cap(last,black)
 function band(next,ink,style){
  m.join(last,next,ink,style);last=next
 }
 band(ring(.225,-2.209,2.235,.883),black)
 band(ring(.292,-2.224,2.247,.896),trim)
 band(ring(.351,-2.219,2.244,.905),white,paint)
 band(ring(.539,-2.207,2.236,.913),white,paint)
 band(ring(.68,-2.18,2.221,.923),white,paint)
 band(ring(.707,-2.176,2.209,.925),white,paint)
 band(ring(.805,-2.147,2.147,.917),white,paint)
 band(ring(.834,-2.12,2.023,.895),white,paint)
 band(ring(.904,suv?-2.053:-1.861,1.401,.865),white,paint)
 band(ring(.916,suv?-2.039:-1.818,1.358,.864),silver,metal)
 band(ring(.954,suv?-2.012:-1.768,1.303,.857),black)
 band(ring(top-.083,suv?-1.803:-1.158,.389,.733,.183,.121),0x1c303e,glass)
 band(ring(top-.044,suv?-1.771:-1.122,.326,.713,.163,.141),black)
 band(ring(top,suv?-1.625:-1.002,.201,.665,.169,.14),white,paint)
 band(ring(top+.012,suv?-1.417:-.935,.118,.596,.12,.11),white,paint)
 m.cap(last,white,paint)
 m.box(suv?-.683:-.43,top+.016,0,suv?1.329:.885,.009,1.045,0x182a35,glass)
 // Rear spoiler, CHMSL, light bar, bumper and recessed plate.
 const h=suv?top-.03:.843,rear=suv?-1.833:-2.109
 m.box(rear,h,0,.167,.041,1.422,white,paint)
 m.box(rear-.085,h-.014,0,.012,.027,.586,ruby,brake)
 if(suv){
  m.box(-2.012,.989,.055,.028,.025,.859,black)
  m.box(-2.024,.964,.074,.058,.065,.069,black)
 }
 m.box(-2.195,.656,0,.034,.093,1.573,0x381415)
 m.box(-2.216,.681,0,.012,.017,1.549,ruby,tail)
 m.box(-2.226,.452,0,.033,.21,.541,black)
 m.box(-2.246,.558,0,.022,.017,.502,silver,metal)
 m.box(-2.228,.323,0,.037,.029,1.481,silver,metal)
 m.box(-2.219,.22,0,.051,.095,1.33,0x101418)
 for(let i=-2;i<=2;i++)m.box(-2.238,.21,i*.219,.073,.098,.021,trim)
 m.box(-2.231,.615,0,.013,.057,.134,silver,metal)
 m.box(-2.24,.624,0,.013,.023,.076,black)
 m.box(2.252,.445,0,.038,.265,1.125,black)
 for(let i=-2;i<=2;i++)m.box(2.276,.444+i*.042,0,.014,.012,1.113,trim,metal)
 m.box(2.279,.451,0,.024,.178,.493,black)
 if(parked){
  m.box(-2.248,.449,0,.014,.141,.44,white,9)
  m.box(2.294,.449,0,.014,.141,.44,white,9)
 }
 m.box(2.224,.694,0,.019,.027,1.44,0xedf5fc,led)
 m.box(2.236,.717,0,.031,.061,.147,silver,metal)
 for(const side of [-1,1]){
  const pane=(x,y,x1,y1,z,z1,w,c,style)=>{
   m.quad([x-w*.5,y,z*side],[x+w*.5,y,z*side],[x1+w*.5,y1,z1*side],[x1-w*.5,y1,z1*side],c,style)
  }
  // B/C pillars, window rubbers, sills and individual door shuts.
  const back=suv?-1.713:-1.468
  pane(back,.953,suv?-1.529:-.878,top-.08,.862,.738,suv?.14:.175,white,paint)
  pane(-.31,.95,-.372,top-.067,.86,.735,.141,black)
  pane(1.093,.953,.204,top-.078,.861,.737,.058,white,paint)
  m.box(-.007,.217,.898*side,2.219,.094,.064,trim)
  m.box(-.007,.254,.934*side,2.084,.021,.019,silver,metal)
  for(const [a,b] of [[-.29,-.29],[.91,.982],[-.993,-1.36]]){
   pane(a,.283,b,.712,.906,.93,.014,trim)
   pane(b,.712,b,.804,.93,.92,.014,trim)
   pane(b,.804,b,.919,.922,.869,.014,trim)
  }
  for(const dx of [-.938,-.125]){
   m.box(dx,.742,.927*side,.207,.05,.025,trim)
   m.box(dx,.75,.942*side,.186,.023,.026,silver,metal)
  }
  // Mirrors and roof rails.
  m.box(.852,.964,.931*side,.115,.072,.214,black)
  m.box(.8,1.021,1.014*side,.169,.113,.215,white,paint)
  m.box(.714,1.016,1.013*side,.012,.099,.186,0x456071,glass)
  m.box(.832,1.012,1.125*side,.1,.018,.006,0xf6f7e5,led)
  if(suv)m.box(-.718,top+.04,.583*side,1.773,.046,.042,silver,metal)
  for(const x of [-1.409,1.376]){
   const edge=(a,r,z)=>[x+cos(a)*r,.323+sin(a)*r,z*side]
   for(let i=-3;i<23;i++){
    const a=i*pi/20,b=a+pi/20
    m.quad(edge(a,.252,.919),edge(b,.252,.919),edge(b,.358,.927),edge(a,.358,.927),black)
    m.quad(edge(a,.355,.923),edge(b,.355,.923),edge(b,.374,.932),edge(a,.374,.932),suv?trim:white,suv?0:paint)
   }
  }
  // Lamp cores with an L-shaped LED signature.
  m.box(-2.21,.682,.61*side,.036,.104,.356,0x741019)
  m.box(-2.232,.715,.605*side,.022,.023,.37,ruby,tail)
  m.box(-2.231,.639,.647*side,.023,.027,.284,ruby,tail)
  m.box(-2.227,.68,.773*side,.035,.092,.032,ruby,tail)
  m.box(-2.237,.679,.566*side,.017,.028,.216,ruby,brake)
  m.box(-2.229,.565,.617*side,.025,.033,.133,0xd2dbdb,reverse)
  m.box(-2.224,.367,.734*side,.027,.035,.136,ruby)
  m.box(-2.218,.217,.679*side,.086,.078,.226,silver,metal)
  m.box(-2.266,.218,.679*side,.024,.055,.194,black)
  m.box(2.215,.65,.613*side,.039,.132,.347,black)
  m.box(2.237,.652,.608*side,.024,.066,.256,0xeef6ff,head)
  m.box(2.239,.708,.621*side,.027,.023,.351,0xeef6ff,led)
  m.box(2.229,.455,.708*side,.037,.162,.128,black)
  m.box(2.251,.407,.708*side,.021,.029,.096,0xfdf9e8,head)
 }
 return m.geometry()
}
function wheel(){
 const m=new Parts(),ring=(r,z)=>Array.from({length:36},(_,i)=>[r*cos(i*pi/18),r*sin(i*pi/18),z])
 let prior=ring(.266,-.112)
 m.cap(prior,black)
 function section(r,z,c,k){
  const next=ring(r,z);m.join(prior,next,c,k);prior=next
 }
 section(.31,-.102,black);section(.323,-.084,0x191a1a)
 for(const shift of [-.047,0,.047]){
  section(.323,shift-.009,0x1a1b1c);section(.317,shift,0x0b0d0f);section(.323,shift+.009,0x1a1b1c)
 }
 section(.323,.089,black);section(.311,.11,black);section(.28,.127,black);section(.223,.131,black)
 section(.206,.133,silver,metal);section(.199,.122,0x50565b);section(.191,.11,trim)
 m.cap(prior,0x1f2325)
 for(let i=0;i<5;i++){
  const t=2*pi*i/5
  const p=(a,r)=>[r*cos(t+a),r*sin(t+a),.135]
  m.quad(p(-.43,.043),p(.378,.043),p(.38,.205),p(-.245,.205),0x454c4d)
  for(const s of [-1,1])m.quad(p(.14*s,.048),p(.42*s,.048),p(.33*s,.2),p(.171*s,.2),silver,metal)
 }
 m.cap(ring(.061,.136),silver,metal);m.cap(ring(.038,.137),black)
 return m.geometry()
}
function plateArt(slot,g,offset=0){
 // Synthetic game plate. No plates or owner data come from the street data.
 g.save()
 g.translate(0,offset)
 g.fillStyle='#0d4fae';g.fillRect(0,0,448,144)
 g.strokeStyle='#e5f4ed';g.lineWidth=4;g.strokeRect(7,7,434,130)
 g.fillStyle='#fff';g.textBaseline='middle';g.textAlign='center'
 g.font='bold 85px "Microsoft YaHei",sans-serif'
 g.fillText('川A·CD'+String((slot*73+419)%1000).padStart(3,'0'),224,76,405)
 g.restore()
}
function registration(slot){
 const canvas=document.createElement('canvas');canvas.width=448;canvas.height=144*(slot===undefined?16:1)
 const g=canvas.getContext('2d')
 if(slot===undefined)for(let i=0;i<16;i++)plateArt(i,g,(15-i)*144)
 else plateArt(slot,g)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace
 return map
}
let atlas
function enamel(color,lights,parked=false){
 const m=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:73,specular:0x232629})
 m.userData.drivePreview=true
 m.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,env,{uFinishColor:{value:new T.Color(color)},uRunning:{value:lights},uRegistration:{value:parked?(atlas??=registration()):null}})
  const varying='varying float vFinish;varying vec3 vLocalPosition,vPaint;varying vec2 vPlate;\n'
  shader.vertexShader=varying+'attribute float finish;uniform vec3 uFinishColor;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vFinish=finish;
   vPlate=vec2(0.);
   #ifdef USE_INSTANCING_COLOR
    vPaint=instanceColor;
    vColor.xyz=color.xyz;
    vLocalPosition=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
    float slot=clamp(floor((length(instanceMatrix[0].xz)-.929)*16./.112),0.,15.);
    vPlate=vec2(.5-sign(position.x)*position.z/.44,(slot+.5+(position.y-.449)/.141)/16.);
   #else
    vPaint=uFinishColor;
    vLocalPosition=(modelMatrix*vec4(position,1.)).xyz;
   #endif`)
  shader.fragmentShader=varying+envGLSL+'\nuniform vec3 uRunning;uniform sampler2D uRegistration;\n'+shader.fragmentShader
   .replace('#include <color_fragment>',`#include <color_fragment>
    if(abs(vFinish-1.)<.4)diffuseColor.rgb*=vPaint;`)
   .replace('#include <opaque_fragment>',`
    if(vFinish>.5&&vFinish<3.5){
     vec3 I=normalize(vLocalPosition-cameraPosition);
     vec3 N=inverseTransformDirection(normal,viewMatrix);
     vec3 R=reflect(I,N);
     float fresnel=pow(1.-abs(dot(I,N)),3.);
     vec3 reflection=mix(uHorizon*.237,dome(R),smoothstep(-.18,.06,R.y));
     reflection+=vec3(.86,.735,.614)*pow(max(0.,dot(R,uSun)),148.)*1.7*(1.-uNight);
     bool glass=abs(vFinish-2.)<.48;
     if(glass)reflection*=vec3(.53,.72,.91);
     if(vFinish<1.5)outgoingLight+=vPaint*.084;
     float amount=glass?.114+.27*fresnel:.064+.29*fresnel;
     outgoingLight=mix(outgoingLight,reflection,amount);
    }
    if(vFinish>3.5&&vFinish<4.5)outgoingLight+=vec3(1.,.023,.012)*(.44+.92*uRunning.x+2.73*uRunning.y);
    if(vFinish>4.5&&vFinish<5.5)outgoingLight+=vec3(6.45,.046,.006)*uRunning.y;
    if(vFinish>5.5&&vFinish<6.5)outgoingLight+=vec3(3.61,4.03,4.46)*uRunning.x;
    if(vFinish>6.5&&vFinish<7.5)outgoingLight+=vec3(2.2,2.43,2.69)*uRunning.z;
    if(vFinish>7.5&&vFinish<8.5)outgoingLight+=vec3(.59,.71,.82)*(.53+uRunning.x);
    if(vFinish>8.5)outgoingLight=texture2D(uRegistration,vPlate).rgb;
    #include <opaque_fragment>`)
 }
 return m
}
// A close street car uses the very same panels, wheels and synthetic plate
// as the controlled car. It remains a single batched instance until takeover.
export function curbModel(kind,parked,count){
 const pieces=[coachwork(kind===8,true)]
 for(const x of [-1.409,1.376])for(const s of [-1,1]){
  pieces.push(wheel().rotateY(s<0?pi:0).translate(x,.323,s*.847))
 }
 const mat=enamel(white,new T.Vector3(parked?0:.34,0,0),true)
 const obj=new T.InstancedMesh(mergeGeometries(pieces),mat,count)
 obj.geometry.userData.wheelStart=pieces[0].getAttribute('position').count
 obj.name='街边 · '+(kind===8?'SUV':'轿车')
 obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
 obj.count=0;obj.visible=false;obj.frustumCulled=false;obj.castShadow=obj.receiveShadow=true
 return obj
}
export class DriverCar{
 constructor(scene,car){
  const root=this.root=new T.Group()
  root.name='驾驶 · '+(car.model===8?'SUV':'轿车')
  root.scale.set(car.lengthScale,1,car.widthScale)
  const lights=this.lights=new T.Vector3()
  const m=enamel(car.color,lights),shell=this.shell=new T.Mesh(coachwork(car.model===8),m)
  shell.castShadow=shell.receiveShadow=true
  root.add(shell);scene.add(root)
  const card=new T.MeshBasicMaterial({map:registration(Math.min(15,Math.floor((car.lengthScale-.929)*16/.112)))})
  const p=new T.PlaneGeometry(.44,.141)
  for(const s of [-1,1]){
   const plate=new T.Mesh(p,card)
   plate.position.set(s>0?2.294:-2.247,.449,0);plate.rotation.y=s*pi*.5
   shell.add(plate)
  }
  const tyre=wheel()
  this.wheels=[]
  for(const x of [-1.409,1.376])for(const side of [-1,1]){
   const hub=new T.Group(),part=new T.Mesh(tyre,m)
   part.castShadow=true;part.receiveShadow=true;part.scale.z=side
   hub.position.set(x,.323,side*.847);root.add(hub);hub.add(part)
   this.wheels.push({hub,part})
  }
  const shadow=new T.Mesh(new T.PlaneGeometry(5.68,2.854).rotateX(-pi*.5),new T.ShaderMaterial({
   vertexShader:'varying vec2 p;void main(){p=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 p;void main(){vec2 v=max(vec2(0.),abs(p)-vec2(.282,.202));float a=1.-smoothstep(.01,.205,length(v));gl_FragColor=vec4(.008,.01,.015,.67*a);}',
   transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3
  }))
  shadow.material.userData.drivePreview=true
  shadow.position.y=.025;root.add(shadow)
 }
 update(car,on,braking,lean,load){
  this.root.position.set(car.x,car.y+.012,car.z)
  this.root.rotation.set(-Math.atan(car.roll),-car.t,Math.atan(car.pitch),'YZX')
  this.shell.rotation.x=-lean*.0035
  this.shell.rotation.z=load*.0031
  for(const {hub,part} of this.wheels){
   hub.rotation.y=hub.position.x>0?-car.rack:0
   part.rotation.z=-car.spin
  }
  this.lights.set(+on,+braking,+(car.speed<-.04))
  driveLights(car,on?.12+.145*env.uGold.value+.88*env.uNight.value:0,braking,car.speed<-.04)
 }
 dispose(){
  driveLights(null)
  const gs=new Set(),ms=new Set()
  this.root.traverse(o=>{if(o.isMesh){gs.add(o.geometry);ms.add(o.material)}})
  this.root.removeFromParent()
  for(const g of gs)g.dispose()
  for(const m of ms){m.map?.dispose();m.dispose()}
 }
}
