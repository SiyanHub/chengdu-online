// Coordinates are observations on the local game's ribbons. Each stop
// carries the near-side direction and the centre of the stopping lane.
const {hypot,abs,min,max,round}=Math
const ease=x=>x*x*(3-2*x)
function bay(name,x,n,dx,dn,side=2.6325,width=11){
 const length=hypot(dx,dn)
 dx/=length;dn/=length
 const curb=width/2-1.77
 const shift=curb-side
 return {name,x:x+dn*shift,n:n-dx*shift,dx,dn,width,curb,side,deck:width===11?.079:.088}
}

export const cabJourney={
 id:'cab',mark:'乘',title:'玉林的士',place:'玉林东路',icon:'car',hour:'day',
 hint:'上车接单',desc:'沿街接送四位乘客',range:8,
 pose:[-588.754,-3097.705,38.37,-12,.1,68]
}

export const orders=[
 {name:'林女士',style:1,
  pick:bay('玉林东路西口',-531.002,-3093.476,.9996,.0283),
  drop:bay('玉林四巷口',-441.003,-3090.904,.9996,.029)},
 {name:'陈先生',style:0,
  pick:{...bay('玉林东路中段',-382.992,-3089.264,.9995,.0317),
   onward:[[-355,-3089],[-349,-3095],[-345.3,-3151]]},
  drop:bay('玉林街中段',-343.28,-3236.04,.0281,-.9996)},
 {name:'杜老师',style:2,
  pick:bay('玉林街南段',-337.486,-3465.951,.0325,-.9995),
  drop:bay('玉林中路',-720.652,-3377.551,.1026,.9947,1.66,13.75)},
 {name:'周师傅',style:3,
  pick:bay('玉林中路北口',-711.792,-3291.537,.1025,.9947,1.66,13.75),
  drop:bay('一环路南三段',-1187.148,-2594.874,-.8739,.4862,0)}
]

// A car should leave the through lane gradually. Only the last part of a
// matching approach is changed, before collision checks and map drawing.
export function approach(path,goal,car){
 const {points,turns,total}=path
 const onward=goal.onward||[[goal.x+goal.dx*86,goal.n+goal.dn*86]]
 let x=goal.x,n=goal.n
 path.departure=[]
 for(const [u,v]of onward){
  const steps=max(1,round(hypot(x-u,n-v)/1.5))
  for(let i=1;i<=steps;i++){
   const a=x+(u-x)*i/steps,b=n+(v-n)*i/steps
   path.departure.push({x:a,n:b,deck:goal.deck})
   const inset=goal.curb-goal.side
   if(inset>2)path.departure.push({x:a-goal.dn*inset,n:b+goal.dx*inset,deck:goal.deck})
  }
  x=u;n=v
 }
 // The first turn follows a short curb-to-junction merge. Leave room
 // on the through lane too, in case the driver misses that turn.
 if(goal.onward)for(let d=8;d<136;d+=1.5){
  path.departure.push({x:goal.x+goal.dx*d,n:goal.n+goal.dn*d,deck:goal.deck})
 }
 if(total<4||points.length<2)return
 const end=points.at(-1),previous=points.at(-2)
 const length=max(.001,end.s-previous.s)
 const facing=((end.x-previous.x)*goal.dx+(end.n-previous.n)*goal.dn)/length
 const shift=(goal.x-end.x)*goal.dn-(goal.n-end.n)*goal.dx
 if(facing<.93||abs(shift)>.75*goal.width||abs(shift)<.04)return
 const window=min(total,48,max(1,total-(turns.at(-1)?.s??-8)-7))
 if(window<max(5,abs(shift)*3.8))return
 const start=total-window
 const origin=points[0],next=points[1],norm=max(.001,next.s-origin.s)
 const dx=(next.x-origin.x)/norm,dn=(next.n-origin.n)/norm
 const across=car?(car.x-origin.x)*dn+(car.z+origin.n)*dx:0
 const departure=min(start-2,34,(turns[0]?.s??55)-6)
 const pull=departure>12&&abs(across)<4.6&&abs(across)>.6&&car.u*dx-car.v*dn>.93
 const path2=[]
 let length2=0
 function append(meta,s,x,n,y,deck){
  const factor=ease(min(1,max(0,(s-start)/(window*.81))))
  const offset=factor*shift
  x+=goal.dn*offset;n-=goal.dx*offset
  const initial=pull&&s<departure?across*(1-ease(s/departure)):0
  x+=dn*initial;n-=dx*initial
  const prev=path2.at(-1)
  if(prev)length2+=hypot(x-prev.x,n-prev.n)
  path2.push({...meta,x,n,y,deck,side:meta.side+offset+initial,s:length2})
 }
 for(let i=0;i<points.length;i++){
  const b=points[i],a=points[i-1]
  if(a&&(b.s>start||pull&&a.s<departure)){
   const from=pull&&a.s<departure?a.s:max(start,a.s),count=max(1,round((b.s-from)/1.5))
   for(let j=0;j<count;j++){
    const s=from+(b.s-from)*j/count
    if(s-a.s<.03||b.s-s<.03)continue
    const t=(s-a.s)/(b.s-a.s),mix=k=>a[k]+t*(b[k]-a[k])
    append(a,s,mix('x'),mix('n'),mix('y'),mix('deck'))
   }
  }
  append(b,b.s,b.x,b.n,b.y,b.deck)
 }
 if(pull)for(const turn of turns){
  const pt=path2.find(p=>p.s>=turn.s)
  if(pt&&pt.s-turn.s<.75)turn.s=pt.s
 }
 path.points=path2;path.total=length2
}
