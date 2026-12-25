// Spelling is an inferred reading. Reference proportions from photographed
// signs on Yulin Jie and Yixinqiao Jie. Position is chosen from road geometry.
export function transcription(latin,name){
 const block=latin.replaceAll('Ü','U').split(' ')
 if(block.length<2)return latin
 const suffix=name.match(/(大道|大街|街道|胡同|支路|公路|立交|大桥|广场|中路|西路|北路|东路|南路|街|巷|弄|路|道|桥|段|村|场|坝|苑|院|里|街区)$/u)?.[0]
 const split=suffix&&block.length>suffix.length?block.length-suffix.length:block.length-1
 return block.slice(0,split).join('')+' '+block.slice(split).join(' ')
}
const code={N:'北',S:'南',W:'西',E:'东'}
export function board(box,write,row,road,detail=1){
 const [x,n,e,c,s]=row
 const z=-n,dx=c,dz=-s
 const stem=0x555a61,edge=0x797f85,blue=0x0b57b9,white=0xf3f5f6
 const Y=e+2.756,W=1.749,D=.154,H=.486
 box(x,e+1.248,z,dx,dz,.168,2.657,.114,stem)
 box(x,e+.216,z,dx,dz,.253,.272,.238,edge)
 box(x,e+.368,z,dx,dz,.219,.038,.192,stem)
 box(x,Y,z,dx,dz,W+.058,H+.053,D,stem)
 if(detail){
  box(x,e+2.493,z,dx,dz,.241,.049,.167,edge)
  for(let j=-4;j<=4;j++){
   const h=j*.0176
   box(x+dx*h,e+1.423,z+dz*h,dx,dz,.0067,2.085,.122,edge)
  }
 }
 const plus=Math.abs(dx)>Math.abs(dz)?dx>0?'E':'W':dz>0?'S':'N'
 const minus=({N:'S',S:'N',E:'W',W:'E'})[plus]
 const {name,latin}=road,text=transcription(latin,name)
 const count=name.length
 for(const sign of [1,-1]){
  const u=dx*sign,v=dz*sign
  box(x-v*.079,Y,z+u*.079,u,v,W,H,.01,blue)
  if(!write)continue
  const post=(t,h,T,width,height,tracking=.033,fixed=true)=>write(x-v*.0867+u*t,Y+h,z+u*.0867+v*t,u,v,T,width,height,white,.46,.00097,false,tracking,fixed,1.72)
  const L=sign===1?minus:plus,R=sign===1?plus:minus
  const line=Math.min(1.473,.476*count)
  const adv=Math.min(.201,1.41/count)
  if(count<=6){
   for(let j=0;j<count;j++)post((j/(count-1||1)-.5)*(line-adv),.065,name[j],adv,.216)
  }else post(0,.065,name,1.553,.207,.054)
  post(0,-.149,text,.968,.078,.012,false)
  post(-.665,-.149,L+' '+code[L]+' <',.258,.081,.009)
  post(.665,-.149,'> '+code[R]+' '+R,.258,.081,.009)
 }
}
