// A moving pair of dipped headlamps and rear lamps, in renderer metres.
// Share the road/facade shaders so toggling lights never recompiles the city.
import {Vector4} from 'three'

const origin=new Vector4(),axis=new Vector4(),lamps=new Vector4()
export const driveLightUniforms={
 uCarPosition:{value:origin},uCarFrame:{value:axis},uCarLight:{value:lamps}
}
export function driveLights(car,on=false,brake=false,reverse=false){
 if(!car){origin.w=0;return}
 origin.set(car.x,car.y,car.z,car.lengthScale)
 axis.set(Math.cos(car.t),Math.sin(car.t),car.pitch,car.roll)
 lamps.set(+on,+brake,+reverse,car.widthScale)
}
export const driveLightGLSL=`
uniform vec4 uCarPosition,uCarFrame,uCarLight;
vec3 driveLight(vec3 P,vec3 diffuse){
 if(uCarPosition.w<.1)return vec3(0.);
 vec3 r=P-uCarPosition.xyz;
 if(dot(r,r)>888.)return vec3(0.);
 float d=dot(r.xz,uCarFrame.xy);
 float w=dot(r.zx,uCarFrame.xy*vec2(1.,-1.));
 float h=r.y-dot(vec2(d,w),uCarFrame.zw);
 float x=abs(d)-2.14*uCarPosition.w;
 if(x<-.5||h>3.1||h< -2.4)return vec3(0.);
 float y=abs(w)-.632*uCarLight.w;
 vec3 base=sqrt(clamp(diffuse,vec3(.015),vec3(.87)));
 if(d>0.&&uCarLight.x>.01){
  float radius=.418+.196*x;
  float a=y/radius;
  float beam=exp2(-a*a*1.426)+.54*exp2(-.763*a*a);
  float cutoff=(1.-smoothstep(.55,1.25+.024*x,h+.035*x))*smoothstep(-1.35,-.405,h);
  float reach=smoothstep(.0,1.15,x)*(1.-smoothstep(13.,26.2,x));
  return base*vec3(.73,.885,1.)*(beam*cutoff*reach*.687*uCarLight.x/(1.+.026*x*x));
 }
 if(d<0.){
  float gain=uCarLight.x*.46+uCarLight.y*1.03;
  float falloff=exp2(-.653*x*x-2.42*y*y-1.5*h*h)*smoothstep(-.23,.38,x);
  vec3 rgb=gain*vec3(1.,.042,.009)+uCarLight.z*vec3(.8,.88,.96);
  return base*rgb*falloff;
 }
 return vec3(0.);
}
`
