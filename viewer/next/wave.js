/* Shared detail materials for large glazed concourses. vFilm is optional,
   with a metre-based fallback on the sunken court and clerestories. */
export const waveMaterials=`
 if(kind>39.5&&kind<40.5){
  float noiseK=grain2(p.xz*.13+p.y*.11);
  placeLum+=dome(normalize(bounce))*.105;
  c*=.891+.127*noiseK;
  glint=.32;
 }
 if(kind>36.5&&kind<39.5){
  vec2 rpos=p.xz-vec2(-294.,9799.);
  vec2 geo=mat2(-.0279216,-.99961,-.99961,.0279216)*rpos;
  float z=p.y+17.58776;
  vec3 toEye=-eye;
  if(kind<37.5){
   vec2 g=vec2((an.x>an.z?geo.x:geo.y)/1.429,(z-34.026)/3.939);
   vec2 grid=vFilm.x+vFilm.y>.0001?vFilm*vec2(20.,1.):g;
   vec2 pix=max(vec2(.0001),fwidth(grid));
   vec2 frames=vec2(stripes(grid.x,.021,pix.x),stripes(grid.y-.586,.009,pix.y));
   float fade=1.-smoothstep(.46,1.31,max(pix.x,pix.y));
   float bolt=max(frames.x,frames.y)*fade;
   float rand=hash21(floor(g)+.91);
   float band=smoothstep(.798,.871,fract(grid.y))*(1.-smoothstep(.935,1.,fract(grid.y)));
   float shade=1.-fade*(.31*bolt+.163*band);
   vec3 r=normalize(bounce+vec3(.002,.009,.004)*(rand-.5));
   float fres=pow(1.-clamp(dot(toEye,n),0.,1.),3.);
   // Move the start of the reflection sampleOrigin past the vertical prism of the
   // oversailing roof, otherwise the tower detects its own simplified volume.
   vec3 sampleOrigin=p+vec3(n.x,0.,n.z)*34.;
   vec3 sky=reflectDistrict(sampleOrigin,sampleOrigin-uCentre,r,.351+.252*fres,close);
   float width=an.x>an.z?abs(geo.x)/243.6:abs(geo.y+12.)/198.6;
   float wing=smoothstep(.454,.462,width-max(0.,z-34.)/126.);
   c*=mix(vec3(1.023),vec3(.288,.463,.516),wing);
   sky*=mix(vec3(1.),vec3(.687,.797,.859),wing);
   float zenith=smoothstep(-.15,.473,r.y);
   vec3 tint=mix(vec3(.736,.811,.842),vec3(.831,.926,.95),zenith);
   vec3 clouds=sky*tint*(.904+.126*rand);
   float top=smoothstep(85.,120.,z);
   placeLum+=clouds+uNight*vec3(.014,.045,.212)*(.151+top*1.302);
   c*=.774+.186*rand;surf*=shade;
   placeLum=placeLum*shade+bolt*vec3(.049,.06,.072);
   glint=.41;
  }else if(kind<38.5){
   vec2 geoUV=abs(geo.y+12.)*.0017>abs(geo.x)*.0014?geo.xy:geo.yx;
   vec2 skin=geoUV*vec2(1.688,.0364);
   vec2 fw=max(fwidth(skin),vec2(.0001));
   float seam=stripes(skin.x,.043,fw.x)*(1.-smoothstep(.38,1.19,fw.x));
   float section=stripes(skin.y,.0035,fw.y)*(1.-smoothstep(.22,.62,fw.y));
   float wear=.063*grain2(geo*.22)+.069*grain2(geo*.027);
   c*=.863+wear+.106*hash21(floor(skin/vec2(3.,1.)))-.284*seam-.21*section;
   glint=.365;refl=.016;
  }else{
   vec2 grid=geo/vec2(1.779,1.693);
   vec2 fw=max(fwidth(grid),vec2(.0001));
   float frame=max(stripes(grid.x,.027,fw.x),stripes(grid.y,.028,fw.y));
   float t=hash21(floor(grid)+.883);
   vec3 sky=dome(normalize(bounce+vec3(.002,.016,.009)*(t-.5)));
   float shade=1.-.447*frame*(1.-smoothstep(.26,1.,max(fw.x,fw.y)));
   c*=shade*(.499+.186*t);
   placeLum=(placeLum+sky*vec3(.191,.233,.248)*(.796+.199*t))*shade;
   glint=.538;
  }
 }`;
