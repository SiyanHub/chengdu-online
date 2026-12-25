/* View-local light transport approximation. Project ground radiance from
installed luminaires, entrances and stationary headlights into a metre grid.
Stored elevation moment gates the spill on walls and elevated surfaces.
No measured intensities, private activity data or remote lighting service. */
import * as T from 'three';
import {driveLightUniforms,driveLightGLSL} from './driveLights.mjs';
const N=innerWidth<730?512:896;
const bits=new Uint16Array(N*N*4),sum=new Float32Array(bits.length);
const atlas=new T.DataTexture(bits,N,N,T.RGBAFormat,T.HalfFloatType);
atlas.magFilter=T.LinearFilter;atlas.minFilter=T.LinearFilter;
atlas.name='地面照明 · 灯具光斑';atlas.needsUpdate=true;
const view=new T.Vector4(0,0,0,0);
export const poolUniforms={uPool:{value:atlas},uPoolBox:{value:view},...driveLightUniforms};
export const poolGLSL=`
 ${driveLightGLSL}
 uniform sampler2D uPool;
 uniform vec4 uPoolBox;
 vec3 localLamps(vec3 P,vec3 diffuse){
  vec3 drive=driveLight(P,diffuse);
  vec2 footprint=(P.xz-uPoolBox.xy)*uPoolBox.z;
  float r=max(abs(footprint.x),abs(footprint.y));
  if(r>.499||uPoolBox.w<.01)return drive;
  vec4 energy=textureLod(uPool,footprint+.5,0.);
  float total=dot(energy.rgb,vec3(1.));
  float height=energy.w/max(total,.000001)-P.y;
  float drop=1.-smoothstep(1.35,8.64,-height);
  float spread=(1.-smoothstep(15.,27.,height))*(1.-smoothstep(.421,.499,r));
  vec3 response=pow(clamp(diffuse,vec3(.003),vec3(1.)),vec3(.73));
  return drive+min(vec3(.84),energy.rgb)*response*drop*spread*uPoolBox.w;
 }
`;
let task=null,latest=null,windows=[];
export function refreshPools(){if(latest)task=latest}
export function windowPools(spots){
 windows=spots;
 refreshPools();
}
export function streetPools(x,z,d,lamps,spots){
 task=latest={x,z,d,lamps,spots};
}
export function erasePools(){view.z=0;view.w=0;task=latest=null}
const amber=[1.,.548,.223],daylight=[.674,.843,1.],pearl=[1.,.775,.55],cyan=[.196,.751,1.],scarlet=[1.,.105,.016];
function fill({x,z,d,lamps,spots}){
 const range=Math.max(325,Math.min(1860,d*2.38)),scale=N/range;
 // Snap to grid so a pan does not cause sub-texel flicker.
 x=Math.floor(x*scale)/scale;z=Math.floor(z*scale)/scale;
 view.set(x,z,1/range,0);sum.fill(0);
 function stamp(cx,y,cz,rho,color,lux,co=1,si=0,k=1){
  const X=(cx-x)*scale+N/2-.5,Y=(cz-z)*scale+N/2-.5;
  const r=Math.max(2.,rho*scale);
  if(X< -r||X>N+r||Y< -r||Y>N+r)return;
  const xa=Math.max(0,Math.floor(X-r)),xb=Math.min(N,Math.ceil(X+r));
  const ya=Math.max(0,Math.floor(Y-r)),yb=Math.min(N,Math.ceil(Y+r));
  const ir=1./r;
  const R=color[0]*lux,G=color[1]*lux,B=color[2]*lux,A=(R+G+B)*y;
  for(let j=ya;j<yb;j++){
   const v=(j-Y)*ir;
   for(let i=xa;i<xb;i++){
    const u=(i-X)*ir;
    const n=(co*u+si*v),b=(co*v-si*u)*k;
    const ds=n*n+b*b;
    if(ds>=1)continue;
    let f=(1-ds)**2/(1+6.17*ds);
    const l=4*(i+N*j);
    sum[l]+=R*f;sum[l+1]+=G*f;sum[l+2]+=B*f;sum[l+3]+=A*f;
   }
  }
 }
 if(lamps){
  const a=lamps.object.instanceMatrix.array,t=lamps.tag.array;
  for(let i=0;i<lamps.p;i++){
   const tag=t[i];
   if(tag!==4&&tag!==1&&tag!==2)continue;
   const j=i*16+12;
   stamp(a[j],a[j+1],a[j+2],tag===4?22.5:16.85,tag===2?daylight:pearl,tag===4?.571:.413);
  }
 }
 for(const [a,y,b,w,u,v,k,intensity] of windows){
  const col=k===2?daylight:k===1?pearl:amber;
  const count=Math.max(1,Math.round(w/2.85));
  for(let i=0;i<count;i++){
   const t=w*((i+.5)/count-.5);
   stamp(a+u*t-v*.76,y,b+v*t+u*.76,5.938,col,intensity,u,v,.898);
  }
 }
 for(const s of spots){
  const [a,y,b,r,k,i,th]=s;
  if(k>=10){
   const co=Math.cos(th),si=Math.sin(th);
   stamp(a+co*i,y+.773,b+si*i,r,daylight,.653,co,si,2.781);
   stamp(a-co*(i-2.12),y+.529,b-si*(i-2.12),2.614,scarlet,.212);
  }else stamp(a,y,b,r,k===0?amber:k===1?pearl:k===2?daylight:k===3?cyan:scarlet,i)
 }
 const convert=T.DataUtils.toHalfFloat;
 for(let i=0;i<bits.length;i+=4){
  if(sum[i]===0){bits[i]=bits[i+1]=bits[i+2]=bits[i+3]=0;continue}
  bits[i]=convert(sum[i]);bits[i+1]=convert(sum[i+1]);bits[i+2]=convert(sum[i+2]);bits[i+3]=convert(sum[i+3]);
 }
 atlas.needsUpdate=true;
}
export function lightTick(t){
 if(t<.003){view.w=0;return}
 if(task){fill(task);task=null}
 view.w=view.z>0?t:0;
}
