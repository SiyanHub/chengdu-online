// Plan-view road diagram for the parked car. Display and routing use the
// same projected geometry. All points are local east / north metres.
const {abs,max,min,round,floor,ceil,hypot}=Math
const clamp=(x,l,h)=>max(l,min(h,x))
export const metres=d=>d>=999.5?(d/1000).toFixed(d>9999?1:2)+' km':round(max(0,d))+' m'
const unit=1536
const cell=(x,y)=>x*1024+y
const ink='#273939',pin='#c24727',jade='#066c63'
const css='Manrope, "Noto Sans SC Variable", sans-serif'
const ranks=[0,0,0,3,4,5,6,7,8,9]
const line=(ctx,color,w)=>{ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke()}
const paint=(ctx,color)=>{ctx.fillStyle=color;ctx.fill()}
function dot(ctx,x,y,r,color){
 ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);paint(ctx,color)
}
async function cover(){
 const resp=await fetch('/city/v2/route/context.bin')
 if(!resp.ok)throw Error('场景底图不可用')
 return new Response(resp.body.pipeThrough(new DecompressionStream('gzip'))).json()
}
function bounds(data){
 const {offset,points,flags}=data
 const map=new Map(),d=new Float32Array(flags.length*4)
 const all=Array.from({length:10},()=>[])
 for(let i=0;i<flags.length;i++){
  let a=Infinity,b=Infinity,c=-Infinity,f=-Infinity
  for(let k=offset[i];k<offset[i+1];k++){
   const x=points[k*2],n=points[k*2+1]
   a=min(a,x);b=min(b,n);c=max(c,x);f=max(f,n)
  }
  d[4*i]=a;d[4*i+1]=b;d[4*i+2]=c;d[4*i+3]=f
  const rank=flags[i]&15
  if(!ranks[rank])continue
  all[rank].push(i)
  for(let x=floor(a/unit);x<=floor(c/unit);x++)for(let n=floor(b/unit);n<=floor(f/unit);n++){
   const h=cell(x,n)
   if(!map.has(h))map.set(h,[])
   map.get(h).push(i)
  }
 }
 return {map,d,all}
}

