/* Domestic surfaces, all visual inference.
UV maps a single lit opening instead of repeating over a whole elevation. */
export const rooms=`
vec3 compressor(vec3 base,vec2 uv){
  vec2 a=max(fwidth(uv),vec2(.00001));
  vec2 t=(uv-vec2(.363,.506))*vec2(1.431,1.);
  float rho=length(t),s=max(.00001,fwidth(rho));
  float occlusion=smoothstep(.432-s,.432+s,rho);
  float radials=stripes(rho*14.,.137,14.*s);
  float grate=stripes(atan(t.y,t.x)*2.5465,.037,max(a.x,a.y)/max(.01,rho));
  float screen=max(radials,grate*.847);
  float hub=1.-smoothstep(.067,.13,rho);
  float edges=lineAA(rho-.414,.027,s)+lineAA(rho-.454,.009,s);
  vec3 fan=mix(vec3(.036,.046,.052),base*.37,.27+.14*cos(atan(t.y,t.x)*5.+rho*7.));
  vec3 unit=mix(mix(fan,base*.88,max(hub,screen)),base,occlusion);
  unit*=1.-.25*paneAA(uv,vec2(.83,.328),vec2(.125,.195),a);
  unit+=.21*base*paneAA(uv,vec2(.83,.328),vec2(.125,.195),a)*stripes(uv.y*14.,.149,a.y*14.);
  unit=mix(unit,vec3(.114,.183,.218),paneAA(uv,vec2(.827,.735),vec2(.087,.036),a));
  unit*=1.-.44*lineAA(uv.x-.688,.004,a.x);
  return unit*(1.-.359*min(1.,edges));
}
// Approximate a shallow return inside the glazing, with view-dependent
// parallax and a fold position controlled by a per-pane value.
vec3 windowSkin(vec3 c,vec3 p,vec3 n,vec2 uv,float m,vec3 toEye,
  vec3 reflection,float seed,inout vec3 lum){
  float angle=max(.086,dot(n,toEye));
  vec3 tangent=normalize(cross(vec3(0.,1.,0.),n)+vec3(.000001));
  vec2 delta=vec2(dot(toEye,tangent),toEye.y)/angle;
  vec2 front=uv, back=uv-.074*delta;
  vec2 wf=max(fwidth(uv),vec2(.0001));
  vec2 fade=1.-smoothstep(.21,1.1,wf);
  float twin=step(17.5,m)*step(m,18.5),tri=step(18.5,m)*step(m,19.5);
  bool modern=m>28.5;
  float columns=modern?mod(m,4.):1.+twin+2.*tri;
  float vertical=stripes(uv.x*columns,.028,columns*wf.x)*fade.x;
  float header=m>36.?.219:m>32.?.722:m>28.?.765:m>23.5?.842:.781;
  float lt=lineAA(uv.y-header,.0134,wf.y)*fade.y;
  float crossbar=lt*(modern?m>36.?.13:.917:m>23.5?.206:1.);
  float border=max(stripes(uv.x,m>23.5?.047:.026,wf.x),stripes(uv.y,.023,wf.y));
  float post=clamp(max(max(vertical,crossbar),border),0.,1.);
  float lip=lineAA(uv.y-.101,.0064,wf.y)*(m>23.5?.65:1.);
  float glassShade=smoothstep(.013,.164,uv.y)*(1.-smoothstep(.658,1.01,uv.y)*.41);
  float wrap=1.-paneAA(back,vec2(.5),vec2(.515),wf);
  float curtain=abs(back.x-.5);
  float t=fract(seed*7.73);
  float drape=step(.267,t)*smoothstep(.437-.489*t,.485-.489*t,curtain);
  float fold=sin(back.x*69.+2.5*seed);
  float blind=step(.871,seed)*(1.-smoothstep(.013+.723*fract(seed*17.),.062+.723*fract(seed*17.),1.-back.y));
  vec3 sheer=mix(vec3(.267,.28,.242),vec3(.436,.405,.341),fract(seed*53.7));
  sheer=mix(sheer,vec3(.211,.292,.295),step(.556,t));
  vec3 home=c*(.45+.549*glassShade);
  home=mix(home,sheer*(.79+.246*fold*fade.x),.873*drape);
  home=mix(home,vec3(.33,.309,.268)*(.881+.253*stripes(back.y*28.,.097,wf.y*28.)),blind);
  float interior=smoothstep(-.001,.049,back.y)*(1.-.611*wrap);
  home*=.69+.31*interior;
  float fres=pow(1.-clamp(angle,0.,1.),2.);
  float ghost=.24*stripes((back.x-seed)*3.,.015,wf.x*3.)+.147*stripes(back.y*4.,.011,wf.y*4.);
  float trace=clamp(post+lip,0.,1.);
  lum*=mix(.318,1.,interior)*(1.-.61*drape)*(1.-.43*blind)*(1.-ghost);
  lum+=reflection*vec3(.771,.875,.961)*(.68+.423*fres-.375*drape);
  vec3 tube=m>36.?vec3(.047,.066,.071):m>32.?vec3(.127,.085,.055):modern?vec3(.186,.201,.205):vec3(.643,.633,.579);
  home=mix(home,tube,.961*trace);
  lum*=1.-.956*trace;
  return home;
}
`;
export const handmade=`
  if(abs(kind-26.)<.46){
    mat2 court=mat2(.852640,-.522499,.522499,.852640);
    vec2 k=(court*(p.xz-vec2(-1154.,145.)))*vec2(4.236,5.29),aa=max(fwidth(k),vec2(.0001));
    float grid=max(stripes(k.x,.023,aa.x),stripes(k.y,.024,aa.y));
    float variety=(hash21(floor(k))-.5)*(1.-smoothstep(.25,1.,max(aa.x,aa.y)));
    surf*=.987+.105*variety-.327*grid;
    glint=.064;
  }
  if(kind>15.5&&kind<25.5){
   vec2 qt=vFilm;
   vec2 aq=max(fwidth(qt),vec2(.00001));
   if(kind<16.5)c=compressor(c,qt);
   else if(kind<19.5||abs(kind-24.)<.46){
    float seed=fract(dot(c,vec3(461.93,187.04,212.73))+dot(vLight.rgb,vec3(55.1,98.4,165.1)));
    vec3 refl=reflectDistrict(p,p-uCentre,bounce,.209,close);
    c=windowSkin(c,p,n,qt,kind,-eye,refl,seed,placeLum);
    glint=.164;
   }
   else if(kind<20.5){
    float mask=max(stripes(qt.x*12.,.066,aq.x*12.),stripes(qt.y*2.,.027,aq.y*2.));
    float fade=1.-smoothstep(.41,1.21,aq.x*12.);
    if(mask<mix(.198,.49,fade))discard;
    glint=.17;refl=.013;
   }
   else if(kind<21.5){
    vec2 jac=vec2(planeUV.x*5.,planeUV.y*10.);
    vec2 k=max(fwidth(jac),vec2(.0001));
    float grout=max(stripes(jac.x,.019,k.x),stripes(jac.y,.037,k.y));
    surf*=1.-.18*grout+.049*(hash21(floor(jac))-.5)*(1.-smoothstep(.28,.85,k.y));
    glint=.077;
   }else if(kind<22.5){
    float dirty=grain2(planeUV*vec2(.38,2.31))*.15+.071*grain2(planeUV*vec2(.57,.86));
    surf*=.9+dirty;
   }else if(kind<23.5){
    float fringe=.22*grain2(planeUV*4.)+.662*grain2(planeUV*1.9);
    surf*=.62+.83*grain2(planeUV*18.);
    if(fringe>.08+qt.y*.815)discard;
   }else if(kind>24.5){
    vec2 st=qt*vec2(7.,11.);
    vec2 dr=max(fwidth(st),vec2(.0001));
    surf*=.98-.315*max(stripes(st.x,.025,dr.x),stripes(st.y,.024,dr.y));
   }
  }
`;
