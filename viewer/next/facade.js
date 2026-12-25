import {tianyueGLSL} from './ty.mjs';
import {hamletGLSL} from './cottage.mjs';
import {housingGLSL} from './homes.mjs';
import {rooms} from './domestic.js';
import {poolUniforms,poolGLSL} from './pools.js';
import * as T from 'three';
import {env,envGLSL} from './atmosphere.js';
const common=`
 varying vec3 vPoint,vN,vLoc;
 varying vec2 vBay;
 varying vec4 vTone,vFamily,vUnit;
 varying vec3 vSource;
`;
export const noise=`
 float hash21(vec2 p){
  vec3 p3=fract(p.xyx*vec3(.1235,.1099,.13787));
  p3+=dot(p3,p3.yzx+19.19);
  return fract((p3.x+p3.y)*p3.z);
 }
 float grain2(vec2 st){
  vec2 f=fract(st),a=floor(st);
  f=f*f*(3.-2.*f);
  return mix(mix(hash21(a),hash21(a+vec2(1,0)),f.x),mix(hash21(a+vec2(0,1)),hash21(a+1.),f.x),f.y);
 }
 float lineAA(float x,float r,float dx){
  return clamp((r-abs(x))/max(.00001,dx)+.5,0.,1.);
 }
 float stripes(float x,float w,float dx){
  return clamp(lineAA(fract(x+.5)-.5,w,dx)*min(1.,2.*w/max(dx,.00001)),0.,1.);
 }
 float paneAA(vec2 x,vec2 c,vec2 w,vec2 dx){
  vec2 m=clamp((w-abs(x-c))/max(dx,vec2(.0001))+.5,0.,1.);
  return m.x*m.y;
 }
`;
export const rayfield=`
 uniform sampler2D uField;
 uniform int uRaySteps;
 uniform float uHasField;
 // An orthographic 4m top elevation raster plus 256m of neighboring blocks.
 vec3 reflectDistrict(vec3 orig,vec3 localP,vec3 ray,float intensity,float detailLevel){
  float hi=clamp((orig.y+4.)/185.,0.,1.);
  vec3 d=normalize(vec3(ray.x,max(.018,ray.y+.16*hi),ray.z));
  vec3 sky=dome(d);
  float glint=pow(max(0.,dot(d,uSun)),226.);
  sky+=vec3(1.,.66,.33)*glint*(1.-uNight)*2.2;
  float floorEnv=1.-smoothstep(-.31,.13,ray.y+.06);
  vec3 distant=mix(vec3(.14,.17,.19),vec3(.016,.03,.064),uNight);
  vec3 outcol=mix(sky,distant,floorEnv*.72);
  float hit=0.;
  if(uHasField>.5&&detailLevel>.05){
   vec2 coord=localP.xz+vec2(2304.);
   float stepLen=7.;
   for(int k=0;k<uRaySteps;k++){
    vec2 coord2=(coord+ray.xz*stepLen)/4608.;
    vec3 q=textureLod(uField,coord2,0.).rgb*255.;
    float top=(q.r*256.+q.g)*.1-1024.;
    float gap=top-orig.y-ray.y*stepLen;
    if(gap>.45&&q.b>.25&&all(greaterThan(coord2,vec2(0.)))&&all(lessThan(coord2,vec2(1.)))){
     float fade=1.-.54*smoothstep(85.,480.,stepLen);
     float stripe=hash21(vec2(floor(gap/3.5),q.b));
     vec3 near=mix(vec3(.047,.055,.071),vec3(.235,.214,.193),fract(q.b*.0419));
     near*=.56+.44*stripe;
     near=mix(near,vec3(.015,.033,.074)+vec3(.36,.195,.064)*smoothstep(.75,.97,stripe),uNight);
     outcol=mix(outcol,near,fade*min(1.,detailLevel*2.));hit=1.;break;
    }
    stepLen=stepLen*1.33+2.1;
   }
  }
  return outcol*intensity;
 }
`;
const defs=common+noise+rooms+envGLSL+poolGLSL+rayfield+`
 uniform float detail,dataMode;
 vec3 wallLight=vec3(0.);
 vec3 alter(vec3 base){
  vec2 z=vBay;
  vec2 dx=max(fwidth(z),vec2(.0001));
  float d=max(dx.x,dx.y);
  float detailLevel=1.-smoothstep(.32,1.6,d);
  vec3 n=normalize(vN);
  float type=floor(vFamily.x+.5),era=floor(vFamily.y+.5),shape=floor(vFamily.z+.5);
  float seed=floor(vFamily.w+.5)*.0217;
  float levels=floor(vUnit.y+.5);
  float facade=floor(vUnit.x+.5);
  float wall=step(.5,facade);
  vec2 cell=floor(z);
  vec2 grid=fract(z);
  float rnd=hash21(cell+seed);
  float bayid=hash21(vec2(cell.x+seed,seed));
  float ft=hash21(vec2(seed,cell.y+seed));
  float edge=min(z.x,facade-z.x);
  float corners=lineAA(edge,.078,dx.x);
  float cap=lineAA(levels-z.y,.14,dx.y);
  float foot=1.-smoothstep(.57,1.08,z.y);
  float vertical=1.-smoothstep(.17,.9,abs(n.y));
  float ramp=smoothstep(-.1,max(3.,min(levels,14.)),z.y);
  float viewDist=length(vPoint-cameraPosition);
  vec3 eye=(vPoint-cameraPosition)/max(.01,viewDist);
  float fine=1.-smoothstep(120.,1100.,viewDist);
  float night=uNight;
  if(dataMode>1.5){
   vec3 ink=vSource.y>1.5?vec3(.036,.355,.244):vSource.y>.5?vec3(.85,.485,.134):vec3(.59,.62,.61);
   wallLight=ink*.21;
   return ink*(1.-.15*wall*detailLevel*paneAA(grid,vec2(.5),vec2(.31,.28),dx));
  }
  if(dataMode>.5){
   vec3 ink=vSource.x<1.5?vec3(.038,.39,.274):(vSource.x<2.5?vec3(.18,.368,.64):(vSource.x<3.5?vec3(.78,.408,.136):vSource.x<4.5?vec3(.53,.225,.258):vec3(.415,.244,.713)));
   wallLight=ink*.21;
   return ink*(1.-.13*wall*detailLevel*paneAA(grid,vec2(.5),vec2(.31,.28),dx));
  }
  if(detail<.5||type<.5)return base;
  if(wall<.5){
   vec3 roof=mix(base,pow(vTone.rgb,vec3(2.2)),vTone.a*(shape>.5?.28:.47));
   if(vSource.z>=8.5&&vSource.z<11.5){
    if(shape>0.)roof=vec3(.151,.117,.096);
    else roof=mix(base,vec3(.502,.434,.326),.478);
   }
   float theta=vUnit.w*.01231997119;
   vec2 axisUV=mat2(cos(theta),-sin(theta),sin(theta),cos(theta))*vLoc.xz;
   vec2 q=vLoc.xz;
   vec2 ds=max(fwidth(q),vec2(.0001));
   float age=grain2(q*.052);
   roof*=.86+.21*age+.09*grain2(q*.52);
   if(shape>.5){
    if(n.y<=.08)return base;
    vec2 dir=normalize(n.xz+vec2(.0001));
    vec2 axis=vec2(-dir.y,dir.x);
    vec2 uv=vec2(dot(q,axis),dot(q,dir));
    float tiles=stripes(uv.x*4.25,.093,length(ds)*4.25);
    float rows=stripes(uv.y*3.5,.041,length(ds)*3.5);
    roof*=(shape==3.?1.3:.79)+tiles*.59-rows*.38;
    roof+=vec3(.032)*smoothstep(.81,1.,n.y);
   }else{
    vec2 uv=axisUV;
    vec2 stepUV=max(vec2(.0001),fwidth(uv));
    float scale=.188+.074*fract(seed);
    float tile=fract(seed*3.7)>.68?1.18:.429;
    float seamA=stripes(uv.x*scale,.007,stepUV.x*scale);
    float seamB=stripes(uv.y*.243,.008,stepUV.y*.243);
    float joints=max(stripes(uv.x*tile,.013,stepUV.x*tile),stripes(uv.y*tile,.013,stepUV.y*tile));
    float grain=grain2(uv*2.1);
    float tarnish=grain2(uv*vec2(.17,.269)+seed);
    float tar=grain2(uv*vec2(1.281,.043));
    float shade=hash21(floor(uv*vec2(scale,.243))+seed);
    float hashFade=1.-smoothstep(.97,4.5,max(stepUV.x,stepUV.y));
    float grime=.85+.184*tarnish+.082*(grain-.5)+.079*(tar-.5);
    roof*=grime*(.82+.065*shade*hashFade-.121*joints-.347*max(seamA,seamB));
    if(era==1.||type==1.)roof*=1.-.126*smoothstep(.472,.562,tar*.592+tarnish*.316);
    if(type==5.)roof*=1.174-.121*stripes(uv.y*4.,.102,stepUV.y*4.);
    wallLight=vec3(.007,.012,.022)*uNight*(.13+.43*grain);
   }
   if(type==11.)roof=base*(.93-.33*max(stripes(q.x*.28,.024,ds.x*.28),stripes(q.y*.28,.024,ds.y*.28)));
   return roof;
  }
  // A downhill wall below its local ground-floor datum is a foundation.
  if(z.y<0.)return base*(.497+.116*grain2(vLoc.xz*1.57+vLoc.yy*1.62));
  vec3 cladding=base;
  vec3 glass=vec3(.053,.094,.118);
  float warm=hash21(vec2(floor(z.x*.5),cell.y)+seed);
  vec3 lamp=mix(vec3(1.,.49,.17),vec3(1.,.784,.53),warm);
  float lit=smoothstep(.645,.722,hash21(floor(z*vec2(.5,1.))+seed*.71));
  float luma=.34+.6*rnd;
  float room=0.;
  float floorBand=stripes(z.y,.058,dx.y);
  float halfBand=stripes(z.x*2.,.029,dx.x*2.);
  float storeySmooth=1.-smoothstep(.12,1.12,dx.y);
  float facSmooth=1.-smoothstep(.15,.75,dx.x);
  float wet=grain2(vPoint.xz*.14+vPoint.yy*.001);
  vec3 surface;
  if(type==4.||type>=9.){
   vec3 nn=normalize(n+vec3(n.z,0.,-n.x)*((rnd-.5)*.018+(bayid-.5)*.026)+vec3(0.,.013*(ft-.5),0.));
   vec3 rr=reflect(eye,nn);
   float fres=pow(1.-abs(dot(eye,nn)),3.0);
   float cut=1.-smoothstep(640.,1770.,viewDist);
   vec3 ref=reflectDistrict(vPoint,vLoc,rr,.27+.17*fres+.15*ramp,cut);
   vec3 tint=type==10.?vec3(.58,.82,.96):vec3(.55,.77,.94);
   vec3 reflected=ref*tint;
   reflected=mix(reflected,ref,.17+.34*ramp);
   reflected*=.82+.09*bayid+.056*ft+.025*rnd;
   if(type==10.)reflected*=vec3(.63,.82,.94);
   if(type==4.)reflected*=mix(vec3(.71,.8,.86),vec3(.54,.73,.88),fract(seed));
   if(type==9.)reflected*=1.22;
   float unit=stripes(z.x,.024,dx.x);
   float rail=stripes(z.y-.22,.012,dx.y);
   float strip=lineAA(grid.y-.111,.098,dx.y);
   float sill=lineAA(grid.y-.285,.018,dx.y);
   float fin=max(halfBand,unit);
   float rhythm=stripes(z.x*.25,.0135,dx.x*.25);
   float trim=max(rhythm*.89,max(rail*.91,floorBand*.41));
   float lintel=(1.-smoothstep(.057,.092,abs(grid.y-.068)))*storeySmooth;
   float bands=0.;
   if(type==10.){
    float joint=max(lineAA(z.y-19.,.47,dx.y),lineAA(z.y-39.,.47,dx.y));
    float top=1.-smoothstep(1.3,1.5,levels-z.y);
    bands=max(joint,top*.65);
    trim=max(max(rail,unit*.72),floorBand*.37);
    lamp=mix(vec3(1.,.72,.46),vec3(.70,.85,1.),warm);
   }
   vec3 alloy=type==9.?vec3(.52,.58,.59):vec3(.36,.407,.422);
   surface=base*(.25+.11*ramp+.14*stripes(z.x*.5,.25,dx.x*.5));
   float dark=clamp(.30*strip+.21*floorBand+.20*unit+.53*bands,0.,.74);
   wallLight=reflected*(1.-dark);
   surface*=1.-dark;
   float indoor=smoothstep(.45,.8,ft);
   float bayLight=hash21(vec2(floor(z.x/3.),cell.y+seed));
   float stripLight=lineAA(grid.y-.585,.23,dx.y)*(.52+.19*bayid);
   float roofLight=lineAA(grid.y-.722,.052,dx.y);
   float lightBreak=1.-.7*stripes(z.x*2.,.033,dx.x*2.);
   float occup=smoothstep(.49,.80,ft*.54+bayLight*.26+warm*.20);
   room=(.064*indoor+.97*occup)*(.57+.35*rnd)*(.037+stripLight+roofLight*.51)*lightBreak*(1.-bands);
   room=mix(room,ft*.098,1.-storeySmooth);
   surface+=vec3(.053,.048,.045)*room;
   surface=mix(surface,alloy,max(trim*.78,fin*.46));
   wallLight*=1.-trim*.44;
   float crown=max(corners,cap);
   vec3 edgeColor=vec3(1.,.62,.32);
   if(type==9.){
    float X=vPoint.x+100.,Z=vPoint.z-8287.;
    float ring=sin(atan(Z,X)*3.+vPoint.y*.055);
    float flow=abs(fract(.0125*vPoint.y+.0012*X+.24*ring)-.5);
    float streak=1.-smoothstep(.005,.024,flow);
    vec3 silk=mix(vec3(.028,.138,.48),vec3(.38,.084,.52),.5+.5*ring);
    silk+=mix(vec3(.045,.11,.19),vec3(.92,.37,.09),1.-smoothstep(.012,.24,flow));
    vec2 lace=abs(fract(vec2(z.x*.68+z.y*.77,z.x*.68-z.y*.77))-.5);
    float weave=lineAA(min(lace.x,lace.y),.045,d)*.71;
    surface=mix(surface,alloy,weave);
    wallLight+=night*(silk*(.64+weave)+vec3(1.6,.55,.21)*streak);
    room*=.15;edgeColor=vec3(.83,.6,.28);
   }
   float lights=night+.195*uGold;
   if(type==10.){
    lamp=mix(vec3(.34,.63,1.),vec3(1.,.69,.33),clamp(ft*1.31-.13,0.,1.));
    float sideLED=max(corners*.83,cap);
    wallLight+=mix(vec3(.84,.936,1.05),vec3(.27,.57,1.39),ramp)*lights*max(.27*sideLED,.063*unit);
   }
   wallLight+=lights*(lamp*room*(1.-fin*.65)*1.02+edgeColor*(crown*.54+bands*.044));
   wallLight+=vec3(1.,.20,.035)*night*lineAA(levels-z.y,.12,dx.y)*lineAA(edge,.18,dx.x)*3.;
   surface=mix(surface,alloy,crown*.46);
   if(type==11.){
    float frame=max(stripes(z.x*.5,.05,dx.x*.5),stripes(z.y*.5,.037,dx.y*.5));
    surface=mix(surface,vec3(.73,.76,.76),frame);
    wallLight+=frame*night*vec3(.57,.79,.94);
   }
  }else if(type==5.){
   float ribs=stripes(z.x*7.,.1,dx.x*7.);
   surface=base*(.82+.18*ribs+.07*bayid);
   float opening=paneAA(grid,vec2(.5,.64),vec2(.484,.173),dx)*step(.05,edge);
   surface=mix(surface,glass*1.3,opening);
   surface*=1.-.35*floorBand;
   wallLight=lamp*opening*(night*.39+.013)*lit;
  }else if(type==6.){
   float column=stripes(z.x,.061,dx.x);
   float lattice=max(stripes(z.x*9.,.088,dx.x*9.),stripes(z.y*7.,.09,dx.y*7.));
   float pane=paneAA(grid,vec2(.5,.49),vec2(.392,.36),dx);
   surface=mix(vec3(.37,.29,.204),vec3(.064,.041,.024)*(1.-lattice*.6),pane);
   surface=mix(surface,vec3(.264,.049,.019),max(column,floorBand));
   wallLight=lamp*pane*(night*.9+uGold*.12+.018)*(.32+.46*rnd)*(1.-lattice*.91);
  ${tianyueGLSL}
  ${hamletGLSL}
  ${housingGLSL}
  }else{
   bool tower=type==3.;
   bool retail=type==8.;
   bool school=type==7.;
   bool small=type==1.;
   float longside=step(3.5,facade);
   float period=facade>6.5?4.:3.;
   float panel=floor(mod(cell.x+floor(seed+.5),period));
   float tall=step(7.5,levels);
   float balc=longside*(1.-step(1.1,abs(panel-1.)))*(tower?1.:.0);
   if(type==2.)balc=longside*step(.5,panel)*step(panel,1.1);
   float blind=1.-step(.07,edge);
   float stair=longside*step(abs(panel-3.),.49);
   float split=step(.5,fract(seed));
   float strip=lineAA(grid.y-.056,.068,dx.y);
   float lip=lineAA(grid.y-.864,.039,dx.y);
   float podium=foot*step(3.,levels)*step(.5,float(!small));
   float french=max(balc*.91,max(podium*.7,retail?.63:.0));
   if(school||small)stair=0.;
   if(school)french=0.;
   vec2 halfSize=mix(vec2(.30,.27),vec2(.445,.386),french);
   if(school)halfSize=vec2(.398,.302);
   if(small)halfSize=vec2(.283,.286);
   if(retail)halfSize=vec2(.414,.33);
   halfSize.x*=1.-.36*stair;
   float y0=.542-.09*french;
   float pane=paneAA(grid,vec2(.5,y0),halfSize,dx);
   float shadow=paneAA(grid,vec2(.53,y0-.024),halfSize+vec2(.013,.019),dx);
   float bezel=paneAA(grid,vec2(.5,y0),halfSize+vec2(.026,.021),dx)-pane;
   float sill=lineAA(grid.y-y0+halfSize.y+.023,.024,dx.y)*lineAA(grid.x-.5,halfSize.x+.04,dx.x);
   float glasstop=lineAA(grid.y-y0-halfSize.y+.045,.055,dx.y);
   float splitbar=lineAA(grid.x-.5,.012,dx.x);
   float thirds=lineAA(abs(grid.x-.5)-.335*halfSize.x,.012,dx.x);
   float m=max(mix(splitbar,thirds,split),lineAA(grid.y-y0-.12,.011,dx.y));
   float curtains=step(.75,rnd)*smoothstep(.54,.62,abs(grid.x-.5)/halfSize.x);
   float corner=step(.5,fract(seed*.43));
   vec3 accent=mix(vec3(.204,.146,.109),vec3(.185,.21,.215),split);
   if(era==1.)accent=vec3(.256,.132,.079);
   float belt=max(step(.5,stair)*.54,balc*.27);
   belt=max(belt,foot*.75);
   float shaft=max(lineAA(edge,.16,dx.x),stripes(z.x/period,.033,dx.x/period)*tall);
   cladding=mix(cladding,accent,clamp(belt+shaft*.58,0.,.91));
   cladding*=.935+.047*wet+.06*bayid-.13*strip-.16*lip*balc;
   float age=era==1.?.19:.085;
   cladding*=1.-age*grain2(vec2(vPoint.x+vPoint.z,vPoint.y*.14)*.9);
   cladding*=1.-.17*(shadow-pane);
   float reflectedSky=clamp((-eye.y*.4+.4)+n.x*.16+ramp*.45,0.,1.);
   glass=mix(vec3(.018,.032,.039),vec3(.106,.161,.185),reflectedSky);
   glass*=.55+rnd*.35+ft*.19;
   glass=mix(glass,vec3(.25,.22,.18),curtains*.78);
   glass=mix(glass,vec3(.20,.205,.197),m*.85);
   glass*=1.-.47*glasstop;
   float sillSlab=balc*lineAA(grid.y-.147,.053,dx.y);
   float rail=balc*lineAA(grid.y-.329,.014,dx.y);
   float shade=balc*lineAA(grid.y-.235,.112,dx.y);
   float picket=shade*stripes(z.x*12.,.12,dx.x*12.);
   surface=mix(cladding,glass,pane);
   surface=mix(surface,vec3(.11,.096,.082),bezel*.85);
   surface=mix(surface,base*1.08,max(sill,sillSlab));
   surface=mix(surface,vec3(.098,.107,.108),max(picket,rail));
   surface=mix(surface,vec3(.184,.245,.254),shade*.46);
   surface*=1.-.18*blind;
   room=pane*(1.-.7*m)*(1.-shade*.82)*(1.-.51*glasstop);
   lit=mix(lit,.18+.56*warm,podium*(retail?1.:.2));
   wallLight=lamp*lit*luma*room*(night*.66+.052*uGold+.004);
   if(retail){
    wallLight+=(night+.12*uGold)*vec3(1.1,.49,.215)*max(floorBand*.21,cap*.64);
    wallLight+=vec3(.084,.158,.226)*(.2+.64*ramp)*room*(1.-night);
   }
   wallLight+=vec3(.049,.073,.097)*pane*(1.-night)*(.3+.68*ramp);
   vec3 avg=base*(.69-.19*tall)*(.9+.14*bayid);
   surface=mix(avg,surface,detailLevel);
   surface*=1.-.08*floorBand;
   surface=mix(surface,base*.7,cap*.45);
   wallLight=mix(vec3(.014,.008,.004)*night,wallLight,detailLevel);
  }
  return surface*mix(.61,1.04,pow(ramp,.55));
 }
`;
export function mkFacade(state,field){
 const mat=new T.MeshLambertMaterial({vertexColors:true,side:T.FrontSide});
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,env,poolUniforms,{uField:{value:field||null},uHasField:{value:field?1:0},detail:state.windows,dataMode:state.source});
  sh.vertexShader='attribute vec4 arch;attribute vec4 units;attribute vec4 roofTone;attribute float evidence;attribute float housing;attribute float form;\n'+common+sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vLoc=position;vPoint=position+modelMatrix[3].xyz;vN=normal;
   vFamily=arch;vUnit=units;vSource=vec3(evidence,housing,form);vBay=uv;vTone=roofTone;
  `);
  sh.fragmentShader=defs+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   diffuseColor.rgb=alter(diffuseColor.rgb);`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
   totalEmissiveRadiance+=wallLight+localLamps(vPoint,diffuseColor.rgb)*(1.-min(1.,dataMode));`);
 };
 return mat
}