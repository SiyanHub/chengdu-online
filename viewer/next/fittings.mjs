/* Reusable relief elements modelled in metres. Local X goes along the wall,
   Y points up, positive Z is outside. Roots are on their supporting surfaces.
   Decorations are intentionally separate from the source building envelope. */
import * as T from 'three'
import {variant} from './roofs.mjs'
const TAU=Math.PI*2,{cos,sin}=Math
const V=(x,y,z)=>new T.Vector3(x,y,z)
const Y=V(0,1,0)
const colorCache=new Map()
function ink(c){
 if(!colorCache.has(c))colorCache.set(c,new T.Color(c))
 return colorCache.get(c)
}
class Mold{
 pos=[];norm=[];color=[];faces=[];light=[]
 add(geom,c,l=0){
  const rgb=ink(c),base=this.pos.length/3
  const {position:a,normal:n}=geom.attributes
  for(let i=0;i<a.count;i++){
   this.pos.push(a.getX(i),a.getY(i),a.getZ(i));this.norm.push(n.getX(i),n.getY(i),n.getZ(i))
   this.color.push(rgb.r,rgb.g,rgb.b);this.light.push(l)
  }
  if(geom.index)for(const i of geom.index.array)this.faces.push(i+base)
  else for(let i=0;i<a.count;i++)this.faces.push(i+base)
  geom.dispose()
 }
 stick(a,b,r,c,end=r,n=6,l=0){
  const p=V(...a),q=V(...b),d=p.distanceTo(q)
  if(d<.000025)return
  const dir=q.clone().sub(p).multiplyScalar(1/d),origin=p.lerp(q,.5)
  const g=new T.CylinderGeometry(end,r,d,n)
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(Y,dir))
  this.add(g.translate(...origin.toArray()),c,l)
 }
 box(x,y,z,w,h,d,c,rot=0,bank=0,l=0){
  this.add(new T.BoxGeometry(w,h,d).rotateX(bank).rotateY(rot).translate(x,y,z),c,l)
 }
 spin(x,y,z,p,c,n=16,l=0){
  const g=new T.LatheGeometry(p.map(([r,h])=>new T.Vector2(r,h)),n)
  this.add(g.translate(x,y,z),c,l)
 }
 ball(x,y,z,rx,ry,rz,c,n=8,l=0){
  this.add(new T.SphereGeometry(1,n,Math.ceil(n*.55)).scale(rx,ry,rz).translate(x,y,z),c,l)
 }
 mesh(){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(this.pos,3))
  g.setAttribute('normal',new T.Float32BufferAttribute(this.norm,3))
  g.setAttribute('color',new T.Float32BufferAttribute(this.color,3))
  g.setAttribute('power',new T.Float32BufferAttribute(this.light,1))
  g.setIndex(this.faces);g.computeBoundingSphere()
  return g
 }
 // A gently sagging, folded, lanceolate leaf with a longitudinal keel.
 leaf(x,y,z,ang,span,width,rise,fall,c,lift=0){
  const u=sin(ang),v=cos(ang),N=5
  const pos=[],ix=[]
  for(let j=0;j<=N;j++){
   const t=j/N,w=width*(.021+Math.sin(Math.PI*t)**.69)*(1.25-.5*t)
   const r=span*t+.021
   const h=y+rise*(1-(1-t)**1.66)-fall*t**2.65
   for(let a=-1;a<=1;a++){
    const off=a*w
    pos.push(x+u*r-v*off,h+Math.abs(off)*.39+lift*off*t,z+v*r+u*off)
   }
   if(j)for(let k=0;k<2;k++){
    const a=j*3+k,b=a-3
    ix.push(b,b+1,a,b+1,a+1,a)
   }
  }
  const g=new T.BufferGeometry
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  g.setIndex(ix);g.computeVertexNormals()
  this.add(g,c)
 }
}
const glaze=[0x35552d,0x47743a,0x6a7d38,0x718738,0x445f2d,0x334e26,0x4d6529]
const clay=0xb05738,soil=0x392e23,gold=0xe8b156,iron=0x393837,amber=0xdf9830,wood=0x82512d,maroon=0x6f2820
function inLeaves(m,x,y,z,k,scale=1,sun=false){
 const r=variant('leaves-'+k),q=11+(k%4)
 for(let i=0;i<q;i++){
  const angle=2.403*i+r(76,i)*.19
  const h=i/(q-1),mag=scale*(.722+.423*r(i,9))
  const color=glaze[Math.floor(r(10,i)*glaze.length)]
  m.leaf(x,y,z,angle,(.302-.188*h)*mag,(.032+.049*r(18,i))*mag,(.326+.332*h)*mag,(.282-.269*h)*mag,color,r(4,i)*2.714-1.357)
 }
 if(sun)for(let i=0;i<4;i++){
  const a=i*2.34,u=cos(a)*.168*scale,v=sin(a)*.168*scale
  const f=y+(.441+r(i,1)*.21)*scale
  m.stick([x,y,z],[x+u,f,z+v],.005*scale,0x709232,.003,4)
  for(let j=0;j<6;j++){
   const ang=j*TAU/6
   m.ball(x+u+.03*cos(ang)*scale,f+.012*scale,z+v+.03*sin(ang)*scale,.027*scale,.023*scale,.026*scale,0xcd4831,5)
  }
  m.ball(x+u,f+.032*scale,z+v,.019*scale,.024*scale,.018*scale,amber,5)
 }
}
function shrub(m,dark){
 const r=variant(dark?'jade':'tea')
 const body=dark?0x384e46:clay
 m.spin(0,-.018,0,[[0,0],[.135,0],[.148,.031],[.182,.078],[.206,.315],[.218,.334],[.224,.368],[.196,.369],[.193,.329]],body,18)
 for(const h of [.124,.281])m.spin(0,h,0,[[.184+h*.059,0],[.188+h*.059,.004],[.184+h*.059,.017]],dark?0x869790:0xb96b42,18)
 m.spin(0,.309,0,[[.203,0],[0,.009]],soil,16)
 if(!dark){inLeaves(m,0,.296,0,14,1.123,true);return}
 m.stick([0,.294,0],[.04,1.12,-.062],.029,0x716350,.008,7)
 for(let j=0;j<8;j++){
  const theta=2.39923*j,f=.55+j*.081,k=(1.06-j*.071)*(.296+.081*r(13,j))
  const x=sin(theta)*k,z=cos(theta)*k
  m.stick([.011,f-.164,-.014],[x,f+.078,z],.012,0x635639,.004,5)
  for(let a=0;a<6;a++){
   m.leaf(x*.84,f+.056,z*.84,theta+2.341*a,.106+.062*r(j,a),.027+.023*r(j,4,a),.023+.156*r(71,j,a),.061,glaze[(a+j*3)%7],1.142-.398*a)
  }
 }
}
function lantern(m){
 const ruby=0xe4311f
 m.stick([0,-.013,0],[0,-.129,0],.008,0x372820)
 m.spin(0,-.153,0,[[.086,0],[.084,.047],[.066,.058],[0,.058]],gold,18,.497)
 const pairs=Array.from({length:14},(_,i)=>{
  const t=(i/13-.5)*Math.PI*.861
  return [.23*Math.cos(t)**.741,.232*Math.sin(t)]
 })
 m.spin(0,-.376,0,pairs,ruby,30,1.126)
 for(let i=0;i<12;i++){
  let a=TAU*i/12,prev
  for(let j=0;j<14;j+=2){
   const [r,h]=pairs[j]
   const q=[(r+.004)*sin(a),h-.376,(r+.004)*cos(a)]
   if(prev)m.stick(prev,q,.0028,0xb15422,.003,4,.355)
   prev=q
  }
 }
 for(let j=2;j<12;j+=2){
  let [r,h]=pairs[j]
  m.spin(0,-.376,0,[[r+.001,h-.004],[r+.002,h+.004]],0xc72719,24,.711)
 }
 m.spin(0,-.644,0,[[0,0],[.069,0],[.089,.022],[.084,.047],[0,.047]],gold,16,.592)
 m.stick([0,-.654,0],[0,-.717,0],.007,amber)
 m.ball(0,-.677,0,.033,.047,.033,maroon,8)
 m.spin(0,-.865,0,[[.054,0],[.022,.132],[.028,.164],[0,.164]],0xc1391d,12,.194)
 m.spin(0,-.729,0,[[.028,0],[.033,.017],[.027,.03]],gold,12,.28)
}
function chaguan(m){
 const bamboo=0xc59458,twig=0x91623d,cane=0xae7944
 for(const x of [-1,1])for(const z of [-1,1]){
  m.stick([x*.237,0,z*.225],[x*.201,.478,z*.189],.021,bamboo,.021)
  m.stick([x*.203,.208,z*.201],[-x*.203,.208,z*.201],.014,cane,.014)
  if(z<0)m.stick([x*.202,.463,-.189],[x*.226,.839,-.303],.024,cane,.022)
  else m.stick([x*.211,.431,.149],[x*.221,.616,.149],.018,cane,.018)
 }
 for(let k=0;k<11;k++){
  const f=(k-5)*.036
  m.box(f,.427,0,.035,.022,.407,k%3?bamboo:cane)
  m.box(f,.678,-.257,.031,.292,.024,k%3?cane:twig,0,-.281)
 }
 for(const s of [-1,1]){
  m.stick([s*.21,.227,-.21],[s*.21,.227,.21],.016,cane)
  m.stick([s*.211,.429,-.207],[s*.211,.429,.207],.027,cane)
  m.stick([s*.214,.614,-.237],[s*.214,.614,.19],.025,bamboo)
 }
 for(const [y,z] of [[.417,.208],[.437,-.214],[.838,-.299],[.557,-.229]])m.stick([-.227,y,z],[.227,y,z],.024,twig)
}
function teabowl(m,x,y,z){
 const enamel=0xede6d5,cobalt=0x305076
 m.spin(x,y,z,[[.034,0],[.083,.013],[.083,.022],[.035,.022],[.072,.095],[.066,.101],[.056,.089],[0,.076]],enamel,14)
 m.spin(x,y,z,[[.07,.088],[.072,.094]],cobalt,14)
 m.spin(x,y,z,[[.063,.092],[.047,.109],[.016,.116],[.023,.137],[0,.137]],enamel,14)
 m.spin(x,y,z,[[.018,.123],[.023,.136]],cobalt,10)
}
function table(m){
 const chestnut=0x6b4831,dark=0x493226
 for(const s of [-1,1])for(const t of [-1,1]){
  m.stick([s*.274,.01,t*.241],[s*.219,.722,t*.211],.027,dark,.029)
  m.stick([s*.232,.406,t*.226],[s*.232,.406,-t*.226],.019,chestnut)
 }
 m.spin(0,.699,0,[[0,0],[.418,0],[.438,.011],[.438,.063],[.424,.072],[0,.072]],wood,24)
 m.spin(0,.732,0,[[.439,0],[.439,.009]],chestnut,24)
 m.spin(0,.77,-.18,[[.074,0],[.079,.018],[.068,.034],[0,.037]],0x909c8c,10)
}
function artwork(m){
 const oak=0x704223
 for(const z of [-1,1]){
  m.box(0,.534,z*.119,.535,.846,.043,oak,0,-z*.212)
  m.box(0,.535,z*.147,.477,.747,.013,0x242c29,0,-z*.212)
  for(let k=0;k<7;k++){
   const y=.622-k*.053
   m.box(-.068,y,z*(.164-(y-.534)*.215),.217+k%3*.034,.012,.006,0xc3c5a9,0,-z*.212)
   m.box(.156,y,z*(.164-(y-.534)*.215),.062,.012,.006,0xc3c5a9,0,-z*.212)
  }
  for(const s of [-1,1])m.box(s*.261,.481,z*.143,.042,.972,.044,oak,0,-z*.212)
 }
 m.stick([-.296,.951,0],[.296,.951,0],.031,oak)
}
export function fitting(label){
 const m=new Mold()
 switch(label){
  case 'fanGuard':{
   // A single indexed fitting is instanced on the nearest residential
   // condensers. Its rim touches the same fan circle as the box shader.
   const wire=0x9e9f97,paint=0xcacac1
   m.stick([0,0,-.004],[0,0,.038],.044,wire,.043,12)
   m.stick([0,0,.034],[0,0,.049],.032,paint,.031,12)
   for(const [r,z,d] of [[.245,.006,.013],[.172,.023,.0048],[.096,.031,.0048]]){
    m.add(new T.TorusGeometry(r,d,5,24).translate(0,0,z),paint)
   }
   for(let j=0;j<10;j++){
    const a=j*TAU/10
    m.stick([.038*cos(a),.038*sin(a),.034],[.245*cos(a),.245*sin(a),.012],.0047,wire,.0042,5)
   }
   break
  }
  case 'ivy':falling(m,73,0xdee2a2);break
  case 'verbena':falling(m,41,0xe67371);break
  case 'jadevine':falling(m,96,0xf2b342);break
  case 'canopy':for(let i=0;i<4;i++)inLeaves(m,(i-1.5)*.247,0,.024*(i%2-.5),i+4,.75+(i%2)*.26,i===0);break
  case 'terracotta':shrub(m,false);break
  case 'jade':shrub(m,true);break
  case 'cycad':cycad(m);break
  case 'orchid':orchid(m);break
  case 'linen':linen(m,0);break
  case 'wash':linen(m,1);break
  case 'long':linen(m,2);break
  case 'washblue':linen(m,3);break
  case 'drape':linen(m,4);break
  case 'drip':linen(m,5);break
  case 'washgrey':linen(m,6);break
  case 'tunic':linen(m,7);break
  case 'vase':vase(m);break
  case 'crimson':lantern(m);break
  case 'chair':chaguan(m);break
  case 'teatable':table(m);break
  case 'teabowl':teabowl(m,0,0,0);break
  case 'chalk':artwork(m);break
  default:throw new Error('无效陈设 '+label)
 }
 return m.mesh()
}
export function mountAlong(e,mark){
 if(!mark?.prop)return null
 return (x,y,z,label,scale=1,theta=0)=>{
  const u=e.ux,v=e.uz
  const a=e.sx+u*x-v*z,b=e.sz+v*x+u*z
  const co=u*cos(theta)-v*sin(theta),si=v*cos(theta)+u*sin(theta)
  mark.prop(a,y,b,co,si,label,scale)
  // Keep each bowl as its own instance so it can be picked up and put
  // down again. Use the same transform in both the scene and GLB export.
  if(label==='teatable')for(const [f,s] of [[-.187,.106],[.24,.035]]){
   mark.prop(a+scale*(co*f-si*s),y+.771*scale,b+scale*(si*f+co*s),co,si,'teabowl',scale)
  }
 }
}


