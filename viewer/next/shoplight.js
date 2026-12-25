export const shopSurface=`
  // The room belongs to the entire facade. Look through a virtual aperture
  // into the common metric box rather than one tiled "interior" per pane.
  if(t>29.5){
   if(t<31.5||abs(t-34.)<.48||abs(t-36.)<.48||abs(t-39.)<.48){
    if(wallFace.z<.7)return c*.663;
    vec2 span=max(vSuite.zw,vec2(.16)),pt=clamp(vSuite.xy,vec2(.005),span-.005);
    float oak=step(33.5,t)*(1.-step(35.5,t)),store=step(30.5,t)*(1.-step(31.5,t)),hall=step(35.5,t)*(1.-step(38.5,t)),bake=step(38.5,t);
    float code=hash21(floor(span*13.21)+t);
    vec3 light=mix(vec3(1.,.701,.451),vec3(.694,.857,1.),.579*store+.284*(1.-oak)*code);
    light=mix(light,vec3(1.,.749,.513),bake);
    light=mix(light,vec3(1.,.582,.233),oak*(.387+.436*code));
    vec2 dir=vGlance;
    float depth=3.394+1.506*code;
    vec2 sideDist=abs((step(vec2(0.),dir)*span-pt)/max(abs(dir),vec2(.0001)));
    float depthHit=min(depth,min(sideDist.x,sideDist.y));
    vec2 xy=pt+dir*depthHit;
    bool slab=sideDist.y<=depthHit;
    bool back=depthHit>=depth;
    vec2 surfaceXY=slab?vec2(xy.x,depthHit):vec2(back?xy.x:depthHit,xy.y);
    vec2 dp=clamp(fwidth(surfaceXY),vec2(.0008),vec2(.095));
    float grain=grain2(surfaceXY*vec2(4.1,11.4)+code);
    float w=span.x,h=span.y;
    float nearShadow=smoothstep(-.112,.759,min(xy.x,w-xy.x)+.213);
    if(!slab&&!back)nearShadow=smoothstep(-.352,.95,depthHit);
    float wallHeight=xy.y/h;
    vec3 lum=vec3(0.);
    float halo=0.;
    if(slab){
     vec2 sk=surfaceXY;
     if(dir.y>.0){
      // Recessed downlights, tracks and slatted ceilings.
      vec2 pad=vec2(.975+code*.52,1.267);
      vec2 r=abs(fract((sk-.526)/pad+.5)-.5)*pad;
      float track=stripes((sk.y-.526)/pad.y,.027,dp.y);
      float slat=stripes(sk.x*6.87,.116,dp.x*6.87);
      float fall=dot(r,r);
      float spot=1.-smoothstep(.068,.086+length(dp)*.39,length(r));
      lum=mix(vec3(.27,.255,.209),vec3(.124,.089,.041),oak)*(.641+grain*.37-.19*slat-.234*track)*nearShadow;
      lum+=vec3(.41,.367,.292)*exp(-14.*fall);
      halo=2.77*spot;
     }else{
      vec2 tile=surfaceXY/.613;
      float joints=max(stripes(tile.x,.009,dp.x/.613),stripes(tile.y,.009,dp.y/.613));
      float value=.17+.071*hash21(floor(tile));
      lum=vec3(1.,.943,.858)*(.762+.36*grain)*(1.-.54*joints)*value*nearShadow*(.75+.18*depthHit);
      lum*=1.-.71*smoothstep(depth-1.67,depth-.104,depthHit);
     }
    }else{
     // Real depth to the side return, wall bands and shelves.
     float stripe=surfaceXY.x;
     float u=fract(stripe*.852+code);
     float rib=stripes(stripe*6.7,.181,dp.x*6.7);
     float vLouvre=stripes(stripe*.852+code,.038,dp.x);
     float wallPanel=max(vLouvre,.717*stripes(surfaceXY.y/h-.34,.026,dp.y/h));
     float kick=step(wallHeight,.174);
     vec3 cream=mix(vec3(.342,.344,.331),vec3(.509,.376,.239),oak+.17*code);
     vec3 wood=mix(vec3(.058,.051,.04),vec3(.233,.104,.035),oak);
     lum=mix(cream,wood,max(.817*wallPanel,kick));
     lum*=.591+.119*grain+.23*(1.-rib*oak)+.094*code;
     float sA=max(store,bake)*(1.-hall);
     float tall=store>.5?.781:.629;
     float shelf=step(.104,wallHeight)*step(wallHeight,tall)*(1.-vLouvre)*max(sA,(back?.69:.137)*(1.-hall));
     vec2 carton=vec2(stripe*mix(6.4,8.1,store),xy.y*mix(2.36,3.11,store));
     vec2 grid=floor(carton),loc=fract(carton);
     float f=hash21(grid+code*61.51),k=hash21(grid+code*136.12);
     float product=paneAA(loc,vec2(.5,.32+.114*f),vec2(.335+.086*k,.212+.166*f),dp*vec2(6.,3.));
     vec3 label=mix(vec3(.626,.089,.046),vec3(.988,.681,.108),f*1.37);
     if(f>.684)label=mix(vec3(.042,.239,.182),vec3(.145,.293,.511),k);
     if(f<.191)label=vec3(.681,.692,.411);
     label=mix(label,vec3(.971,.912,.846),.85*lineAA(loc.y-.521,.089,dp.y*2.));
     if(bake>.5){
      label=mix(vec3(.612,.277,.068),vec3(.911,.69,.322),k);
      product=1.-smoothstep(.427,.562,length((loc-vec2(.51,.314))*vec2(.921,2.149)));
     }
     float seam=stripes(carton.y,.061,dp.y*3.);
     vec3 goods=mix(vec3(.038,.041,.037),label*(.531+.27*k),product*(1.-step(k,.14)));
     goods=mix(goods,vec3(.369,.298,.196),seam);
     lum=mix(lum,goods,shelf);
     float lightbox=paneAA(vec2(u,wallHeight),vec2(.5,.803),vec2(.442,.124),vec2(dp.x,dp.y/h))*(back?1.:.477);
     vec3 menu=mix(vec3(.089,.076,.061),vec3(.923,.391,.066),step(.537,hash21(vec2(floor(stripe*.852+code),code))));
     float mark=paneAA(vec2(u,wallHeight),vec2(.275,.792),vec2(.152,.097),vec2(dp.x,dp.y/h));
     menu=mix(menu,vec3(.917,.796,.483),mark*(.43+.532*grain));
     menu+=max(.0,.537-lineAA(u-.726,.259,dp.x)*.107)*step(.5,u)*stripes(wallHeight*19.,.117,dp.y*19./h);
     lum=mix(lum,menu,lightbox*(1.-hall)*(1.-store*.79));
     float over=pow(max(.0,1.-abs(u-.5)*1.78),1.87);
     lum*=((.203+.497*wallHeight+.31*over)+.418*smoothstep(.383,.841,wallHeight)*over)*(.461+.539*nearShadow);
     float strip=lineAA(wallHeight-.939,.012,dp.y/h);
     halo=strip*(back?1.42:.681);
    }
    // Counter with a stone sill, its own front and a row of small objects.
    vec2 bar=pt+dir*1.628;
    if(depthHit>1.628&&hall<.5&&w>2.392){
     float spanU=bar.x/w;
     float ctr=bar.y-(.829+.163*store);
     float wing=step(.106,spanU)*step(spanU,.845);
     if(wing>.5&&ctr<.063){
      float edge=lineAA(ctr,.043,.008);
      float grooves=stripes(bar.x*12.313,.119,.015);
      lum=mix(vec3(.367,.243,.128),vec3(.179,.092,.047),oak)*(.744+.163*grain-.261*grooves);
      lum=mix(lum,vec3(.526,.436,.315),edge);
      halo=.319*exp(-28.*abs(ctr+.114));
     }
     float box=paneAA(vec2(spanU,ctr),vec2(.699,.168),vec2(.061,.183),vec2(.005,.005));
     lum=mix(lum,vec3(.027,.037,.044),box);
     if(bake>.5&&wing>.5&&ctr<.127&&ctr>-.817){
      vec2 baked=bar*vec2(3.581,3.115);
      float fill=hash21(floor(baked));
      float cake=1.-smoothstep(.394,.469,length((fract(baked)-vec2(.5,.38))*vec2(1.,1.558)));
      lum=mix(vec3(.13,.123,.114),mix(vec3(.746,.619,.482),vec3(.491,.208,.064),fill),cake);
      lum+=vec3(.091,.093,.089)*(.56+.433*sin(bar.x*3.));
      halo=stripes(baked.y,.051,.041)*.634;
     }
     if(ctr>.068&&ctr<.262&&spanU>.231&&spanU<.531){
      float cans=paneAA(vec2(fract(bar.x*7.),ctr),vec2(.5,.161),vec2(.318,.093),vec2(.021,.016));
      lum=mix(lum,vec3(.72,.601,.404)*(.624+.163*sin(bar.x*17.)),cans);
     }
    }
    // A faint environmental reflection stays at the front glass.
    float rim=max(dark,frame*.31);
    float fresnel=1.-inversesqrt(1.+dot(dir,dir));
    float glint=.127+.362*fresnel+.038*grain2(vPack.xz*1.18);
    float sky=smoothstep(.13,.297,-dir.y+.032*grain2(vPack.xz*.47));
    vec3 reflection=mix(vec3(.091,.161,.187),vec3(.276,.37,.431),sky);
    float faded=1.-smoothstep(.129,.536,max(fw.x,fw.y));
    lum=mix(vec3(.129,.141,.124),lum,faded);
    float lumen=(.407+.54*code+.207*store)*(1.-.731*hall);
    vec3 radiance=light*(lum*lumen+vec3(halo*.84));
    falseLight=((.016+.188*lum)+radiance*.793)*(night+.273*golden+.251)*(1.-rim)*(.923-.427*fresnel);
    vec3 surface=mix(lum*light*.391,reflection,glint);
    return mix(surface,c*.621,rim*.817);
   }
   if(t<32.5){
    float ring=grain2(vec2(q.x*41.,q.y*2.1)+vKind*24.);
    float tulip=grain2(vec2(q.x*157.,q.y*1.6)+vKind*18.);
    return c*(.707+.283*ring+.121*tulip-.096*dark);
   }
   if(t<33.5){
    float grid=stripes(q.y*39.,.124,fw.y*39.);
    return c*(.754+.12*grain2(p.xz*1.2)-.32*grid);
   }
   if(t<35.5){
    float leaf=grain2((p.xz+vec2(p.y*.23,p.y*.735))*17.);
    if(leaf<.14+q.y*.38&&side.y<.5)discard;
    return c*(.414+.833*leaf+.126*grain2(p.xy*27.));
   }
   if(t<37.5){
    vec2 pane=q*vec2(7.,10.);pane.x+=.5*mod(floor(pane.y),2.);
    float grout=max(stripes(pane.x,.027,fw.x*7.),stripes(pane.y,.029,fw.y*10.));
    return c*(.731+.172*hash21(floor(pane))+.12*grout);
   }
   if(t<38.5){
    return mix(c,vec3(.624,.551,.427),.924*stripes(q.x*13.,.217,fw.x*13.))*(.782+.205*grain2(p.xz*29.));
   }
  }
`
