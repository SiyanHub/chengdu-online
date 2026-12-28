// Fictional 8.56 m low-floor bus. All parts use local metres with +X
// towards the windscreen, +Z towards the kerb. No operator marks.
import * as T from 'three'
import {Parts} from './drivePieces.mjs'
import {env,envGLSL} from './atmosphere.js'
import {artwork,lettering,panel,disposeTree} from './busBoards.mjs'
import {frontDoor,wheelbase,clamp} from './busTrack.mjs'
import {interior} from './busInterior.mjs'

const {PI,sin,cos,abs,min,max,atan2}=Math
const ink=0x102130,seal=0x17282f,frame=0x28444c,cream=0xf4f0e3
const jade=0x007773,deep=0x06565d,pearl=0x9acebc,honey=0xffbc53,chrome=0xb5c2c5
const ruby=0xe02723,white=0xfaf7de,tyre=0x14171b,hub=wheelbase*.5
const radius=.418,outer=1.212
const doors=[[-1.085,.592],[frontDoor,.538]]
const paint=1,bulb=2,tail=3,inside=4

function coachMaterial(){
 const mat=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:66,specular:0x222727})
 mat.customProgramCacheKey=()=> 'chengdu-bus-coach-1'
 mat.userData.brake={value:0}
 mat.onBeforeCompile=s=>{
  Object.assign(s.uniforms,env,{uBusBrake:mat.userData.brake})
  s.vertexShader='attribute float finish;varying float vFinish;varying vec3 vBusWorld;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    vFinish=finish;vBusWorld=(modelMatrix*vec4(position,1.)).xyz;`)
  s.fragmentShader=envGLSL+'\nuniform float uBusBrake;varying float vFinish;varying vec3 vBusWorld;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   if(vFinish>.5&&vFinish<1.5){
    vec3 N=inverseTransformDirection(normal,viewMatrix);
    vec3 R=reflect(normalize(vBusWorld-cameraPosition),N);
    float f=pow(clamp(1.-abs(normal.z),0.,1.),3.);
    vec3 sky=mix(uHorizon*.23,dome(R),smoothstep(-.22,.14,R.y));
    outgoingLight=mix(outgoingLight,sky,.044+.18*f);
   }else if(vFinish>1.5&&vFinish<2.5)outgoingLight+=diffuseColor.rgb*(.58+1.36*uNight);
   else if(vFinish>2.5&&vFinish<3.5)outgoingLight+=vec3(1.,.034,.004)*(.48+2.27*uBusBrake+.84*uNight);
   else if(vFinish>3.5)outgoingLight=outgoingLight*.49+diffuseColor.rgb*(.43+.19*uNight);
   #include <opaque_fragment>`)
 }
 return mat
}

