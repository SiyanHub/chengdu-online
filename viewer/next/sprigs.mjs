/* Leaf clusters for the small twigs of three types of broadleaves and conifers.
   Procedural material with a stem, venation, bilateral shading and gaps. */
import * as T from 'three';
const loaded=[];
export function sprig(type){
 if(loaded[type])return loaded[type];
 const n=192,rgba=new Uint8Array(n*n*4);
 let seed=41+type*133;
 const dice=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 // The grey level modulates the instance's live canopy colour.
 for(let j=0;j<rgba.length;j+=4)rgba[j]=rgba[j+1]=rgba[j+2]=210;
 const put=(i,c,e)=>{
  rgba[i]=Math.min(255,c*.989);rgba[i+1]=Math.min(255,c);
  rgba[i+2]=Math.min(255,c*.91);rgba[i+3]=255
 };
 function stroke(ax,ay,bx,by,w,c,style=0){
  const dx=bx-ax,dy=by-ay,inv=1/(dx*dx+dy*dy+.00001);
  const x0=Math.max(3,Math.floor(n*(Math.min(ax,bx)-w)));
  const x1=Math.min(n-3,Math.ceil(n*(Math.max(ax,bx)+w)));
  const y0=Math.max(0,Math.floor(n*(Math.min(ay,by)-w)));
  const y1=Math.min(n-2,Math.ceil(n*(Math.max(ay,by)+w)));
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const X=(x+.5)/n-ax,Y=(y+.5)/n-ay;
   const u=(dx*X+dy*Y)*inv;if(u<0||u>1)continue;
   const v=(dx*Y-dy*X)*Math.sqrt(inv)/w,ab=Math.abs(v);
   if(!style){if(ab<1.-.39*u)put((y*n+x)*4,c);continue}
   const r=style===1?Math.sin(Math.PI*u)**.73:style===2?Math.min(1.,1.26*u)*Math.min(1.,Math.sqrt(1.-u)*2.55):Math.sin(Math.PI*u)**.45;
   if(ab>r)continue;
   const vein=(ab<.053||((6.*u-1.372*ab)%1+.02)<.067&&u>.25&&u<.79);
   put((y*n+x)*4,c*(.774+.22*u+.082*Math.sin(5.*v)+.066*dice())+(vein?30:0))
  }
 }
 const needle=type===3,ginkgo=type===2;
 stroke(.51,.0,.47,.74,.012,105);
 for(let side of [-1,1]){
  for(let i=0;i<3;i++){
   const h=.125+i*.181+side*.034;
   const x=.51-h*.046;
   const vx=(.41-.071*i)*side,vy=.16+dice()*.076;
   stroke(x,h,x+vx,h+vy,.011,145);
   const count=needle?16:8;
   for(let j=0;j<count;j++){
    const t=(j+1)/count*.94,a=x+vx*t,b=h+vy*t;
    const f=j%2?-1:1;
    const ang=Math.atan2(vy,vx)+(1.17-.48*t)*f;
    const l=needle?.123:.104+dice()*.092;
    stroke(a,b,a+l*Math.cos(ang),b+l*Math.sin(ang),l*(needle?.086:ginkgo?.407:.277),182+dice()*91,needle?3:ginkgo?2:1);
   }
  }
 }
 for(let j=0;j<7;j++){
  const a=Math.PI*(.25+.5*j/6);
  const h=.64+dice()*.14;
  stroke(.47,h,.47+.257*Math.cos(a),h+.21*Math.sin(a),needle?.023:.066,dice()*70+186,needle?3:ginkgo?2:1)
 }
 // Small, fully opaque corner used only by the bark.
 for(let y=0;y<12;y++)for(let x=0;x<12;x++)put((y*n+x)*4,255);
 const m=new T.DataTexture(rgba,n,n);m.name=['阔叶枝梢','乔木枝梢','银杏枝梢','针叶枝梢'][type];
 m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter;m.anisotropy=2;m.generateMipmaps=true;m.needsUpdate=true;
 loaded[type]=m;return m
}
