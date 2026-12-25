/* Surface IDs 26–36. Units in metres. Variations are tied to local stone
   courses and roof pitches, not to the current view. */
export const masonry=`
  if(kind>35.5&&kind<36.5){
   float fres=pow(1.-max(0.,dot(-eye,n)),3.);
   float diff=hash21(floor(planeUV*vec2(.612,.318)));
   vec3 r=normalize(bounce+vec3(.004*(diff-.5),.009*(diff-.5),0.));
   vec3 sky=reflectDistrict(p,p-uCentre,r,.292+.216*fres,close);
   placeLum+=sky*vec3(.856,.703,.854)*(.818+.296*diff);
   surf*=.655+.251*diff;
   glint=.407;
  }
  if(kind>32.5&&kind<35.5){
   vec3 tv=p-vec3(2752.59,-7.0323,-543.03);
   float radius=length(tv.xz);
   float theta=atan(tv.z,tv.x);
   if(kind<33.5){
    // Rose curtain glass, with separate bands around the two inverted profiles.
    vec2 f=vec2(theta*11.459, tv.y/4.52);
    float shift=hash21(floor(f));
    vec3 sky=reflectDistrict(p,p-uCentre,normalize(bounce+vec3(.006*shift,.01*shift,0.)),.386,close);
    float skirt=1.-step(100.,tv.y);
    vec3 ruby=mix(vec3(.996,.168,.237),vec3(.717,.264,.206),skirt);
    c*=mix(vec3(1.0,1.122,1.012),vec3(.827,1.218,.841),skirt);
    sky=mix(sky,dome(normalize(bounce))*.204,skirt*.627);
    float fres=pow(1.-max(0.,dot(-eye,n)),3.);
    placeLum+=sky*mix(ruby,vec3(.833,.465,.538),fres)*(.899+.283*shift);
    vec2 wires=vec2(f.x*3.,tv.y*5.81),fway=clamp(fwidth(wires),vec2(.001),vec2(3.));
    float dotted=stripes(wires.x,.144,fway.x)*stripes(wires.y,.225,fway.y);
    if(tv.y>150.)placeLum+=uNight*uShow*vec3(.097,.516,.975)*dotted;
    surf*=.725+.284*shift;glint=.422;
   }else if(kind<34.5){
    vec2 uv=vec2(theta*26.,tv.y*2.869);
    vec2 fw=max(vec2(.0001),fwidth(uv));
    float grid=stripes(uv.x,.014,fw.x)+stripes(uv.y,.012,fw.y);
    surf=vec3(.971+.044*grain2(uv*.119)+.019*grain2(uv*2.)-.106*grid);
    float scatter=.185+.684*pow(1.-clamp((tv.y-43.)/159.,0.,1.),2.)+.476*smoothstep(149.,198.,tv.y);
    placeLum*=.46;
    placeLum+=uNight*vec3(.019,.138,.612)*scatter*(.617+.353*sin(theta*4.-1.144))*(.46+.54*uShow);
   }else{
    float flow=grain2(planeUV*vec2(5.,2.4));
    float foam=grain2(planeUV*21.)*.224+grain2(planeUV*3.811)*.74;
    float shine=smoothstep(.418,.715,flow)*smoothstep(.286,.706,foam);
    placeLum+=uNight*shine*vec3(.093,.272,.451);
    c+=vec3(.324,.421,.409)*shine;
    glint=.777;refl=.125;
   }
  }
  if(kind>31.5&&kind<32.5){
   vec3 rock=texture2D(uCampusRoad,p.xz*.436).rgb;
   float pat=grain2(p.xz*.235)*.12+grain2(p.xz*.041)*.176;
   surf*=vec3(.704+.419*smoothstep(.024,.44,rock.r)+pat);
   glint=.055;
  }
  if(kind>25.5&&kind<31.5){
   if(kind<27.5||abs(kind-30.)<.48){
    bool brick=abs(kind-27.)<.48;
    vec2 block=brick ? vec2(.306,.117):kind<27.5 ? vec2(.342,.223):vec2(.516,.261);
    vec2 g=planeUV/block;
    vec2 fw=min(vec2(4.),max(fwidth(g),vec2(.0001)));
    float depthFade=1.-smoothstep(.29,1.44,max(fw.x,fw.y));
    float rowID=floor(g.y);
    float r=hash21(vec2(rowID,.212));
    g.x+=mod(rowID,2.)*.497;
    if(kind<26.5)g.x=g.x*(.836+r*.377)+r;
    float v=hash21(floor(g)+.294);
    float h=hash21(floor(g)+.734);
    float age=grain2(planeUV*.397);
    float joint=max(stripes(g.x,.014,fw.x),stripes(g.y,.027,fw.y));
    vec3 a=(kind<26.5)?mix(vec3(.724,.806,.919),vec3(1.193,1.035,.843),h)*(.608+.748*v):vec3((brick?.798:.847)+(brick?.36:.309)*v);
    surf*=mix(vec3(.99),a,depthFade)*(.773+.31*age+.148*grain2(planeUV*14.41));
    surf*=1.-(.246+.124*age)*joint*depthFade;
    glint=.077;
   }else if(kind<28.5){
    vec2 q=planeUV*vec2(4.04,5.26);
    vec2 fw=max(fwidth(q),vec2(.00003));
    float ridge=stripes(q.x,.044,fw.x);
    float joint=stripes(q.y,.031,fw.y);
    float tile=hash21(floor(q));
    float raw=grain2(planeUV*.371)*.228+grain2(planeUV*2.02)*.12;
    surf*=.81+raw+(.192*(tile-.5)+.32*ridge-.44*joint)*(1.-smoothstep(.214,.86,max(fw.x,fw.y)));
    glint=.199;refl=.036;
   }else if(kind<29.5){
    vec2 st=p.xz;
    vec3 turf=texture2D(uFieldTurf,st*.142).rgb;
    float s=grain2(st*.043)*.229+grain2(st*.253)*.159+grain2(st*1.924)*.099;
    float wet=grain2(st*.031+grain2(st*.117)*.38)*.68+grain2(st*.143)*.32;
    float wear=1.-smoothstep(.18,.476,wet);
    c*=mix(vec3(.916,1.011,.93),vec3(1.329,.895,.84),wear);
    c*=vec3(.523+.434*smoothstep(.045,.37,turf.g)+s);
    c+=vec3(.005,.021,.002)*grain2(st*4.24);
   }else if(kind>30.5){
    if(uMirrorMode>.5)discard;
    c=vec3(.003,.008,.007);
    placeLum=lake(p,eye,smoothstep(530.,1900.,dt));
   }
  }
`
