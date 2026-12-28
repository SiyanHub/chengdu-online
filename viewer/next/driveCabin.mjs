// Driver's seat for the two street cars. Dimensions are in the same local
// frame as the exterior, including the left-hand seat and the windscreen.
import * as T from 'three'
import {Parts} from './drivePieces.mjs'
import {Instruments} from './driveDisplay.mjs'
import {RearView} from './driveMirrors.mjs'
import {env} from './atmosphere.js'

const {sin,cos,PI}=Math
const charcoal=0x24272b,leather=0x35383c,soft=0x454548,well=0x0d1117
const brass=0xa89378,aluminium=0x9c9fa2,piping=0x7c7871,umber=0x784e3c
const accent=0xf39865,indicator=0x90e3d7
const glow=1,polished=2,hide=3

// The cabin has its own reflected fill. White instrument ticks and the
// narrow accent strips remain legible under the night environment.
function cabinMaterial(){
 const mat=new T.MeshPhongMaterial({side:T.DoubleSide,vertexColors:true,specular:0x171a1e,shininess:39})
 mat.userData.drivePreview=true
 mat.customProgramCacheKey=()=> 'driver-cabin-v1'
 mat.onBeforeCompile=shader=>{
  shader.uniforms.uNight=env.uNight
  shader.uniforms.uGold=env.uGold
  shader.vertexShader='attribute float finish;varying float vTrim;varying vec3 vDetail;\n'+
   shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    vTrim=finish;vDetail=position;`)
  shader.fragmentShader='uniform float uNight,uGold;varying float vTrim;varying vec3 vDetail;\n'+
   shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 cabin=diffuseColor.rgb;
    if(vTrim>2.5){
     float grain=sin((vDetail.y+vDetail.z)*1280.)*sin((vDetail.z+vDetail.x)*1075.);
     cabin*=1.+.026*grain*(1.-smoothstep(.0009,.0021,length(fwidth(vDetail))));
    }
    if(abs(vTrim-1.)<.45)outgoingLight=cabin*(.72+.67*uNight);
    else {
     outgoingLight=outgoingLight*.47+cabin*mix(vec3(.42,.45,.49),vec3(.21,.25,.32),uNight);
     if(abs(vTrim-2.)<.45)outgoingLight+=vec3(.091,.079,.066)*pow(1.-abs(normal.z),3.);
     outgoingLight+=vec3(.042,.023,.011)*uGold*cabin;
    }
    #include <opaque_fragment>`)
 }
 return mat
}

function wheelGeometry(){
 const m=new Parts(),n=60
 const rim=(a,r=.171)=>[0,Math.max(-.147,r*cos(a)),r*sin(a)]
 const path=Array.from({length:n},(_,i)=>rim(i*2*PI/n))
 m.tube(path,.0187,charcoal,hide,12,true)
 const stitch=path.map((p,i)=>[-.016,p[1]*.957,p[2]*.957])
 m.tube(stitch,.0013,piping,0,4,true)
 for(const s of [-1,1]){
  // Thumb grip, switch island, three keys and metal surround.
  m.tube([.99,1.19,1.42,1.67].map(a=>rim(a*s,.168)),.021,leather,hide,12)
  m.fascia(.005,.005,.093*s,.032,.051,.13,.018,charcoal,hide)
  m.fascia(-.014,.009,.112*s,.008,.041,.075,.014,aluminium,polished)
  m.fascia(-.019,.009,.112*s,.006,.035,.071,.012,well)
  for(let i=0;i<3;i++){
   const z=s*(.094+i*.018)
   m.box(-.023,.011,z,.004,.021,.014,soft)
   m.box(-.026,.011,z,.002,.002,.007,i===1?indicator:0xbfc6ca,glow)
   if(i===0)m.box(-.026,.011,z,.002,.007,.002,0xbfc6ca,glow)
  }
  m.tube([[.002,-.038,.034*s],[.006,-.078,.038*s],[.008,-.139,.023*s]],.012,leather,0,8)
  m.tube([[-.009,-.038,.039*s],[-.003,-.078,.043*s],[-.002,-.139,.03*s]],.0036,brass,polished)
  m.tube([rim(s*.054),rim(s*.034)],.019,brass,polished,10)
 }
 m.fascia(-.005,-.002,0,.061,.123,.176,.048,leather,hide)
 m.fascia(-.036,-.001,0,.008,.106,.154,.042,charcoal,hide)
 m.tube([[-.043,.004,-.026],[-.043,.013,-.007],[-.043,.001,.005],[-.043,.011,.026]],.0024,brass,polished)
 return m.geometry()
}

