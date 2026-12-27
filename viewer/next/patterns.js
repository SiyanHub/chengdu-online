/* Close surface details shared by the horizontal and vertical city boxes.
Attribute values 1–6 are the pre-existing light classifications. */
import {envGLSL} from './atmosphere.js'
import {noise} from './facade.js';
import {shopSurface} from './shoplight.js';
import {rooms} from './domestic.js';
import {parts as dwellingParts} from './dwellingSkin.mjs'
import {poolGLSL,poolUniforms} from './pools.js';
export const partsUniforms=poolUniforms;
export const varyParts=`
 varying vec3 vPack,wallFace;
 varying vec2 filmUv,vGlance;
 varying vec4 vSuite;
 varying float vKind;
`;
export const variableParts=`
  filmUv=uv;
  wallFace=normal;
  vec4 localWorld=instanceMatrix*vec4(position,1.);
  vPack=localWorld.xyz;
  vec3 sight=vPack-cameraPosition;
  vec3 U=instanceMatrix[0].xyz,B=instanceMatrix[2].xyz;
  float scale=max(.908,abs(dot(sight,normalize(B))));
  // Screen coordinates within every pane share a metric retail volume.
  vec2 paneSpan=vec2(length(U),instanceMatrix[1].y);
  vGlance=clamp(vec2(dot(sight,U)/max(.01,paneSpan.x),sight.y)/scale,vec2(-6.),vec2(6.));
  vSuite=shopRoom.z<.01?vec4(uv*paneSpan,paneSpan):vec4(shopRoom.xy+uv*paneSpan,shopRoom.zw);
  vKind=fract(dot(instanceMatrix[3].xyz,vec3(.41731,.47961,.01211)));
`;
export const shaders=varyParts+noise+poolGLSL+rooms+envGLSL+`
 vec3 falseLight=vec3(0.);
 vec3 partSurface(vec3 c,float t){
  if(t<10.5)return c;
  vec3 p=vPack;vec3 side=abs(wallFace);
  vec2 q=filmUv;
  vec2 fw=max(fwidth(q),vec2(.0001));
  float height=side.y;
  float vert=1.-height;
  float reveal=1.-smoothstep(.26,1.11,max(fw.x,fw.y));
  float frame=max(stripes(q.x,.036,fw.x),stripes(q.y,.047,fw.y));
  float dark=max(stripes(q.x,.011,fw.x),stripes(q.y,.017,fw.y));
  float lamella=stripes(q.y*13.,.17,fw.y*13.);
  float bands=stripes(q.x*18.,.129,fw.x*18.);
  ${dwellingParts}
  if(t<11.5){
   return wallFace.z>.5?mix(c*.76,compressor(c,q),reveal):c*(.851+.14*height-.132*lamella);
  }
  if(t<12.5){
   vec2 pts=q-.5;
   float rho=length(pts);
   float speed=fwidth(rho);
   if(wallFace.y>.5){
    float grate=max(stripes(rho*18.,.11,18.*speed),stripes(atan(pts.y,pts.x)*2.5465,.047,speed/max(.01,rho)));
    vec3 fan=vec3(.041,.054,.054)+vec3(.047,.066,.069)*smoothstep(.1,.42,sin(atan(pts.y,pts.x)*7.+rho*7.));
    float halo=lineAA(rho-.419,.036,speed);
    float hole=1.-smoothstep(.417-speed,.431+speed,rho);
    vec3 col=mix(c*.88,fan,hole*(1.-.79*grate));
    return mix(c*.42,(col+halo*.16)*(1.-.39*dark),reveal);
   }
   return c*mix(.384+.439*bands,.98,frame);
  }
  if(t<13.5){
   float sub=stripes(q.x*3.,.027,fw.x*3.);
   return c*mix(.14+.49*lamella,.9,max(frame,.501*sub));
  }
  if(t<14.5){
   float wires=max(stripes(q.x*12.,.038,fw.x*12.),stripes(q.y*7.,.044,fw.y*7.));
   float frames=max(dark,stripes(q.x*4.,.019,fw.x*4.));
   vec3 tint=mix(vec3(.012,.026,.047),vec3(.042,.072,.126),vKind);
   return mix(tint+vec3(.071)*wires,vec3(.57,.58,.59),frames);
  }
  if(t<15.5){
   float pillar=stripes(q.x*5.,.037,fw.x*5.);
   float tbar=stripes(q.y*2.,.034,fw.y*2.);
   vec3 tint=mix(vec3(.064,.13,.165),vec3(.211,.279,.314),height);
   return mix(tint,vec3(.33,.372,.38),max(frame,max(pillar,tbar)));
  }
  if(t<16.5){
   vec2 coord=vec2((p.x+p.z)*2.,p.y*4.);
   vec2 a=max(fwidth(coord),vec2(.0001));
   float grout=max(stripes(coord.x,.017,a.x),stripes(coord.y,.029,a.y));
   c*=.863+.161*grain2(vPack.xz*1.1)-.102*grout;
   return c*(1.-.186*stripes(q.x,.038,fw.x));
  }
  if(t<17.5)return c*(1.-.707*vert*lineAA(q.y-.818,.103,fw.y)*(1.-.42*bands));
  if(t<18.5){
   falseLight=vec3(.086,.071,.05)*(night+.03);
   return mix(c*.22,vec3(.402,.458,.48),max(dark,stripes(q.y*8.,.044,fw.y*8.)))
  ;}
  if(t<19.5){
   float rail=max(max(dark,stripes(q.x*3.,.031,fw.x*3.)),lineAA(q.y-.824,.016,fw.y));
   float d=grain2(floor(p.xz*1.1));
   if(vKind>.733)falseLight=vec3(.41,.247,.159)*(.45+d*.54)*(night+.024*golden)*(1.-rail);
   float drape=smoothstep(.234,.334,abs(q.x-.5)+vKind*.45);
   return mix(c*(.78+.38*d)+vec3(.115,.12,.119)*drape,vec3(.45,.452,.458),rail);
  }
  if(t<20.5){
   float wire=stripes(q.x*26.,.088,fw.x*26.);
   float hand=max(frame,wire*.829);
   if(side.z>.9&&hand<.197*reveal)discard;
   return c*(.517+.447*wire)
  ;}
  if(t<21.5){
   float leafShade=grain2((p.xz+p.yy*.62)*8.4);
   return c*(.497+.994*leafShade-.16*frame);
  }
  if(t<22.5){
   return c*(.88+.15*grain2(p.xz*.674)-.154*frame);
  }
  if(t<23.5){
   return c*(.68+.292*height+.236*frame-.168*stripes(q.x*5.,.018,fw.x*5.));
  }
  if(t<24.5){
   float shade=max(stripes(q.y*8.,.114,fw.y*8.),frame);
   return c*mix(.391,.921,shade);
  }
  if(t<25.5){
   float rib=stripes(q.x*8.,.164,fw.x*8.);
   return c*(.789+.357*rib);
  }
  if(t<26.5){
   float joint=max(stripes(q.x*4.,.03,fw.x*4.),lineAA(q.y-.817,.018,fw.y));
   float window=1.-max(dark,joint);
   float high=lineAA(q.y-.761,.067,fw.y)*.64+.361;
   float occl=.201+.735*grain2(floor(q*vec2(9.,3.))+vKind*71.);
   falseLight=mix(vec3(.66,.752,.791),vec3(.987,.621,.291),vKind)*window*high*occl*(night+.154*golden+.069);
   return mix(vec3(.06,.07,.078),c*.673,window);
  }
  if(t<27.5)return c*(.61+.157*bands+.246*frame);
  if(t<28.5)return c*(.78+.214*grain2(p.xz+p.yy*.67));
  if(t<29.5){
   float trim=max(stripes(q.x,.024,fw.x),stripes(q.y,.079,fw.y));
   falseLight=c*(.111+.089*trim)*night;
   return c*(.882+.21*trim);
  }
  if(t>40.5&&t<41.5)return c*(.673+.124*vert+.221*grain2(floor(vSuite.xy)));
  if(t>44.5&&t<46.5){
   vec2 count=max(vec2(4.,6.),floor((vSuite.zw-vec2(.048,.022))/vec2(.309,.345)+.5));
   vec2 pattern=(q-.5)*(vSuite.zw/(vSuite.zw-vec2(.048,.022)))*count+.5*count;
   vec2 aa=fw*count;
   float v=max(stripes(pattern.x,.147,aa.x),stripes(pattern.y,.156,aa.y));
   float interior=max(stripes(pattern.x+.092,.158,aa.x),stripes(pattern.y-.106,.184,aa.y));
   float fade=smoothstep(.236,.972,max(aa.x,aa.y));
   float fret=(t<45.5?mix(max(v,frame),.482,fade):0.);
   vec3 back=mix(vec3(.026,.027,.022),vec3(.069,.068,.054),vKind);
   falseLight=vec3(.312,.195,.088)*(.12+.284*step(.58,vKind))*night*(1.-fret);
   return mix(back+c*.135*interior,c*(.728+.282*grain2(vPack.xz*13.1+vPack.y)),fret);
  }
  if(t>46.5&&t<47.5){
   float ribs=max(3.,floor(vSuite.z*8.51+.5));
   float clr=mix(.068,.24,step(.6,vKind));
   float seam=stripes(q.x*ribs,.141,fw.x*ribs);
   float edge=stripes(q.x*3.,.048,fw.x*3.);
   float wave=.971+.147*cos(6.2831853*q.x*ribs)*(1.-smoothstep(.3,1.,fw.x*ribs));
   float f=sin(6.283185*floor(vSuite.z*4.2+.5)*q.x);
   if(side.z>.9&&vSuite.w>.094&&q.y<.182+.15*f)discard;
   return mix(c*(wave-.276*seam),vec3(.518,.51,.443),edge*clr)*(.75+.394*grain2(p.xz*4.96));
  }
  if(t>47.5&&t<48.5){
   float rods=side.x>.5?4.:max(4.,floor(vSuite.z*9.841+.5));
   float wire=stripes(q.x*rods,.073,fw.x*rods);
   float lateral=stripes(q.y*3.,.022,fw.y*3.);
   float rim=max(max(wire,lateral),dark);
   if(vert>.5&&rim<.294*reveal)discard;
   return c*(.489+.534*max(rim,height));
  }
  if(t>48.5&&t<49.5){
   float dirt=grain2(vec2(p.x*4.47+p.z*4.67,p.y*.877));
   float raw=grain2(vec2(p.z*12.11+p.x*17.86,p.y*23.824));
   return c*(.692+.281*dirt+.128*raw-.115*dark);
  }
  if(t>50.5&&t<51.5){
   vec2 grid0=vec2(vSuite.x*4.317,vSuite.y*12.021);
   vec2 span0=max(fwidth(grid0),vec2(.0001));
   grid0.x+=.5*mod(floor(grid0.y),2.);
   float joint=max(stripes(grid0.x,.028,span0.x),stripes(grid0.y,.058,span0.y));
   float v=hash21(floor(grid0));
   return mix(c*(.738+.367*v),vec3(.442,.336,.221),joint*.741);
  }
  if(t>53.5&&t<54.5){
   float v=vSuite.y*11.213;
   float freq=max(.001,fwidth(v));
   float fold=1.-smoothstep(.19,1.,freq);
   float rim=stripes(v,.094,freq);
   float mask=smoothstep(.018,.077,q.x)*(1.-smoothstep(.923,.986,q.x));
   return c*mix(.63,.327+fold*(.272*cos(v*6.283-.451)+.492*rim),mask);
  }
  if(t>51.5&&t<52.5){
   // Sliding leaves in a deep reveal. The inner mesh is offset with viewing
   // direction. One continuous unit UV is shared by all facets of a bow.
   if(side.z<.25)return c*.721;
   float groupID=floor((vSuite.y+.01)*.1);
   vec2 st=(vSuite.xy-vec2(0.,groupID*10.))/max(vec2(.119),vSuite.zw);
   vec2 ft=max(fwidth(st),vec2(.0001));
   float n=max(2.,floor(vSuite.z*1.249+.5));
   float glassEdge=max(stripes(st.x*n,.025,ft.x*n),stripes(st.y,.019,ft.y));
   float midbar=lineAA(st.y-.793,.013,ft.y);
   float key=groupID>.5?(groupID-.5)/715.:vKind;
   float pane=floor(st.x*n);
   float tint=hash21(vec2(key,pane+.149));
   vec2 back=st+.183*vGlance/max(vec2(1.),vSuite.zw);
   float open=step(.763,tint)*step(st.y,.782);
   float lip=stripes((st.x*n-.491),.025,ft.x*n)*open;
   float rails=max(max(glassEdge,midbar),lip);
   float varnish=.447+.584*key;
   float reflection=.132+.167*tint;
   float glare=smoothstep(-.47,.08,-vGlance.y+.042*tint);
   vec3 skyColor=dome(normalize(vec3(-.38,.033-.414*vGlance.y,1.)));
   vec3 shade=c*(.511+.274*tint)*(1.-.412*open);
   float interior=1.-smoothstep(.004,.064,max(abs(back.x-.5)-.5,abs(back.y-.5)-.5));
   float drape=step(.287,key)*smoothstep(.432-key*.254,.462-key*.254,abs(back.x-.5));
   vec3 blind=mix(vec3(.374,.348,.265),vec3(.173,.253,.281),step(.662,fract(key*24.)));
   shade=mix(shade,blind*(.737+.173*fract(tint*5.)+.19*cos(back.x*117.)),drape*.797);
   shade*=.58+.389*interior;
   float bright=step(.681,key);
   falseLight=mix(vec3(1.,.692,.411),vec3(.738,.806,.773),step(.84,key))*bright*(.292+.346*tint)*(.747-.374*drape)*(night+.121*golden);
   falseLight+=skyColor*reflection*(.225+.729*glare)*(.912-.787*open);
   falseLight*=1.-.964*rails;
   return mix(shade,vec3(.17,.197,.19)*varnish,rails);
  }
  if(t>49.5&&t<50.5){
   float bars=max(4.,floor(vSuite.w*11.32+.5));
   float wire=stripes(q.y*bars,.171,fw.y*bars);
   return mix(.381*c,.993*c,max(frame,wire));
  }
  if(t>39.5&&t<40.5){
   float ring=grain2(vec2(q.x*44.,q.y*2.24)+vKind*27.);
   float trim=max(stripes(q.x,.019,fw.x),stripes(q.y,.039,fw.y));
   return c*(.682+.446*ring-.199*trim);
  }
  if(t>41.5&&t<42.5){
   float trim=max(stripes(q.x*9.,.122,fw.x*9.),stripes(q.y,.124,fw.y));
   return c*(.646+.372*trim+.155*grain2(p.zy*8.));
  }
  if(t>42.5&&t<43.5){
   float n=max(2.,floor(vSuite.z*5.6+.5));
   float coord=q.x*n;
   float mask=1.-smoothstep(.268,1.25,fw.x*n);
   float curve=cos(6.2831853*coord-.913);
   float ridge=stripes(coord,.138,fw.x*n);
   float course=stripes(vSuite.y*4.,.049,max(.0001,fwidth(vSuite.y*4.)));
   float hue=hash21(vec2(floor(coord),vKind));
   return c*(.81+.095*height+(.231*curve+.323*ridge+.187*hue-.227*course)*mask);
  }
  if(t>43.5&&t<44.5){
   float x=q.x*7.13,y=q.y*5.01;
   float width=max(fw.x*7.13+fw.y*5.01,.0001);
   float crossbars=max(max(stripes(x+y,.118,width),stripes(x-y,.118,width)),frame);
   if(side.z>.9&&crossbars<.277*reveal)discard;
   return c*(.673+.281*crossbars);
  }
  ${shopSurface}
  return c;
 }
`;
