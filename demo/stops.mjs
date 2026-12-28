// Local stage units only. No conversion to longitude or latitude is defined.
import {journeys} from '../viewer/next/journeys.mjs'
import {setRoutes} from '../viewer/next/ride.mjs'
const entry=[0,-1.94,6.2]
setRoutes('0_0:0',[
 {title:'锦里南街',name:'直行停靠',turn:0,points:[entry,[16,-1.94,6.2],[36,-1.94,6.5],[56,-1.94,5.8]]},
 {title:'玉兰北路',name:'路口左转',turn:-1,points:[entry,[20,-1.94,6.2],[29,7.5,6.6],[29,39,6.4],[29,78,6.2]]},
 {title:'桂花南路',name:'右转穿巷',turn:1,points:[entry,[21,-1.94,6.4],[29,-10,6.6],[29,-65,6.8],[29,-121,6.9],[29,-161,6.1]]}
])
const activities=[
 {title:'城南兜风',place:'锦里南街',pose:[-1.88,-4.49,38,-12,.12,68]},
 {place:'锦里古街',pose:[-52.332,61.698,272.69,-12,.32,66],hour:'night'},
 {place:'桂花球场',pose:[81,-47,90,10,.16,66]},
 {place:'锦里南街',pose:[-37.82,8.46,105,-8,.17,66]},
 {place:'桂花路口',pose:[-8,-7.22,182,-17,.18,66]},
 {title:'廊桥夜色',place:'安顺廊桥',focus:[162,85,5.15],pose:[216.1,43.05,307.8,3,.16,62]}
]
journeys.forEach((j,i)=>{
 Object.assign(j,activities[i])
 if(!j.title||!j.place||!j.pose)throw Error('缺少活动入口 '+j.id)
})
// label, subtitle, light preset, orbit about (x, north, metres, azimuth, depression, focus height, lens), walk
export const spots=[
 ['锦里灯市','Jinli at dusk','night',[-51.17,80.21,18,.31,-6,4.25,64],[-51.069,62.307,359.69,6,.27,63]],
 ['汉昭烈庙','Wuhou Shrine','day',[-106.745,37.341,19,-2.69,-12,5.99,53],[-107.617,18.775,2.69,12,.08,63]],
 ['盖碗茶铺','Tea house','night',[-55.799,61.86,3.55,87.31,12,1.61,62],activities[1].pose],
 ['安顺廊桥','Anshun Bridge','night',[162,85,86,99,5,2.83,46],activities[5].pose],
 ['锦里南街','South Street','gold',[9,0,81,-83,14,5.8,48],activities[0].pose],
 ['桂花球场','Courtside','day',[77,-47,31,42,24,1.65,44],activities[2].pose],
 ['红墙竹影','Bamboo walk','day',[-177.64,144.3,18,-67.73,-7,5.24,63],[-194.17,137.527,67.73,7,1,63]],
 ['锦里南门','Jinli Gate','gold',[-49.816,44.502,12,30.85,-16,5.42,66],[-43.901,34.599,329.15,16,.2,66]],
 ['桥上人家','Covered walkway','gold',[168.76,68,23,0,-5,4.65,61],[168.76,47.45,0,6,.27,68]],
 ['诸葛亮殿','Zhuge Liang Hall','day',[-99.28,201.236,19,-2.69,-11,6.47,63],[-100.158,182.606,2.69,11,.87,63]]
]
export const roads=[
 ['锦里南街',0,0,1,0,-259,272],
 ['玉兰北路',29,0,0,1,0,191],
 ['桂花南路',29,0,0,1,-195,0],
 ['槐荫路',-166,0,0,1,-195,91],
 ['金桂路',151,0,0,1,-195,6],
 ['花市街',0,-98,1,0,-259,272],
 ['芙蓉街',0,-192,1,0,-259,272],
 ['竹林路',0,189,1,0,-64,272],
 ['锦堤',261,0,0,1,-194,190],
 ['文昌路',-250,0,0,1,-192,192]
]
export function nearest(x,n,angle=0,limit=24,street){
 let top=Infinity,result
 for(const [name,e,b,dx,dn,start,end] of roads){
  if(street&&name!==street)continue
  const d=Math.min(end,Math.max(start,(x-e)*dx+(n-b)*dn))
  const px=e+d*dx,pn=b+d*dn,r=Math.hypot(x-px,n-pn)
  if(r>=top||r>limit)continue
  const a=Math.atan2(dx,dn)
  result={x:px,n:pn,axis:a+(Math.cos(a-angle)<0?Math.PI:0),width:12,item:{rank:5,name},name,distance:r}
  top=r
 }
 return result
}
export const wayfinding={edges:roads.map(([name,x,n,a,b,l,r])=>({name,x:x+a*l,z:-n-b*l,a,b:-b,d:r-l})),ready:Promise.resolve(),records:[],locate:()=>Promise.resolve(),closest:nearest,near:(x,n)=>nearest(x,n,0,19)}