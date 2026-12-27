/* Close-range residential finishes. The wall sees the CPU's existing bay
 * and floor coordinates. No new uniforms, textures, or renderer passes.
 * Evidence channels: vSource.y = 1 for CBMF residential, 2 for OSM housing.
 * Fade the metric relief before the facade is subpixel. */
export const relief=`
   if(!small&&!revived&&vSource.y>.5&&(aged||recent||family==0.)&&viewDist<89.){
    float reach=1.-smoothstep(43.,89.,viewDist);
    float under=1.-smoothstep(.0,.16,bottom-grid.y);
    float water=step(grid.y,bottom)*hr;
    float capDrip=1.-smoothstep(.013,.124,1.-grid.y);
    float seam=lineAA(grid.y-.983,.007,dx.y);
    float returnShade=0.;
    if(!blank){
     // Contact at the sides and underside of a projecting sill. No hole
     // is cut in the building. The window uses the same meters as the trim.
     float edgeX=abs(local.x)-dims.x;
     float trimX=1.-smoothstep(.026,.102,edgeX);
     float where=1.-smoothstep(.0,.087,max(edgeX-.002,abs(local.y)-dims.y));
     returnShade=where*.193+.356*under*trimX*step(grid.y,bottom);
     if(balcony&&f>.5)returnShade+=.184+.172*capDrip;
     if(aged&&stair)returnShade+=.22*lineAA(abs(grid.x-.5)-.301,.054,dx.x);
    }
    vec3 coated=apron;
    if(aged){
     // Local repairs in the limewash, drip marks just below individual
     // openings, and mortar beveled in the direction of the sky.
     float speck=grain2(meter*vec2(17.013,14.499));
     float repair=grain2(meter*vec2(1.24,1.59))+.23*speck;
     vec2 strands=vec2(meter.x*24.57,cell.y+.247*grid.y);
     float trails=grain2(strands);
     float green=smoothstep(.663,.962,repair)*(.279+.721*dirt);
     float scaled=1.-smoothstep(.019,.063,d);
     float stain=trails*trails*water*under;
     if(family==24.||family==25.){
      bool clay=family==24.;
      vec2 bond=meter*(clay?vec2(4.017,13.812):vec2(6.74,13.46));
      vec2 px=max(fwidth(bond),vec2(.0002));
      if(clay)bond.x+=mod(floor(bond.y),2.)*.5;
      float sideJoint=stripes(bond.x-.032,.019,px.x);
      float edgeJoint=stripes(bond.y-.073,.034,px.y)-stripes(bond.y+.079,.023,px.y);
      float temper=clay?.137:.061;
      coated*=1.+scaled*(.112*sideJoint-.203*edgeJoint+temper*(speck-.5));
     }else{
      float worn=smoothstep(.848,.952,repair+.074*dirt)*scaled;
      coated=mix(coated,coated*vec3(.76,.698,.646),worn*(.32+.217*water+.227*capDrip));
      coated*=1.+(.095+.068*green)*(speck-.5)*scaled;
     }
     coated*=vec3(1.102,1.098,1.081)-vec3(.103,.071,.112)*green-.207*stain*scaled-.061*seam;
    }else{
     float slabJoint=stripes(meter.x*.945,.004,d*2.76);
     coated*=1.-.068*slabJoint-.097*seam+.074*lineAA(grid.y-.968,.007,dx.y);
    }
    // A weathered skirt with a ceramic coping on the entrance level.
    if(f==0.){
     float height0=aged?.269:.228;
     float toe=1.-smoothstep(height0-dx.y,height0+dx.y,grid.y);
     float cap0=lineAA(grid.y-height0,.011,dx.y);
     vec2 ashlar=meter*(aged?vec2(2.41,5.73):vec2(1.31,2.74));
     vec2 px=max(fwidth(ashlar),vec2(.0001));
     float pointing=max(stripes(ashlar.x,.008,px.x),stripes(ashlar.y,.017,px.y));
     vec3 skirt=mix(coated,aged?vec3(.177,.172,.147):accent,.52);
     skirt*=.813+.124*hash21(floor(ashlar))+.139*wash-.231*pointing;
     coated=mix(coated,skirt,toe);
     coated=mix(coated,porcelain*.829,cap0);
    }
    float eave=1.-smoothstep(0.,.274,levels-z.y);
    float apronShade=1.-min(.66,returnShade+.212*eave+.093*capDrip);
    apron=mix(apron,coated*apronShade,reach);
   }
`
// A narrow shadow at the recess and the inner lip of an aluminium channel.
// Old and new windows differ in tone. Emission follows the same occlusion.
export const inset=`
    if(!small&&!revived&&vSource.y>.5&&viewDist<74.){
     vec2 insets=min(uv,1.-uv);
     float edge0=min(insets.x,insets.y);
     float width=max(.001,max(dx.x/(dims.x*2.),dx.y/(dims.y*2.)));
     float falloff=1.-smoothstep(34.,74.,viewDist);
     float shadow0=.312*(1.-smoothstep(.006,.094,edge0))+.181*smoothstep(.811,.962,uv.y);
     float channel=lineAA(edge0-.025,.009,width);
     float gleam=lineAA(uv.y-.041,.006,width)*step(.036,insets.x);
     float frost=1.-falloff*shadow0;
     wallLight*=frost;
     surface=mix(surface,surface*frost,opening);
     surface=mix(surface,vec3(.125,.14,.144),falloff*channel*opening*.887);
     surface+=porcelain*gleam*opening*falloff*.522;
    }
`