export class DriveMap {
 constructor(view,picker){
  this.view=view;this.picker=picker
  this.canvas=view.querySelector('canvas')
  this.ctx=this.canvas.getContext('2d',{alpha:false})
  this.span=view.querySelector('.driveBar')
  this.center={x:0,n:0};this.s=.4
  this.fingers=new Map()
  this.poi=[]
  this.events()
  this.resize=new ResizeObserver(()=>{if(picker.openNow)this.draw()})
  this.resize.observe(view)
 }
 load(){
  if(this.job)return this.job
  this.note('正在载入成都路网')
  const waits=[this.picker.nav.map(),cover().catch(()=>[])]
  this.job=Promise.all(waits).then(([data,zones])=>{
   this.graph=data
   this.bounds=bounds(data)
   this.zones=zones
   this.note('')
   this.draw()
   return true
  }).catch(()=>{
   this.note('路网载入失败，可关闭后重试')
   this.job=null
   return false
  })
  return this.job
 }
 note(s){
  const p=this.view.querySelector('.mapWait')
  p.textContent=s;p.hidden=!s
 }
 open(point){
  this.fingers.clear()
  this.size()
  const c=this.picker.car
  this.center={x:c.x,n:-c.z}
  this.s=clamp(min(this.w/1360,this.h/1060,this.w/(this.picker.span||1)),.003,.72)
  if(point)this.fit(point,true)
  this.load()
  this.draw()
 }
 size(){
  const {canvas}=this,box=canvas.getBoundingClientRect()
  const w=this.w=box.width,h=this.h=box.height
  const r=this.dpr=min(devicePixelRatio||1,2)
  if(canvas.width!==round(w*r)||canvas.height!==round(h*r)){
   canvas.width=round(w*r);canvas.height=round(h*r)
  }
 }
 pos(x,n){return [(x-this.center.x)*this.s+this.w*.5,(this.center.n-n)*this.s+this.h*.5]}
 world(u,v){return {x:this.center.x+(u-this.w*.5)/this.s,n:this.center.n-(v-this.h*.5)/this.s}}
 clamp(){
  this.center.x=clamp(this.center.x,-112000,96000)
  this.center.n=clamp(this.center.n,-76000,100000)
 }
 zoom(factor,u=this.w*.5,v=this.h*.5){
  const a=this.world(u,v)
  this.s=clamp(this.s*factor,.0045,5)
  const b=this.world(u,v)
  this.center.x+=a.x-b.x;this.center.n+=a.n-b.n
  this.clamp()
  this.draw()
 }
 fit(p,showRoute=false){
  const car=this.picker.car
  let a=min(p.x,car.x),b=min(p.n,-car.z),c=max(p.x,car.x),d=max(p.n,-car.z)
  if(showRoute)for(const t of this.picker.nav.route){a=min(a,t.x);b=min(b,t.n);c=max(c,t.x);d=max(d,t.n)}
  const scale=min(max(85,this.w-134)/max(120,c-a),max(66,this.h-135)/max(120,d-b))
  this.s=clamp(scale,.002,1.08)
  this.center={x:(a+c)/2,n:(b+d)/2}
  this.draw()
 }
 events(){
  const el=this.canvas,fingers=this.fingers
  const point=e=>{const box=el.getBoundingClientRect();return [e.clientX-box.left,e.clientY-box.top]}
  const metrics=()=>{
   const [a,b]=Array.from(fingers.values())
   return b?[(a[0]+b[0])/2,(a[1]+b[1])/2,max(1,hypot(a[0]-b[0],a[1]-b[1]))]:[...a,1]
  }
  el.addEventListener('wheel',e=>{
   e.preventDefault()
   const delta=e.deltaMode?e.deltaY*26:e.deltaY
   this.zoom(Math.exp(-clamp(delta,-270,270)*.00235),...point(e))
  },{passive:false})
  el.addEventListener('pointerdown',e=>{
   if(e.button!==0)return
   fingers.set(e.pointerId,point(e))
   el.setPointerCapture(e.pointerId)
   this.tap=fingers.size===1?point(e):null
  })
  el.addEventListener('pointermove',e=>{
   if(!fingers.has(e.pointerId))return
   const [x,y]=point(e)
   if(this.tap&&hypot(x-this.tap[0],y-this.tap[1])>6)this.tap=null
   const [l,t,d]=metrics()
   fingers.set(e.pointerId,[x,y])
   const [u,v,w]=metrics()
   this.center.x-=(u-l)/this.s;this.center.n+=(v-t)/this.s
   this.zoom(w/d,u,v)
  })
  const release=e=>{if(fingers.delete(e.pointerId))this.tap=null}
  el.addEventListener('pointerup',e=>{
   const target=this.tap
   if(target&&fingers.has(e.pointerId))this.select(...point(e))
   release(e)
  })
  for(const name of ['pointercancel','lostpointercapture'])el.addEventListener(name,release)
  el.addEventListener('keydown',e=>{
   if(e.key==='Enter'){e.preventDefault();this.select(this.w/2,this.h/2);return}
   if(e.key==='+'||e.key==='=')return this.zoom(1.55)
   if(e.key==='-')return this.zoom(1/1.55)
   const delta={ArrowUp:[0,1],ArrowDown:[0,-1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key]
   if(!delta)return
   e.preventDefault()
   this.center.x+=delta[0]*65/this.s;this.center.n+=delta[1]*65/this.s;this.clamp();this.draw()
  })
  this.view.querySelector('[data-scale=up]').onclick=()=>this.zoom(1.75)
  this.view.querySelector('[data-scale=down]').onclick=()=>this.zoom(1/1.75)
  this.view.querySelector('[data-center]').onclick=()=>{
   const car=this.picker.car
   this.center={x:car.x,n:-car.z};this.s=clamp(this.w/900,.33,1.2);this.draw()
  }
  this.view.querySelector('[data-fit]').onclick=()=>{
   const goal=this.picker.selected
   if(goal)this.fit(goal,this.picker.same())
  }
 }
 // Search all nearby edges at their real deck heights even when zoomed
 // out far enough for the visual layer to have hidden smaller roads.
 roadPoint(p,radius=420){
  if(!this.graph)return
  const {map}=this.bounds,g=this.graph
  let best=Infinity,out
  const seen=new Set()
  for(let a=floor((p.x-radius)/unit);a<=floor((p.x+radius)/unit);a++)
  for(let b=floor((p.n-radius)/unit);b<=floor((p.n+radius)/unit);b++){
   const list=map.get(cell(a,b))
   if(!list)continue
   for(const i of list){
    if(seen.has(i)||g.width[i]<12)continue
    seen.add(i)
    const t=g.points
    for(let j=g.offset[i];j+1<g.offset[i+1];j++){
     const k=2*j,x=t[k],n=t[k+1],dx=t[k+2]-x,dn=t[k+3]-n,sq=dx*dx+dn*dn
     if(sq<.36)continue
     const f=clamp(((p.x-x)*dx+(p.n-n)*dn)/sq,0,1)
     const u=x+dx*f,v=n+dn*f
     const dist=hypot(u-p.x,v-p.n)
     if(dist>radius||dist>=best)continue
     const deck=g.deck[j]+(g.deck[j+1]-g.deck[j])*f
     const width=g.width[i]*.25
     const height=Number.isFinite(p.deck)?abs(p.deck-deck)*14:abs(deck)*3.6
     const score=dist+height+(width<4.6?5.4:0)+(g.flags[i]&128?7:0)
     if(score>=best)continue
     best=score
     out={x:u,n:v,deck,width,heading:Math.atan2(dx,dn),flags:g.flags[i],dist}
    }
   }
  }
  return out
 }
 select(u,v){
  for(const place of this.poi){
   if(u>=place.x0-3&&u<=place.x1+3&&v>=place.y0-6&&v<=place.y1+6){
    if(place.item){this.picker.choose(place.item,false);return}
    break
   }
  }
  let p=this.world(u,v),best=Infinity
  const g=this.graph
  if(g){
   for(const i of this.visible||[]){
    const pt=g.points
    for(let j=g.offset[i];j<g.offset[i+1]-1;j++){
     const k=2*j,x=pt[k],n=pt[k+1],dx=pt[k+2]-x,dn=pt[k+3]-n
     const alpha=clamp(((p.x-x)*dx+(p.n-n)*dn)/(dx*dx+dn*dn||1),0,1)
     const a=x+alpha*dx,b=n+alpha*dn
     const dist=hypot(p.x-a,p.n-b)
     if(dist>max(min(16/this.s,58),g.width[i]/8+2))continue
     const score=dist-((g.flags[i]&32)?.64:0)
     if(score>=best)continue
     best=score
     this.snap={x:a,n:b,deck:g.deck?.[j]+alpha*(g.deck?.[j+1]-g.deck?.[j])}
    }
   }
  }
  if(Number.isFinite(best))p=this.snap
  if(!this.picker.inside(p)){this.note('请在成都范围内选点');return}
  this.note('')
  const road=this.picker.index.roads.near(p.x,p.n)
  this.picker.choose({...p,title:(road?.name||'地图选点')+(p.deck>2.5?' · 高架':''),origin:'pin'},false)
 }
 draw(){
  if(this.pending||!this.picker.openNow)return
  this.pending=requestAnimationFrame(()=>{
   this.pending=null
   if(!this.picker.openNow)return
   this.size()
   this.render()
  })
 }
 gather(){
  const threshold=this.s<.011?8:this.s<.02?7:this.s<.042?6:this.s<.085?5:this.s<.13?4:3
  this.visible=this.nearLinks(this.box,threshold)
 }
 nearLinks({a,b,c,y},threshold){
  const {map,d,all}=this.bounds
  const list=[],keep=(k)=>{
   if(d[4*k]>c||d[4*k+1]>y||d[4*k+2]<a||d[4*k+3]<b)return
   list.push(k)
  }
  if(c-a>13000||y-b>13000){
   for(let rank=threshold;rank<all.length;rank++)for(const i of all[rank])keep(i)
  }else{
   const seen=new Set()
   for(let x=floor(a/unit);x<=floor(c/unit);x++)for(let z=floor(b/unit);z<=floor(y/unit);z++){
    const rows=map.get(cell(x,z))
    if(!rows)continue
    for(const i of rows){
     if(seen.has(i))continue
     seen.add(i)
     if((this.graph.flags[i]&15)>=threshold)keep(i)
    }
   }
  }
  return list
 }
 background(ctx){
  const {a,b,c,y}=this.box
  const groups=[new Path2D(),new Path2D(),new Path2D()]
  const names=[]
  for(const row of this.zones||[]){
   if(row[5]>c||row[7]<a||row[6]>y||row[8]<b||row[1]*this.s**2<5)continue
   const path=groups[row[0]]
   for(const ring of row[9]){
    path.moveTo(ring[0]*.5,ring[1]*.5)
    for(let j=2;j<ring.length;j+=2)path.lineTo(ring[j]*.5,ring[j+1]*.5)
    path.closePath()
   }
   if(row[2]&&row[1]*this.s**2>1250)names.push(row)
  }
  groups.forEach((g,i)=>{
   ctx.fillStyle=['#e0e0d9','#c4d8bb','#acd4dc'][i]
   ctx.fill(g)
  })
  this.places=names.sort((p,q)=>q[1]-p[1])
 }
 roads(ctx){
  const {points:p,offset,flags,width}=this.graph
  const {s}=this
  this.gather()
  const groups=new Map(),arrows=new Path2D()
  for(const edge of this.visible){
   const fl=flags[edge],rank=fl&15
   const r=rank>=8?2:rank>=6?1:0
   const w=clamp(round(max([1.5,2.8,3.8][r],width[edge]*s*.223)),1,54)
   const layer=(fl&32?3:0)+r
   const id=layer*100+w
   if(!groups.has(id))groups.set(id,{path:new Path2D(),layer,w})
   const a=groups.get(id).path
   const start=offset[edge]*2,end=offset[edge+1]*2
   a.moveTo(p[start],p[start+1])
   let last=0
   for(let j=start+2;j<end;j+=2){
    a.lineTo(p[j],p[j+1])
    if(!(fl&16)||s<.72||w<=4)continue
    const dx=p[j]-p[j-2],dn=p[j+1]-p[j-1],length=hypot(dx,dn)
    last+=length*s
    if(last<58)continue
    last=-32
    const x=(p[j]+p[j-2])*.5,n=(p[j+1]+p[j-1])*.5
    const l=3/s/length,u=dx*l,v=dn*l
    arrows.moveTo(x-u-v,n-v+u);arrows.lineTo(x+u,n+v);arrows.lineTo(x-u+v,n-v-u)
   }
  }
  ctx.lineCap='round';ctx.lineJoin='round'
  const paths=Array.from(groups.values()).sort((a,b)=>a.layer-b.layer)
  for(let layer of [0,3]){
   for(const {path,w,layer:z}of paths)if(z>=layer&&z<layer+3){
    ctx.lineWidth=(w+(layer?2:1.26))/s
    ctx.strokeStyle=layer?'#b6b8b1':'#d4d4cb'
    ctx.stroke(path)
   }
   for(const {path,w,layer:z}of paths)if(z>=layer&&z<layer+3){
    ctx.lineWidth=w/s;ctx.strokeStyle=['#fdfcf6','#fffefa','#f7d6a6'][z-layer];ctx.stroke(path)
   }
  }
  ctx.strokeStyle='#afa99bbd';ctx.lineWidth=1.1/s;ctx.stroke(arrows)
 }
 labels(ctx){
  const index=this.picker.index
  this.poi=[]
  const w=this.w,h=this.h
  const block=(x0,x1,y0,y1,item)=>this.poi.push({x0,x1,y0,y1,item})
  const write=(x,n,title,color,size,item,mark=false)=>{
   const [u,v]=this.pos(x,n)
   if(u<12||u>w-12||v<18||v>h-18)return false
   if(title.length>13)return false
   ctx.font=(size>=13?'670 ':'500 ')+size+'px '+css
   const half=ctx.measureText(title).width*.5
   const left=u-half-8,right=u+half+8,top=v-size,bottom=v+size
   if(left<2||right>w-2||this.poi.some(k=>k.x1>left&&k.x0<right&&k.y1>top&&k.y0<bottom))return false
   block(left,right,top,bottom,item)
   ctx.lineJoin='round';ctx.lineWidth=3.5;ctx.strokeStyle='#fbfaf5e8'
   ctx.strokeText(title,u,v);ctx.fillStyle=color;ctx.fillText(title,u,v)
   if(mark){dot(ctx,left+2,v,4.7,'#fff');dot(ctx,left+2,v,3.4,color)}
   return true
  }
  ctx.textAlign='center';ctx.textBaseline='middle'
  const vehicle=this.picker.car
  const [sx,sy]=this.pos(vehicle.x,-vehicle.z)
  block(sx-17,sx+17,sy-17,sy+17)
  if(this.picker.selected){
   const [u,v]=this.pos(this.picker.selected.x,this.picker.selected.n)
   block(u-24,u+24,v-39,v+8)
  }
  if(this.s<.07)for(const [name,[x,n]] of Object.entries(index.districts))write(x,n,name,'#425355',15)
  for(const item of index.entries){
   if(item.id>15&&this.s<.067)continue
   write(item.x,item.n,item.title,'#874527',13,item,true)
  }
  const seen=new Set()
  if(this.s>.055){
   for(const a of this.places||[]){
    if(seen.has(a[2]))continue
    if(write(a[3],a[4],a[2],['#645f52','#3d6340','#2c5e6b'][a[0]],12,{x:a[3],n:a[4],title:a[2]}))seen.add(a[2])
   }
   if(this.graph)for(const r of index.roads.records){
    if(this.s<.16&&r.rank<6||seen.has(r.name)||r.rank===9)continue
    if(write(r.x,r.n,r.name,'#74716a',11,{x:r.x,n:r.n,title:r.name}))seen.add(r.name)
   }
  }
 }
 traces(ctx){
  const {nav,car,selected}=this.picker
  const draw=(points,style,size,dash=[])=>{
   ctx.beginPath()
   for(const pt of points)ctx.lineTo(...this.pos(pt.x,pt.n))
   ctx.setLineDash(dash);line(ctx,style,size);ctx.setLineDash([])
  }
  if(nav.route.length&&this.picker.same()){
   ctx.lineJoin=ctx.lineCap='round'
   draw(nav.route,'#fff',8.4)
   draw(nav.route,jade,5)
   if(selected&&nav.state.offset>10)draw([nav.route.at(-1),selected],pin,2,[4,4])
  }
  if(selected){
   const [u,v]=this.pos(selected.x,selected.n)
   ctx.save();ctx.translate(u,v);ctx.beginPath()
   ctx.moveTo(0,0);ctx.bezierCurveTo(-4,-6,-13,-14,-13,-21)
   ctx.arc(0,-21,13,Math.PI,Math.PI*2)
   ctx.bezierCurveTo(13,-14,4,-6,0,0)
   ctx.strokeStyle='#fff';ctx.lineWidth=3;ctx.stroke();paint(ctx,pin)
   dot(ctx,0,-21,4.5,'#fff')
   ctx.restore()
  }
  const [x,y]=this.pos(car.x,-car.z)
  ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(car.v,car.u)+Math.PI*.5)
  dot(ctx,0,0,20,'#006a632c')
  ctx.beginPath();ctx.moveTo(0,-15);ctx.lineTo(11,10);ctx.lineTo(0,6);ctx.lineTo(-11,10);ctx.closePath()
  ctx.lineJoin='round';line(ctx,'#fff',4);paint(ctx,'#08675f');ctx.restore()
 }
 render(){
  if(!this.w||!this.h)return
  const {ctx,w,h,dpr,s,center:{x,n}}=this
  ctx.setTransform(dpr,0,0,dpr,0,0)
  ctx.fillStyle='#ebeae2';ctx.fillRect(0,0,w,h)
  ctx.save()
  ctx.translate(w*.5,h*.5);ctx.scale(s,-s);ctx.translate(-x,-n)
  this.box={a:x-(w/2+32)/s,c:x+(w/2+32)/s,b:n-(h/2+32)/s,y:n+(h/2+32)/s}
  this.background(ctx)
  if(this.graph)this.roads(ctx)
  ctx.restore()
  this.labels(ctx)
  this.traces(ctx)
  const len=[5,10,20,50,100,200,500,1000,2000,5000,10000,20000].filter(v=>v*s<=92).at(-1)||5
  this.span.textContent=metres(len)
  this.span.style.setProperty('--scale',round(len*s)+'px')
  const fit=this.view.querySelector('[data-fit]')
  fit.hidden=!this.picker.selected
 }
}