function inside(suv,lift){
 const m=new Parts(),top=suv?1.747:1.497
 // Continuous dashboard profile with a softly curved passenger side.
 const profile=[[.98,.36],[.696,.433],[.619,.587],[.597,.676],[.621,.723],[.608,.778],[.62,.818],[.65,.851],[.714,.875],[.858,.889],[1.07,.886],[1.28,.854]]
 const inks=[well,charcoal,charcoal,umber,brass,leather,leather,charcoal,charcoal,charcoal,well]
 let previous
 for(let i=0;i<=16;i++){
  const z=-.831+i*.103875,t=z*z
  const row=profile.map(([x,y])=>[x+.059*t,y+lift-.023*t,z])
  if(previous)for(let j=0;j<profile.length-1;j++)
   m.quad(previous[j],row[j],row[j+1],previous[j+1],inks[j],j===4?polished:hide)
  previous=row
 }
 // Instrument surround, binnacle, wide centre screen and air vents.
 m.fascia(.678,.927+lift,-.362,.073,.174,.427,.04,charcoal,hide,.23)
 m.fascia(.651,.937+lift,-.362,.029,.155,.402,.024,well,0,.23)
 m.fascia(.55,.851+lift,.127,.034,.228,.425,.024,soft,polished,.19)
 m.fascia(.538,.851+lift,.127,.018,.223,.419,.021,well,0,.19)
 for(const [z,width] of [[-.698,.156],[.127,.33],[.569,.329]]){
  const x=.599+.059*z*z
  m.fascia(x,.791+lift,z,.02,.059,width,.014,well)
  for(let i=-1;i<=1;i++)m.box(x-.013,.791+lift+i*.014,z,.019,.004,width-.008,soft)
  m.box(x-.027,.791+lift,z,.016,.01,.046,aluminium,polished)
 }
 const dash=(from,to,y,r,ink,kind)=>m.tube(Array.from({length:17},(_,i)=>{
  const z=from+(to-from)*i/16
  return [.587+.059*z*z,y+lift-.023*z*z,z]
 }),r,ink,kind)
 dash(-.806,.806,.741,.003,accent,glow)
 dash(-.805,.805,.725,.003,brass,polished)
 m.fascia(.583,.665+lift,.126,.025,.066,.353,.018,well)
 for(const s of [-1,1]){
  const z=.127+.129*s
  m.fascia(.563,.663+lift,z,.023,.047,.047,.023,brass,polished)
  m.fascia(.55,.663+lift,z,.013,.041,.041,.02,charcoal)
  m.box(.542,.675+lift,z,.004,.009,.003,indicator,glow)
  m.box(.481,.742+lift,-.362+.157*s,.173,.023,.027,well)
 }
 for(let i=-2;i<=2;i++)m.box(.563,.666+lift,.127+i*.038,.02,.008,.018,i===0?accent:aluminium,i===0?glow:polished)
 m.tube([[.363,.753+lift,-.362],[.437,.733+lift,-.362],[.619,.651+lift,-.362]],.042,charcoal,hide,12)
 // Door cards, roof, pillars and window mouldings.
 m.box(-.524,.249,0,2.868,.037,1.596,well)
 m.box(-.626,top-.06,0,1.775,.082,1.354,charcoal)
 m.box(-.65,top-.108,0,1.146,.015,.944,well)
 for(const s of [-1,1]){
  const p=(x,y,z)=>[x,y,z*s]
  m.tube([p(1.116,.917,.826),p(.843,1.05,.795),p(.194,top-.074,.695)],.035,leather,hide,9)
  m.tube([p(1.102,.92,.796),p(.826,1.053,.762),p(.19,top-.074,.663)],.006,well)
  m.tube([p(.225,top-.074,.699),p(-.48,top-.076,.707),p(-1.37,top-.076,.689)],.035,charcoal)
  m.tube([p(-.35,.904,.813),p(-.372,top-.074,.699)],.052,charcoal)
  m.tube([p(suv?-1.735:-1.45,.909,.803),p(suv?-1.59:-.912,top-.076,.702)],.073,leather,hide)
  m.box(-.348,.58,.824*s,2.791,.66,.073,leather,hide)
  m.box(-.293,.927,.816*s,2.725,.05,.084,charcoal,hide)
  m.tube([p(.807,.77,.769),p(.401,.765,.763),p(-.184,.723,.761),p(-1.603,.721,.765)],.0034,accent,glow)
  m.box(-.125,.655,.765*s,.856,.073,.059,umber,hide)
  m.tube([p(.31,.76,.771),p(.219,.723,.733),p(.102,.718,.734)],.008,brass,polished)
  m.tube([p(.062,.65,.744),p(-.107,.53,.685),p(-.58,.52,.718)],.041,leather,hide,8)
  m.fascia(-.508,.678+lift,.362*s,.191,.654,.469,.125,umber,hide,-.17)
  m.fascia(-.543,1.116+lift,.362*s,.131,.207,.243,.081,leather,hide)
  m.fascia(-1.395,.686,.342*s,.188,.611,.522,.093,umber,hide,-.19)
  m.fascia(-1.389,1.024,.342*s,.159,.184,.244,.062,charcoal)
 }
 m.box(.041,.425,.012,.954,.187,.274,charcoal)
 m.box(.046,.526,.012,.943,.018,.252,umber,hide)
 m.fascia(.219,.587,.02,.112,.133,.068,.031,leather,hide)
 // Rear-view mirror and windscreen header at the edge of the driver's view.
 const mountStart=m.styles.length
 m.tube([[.245,top-.053,0],[.491,1.422+lift,-.078],[.468,1.393+lift,-.078]],.013,well)
 m.fascia(.466,1.371+lift,-.078,.033,.081,.255,.022,well)
 const geometry=m.geometry()
 geometry.userData.mountStart=mountStart
 return geometry
}

export class Cabin{
 constructor(suv){
  const lift=suv?.103:0,mat=cabinMaterial()
  this.root=new T.Group()
  this.root.name='驾驶座'
  this.eye=new T.Vector3(-.244,1.215+lift,-.362)
  const furniture=new T.Mesh(inside(suv,lift),mat)
  furniture.name='座椅、内门与仪表台'
  this.gauges=new Instruments(lift)
  this.mirrors=new RearView(lift,furniture.geometry)
  const column=new T.Group()
  column.position.set(.361,.76+lift,-.362);column.rotation.z=-.31
  this.wheel=new T.Mesh(wheelGeometry(),mat)
  this.wheel.name='方向盘'
  column.add(this.wheel)
  this.root.add(furniture,column,this.gauges.mesh,this.mirrors.mesh)
 }
 update(driver){
  this.wheel.rotation.x=driver.car.rack*9.6
  this.gauges.update(driver)
  this.mirrors.capture(driver)
 }
}
