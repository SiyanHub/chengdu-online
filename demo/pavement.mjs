import * as T from 'three'
import {Batch,rng} from './kit.mjs'

// Mitred corners join the four sloping streets. Widths below are measured
// from the centre line. Lowered crossings and raised kerbs share the grade.
export function pavement(stage,{decor},width){
 const paths=new Batch('路缘与人行道'),detail=new Batch('盲道与树池')
 const {abs,min,cos,sin,ceil}=Math
 for(const {d,at,angle} of stage.roads.edges){
  const point=(s,w,h)=>{
   const [x,z]=at(s,w)
   return [x,stage.floor(x,-z)+h,z]
  }
  for(const side of [-1,1]){
   const kerb=s=>.117+.094*Math.min(1,Math.max(0,(min(abs(10-s),abs(d-10-s))-1.83)/1.3))
   const count=ceil(d/1.22)
   function strip(w,v,color,mat,y){
    let a,b
    for(let i=0;i<=count;i++){
     const s=i/count
     const pos=k=>{
      const u=s*d+(2*s-1)*k*side
      return point(u,k*side,y(u,k))
     }
     const c=pos(w),e=pos(v)
     if(i>0)paths.quad(...(side===1?[a,b,e,c]:[a,c,e,b]),color,mat)
     a=c;b=e
    }
   }
   strip(width,width+.24,0xb2b1aa,1,kerb)
   strip(width+.24,width+1,0x92958d,3,kerb)
   strip(width+1,width+2.5,0xb2b4ae,3,kerb)
   strip(width+2.5,width+4.45,0xa3a39b,3,kerb)
   strip(width+4.45,width+5.1,0xbcc1ba,1,kerb)
   strip(width+5.1,12.72,0xb5b7af,3,(s,w)=>kerb(s)+(.04-kerb(s))*Math.min(1,(w-width-5.1)/1.82))
   if(side>0)for(let i=0;i<4;i++)strip(12.72+2.35*i,12.72+2.35*(i+1),i===0?0x8e948b:0xbcbdb4,3,()=>.04)
   for(let s=0;s<d-.01;s+=1.12){
    const k=min(s+1.12,d)
    paths.quad(point(s,side*width,-.07),point(s,side*width,kerb(s)),point(k,side*width,kerb(k)),point(k,side*width,-.07),0x8a8c82,1)
   }
   // Slim tactile strip. A contrasting tile and two bright ribs are
   // legible up close without creating subpixel flicker in flight.
   function band(s,k,w,v,c,h){
    const p=(x,z)=>point(x,z*side,kerb(x)+h)
    detail.quad(p(s,w),p(s,v),p(k,v),p(k,w),c)
   }
   for(let s=13.1;s<d-13.1;s+=2.22){
    const k=min(d-13.1,s+2.198)
    band(s,k,7.13,7.47,0xbb9855,.018)
    for(const w of [7.17,7.37])band(s,k,w,w+.052,0xd5b875,.024)
   }
   for(const s of [10,d-10])for(let i=-3;i<=3;i++)band(s+i*.4-.18,s+i*.4+.18,6.02,6.391,0xd4ab65,.018)
   for(let s=17;s<d-15;s+=18.66){
    const [x,y,z]=point(s,side*(width-.293),.122)
    detail.box(x,y,z,.6,.017,.294,0x454644,0,undefined,angle)
    for(let i=-2;i<=2;i++)detail.box(x+cos(angle)*i*.102,y+.017,z+sin(angle)*i*.102,.055,.02,.225,0x222828,0,undefined,angle)
   }
  }
 }
 paths.mesh(decor,'city',false);detail.mesh(decor,'plain',false)
}

// These are fictional corner shops outside the research models. Text is
// batched in a single small atlas. The aspect ratio is stable on narrow bays.
export function signs(stage,decor,list){
 const rng1=rng(713+stage.code)
 const names=['锦城面馆','书  局','鲜花铺','便利店','槐树下茶社','小满抄手','钟表修理','街坊小馆','早点','手作工坊','豆汤饭','茶  舍','川西小厨','烧麦铺','钟水饺','柚子烘焙','糖画铺','邮  局','日杂铺','街角咖啡','竹编店','豆花饭','小吃店','杂货铺']
 const bg=['#275047','#594636','#924032','#334653','#443d36','#325742','#654032','#535866']
 const canvas=document.createElement('canvas')
 canvas.width=2048;canvas.height=1024
 const ctx=canvas.getContext('2d')
 ctx.textAlign='center';ctx.textBaseline='middle'
 for(const [i,name]of names.entries()){
  const x=(i%4)*512,y=(i>>2)*160
  ctx.fillStyle=bg[(i*5+stage.code)%bg.length]
  ctx.fillRect(x,y,512,160)
  ctx.strokeStyle='#ecdaab97';ctx.lineWidth=3;ctx.strokeRect(x+7,y+8,498,144)
  ctx.font='700 96px "Noto Serif SC","Microsoft YaHei",serif'
  ctx.fillStyle='#fff2cf';ctx.fillText(name,x+256,y+83,445)
 }
 const pieces=new Batch('商铺灯箱')
 for(const [a,b,c,d]of list){
  const i=Math.floor(rng1()*names.length),u=(i%4)*.25,v=1-(i>>2)*160/1024
  const k=pieces.p.length/3
  for(const [pt,s,h]of [[a,.001,154],[b,.249,154],[c,.249,6],[d,.001,6]])pieces.vertex(...pt,u+s,v-h/1024,0xffffff,0)
  pieces.i.push(k,k+1,k+2,k,k+2,k+3)
 }
 const m=pieces.mesh(decor,'plain',false)
 const t=new T.CanvasTexture(canvas)
 t.anisotropy=8;t.colorSpace=T.SRGBColorSpace
 m.material.dispose()
 m.material=new T.MeshBasicMaterial({map:t,side:T.DoubleSide})
}
