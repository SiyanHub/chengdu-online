// Real outlines in model coordinates. The caps and the outside edges share the
// same font advances and ink box. In the city they are batched into one draw.
import * as T from 'three'
const units=1/4096
export function readType(bytes){
 const buf=bytes instanceof ArrayBuffer?bytes:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)
 const dv=new DataView(buf),count=dv.getUint32(4,true),out=new Map()
 if(dv.getUint32(0)!==0x54595031)throw Error('字形文件不匹配')
 let k=8
 for(let j=0;j<count;j++){
  const code=dv.getUint32(k,true),adv=dv.getUint16(k+4,true)*units
  const n=dv.getUint16(k+6,true),triangles=dv.getUint16(k+8,true),loops=dv.getUint16(k+10,true)
  k+=12
  const pts=new Int16Array(buf,k,n*2),ix=new Uint16Array(buf,k+4*n,triangles)
  k+=4*n+triangles*2
  const rings=new Uint16Array(buf,k,loops)
  k+=loops*2
  let x0=2,x1=-2,y0=2,y1=-2
  for(let a=0;a<pts.length;a+=2){
   x0=Math.min(x0,pts[a]*units);x1=Math.max(x1,pts[a]*units)
   y0=Math.min(y0,pts[a+1]*units);y1=Math.max(y1,pts[a+1]*units)
  }
  out.set(String.fromCodePoint(code),{adv,ix,pts,n,rings,x0,x1,y0,y1})
 }
 if(k!==buf.byteLength)throw Error('字形长度不正确')
 return out
}
export class Lettering{
 constructor(regular,traditional,limit=320000){
  this.limit=limit;this.font=[regular,traditional];this.words=[];this.v=0;this.k=0
  const geom=this.geometry=new T.BufferGeometry
  const bind=(id,a,n=3)=>{geom.setAttribute(id,new T.BufferAttribute(a,n).setUsage(T.DynamicDrawUsage));return a}
  this.position=bind('position',new Float32Array(limit*3))
  this.norm=bind('normal',new Int8Array(limit*3));geom.attributes.normal.normalized=true
  this.color=bind('color',new Uint8Array(limit*3));geom.attributes.color.normalized=true
  this.power=bind('power',new Float32Array(limit),1)
  this.indices=new Uint32Array(limit*4)
  geom.setIndex(new T.BufferAttribute(this.indices,1).setUsage(T.DynamicDrawUsage))
  geom.setDrawRange(0,0)
 }
 clear(){this.words.length=0;this.v=0;this.k=0;this.items=0;this.skipped=0}
 add(x,y,z,ux,uz,text,width,height,tone=0xf8f4e9,glow=1,thick=.033,serif=false,tracking=.084,fixed=false,priority=1){
  if(text&&width>0&&height>0)this.words.push({x,y,z,ux,uz,text:text.replaceAll('∙','·'),width,height,tone,glow,thick,serif,tracking,fixed,priority})
 }
 finish(eye){
  this.v=0;this.k=0;this.items=0;this.skipped=0
  const queue=this.words.filter(a=>{
   if(!eye){a.dist=0;a.rank=-a.height;return true}
   const dx=eye.x-a.x,dz=eye.z-a.z
   if(dx*(-a.uz)+dz*a.ux<-.057)return false
   a.dist=Math.hypot(dx,dz,eye.y-a.y)
   a.rank=a.dist/(Math.min(.88,a.height+.08)*a.priority)
   return a.rank<575&&a.dist<326
  }).sort((a,b)=>a.rank-b.rank)
  for(const entry of queue){
   if(this.limit-this.v<26)break
   if(this.stamp(entry))this.items++
   else this.skipped++
  }
  const g=this.geometry;g.setDrawRange(0,this.k)
  if(!this.k)return 0
  for(const a of Object.values(g.attributes)){
   a.clearUpdateRanges();a.addUpdateRange(0,a.itemSize*this.v);a.needsUpdate=true
  }
  g.index.clearUpdateRanges();g.index.addUpdateRange(0,this.k);g.index.needsUpdate=true
  return this.items
 }
 stamp({x,y,z,ux,uz,text,width,height,tone,glow,thick,serif,tracking,fixed,dist,rank}){
  const face=this.font[+serif]||this.font[0]
  const chars=[]
  let len=0,total=0,cap=0,left=9,right=-9,low=9,high=-9
  for(const c of text){
   const l=face.get(c)||this.font[0].get(c)
   if(!l)return false
   if(l.n){
    chars.push([l,len]);total+=l.n;cap+=l.ix.length
    left=Math.min(left,len+l.x0);right=Math.max(right,len+l.x1)
    low=Math.min(low,l.y0);high=Math.max(high,l.y1)
   }
   len+=l.adv+tracking
  }
  if(total<3||high-low<.001||right-left<.001)return false
  const H=Math.min(height,width*(high-low)/(right-left)*(fixed?5:1.17))
  const W=fixed?width:Math.min(width,height*(right-left)/(high-low)*1.14)
  const a=W/(right-left),b=H/(high-low),xo=-(left+right)*.5*a,yo=-(high+low)*.5*b
  let rim=thick>.002&&rank<147&&dist<77&&this.v+total*5<this.limit&&this.k+cap+total*6<this.indices.length
  if(this.v+total>this.limit||this.k+cap>this.indices.length)return false
  const tint=new T.Color(tone),red=tint.r*255,green=tint.g*255,blue=tint.b*255
  const put=(u,v,off,nx,ny,nz,col,power)=>{
   const i=this.v++,k=3*i,p=this.position,f=this.norm,c=this.color
   p[k]=x+ux*u-uz*off;p[k+1]=y+v;p[k+2]=z+uz*u+ux*off
   f[k]=Math.round(nx*127);f[k+1]=Math.round(ny*127);f[k+2]=Math.round(nz*127)
   c[k]=Math.round(red*col);c[k+1]=Math.round(green*col);c[k+2]=Math.round(blue*col)
   this.power[i]=power
  }
  const A=this.indices,f=units*a,g=units*b
  for(const [L,dx] of chars){
   const {pts,ix,n,rings}=L,v=this.v,s=xo+dx*a
   for(let i=0;i<2*n;i+=2)put(s+pts[i]*f,yo+pts[i+1]*g,thick,-uz,0,ux,1,glow)
   for(let i=0;i<ix.length;i++)A[this.k++]=v+ix[i]
   if(rim){
    let start=0
    for(const end of rings){
     for(let i=start;i<end;i++){
      const h=i+1===end?start:i+1
      const u=s+pts[2*i]*f,p=yo+pts[2*i+1]*g,U=s+pts[2*h]*f,P=yo+pts[2*h+1]*g
      const vx=U-u,vy=P-p,d=Math.hypot(vx,vy)
      if(d<.00001)continue
      const nx=ux*vy/d,nz=uz*vy/d,ny=-vx/d,v=this.v
      put(u,p,-.003,nx,ny,nz,.28,glow*.052)
      put(U,P,-.003,nx,ny,nz,.28,glow*.052)
      put(U,P,thick,nx,ny,nz,.68,glow*.33)
      put(u,p,thick,nx,ny,nz,.68,glow*.33)
      A[this.k++]=v;A[this.k++]=v+1;A[this.k++]=v+2;A[this.k++]=v;A[this.k++]=v+2;A[this.k++]=v+3
     }
     start=end
    }
   }
  }
  return true
 }
}
