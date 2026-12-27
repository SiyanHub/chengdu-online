/* Inferred, exterior-only details for ordinary housing. All dimensions are
 * in the existing wall frame (along, elevation, outward), in metres.
 * A view owns its budget. Do not mutate an already cached building or keep
 * state after the architecture batch is rebuilt. */
const cream=0xe2ddc9,light=0xdddcd3,zinc=0x808584,wood=0x835437,iron=0x46534f
const joinery=[0xded9c9,0xc3c4ba,0xb8c2bf,0xa2aca2,0x68817d,0x697a76]
const stain=[0xb47a4e,0x8e4f35,0x91765c,0xbb8261,0x9a6046]
const choice=(list,a)=>list[Math.min(list.length-1,Math.floor(list.length*a))]
export function dwellingView(eye,limit){
 const parts=Math.floor(limit*36/1000)
 const foliage=limit<80000?10:23
 return {x:eye.x,y:eye.y,z:eye.z,
  housing:{parts,foliage,initial:parts,initialPlants:foliage,guards:limit<80000?6:16,compact:limit<80000}}
}
// Reserve whole assemblies: a planter is never emitted without its supports.
export function allow(b,n,plants=0){
 if(!b||b.parts<n||b.foliage<plants)return false
 b.parts-=n
 b.foliage-=plants
 return true
}
export function regular(h){
 const k=h.kind
 return (h.mode===2||h.mode===3)&&!h.parent&&h.foot<h.base+.185&&
  (k==='residential'||k==='apartments'||k==='cbResidential'||k==='dormitory')&&
  (h.form===0||h.form===17)&&h.floors>=2&&h.height>5.74
}
// A mailbox may occupy a narrow pier between windows. Reject interval
// collisions with the actual bay pattern, the door, and public vendors.
export function mailboxPier(h,e,opening){
 if(!regular(h)||h.porch?.e!==e)return
 const {x,w}=h.porch,L=e.len,D=L/e.bays
 const obstacles=[[x-w*.5-.216,x+w*.5+.216]]
 for(const v of e.vendors||[])obstacles.push([v.x-v.w*.5-.28,v.x+v.w*.5+.28])
 for(let i=0;i<e.bays;i++){
  const s=opening(h,e,i)
  if(s.blank)continue
  const c=(i+.5)*D,a=s.shape*D+.148
  obstacles.push([c-a,c+a])
  if(!s.balcony&&((s.slot===s.period-1&&D>2.07)||i===0))obstacles.push([c-D*.452-.088,c-D*.452+.088])
 }
 obstacles.push([L-.258,L])
 obstacles.sort((a,b)=>a[0]-b[0])
 let start=.258,best,weight=Infinity
 for(const [a,b] of obstacles){
  const gap=a-start
  if(gap>.351){
   const width=Math.min(.782,gap-.053)
   const c=a<x?a-width*.5-.02:start+width*.5+.02
   const dist=Math.abs(c-x)
   const score=dist+(width<.546?1.42:0)
   if(dist<4.43&&score<weight){weight=score;best={x:c,width}}
  }
  start=Math.max(start,b)
 }
 return best||null
}
export function houseDetail(h,e,lod,eye){
 const b=eye?.housing
 if(!b||lod<4||!regular(h)||e.len<3.18||b.parts<4)return null
 const x=eye.x-e.sx,z=eye.z-e.sz
 const depth=z*e.ux-x*e.uz,along=x*e.ux+z*e.uz
 if(depth<.08)return null
 const delta=Math.hypot(depth,Math.max(0,along-e.len,-along))
 const vertical=Math.max(0,eye.y-h.top,h.foot-eye.y)
 const evidence=h.levels>0||h.src==='doc'||h.src==='osm'
 const near=(evidence?1.14:h.kind==='cbResidential'?.842:1)*(b.compact?.784:1)
 if(Math.hypot(delta,vertical)>38*near)return null
 return {b,delta,near,above:Math.abs(eye.y-h.top),along}
}
export function roofEdge(d,h,e,at,trim,old){
 const run=e.len-.062
 if(!d||run<3.15||Math.hypot(d.delta,d.above)>37*d.near||!allow(d.b,4))return
 const x=e.len*.5,top=h.top
 if(h.pitch){
  at(x,top-.136,.361,run,.175,.107,old?0x555655:iron,62)
  at(x,top-.039,.401,run+.017,.042,.096,zinc,62)
  at(x,top-.25,.25,run,.082,.092,light,61)
  at(x,top-.343,.108,run,.051,.248,trim,67)
 }else{
  at(x,top+.374,.034,run,.418,.086,trim,61)
  at(x,top+.543,.061,run,.046,.118,iron,62)
  at(x,top+.605,.064,run+.034,.043,.191,light,64)
  at(x,top-.312,.109,run,.082,.269,trim,61)
 }
}
// Place the grille over, not through, the existing analytic aperture.
// Widths and transom divisions are matched to windowSkin() in domestic.js.
export function casing(d,at,r,k,f,j,x,w,lo,hi,distance,count,old,ext,prop,caged,plant){
 const h=hi-lo
 if(w<.661||h<.564||distance>d.near*23.6)return
 const metric=distance/d.near
 const high=metric<15.6
 const n=2+(high?2+count:0)
 if(!allow(d.b,n))return
 const type=old?choice(joinery,r(29315+k,f,j)):zinc
 const t=old?.102:Math.min(.183,ext*.71)
 const y0=(lo+hi)*.5
 for(const s of [-1,1])at(x+s*(w*.5+.005),y0,.461*t,.076,h+.083,t+.022,type,62)
 if(!high)return
 at(x,lo+.025,t*.5,w-.011,.057,t+.018,type,62)
 at(x,hi-.019,t*.5,w-.011,.051,t+.013,type,62)
 at(x,lo+.781*h,t*.351,w-.023,.037,t*.767,type,62)
 for(let u=1;u<count;u++)at(x+w*(u/count-.5),y0,t*.334,.036,h-.037,t*.712,type,62)
 const leaf=w/count-.081,frameHeight=h*.781-.073
 // An outward-turning side-hung light with a hinge line on the jamb.
 // Grilles, planters and restricted apertures keep the casement closed.
 const opened=old&&!caged&&!plant&&leaf>.39&&frameHeight>.687&&
  metric<13.6&&r(635+k,j,f)<.322&&allow(d.b,7)
 if(opened){
  const s=r(255+k,j,f)>.5?1:-1
  const yaw=-s*(.174+.169*r(962+k,j,f))
  const u=Math.cos(yaw),v=Math.sin(yaw)
  const hinge=x+s*(w*.5-.027),middle=hinge-.5*s*leaf*u
  const cy=lo+.06+frameHeight*.5
  const z=.068-.5*s*leaf*v
  at(middle,cy,z,leaf-.021,frameHeight-.024,.027,0x789595,41,0,0,null,yaw)
  for(const side of [-1,1]){
   at(middle+side*.5*leaf*u,cy,z+side*.5*leaf*v,.048,frameHeight+.052,.061,type,62,0,0,null,yaw)
   at(middle,cy+side*frameHeight*.5,z,leaf+.025,.048,.059,type,62,0,0,null,yaw)
  }
  at(hinge-s*leaf*u,cy,z-.5*s*leaf*v+.035,.042,.174,.079,iron,62)
  at(hinge-s*(leaf-.057)*u,cy+.073,z-.5*s*leaf*v+.078,.163,.034,.044,type,62,0,0,null,yaw)
 }else if(metric<9.7&&!caged&&allow(d.b,2)){
  const side=r(51378+k,j,f)<.5?-1:1,p=x+(count===2?.037:.177*w)*side
  at(p,lo+.421*h,t*.767,.045,.144,.074,iron,62)
  at(p-side*.061,lo+.462*h,t*.966,.146,.03,.044,light,62)
 }
 if(!prop||caged||!plant||w<1.16||r(61909+k,f,j)>(f?.289:.441))return
 const pots=r(4176+k,f,j)>.569&&d.b.foliage>1
 if(!allow(d.b,8,pots?2:1))return
 const width=Math.min(w*.714,1.1)
 const m=x+(r(13518+k,j,f)-.5)*(w-width-.119),y=lo-.016,z=.19
 const c=choice(stain,r(13791+k,f,j))
 // The sill's front is 20 cm out. A tray reaches back to the wall.
 at(m,y-.028,z,width+.137,.068,.414,iron,62)
 if(pots){
  at(m,y+.116,z+.193,width+.108,.029,.029,iron,62)
  for(const s of [-1,1])at(m+s*(width*.5+.038),y+.056,z+.188,.031,.142,.036,iron,62)
  const scale=.586+.116*r(566+k,f,j)
  prop(m+width*.228,y+.007,z,'orchid',scale)
  prop(m-width*.228,y+.015,z,r(2022+k,j,f)>.384?'terracotta':'jade',scale*.83)
 }else{
  at(m,y+.102,z,width,.21,.297,c,61)
  at(m,y+.208,z,width+.035,.056,.333,wood,62)
  at(m,y+.236,z,width-.036,.012,.279,0x4a3626,61)
  prop(m,y+.239,z,'canopy',width*.698)
 }
 for(const s of [-1,1]){
  const q=m+s*width*.349
  at(q,y-.092,.182,.039,.062,.409,zinc,62)
  at(q,y-.187,.178,.033,.053,.401,iron,62,0,.207)
 }
}
// Metal edging, lintel, and planters are mounted on the actual returns.
// Do not occupy the clear space immediately in front of the portal.
export function balcony(d,at,r,k,f,j,x,y,w,fd,t,old,enclosed,distance,prop,clear){
 if(w<1.144||distance>22.6*d.near||t<.584||!allow(d.b,5))return
 const color=old?choice(joinery,r(12981+k,j,f)):zinc
 at(x,y-.029,t+.053,w+.232,.084,.089,color,61)
 for(const s of [-1,1]){
  at(x+s*(w*.5-.167),y-.105,t*.276,.127,.157,t*.572,color,61)
  at(x+s*(w*.5-.167),y-.206,t*.247,.119,.1,t*.52,color,61,0,.234)
 }
 if(distance<16.8*d.near&&enclosed&&fd>2.39){
  const a=y+1.011,b=y+fd-.067,n=Math.max(2,Math.floor((w-.072)*1.249+.5))
  if(allow(d.b,n+2)){
   for(let s=0;s<=n;s++)at(x+(w-.072)*(s/n-.5),(a+b)*.5,t+.019,.043,b-a,.079,color,62)
   at(x,y+.429+fd*.5+.293*(fd-.978),t+.019,w-.069,.04,.074,color,62)
  }
 }
 if(!prop||!clear||!old||w<1.823||!enclosed||r(6123+k,f,j)>.482||!allow(d.b,10,1))return
 const u=x+(r(1668+k,f,j)>.5?1:-1)*(w*.5-.725),lo=y+.747,z=t+.251
 at(u,lo,z,.997,.056,.444,iron,62)
 at(u,lo+.127,z,.891,.202,.319,choice(stain,r(27174+k,j,f)),61)
 at(u,lo+.215,z,.946,.053,.356,wood,62)
 at(u,lo+.242,z,.862,.012,.288,0x54412c,61)
 for(const s of [-1,1]){
  const o=u+s*.328
  at(o,lo-.198,t+.079,.038,.469,.076,iron,62)
  at(o,lo-.084,t+.259,.044,.116,.464,zinc,62)
  at(o,lo-.23,t+.219,.031,.043,.331,iron,62,0,.259)
 }
 prop(u,lo+.25,z,'canopy',.766)
}
// Back plate, feet, a returning service line, and an insulated riser.
export function machine(d,at,x,y,w,h,side,c,distance,prop){
 if(distance>d.near*25||!allow(d.b,9))return
 const m=x+side*(.5*w+.044),p=m+side*.12
 for(const s of [-1,1]){
  at(x+s*.367*w,y-.02,.276,.094,.052,.381,iron,62)
  at(x+s*.367*w,y-.139,.028,.133,.314,.075,c,62)
 }
 const rise=Math.min(1,h/.534)
 at(m,y+.187*rise,.262,.11,.084,.115,zinc,62)
 at((m+p)*.5,y+.253*rise,.266,.155,.047,.042,cream,62,0,side*.119*rise)
 at(p,y+.354*rise,.26,.046,.136*rise,.048,cream,62)
 at(p,y+.446*rise,.154,.046,.05,.268,cream,62,0,-.113*rise)
 at(p,y+.51*rise,.013,.093,.094,.09,c,62)
 if(prop&&distance<10.67*d.near&&d.b.guards>0&&Math.abs(w/h-1.431)<.135){
  prop(x-.137*w,y+.506*h,.482,'fanGuard',h/.581)
  d.b.guards--
 }
 if(distance>14*d.near||!allow(d.b,4))return true
 for(const s of [-1,1])at(x+s*(w*.5-.047),y+h*.893,.484,.036,.038,.021,zinc,62)
 at(x,y+h-.017,.488,w+.022,.045,.041,c,62)
 at(x,y+.02,.49,w-.003,.042,.039,c,62)
 return true
}
