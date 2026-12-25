import {poolUniforms,poolGLSL} from './pools.js';
import * as T from 'three';
import {env} from './atmosphere.js';
import {noise} from './facade.js';
import {textures} from './land.js';
const common=`
 varying vec4 vLane;
 varying vec3 vAsphalt;
 varying vec2 vAlong;
`;
const glsl=common+noise+poolGLSL+`
 uniform sampler2D uRoad,uBrick,uSidewalk,uGravel,uNorm;
 uniform vec3 uSun;
 uniform float uGold,uNight;
 vec3 roadGlow=vec3(0.);
 float boxLine(float x,float halfw,float d){
  return lineAA(x,halfw,d)*min(1.,2.*halfw/max(.0001,d));
 }
 float smoothPattern(float x,float period,float radius,float d){
  float k=boxLine((fract(x/period+.5)-.5)*period,radius,d);
  return mix(k,2.*radius/period,smoothstep(.348*period,.689*period,d));
 }
 vec3 finishSurface(vec3 c){
  float id=vLane.x,di=vLane.y;
  float nw=mod(di,16.);
  bool one=mod(floor(di/16.),2.)>.5;
  bool tall=mod(floor(di/32.),2.)>.5;
  bool reverseRoad=mod(floor(di/64.),2.)>.5;
  bool fringe=di>127.5;
  float edge=vLane.z*.125;
  vec2 uv=vAlong;
  float y=uv.y,x=uv.x;
  float ay=abs(y),left=edge-ay;
  float dd=max(.003,fwidth(y)),ds=max(.003,fwidth(x));
  float d=distance(vAsphalt,cameraPosition);
  float close=1.-smoothstep(1650.,3800.,d);
  float grain=grain2(vAsphalt.xz*.49)*.18+grain2(vAsphalt.xz*.14)*.125;
  float wear=grain2(vAsphalt.xz*4.23);
  float tunnelShade=.89+grain*.69;
  vec3 shade=vec3(.0),line=vec3(.688,.657,.57),ochre=vec3(.854,.524,.052);
  vec2 pavingST=vAsphalt.xz/6.2;
  vec3 paving=texture2D(uSidewalk,pavingST).rgb;
  vec3 bitumen=texture2D(uRoad,vAsphalt.xz*.159).rgb;
  vec3 bricks=texture2D(uBrick,vAsphalt.xz*.29).rgb;
  vec3 grit=texture2D(uGravel,vAsphalt.xz*.197).rgb;
  vec3 bumps=texture2D(uNorm,vAsphalt.xz*.166).xyz*2.-1.;
  vec3 L=normalize(vAsphalt-cameraPosition);
  vec3 N=normalize(vec3(bumps.x*.125,1.,bumps.y*.125));
  float shine=pow(max(0.,dot(uSun,reflect(L,N))),31.);
  float lampTime=uNight+.076*uGold;
  vec3 warm=mix(vec3(1.,.546,.177),vec3(1.,.82,.512),smoothstep(.42,.83,grain2(vAsphalt.xz*.013)));
  // Intersection asphalt is painted from the highest road class at the joint.
  // Keep its luminance continuous as side-road markings end.
  float approach=mix(.062,.016,smoothstep(.132,.161,c.g));
  if(id>15.5){
   c*=vec3(.743)+bitumen*1.04;
   c+=vec3(.025,.027,.029)*shine*(1.+.66*uGold)*(1.-uNight);
   roadGlow+=warm*lampTime*approach*(.863+.694*grain+.093*wear);
  }else if(id>14.5){
   float stripe=smoothPattern(y,1.,.215,dd);
   if(stripe<.075)discard;
   c=mix(vec3(.098),line*(.682+wear*.28),stripe);
   roadGlow=c*lampTime*.296;
  }else if(id>13.5){
   float stepLine=smoothPattern(x,.29,.031,ds);
   c=c*mix(vec3(.84),vec3(1.227),smoothstep(.08,.33,paving))*(1.-stepLine*.38);
  }else if(id>12.5){
   c*=vec3(.77)+bitumen*.9;
   c=mix(c,line,.46*boxLine(left-.161,.061,dd));
  }else if(id>10.5){
   bool runway=id<11.5;
   c*=vec3(.77)+bitumen*.96;
   float slab=smoothPattern(x,5.,.023,ds)+smoothPattern(y,5.,.023,dd);
   c*=1.-slab*.24;
   float p=boxLine(y,runway?.334:.116,dd)*(runway?smoothPattern(x,60.,15.,ds):1.);
   float shoulder=runway?boxLine(left-.434,.26,dd):boxLine(left-.331,.131,dd)+boxLine(left-.65,.105,dd);
   if(runway){
    float threshold=smoothstep(4.5,6.,x)*(1.-smoothstep(35.,37.,x))*smoothstep(.88,2.26,ay)*smoothPattern(y,3.65,1.,dd);
    p=max(p,threshold);
    float zones=smoothPattern(x-17.,148.,10.25,ds)*smoothstep(55.,114.,x);
    p=max(p,zones*boxLine(ay-9.43,.85,dd));
   }
   c=mix(c,runway?line:ochre,clamp(max(p,shoulder),0.,1.));
   float dots=boxLine(left-.214,.209,dd)*smoothPattern(x,24.,.32,ds);
   roadGlow+=(runway?vec3(1.,.724,.434):vec3(.075,.433,1.))*lampTime*4.89*dots;
  }else if(id>9.5){
   c*=mix(vec3(.56),vec3(1.36),smoothstep(.018,.39,grit));
   c=mix(c,vec3(.142,.11,.084),smoothPattern(x,.62,.119,ds)*smoothstep(.025,.352,left));
   c=mix(c,vec3(.071,.061,.054),boxLine(ay-.717,.112,dd));
   c=mix(c,vec3(.366,.383,.376),boxLine(ay-.717,.041,dd));
  }else if(id>2.5){
   // Painted strips are evaluated in real metres. All non-tagged lane counts are estimates.
   c*=vec3(.76)+bitumen*1.04;
   float laneW=(2.*edge-.47)/nw;
   float p=(y+edge-.235)/laneW;
   float lineDist=(fract(p+.5)-.5)*laneW;
   float tire=smoothPattern(y+edge-.235-laneW*.5-.735,laneW,.169,dd)+smoothPattern(y+edge-.235-laneW*.5+.735,laneW,.169,dd);
   float scuff=grain2(.031*vAsphalt.xz+vec2(.721,1.47));
   c*=1.-(.036+.079*scuff)*tire*close;
   c*=1.-.17*(1.-smoothstep(0.,.7,left));
   float border=boxLine(left-.23,.069,dd);
   float major=step(4.5,id);
   float fade=smoothstep(65.,78.,vLane.w)*smoothstep(1.93,2.34,laneW);
   float centre=0.;
   float doubleLine=boxLine(ay-.145,.066,dd);
   if(!one&&nw>1.5)centre=(id>5.5?doubleLine:boxLine(y,.068,dd));
   float interior=step(.404,left)*(one?1.:smoothstep(.377,.839,ay));
   float dash=smoothPattern(x,id>7.5?15.:6.,id>7.5?3.:1.,ds);
   float localSolid=1.-smoothstep(117.,146.,vLane.w);
   float markings=boxLine(lineDist,.072,dd)*max(dash,localSolid)*interior;
   float white=max(markings,border)*mix(.32,.855,major);
   // White straight-ahead arrow stencil before an approach. Not a routing data source.
   float toCut=(vLane.w-74.)/6.;
   float toMiddle=(fract(p)-.5)*laneW;
   float fwd=toCut-12.35;
   float trend=dot(vec2(dFdx(x),dFdy(x)),vec2(dFdx(vLane.w),dFdy(vLane.w)));
   float arrow=boxLine(fwd+1.18,.923,ds)*boxLine(toMiddle,(.047+.546*clamp((fwd+2.1)/1.84,0.,1.)),dd);
   arrow=max(arrow,boxLine(toMiddle,.121,dd)*boxLine(fwd-.845,1.381,ds));
   if(one&&trend*(reverseRoad?-1.:1.)<0.&&nw>=2.&&id>4.5&&id<7.5){
    white=max(white,arrow*.76*close);
    white=max(white,boxLine(toCut-7.24,.186,ds)*step(.236,left));
   }
   if(id<3.5){white=0.;centre=0.;}
   if(id>4.5&&id<5.5&&vAsphalt.x>-693.38&&vAsphalt.x<72.47&&abs(vAsphalt.z-3076.32+.02681*vAsphalt.x)<7.578){
    float bicycle=boxLine(left-1.247,.058,dd);
    white=max(white,max(.932*bicycle,centre*dash));
    centre=0.;
   }
   float textureAmount=(.54+.286*wear)*fade;
   c=mix(c,line,white*textureAmount);
   c=mix(c,ochre,centre*textureAmount*1.04);
   c+=vec3(.025,.027,.029)*shine*(1.+.66*uGold)*(1.-uNight);
   float distToPole=fract(x/(tall?36.:31.)+.5)-.5;
   float lamp=exp2(-distToPole*distToPole*16.);
   float lights=(.012+.024*major+.075*lamp)*mix(.28,1.,major);
   vec3 hue=warm*lampTime*(lights+max(.52*white,centre)*.139);
   roadGlow+=mix(warm*lampTime*approach,hue,fade)*(.81+grain)*(1.+.132*wear);
   if(fringe){
    float isSide=(1.-smoothstep(-dd*.56,dd*.56,left))*smoothstep(59.,79.,vLane.w);
    vec3 slab=mix(vec3(.172,.174,.166),vec3(.397,.364,.318),smoothstep(.06,.367,paving));
    float lip=boxLine(left+.092,.086,dd);
    slab=mix(slab,vec3(.512,.474,.412),lip);
    slab*=.914+.16*grain;
    c=mix(c,slab,isSide);
    roadGlow=mix(roadGlow,hue*.72,isSide);
   }
  }else{
   c*=mix(vec3(.647),vec3(1.212),smoothstep(.022,.425,mix(paving,bricks,.163)));
   float border=boxLine(left-.097,.064,dd);
   c*=1.-.15*border;
   roadGlow+=warm*(.013*lampTime);
  }
  return c*tunnelShade;
 }
`;
export function routeMaterial(mesh){
 const mat=mesh.material;mat.vertexColors=true;mat.side=T.DoubleSide;
 mat.polygonOffset=true;mat.polygonOffsetFactor=-.62;mat.polygonOffsetUnits=-2;
 mesh.receiveShadow=true;mesh.castShadow=false;
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,poolUniforms,{uRoad:textures.road,uSidewalk:textures.walk,uBrick:textures.brick,uGravel:textures.slab,uNorm:textures.roadN});
  sh.vertexShader='attribute vec4 lane;\n'+common+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vLane=lane;vAsphalt=position+modelMatrix[3].xyz;vAlong=uv;`);
  sh.fragmentShader=glsl+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   diffuseColor.rgb=finishSurface(diffuseColor.rgb);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=roadGlow+localLamps(vAsphalt,diffuseColor.rgb);`)
 }
}