function cycad(m){
 const body=0x987458
 for(const h of [.032,.261])m.spin(0,h,0,[[.174,0],[.182,.006],[.182,.032],[.162,.036]],0xbd9d74,14)
 m.spin(0,-.008,0,[[0,0],[.144,0],[.165,.025],[.172,.106],[.186,.233],[.187,.272],[.158,.271]],body,16)
 m.spin(0,.239,0,[[.173,0],[0,.009]],soil,14)
 m.stick([0,.232,0],[0,.481,0],.05,0x593e22,.037,7)
 for(let i=0;i<18;i++){
  const a=2.4*i
  m.leaf(0,.337+i*.008,a===0?0:.005,a,.445-.017*i,.032+i*.0006,.362+.016*i,.481-.023*i,glaze[(i*3+4)%glaze.length],.156)
 }
}
function orchid(m){
 m.spin(0,0,0,[[0,0],[.086,0],[.109,.03],[.142,.208],[.145,.25],[.117,.245]],0xaeae9f,13)
 m.spin(0,.175,0,[[.139,0],[.15,.013],[.149,.022],[.129,.022]],0x5e7666,13)
 m.spin(0,.217,0,[[.13,0],[0,.003]],soil,12)
 for(let i=0;i<15;i++)m.leaf(0,.224,0,2.416*i,.073+.012*i,.015,.248+i*.013,.021*i,glaze[(i+1)%7],.256)
 for(let i=0;i<4;i++){
  const a=i*2.343,x=.106*cos(a),z=.106*sin(a),top=.635+.029*i
  m.stick([0,.221,0],[x,top,z],.006,0x547632,.004,4)
  for(let j=0;j<4;j++)m.ball(x+.02*cos(j*1.57),top-.02+.014*j,z+.02*sin(j*1.57),.021,.023,.015,j%2?0xf3afab:0xd97587,5)
 }
}
function vase(m){
 m.spin(0,0,0,[[0,0],[.143,0],[.15,.03],[.211,.142],[.24,.301],[.211,.382],[.145,.445],[.133,.482],[.161,.498],[.161,.526],[.131,.526],[.12,.462]],0x966b43,18)
 for(const h of [.339,.366])m.spin(0,h,0,[[.226-(h-.339)*.28,0],[.231-(h-.339)*.29,.009],[.222-(h-.339)*.26,.017]],0xb7956b,16)
 m.spin(0,.46,0,[[.136,0],[0,.011]],soil,12)
 inLeaves(m,0,.458,0,18,.99,true)
}
// Cloth panels folded over a rail. Both falls share the same curved spine.
function linen(m,kind){
 const fabric=[
  [0xd6d1c1,0x687784,0xad7771],[0x98b4cc,0xe9e2d8,0x395678,0xbc927c],
  [0x898e89,0x344051],[0x48647b,0x2b3a49,0x838e9d],[0xc3b6aa],
  [0x5e5351,0x888c78,0x969797,0x554851],[0xe7d9c5,0xcac5ba],[0x7f4e4d,0xd7ab84,0xa5847e]
 ][kind]
 const z=0,a=0x838686
 m.stick([-.85,0,z],[.85,0,z],.015,a,.015,6)
 for(const x of [-.781,.781]){
  m.stick([x,0,z],[x,.341,z],.012,a,.012,6)
  m.stick([x,.332,z-.064],[x,.332,z+.064],.024,0x655953,.024,6)
 }
 const rand=variant('cloth'+kind)
 for(let k=0;k<fabric.length;k++){
  const pitch=1.412/fabric.length
  const mid=pitch*(k+.5-fabric.length*.5)+rand(k)*.043
  const length=kind===4?.887:(kind===2?.551:.295)+.477*rand(19,k)
  const w=pitch*(.638+.233*rand(2,k))
  const g=new T.BufferGeometry(),pos=[],ix=[]
  const cols=kind===4?24:8,rows=10
  for(let i=0;i<=rows;i++){
   const t=2*i/rows-1
   const drop=Math.abs(t)*(length+(t<0?-.142:.099))
   for(let j=0;j<=cols;j++){
    const s=j/cols-.5
    const x=mid+s*w+.019*t*t
    const h=.024-drop+.042*s*s+.025*s*t
    const d=Math.sign(t)*(.036+.012*Math.abs(t))+(.013+.025*t*t)*sin(s*(kind===4?43.:15.)+k*.827+kind)
    pos.push(x,h,d)
    if(i&&j){
     const c=i*(cols+1)+j,p=c-cols-1
     ix.push(p-1,c-1,c,p-1,c,p)
    }
   }
  }
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(ix);g.computeVertexNormals()
  m.add(g,fabric[k])
  for(let j of [-1,1])m.box(mid+j*w*.359,.014,0,.02,.073,.031,j===1?0xf5cf84:0x90a3a7)
 }
}


