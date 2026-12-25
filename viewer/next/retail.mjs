import {foldTitle} from './find.js'
export class ShopList{
 constructor(all,look){
  this.entries=new Map
  const {view={},near={}}=look
  for(const [key,area] of Object.entries(all))for(const [oid,shops] of Object.entries(area)){
   for(const q of shops){
    const [x,n,w,kind,title,id,delta,gap,entry,u,v]=q
    if(!title)continue
    const [az,d,blocked,confidence]=view[id]||[Math.atan2(v,u)*180/Math.PI,Math.max(7.7,w*1.46),false,0]
    // Street segment w265592587 ends at Renmin South Road. Preserve the
    // original archive and use the official east/west split in this view.
    if(near[id]==='玉林西路'&&x> -693.4&&x<73&&Math.abs(n-(-3077+.026*x))<42)near[id]='玉林东路'
    this.entries.set(id,{key,oid,id,x,n,w,kind,title,delta,gap,entry,angle:az,d,blocked,penalty:confidence,street:near[id],match:foldTitle(title)})
   }
  }
  this.lookup=look
 }
 combine(rows){
  const extra=this.lookup.alias||[],refs=this.lookup.link||{}
  return rows.concat(extra,[['玉林西路',-934.07,-3099.25,'Yulin West Road']]).map(([name,x,n,alias,ref],i)=>{
   if(name==='玉林西路'&&Math.abs(x+310.5)<1&&Math.abs(n+3084.6)<1){name='玉林东路';alias='Yulin East Road'}
   const spot=this.entries.get(refs[i]||ref)
   const note=foldTitle(name)+' '+foldTitle(alias)
   if(spot)return [name,x,n,alias||'',note+' '+spot.id+' '+spot.match+foldTitle(spot.street),spot]
   return [name,x,n,alias||'',note]
  })
 }
 opening(row,aspect){
  const {angle,d,w,x,n}=row
  const u=angle*Math.PI/180
  const lens=Math.max(61,Math.min(81,Math.atan((w+1.47)/(2*d*aspect))*360/Math.PI))
  return [x+d*Math.sin(u),n-d*Math.cos(u),-angle,Math.min(11,Math.atan(.943/d)*180/Math.PI),undefined,lens]
 }
}