function panelSide(m,s,a,b,lo,hi,z,c,k=0){
 m.quad([a,lo,z*s],[b,lo,z*s],[b,hi,z*s],[a,hi,z*s],c,k)
}
function shell(m,glass){
 // Moulded lower panels stop at the tyre opening, leaving room for the
 // steered axle. A contrasting stripe follows the waist around the bus.
 const left=[[-4.085,4.065]]
 const right=[[-4.085,-1.677],[-.493,frontDoor-.538],[frontDoor+.538,4.065]]
 const side=(s,a,b)=>{
  const low=(x,y)=>[x,y,s*outer]
  const rim=[[a,.24]]
  for(const x of [-hub,hub]){
   if(x<a||x>b)continue
   rim.push([x-.475,.24])
   for(let i=0;i<=18;i++){
    const t=PI-i*PI/18
    rim.push([x+.475*cos(t),radius+.475*sin(t)])
   }
   rim.push([x+.475,.24])
   m.tube(Array.from({length:19},(_,i)=>[x+.484*cos(i*PI/18),radius+.484*sin(i*PI/18),s*outer]),.022,frame)
  }
  rim.push([b,.24])
  for(let i=1;i<rim.length;i++){
   const [x,y]=rim[i-1],[u,v]=rim[i]
   if(abs(u-x)<.0001)continue
   m.quad(low(x,y),low(u,v),low(u,.939),low(x,.939),jade,paint)
   m.quad(low(x,y),low(u,v),[u,v,s*1.124],[x,y,s*1.124],deep,paint)
  }
  panelSide(m,s,a,b,.939,.984,outer,honey,paint)
  panelSide(m,s,a,b,.984,1.109,outer,cream,paint)
  panelSide(m,s,a,b,1.109,1.169,outer,seal)
  panelSide(glass,s,a,b,1.169,2.536,1.194,0xffffff)
  for(const x of [a+.025,b-.025])m.box(x,1.843,1.197*s,.05,1.414,.063,seal)
  m.box((a+b)*.5,2.272,1.2*s,b-a,.036,.033,seal)
  m.box((a+b)*.5,1.13,1.163*s,b-a,.066,.097,frame)
 }
 for(const s of [-1,1]){
  for(const [a,b]of s>0?right:left)side(s,a,b)
  for(const x of [-3.52,-2.03,-.078,1.33,2.687]){
   if(s>0&&x<-.493&&x>-1.677)continue
   m.box(x,1.858,1.189*s,.078,1.398,.071,seal)
   m.box(x,1.856,1.145*s,.09,1.396,.047,0xc0c5bb,inside)
  }
  m.box(0,2.603,s*1.187,8.16,.143,.071,seal)
  m.box(0,2.715,s*1.19,8.16,.091,.064,cream,paint)
  for(const x of [-3.84,-1.88,1.62,2.684]){
   m.box(x,.586,s*1.22,.138,.041,.019,honey,bulb)
  }
  for(let i=0;i<7;i++)m.box(-3.684,.434+i*.055,s*1.222,.527,.018,.015,frame)
  for(const x of [-3.239,-1.933,.417,1.791]){
   m.box(x,.528,s*1.214,.007,.55,.008,deep)
  }
  // Slim mirror arms with a smaller convex lower pane.
  m.tube([[3.99,2.59,1.18*s],[4.14,2.56,1.365*s],[4.183,2.416,1.369*s]],.03,seal)
  m.fascia(4.173,2.185,1.37*s,.116,.474,.183,.074,seal)
  m.fascia(4.107,2.247,1.37*s,.023,.296,.16,.045,0x627f8e,paint)
  m.fascia(4.107,2.031,1.37*s,.023,.113,.16,.029,0x567683,paint)
 }
 m.fascia(0,2.847,0,8.263,.251,2.433,.117,cream,paint)
 m.fascia(-1.07,3.031,0,3.92,.217,1.7,.1,0xd8d7cd,paint)
 for(let j=0;j<11;j++)m.box(-2.79+j*.124,3.143,0,.051,.019,1.33,0x677779)
 m.fascia(1.568,3.001,0,.886,.119,1.358,.05,0xd0d4c9,paint)
 m.box(0,.267,0,8.22,.18,1.505,tyre)
 // Keep the floor out of the tyre sweep, including at full steering lock.
 m.box(0,.367,0,8.18,.074,1.506,0x626567,inside)
 for(const s of [-1,1]){
  m.box(0,.367,.969*s,3.723,.074,.435,0x626567,inside)
  for(const end of [-1,1])m.box(3.493*end,.367,.969*s,1.193,.074,.435,0x626567,inside)
 }
 for(const x of [-hub,hub])for(const s of [-1,1]){
  m.fascia(x,.68,s*.828,.981,.488,.329,.111,frame,inside)
 }
 // Curved corner trims, front glazing, rear engine access and light bars.
 for(const sign of [-1,1]){
  m.fascia(4.102*sign,.604,0,.306,.829,2.432,.133,jade,paint)
  m.fascia(4.106*sign,1.018,0,.27,.219,2.426,.084,cream,paint)
  m.fascia(4.09*sign,2.643,0,.206,.304,2.402,.093,seal)
  m.fascia(4.081*sign,2.827,0,.212,.181,2.38,.08,cream,paint)
  const a=4.222*sign,b=4.144*sign
  glass.quad([a,1.104,-1.109],[a,1.104,1.109],[b,2.56,1.109],[b,2.56,-1.109],0xffffff)
  for(const s of [-1,1]){
   m.tube([[4.087*sign,.279,1.12*s],[a-.057*sign,1.16,1.107*s],[b-.029*sign,2.704,1.098*s]],.112,seal,0,10)
   m.tube([[4.039*sign,.53,1.163*s],[4.064*sign,2.637,1.152*s]],.066,seal)
   m.fascia(4.244*sign,.7,.857*s,.061,.34,.424,.099,ink)
   if(sign>0){
    m.fascia(4.278,.754,.861*s,.031,.061,.361,.03,white,bulb)
    for(let i=0;i<2;i++)m.fascia(4.279,.637,(.767+i*.164)*s,.032,.119,.134,.055,0xc8e9f9,bulb)
    m.tube([[4.238,1.116,.747*s],[4.238,1.241,.587*s],[4.23,1.515,.123*s]],.012,seal)
    m.tube([[4.227,1.343,.511*s],[4.222,1.65,.027*s]],.019,seal)
   }else{
    for(let j=0;j<3;j++)m.fascia(-4.279,.59+j*.112,.86*s,.03,.072,.354,.028,j===2?honey:ruby,j===2?bulb:tail)
    m.box(-4.209,2.426,.88*s,.02,.036,.326,ruby,tail)
   }
  }
  m.fascia(4.259*sign,.343,0,.051,.125,2.081,.055,seal)
  for(let i=0;i<4;i++)m.box(4.257*sign,.58+i*.068,0,.014,.028,1.109,frame)
  m.fascia(4.271*sign,.45,0,.043,.169,.493,.023,0x326552)
 }
}

