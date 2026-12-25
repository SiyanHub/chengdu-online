/* Tianyuefu. Discrete copper crowns on five linked apartment pairs.
   Interpreted from two 2022 views. Offsets below in metres, not survey dimensions. */
import {foyer} from './foyer.mjs'
import {variant} from './roofs.mjs'
const red=0xd2ac7a,cap=0x8e6f59,sun=0xbb9476,walnut=0x5a473f,ochre=0xc99d74,
  limestone=0xeaceab,cream=0xf3dec0,tile=0x736256,metal=0x5c5349,shadow=0x413a35
import {crowns} from './ty_roof.mjs'
function dormer(at,x,top,scale,amount,depth,lod){
 const span=scale*1.12,back=depth*.5+.667
 const t=amount*.759,B=top+.061
 at(x,B+t*.477,-back,span,t,depth,0x885f4c,16)
 at(x,B+t*.494,-.631,span*.838,t*.743,.113,0x334045,19)
 at(x,B+.034,-.641,span+.193,.136,.299,sun)
 at(x,B+t+.138,-back,span+.316,.17,depth+.732,tile,23,0,-.16)
 at(x,B+t+.066,-.299,span+.395,.149,.111,cap,23)
 for(const s of [-1,1]){
  at(x+s*span*.444,B+t*.505,-.548,.161,t*.975,.192,ochre)
  if(lod>1)at(x+s*span*.48,B+t*.527,-back,.092,t*.937,depth+.219,walnut,24)
 }
}
function pitched(h,lod,at,e,club){
 const L=e.len,m=L*.5,Y=h.top
 const wide=club?.772:.593
 at(m,Y-.116,.036,L+wide*1.35,.266,wide*2,tile,23)
 at(m,Y-.352,.169,L+.632,.218,wide*1.04,walnut)
 if(lod>1){
  at(m,Y-.112,wide,L+wide*1.96,.103,.134,sun,23)
  at(m,Y-.531,.133,L+.334,.124,.399,ochre,16)
  for(const a of [.44,L-.44])if(L>=7)at(a,(h.base+Y)*.5,.315,.107,Y-h.base-.309,.119,cap,23)
 }
 if(!(lod>0)||L<10.39)return
 // Stay within the sloping face, away from hips and return corners.
 if(club){
  if(L>56&&e.ux>.9){
   at(m,Y+1.746,-10.71,8.673,2.872,7.195,0x735d50,16)
   at(m,Y+3.023,-10.671,9.614,.344,7.993,tile,23)
   at(m,Y+3.471,-10.682,7.76,.568,6.051,0x84746a,22)
   at(m,Y+2.749,-7.04,8.173,.585,.472,0x474c47,24)
  }
  return
 }
 if(Math.abs(e.ux)>.907&&L>=10.65){
  if(L>25)for(const f of [.193,.5,.807])dormer(at,L*f,Y,3.38,1.248,5.112,lod)
  else dormer(at,m,Y,3.377,1.182,4.89,lod)
 }else if(L>9.6&&Math.abs(e.uz)>.91){
  if(L>17.4)dormer(at,m,Y,3.238,1.174,5.033,lod)
 }
}
function tower(h,lod,at,e,j,eye,mark){
 const L=e.len,m=L*.5,H=h.top-h.foot,Y=h.top,b=h.foot,D=L/e.bays
 if(L<1.01)return
 // Stone base, divided attic, a shadow line and the top cornice.
 at(m,Y-.17,.173,L+.48,.423,.721,ochre,16)
 at(m,Y+.424,-.066,L+.098,.87,.268,cap,16)
 if(lod<1)return
 at(m,Y+.928,-.074,L+.291,.151,.448,red)
 at(m,Y-9.145,.172,L+.56,.321,.585,sun,16)
 at(m,b+6.187,.14,L+.341,.383,.476,ochre,16)
 if(lod>1){
  at(m,b+6.466,.235,L+.56,.158,.686,cream)
  at(m,Y-9.376,.226,L+.73,.138,.721,cream)
  at(m,Y-.568,.173,L+.311,.291,.571,walnut)
  at(m,b+.53,.065,L+.114,1.179,.183,0x63554c,16)
 }
 const n=e.bays
 // Unfenestrated return walls and recessed vertical service shafts.
 const end=h.id==='w479409318'||h.id==='w479409319'
 const wide=end?[0,4,10,16]:h.id==='w398480329'?[2,4,6,12]:h.id==='w398481470'?[5,7,11,15]:[4,6,12,14,16]
 const blind=end?[1,3,11,17,29]:h.id==='w398480329'?[1,7,13]:h.id==='w398481470'?[4,8,12]:[3,7,13]
 const full=blind.includes(j)
 const half=wide.includes(j)
 const shift=half?(j%2?-1:1)*.165*L:0
 if(full||half){
  const size=(full?1:.61)*L
  at(m+shift,b+45.129,.101,size+.038,77.617,.234,0xd2a779,16)
  at(m+shift,Y-4.695,.078,size+.034,8.824,.184,0xdfb88e,16)
  at(m+shift,b+2.977,.051,size,.005+5.958,.119,0x52463e,16)
  for(let s of [-1,1])at(m+shift+s*size*.47,b+45.17,.276,.288,77.243,.175,limestone)
  if(half)at(m-shift*1.95,b+45.278,.152,L*.104,77.045,.28,0x725442,24)
 }
 if(full)return
 // Pair the recessed window bays with full-height limestone pilasters.
 for(let k=0;k<=n;k++){
  const end=!k||k===n;
  if(!end&&(k%2||half&&Math.abs(k*D-shift-m)<L*.28))continue
  const x=k*D,W=end?.541:.747
  at(x,b+45.08,.112,W,77.478,.373,limestone,16)
  at(x,b+3.053,.104,W+.073,6.171,.24,0x47403d,16)
  at(x,Y-4.819,.124,W+.076,8.722,.434,ochre,16)
  if(lod<2)continue
  at(x,b+45.077,.313,W*.26,76.987,.081,0xc79969)
  at(x,Y-9.638,.2,W+.27,.456,.592,cream)
  at(x,b+6.821,.16,W+.231,.691,.494,limestone,16)
  if(lod>2){
   at(x,b+1.045,.176,W+.242,2.119,.358,0x846044,16)
   at(x,Y-4.836,.41,.109,7.811,.094,walnut,23)
  }
 }
 if(lod>=2&&L>4.12&&!half){
  const dx=eye?Math.hypot(eye.x-e.sx-e.ux*m,eye.z-e.sz-e.uz*m):0
  for(let k=0;k+1<n;k+=2){
   const a=(k+1)*D
   if((k/2+j)%3===0&&n>2)continue
   if(dx>399||lod<3&&k%4)continue
   for(let l=2;l<h.floors;l++){
    const y=b+l*3+.091
    if(eye&&Math.abs(eye.y-y)>75&&dx>27)continue
    at(a,y,.312,D*2-.651,.151,.725,0x8c765e,16)
    if(lod>3&&dx<67&&Math.abs((eye?.y??y)-y)<38){
     at(a,y+.484,.639,D*2-.708,.861,.059,0x574539,20)
     at(a,y+.971,.642,D*2-.661,.082,.121,metal,23)
    }
   }
  }
 }
 if(lod>=2&&h.porch?.j===j)foyer(h,e,j,lod,at,eye,mark)
}


