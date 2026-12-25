// Road matching in the Chengdu metre frame. All tests use perpendicular
// distance to the supplied centre line. No road routing or live positioning.
const cell=220
const key=(a,b)=>a*2048+b
const fold=q=>q.normalize('NFKC').toLowerCase().replace(/[\s·•—\-，,、.。]/gu,'').replaceAll('ü','v')
export class Wayfinding{
 constructor(fetchData){
  this.records=[];this.cells=new Map
  this.ready=fetchData('/city/v2/roads.json').then(v=>v.json()).then(list=>{
   this.records=list.map(([name,x,n,span,bearing,w,rank,level,district,latin],i)=>({i,name,x,n,span,bearing,w,rank,level,district,latin,needle:fold(name),letters:fold(latin)}))
  }).catch(err=>console.warn('道路名称',err))
  this.fetch=fetchData
 }
 async locate(){
  if(!this.loaded)this.loaded=Promise.all([this.ready,this.fetch('/city/v2/roads.bin').then(r=>r.arrayBuffer())]).then(([,buf])=>{
   const [count,size,version]=new Uint32Array(buf,0,4)
   if(version!==1||buf.byteLength!==16+16*count+8*size||!this.records.length)throw Error('Road table format')
   const p=this.p=new Float32Array(buf,16+count*16)
   const a=this.offsets=new Float32Array(buf,16,4*count)
   const map=this.cells
   let prev=0
   for(let k=0;k<count;k++){
    const end=2*a[4*k]
    if(end<=prev+2||!this.records[a[4*k+1]])throw Error('Road geometry row '+k)
    if(!a[4*k+3]){
     let d=-Infinity,u=-Infinity
     const r=a[k*4+2]*.5+17
     let last=-1
     for(let j=prev+2;j<end;j+=2){
      const l=Math.floor((Math.min(p[j-2],p[j])-r)/cell),b=Math.floor((Math.min(p[j-1],p[j+1])-r)/cell)
      d=Math.floor((Math.max(p[j-2],p[j])+r)/cell);u=Math.floor((Math.max(p[j-1],p[j+1])+r)/cell)
      for(let x=l;x<=d;x++)for(let y=b;y<=u;y++){
       let h=key(x,y)
       if(h===last)continue
       if(!map.has(h))map.set(h,[])
       const list=map.get(h)
       if(list.at(-1)!==k)list.push(k)
       last=h
      }
     }
    }
    prev=end
   }
   return true
  }).catch(err=>{console.warn('道路坐标',err);return false})
  return this.loaded
 }
 near(x,n,prior=''){
  const row=this.cells.get(key(Math.floor(x/cell),Math.floor(n/cell)))
  if(!row)return null
  const p=this.p,a=this.offsets
  let cost=100,answer=null
  for(const k of row){
   const item=this.records[a[4*k+1]]
   if(!item||item.rank===9)continue
   const left=k?2*a[4*k-4]:0,end=2*a[4*k],width=a[4*k+2]
   let dist=Infinity
   for(let j=left+2;j<end;j+=2){
    const ax=p[j-2],an=p[j-1],ux=p[j]-ax,un=p[j+1]-an
    const t=Math.max(0,Math.min(1,((x-ax)*ux+(n-an)*un)/(ux*ux+un*un||1)))
    const e=x-ax-t*ux,v=n-an-t*un
    dist=Math.min(dist,e*e+v*v)
   }
   dist=Math.sqrt(dist)
   if(dist>width*.5+(item.rank<3?4.8:13.6))continue
   const C=dist-width*.31-(prior===item.name?3.12:0)
   if(C<cost){answer=item;cost=C}
  }
  return answer
 }
 // Foot of the perpendicular on the actual segment, not a representative
 // point on a long street. Choose the direction closest to the current gaze.
 closest(x,n,yaw=0,radius=85){
  if(!this.p||!this.offsets)return null
  const p=this.p,a=this.offsets,seen=new Set(),east=Math.sin(yaw),north=Math.cos(yaw)
  let best=null,low=radius
  for(let x0=Math.floor((x-radius)/cell);x0<=Math.floor((x+radius)/cell);x0++)
  for(let n0=Math.floor((n-radius)/cell);n0<=Math.floor((n+radius)/cell);n0++){
   const row=this.cells.get(key(x0,n0))
   if(!row)continue
   for(const k of row){
    if(seen.has(k))continue
    seen.add(k)
    const item=this.records[a[k*4+1]]
    if(!item||item.rank>=8)continue
    const left=k?2*a[4*k-4]:0,end=2*a[4*k],width=a[4*k+2]
    for(let j=left+2;j<end;j+=2){
     const ax=p[j-2],an=p[j-1],ux=p[j]-ax,un=p[j+1]-an,dd=ux*ux+un*un
     if(dd<.35)continue
     const v=Math.max(0,Math.min(1,((x-ax)*ux+(n-an)*un)/dd))
     const cx=ax+v*ux,cn=an+v*un,l=Math.hypot(x-cx,n-cn)
     const cost=Math.max(.01,l-.39*width)+l*.02
     if(cost>=low||l>radius)continue
     const dir=(east*ux+north*un)<0?-1:1
     const s=dir/Math.sqrt(dd)
     best={item,x:cx,n:cn,distance:l,axis:Math.atan2(ux*s,un*s),width}
     low=cost
    }
   }
  }
  return best
 }
 matches(q,x,n){
  const needle=fold(q)
  if(!needle)return []
  const phonetic=/^[a-z]{3,}$/u.test(needle)
  const rr=[]
  for(const a of this.records){
   const s=a.needle,t=a.letters,exact=s===needle||phonetic&&t===needle
   if(!exact&&!s.includes(needle)&&!(phonetic&&t.includes(needle)))continue
   const distance=Math.hypot(x-a.x,n-a.n)
   const score=(exact?0:1.9)+(s.startsWith(needle)||phonetic&&t.startsWith(needle)?0:.648)+Math.min(s.length,17)*.065+Math.min(distance,134000)*.000006-Math.min(1,a.span*.00055)*.086+a.level*.085
   rr.push({a,exact,score,distance})
  }
  return rr.sort((a,b)=>a.score-b.score||a.distance-b.distance).slice(0,7)
 }
}
export function nearestStart(x,n,landings,skip,height){
 let match=null,best=Infinity
 for(const [i,a] of Object.entries(landings)){
  if(+i===skip)continue
  const delta=Math.hypot(x-a[0],n-a[1],((height||0)-(a[4]||0))*.92)
  if(delta<best){best=delta;match=+i}
 }
 return {id:match,d:best}
}
