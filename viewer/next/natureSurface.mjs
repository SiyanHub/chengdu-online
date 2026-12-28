// Special surfaces for one local model. No georeferenced texture coordinates.
// vFilm is in metres divided by (128,64). For the stone panels only, vLight
// stores distance along a broken elevation, fraction up it and pattern family.
export const natureSurface=`
 if(kind>121.5&&kind<122.5){
  // Interior sight lines through the public gallery. Keep the glass a
  // physical barrier for WalkGrid. Exterior reflections use the sky only.
  if(!gl_FrontFacing)discard;
  float sky=clamp(bounce.y*1.55+.26,0.,1.);
  surf=vec3(.489+.076*sky);
  placeLum+=dome(normalize(bounce))*vec3(.096,.121,.098)*(.32+.652*sky);
  glint=.43;
 }else if(kind>117.5&&kind<121.5){
  vec2 sheet=vFilm*vec2(128.,64.);
  vec2 footprint=max(fwidth(sheet),vec2(.00012));
  float pixel=max(footprint.x,footprint.y);
  if(kind<118.5){
   // Pale granite. The joint shifts half a panel on alternating courses.
   vec2 tile=sheet/vec2(1.54,.557);
   vec2 g=vec2(tile.x+.5*mod(floor(tile.y),2.),tile.y);
   float seam=max(stripes(g.x,.0036,footprint.x/1.54),stripes(g.y,.0094,footprint.y/.557));
   float f=1.-smoothstep(.393,1.51,pixel);
   float tone=(hash21(floor(g))-.5)*.082*f;
   float grit=(grain2(sheet*68.)-.5)*.17*(1.-smoothstep(.005,.042,pixel));
   surf=vec3(.962+tone+grit+tex*.234-.42*seam*f);
   glint=.053;
   // A field of intersecting, tapering snow bands. Its knots follow the
   // corner vertices in the model, including the sloping returns.
   float a=vLight.r,y=vLight.g,mode=vLight.b;
   float u=mix(a,1.-a,step(.49,mode));
   float k=clamp(1.-abs(a-.637)*1.73,0.,1.);
   float high=(.158-.374*u)-(1.-y);
   float mid=.089*k+.012-abs(y-(.562-.106*u));
   float low=.086*(1.-u)+.008-abs(y-(.215+.131*u));
   float seamB=.037*max(0.,(u-.463)*2.)+.005-abs(y-(.671*u+.17));
   if(mode>.734){
    high=.19-.477*abs(.259-a)-(1.-y);
    mid=.111*max(.01,1.-abs(a-.317)*2.5)-abs(y-(.593-.134*a));
    low=.092*u+.011-abs(y-(.111+.291*a));
    seamB=.014-abs(y-(.642-.498*a));
   }
   float band=max(max(high,mid),max(low,seamB));
   float edge=max(.005,fwidth(band)*.78);
   float cut=smoothstep(-edge,edge,band);
   // Vary the stamp on the stone, rather than painting projected texture
   // in world axes. Preserve open area as holes become subpixel.
   vec2 grid=g*vec2(10.,4.);
   vec2 cell=floor(grid),uv=fract(grid)-.5;
   float variant=mod(3.*floor(g.x)+7.*floor(g.y),22.);
   vec2 seed=mod(cell,vec2(10.,4.))+vec2(variant*18.3,variant);
   float pick=hash21(seed+.52),r=.105+.267*pick;
   vec2 center=.187*(vec2(hash21(seed+1.71),hash21(seed-2.93))-.5);
   uv-=center;
   float angle=6.283185*hash21(seed+9.48);
   uv=mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*uv;
   uv.y*=.832+.466*hash21(seed+.195);
   float tri=max(uv.y,abs(uv.x)*.8660254-.5*uv.y);
   float sd=mix(length(uv),tri*1.305,.186+.674*hash21(seed+3.48))-r;
   float aa=max(.019,.768*pixel/.149);
   float opening=1.-smoothstep(-aa,aa,sd);
   float fine=1.-smoothstep(.045,.235,pixel);
   float dark=1.-smoothstep(-aa,aa,sd-.052);
   float on=smoothstep(-edge,edge,band+(pick-.578)*.013);
   float gap=mix(cut*.183,on*opening,fine);
   float rim=on*fine*(dark-opening);
   surf*=1.-.974*gap-.437*rim;
   placeLum=vec3(1.,.675,.358)*gap*(1.82*uNight+.202*uGold);
  }else if(kind<119.5){
   // Light caps, folded to the ridge. Seams and narrow hem on each sheet.
   vec2 panel=sheet/vec2(.526,4.21);
   float fin=stripes(panel.x,.014,footprint.x/.526);
   float endLap=stripes(panel.y,.002,footprint.y/4.21);
   float fade=1.-smoothstep(.41,1.82,pixel);
   surf=vec3(.946+.152*tex+fade*(.066*hash21(floor(panel))-.219*max(fin,endLap)));
   glint=.104;placeLum=vec3(0.);
  }else if(kind<120.5){
   // Water spilling over the north lip. This is a ruled sheet on the
   // building, with moving film and contact foam only where it meets water.
   float front=grain2(vec2(sheet.x*3.12,sheet.y*.41+uTime*2.31));
   float narrow=grain2(vec2(sheet.x*16.37,sheet.y*.96+uTime*6.42));
   float foam=1.-smoothstep(-.05,.39+.21*front,sheet.y);
   float streak=.31*front+.37*narrow+.19*foam;
   c=mix(c,vec3(.69,.808,.857),.12+streak);
   placeLum=vec3(.048,.085,.114)*(.35+streak)+streak*vec3(.22,.224,.23)*uNight;
   glint=.276;refl=.144;
  }else{
   // Honed entrance pavers, with individually placed dark inlaid bands.
   vec2 q=sheet/vec2(1.174,.694);
   float joint=max(stripes(q.x,.0043,footprint.x/1.174),stripes(q.y,.007,footprint.y/.694));
   float grain=texture2D(uSlab,sheet*.163).r;
   float fade=1.-smoothstep(.38,1.09,pixel);
   surf=vec3(.846+.171*grain+.225*tex+fade*(.131*hash21(floor(q))-.389*joint));
   glint=.082;refl=.024;placeLum=vec3(0.);
  }
 }
`
