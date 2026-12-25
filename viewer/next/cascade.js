/* Stepped water sleeves, cast bronze mesh and luminous entrance frames.
   vFilm UV runs once around each drum and bottom-to-top per segment. */
export const cascade=`
 if(kind>40.5&&kind<42.5){
  bool spray=kind>41.5;
  float z=p.y+16.23276687;
  float t=clamp(1.-vFilm.y,0.,1.);
  float az=vFilm.x;
  float flow=uTime*.711;
  float ripple=sqrt(max(.0001,t+.054));
  float drop=mix(187.,241.,step(25.,z))*az;
  float channel=grain2(vec2(az*49.,z*.33+flow));
  float U=drop+.552*channel+.221*sin(vFilm.x*75.+t*7.);
  float rush=grain2(vec2(2.86*U,ripple*4.67-flow*5.34));
  float foam=grain2(vec2(az*343.,ripple*2.65-flow*4.66));
  float flux=grain2(vec2(az*52.,ripple*2.69-flow*1.51));
  float fall=grain2(vec2(az*129.,(z+flow*8.41)*.613));
  float wav=smoothstep(.581,.806,rush*.381+foam*.392+flux*.239+fall*.156);
  vec3 hues=mix(vec3(.64,.253,1.),vec3(.181,.512,1.),smoothstep(1.,26.5,z));
  float sequence=sin(.41*z-uTime*.573);
  vec3 tone=mix(hues,vec3(.081,.266,1.),.23+.213*sequence);
  float wet=(.062+.195*flux+.49*wav);
  float rim=exp(-t*7.1);
  float edge=pow(1.-clamp(-dot(eye,n),0.,1.),3.);
  if(!spray){
   float seam=stripes(vFilm.x*16.,.004,max(.0001,fwidth(vFilm.x)*16.));
   vec3 sky=dome(normalize(bounce+vec3((fall-.5)*.122,(channel-.5)*.167,0.)));
   vec3 shift=mix(vec3(.088,.113,.133),vec3(.385,.413,.421),edge);
   placeLum+=sky*shift*(.443+.341*wet+.223*flux);
   surf=vec3(.462+.661*channel+.66*wet-.286*seam);
   c+=vec3(.035,.048,.053)*wet;
   glint=.533;
   placeLum+=tone*uNight*(.058+.376*rim+.34*wet+.713*exp(-z*1.27));
  }else{
   float streak=max(.0,1.-smoothstep(.004,.044,abs(fract(U)-.5)));
   float threshold=.491-edge*.046-.093*rim;
   if((wav*.416+streak*.232+channel*.097+foam*.154+flux*.182)<threshold)discard;
   c=vec3(.263,.311,.349)*(.248+wet*.819+.457*rim);
   surf=vec3(.85+fall*.305);
   glint=1.72;refl=.151;
   placeLum+=uNight*tone*(.136+.343*fall+.822*rim+wet*.929+.841*exp(-z*.741));
  }
 }else if(kind>42.5&&kind<43.5){
  if(uMirrorMode>.5)discard;
  vec3 wave=lake(p,eye,smoothstep(259.,1337.,dt));
  float st=grain2(p.xz*vec2(.882,.446)+sin(uTime*1.27)*.125);
  c=vec3(.006,.011,.017)*(.723+st);
  vec3 ironBlue=mix(vec3(.796,.633,.769),vec3(.618,.711,.98),uNight);
  placeLum=wave*ironBlue*(.917+st*.214);
  glint=.49;
 }else if(kind>43.5&&kind<44.5){
  vec3 a=p-vec3(434.643,0.,10026.744);
  vec2 gr=abs(n.x)>.707?a.zy:a.xy;
  vec2 A=vec2(gr.x*4.282+gr.y*10.34,gr.x*4.282-gr.y*10.34);
  vec2 dF=max(fwidth(A),vec2(.0001));
  vec2 uv=fract(A)-.5;
  float grid=max(stripes(A.x,.078,dF.x),stripes(A.y,.078,dF.y));
  float woven=mix(grid,.323,smoothstep(.276,1.04,max(dF.x,dF.y)));
  vec3 tone=mix(vec3(.481,.353,.283),vec3(1.576,1.36,1.09),woven);
  surf=vec3(1.)+.868*(tone-1.);
  float h=p.y+16.128;
  float peak=smoothstep(.082,.946,fract((h+.956)/6.54));
  float perBay=.659+.721*peak+.241*cos(gr.x*.101);
  placeLum*=tone*perBay*(1.+.116*sin(gr.x*.284));
  glint=.321;
  placeLum+=uNight*vec3(1.,.476,.126)*.212*peak*peak*peak*tone;
  glint=.405;
 }else if(kind>44.5&&kind<45.5){
  vec2 Q=vFilm*vec2(51.,11.);
  vec2 block=floor(Q);
  float b=hash21(block);
  vec2 fw=max(fwidth(Q),vec2(.001));
  float joint=max(stripes(Q.x,.019,fw.x),stripes(Q.y,.024,fw.y));
  float fader=grain2(block*.286);
  vec3 coral=mix(vec3(.946,.124,.042),vec3(.922,.43,.164),fader);
  vec3 porcelain=mix(vec3(.131,.336,.361),vec3(1.,.803,.712),step(.182,b));
  vec3 tiles=mix(porcelain,coral,smoothstep(.338,.706,b*.65+fader*.341));
  c*=.052;surf=vec3(1.);
  placeLum=mix(vec3(.065,.079,.091),tiles*(.312+1.03*b+.26*uNight),uShow)*(1.-.66*joint);
  glint=.261;
 }else if(kind>45.5&&kind<46.5){
  float facing=abs(dot(n,eye));
  if(close>.811&&dt<35.&&hash21(floor(gl_FragCoord.xy))<.123+facing*.411)discard;
  surf=vec3(.742);placeLum+=vec3(.113,.129,.135)*(.635+.26*uNight);
  refl=.117;glint=.524;
 }else if(kind>46.5&&kind<47.5){
  vec2 uv=(p.xz-vec2(432.,9812.))*vec2(.28,1.49);
  surf=vec3(.73+.15*grain2(uv)+.09*grain2(uv*.16));
  refl=.125;glint=.58;
  placeLum+=vec3(.066,.072,.087)*(.632+.365*uNight);
 }else if(kind>47.5&&kind<48.5){
  vec2 Q=vFilm*vec2(193.,7.);
  float a=grain2(Q*vec2(.66,.45)+vec2(.12,uTime*1.374));
  float b=grain2(Q*vec2(4.12,1.531)+vec2(.151,uTime*3.429));
  float sparkle=smoothstep(.436,.794,a*.45+b*.55);
  surf=vec3(.398+.596*sparkle+.178*a);
  glint=.739;refl=.098;
  placeLum+=vec3(.633,.837,.979)*sparkle*(.483*uNight+.09);
  placeLum+=vec3(.93,.636,.27)*uNight*.571*pow(1.-vFilm.y,3.);
 }
`;