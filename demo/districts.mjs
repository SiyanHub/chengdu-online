import * as T from 'three'
import {Batch,rng,amber,windowGold,windowPearl} from './kit.mjs'
import {pavement,signs} from './pavement.mjs'
import {backdrop} from './backdrop.mjs'
import levels from './plinths.json'
import starts from './starts.json'

// Hand-modelled local dioramas. Pavement, gardens, the outer roads and
// background neighbours exist only in the independent theatre sets.
const {cos,sin,hypot,atan2,floor,ceil,max,min,round,abs,PI}=Math
const clamp=(v,a,b)=>max(a,min(b,v))
const districts={
 home:{title:'空中花园',street:'林荫路',code:31,box:[-207,207,-111,90],eye:[-2,12,396,32,30,42,52],roadY:0},
 daci:{title:'寺里寺外',street:'青石路',code:98,box:[-239,199,-249,235],eye:[-9,25,538,16,41,3,51],roadY:2},
 kuanzhai:{title:'宽巷慢行',street:'槐花街',code:73,box:[-217,277,-182,224],eye:[46,-1,415,28,44,4,50],roadY:3},
 resblockflamenco:{title:'红瓦小院',street:'紫藤路',code:81,box:[-238,243,-232,204],eye:[-6,13,455,-24,42,25,52],roadY:0},
 resblock24:{title:'廊下人家',street:'茶花巷',code:24,box:[-194,163,-123,162],eye:[-9,-15,397,33,48,34,53],roadY:0},
 caotang:{title:'草堂拾句',street:'浣花路',code:47,box:[-126,247,-158,190],eye:[38,-16,469,-18,39,4,52],roadY:0},
 nature:{title:'穿山入馆',street:'银杏路',code:85,box:[-162,141,-181,126],eye:[9,18,329,-143,47,13,49],roadY:0},
 town:{title:'客家老街',street:'青瓦路',code:40,box:[-468,455,-314,284],eye:[112,14,862,5,47,9,51],roadY:10}
}
function plinth(id){
 const [a,b,grid]=levels[id],w=grid[0].length-1,h=grid.length-1
 return (x,n)=>{
  const u=clamp((x-a)/32,0,w),v=clamp((-n-b)/32,0,h)
  const i=min(w-1,floor(u)),j=min(h-1,floor(v)),s=u-i,t=v-j
  const [A,B]=[grid[j][i],grid[j][i+1]],[C,D]=[grid[j+1][i],grid[j+1][i+1]]
  return .05*(s+t<=1?A+(B-A)*s+(C-A)*t:D+(C-D)*(1-s)+(B-D)*(1-t))
 }
}
function linkNames(stage){
 const [l,r,b,t]=stage.box
 const list=[[stage.street,l,t,r,t],['东苑路',r,t,r,b],['晓月街',r,b,l,b],['西庭路',l,b,l,t]]
 const edges=list.map(([name,x,z,u,v])=>{
  const d=hypot(u-x,v-z),a=(u-x)/d,b=(v-z)/d,angle=atan2(b,a)
  return {name,d,a,b,angle,x,z,at:(s,v)=>[x+a*s-b*v,z+b*s+a*v]}
 })
 function closest(x,n,yaw=0,maxD=88,street){
  let cost=maxD,result
  for(const e of edges){
   if(street&&e.name!==street)continue
   const s=clamp((x-e.x)*e.a+(-n-e.z)*e.b,0,e.d),[a,z]=e.at(s,0)
   const d=hypot(x-a,n+z)
   if(d>=cost)continue
   const angle=e.angle+PI*.5
   result={x:a,n:-z,axis:angle+(cos(angle-yaw)<0?PI:0),width:11.6,item:{rank:5,name:e.name},name:e.name,distance:d}
   cost=d
  }
  return result
 }
 return {edges,ready:Promise.resolve(),records:[],locate:()=>Promise.resolve(),closest,near:(x,n)=>closest(x,n,0,14)}
}
function makeGround(stage,{land,decor,plants}){
 const [l,r,b,t]=stage.box,[x0,z0]=levels[stage.id]
 const surface=new Batch('街坊铺地'),park=new Batch('林地')
 const step=8,lower=(p,edge)=>p+floor((edge-p)/step)*step
 // Vertex order follows the two halves of the grade cell exactly.
 for(let x=lower(x0,l-220);x<r+220;x+=step){
  for(let z=lower(z0,b-220);z<t+220;z+=step){
   const inside=x>l-10&&x<r+8&&z>b-10&&z<t+9
   const k=inside?surface:park,a=k.p.length/3
   const tone=inside?(stage.id==='town'?0xb7b6ab:stage.id==='caotang'?0x839760:0xc6c2b9):0x8ba276
   for(const [i,j] of [[0,0],[0,1],[1,1],[1,0]]){
    const u=x+i*step,v=z+j*step
    k.vertex(u,stage.floor(u,-v)-.055,v,u/4,v/4,tone,inside?3:0)
   }
   k.i.push(a,a+1,a+3,a+3,a+1,a+2)
  }
 }
 surface.mesh(land,'city',false)
 // Join the two local surfaces in a single collision group. No large
 // additional geometry is needed beyond the playable block.
 park.mesh(land,'plain',false)
 backdrop(stage,decor,plants)
}
function scenery(stage,{strips,blocks,plants,pools,decor,groups}){
 const rng1=rng(stage.code),pick=colors=>colors[floor(rng1()*colors.length)]
 const road=new Batch('环行路'),marks=new Batch('Markings'),walls=new Batch('邻里'),fronts=new Batch('街灯下'),carriage=[],props=[]
 const roadHeight=(x,z)=>stage.floor(x,-z)+.10
 const item=(x,z,angle,k,seed=.35,a=1,s=6)=>props.push(x,roadHeight(x,z),z,angle,k,seed,a,s)
 const plant=(x,z,h)=>plants.push([x,-z,stage.floor(x,-z)-.18,h,2.61+rng1()*1.7,floor(rng1()*3),floor(rng1()*256)])
 const width=5.8,labels=[]
 pavement(stage,{decor},width)
 for(const {angle,at,d} of stage.roads.edges){
  const access=angle===0,mid=d*.5
  const m=ceil((d+2*width)/3.8),cross=6
  const base=road.p.length/3
  for(let j=0;j<=m;j++){
   const s=(d+width*2)*j/m-width
   for(let i=0;i<=cross;i++){
    const w=-width+width*(2*i/cross)
    const [x,z]=at(s,w)
    road.vertex(x,roadHeight(x,z)+(abs(sin(angle))>.8?.006:0),z,s+1000,w,0xdbdddf,0)
    carriage.push(6,2,46,110)
    if(i<cross&&j){
     const k=base+(j-1)*(cross+1)+i
     road.i.push(k,k+1,k+cross+1,k+1,k+cross+2,k+cross+1)
    }
   }
  }
  const stripe=(s,w,len,depth,col)=>{
   const xyz=(a,b)=>{const [x,z]=at(a,b);return [x,roadHeight(x,z)+.026,z]}
   const a=s-len*.5,b=s+len*.5,l=w-depth*.5,r=w+depth*.5
   marks.quad(xyz(a,l),xyz(a,r),xyz(b,r),xyz(b,l),col)
  }
  for(let s=10;s<d-10;s+=3.0){
   for(const side of [-1,1])stripe(s,side*5.41,3,.109,0xe6e4d4)
   if(s>16&&s<d-16)stripe(s,0,1.76,.125,0xf6d491)
  }
  for(const start of [10,d-10])for(let j=-6;j<=6;j++)stripe(start,j*.83,2.9,.377,0xeee9db)
  if(access){
   const [x,z]=at(mid,4.36)
   // The curbside hatchback is a protected car, like cars parked by players.
   // The ambient fleet can still use both through lanes.
   const list=groups[0].children[0].userData.place
   const roll=(roadHeight(x,z+.84)-roadHeight(x,z-.84))/1.68
   const pitch=(roadHeight(x+1.38,z)-roadHeight(x-1.38,z))/2.76
   list.parked=[...(list.parked||[]),[x,-z,roadHeight(x,z),0,.527,pitch,roll]]
   for(const s of [mid-3.3,mid+3.3])stripe(s,4.32,.106,2.12,0xeeeeea)
   for(const s of [mid-2.71,mid+2.71])stripe(s,3.28,1.25,.106,0xeeeeea)
  }
  for(let s=19;s<d-19;s+=12.5){
   const [x,z]=at(s,8.85)
   const category=(round((s-19)/12.5)+stage.code)%5
   if(access&&abs(s-mid)<6){}
   else if(!category)item(x,z,angle,4,.33,1)
   else if(category===1)item(x,z,angle,14,.53,1)
   else plant(x,z,6.93+2.6*rng1())
   const [u,v]=at(s,-8.9)
   if(access&&stage.id==='home'&&abs(u+24)<9)continue
   if(rng1()<.71)plant(u,v,6+2.7*rng1())
   else item(u,v,angle,4,.3,-1)
   if(rng1()<.37&&s>49&&s<d-37&&(!access||abs(s-mid)>32)){
    const [a,b]=at(s,4.28)
    item(a,b,angle,1,rng1())
   }
  }
  // Fictional shops and homes frame the stage. They are deliberately
  // separated from all source buildings and the playable lane.
  for(let s=7;s<d-22;){
   const span=min(15+floor(rng1()*16),d-s-5),depth=13+7*rng1()
   const [x,z]=at(s+span*.5,width+16+depth*.5)
   const base=stage.floor(x,-z)
   const [dx,dz]=at(s+span*.5,width+15)
   const sill=stage.floor(dx,-dz)
   const rise=stage.id==='town'?2+floor(rng1()*2):stage.id==='home'?4+floor(rng1()*8):4+floor(rng1()*5)
   const c=pick([0xbca58d,0xc3bfaa,0xdccbb8,0xb38d76,0xb8b1a9,0xa09f95,0x8a7463])
   const top=base+3.55+rise*3.1,tone=pick([0x40332b,0x194244,0x645347,0x8d402a])
   const ox=s+span*.5
   const add=(batch,u,y,v,w,h,b,color,m,light)=>{
    const [x,z]=at(ox+u,width+16-v)
    batch.box(x,y,z,w,h,b,color,m,light,angle)
   }
   add(walls,0,(base+top-7)*.5,-depth*.5,span,top-base+7,depth,c,1)
   add(fronts,0,top+.092,-depth*.5,span+.64,.283,depth+.63,0x656567,2)
   add(fronts,0,top+.358,-depth*.5,span-.52,.262,depth-.54,0x8e9089,2)
   add(fronts,0,sill+1.39,.069,span-.31,3.04,.18,0x334348,6,windowGold)
   add(fronts,0,sill+3.06,.32,span+.27,.673,.731,tone,4)
   add(fronts,0,sill+2.735,.46,span+.156,.069,.71,0xffce86,0,amber)
   const plaque=(u,y)=>{const [x,z]=at(ox+u,width+16-.727);return [x,sill+y,z]}
   const half=1.56
   labels.push([plaque(half,2.732),plaque(-half,2.732),plaque(-half,3.396),plaque(half,3.396)])
   add(fronts,0,sill+2.56,.92,span-.22,.07,1.52,tone,4)
   add(fronts,0,sill+2.51,1.65,span-.24,.093,.07,0xeadfc5,0,amber)
   const bays=max(3,round(span/3.76)),step=span/bays
   for(let j=0;j<bays;j++){
    const x=(j+.5)*step-.5*span
    add(fronts,x-step*.46,sill+1.38,.26,.19,3.05,.61,0x9b9485,1)
    add(fronts,x,sill+1.29,.181,.075,2.49,.12,tone,4)
    add(fronts,x,sill+2.11,.181,step,.075,.13,tone,4)
    add(fronts,x,sill+.35,.183,step,.12,.109,tone,4)
    if(j!==Math.floor(bays/2))add(fronts,x,sill+.15,.193,step-.1,.27,.21,0x8c887e,1)
    else for(const s of [-1,1])add(fronts,x+s*.109,sill+1.07,.267,.044,.57,.05,0xe4ca85,5)
    for(let i=0;i<rise;i++){
     const y=top-1.57-i*3.1
     if(y<sill+3.93)break
     add(fronts,x,y,.055,step*.65,1.73,.19,pick([0x344b50,0x3f5151,0x6b8588]),6,rng1()>.68?pick([windowGold,windowPearl]):undefined)
     add(fronts,x,y-.908,.162,step*.73,.134,.34,0xb7b1a1,1)
     if((j+1)%3===1&&i%2===0)add(fronts,x,y-.51,.55,step*.79,.8,.83,0x9b9684,1)
    }
   }
   if(s%2<1)pools.push([dx,-dz,sill+2.72,5,.535,1])
   s+=span+3+rng1()*8
  }
 }
 const mesh=road.mesh(strips,'road',false)
 mesh.geometry.setAttribute('lane',new T.Uint8BufferAttribute(carriage,4))
 marks.mesh(strips,'plain',false)
 strips.userData.props=new Float32Array(props)
 signs(stage,decor,labels)
 walls.mesh(blocks)
 fronts.mesh(decor)
}

function walkIn(stage){
 const p=stage.spots
 const [l,r,b,t]=stage.box
 const x=(r+l)*.5
 const y=stage.floor(x,-t)
 p.push([stage.street+' · 路边','Ring road','day',[x,-t-4.18,8.5,-48,10,y+1.14,59],[x-1.85,-t-6.82,37,-16,.045,68]])
}
export function district(key){
 const data=districts[key]
 if(!data)return
 const stage={
  ...data,id:key,art:[key],spots:[],focus:data.eye,floor:plinth(key),
  bounds:data.box.map((a,i)=>a+(i%2?1:-1)*68),
  waterAt:()=>false,
  build(options){makeGround(this,options);scenery(this,options)}
 }
 stage.roads=linkNames(stage)
 stage.spots=starts[key].map(([title,latin,hour,view,pose])=>{
  const [x,n,yaw,tilt,h,fov]=pose
  const relative=[x,n,yaw,tilt,h-stage.floor(x,n),fov]
  return [title,latin,hour,view,relative]
 })
 walkIn(stage)
 return stage
}
