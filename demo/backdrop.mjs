import * as T from 'three'
import {Batch,rng} from './kit.mjs'
import {env} from '../viewer/next/atmosphere.js'

// Fictional scenery outside the walkable bounds. Keep it out of the street
// survey, the picker and collision tests. All layers share the stage's grade.
const {min,max,floor,abs,sin,cos,hypot,PI}=Math
const clamp=(t,a,b)=>min(b,max(a,t))
export function backdrop(stage,decor,plants){
 const [l,r,b,t]=stage.box
 const rnd=rng(1919+stage.code),pick=a=>a[floor(rnd()*a.length)]
 const rural=stage.id==='town'
 const central=stage.id==='daci'||stage.id==='kuanzhai'
 const parkland=stage.id==='nature'||stage.id==='caotang'||stage.id==='home'
 const plain=new Batch('远郊'),district=new Batch('远处街坊'),streets=new Batch('远处街巷')
 const edge=(x,z)=>hypot(max(l-x,0,x-r),max(b-z,0,z-t))
 const level=(x,z)=>stage.floor(x,-z)-.7-min(1,max(0,edge(x,z)-150)/500)*5
 // The coarse band starts beneath the last few rows of the local mesh.
 const cell=52
 for(let i=-28;i<=28;i++)for(let j=-28;j<=28;j++){
  const x=i*cell,z=j*cell
  if(edge(x,z)<113)continue
  const pt=(u,v)=>[u,level(u,v),v]
  const shade=pick(rural?[0x789261,0x97a971,0x8c9b60,0x73855c]:[0x73856a,0x8b997e,0x8f957d,0x94957d,0x879075])
  plain.quad(pt(x,z),pt(x,z+cell),pt(x+cell,z+cell),pt(x+cell,z),shade)
  if(edge(x,z)>880)continue
  const road=(u,v)=>[u,level(u,v)+.24,v]
  if(i%2===0)streets.quad(road(x-4,z),road(x-4,z+cell),road(x+4,z+cell),road(x+4,z),0x697071)
  if(j%3===0)streets.quad(road(x,z-6),road(x,z+6),road(x+cell,z+6),road(x+cell,z-6),0x686d6d)
 }
 plain.mesh(decor,'plain',false);streets.mesh(decor,'plain',false)
 const homes=[0xb8af9f,0x998677,0xb9aa93,0xb2a498,0xb8b5ae,0xa29584,0x98816e]
 const blue=[0x96a8ad,0x7c8c95,0x829da1,0x758998]
 for(let i=-22;i<22;i++)for(let j=-22;j<22;j++){
  const x=cell*(i+.42+.17*rnd()),z=cell*(j+.41+.18*rnd())
  const d=edge(x,z)
  if(d<80||d>920)continue
  const type=Math.sin(i*.57)*Math.cos(j*.66)
  const park=rnd()<(rural?.61:parkland?.27:.18)||type<-.61
  if(d<230){
   const n=park?16:5
   for(let m=0;m<n;m++){
    const u=park?x+rnd()*31-15:x+19.5,v=z+rnd()*32-16
    plants.push([u,-v,level(u,v)-.6,6.8+rnd()*9,4.1+rnd()*5.5,floor(rnd()*3),floor(rnd()*250)])
   }
  }
  if(park)continue
  const commercial=!rural&&rnd()<(central?.138:.068)&&d>208
  const f=clamp((d-92)/(parkland?339:276),.06,1)
  const heightBand=central?32:parkland?18:24
  const levels=rural?2+floor(rnd()**2*6):commercial?8+floor(f*(5+rnd()**1.25*(heightBand+5))):
    max(3,4+floor((3+rnd()**1.9*heightBand)*(.25+.75*f)+type*3.5))
  const w=18+14*rnd(),a=13+10*rnd(),height=levels*(commercial?3.8:3.08)+1
  const top=level(x,z)+height,tone=pick(commercial?blue:homes),angle=(rnd()-.5)*.19+(rnd()>.55?0:PI/2)
  const box=(dx,dz,y,width,h,depth,c,m=0)=>district.box(x+cos(angle)*dx-sin(angle)*dz,y,z+sin(angle)*dx+cos(angle)*dz,width,h,depth,c,m,undefined,angle)
  const kind=commercial?2:1
  box(0,0,top-(height+7)*.5,w,height+7,a,tone,kind)
  box(0,0,top+.23,w+1,.65,a+1,0x848585)
  box(w*.085,a*.1,top+1.56,w*.46,3.09,a*.64,tone)
  if(rural||d>460)continue
  for(const sign of [-1,1]){
   box(sign*w*.25,sign*a*.448,top-height*.493,w*.27,height*.96,a*.31,tone,kind)
   box(sign*w*.25,sign*a*.448,top-height*.012,w*.28,.79,a*.336,0x857e6e)
  }
  if(commercial)box(0,0,top+4,w*.34,7.4,a*.5,tone,2)
 }
 const o=district.mesh(decor,'plain',false)
 o.receiveShadow=false
 o.material.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,env)
  const vars='varying vec3 vFacade; varying float vClass;\n'
  shader.vertexShader=vars+'attribute vec4 lamp;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vFacade=position;
   vClass=abs(normal.y)>.6?0.:lamp.w;
  `)
  shader.fragmentShader=vars+`
   uniform float uNight,uGold;
   float paneTint(vec2 v){
    vec3 t=fract(vec3(v.xyx)*vec3(.1031,.1030,.0973));
    t+=dot(t,t.yzx+33.33);
    return fract((t.x+t.y)*t.z);
   }
  `+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec2 h=vec2(vFacade.x+vFacade.z,vFacade.y)/(vClass<1.5?vec2(3.35,3.08):vec2(2.15,3.8));
    vec2 pixel=clamp(fwidth(h),.001,.47);
    float fade=1.-smoothstep(.24,.47,max(pixel.x,pixel.y));
    vec2 radius=vClass<1.5?vec2(.327,.302):vec2(.448,.388);
    vec2 cell=1.-smoothstep(radius-.55*pixel,radius+.55*pixel,abs(fract(h)-.5));
    float pane=step(.5,vClass)*mix(4.*radius.x*radius.y,cell.x*cell.y,fade);
    float value=paneTint(floor(h));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.065,.104,.124)*(.52+value),pane);
   `).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
    vec3 hue=mix(vec3(1.,.54,.24),vec3(.6,.79,1.),step(.94,value));
    totalEmissiveRadiance+=pane*mix(.13,step(.78,value),fade)*hue*(.57*uNight+.083*uGold);
   `)
 }
 // Undulating, low-contrast relief far beyond the old town. In the plain
 // the skyline stays open instead of enclosing the player in hills.
 if(!rural)return
 const ridge=new Batch('山麓')
 for(let layer=0;layer<3;layer++){
  const pt=(j,base)=>{
   const u=j*PI/120
   const R=790+190*layer+65*sin(7*u+layer)
   const y=base?-32:74+layer*49+22*sin(5*u)+27*cos(9*u+layer)+10*sin(24*u)+4*sin(61*u)
   return [cos(u)*R,y,sin(u)*R]
  }
  for(let i=0;i<240;i++)ridge.quad(pt(i,true),pt(i,false),pt(i+1,false),pt(i+1,true),[0x638266,0x769182,0x869c98][layer])
 }
 ridge.mesh(decor,'plain',false)
}
