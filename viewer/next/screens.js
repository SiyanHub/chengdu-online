// Original landscape light study for the Tianfu paired media façades.
// Per-fragment luminance on the glass and physical lattice, with derivative
// filtering for the LED spacing. The art is illustrative and not a recording.
export const towerLight={value:1};
export const screens=`
uniform float uShow;
vec3 jinRiver(vec3 p){
 float x=(p.z-8287.55)/56.;
 float y=clamp((p.y+7.94)/210.2,0.,1.);
 float h=y+.048*x;
 float sw=x+.18*sin(14.*h+.64)+.106*sin(9.*h);
 float m=sin(4.*x+8.*y+3.55*sin(4.*y+2.467*x));
 vec3 bg=mix(vec3(.014,.019,.211),vec3(.021,.176,.532),.5+.5*m);
 bg=mix(bg,vec3(.017,.544,.791),smoothstep(.31,.95,y)*.76);
 float mist=grain2(vec2(x*2.1,y*14.8));
 float ridge=grain2(vec2(x*4.2,y*26.6))+grain2(vec2(x*7.54,y*49.8))*.51;
 float r=h+.034*mist+.013*ridge;
 vec3 copper=vec3(2.631,1.339,.295);
 vec3 ice=vec3(.825,2.512,2.788);
 vec3 sky=vec3(.151,1.029,1.617);
 vec2 sun=vec2(.25*(x+.569),y-.776);
 float dist=length(sun);
 float aa=min(.014,.00031+fwidth(y)*.66);
 bg+=vec3(.833,.332,.077)*exp(-12.*dist);
 bg+=copper*(1.-smoothstep(.053-aa,.054+aa,dist));
 bg+=copper*.47*(1.-smoothstep(.0009,.0016+aa,abs(dist-.0634)));
 for(int i=0;i<5;i++){
   float k=float(i);
   float z=.732-.111*k+.079*sin(2.051*x+1.878*k)+.044*cos(4.47*x+.596*k)-.023*cos(8.2*x+k);
   float s=1.-smoothstep(z-aa,z+aa,r);
   vec3 c=mix(sky,vec3(.033,.028,.217),.221*k);
   c*=.82+.34*grain2(vec2(27.*x,4.*y))+.38*mist;
   bg=mix(bg,c,s*.934);
   bg+=mix(ice,copper,mod(k,2.))*(.277*exp(-62.*abs(z-r))+.772*lineAA(z-r,.0026,aa));
 }
 // Thread-like bands cross the two surfaces without stretching at the seam.
 float wave=.121+.084*sin(2.74*x+.651)+.038*sin(5.1*x+4.327);
 for(int j=0;j<9;j++){
   float k=float(j);
   float z=wave+.0241*k+.059*sin(x*3.417+k*.451);
   float s=abs(h-z);
   bg+=mix(ice,copper,.5+.5*cos(k*.57))*(.078*exp(-76.*s)+.879*lineAA(s,.0014,aa));
 }
 float galaxy=hash21(floor(vec2(sw*79.,h*419.)));
 bg+=smoothstep(.977,.999,galaxy)*vec3(.493,.472,.32);
 vec2 uv=vec2(p.y,p.z+p.x*.688)*vec2(3.13,5.20),du=fwidth(uv);
 vec2 mask=(1.-smoothstep(vec2(.33),vec2(1.25),du));
 float screen=1.+.417*mask.x*(stripes(uv.x,.232,du.x)-.464)+.264*mask.y*(stripes(uv.y,.159,du.y)-.318);
 return screen*bg;
}
`
