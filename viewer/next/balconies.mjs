/* Estimated balconies of the residential blocks. Their profiles are governed
   by the same bay grid and the same floor elevations as the shell shader.
   Corner panels are yawed in world space, including in metric GLB exports. */
import {finishes} from './aptstyle.mjs'
import {personal} from './alley.mjs'
import {allow} from './dwelling.mjs'

const ash=0x696864,pewter=0xa2a4a2,ink=0x353e42,teal=0x93bac1
const shades=[0x45585a,0x56757d,0x355863,0x465c56,0x657c78]
// Plan of folded bays, including a true polygonal bow for Jinjiang City Garden.
// Each endpoint is expressed relative to the centre and the unadorned wall.
function profile(code,w,depth,lod){
 if(code===19&&lod>1){
  const over=Math.min(w*.18,.516)
  return [[-w*.5,.314],[-w*.5+over,depth],[w*.5-over,depth],[w*.5,.314]]
 }
 const n=code===21?(lod>3?7:lod>2?5:lod>1?3:1):1
 const rise=Math.min(.663,w*.125)
 const points=[]
 for(let i=0;i<=n;i++){
  const t=i*2/n-1
  points.push([w*t*.5,depth-(n===1?0:rise*t*t)])
 }
 return points
}
function sections(pts){
 const res=[]
 let u=0
 for(let i=1;i<pts.length;i++){
  const a=pts[i-1],b=pts[i],x=b[0]-a[0],z=b[1]-a[1],len=Math.hypot(x,z)
  res.push({x:(a[0]+b[0])*.5,z:(a[1]+b[1])*.5,u,a,b,len,yaw:Math.atan2(z,x)})
  u+=len
 }
 return {panes:res,length:u}
}
function shutter(at,m,fc,enclosed,width,hi,lo,rail,color,detail,mat=19,rand=0){
 // The optional suite aligns the jambs and rail, even at facet boundaries.
 let span=hi-lo
 if(span<.061)return
 for(const {x,z,u,len,yaw} of fc.panes){
  if(enclosed){
   at(m+x,(lo+hi)/2,z,len+.011,span,.069,color,mat,0,0,[u,10+10*Math.floor(rand*715),fc.length,span],yaw)
  }else{
   at(m+x,(lo+hi)/2,z,len-.005,span,.041,color,41,0,0,null,yaw)
  }
  if(detail)at(m+x,hi-.002,z,len+.044,.061,.104,rail,23,0,0,null,yaw)
 }
}
export function loggia(o){
 const {h,e,j,lod,at,eye,prop,code,k,m,w,low,high,fd,close,near,distance,r}=o
 const [edge,frame,metal,base,white]=finishes[code]
 const yulin=code===19,ochre=code===20,round=code===21,light=code===22,dark=code===23
 const grade=h.base+fd*low,tall=h.top-grade
 if(high<=low||tall<.16||w<1.081)return
 const depth=Math.min(yulin?1.092:ochre?1.557:round?1.441:dark?1.736:1.482,w*.458)
 const front=profile(code,w,depth,distance<51?lod:distance<128?Math.min(3,lod):2)
 const fs=sections(front),hollow=round||yulin,toe=front[0][1],terrace=dark||light
 // Full-height returns and recessed supports.
 for(const s of [-1,1]){
  let wide=ochre?.284:light?.291:yulin?.117:.18
  if(dark)wide=.224
  const lip=dark?depth*.444:round?.266:toe
  const c=dark?white:light?(s>0?white:edge):frame
  at(m+s*(w*.5-.006),grade+tall*.5,.46*lip,wide,tall,lip+.038,c,light||ochre?16:49)
  if(ochre||light)at(m+s*w*.5,grade+tall*.5,lip+.018,wide+.012,tall,.131,white,16)
  if(dark&&near)for(let sect=0;sect<3;sect++){
   at(m+s*(w*.5+(sect-1)*.044),grade+tall*.5,lip+.087,.016,tall,.026,0xa59a82,23)
  }
 }
 if(lod<2)return
 const roof=h.top
 const cap=hollow?.173:dark?.163:.244
 const rim=dark?.361:ochre?.319:light?.243:round?.207:.151
 at(m,roof-.5*cap,toe*.5,w+.219,cap+.027,toe+.172,frame,16)
 for(const {x,z,len,yaw,a,b} of fs.panes){
  if(z>toe+.002){
   const run=Math.max(a[1],b[1])-toe+.103
   at(m+x,roof-cap*.5,z-.5*run,b[0]-a[0]+.002,cap-.008,run,frame,16,0,0,null,0,b[1]-a[1])
  }
  at(m+x,roof-.059,z,len+.145,cap+.083,.166,frame,49,0,0,null,yaw)
 }
 const infill=h.seed%3!==0||m>e.len*.5
 for(let f=low;f<high;f++){
  const y=h.base+fd*f,viewY=Math.abs((eye?.y??y)-y),focus=near&&viewY<91,full=close&&viewY<52
  const d=Math.hypot(distance,viewY)
  const rd=r(211+k,f,j),open=yulin?rd>.889:round?rd>.389:ochre?rd>.224:light?rd>.096:rd>.051
  const glass=shades[Math.floor(5*r(37+k,f,j))]
  const finish=yulin?(infill?edge:white):round?frame:light?white:dark?frame:ochre?frame:edge
  // Flush interior slab up to the spring line of the curve and its leading edge.
  const apron=round?.058:yulin?.065:.117
  at(m,y+.029,toe*.499,w+.085,rim,toe+.037,dark?0xccc9bd:frame,49)
  for(const {x,z,len,yaw,a,b} of fs.panes){
   if(z>toe+.003){
    // The plan of each soffit is a parallelogram, meeting the centre slab
    // slightly behind its edge. Front corners follow the actual fascia.
    const run=Math.max(a[1],b[1])-toe+.037
    at(m+x,y+.031,z-run*.5,b[0]-a[0]+.003,rim-.007,run,frame,16,0,0,null,0,b[1]-a[1])
   }
   const v=o.detailWall
   at(m+x,y+.036,z,len+.075,rim+.037,.23,frame,v&&d<38?64:16,0,0,null,yaw)
   if(v&&d<17.5*v.near&&len>.395&&allow(v.b,open?6:2)){
    const u=Math.cos(yaw),q=Math.sin(yaw)
    const y0=y+.044-rim*.5
    at(m+x-.098*q,y0,z+.098*u,len+.018,.036,.073,metal,62,0,0,null,yaw)
    at(m+x-.111*q,y0+.045,z+.111*u,len+.04,.024,.035,white,62,0,0,null,yaw)
    if(open)for(const s of [-1,1]){
     const a=s*(len*.5-.138),p=m+x+a*u,r=z+a*q
     const t=y+rim*.5+apron
     at(p,t+.016,r,.094,.18,.126,metal,62,0,0,null,yaw)
     at(p-.057*q,t+.049,r+.057*u,.039,.043,.044,white,62,0,0,null,yaw)
    }
   }
   if(yulin||round&&!open){
    at(m+x,y+.512,z,len+.037,.803,.145,finish,yulin&&infill?51:16,0,0,null,yaw)
    if(focus||yulin){
     at(m+x,y+.962,z,len+.129,.134,.263,white,16,0,0,null,yaw)
     if(full)at(m+x,y+.191,z+.051,len+.084,.082,.206,frame,16,0,0,null,yaw)
    }
   }
  }
  if(!open||yulin){
   const start=y+(hollow?.989:rim*.5+.108)
   const end=y+fd-rim*.5
   shutter(at,m,fs,true,w,end,start,metal,glass,focus,52,r(482+k,j,f))
   // Both exposed returns turn back to the wall. Side glass is separated
   // from the vertical spandrel at both ends of the rounded balcony.
   if(focus)for(let s of [-1,1]){
    if(round||dark)at(m+s*(w*.5-.046),(start+end)/2,toe*.505,.079,end-start,toe,glass,19)
    if(round)at(m+s*(w*.5-.033),y+.551,toe*.493,.117,.863,toe,frame,16)
    if(full)at(m+s*w*.5,(start+end)*.5,toe,.089,end-start,.083,metal,23)
   }
   if(yulin&&full&&w>2.03&&r(86+k,j,f)<.584){
    const p=m+(w*.5-.836)*(r(j+21,k,f)>.5?1:-1)
    at(p,y+.883,depth+.244,.934,.298,.329,0x887e69,49)
    if(prop)prop(p,y+1.021,depth+.248,'canopy',.927)
    if(d<47)for(let i of [-1,1])at(p+i*.36,y+.693,depth+.216,.061,.068,.478,ink,23)
   }
  }else{
   const hi=y+(dark?1.269:1.207),lo=y+rim*.5+apron
   shutter(at,m,fs,false,w,hi,lo,metal,teal,focus)
   if(focus){
    const N=round?fs.panes.length:Math.round(w/1.15)
    for(let u=1;u<N;u++){
     const [x,z]=round?front[u]:[w*(u/N-.5),depth]
     at(m+x,(lo+hi)*.5,z-.024,.042,hi-lo,.064,metal,23)
    }
    if(dark||round)for(let s of [-1,1]){
     const length=dark?toe*.621:toe-.116
     at(m+s*w*.5,(lo+hi)/2,toe-.5*length,.047,hi-lo,length,teal,41)
     at(m+s*w*.5,hi,toe-.5*length,.092,.058,length+.038,metal,23)
     at(m+s*w*.5,(lo+hi)/2,toe,.058,hi-lo,.094,metal,23)
    }
   }
   if(ochre&&focus){
    const inside=k%2===0?-1:1
    const x=m+inside*widthForPier(w)
    at(x,y+fd*.5,.824*depth,.173,fd,.442,white,16)
    at(x-inside*.382,y+1.02,depth-.042,.767,.107,.144,metal,23)
   }
   if(full&&d<63){
    const usable=round?w*.811:w-.189
    personal(at,prop,r,k,f,j,m,y+rim*.5-.122,fd-rim+.066,usable,depth-.08,round,false)
    if(dark||light){
     for(const s of [-1,1])at(m+s*w*.447,y+fd-rim*.5-.031,depth*.494,.139,.166,depth,edge,16)
     if(w>3.2)at(m,y+fd-rim*.5-.025,depth*.516,.122,.046,.122,r(613,k,f)<.24?0xffedc2:pewter,r(613,k,f)<.24?1:0)
    }
   }
  }
 }
}
const widthForPier=w=>Math.min(.293*w,Math.max(.257,w*.5-.806))
