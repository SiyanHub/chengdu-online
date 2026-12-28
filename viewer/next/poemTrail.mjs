// Pure geometry shared by the walking HUD, seal canvas and tests.
// Positions are [east, north, height] in the current scene's metres.
const {min,max,hypot,abs}=Math
const clamp=x=>min(1,max(0,x))
const cells=24
export const N=cells
const validPoint=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite)
export function poemPath(e,n,h,de,dn,dh){
 if(![e,n,h,de,dn,dh].every(v=>abs(v)<=1e6))return -1
 h*=1.5;dh*=1.5
 const norm=de*de+dn*dn+dh*dh
 return norm<1e-12?0:clamp((e*de+n*dn+h*dh)/norm)
}
export function inkRow(row,ax,ay,bx,by,radius){
 if(!Number.isInteger(row)||row<0||row>=cells||!(radius>=0&&radius<=.5)||![ax,ay,bx,by].every(n=>n>=-1&&n<=2))return 0
 const y=(row+.5)/cells
 if(y<min(ay,by)-radius||y>max(ay,by)+radius)return 0
 const dx=bx-ax,dy=by-ay,norm=dx*dx+dy*dy
 let mask=0
 for(let x=0;x<cells;x++){
  const u=(x+.5)/cells-ax,v=y-ay
  const t=norm<1e-12?0:clamp((u*dx+v*dy)/norm),a=u-dx*t,b=v-dy*t
  if(a*a+b*b<=radius*radius)mask|=1<<x
 }
 return mask
}
export class SealPaper{
 constructor(api){
  this.bits=new Uint32Array(cells)
  this.row=api?.cd_ink_row||inkRow
  this.count=0
 }
 sweep(a,b,rad=.181){
  for(let y=0;y<cells;y++){
   const old=this.bits[y],ink=this.row(y,a[0],a[1],b[0],b[1],rad)
   this.bits[y]|=ink
   let added=ink&~old
   while(added){added&=added-1;this.count++}
  }
  return this.count/(cells*cells)
 }
}
const gap=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])
export function readPoems(data){
 if(!data||!Array.isArray(data.stops)||data.stops.length!==8||!Array.isArray(data.paths)||data.paths.length!==8||!validPoint(data.entry))return
 const route=[],stops=[],ids=new Set()
 let distance=0,prior=data.entry
 for(const [i,q]of data.stops.entries()){
  const line=data.paths[i]
  if(!validPoint(q?.stand)||!validPoint(q.point)||typeof q.id!=='string'||ids.has(q.id)||!Array.isArray(line)||!line.every(validPoint)||line.length<2||gap(line[0],prior)>.12||gap(line.at(-1),q.stand)>.12)return
  const parts=q.verse?.match(/^([\u3400-\u9fff]{4,11})，([\u3400-\u9fff]{4,11})[。！]$/u)
  if(!parts||typeof q.title!=='string'||typeof q.name!=='string')return
  ids.add(q.id)
  for(let j=1;j<line.length;j++){
   const a=line[j-1],to=line[j],delta=to.map((v,k)=>v-a[k]),len=hypot(...delta)
   if(len<.0001)continue
   route.push({a,delta,start:distance,end:distance+len,len})
   distance+=len
  }
  prior=q.stand
  stops.push({...q,i,distance,first:parts[1],last:parts[2]})
 }
 if(stops.at(-1).id!=='desk'||!route.length)return
 return {stops,route,length:distance}
}
function sample(seg,t){
 const {a,delta}=seg
 return [a[0]+delta[0]*t,a[1]+delta[1]*t,a[2]+delta[2]*t]
}
export function at(trail,s){
 s=max(0,min(s,trail.length))
 const seg=trail.route.find(q=>q.end>=s)||trail.route.at(-1)
 return sample(seg,(s-seg.start)/seg.len)
}
// The shrine path doubles back along a few metres of paving. At equal
// distances prefer the branch going to the current stop, in either direction.
export function nearest(trail,eye,goal,project=poemPath){
 let cost=Infinity,answer
 for(const seg of trail.route){
  const {a,delta}=seg,dx=eye[0]-a[0],dy=eye[1]-a[1],dz=eye[2]-a[2]
  const t=project(dx,dy,dz,...delta)
  if(t<0||!Number.isFinite(t))continue
  const dist=hypot(dx-delta[0]*t,dy-delta[1]*t,(dz-delta[2]*t)*1.5)
  const s=seg.start+t*seg.len,rest=abs(goal-s)
  const c=dist+min(.4,.015*rest)
  if(c<cost){
   cost=c
   answer={s,dist,sign:s<=goal?1:-1,rest,goal,total:rest+dist}
  }
 }
 return answer
}
export function ahead(trail,r,amount){
 if(r.dist>2.6)return at(trail,r.s)
 return at(trail,r.s+r.sign*min(amount,r.rest))
}
export function choices(stops,stop,seed){
 // All distractors are real second lines from other stops in this garden.
 // Prefer the same length so the matching metre alone seldom solves it.
 const pool=stops.filter(q=>q.last!==stop.last)
 const same=pool.filter(q=>q.last.length===stop.last.length)
 const other=pool.filter(q=>q.last.length!==stop.last.length)
 let n=seed>>>0
 const roll=l=>((n=(Math.imul(1664525,n)+1013904223)>>>0)>>>8)%l
 const two=[]
 for(const a of [same,other])while(a.length&&two.length<2)two.push(a.splice(roll(a.length),1)[0])
 two.splice(roll(3),0,stop)
 return two
}
