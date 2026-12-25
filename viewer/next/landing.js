import * as T from 'three'
const $=id=>document.getElementById(id),rad=Math.PI/180
// Pick the surface currently being drawn. Elevated streets keep their vertical
// level. A tap on a wall resolves to the nearest outside edge or a known road
// and explains the adjustment. Final clearance is checked by the walker.
export class LandingTool{
 constructor(info){
  Object.assign(this,info)
  this.active=false;this.pip=$('dropPip');this.bar=$('dropBar')
  this.button=$('chooseStreet');this.read=$('dropRead')
  this.pointer=null;this.last=0
  this.button.onclick=()=>this.toggle()
  $('cancelDrop').onclick=()=>this.stop()
  this.canvas.addEventListener('pointermove',e=>{
   if(!this.active)return
   this.pointer={clientX:e.clientX,clientY:e.clientY}
   if(e.buttons||e.pointerType==='touch'){this.pip.hidden=true;return}
   this.preview()
  })
  this.canvas.addEventListener('pointerleave',()=>{this.pointer=null;this.pip.hidden=true})
 }
 toggle(){
  if(this.active){this.stop();return}
  if(this.foot.active)return
  this.dismiss()
  this.active=true
  this.ctr.stop()
  this.button.setAttribute('aria-pressed','true')
  this.bar.hidden=false;this.pip.hidden=true
  document.body.classList.add('pickingStreet')
  this.pointer=null
  this.wayfinding.locate().then(()=>this.preview())
 }
 stop(){
  if(!this.active)return
  this.active=false
  this.pointer=null;this.pip.hidden=true;this.bar.hidden=true
  document.body.classList.remove('pickingStreet')
  this.button.setAttribute('aria-pressed','false')
 }
 hit(x,y){
  const extra=[]
  for(const g of this.streets.loaded.values())if(g.visible)
   for(const m of g.children)if(m.visible&&m.name!=='Markings')extra.push(m)
  for(const g of this.sport.loaded.values())if(g.visible)for(const m of g.children)if(m.visible)extra.push(m)
  for(const t of this.tiles.tiles.values())if(t.land?.visible){
   for(const m of t.land.children)if(m.name==='Decks'&&m.visible)extra.push(m)
  }
  this.ctr.cast(x,y)
  return this.tiles.intersect(this.ctr.ray,false,{extra})
 }
 // Resolve roof, arch and railing clicks onto the proper gallery.
 // Values follow scripts/anshun_fine.py and scripts/queplot.py in metres.
 deck(h,raw){
  const obj=h.object,d=obj.userData.place
  if(d?.use!=='bridge')return
  const ans=d.arcade||d.oid==='w842690147'
  if(!ans&&d.oid!=='w1149685190')return
  const theta=d.arcade?Math.PI/2:ans?Math.acos(.2975):.88018628418365
  const c=Math.cos(theta),s=Math.sin(theta),origin=obj.position
  const a=h.point.x-origin.x,b=origin.z-h.point.z
  const half=ans?38.73:33.5
  const u=T.MathUtils.clamp(a*c+b*s,-half,half)
  if(!ans&&Math.abs(a*c+b*s)>half+5)return
  const side=ans?6.76:3.53
  const v=-a*s+b*c>0?side:-side
  const x=origin.x+u*c-v*s,n=-origin.z+u*s+v*c
  const t=Math.abs(u)
  const y=origin.y+(ans?(t<=17?10.14:t<=20?10.14-.5*(t-17):t<=21.5?8.64:t<23.7?8.64-.5*(t-21.5):7.54)+.16:2.063)
  const forward=(Math.sin(raw)*c+Math.cos(raw)*s>=0)?1:-1
  const dir=Math.abs(u)>24?-Math.sign(u):forward
  const yaw=Math.atan2(c*dir,s*dir)
  return {coords:[x,n,yaw/rad,3.8,y-this.ht(x,n),71],point:new T.Vector3(x,y,-n),hit:h,
    wall:false,water:false,bridge:true,label:obj.name,title:obj.name,note:'进入桥廊',faceToward:null}
 }
 position(e){
  const h=this.hit(e.clientX,e.clientY)
  if(!h)return {message:'请指向地面'}
  const v=h.point,eye=this.camera.position
  let x=v.x,n=-v.z
  const k=Math.round(x/4096)+'_'+Math.round(n/4096)
  if(!this.tiles.cfg.tiles[k])return {message:'位置超出市域'}
  if(!Number.isFinite(v.y))return {message:'没有可用地面'}
  const normal=h.face?.normal,raw=-this.ctr.bearing
  const bridge=this.deck(h,raw)
  if(bridge)return bridge
  let offset=v.y-this.ht(x,n)
  const kind=h.object.name,roof=h.object.userData.rows&&kind!=='Anshun_Bridge'&&kind!=='Decks'
  const wall=!!roof||normal&&Math.abs(normal.y)<.6
  const water=!wall&&offset<1.3&&kind!=='Decks'&&kind!=='Anshun_Bridge'&&this.foot.mask.water(x,-n)
  const road=this.wayfinding.closest(x,n,raw,76)
  let gaze=raw,label='',note=''
  const preview=v.clone()
  const facing=!!wall
  if(wall||water){
   const edge=normal&&Math.abs(normal.y)<.36
   if(wall&&edge){
    const side=(eye.x-x)*normal.x+(eye.z+n)*normal.z>=0?1:-1
    x+=side*normal.x*3.6;n-=side*normal.z*3.6
   }else if(road&&road.distance<63){
    const ox=Math.cos(road.axis),on=-Math.sin(road.axis)
    const side=((x-road.x)*ox+(n-road.n)*on>=0?1:-1)
    const dist=road.item.rank>2?Math.max(2,road.width*.5+1.24):0
    x=road.x+side*dist*ox;n=road.n+side*dist*on
   }else if(water)return {message:'水面无法站立，请点岸边或桥面'}
   if(facing&&Math.hypot(x-v.x,n+v.z)>1)gaze=Math.atan2(v.x-x,-v.z-n)
   note=water?'移到岸边':'寻找楼下空地'
   offset=undefined
   preview.set(x,this.ht(x,n),-n)
  }else{
   if(road&&road.distance<road.width*.5+6)gaze=road.axis
   if(kind==='Decks'||kind==='Anshun_Bridge')note='进入桥面'
   if(Math.abs(offset)>42||h.object.parent===this.tiles.bg)offset=undefined
  }
  const name=this.wayfinding.near(x,n)?.name
  label=name|| (wall?'楼下':water?'岸边':kind==='Anshun_Bridge'?'安顺廊桥':'在此步行')
  const coords=[x,n,gaze/rad,facing?8:3,offset,this.camera.aspect<1?74:68]
  return {coords,point:preview,hit:h,wall:!!wall,water:!!water,title:name||'',label,note,faceToward:facing?[v.x,-v.z]:null}
 }
 preview(){
  if(!this.active||!this.pointer||this.queued)return
  this.queued=true
  requestAnimationFrame(()=>{
   this.queued=false
   if(!this.active||!this.pointer||this.ctr.engaged||this.ctr.hands.size||this.busy()){this.pip.hidden=true;return}
   const m=this.pointer,here=this.position(m)
   if(!this.active)return
   this.pip.hidden=false;this.last=performance.now()
   this.pip.classList.toggle('invalid',!here.coords)
   this.pip.classList.toggle('aside',m.clientX>innerWidth-176)
   this.pip.style.transform='translate('+m.clientX+'px,'+m.clientY+'px)'
   this.read.textContent=here.message||here.note||here.label
  })
 }
 render(){
  if(!this.active)return
  if(this.ctr.engaged||this.busy())this.pip.hidden=true
  else if(performance.now()-this.last>85)this.preview()
 }
 drop(e){
  if(this.foot.active||this.busy())return
  if(this.ctr.engaged)this.ctr.stop()
  const a=this.position(e)
  if(!a.coords){this.flash(a.message,2600);return}
  this.stop();this.toStreet(a)
 }
}