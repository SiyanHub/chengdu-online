// Conversion of the live modelling rules into an editable, camera-independent
// assembly. True local offsets are applied before float conversion. The
// original indexed shell is always separable from inferred exterior details.
import {Panels} from './workshop.mjs'
import {variant} from './roofs.mjs'
import {opening} from './homes.mjs'
import {cabinSlot} from './cottage.mjs'
import {modernGrid,late} from './towerbay.mjs'
import {earlier,coat,finishes} from './aptstyle.mjs'
import {decorate} from './envelope.mjs'
import {overlaps} from './storefront.mjs'
import {fitting} from './fittings.mjs'
import {Lettering} from './letters.mjs'

const glazing=[0x465957,0x45575c,0x4a6269,0x527078,0x516771,0x40535c,0x758480,0x839191,0x4b6066,0x48585d]
const curtain=[0x608196,0x55788b,0x526d7d,0x5c7a89,0x56737f,0x485f71,0x5a7683,0x738894]
const zero=[0,0,0]
export const pivot=row=>[row[10],row[9]-500,-row[11]]
export const delta=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]]
function windowSlot(h,e,k,f,design){
 const small=h.mode===1
 if(h.form>=9&&h.form<=11){
  const high=h.form===9,club=h.form===11
  if(high&&e.bays<2)return
  const hall=high&&(k+Math.floor(e.bays*.5))%4===0
  return [club?.377:high?hall?.236:.385:.337,.522,club?.369:high?hall?.294:.371:.314,0,2,0x5d4838]
 }
 if(small&&h.form>=7){
  const {blank,shape,lo,hi,hall,screen,town}=cabinSlot(h,e,k,f)
  if(blank)return
  return [shape,(lo+hi)/2,(hi-lo)/2,0,screen?1:hall?3:2,town?0xa9a69b:0x644834]
 }
 if(h.mode<4){
  const {blank,stairs,balcony,bayWindow,shape,band,slot,span}=opening(h,e,k)
  if(blank)return
  const aged=earlier(design),recent=late(design)
  let low=stairs?(aged?.0965:.197):small?.318:.325
  let high=stairs?(aged?.8795:.779):small?.813:.856
  let half=shape,move=0
  if(recent&&!balcony){
   const modern=modernGrid(design,stairs,bayWindow,slot,span,k)
   low=modern.start;high=modern.end;half=modern.width;move=modern.shift
  }
  if(balcony&&(f>0||recent)){low=.084;high=.887}
  const panes=recent?(design>=22||stairs||!bayWindow&&!balcony?2:3):stairs?1:bayWindow||balcony||band===3?3:2
  return [half,(low+high)/2,(high-low)/2,move,panes,finishes[design]?.[2]??(h.mode===3?0x485355:0xa5a69e)]
 }
 if(h.mode===4)return [.488,.52,.444,0,2,0x89989d]
 if(h.mode===5)return [.484,.64,.173,0,3,0x7c8787]
 if(h.mode===6)return [.392,.49,.36,0,4,0x78332a]
 if(h.mode===7)return [.398,.542,.302,0,3,0xc3c7b8]
 if(h.mode===8)return [.414,.542,.33,0,3,0x768082]
}
function windows(h,panels){
 if(!h.floors||h.form===27&&panels.lod>=2)return
 const design=coat(h),fd=(h.top-h.base)/h.floors
 if(fd<1.55||fd>13.5)return
 const r=variant(h.id)
 const low=Math.max(0,Math.ceil((h.foot-h.base)/fd-.003))
 for(const [j,e] of h.edge.entries()){
  const D=e.len/e.bays
  if(e.len<1.31||D<.94)continue
  for(let k=0;k<e.bays;k++){
   for(let f=low;f<h.floors;f++){
    const slot=windowSlot(h,e,k,f,design)
    if(!slot)continue
    const [w,y,height,shift,panes,frame]=slot
    const center=(k+.5+shift)*D
    if(f===0&&(overlaps(e,center,2*w*D)||j===h.porch?.j&&Math.abs(center-h.porch.x)<h.porch.w*.5+w*D+.1||h.mode===5&&e.len>10&&Math.abs(center-e.len*.5)<w*D+2||h.mode===7&&e===h.main&&Math.abs(center-e.len*.5)<w*D+1.82))continue
    const shade=h.mode===4?curtain:glazing
    const color=shade[Math.floor(r(k*527+f*89,j+1,31)*shade.length)]
    panels.light(e.sx+e.ux*center,h.base+(f+y)*fd,e.sz+e.uz*center,e.ux,e.uz,2*D*w,2*fd*height,.022,color,panes,frame)
   }
  }
 }
 panels.flush()
}
export function wallPaint(h){
 if(!h)return
 const code=coat(h)
 if(code===9||code===10||code===11)return 0xd6b186
 if(code===19)return 0xe1c7a3
 if(h.mode===4)return 0x78888c
 const c=finishes[code]
 if(c)return earlier(code)?c[4]:code===20?c[1]:code===21?0xadb1ae:code===22?0xe2e0d6:0x9c988f
}
const names={chair:'椅子',teatable:'小桌',terracotta:'陶盆',verbena:'马鞭草',ivy:'常春藤',jadevine:'藤蔓',canopy:'花槽',jade:'盆栽',crimson:'灯笼',chalk:'小黑板'}
export class Builder{
 constructor(file,fonts,sample){
  this.file=file;this.fonts=fonts;this.sample=sample;this.stock=new Map
 }
 ornament(id,origin,parts){
  const output=this.file
  if(!parts.length)return
  const root=output.node(id,'外摆与挂件',{estimated:true});let i=0
  for(const [x,y,z,u,v,label,k=1] of parts){
   if(k<=0)continue
   const reuse=this.stock.get(label)
   const node=output.node(root,(names[label]||label)+' '+(++i),undefined,delta([x,y,z],origin),{reuse,scale:k,yaw:Math.atan2(v,u)})
   if(reuse==null){
    const g=fitting(label)
    output.mesh(node,g,0,g.index.count,zero)
    g.dispose();this.stock.set(label,node)
   }
   output.total.fixtures++
  }
 }
 detail(id,h,origin,lod){
  const file=this.file,base={...h,sample:this.sample}
  const roof=new Panels(file,id,'屋脊与屋顶设备',origin,lod)
  decorate(base,lod,roof.box,null,1)
  roof.flush()
  const sashes=new Panels(file,id,'开窗与窗格',origin,lod)
  windows(base,sashes)
  if(lod<1)return
  const items=[],front=new Panels(file,id,'外檐、入口与阳台',origin,lod)
  let letters
  const mark=(x,y,z,...rest)=>{
   letters??=this.letters??=new Lettering(...this.fonts,260000)
   letters.add(x-origin[0],y-origin[1],z-origin[2],...rest)
  }
  mark.prop=(...args)=>items.push(args)
  mark.lamp=()=>{}
  decorate(base,lod,front.box,null,2,mark)
  front.flush()
  if(letters){
   if(letters.finish(null)){
    const words=letters.words.map(a=>a.text)
    const name=file.node(id,'楼号与沿街字牌',{estimated:true,text:words})
    file.mesh(name,letters.geometry,0,letters.k,zero)
    file.total.letters+=letters.items
   }
   letters.clear()
  }
  if(lod>=3)this.ornament(id,origin,items)
 }
}