// Surface slots for the architecture instance batch only. Other batches
// use their existing slots. UV and dimensions come from the box transform.
export const parts=`
  if(t>59.5&&t<67.5){
   bool front=wallFace.z>.5;
   if(t<60.5){
    if(!front){
     float grill=max(frame,.87*stripes(q.y*31.,.219,fw.y*31.));
     float air=side.x*paneAA(q,vec2(.52,.587),vec2(.378,.31),fw);
     return mix(c*.94,c*(.29+.65*grill),air);
    }
    vec3 paint=mix(c*.711,compressor(c,q),reveal);
    float ridge=lineAA(q.x-.697,.008,fw.x)+lineAA(q.y-.924,.009,fw.y);
    float dust=grain2(q*vec2(15.631,1.374)+vKind*5.);
    float rust=(1.-smoothstep(.02,.211,q.y))*(.32+.68*dust);
    paint*=vec3(.967,.961,.941)+.049*dust+.177*ridge;
    paint=mix(paint,vec3(.292,.151,.082),rust*(.07+.27*vKind));
    vec3 stripe=mix(vec3(.084,.235,.327),vec3(.53,.157,.111),step(.72,vKind));
    float sticker=paneAA(q,vec2(.828,.74),vec2(.098,.037),fw);
    float brand=lineAA(q.y-.748,.006,fw.y)*lineAA(q.x-.849,.053,fw.x);
    return mix(paint,stripe+brand*.36,sticker);
   }
   if(t<61.5){
    // Fine-grained cement, horizontal tile lines and a darker drip edge.
    vec2 k=vSuite.xy*vec2(4.15,8.11);
    vec2 w=max(fwidth(k),vec2(.0001));
    float joint=max(stripes(k.x,.013,w.x),stripes(k.y,.023,w.y));
    float grain=grain2(vec2(dot(vPack.xz,vec2(.973,1.137)),p.y)*vec2(6.17,.69));
    float edge=fwidth(q.y);
    float nose=lineAA(q.y-.087,.018,edge);
    return c*(.904+.197*grain+.119*height-.218*joint-.204*dark-.157*nose);
   }
   if(t<62.5){
    float edgeDist=min(min(q.x,q.y),min(1.-q.x,1.-q.y));
    float nick=grain2(q*vec2(24.,3.23)+vKind);
    float gleam=smoothstep(.06,.22,wallFace.y)+.232*dark;
    float brushed=.576+.289*nick+.328*gleam;
    float bolt=lineAA(edgeDist-.039,.008,max(fw.x,fw.y));
    return c*(brushed+.148*bolt);
   }
   if(t<63.5){
    // White/blue ceramic plinth below the sill.
    vec2 k=vSuite.xy*vec2(2.41,5.73);
    vec2 w=max(fwidth(k),vec2(.0001));
    float joint=max(stripes(k.x,.011,w.x),stripes(k.y,.02,w.y));
    float v=hash21(floor(k)+vKind);
    float fade=1.-smoothstep(.39,.926,max(w.x,w.y));
    float tide=1.-smoothstep(.236,.829,q.y+.316*grain2(k*.719));
    float cap0=lineAA(q.y-.942,.027,fw.y);
    return c*(.87+(.19*v-.421*joint)*fade+.296*cap0-.245*tide);
   }
   if(t<64.5){
    // Reinforced soffit and a pair of aggregate shadow lines on the edge.
    if(wallFace.y<-.5){
     float stripe=stripes(q.x*3.,.009,fw.x*3.);
     float dust=grain2(p.xz*1.684);
     return c*(.551+.117*dust+.338*q.y-.191*stripe);
    }
    float drip=grain2(vec2(q.x*19.58,q.y*.402));
    float lip=lineAA(q.y-.391,.054,fw.y);
    return c*(.895+.128*drip-.267*lip+.122*lineAA(q.y-.482,.026,fw.y));
   }
   if(t<65.5){
    // Stove-enamel field and pressed metal panel. Used on old door leaves.
    vec2 f=abs(q-.5);
    vec2 cut=vec2(.427,.351);
    float inset=max(f.x-cut.x,f.y-cut.y);
    float rim=lineAA(inset,.013,max(fw.x,fw.y));
    float scroll=stripes(q.x*5.,.057,fw.x*5.);
    float shade=.896+.083*grain2(q*vec2(6.5,2.18))+.14*scroll*step(inset,0.);
    return c*(shade+.38*rim*sign(.494-q.y)-.23*frame);
   }
   if(t<66.5){
    float holes=max(stripes(q.y*7.,.061,fw.y*7.),stripes(q.x*11.,.044,fw.x*11.));
    float f=frame*.45+.099*holes;
    float screen=pow(max(.0,1.-q.y),2.);
    return c*(.837+.203*screen+f);
   }
   {
    // Fluted masonry or ceramic tile around the building entrance.
    vec2 wheel=vSuite.xy*vec2(5.,10.);
    vec2 w=max(fwidth(wheel),vec2(.0001));
    float lines=max(stripes(wheel.x,.022,w.x),stripes(wheel.y,.043,w.y));
    float hem=max(stripes(wheel.x-.037,.019,w.x),stripes(wheel.y-.075,.034,w.y));
    return c*(.927+.132*hash21(floor(wheel))-.316*lines+.178*hem-.127*frame);
   }
  }
`
