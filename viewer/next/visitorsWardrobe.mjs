// Extend the existing two-weight street rig in its bind pose. All gear
// belongs to the same indexed body, including at the far LOD. Joint 15 is
// a spare accessory transform for these cuts (none use the luggage rig).
import {body,outfit} from './walkersBody.mjs'
const {PI,sin,cos}=Math
const skin=0,hair=1,coat=2,trim=3,shirt=4,denim=5,white=7,bag=8,ink=9,metal=10,lip=11,gear=15
export const roles=['摄影客','逛街客','摊主','纳凉客','','采购客','聊天客']
const cuts=[0,1,3,3,0,1,2]
const silk=[0xab453e,0x2f6e68,0x8a4231,0xb57939,0x3b5775,0xb3745b]
const paper=[0xf5cb92,0xe9dcbc,0xe2d5be,0xd9ac78]
export function wardrobe(id,kind){
 const colors=outfit(id,cuts[kind])
 const dy=(i,c)=>colors[i].setHex(c)
 if(kind===2){
  dy(hair,0x262025);dy(shirt,0xe6dbbb);dy(coat,0xe6ceaa)
  dy(bag,silk[id%6]);dy(trim,0x382c2a);dy(metal,0xba883f);dy(lip,0xbd3325)
 }
 if(kind===3){dy(bag,paper[id%4]);dy(trim,silk[id%6]);dy(metal,0x866242)}
 if(kind===5){dy(bag,silk[id%6]);dy(shirt,paper[id%4])}
 if(kind===0){dy(metal,0x9ba5a6);dy(denim,0x313940)}
 if(kind===6){dy(bag,0x84644b);dy(trim,silk[id%6])}
 return colors
}
function roundRect(t,c,x,y,z,w,h,d,r){
 // Chamfered profile, e.g. the leather camera cover and phone.
 const a=w*.5,b=h*.5
 const ring=[[-a+r,b],[a-r,b],[a,b-r],[a,-b+r],[a-r,-b],[-a+r,-b],[-a,-b+r],[-a,b-r]]
 const loop=k=>ring.map(([u,v])=>[x+u,y+v,z+k*d])
 const front=loop(.5),back=loop(-.5)
 t.panel(c,gear,front.slice().reverse());t.panel(c,gear,back)
 for(let i=0;i<8;i++){
  const j=(i+1)%8
  t.panel(c,gear,[back[i],front[i],front[j],back[j]],i%2?.83:.95)
 }
}
function portrait(t,style){
 // Change the profile itself: jawline, cheek volume, eye spacing,
 // nose and haircut. Keep every detail rigidly attached to the head.
 const w=[1.03,.927,1.064,1,.98,.955,1.052][style]
 const h=[1.02,1.01,.98,1.016,1,.997,1.023][style]
 for(let i=0;i<t.shade.length;i++){
  const joint=t.skin[i*4],dye=t.skin[i*4+3]
  const y=t.pos[i*3+1],z=t.pos[i*3+2]
  // Fit the waist inside the longer cardigan and apron. Remove only
  // bulk covered by the garment, leaving the knees and ankles alone.
  if(dye===denim&&y>.73&&(style===1||style===2||style===5)){
   const f=.92-.137*Math.min(1,(y-.73)/.12)
   t.pos[i*3]*=f;t.pos[i*3+2]*=f
  }
  if((joint===8||joint===14)&&y<.754&&dye===skin){
   const contact=(style===1||style===2)?-.007:-.023
   t.pos[i*3+2]+=contact*((.754-y)/.069)**2
  }
  if(joint!==2)continue
  const taper=style===1||style===5?1-.073*Math.min(1,Math.max(0,(1.558-y)*15)):1
  t.pos[i*3]*=w*taper
  t.pos[i*3+1]=1.52+(y-1.52)*h
  if(style===2||style===3)t.pos[i*3+2]=z*1.043
  if(dye===hair&&y>1.613&&(style===2||style===5)){
   t.pos[i*3]*=.798;t.pos[i*3+2]*=.731
   t.pos[i*3+1]=1.631+(y-1.632)*.71
  }
 }
 if(style===2){
  // Tied baker's cap.
  t.tube(bag,2,[[1.613,0,-.011,.109,.121,.77],[1.658,0,-.009,.113,.119],[1.724,0,-.022,.096,.097],[1.737,0,-.03,.056,.062]],t.far?6:14)
  t.tube(trim,2,[[1.618,0,-.011,.11,.122],[1.633,0,-.011,.113,.122]],t.far?6:14)
  if(!t.far){
   t.oval(metal,2,0,1.668,.108,.015,.014,.004)
   t.oval(bag,2,.049,1.635,-.128,.035,.025,.021)
  }
 }
 if(style===5){
  // Soft brim sun hat with a plain band.
  t.tube(shirt,2,[[1.625,0,0,.153,.161,.78],[1.641,0,0,.15,.159],[1.658,0,0,.104,.108],
    [1.734,0,-.009,.093,.101],[1.749,0,-.009,.063,.084]],t.far?7:17)
  if(!t.far)t.tube(bag,2,[[1.651,0,0,.108,.113],[1.675,0,-.004,.104,.111]],17)
 }
 if(t.far)return
 for(const s of [-1,1]){
  if(style===1||style===5){
   t.oval(metal,2,.093*s,1.542,.022,.005,.021,.006,6)
   t.oval(white,2,.093*s,1.523,.022,.008,.008,.007,6)
   t.line(hair,2,[[s*.067,1.673,.071],[s*.084,1.6,.06],[s*.086,1.559,.047],[s*.076,1.487,.064]],.007,.004)
   t.line(ink,2,[[s*.017,1.591,.096],[s*.034,1.594,.097],[s*.052,1.592,.087]],.0019,.0013)
  }else if(style===3){
   for(const j of [0,1])t.line(skin,2,[[.043*s,1.572-j*.005,.091],[.062*s,1.569-j*.005,.074]],.0017)
  }
 }
 if(style===6){
  for(const s of [-1,1])t.oval(ink,2,.041*s,1.585,.098,.034,.018,.009,7)
  t.line(metal,2,[[-.091,1.572,0],[-.075,1.595,.094],[.075,1.595,.094],[.091,1.572,0]],.0038)
 }
}
function camera(t){
 roundRect(t,ink,0,0,0,.158,.086,.061,.014)
 roundRect(t,metal,-.011,.037,.002,.076,.031,.059,.006)
 roundRect(t,ink,0,.046,-.023,.033,.02,.033,.005)
 // Lens assembly is coaxial with +Z, the head's viewing direction.
 const n=t.far?6:13
 function loop(r,z){return Array.from({length:n},(_,i)=>[.014+r*cos(2*PI*i/n),r*sin(2*PI*i/n),z])}
 let row=loop(.037,.025)
 for(const [r,d,c]of [[.037,.073,ink],[.039,.086,metal],[.035,.095,ink],[.029,.092,denim]]){
  const next=loop(r,d)
  for(let i=0;i<n;i++){
   const j=(i+1)%n
   t.panel(c,gear,[row[i],row[j],next[j],next[i]])
  }
  row=next
 }
 t.panel(denim,gear,row)
 if(!t.far){
  t.oval(white,gear,.022,.011,.093,.008,.004,.002)
  t.tube(lip,gear,[[.042,-.061,0,.011,.011],[.05,-.061,0,.011,.011]],8)
  roundRect(t,metal,0,.001,-.031,.099,.057,.003,.004)
  roundRect(t,denim,0,.001,-.033,.092,.05,.003,.004)
 }
}
function phone(t){
 roundRect(t,metal,0,0,0,.078,.155,.013,.007)
 if(t.far)return
 roundRect(t,ink,0,0,-.006,.075,.149,.004,.004)
 roundRect(t,shirt,0,0,-.009,.068,.137,.002,.004)
 roundRect(t,ink,.019,.049,.007,.031,.04,.005,.004)
 for(const h of [.04,.056])t.oval(denim,gear,.021,h,.011,.007,.007,.003,6)
 for(let i=0;i<3;i++)roundRect(t,i===1?coat:trim,i===1?.009:-.009,.043-.033*i,-.011,.041,.018,.001,.002)
}
function vendor(t){
 // Apron, crossed straps and folded patch pocket. These people stand
 // by counters. The bottom of the apron stays above the knees.
 t.tube(bag,0,[[.649,0,.006,.216,.176,.79],[.897,0,.006,.21,.151],[1.037,0,.011,.195,.134]],t.far?7:14)
 t.tube(bag,1,[[1.02,0,.009,.182,.13,.84],[1.263,0,.012,.189,.134],[1.346,0,.01,.173,.127]],t.far?6:13)
 for(const s of [-1,1]){
  t.line(bag,1,[[.093*s,1.449,-.023],[.106*s,1.43,.071],[.112*s,1.331,.124]],.02,.013)
  t.oval(metal,1,.106*s,1.319,.125,.009,.01,.006,5)
 }
 for(const s of [-1,1]){
  t.panel(trim,0,[[0,.773,.192],[.102*s,.773,.164],[.102*s,.921,.15],[0,.922,.176]])
  t.line(shirt,0,[[.102*s,.923,.152],[0,.923,.176]],.005)
 }
 t.tube(metal,gear,[[-.026,0,0,.112,.105,.69],[0,0,0,.164,.135],[.022,0,0,.166,.139]],t.far?7:16)
 t.tube(trim,gear,[[.003,0,0,.166,.14],[.014,0,0,.168,.141]],t.far?7:16)
 // Candy skewers with a short exposed handle on an oval bamboo tray.
 for(let i=-1;i<=1;i++){
  const x=i*.064
  for(let j=0;j<3;j++)t.oval(i===0?shirt:lip,gear,x,.041,-.06+j*.051,.026,.025,.026,t.far?4:8)
  t.line(shirt,gear,[[x,.039,-.085],[x,.039,.149]],.003)
 }
}
function fan(t){
 // Pleats folded alternately toward and away from the viewer.
 const n=t.far?8:16
 const pt=(k,r)=>{const a=(k/n-.5)*1.98;return [r*sin(a),r*cos(a),(k%2?1:-1)*r*.019]}
 for(let i=0;i<n;i++){
  for(const [a,b,c] of [[.045,.108,metal],[.105,.254,bag],[.254,.265,trim],[.265,.283,bag]]){
   t.panel(c,gear,[pt(i,a),pt(i+1,a),pt(i+1,b),pt(i,b)],i%2?.83:1.08)
  }
  if(!t.far&&i%2===0)t.line(metal,gear,[[0,0,0],pt(i,.275)],.003)
 }
 t.line(trim,gear,[[0,-.015,0],pt(n,.284)],.006)
 t.line(trim,gear,[[0,-.015,0],pt(0,.284)],.006)
 t.oval(metal,gear,0,0,0,.016,.016,.012,6)
}
function shopper(t){
 for(const s of [-1,1]){
  t.line(trim,gear,[[-.073,-.13,.046*s],[-.043,-.014,.018*s],[0,0,0],[.043,-.014,.018*s],[.073,-.13,.046*s]],.006)
 }
 roundRect(t,shirt,0,-.229,0,.223,.233,.132,.016)
 roundRect(t,bag,0,-.311,0,.226,.069,.133,.012)
 if(!t.far){
  roundRect(t,trim,0,-.127,0,.23,.014,.136,.006)
  for(const s of [-1,1]){
   t.oval(bag,gear,0,-.213,s*.065,.042,.042,.005,11)
   t.oval(shirt,gear,.008,-.205,s*.069,.027,.027,.004,9)
  }
 }else t.tube(trim,gear,[[-.126,0,0,.01,.011],[.009,0,0,.009,.011]],4)
}
function talk(t){
 // Soft patterned scarf and rolled sleeve piping.
 t.tube(shirt,1,[[1.358,0,-.002,.153,.116],[1.42,0,-.006,.158,.112],
   [1.48,0,-.017,.1,.094]],t.far?6:12)
 t.panel(trim,1,[[-.09,1.42,.097],[-.021,1.145,.134],[.029,1.149,.137],[-.03,1.413,.124]])
 for(let j=0;j<4;j++)t.line(shirt,1,[[-.022+.014*j,1.147,.136],[-.02+.014*j,1.12,.132]],.003)
}
const detail=[camera,phone,vendor,fan,null,shopper,talk]
export function visitorBody(style,far){
 const mesh=body(cuts[style],far,t=>{
  portrait(t,style)
  detail[style](t)
 })
 mesh.name='街巷 · '+roles[style]+(far?' 远景':' 近景')
 return mesh
}