function wheel(){
 const m=new Parts(),n=28
 const ring=(r,z)=>Array.from({length:n},(_,i)=>[r*cos(2*PI*i/n),r*sin(2*PI*i/n),z])
 let a=ring(.361,-.139)
 m.cap(a,tyre)
 for(const [r,z,c]of [[.409,-.108,tyre],[radius,-.078,tyre],[radius,.088,tyre],[.392,.137,tyre],[.314,.153,0x292b2e],[.282,.136,tyre],[.27,.142,chrome],[.24,.112,frame],[.182,.13,chrome],[.1,.159,chrome]]){
  const b=ring(r,z);m.join(a,b,c);a=b
 }
 m.cap(a,frame)
 for(let i=0;i<8;i++){
  const t=i*PI/4
  m.box(.128*cos(t),.128*sin(t),.15,.033,.033,.036,0x69737b)
 }
 return m.geometry()
}
function gate(m,glass,width){
 m.box(0,.653,0,width,.695,.065,deep,paint)
 m.box(0,.392,.035,width,.054,.018,honey)
 for(const s of [-1,1])m.box(s*(width*.5-.031),1.736,0,.062,1.698,.075,seal)
 m.box(0,1.024,0,width,.068,.068,seal)
 m.box(0,2.501,0,width,.107,.068,seal)
 m.box(0,1.365,0,width,.043,.065,seal)
 m.box(0,.923,-.047,width,.034,.024,honey,inside)
 panelSide(glass,1,-width*.5+.022,width*.5-.022,.997,2.461,0,0xffffff)
}
function led(g,w,h,title,sub){
 g.fillStyle='#0b1e23';g.fillRect(0,0,w,h)
 lettering(g,'1',104,h*.5+1,151,'#ffbd54','center',126)
 g.fillStyle='#34544f';g.fillRect(198,25,3,h-50)
 lettering(g,title,243,h*.51,91,'#ffd482','left',518)
 lettering(g,sub,w-29,h*.5,46,'#c6e7d7','right',201)
}
function attach(group,geometry,mat,shadow=false){
 const mesh=new T.Mesh(geometry,mat)
 mesh.receiveShadow=true;mesh.castShadow=shadow
 group.add(mesh)
 return mesh
}
export class BusModel{
 constructor(scene){
  const root=this.root=new T.Group()
  root.name='1 路 · 游戏班次'
  const mat=this.mat=coachMaterial(),glass=this.glass=new T.MeshPhongMaterial({
   color:0x70a7b9,transparent:true,side:T.DoubleSide,opacity:.236,depthWrite:false,
   specular:0x406976,shininess:75
  })
  glass.forceSinglePass=true
  const body=this.body=new T.Group()
  body.name='车身与座舱'
  const m=new Parts(),pane=new Parts()
  shell(m,pane)
  this.coach=attach(body,m.geometry(),mat,true)
  this.coach.name='车身、灯组与轮拱'
  this.cabin=attach(body,interior(),mat)
  this.cabin.name='乘客席、驾驶座与拉环'
  attach(body,pane.geometry(),glass)
  root.add(body);scene.add(root)
  this.doors=[]
  for(const [x,w] of doors)for(const side of [-1,1]){
   const unit=new T.Group(),a=new Parts(),b=new Parts()
   gate(a,b,w)
   attach(unit,a.geometry(),mat,true)
   attach(unit,b.geometry(),glass)
   body.add(unit)
   this.doors.push({x,w,side,unit})
  }
  this.wheels=[]
  const circle=wheel()
  for(const x of [-hub,hub])for(const side of [-1,1]){
   const pivot=new T.Group(),rim=attach(pivot,circle,mat,true)
   pivot.position.set(x,radius,side*1.051)
   rim.scale.z=side;root.add(pivot)
   this.wheels.push({x,side,pivot,rim})
  }
  const line=artwork(1024,176,(g,w,h)=>led(g,w,h,'盐市口','游戏班次'))
  panel(body,line,4.199,2.637,0,1.556,.255,PI/2)
  panel(body,line,-4.199,2.637,0,1.556,.255,-PI/2)
  panel(body,line,1.525,2.444,1.236,1.724,.285,0)
  this.screen=artwork(1024,176,(g,w,h)=>led(g,w,h,'武侯祠','区间'))
  panel(body,this.screen,2.566,2.433,0,1.74,.308,-PI/2)
  this.side=artwork(1024,160,(g,w,h)=>{
   g.fillStyle='#006963';g.fillRect(0,0,w,h)
   lettering(g,'1 路',49,h*.53,89,'#fff4dc')
   lettering(g,'武侯祠   →   盐市口',367,h*.51,57,'#dcf3e8','left',623)
   g.fillStyle='#f5c167';g.fillRect(296,36,4,h-72)
  })
  panel(body,this.side,1.061,.716,1.224,2.608,.387,0)
  panel(body,this.side,.012,.716,-1.224,2.608,.387,PI)
  const plate=artwork(384,128,(g,w,h)=>{
   g.fillStyle='#103c43';g.fillRect(0,0,w,h)
   lettering(g,'蓉城  01',192,64,78,'#ffefb0','center')
  })
  panel(body,plate,4.296,.45,0,.456,.141,PI/2)
  panel(body,plate,-4.296,.45,0,.456,.141,-PI/2)
  const shade=attach(root,new T.PlaneGeometry(9.86,3.446).rotateX(-PI*.5),new T.ShaderMaterial({
   vertexShader:'varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'varying vec2 v;void main(){vec2 p=max(abs(v)-vec2(.296,.18),0.);gl_FragColor=vec4(.01,.016,.021,.63*(1.-smoothstep(.01,.21,length(p))));}',
   transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2
  }))
  shade.position.y=.047
 }
 display(name,sub){
  const id=name+sub
  if(id===this.last)return
  this.last=id
  this.screen.draw((g,w,h)=>led(g,w,h,name,sub))
 }
 update(p,door,braking,spin,seated,lean){
  const r=this.root
  r.position.set(p.x,p.y+.012,p.z)
  r.rotation.set(-Math.atan(p.roll),-p.t,Math.atan(p.pitch),'YZX')
  this.body.rotation.x=-lean*.009
  this.glass.opacity=seated?.077:.285
  this.mat.userData.brake.value=+braking
  for(const {x,w,side,unit} of this.doors){
   unit.position.set(x+side*w*(.5+door),0,1.18+min(1,door*5)*.128)
  }
  for(const {x,side,pivot,rim}of this.wheels){
   pivot.rotation.y=x>0?-atan2(sin(p.rack),cos(p.rack)-side*.22*sin(p.rack)):0
   const h=p.wheels[(x<0?2:0)+(side>0?1:0)]
   pivot.position.y=radius+clamp(h-p.y-x*p.pitch-side*1.051*p.roll,-.18,.18)
   rim.rotation.z=-spin/radius
  }
  r.updateMatrixWorld(true)
 }
 dispose(){disposeTree(this.root)}
}