function falling(m,k,color){
 const r=variant('cascade-'+k)
 const pattern=k%2===0?[0x71813d,0x476c2f,0x728d54,0x5a7b35]:[0x345139,0x408053,0x569173,0x578654]
 for(let j=0;j<6;j++){
  let x=(j-2.5)*.175+.031*(r(j)-.5)
  const z=-.025+.108*r(j,32),f=.17+.382*r(14,j),n=j%2===1?7:5
  for(let i=0;i<n;i++){
   let c=pattern[Math.floor(r(i,j,37)*pattern.length)]
   const drop=(i+1)%4===0||i===1
   const a=drop?.941+r(i,j)*1.17:r(i,j,122)*6.28
   m.leaf(x,-.035,z,a,.184+.045*r(4,j),.078+r(18,i)*.022,.192+.194*r(7,i,j),drop?f+.126:r(5,i,j)*.21,c,.596-r(8,i))
  }
  if(j%2===1||r(15,j)>.6){
   const h=.222+r(41,j)*.112,a=.139+r(51,j)*.058
   m.stick([x,0,z],[x,h,a],.012,0x4e6e33,.007,4)
   for(let q=0;q<3;q++)m.ball(x+.046*cos(q*2.094),h+.018*sin(q),a+.029*sin(q*2.094),.034,.032,.032,color,4)
  }
  // Three leaves grow from each hanging runner, with height variation.
  if(r(711,j)<.667){
   m.stick([x,.087,z+.123],[x+.038,-f,.273],.011,0x406235,.005,4)
   for(let i=1;i<5;i++){
    const c=pattern[(i+j)%4]
    m.leaf(x+.011*i,.042-f*.211*i,.236+.012*i,i%2===1?.393:2.54,.117,.056,.068,.154,c,.29)
   }
  }
 }
}