function low(h,lod,at,e,j,eye,mark,club){
 const L=e.len,n=e.bays,m=.5*L,D=L/n,H=h.top-h.foot,Y=h.top,b=h.foot,F=H/h.floors
 const r=h.random||(h.random=variant(h.id))
 if(L<1.244||lod<1)return
 at(m,b+.324,.046,L,.92,.148,0x705244,16)
 at(m,b+F-.027,.135,L+.181,.284,.341,ochre,16)
 at(m,Y-F-.077,.173,L+.342,.256,.403,cap,16)
 if(club){
  const lobby=e.ux>.95&&L>45
  if(lobby){
   const head=b+5.47
   at(m,b+2.56,.128,13.75,5.218,.297,shadow,24)
   at(m,b+2.45,.311,8.21,4.923,.201,0x325361,36)
   at(m,head,.016,16.2,.65,5.961,limestone,16)
   at(m,head+.47,1.487,16.83,.312,3.933,tile,23)
   at(m,head-.382,2.811,15.609,.199,.289,0xfdd699,1)
   for(let s of [-1,1])for(const x of [4.749,6.85]){
    at(m+s*x,b+2.442,2.282,.693,5.929,.724,cream,16)
    at(m+s*x,b+.492,2.282,.963,1.643,.951,cap,16)
    at(m+s*x,b+4.941,2.282,.936,.591,.948,ochre,16)
   }
  }
 }
 const near=lod>=3&&(!eye||Math.hypot(eye.x-e.sx-e.ux*m,eye.z-e.sz-e.uz*m)<95)
 for(let k=0;k<=n;k++){
  const x=k*D
  if(k%2===0||k===n||club){
   const W=club?.539:k===0||k===n?.395:.466
   at(x,b+H*.5,.131,W,H-.27,.345,club?cream:limestone,16)
   if(lod>1){
    at(x,b+.972,.192,W+.135,2.151,.443,0x886143,16)
    at(x,Y-.86,.179,W+.172,.704,.387,ochre,16)
   }
  }
  if(k===n||lod<2||D<1.68)continue
  const slot=((k>>1)+j)%2
  if(k%2===0&&slot===0&&k+1<n&&!club){
   const w=2*D-.565,X=x+D,deep=Math.min(.942,.206+.49*D)
   for(let l=1;l<h.floors-1;l++){
    const y=b+l*F
    at(X,y,.5*deep,w+.132,.201,deep+.117,0x9a6948,16)
    at(X,y+.55,deep-.071,w-.107,.932,.077,0x593e30,20)
    at(X,y+1.07,deep-.063,w,.084,.103,walnut,23)
    if(!near)continue
    for(const s of [-1,1]){
     at(X+s*(w/2-.135),y+.548,deep*.471,.078,.91,deep-.036,metal,20)
     at(X+s*(w/2-.135),y+1.072,deep*.471,.096,.091,deep-.036,walnut,23)
    }
    if(r(j,l,k)>.58&&mark?.prop){
     const U=X-w*.267,T=deep*.619,scale=.48+r(k,31,l)*.285
     mark.prop(e.sx+U*e.ux-T*e.uz,y+.105,e.sz+U*e.uz+T*e.ux,e.ux,e.uz,'jade',scale)
    }
   }
  }else if(slot===1||club){
   for(let l=0;l<h.floors;l++){
    const y=b+l*F
    if(!l&&h.porch?.j===j&&Math.abs(h.porch.x-x-D*.5)<D)continue
    at(x+D*.5,y+F*.174,.131,D*.793,.117,.295,walnut,23)
    if(near)at(x+D*.5,y+F*.837,.075,D*.871,.109,.235,ochre,16)
   }
  }
 }
 if(!club&&h.porch?.j===j)foyer(h,e,j,lod,at,eye,mark)
}
export function tianyue(h,lod,put,eye,pass,mark){
 if(lod<0)return
 const tall=h.form===9,club=h.form===11
 if(tall&&pass!==2)crowns(h,lod,put)
 for(let j=0;j<h.edge.length;j++){
  const e=h.edge[j],{sx,sz,len:L,ux,uz}=e
  if(L<.146)continue
  const at=(o,y,t,w,l,d,c,m=0,slope=0,fall=0,suite=null)=>put(sx+ux*o-uz*t,y,sz+uz*o+ux*t,ux,uz,w,l,d,c,m,slope,fall,suite)
  if(!tall&&pass!==2)pitched(h,lod,at,e,club)
  if(pass===1)continue
  const show=!eye||((eye.x-sx)*(-uz)+(eye.z-sz)*ux>-.83)
  if(tall)tower(h,show?lod:0,at,e,j,eye,mark)
  else if(show)low(h,lod,at,e,j,eye,mark,club)
 }
}
export const tianyueGLSL=`
  }else if(vSource.z>8.5&&vSource.z<11.5){
   bool high=vSource.z<9.5,club=vSource.z>10.5;
   float story=cell.y;
   float floorMod=mod(cell.x,2.);
   float corridor=high&&mod(cell.x+floor(facade*.5),4.)<1.0?1.:0.;
   float shaft=high&&mod(cell.x+1.,6.)<1.0?1.:0.;
   float joint=max(stripes(z.y*6.,.022,dx.y*6.),stripes((z.x+.125)*4.,.013,dx.x*4.));
   vec3 stone=base*(.965-.145*joint+.073*wet);
   vec3 brick=mix(vec3(.192,.091,.047),base,.146);
   vec3 bronze=vec3(.084,.048,.034);
   float up=step(levels-(high?3.:1.),z.y);
   float down=1.-step(high?2.:1.,z.y);
   float pair=stripes(z.x*.5,club?.04:.069,dx.x*.5);
   float post=max(corners,high?max(pair,lineAA(grid.x-.95,.031,dx.x)):pair);
   vec3 trim=mix(stone,brick,down*.725+up*.53);
   float rim=max(lineAA(z.y-levels+(high?3.:1.),.087,dx.y),lineAA(z.y-(high?2.:1.),.085,dx.y));
   vec3 inside=high?mix(bronze,stone,.061+.098*bayid+corridor*.446):mix(brick,stone,.312);
   if(high)inside=mix(inside,vec3(.04,.036,.035),down);
   if(club)inside=mix(bronze,stone,.641);
   vec2 dim=vec2(club?.377:high?.385-.149*corridor:.337,club?.369:high?.371-.077*corridor:.314);
   vec2 uv=(grid-vec2(.5,.522))/(2.*dim)+.5;
   float blank=(facade<1.5&&high)?1.:0.;
   float pane=paneAA(grid,vec2(.5,.522),dim,dx)*(1.-blank);
   float casing=paneAA(grid,vec2(.5,.522),dim+vec2(.033,.026),dx)*(1.-blank);
   float baseLip=lineAA(grid.y-.118,.025,dx.y);
   float horizontal=max(rim,min(baseLip,up));
   inside*=1.-shaft*.21;
   vec3 plaster=mix(inside,trim,max(max(post,horizontal),blank));
   plaster=mix(plaster,trim*.81,floorBand*.62);
   plaster=mix(plaster,bronze,casing);
   float trans=max(stripes(uv.x*3.,.031,dx.x*3.81),lineAA(uv.y-.786,.021,dx.y));
   float fabric=fract(rnd*7.233);
   vec3 fill=vec3(.04,.067,.086)*(.7+warm*.611);
   vec3 light=lamp*lit*(.257+.387*warm)*(night+.083*uGold);
   if(viewDist<282.&&pane>.004){
    vec3 reflected=reflectDistrict(vPoint,vLoc,reflect(eye,n),.104+.055*ramp,fine);
    fill=windowSkin(fill,vPoint,n,uv,19.,-eye,reflected,fabric,light)*.681;
   }else{
    fill=mix(fill,vec3(.25,.224,.19),step(.722,fabric)*.62);
    light+=vec3(.015,.027,.045)*(.854+.55*ramp)*(1.-night);
   }
   fill=mix(fill,vec3(.098,.077,.055),trans*.717);
   float guard=high?lineAA(grid.y-.266,.092,dx.y):.0;
   float grate=guard*max(stripes(z.x*17.,.123,dx.x*17.),lineAA(grid.y-.348,.013,dx.y));
   fill=mix(fill,bronze,.63*grate);
   if(high){
    fill=mix(fill,vec3(.067,.052,.041),shaft*.381);
    light*=vec3(.666,.651,.534);
    float hline=lineAA(grid.y-.322,.017,dx.y);
    fill=mix(fill,vec3(.142,.121,.097),hline*.751);
    if(story<2.)fill*=.57;
   }
   surface=mix(plaster,fill,pane);
   surface=mix(stone*(high?.598:.639),surface,detailLevel);
   wallLight=light*pane*(1.-trans*.78)*(1.-grate*.644)*detailLevel;
   if(club)wallLight+=lamp*night*pane*.169;
   wallLight+=night*(.078+.147*up)*rim*vec3(.993,.557,.244);
`
