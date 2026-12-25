/* A metrically normalized crown. The same woody skeleton drives the close trees, the view atlas
   for distant trees, and the static GLB examples. No billboard is used for a close tree. */
import * as T from 'three';
import {sprig} from './sprigs.mjs';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),TAU=Math.PI*2;
export const palette=[0x607645,0x879758,0xc49c48,0x4e6c53];
export function crown(species,level=1){
 let seed=8039+species*177;
 const r=()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296};
 const broad=species===0,light=species===1,ginkgo=species===2,fir=species===3;
 const leaf=[],twig=[],spurs=[];
 const points=[],N=[],K=[],idx=[],uv=[];
 const put=(p,n,a,b,c,u=.018,v=.018)=>{uv.push(u,v);points.push(p.x,p.y,p.z);N.push(n.x,n.y,n.z);K.push(a,b,c)};
 function wood(a,b,r0,r1,steps=5){
  const dir=b.clone().sub(a).normalize();
  if(dir.lengthSq()<.5)return;
  const right=V().crossVectors(dir,Math.abs(dir.z)<.8?V(0,0,1):V(0,1,0)).normalize(),f=V().crossVectors(right,dir);
  const start=points.length/3;
  for(let i=0;i<steps;i++){
   const angle=i/steps*TAU,n=right.clone().multiplyScalar(Math.cos(angle)).addScaledVector(f,Math.sin(angle));
   put(a.clone().addScaledVector(n,r0),n,.15,.103,.055);
   put(b.clone().addScaledVector(n,r1),n,.34,.24,.13);
   const j=start+i*2,k=start+((i+1)%steps)*2;
   idx.push(j,j+1,k,k,j+1,k+1)
  }
 }
 const root=V(0,-.027,0),fork=V(.007,.265,.013);
 wood(root,V(.003,.071,.002),.021,.014,7);wood(V(.003,.065,.002),fork,.014,.011,7);
 let prev=fork;
 const len=fir?32:ginkgo?19:broad?14:15;
 const arc=2.399964;
 for(let k=0;k<len;k++){
  const f=(k+.25)/len;
  const a=arc*k+r()*.53,rad=fir?(1.-f)*.315+.027:ginkgo?.212*Math.sqrt(1-f*f)+.018:broad?.265*Math.sqrt(1.-(f*.98)**3):.218*Math.sin(.36+2.57*f)**.64+.042;
  const origin=V(.011*Math.sin(k*.78),.269+f*(fir?.684:.56),.014*Math.cos(k*.63));
  const f0=.011-f*.0075;
  wood(prev,origin,f0*1.13,f0,5);prev=origin;
  const horiz=rad*(.66+r()*.29);
  const point=V(Math.cos(a)*horiz,origin.y+(fir?-.027:.063)+r()*.077,Math.sin(a)*horiz);
  const inner=point.clone().lerp(origin,.57);inner.y+=fir?0:.027;inner.x+=(r()-.5)*.078;
  wood(origin,inner,f0*.66,.005,4);wood(inner,point,.005,.0019,4);
  const branches=fir?4:6;
  for(let j=0;j<branches;j++){
   const angle=a+(j%2?-1:1)*(.26+r()*.86);
   const reach=.046+r()*.082;
   const parent=point.clone().lerp(inner,(j+.5)/branches*.85);
   const end=parent.clone().add(V(reach*Math.cos(angle),fir?-.014+r()*.032:r()*.074+.017,reach*Math.sin(angle)));
   if(level>1||j%2===0)wood(parent,end,.0027,.0009,3);
   spurs.push([end,angle,f]);
  }
 }
 const tip=V(.018,.945,-.005);
 wood(prev,tip,.005,.001,4);
 for(let i=0;i<8;i++)spurs.push([tip.clone().add(V(Math.cos(i)*.039,-r()*.052,Math.sin(i)*.041)),arc*i,1]);
 // Group fine twigs before distributing the leaf patches.
 for(const [p,a,f] of spurs){
  const size=(ginkgo?.077:fir?.053:.092)*(.79+.37*r());
  const n=level===2?5:level===1?4:3;
  for(let j=0;j<n;j++){
   const t=TAU*j/n+r(),rw=size*(.14+r()*.61);
   const b=p.clone().add(V(Math.sin(t)*rw,(r()-.42)*size,Math.cos(t)*rw));
   if(level>=1)wood(p,b,.00138,.00048,3);
   twig.push([b,size*(.56+.41*r())])
  }
 }
 for(const [p,rad] of twig){
  const n=level===2?10:level===1?7:4;
  for(let j=0;j<n;j++){
   const p0=r()*TAU,sy=r()*2-1,sx=Math.sqrt(1.-sy*sy);
   const axis=V(Math.cos(p0)*sx,sy*.86,Math.sin(p0)*sx);
   const root=p.clone().lerp(V(p.x*.89,p.y-.037,p.z*.89),r()*.52).addScaledVector(axis,rad*(.26+r()*.372));
   const shaft=axis.clone().multiplyScalar(.72).add(V(p.x,.166,p.z).multiplyScalar(1.81)).normalize();
   const normal=V(p.x,(p.y-.595)*1.57,p.z).normalize().multiplyScalar(.72)
     .addScaledVector(axis,.68).add(V(0,.36,0)).normalize();
   const roll=TAU*r();
   const main=V().crossVectors(shaft,V(Math.sin(roll),Math.cos(roll),r()-.5)).normalize();
   const L=(level===2?1.08:level===1?1.17:1.61)*rad*(.69+.56*r());
   const v=points.length/3;
   const tip=root.clone().addScaledVector(shaft,L);
   const tone=(.589+.51*r())*Math.max(.43,Math.min(1.26,.258+root.y*.39+Math.hypot(root.x,root.z)*1.21+normal.y*.23));
   const leafCorner=(p,side,at,light)=>{
    const a=tone*light;
    put(p.clone().addScaledVector(main,side*L*.456),normal,a,a*1.026,a*.916,side<0?.032:.968,at);
   };
   leafCorner(root,-1,0,.743);leafCorner(root,1,0,.686);
   leafCorner(tip,1,1,1.18);leafCorner(tip,-1,1,1.245);
   idx.push(v,v+1,v+2,v,v+2,v+3);
  }
 }
 const g=new T.BufferGeometry();
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('position',new T.Float32BufferAttribute(points,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));
 g.setAttribute('color',new T.Float32BufferAttribute(K,3));g.setIndex(idx);
 g.computeBoundingBox();let a=g.boundingBox;
 const R=Math.max(a.max.x,-a.min.x,a.max.z,-a.min.z);
 g.scale(.36/R,1/a.max.y,.36/R);g.computeBoundingSphere();
 return g;
}
export function orchard(renderer){
 // Four species by four true orthographic elevations. Store light-independent normal/occlusion.
 const size=320,N=4;
 const rt=new T.WebGLRenderTarget(size*N,size*N,{depthBuffer:true,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 rt.texture.generateMipmaps=true;
 const cam=new T.OrthographicCamera(-.59,.59,.59,-.59,.1,10);
 const group=new T.Scene();
 const mat=new T.ShaderMaterial({uniforms:{alphaLeaf:{value:null}},vertexColors:true,side:T.DoubleSide,
  vertexShader:`varying vec2 st;varying vec3 face;varying vec3 tint;void main(){st=uv;face=normalMatrix*normal;tint=color;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform sampler2D alphaLeaf;varying vec2 st;varying vec3 face;varying vec3 tint;void main(){vec4 color=texture2D(alphaLeaf,st);if(color.a<.385)discard;vec3 n=normalize(face);float bark=step(.02,tint.r-tint.g);float ao=tint.r*color.g;gl_FragColor=vec4(n.xy*.5+.5,mix(.155+.80*ao,.02+.22*ao,bark),1.);}`});
 const bg=renderer.getClearColor(new T.Color()),alpha=renderer.getClearAlpha(),old=renderer.getRenderTarget();
 const vp=renderer.getViewport(new T.Vector4());
 renderer.setRenderTarget(rt);renderer.setClearColor(0,0);renderer.clear();
 renderer.autoClear=false;
 for(let i=0;i<4;i++){
  mat.uniforms.alphaLeaf.value=sprig(i);
  const g=crown(i,2),m=new T.Mesh(g,mat);group.add(m);
  for(let j=0;j<4;j++){
   const a=j*Math.PI/6;
   cam.position.set(0,.5+Math.sin(a)*4,Math.cos(a)*4);
   cam.lookAt(0,.5,0);cam.updateMatrixWorld();
   rt.viewport.set(i*size,j*size,size,size);renderer.setRenderTarget(rt);
   renderer.render(group,cam)
  }
  group.remove(m);g.dispose()
 }
 renderer.autoClear=true;renderer.setRenderTarget(old);renderer.setViewport(vp);renderer.setClearColor(bg,alpha);
 mat.dispose();return rt;
}