// Original interior for the playable low-floor bus. All fixed furnishings,
// seated passengers and overhead fittings share one geometry.
import {Parts} from './drivePieces.mjs'
const {sin,cos,PI}=Math
const warm=0xf4efe0,mist=0xb6c9c6,frame=0x31434b,deep=0x133b44,ink=0x172529
const honey=0xffbf4d,sea=0x18787e,mint=0x55bcb1,blue=0x3d6e86,red=0xd94f3a
const inside=4,lit=2
function oval(m,x,y,z,a,b,c,color){
 let last
 for(let i=0;i<7;i++){
  const t=(i/6-.5)*PI,r=Math.max(.07,cos(t))
  const row=Array.from({length:10},(_,j)=>{
   const u=j*PI*.2
   return [x+cos(u)*r*a,y+b*sin(t),z+sin(u)*r*c]
  })
  if(last)m.join(last,row,color,inside)
  else m.cap(row,color,inside)
  last=row
 }
 m.cap(last,color,inside)
}
function seated(m,x,z,lift,shirt,hair,skin,driver=false){
 const y=.892+lift,shoe=0x293239
 const p=(a,b,c)=>[x+a,y+b,z+c]
 oval(m,x,y+.307,z,.155,.327,.205,shirt)
 oval(m,x+.027,y+.721,z,.103,.138,.101,skin)
 oval(m,x+.007,y+.783,z,.117,.094,.111,hair)
 oval(m,x-.037,y+.72,z,.074,.119,.102,hair)
 oval(m,x+.119,y+.714,z,.02,.027,.018,skin)
 m.tube([p(0,.5,0),p(.023,.64,0)],.059,skin,inside)
 for(const sign of [-1,1]){
  const s=u=>u*sign
  oval(m,x+.122,y+.747,z+s(.042),.009,.009,.016,ink)
  oval(m,x+.015,y+.709,z+s(.102),.016,.03,.016,skin)
  const ankle=p(.334,-.363,s(.118))
  m.tube([p(.01,.071,s(.092)),p(.349,.064,s(.119)),ankle],.08,frame,inside,8)
  oval(m,x+.394,y-.392,z+s(.118),.116,.047,.07,shoe)
  const end=driver?p(.42,.38,s(.172)):p(.26,.175,s(.098))
  m.tube([p(.012,.489,s(.165)),p(.13,.222,s(.209)),end],.064,shirt,inside,8)
  oval(m,...end,.054,.039,.041,skin)
 }
}
export function interior(){
 const m=new Parts()
 const bar=(a,b,r=.021,c=honey)=>m.tube([a,b],r,c,inside,8)
 // Ceiling and ducting, linear lights and ventilation slots.
 m.box(0,2.731,0,8.265,.07,2.307,warm,inside)
 for(const s of [-1,1]){
  m.fascia(0,2.625,s*.954,8.18,.176,.426,.064,mist,inside)
  m.box(0,2.643,s*.579,7.844,.046,.176,frame,inside)
  for(let i=0;i<4;i++){
   m.box(-2.94+i*1.96,2.612,s*.579,1.749,.028,.116,0xfdf8de,lit)
   for(let j=0;j<5;j++)m.box(-3.338+i*1.928+j*.155,2.536,s*.879,.085,.011,.041,frame)
  }
  bar([-3.817,2.284,.414*s],[2.68,2.284,.414*s],.024)
  for(const x of [-3.51,-2.079,-.075,1.327,2.547]){
   bar([x,2.289,.414*s],[x,2.694,.414*s],.017,frame)
   bar([x,2.462,.419*s],[x,2.462,1.139*s],.017,mist)
  }
  for(let j=0;j<8;j++){
   const x=-3.24+j*.763,z=.414*s
   m.box(x,2.226,z,.04,.116,.023,frame,inside)
   m.tube([[x,2.179,z],[x-.078,2.056,z],[x+.078,2.056,z]],.015,honey,inside,7,true)
  }
 }
 for(const x of [-3.495,-1.724,-.447,2.607]){
  for(const s of [-1,1]){
   const z=.421*s
   bar([x,.444,z],[x,2.43,z],.024)
   m.fascia(x,1.404,z,.081,.154,.081,.04,frame,inside)
   m.fascia(x-.038,1.406,z,.015,.068,.057,.027,red,lit)
  }
 }
 // Nonslip gangway, door thresholds and grab rails.
 for(const s of [-1,1])m.box(-.378,.408,s*.299,7.316,.01,.029,mist,inside)
 for(const [x,w]of [[-1.085,1.18],[3.384,1.069]]){
  m.box(x,.408,1.063,w,.017,.19,honey)
  m.box(x,.414,.87,w,.015,.058,warm)
  for(const side of [-1,1]){
   const a=x+side*(w*.5+.02)
   bar([a,.41,1.061],[a,2.437,1.061],.023)
   bar([a,1.351,.568],[a,1.351,1.06])
  }
 }
 // Paired seats, including the raised deck over the rear axle.
 const seat=(x,z,h,c)=>{
  m.fascia(x-.044,.835+h,z,.412,.102,.405,.046,c,inside)
  m.fascia(x-.232,1.151+h,z,.098,.644,.416,.095,deep,inside,-.165)
  m.fascia(x-.183,1.168+h,z,.044,.543,.374,.084,c,inside,-.165)
  m.fascia(x-.218,1.369+h,z,.058,.127,.377,.054,mint,inside,-.165)
  m.tube([[x-.28,1.414+h,z-.106],[x-.303,1.526+h,z-.099],[x-.303,1.526+h,z+.099],[x-.28,1.414+h,z+.106]],.021,honey,inside)
  m.box(x-.039,.613+h*.5,z,.071,.427+h,.077,frame)
 }
 for(const s of [-1,1]){
  const rows=s===1?[-3.449,-2.466,.314,1.154,1.963]:[-3.449,-2.466,-1.52,-.632,.246,1.109,1.969]
  for(const x of rows){
   for(const z of [.582,.998])seat(x,z*s,x< -2.1||x>1.9?.169:0,x>0?sea:blue)
  }
 }
 for(let i=-2;i<=2;i++)seat(-3.823,i*.422,.17,sea)
 seated(m,-2.466,-.998,.169,0xa94d41,0x27211d,0xbd8163)
 seated(m,-2.466,.998,.169,0xe8b682,0x382c25,0xe0ac88)
 seated(m,-.632,-.998,0,0x446677,0x1e1818,0xd59772)
 // A steering column, fare reader and an unobstructed service door.
 m.fascia(3.859,1.064,-.493,.49,.331,1.163,.101,frame,inside)
 m.fascia(3.535,1.204,-.726,.187,.26,.561,.08,ink,inside)
 m.fascia(3.436,1.205,-.726,.024,.134,.391,.034,0x4aa893,lit)
 bar([3.672,.612,-.838],[3.329,1.279,-.838],.047,frame)
 const wheel=Array.from({length:24},(_,j)=>{
  const t=j*PI/12
  return [3.419+cos(t)*.085,1.314+cos(t)*.141,-.767+.186*sin(t)]
 })
 m.tube(wheel,.022,ink,inside,8,true)
 seat(3.001,-.767,.053,frame)
 seated(m,3.001,-.767,.053,0x4f87a7,0x201e1c,0xd69772,true)
 bar([2.754,.428,.129],[2.754,2.671,.129],.028,frame)
 m.fascia(2.754,1.28,.129,.128,.361,.242,.047,deep,inside)
 m.box(2.754,1.323,.256,.1,.112,.028,0x6ef4d6,lit)
 m.fascia(2.622,2.433,0,.093,.339,1.822,.064,ink)
 // Rear glazing and a back panel with an emergency handle.
 m.box(-4.069,.883,0,.095,.933,2.193,deep,inside)
 m.box(-4.013,1.34,0,.069,.058,.391,honey,inside)
 return m.geometry()
}
