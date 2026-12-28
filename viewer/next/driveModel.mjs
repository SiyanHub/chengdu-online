// Original close-range version of the two passenger cars in car.mjs.
// Local axes are longitudinal +X, vertical +Y, passenger side +Z.
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {env,envGLSL} from './atmosphere.js'
import {driveLights} from './driveLights.mjs'
import {Parts} from './drivePieces.mjs'
import {Cabin} from './driveCabin.mjs'

const paint=1,glass=2,metal=3,tail=4,brake=5,head=6,reverse=7,led=8
const white=0xfaf9f6,black=0x151a1e,trim=0x303338,silver=0xb4bdc0,ruby=0xa81310
const pi=Math.PI,cos=Math.cos,sin=Math.sin

// Merge bodywork, seams, trim and lamp lenses into a single draw.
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
 // Build real wheel wells. The lower door skins stop at the arch instead
 // of crossing the wheel and clipping its outer face while steering.
 function lower(a,b,c,d,ink,style){
  const side=Math.sign(a[2]),count=Math.ceil((d[1]-a[1])/.032)
  function edge(s){
   const mix=(x,y)=>x+(y-x)*s
   const y=mix(a[1],d[1]),w=mix(a[2],d[2])
   const r=Math.sqrt(Math.max(0,.358**2-(y-.323)**2))
   const lo=mix(Math.min(a[0],b[0]),Math.min(c[0],d[0]))
   const hi=mix(Math.max(a[0],b[0]),Math.max(c[0],d[0]))
   const xs=[lo,-1.409-r,-1.409+r,-.54,.39,1.376-r,1.376+r,hi]
   const crown=side*Math.min(1,(.707-y)/.14,(y-.149)/.13)
   const q=xs.map((x,i)=>[x,y,w+(i===0||i===7?0:i===3||i===4?-.006:.009)*crown])
   return side>0?q.reverse():q
  }
  let v=edge(0)
  for(let i=1;i<=count;i++){
   const w=edge(i/count)
   for(const k of [0,2,3,4,6])m.quad(v[k],v[k+1],w[k+1],w[k],ink,style)
   v=w
  }
 }
 function band(next,ink,style){
  for(let i=0;i<last.length;i++){
   const j=(i+1)%last.length
   if((i===5||i===17)&&last[i][1]<.69)lower(last[i],last[j],next[j],next[i],ink,style)
   else m.quad(last[i],last[j],next[j],next[i],ink,style)
  }
  last=next
 }
 band(ring(.225,-2.209,2.235,.883),black)
 band(ring(.292,-2.224,2.247,.896),trim)
 band(ring(.351,-2.219,2.244,.905),white,paint)
 band(ring(.462,-2.217,2.245,.912),white,paint)
 band(ring(.539,-2.207,2.236,.916),white,paint)
 band(ring(.68,-2.18,2.221,.923),white,paint)
 band(ring(.707,-2.176,2.209,.925),white,paint)
 band(ring(.764,-2.167,2.194,.924),white,paint)
 band(ring(.805,-2.147,2.147,.917),white,paint)
 band(ring(.834,-2.12,2.023,.895),white,paint)
 band(ring(.904,suv?-2.053:-1.861,1.401,.865),white,paint)
 band(ring(.916,suv?-2.039:-1.818,1.358,.864),silver,metal)
 band(ring(.954,suv?-2.012:-1.768,1.303,.857),black)
 band(ring(top-.083,suv?-1.803:-1.158,.389,.733,.183,.121),0x1c303e,glass)
 band(ring(top-.044,suv?-1.771:-1.122,.326,.713,.163,.141),black)
 band(ring(top,suv?-1.625:-1.002,.201,.665,.169,.14),white,paint)
 band(ring(top+.012,suv?-1.417:-.935,.118,.596,.12,.11),white,paint)
 m.smoothUntil=m.styles.length
 m.cap(last,white,paint)
 m.box(suv?-.683:-.43,top+.016,0,suv?1.329:.885,.009,1.045,0x182a35,glass)
 // Wrap the lens and its black surround into the quarter panel. The two
 // short returns close the gap between the flat light bar and the haunch.
 function lightReturn(side,front){
  const cx=front?2.002:-1.971,dir=front?1:-1,cy=front?.661:.678
  const lens=front?0x213342:0x520e1b
  const start=front?2.239:-2.232
  const curve=(u,v,extra=0)=>{
   const a=(u*.75+.25)*pi*.5
   const x=cx+dir*(.237+extra)*cos(a)
   const z=side*(.699+(.23+extra)*sin(a))
   return [x,cy+v*(1.-.61*u),z]
  }
  for(const [lo,hi,ink,style,offset] of [
   [-.068,.07,black,0,0],[-.054,.059,lens,0,.002],
   [.036,.056,front?0xeaf7ff:ruby,front?led:tail,.005]
  ]){
   let a=[start,cy+lo,side*.777],b=[start,cy+hi,side*.777]
   for(let i=0;i<=5;i++){
    const u=i/5,p=curve(u,lo,offset),q=curve(u,hi,offset)
    m.quad(a,p,q,b,ink,style)
    a=p;b=q
   }
   const tailX=cx-dir*.108
   m.quad(a,[tailX,cy+lo*.12,.92*side],[tailX,cy+hi*.12,.92*side],b,ink,style)
  }
 }
 // Rear spoiler, CHMSL, light bar, bumper and recessed plate.
 const h=suv?top-.03:.843,rear=suv?-1.833:-2.109
 m.box(rear,h,0,.167,.041,1.422,white,paint)
 m.box(rear-.085,h-.014,0,.012,.027,.586,ruby,brake)
 if(suv){
  m.box(-2.012,.989,.055,.028,.025,.859,black)
  m.box(-2.024,.964,.074,.058,.065,.069,black)
 }
 m.fascia(-2.194,.676,0,.032,.086,1.564,.036,0x271a21)
 m.box(-2.216,.681,0,.012,.014,1.549,ruby,tail)
 m.box(-2.212,.704,0,.012,.006,1.553,0x8a5a56,metal)
 m.fascia(-2.222,.452,0,.04,.205,.54,.058,black)
 m.box(-2.246,.557,0,.022,.012,.431,silver,metal)
 for(const s of [-1,1])m.box(-2.237,.541,.154*s,.012,.012,.077,0xe3e2c9,led)
 m.box(-2.228,.323,0,.037,.029,1.481,silver,metal)
 m.fascia(-2.204,.222,0,.068,.111,1.597,.047,0x101418)
 for(let i=-2;i<=2;i++)m.box(-2.238,.21,i*.219,.073,.098,.021,trim)
 m.tube([[-2.224,.612,-.064],[-2.224,.636,-.02],[-2.224,.603,.01],[-2.224,.628,.064]],.006,silver,metal)
 m.fascia(2.248,.442,0,.042,.239,1.132,.082,0x10161c)
 for(let i=-2;i<=2;i++)m.box(2.275,.444+i*.042,0,.014,.009,1.117-.037*Math.abs(i),trim,metal)
 for(let i=-5;i<=5;i++)m.box(2.269,.444,i*.091,.016,.203,.009,0x1f2a32)
 m.box(2.258,.308,0,.027,.012,1.124,silver,metal)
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
  pane(back,.953,suv?-1.529:-.878,top-.08,.862,.738,suv?.11:.175,suv?black:white,suv?0:paint)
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
  m.fascia(.797,1.021,1.014*side,.149,.116,.218,.049,white,paint)
  m.fascia(.725,1.016,1.013*side,.027,.11,.213,.044,black)
  m.fascia(.708,1.017,1.012*side,.01,.086,.19,.038,0x536572,glass)
  m.box(.814,1.013,1.125*side,.111,.014,.006,0xf6f7e5,led)
  if(suv)m.box(-.718,top+.04,.583*side,1.773,.046,.042,silver,metal)
  for(const x of [-1.409,1.376]){
   const edge=(a,r,z)=>[x+cos(a)*r,.323+sin(a)*r,z*side]
   for(let i=-4;i<28;i++){
    const a=i*pi/24,b=a+pi/24
    m.tri([x,.27,.559*side],edge(a,.369,.56),edge(b,.369,.56),0x0c1014)
    m.quad(edge(a,.35,.56),edge(b,.35,.56),edge(b,.348,.936),edge(a,.348,.936),0x101316)
    m.quad(edge(a,.346,.936),edge(b,.346,.936),edge(b,.361,.944),edge(a,.361,.944),black)
    m.quad(edge(a,.36,.944),edge(b,.36,.944),edge(b,.377,.936),edge(a,.377,.936),suv?trim:white,suv?0:paint)
    m.quad(edge(a,.376,.936),edge(b,.376,.936),edge(b,.405,.89),edge(a,.405,.89),white,paint)
   }
  }
  // Lamp cores with an L-shaped LED signature.
  lightReturn(side,true);lightReturn(side,false)
  m.fascia(-2.193,.677,.615*side,.064,.136,.39,.041,0x3b0d19)
  m.box(-2.232,.72,.605*side,.022,.018,.365,ruby,tail)
  for(let i=0;i<5;i++){
   const z=side*(.516+i*.053)
   m.quad([-2.237,.647,z],[-2.237,.647,z+.033*side],[-2.237,.698,z+.05*side],[-2.237,.698,z+.017*side],ruby,brake)
  }
  m.box(-2.232,.633,.655*side,.018,.016,.264,ruby,tail)
  m.box(-2.227,.677,.777*side,.035,.089,.018,ruby,tail)
  m.box(-2.229,.58,.659*side,.025,.024,.187,0xd2dbdb,reverse)
  m.box(-2.224,.367,.734*side,.027,.035,.136,ruby)
  m.fascia(-2.219,.222,.657*side,.074,.078,.226,.036,silver,metal)
  m.fascia(-2.267,.222,.657*side,.022,.055,.194,.025,black)
  m.fascia(2.201,.659,.613*side,.07,.139,.393,.046,0x18222b)
  for(let i=0;i<3;i++){
   const z=(.524+i*.092)*side
   m.fascia(2.237,.652,z,.013,.072,.088,.024,0x81909c,metal)
   m.fascia(2.246,.652,z,.012,.055,.07,.022,0xbfdced,head)
  }
  m.box(2.239,.709,.611*side,.026,.018,.357,0xeef6ff,led)
  m.box(2.235,.67,.783*side,.025,.084,.017,0xeef6ff,led)
  m.fascia(2.23,.436,.708*side,.033,.181,.155,.047,black)
  for(let i=0;i<3;i++)m.box(2.247,.407+.032*i,.708*side,.009,.008,.127,trim,metal)
  m.box(2.251,.375,.708*side,.021,.024,.095,0xfdf9e8,head)
 }
 return m.geometry()
}
function wheel(){
 const m=new Parts(),sides=32
 const ring=(r,z)=>Array.from({length:sides},(_,i)=>[r*cos(i*pi*2/sides),r*sin(i*pi*2/sides),z])
 let prior=ring(.27,-.108)
 m.cap(prior,black)
 function section(r,z,c,k){
  const next=ring(r,z);m.join(prior,next,c,k);prior=next
 }
 // Shoulder, two water channels, moulded side wall and diamond-cut rim.
 section(.312,-.096,black)
 section(.323,-.074,0x191a1a)
 for(const shift of [-.032,.032]){
  section(.323,shift-.004,0x202125)
  section(.316,shift,0x0c0e11)
  section(.323,shift+.004,0x101216)
 }
 section(.323,.079,0x191b1d)
 section(.312,.106,0x202125)
 section(.275,.123,0x25282b)
 section(.227,.119,0x151719)
 section(.218,.128,0x101316)
 section(.21,.129,silver,metal)
 section(.198,.118,0x4e545b)
 section(.188,.075,0x222630)
 m.cap(prior,0x16191e)
 prior=ring(.056,.082)
 section(.154,.082,0x646971,metal)
 section(.16,.082,0x30373c)
 for(let i=0;i<5;i++){
  const angle=2*pi*i/5
  const p=(t,r,d=.134)=>[r*cos(angle+t),r*sin(angle+t),d]
  m.quad(p(-.45,.043),p(.45,.043),p(.24,.097),p(-.22,.097),0x30353a)
  for(const s of [-1,1]){
   m.quad(p(.051*s,.068),p(.33*s,.065),p(.448*s+.05,.206,.119),p(.159*s+.05,.206,.119),0x5c6267)
   m.quad(p(.062*s,.069,.136),p(.24*s,.073,.135),p(.434*s+.05,.203,.122),p(.316*s+.05,.206,.122),silver,metal)
   m.quad(p(.33*s,.065),p(.33*s,.065,.109),p(.448*s+.05,.206,.104),p(.448*s+.05,.206,.119),trim)
  }
  m.quad(p(-.105,.038,.139),p(.105,.038,.139),p(.091,.048,.139),p(-.091,.048,.139),black)
 }
 m.cap(ring(.061,.136),0x949da3,metal)
 m.cap(ring(.033,.139),black)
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
// A local ray through tinted glass meets the two rows of seat backs.
// This keeps parked and moving cars in one opaque draw. The driver's view
// opens the glazing and renders its own complete, near-field interior.
const cabinGlass=`
float upholstery(vec3 p,vec3 d,float x,float rise){
 if(abs(d.x)<.02)return 0.;
 float t=(x-p.x)/d.x;
 if(t<.05||t>2.63)return 0.;
 vec2 q=vec2(abs(p.z+d.z*t)-.365,p.y+d.y*t-rise);
 vec2 head=max(abs(q-vec2(0.,1.128))-vec2(.074,.069),0.);
 vec2 back=max(abs(q-vec2(0.,.771))-vec2(.186,.216),0.);
 return 1.-smoothstep(.046,.064,min(length(head),length(back)));
}
vec3 carGlass(vec3 reflected,float amount,vec3 base,vec3 p,vec3 ray){
 float h=mix(.46,.71,uSUV);
 float t=(p.y-.954)/h,z=abs(p.z),seal=0.;
 if(t>=0.&&t<=1.&&z<.905){
  if(uSeated>.5)discard;
  float luma=dot(reflected,vec3(.2126,.7152,.0722));
  reflected=mix(vec3(luma),reflected,.57)*(.62+.36*smoothstep(-.15,.87,t));
  vec3 d=normalize(ray);
  float seat=max(upholstery(p,d,-.524,uSUV*.11),upholstery(p,d,-1.348,uSUV*.073-.09));
  base=mix(base,vec3(.027,.04,.043)*(1.-uNight*.66),.34);
  base=mix(base,vec3(.007,.011,.014),.85*seat);
  amount*=1.-.23*seat;
  if(z>mix(.827,.704,t)){
   float front=mix(1.093,.204,t);
   float rear=mix(-1.468,-1.713,uSUV)+mix(.59,.184,uSUV)*t;
   float edge=min(min(front-p.x,p.x-rear),min(t,1.-t)*h);
   float pillar=abs(p.x+mix(.31,.372,t))-.078;
   if(uSUV>.5)pillar=min(pillar,abs(p.x+1.21-.086*t)-.026);
   if(edge>-.048)seal=1.-smoothstep(.011,.025,min(edge,pillar));
   if(p.x<-.32)amount*=.69;
  }else{
   seal=1.-smoothstep(.01,.03,min(t,1.-t));
   if(p.x<-.97){
    float heater=abs(fract(t*11.)-.5);
    base+=.014*(1.-smoothstep(.01,.036,heater));
   }
  }
 }
 return mix(mix(base,reflected,amount),vec3(.009,.013,.017),seal);
}
`

function enamel(color,lights,parked=false,suv=false){
 const m=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:93,specular:0x282a2d})
 const seated=m.userData.seated={value:0}
 m.userData.drivePreview=true
 m.customProgramCacheKey=()=> 'chengdu-coach-v3'
 m.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,env,{uFinishColor:{value:new T.Color(color)},uRunning:{value:lights},
   uSeated:seated,uSUV:{value:+suv},uRegistration:{value:parked?(atlas??=registration()):null}})
  const varying='varying float vFinish;varying vec3 vLocalPosition,vPaint,vPanel,vRay;varying vec2 vPlate;\n'
  shader.vertexShader=varying+'attribute float finish;uniform vec3 uFinishColor;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vFinish=finish;
   vPlate=vec2(0.);
   mat4 body=modelMatrix;
   #ifdef USE_INSTANCING_COLOR
    vPaint=instanceColor;
    vColor.xyz=color.xyz;
    body=modelMatrix*instanceMatrix;
    float slot=clamp(floor((length(instanceMatrix[0].xz)-.929)*16./.112),0.,15.);
    vPlate=vec2(.5-sign(position.x)*position.z/.44,(slot+.5+(position.y-.449)/.141)/16.);
   #else
    vPaint=uFinishColor;
   #endif
   vPanel=position;
   vLocalPosition=(body*vec4(transformed,1.)).xyz;
   vRay=(vLocalPosition-cameraPosition)*mat3(body);`)
  shader.fragmentShader=varying+envGLSL+'\nuniform vec3 uRunning;uniform float uSUV,uSeated;uniform sampler2D uRegistration;\n'+cabinGlass+shader.fragmentShader
   .replace('#include <color_fragment>',`#include <color_fragment>
    if(abs(vFinish-1.)<.4)diffuseColor.rgb*=vPaint;`)
   .replace('#include <opaque_fragment>',`
    if(vFinish>.5&&vFinish<3.5){
     vec3 I=normalize(vLocalPosition-cameraPosition);
     vec3 N=inverseTransformDirection(normal,viewMatrix);
     vec3 R=reflect(I,N);
     float fresnel=pow(clamp(1.-abs(dot(I,N)),0.,1.),3.);
     float horizon=exp2(-114.*(R.y+.034)*(R.y+.034));
     vec3 reflection=mix(uHorizon*.19,dome(R),smoothstep(-.18,.06,R.y));
     reflection+=vec3(.86,.735,.614)*pow(max(0.,dot(R,uSun)),148.)*1.67*(1.-uNight);
     reflection+=uHorizon*(.11+.14*fresnel)*horizon*(1.-.41*uNight);
     if(abs(vFinish-2.)<.48){
      outgoingLight=carGlass(reflection*vec3(.53,.72,.91),.117+.29*fresnel+.044*horizon,outgoingLight,vPanel,vRay);
     }else{
      if(vFinish<1.5)outgoingLight+=vPaint*(.035+.057*smoothstep(.23,.87,vPanel.y));
      float shine=vFinish>2.5?.21:.064;
      outgoingLight=mix(outgoingLight,reflection,shine+.305*fresnel+.046*horizon);
     }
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
 const mat=enamel(white,new T.Vector3(parked?0:.34,0,0),true,kind===8)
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
  const m=enamel(car.color,lights,false,car.model===8),shell=this.shell=new T.Mesh(coachwork(car.model===8),m)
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
    fragmentShader:`varying vec2 p;void main(){
     vec2 v=max(vec2(0.),abs(p)-vec2(.282,.202));float a=1.-smoothstep(.01,.205,length(v));
     float tyre=length((abs(p)-vec2(.245,.297))*vec2(1.52,1.));
     gl_FragColor=vec4(.008,.01,.015,max(.67*a,.83*(1.-smoothstep(.021,.089,tyre))));
    }`,
   transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3
  }))
  shadow.material.userData.drivePreview=true
  shadow.position.y=.025;root.add(shadow)
 }
 seat(driver,eye){
  const visible=driver.mode===3
  if(visible&&!this.cabin){
   this.cabin=new Cabin(driver.car.model===8)
   this.shell.add(this.cabin.root)
  }
  if(!this.cabin)return
  this.shell.material.userData.seated.value=+visible
  this.cabin.root.visible=visible
  if(visible){
   this.cabin.update(driver)
   this.shell.localToWorld(eye.copy(this.cabin.eye))
  }
 }
 update(car,on,braking,lean,load){
  this.root.position.set(car.x,car.y+.012,car.z)
  this.root.rotation.set(-Math.atan(car.roll),-car.t,Math.atan(car.pitch),'YZX')
  this.shell.rotation.x=-lean*.0035
  this.shell.rotation.z=load*.0031
  for(const {hub,part} of this.wheels){
   hub.rotation.y=hub.position.x>0?-Math.atan2(Math.sin(car.rack),Math.cos(car.rack)-Math.sign(hub.position.z)*.304*Math.sin(car.rack)):0
   part.rotation.z=-car.spin
  }
  this.lights.set(+on,+braking,+(car.speed<-.04))
  driveLights(car,on?.12+.145*env.uGold.value+.88*env.uNight.value:0,braking,car.speed<-.04)
 }
 dispose(){
  this.cabin?.mirrors.dispose()
  driveLights(null)
  const gs=new Set(),ms=new Set()
  this.root.traverse(o=>{if(o.isMesh){gs.add(o.geometry);ms.add(o.material)}})
  this.root.removeFromParent()
  for(const g of gs)g.dispose()
  for(const m of ms){m.map?.dispose();m.dispose()}
 }
}
