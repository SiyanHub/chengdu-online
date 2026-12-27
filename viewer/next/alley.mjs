/* Courtyard fittings seen in Chengdu. Locations and state of repair are generated.
   Local X follows the tangent of the wall, Z its outward normal. */
import {overlaps} from './storefront.mjs'
import {sampleWall} from './level.mjs'
const zinc=0x727777,dull=0x8c928d,umber=0x4d4236,iron=0x534b42,rust=0x765642
const awnings=[0x285885,0x36577c,0x737f7e,0x838683,0xb1a998,0x39597a,0x2c6871,0x7e827a]
const get=(list,x)=>list[Math.floor(x*list.length)%list.length]
export function ventedStair(at,q,y,D,fd,color,detailed,variant){
 const W=.613*D,H=fd*.783,c=y+.488*fd
 const n=Math.max(4,Math.round(W/.309)),m=Math.max(6,Math.round(H/.345)),w=W/n,h=H/m
 // A shadowed back wall and a matrix of recessed vents. The mesh replaces
 // a cheaper single surface near the viewer, leaving daylight between bars.
 at(q,c,.038,W+.048,H+.022,.106,color,detailed?46:45)
 if(detailed){
  for(let k=0;k<=m;k++)at(q,c-H/2+h*k,.142,W+.078,h*.306,.155,color,49)
  for(let k=0;k<=n;k++)at(q-W/2+w*k,c,.135,w*.307,H,.16,color,49)
  for(let t of [-1,1])at(q,c+t*H*.499,.159,W+.142,.095,.198,color,49)
 }
 at(q,y+fd*.978,.111,D*.768,.175,.259,variant,49)
}
export function rainhood(at,q,h,d,w,r,braced=true){
 const c=get(awnings,r),Y=h+.102,dip=Math.min(.216,d*.271)
 at(q,Y,.456*d,w,.064,d,c,47,0,-dip)
 at(q,Y-dip*.5-.066,d*.951,w+.017,.147,.047,c,47)
 at(q,Y-dip*.5-.013,d*.937,w+.058,.032,.087,0x6a757d,23)
 if(!braced)return
 for(const side of [-1,1]){
  const off=q+(w*.5-.176)*side
  at(off,Y-.047,.453*d,.034,.044,d,zinc,23,0,-dip)
  at(off,Y-.253,.373*d,.031,.033,d*.807,iron,23,0,.294)
  at(off,Y-.146,.061,.047,.546,.077,rust,23)
 }
}
export function cage(at,x,lo,hi,d,w,r0,near,ledge=0){
 const y=(lo+hi)*.5,top=hi+.039,H=hi-lo+.074
 const col=get([0x929896,0x717978,0x535655,0xa5aaa7,0x797971],r0)
 at(x,y,d,w,H,.035,col,48)
 if(!near)return
 for(let side of [-1,1]){
  at(x+side*w*.5,y,d*.54,.032,H,d*.965,col,48)
  at(x+side*w*.5,y,d,.038,H+.019,.055,iron,23)
  at(x,y+side*(H*.5-.015),d*.506,w+.083,.067,d+.041,side===1?dull:ledge||col,23)
 }
 for(const y1 of [lo+.312,top-.347])at(x,y1,d+.021,w,.033,.043,col,23)
}
// Post-installed racks, runoff and lines for the outdoor condenser. Scaled with
// the window. No increase to the footprint or floor/household count.
export function rack(at,x,y,w,h,sign,edge,c,connected=false){
 const d=.272
 for(const s of [-1,1]){
  const u=x+s*w*.367
  // Keep the diagonal above the rainhood on the storey below. Feet
  // contact the bracket even when the service line is outside its LOD.
  at(u,y-.092,.037,.058,.312,.103,c,23)
  at(u,y-(connected?.054:.037),d,.057,.075,.624,c,23)
  at(u,y-.156,.27,.047,.052,.417,c,23,0,.181)
 }
 if(connected)return
 const q=x+sign*(w*.5+.02),u=x+sign*(w*.5+.116)
 at(q,y+.174,.205,.077,.155,.158,dull,23)
 at(u,y+.125,.213,.15,.055,.053,0xcdba9f,23)
 at(u+sign*.052,y+.131,.129,.059,.078,.176,0xb8ad91,23)
 at(x+w*.461,y+h*.714,.488,.058,.046,.019,0x866842)
}
// A loose cable's sag is sampled as short chords in the wall plane.
// Supports bridge the small gap to the fascia at each end of a span.
function link(at,a,b,y,z,drop,thick,c,steps,rise=0){
 const w=(b-a)/steps
 const level=t=>y-4*drop*t*(1-t)+rise*t
 for(let k=0;k<steps;k++){
  const z0=level(k/steps),z1=level((k+1)/steps)
  at(a+(k+.5)*w,(z0+z1)*.5,z,w+.014,thick,thick,c,0,z1-z0)
 }
}
export function wiring(h,e,j,at,eye,prop,r,style){
 const p=h.porch,W=e.len,F=(h.top-h.base)/h.floors
 if(W<7||h.floors<2||F<2.52||h.foot>h.base+.31||e.vendors?.length||style===19)return
 const count=Math.max(1,Math.ceil(W/9.58))
 const N=Math.min(5,1+Math.floor(4.68*r(215,j)))
 const y=h.base+F-.146
 // Offset past the downpipes, staying below the first-floor sills.
 for(let k=0;k<=count;k++){
  const x=.32+k*(W-.64)/count
  if(p?.j===j&&Math.abs(x-p.x)<p.w*.54)continue
  at(x,y-.062,.169,.138,.252,.375,0x635f53,23)
  at(x,y-.046,.342,.283,.181,.09,0x534d43)
  if(r(87,j,k)>.68){
   at(x,y-.21,.183,.295,.391,.311,0xb2a389,49)
   at(x,y-.156,.346,.202,.077,.025,iron)
  }
 }
 for(let i=0;i<count;i++){
  const x=.32+i*(W-.64)/count,b=x+(W-.64)/count
  const dist=eye?Math.hypot(e.sx+(x+b)*.5*e.ux-eye.x,e.sz+(x+b)*.5*e.uz-eye.z,y-eye.y):0
  if(dist>46)continue
  for(let a=0;a<(dist>28?1:N);a++){
   const color=get([0x49453b,0x2b2a2b,0x373636,0x463832,0x615a58],r(a+91,j))
   const z=.312+a*.024
   const lift=p?.j===j&&b>=p.x-p.w*.627&&x<=p.x+p.w*.627
   link(at,x,b,y+.041-.031*a,z,(lift?.069:.128)+r(3112+a,j,i)*(lift?.113:.273),a?.022:.04,color,dist>22?4:8)
  }
 }
 if(p?.j===j&&p.clear>1.486&&prop){
  const edge=Math.min(p.x,W-p.x),dir=r(9835,j)>.48?-1:1
  for(let side of [dir,-dir]){
   let d=p.w*.5+1.068
   for(let b=0;b<6;b++){
    if(r(919+side,j,b)<.45)continue
    d+=.462+.43*r(737,b,j)
    const x=p.x+side*d
    if(d>edge-.52||d>p.w*.5+5.9||overlaps(e,x,.499))break
    const l=.446+.201*r(71,b,side),ground=sampleWall(h,e,x,l)
    const setting=get(['terracotta','cycad','orchid','vase','jade'],r(669,b,j))
    if(Math.abs(ground-h.base)<.723)prop(x,ground+.011,l,setting,.648+.384*r(18348+side,b,j),r(97,b)*5.1)
   }
  }
 }
}
export function personal(at,prop,r,k,f,j,m,y,fd,w,ext,vintage,shade,force=false){
 if(!prop)return
 const a=r(182+k,f,j),z=Math.max(.293,ext-.342)
 if(a>(vintage?.37:.63)||force){
  const s=r(1743+k,f,j)>.5?1:-1
  const x=m+s*(.41*w-.428)
  if(a>.828||force){
   at(x,y+.407,z,.668,.412,.381,force?0xe0d8c4:0x905d43,49)
   at(x,y+.612,z,.695,.061,.413,0xb79476,49)
   prop(x,y+.616,z,'canopy',.717)
  }else prop(x,y+.186,z,get(['jade','orchid','cycad','terracotta'],r(37+k,f,j)),.613+r(1934+k,f,j)*.453,r(71,k,f)*3.43)
 }
 if(!shade&&w>1.44&&ext>.641&&fd>=2.51&&r(4413+k,f,j)<(vintage?.281:.106)){
  const s=Math.min((w-.206)/1.737,fd*.415,.878+.178*r(347+k,f,j))
  const stack=get(['wash','linen','long','washblue','drape','drip','washgrey','tunic'],r(7393+k,f,j))
  const spread=Math.max(0,Math.min(.92,w*.5-.914*s))
  prop(m+spread*(1.92*r(2113+k,f,j)-.96),y+fd-.039-.34*s,ext-.169-.326*r(83+k,f,j),stack,s)
 }
}
