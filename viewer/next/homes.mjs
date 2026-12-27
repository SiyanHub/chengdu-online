/* Domestic design grammar: both material and geometry use the same bay module.
Each bay is one interval in the shell's mesh UV. No unit, resident or activity
is inferred from a photo. Facade finishes are estimated from architectural family. */
import {newBay,late} from './towerbay.mjs'
import {loggia} from './balconies.mjs'
import {mountAlong} from './fittings.mjs'
import {coat,earlier,finishes} from './aptstyle.mjs'
import {ventedStair,rainhood,cage,rack,wiring,personal} from './alley.mjs'
import {foyer} from './foyer.mjs'
import {overlaps} from './storefront.mjs'
import {threshold} from './level.mjs'
import {variant,TAG} from './roofs.mjs';
import {relief,inset} from './dwellingSkin.mjs'
import {houseDetail,roofEdge,casing,balcony as balconyEdge,machine,mailboxPier,regular} from './dwelling.mjs'
export function opening(h,side,k){
 const {mode,seed,epoch,main}=h;
 const tower=mode===3,small=mode===1,wide=side.bays>=6;
 const design=coat(h);
 const ratio=Math.min(255,Math.round(255*side.bays/main.bays));
 const band=seed%5,period=side.bays>=8?4+(seed%2):side.bays>=6?4:3;
 const offset=seed%period,slot=(k+offset)%period;
 const span=wide&&(design===19||tower&&(band!==2||design>=20))?2:1;
 const primary=(ratio>=156||Math.abs(side.ux)>.62||side.bays>=9);
 const fringe=!small&&(ratio<91&&side.bays<=7||side.bays<=2);
 const blank=fringe&&(k!==Math.floor(side.bays/2)||seed%4===3);
 const stairs=!small&&!fringe&&side.bays>=5&&slot===period-1&&(!primary||side.ux<.13);
 const first=k-slot,balcony=!small&&primary&&slot<span&&first>=0&&first+span<=side.bays&&side.bays>=4;
 const bayWindow=!earlier(design)&&!small&&!balcony&&!stairs&&!blank&&side.bays>=3&&((k+seed)%3===1||band===4&&tower);
 const shape=small?.273:stairs?(earlier(design)?.3065:.188):balcony?.433:bayWindow?.35:tower?.311:.312;
 return {period,slot,span,offset,balcony,bayWindow,stairs,blank,primary,shape,band};
}
const white=0xe2dacb,pearl=0xd1cdc1,steel=0x6d777a,iron=0x505a5c,zinc=0x979d9b,cream=0xdbd1be;
const aprons=[0xae907b,0xb4997f,0xb2a79a,0x928e82,0xddcbb5];
const accent=[0x987052,0x979791,0xac937d,0x7b7f79,0xb29779];
const colors=[0x494943,0x697271,0x9d9790,0xb2a996,0x9d8975,0x675448];
const airs=[0xd8d7cf,0xb7b7b0,0xd0cbbc,0xd4d0bc,0xb8bebd];
const make=(r,q)=>r[Math.min(r.length-1,Math.floor(q*r.length))];
export function domestic(h,e,j,lod,at,eye,mark){
 const {mode,seed,epoch,main,base,foot,top,height,floors}=h;
 const W=e.len,L=e.bays,D=W/L,H=top-foot;
 const fd=Math.max(2.4,(top-base)/Math.max(1,floors));
 const mid=W*.5,tower=mode===3,small=mode===1,walkup=mode===2;
 const design=coat(h),old=earlier(design),swatch=finishes[design];
 const newer=!old&&(epoch>2||tower&&epoch!==1);
 const prop=lod>=3?mountAlong(e,mark):null;
 const r=h.random||(h.random=variant(h.id));
 const band=seed%5,skin=swatch?.[1]??aprons[band],trim=swatch?.[1]??(tower&&band===3?0xc7c8c1:band===1?pearl:white);
 const finish=swatch?.[0]??accent[band],plinth=swatch?.[3]??colors[(band+2)%6];
 const screen=design===17||design===26;
 const primary=h.porch?.j===j;
 const apartment=regular(h)
 // On a documented entry wall, the storefront has already provided a door.
 // Also reserve the full canopy width when a shop adjoins the entrance.
 const occupied=apartment&&primary&&(overlaps(e,h.porch.x,h.porch.w+.812)||
   h.fronts?.some(a=>a[3]==='entry'))
 const low=Math.max(0,Math.ceil((foot-base)/fd-.003));
 const high=Math.max(low,Math.min(floors,Math.floor((top-base)/fd+.043)));
 if(lod<1||H<2.15||fd>6.15||W<1.79||D<1.33)return;
 const detailWall=houseDetail(h,e,lod,eye)
 const frieze=!small&&height>7.12;
 if(lod>=2){
  at(mid,foot+.286,.035,W,.73,.082,plinth,detailWall?63:16);
  at(mid,top-.199,.131,W+.196,.168,.337,trim);
  if(detailWall)roofEdge(detailWall,h,e,at,trim,old)
  if(frieze){
   at(mid,foot+fd-.129,.046,W,.167,.159,skin);
   if(newer&&tower)for(const y of [top-3*fd,foot+3*fd])if(y>=foot+4&&y<=top-4)at(mid,y,.073,W,.15,.248,trim)
  }
 }
 // Side bay positions are integral in the same grid as the shader.
 for(let k=0;k<L;k++){
  const slot=opening(h,e,k),q=(k+.5)*D;
  const {period,span,stairs,balcony,bayWindow,shape,blank}=slot;
  if(blank)continue;
  const style=seed%4;
  const distance=eye?Math.hypot(eye.x-e.sx-q*e.ux,eye.z-e.sz-q*e.uz,Math.max(0,eye.y-top,foot-eye.y)):0;
  const near=lod>=3&&distance<256,close=lod>=4&&distance<146;
  if(stairs&&W>6.7&&!late(design)){
   for(let l of [-1,1])at(q+l*D*(old?.388:.351),foot+H*.5,old?.125:.087,old?.138*D:.223,H,old?.363:.28,old?finish:band===3?trim:finish,old?49:16);
   if(lod>1)at(q,top-.073,.169,D*.923,.24,.42,trim);
  }
  if(!balcony&&!late(design)&&frieze&&!overlaps(e,q-D*.452,.163)&&
    (!apartment||!primary||Math.abs(h.porch.x-q+D*.452)>h.porch.w*.5+.224)&&
    (slot.slot===period-1&&D>2.07||k===0&&L>4&&r(29,j)>.47)&&lod>1){
   const sx=q-D*.452;
   at(sx,foot+H*.48,.176,.095,.96*H,.098,steel,23);
   if(close){
    for(let f=low+1;f<high;f++)at(sx,base+(f+.135)*fd,.106,.139,.052,.272,iron,23);
    at(sx,foot+.441,.241,.116,.139,.362,iron,23)
   }
  }
  if(balcony){
   // The open stack starts one storey up. At pavement level the wall
   // still displays individual bays. Finish these, without crossing a
   // portal or the front of a vendor unit.
   if(detailWall&&!late(design)&&low===0&&!overlaps(e,q,D)&&
     (!primary||Math.abs(q-h.porch.x)>h.porch.w*.5+D*shape+.242)){
    const lo=base+.325*fd,hi=base+.856*fd,delta=Math.hypot(distance,(lo+hi)*.5-eye.y)
    casing(detailWall,at,r,k,0,j,q,D*shape*2,lo,hi,delta,3,old,.167,prop,false,old)
   }
   if(slot.slot!==0)continue;
   const m=q+.5*D*(span-1),w=D*span-.173;
   if(design>=19&&design<=23){
    loggia({h,e,j,lod,at,eye,prop,code:design,k,m,w,low:Math.max(1,low),high,fd,close,near,distance,r,detailWall})
    continue
   }
   const ext=Math.min(tower?1.348:1.063,D*.442);
   const gap=.117,oc=.14;
   const right=!old&&(style===3||tower||epoch===1);
   const grade=base+Math.max(1,low)*fd;
   if(high<=Math.max(1,low))continue;
   const tall=top-grade;
   if(tall>0&&!old){
    at(m-w*.5,grade+tall*.5,ext*.442,.196,tall,ext*.989,style===2?finish:trim,16);
    if(right)at(m+w*.5,grade+tall*.5,ext*.434,.189,tall,ext*.985,trim,16)
   }
   if(lod<2)continue;
   at(m,top-.106,ext*.527,w+.381,.234,ext*1.147,trim);
   for(let f=Math.max(1,low);f<high;f++){
    const y=base+f*fd,rd=r(211+k,f,j);
    const colors=style===0?0x91a0a1:style===1?skin:style===2?0x5d767c:0x62777d;
    const enclosed=rd<(old?(design===24?.51:.628):walkup?.414:band===2?.311:.107);
    const run=near&&Math.abs((eye?.y??y)-y)<183;
    at(m,y+.079,ext*.489,w+.251,.218,ext+.174,trim,detailWall&&Math.abs(y-eye.y)<40?64:0);
    if(detailWall){
     const delta=Math.hypot(distance,y+.86-eye.y)
     const clear=f>1||!overlaps(e,m,w+.51)&&(!primary||Math.abs(m-h.porch.x)>(w+h.porch.w)*.5+.233)
     if(clear)balconyEdge(detailWall,at,r,k,f,j,m,y,w,fd,ext,old,enclosed,delta,prop,clear)
    }
    if(enclosed){
     at(m,y+.561,ext-.011,w-.071,.816,.149,old?trim:finish,old?49:16);
     if(old)for(const s of [-1,1])at(m+s*(w*.5-.073),y+.564,ext*.469,.13,.817,ext+.063,trim,49);
     at(m,y+fd*.5+.429,ext-.05,w-.072,fd-.978,.124,make([0x3c5555,0x465859,0x546963,0x5e6a6c,0x566876],r(283+k,j,f)),52);
     if(run){
      for(let s of [-1,1])at(m+s*(w*.5-.072),y+fd*.5,ext*.494,.099,fd-.193,ext-.019,0x576e76,19);
      at(m,y+.983,ext+.018,w+.1,.098,.156,trim)
      if(old&&close&&r(459,k,f)>.442){
       const project=.521+r(k,f,4)*.334
       rainhood((x,h,d,...tail)=>at(x,h,ext-.026+d,...tail),m,y+fd-.271,project,w+.199,r(526,f,k),distance<35)
      }
     }
    }else{
     const glass=style!==1&&newer;
     at(m,y+.631,ext,w-.105,.842,.106,glass?colors:walkup&&style===3?iron:colors,glass?41:style>=2?20:16);
     if(lod>2){
      at(m,y+1.096,ext,w+.093,.076,.167,glass?iron:trim);
      at(m,y+.286,ext-.016,w+.052,.15,.192,style===2?trim:skin);
      if(!right)at(m+w*.5,y+.633,.497*ext,.117,.854,ext+.1,colors);
      if(old)at(m-w*.5,y+.628,.497*ext,.117,.855,ext+.095,colors,16);
     }
     if(run){
      const count=Math.ceil(w/1.162);
      for(let u=1;u<count;u++)at(m+w*(u/count-.5),y+.693,ext+.047,.043,.834,.065,iron);
      if(close)personal(at,prop,r,k,f,j,m,y,fd,w,ext,old,rd>.532&&rd<.688);
      if(rd>.532&&rd<.688&&close){
       // A shade sail ends against the slab, supported by both outer returns.
       let m0=make([0x8d7964,0x936153,0x626e6e,0x879b91],r(71+k,f,j));
       at(m,y+fd-.414,ext-.263,w-.153,.052,.684,m0,25,0,-.281);
       at(m,y+fd-.622,ext+.081,w-.151,.157,.058,m0,25)
      }
     }
    }
   }
   continue
  }
  if(late(design)){
   const walk=primary&&Math.abs(q-h.porch.x)<h.porch.w*.5+D*.478+.063
   newBay({h,e,j,lod,at,eye,k,q,D,low,high,fd,near,close,distance,walk,overlap:overlaps(e,q,D),slot,code:design,detailWall})
   continue
  }
  if(lod<=1)continue;
  const left=q-D*shape,right=q+D*shape;
  // Match the analytic opening. Condensers sit below the sill on a bracket,
  // clear of balcony stacks and tall stair lights.
  const sill=stairs?(old?.0965:.197):small?.318:.325;
  const head=stairs?(old?.8795:.779):small?.813:.856;
  const allowAC=!stairs&&!small&&height>=5.041&&D>1.914&&seed%6!==4&&(k+seed)%3!==0;
  const walk=primary&&Math.abs(q-h.porch.x)<h.porch.w*.5+D*shape+.358;
  const detail=near||lod===2&&distance<351&&bayWindow;
  if(!detail&&!allowAC)continue;
  for(let f=low;f<high;f++){
   if(!f&&(walk||overlaps(e,q,D)))continue;
   const y=base+fd*f,lo=y+sill*fd,hi=y+head*fd;
   const r0=r(8399+k,f,j);
   const sh=close&&Math.abs((eye?.y??y)-y)<116;
   let ext=bayWindow?(newer?.366:.282):stairs?.117:.151;
   const caged=old&&!stairs&&r0<(f<2?.875:design===24?.58:.334)
   const mounted=allowAC&&near&&f>=1&&r0<(newer?.61:.724)&&
    (!apartment||f>1||!walk&&!overlaps(e,q,D))
   if(screen&&stairs&&f>0&&detail){
    ventedStair(at,q,y,D,fd,swatch[4],sh&&distance<38,finish);
    continue;
   }
   if(detail){
    at(q,lo-.076,.43*ext,D*shape*2+.193,.143,ext+.123,trim,detailWall&&Math.abs(lo-eye.y)<40?61:0);
    if(detailWall&&!stairs){
     const delta=Math.hypot(distance,(lo+hi)*.5-eye.y)
     casing(detailWall,at,r,k,f,j,q,right-left,lo,hi,delta,bayWindow||band===3?3:2,old,ext,prop,caged,!mounted&&old)
    }
    if(bayWindow&&near){
     at(q,hi+.084,.44*ext,D*shape*2+.219,.144,ext+.129,skin);
     // Exposed chamfer jambs instead of replacing the lit, shaded aperture.
     for(const s of [-1,1])at(q+s*(D*shape+.031),(lo+hi)*.5,.311*ext,.078,hi-lo,.721*ext,trim)
    }
    if(sh&&!stairs){
     if(!bayWindow)at(q,hi+.061,.073,right-left+.18,.108,.211,trim);
     if(old){
      const ironwork=distance<39;
      if(caged)cage(at,q,lo-.065,hi+.023,.294+.146*r(k,j),right-left+.133,r(1367,k,f),ironwork,swatch[2]);
      if(f&&r(692,k,j*200+f)<(design===25?.863:.579))rainhood(at,q,hi+.075,.634+.437*r(174,k,j),right-left+.388,r(92,k,j+f*412),ironwork);
     }else if(f<=1&&!small&&r0>.458){
      at(q,lo+.534,.172,right-left+.068,1.07,.052,zinc,20);
      at(q,lo+1.078,.156,right-left+.128,.045,.101,steel,23)
     }else if(walkup&&r0>.887&&k%3===1){
      const m0=make([0x426566,0x8a6a53,0x997263,0x859492],r(2,j+f,k));
      at(q,hi+.113,.458,right-left+.299,.057,.959,m0,25,0,-.325);
      at(q,hi-.138,.925,right-left+.291,.174,.052,m0,25)
     }
    }
   }
   if(mounted){
    const t=lo-y;
    const w=Math.min(.864,t*.957);
    let xx=q+(seed%2?1:-1)*Math.min(.236*D,D*shape-w*.527);
    const hgt=Math.min(.581,w*.681,fd*.325-.332);
    const air=make(airs,r(16,k+25*f,j));
    const step=lo-.179-hgt;
    at(xx,step+hgt*.5,.276,w,hgt,.412,air,detailWall&&Math.abs(step-eye.y)<40?60:11);
    const mountDetail=detailWall&&machine(detailWall,at,xx,step,w,hgt,seed%2?1:-1,air,Math.hypot(distance,eye.y-step),prop)
    if(sh&&old&&distance<41)rack(at,xx,step,w,hgt,seed%2?1:-1,right,swatch[2],mountDetail);
    else at(xx,step-.063,.254,w+.156,.125,.612,steel,23);
    if(sh&&newer&&seed%5===1)at(xx,step+hgt*.5,.531,w+.082,hgt+.016,.069,zinc,24)
   }
  }
 }
 if(old&&lod>3&&(!eye||Math.abs(eye.y-base)<43))wiring(h,e,j,at,eye,prop,r,design);
 if(primary&&!occupied&&lod>=2)foyer(h,e,j,lod,at,eye,mark,detailWall,walkup&&lod>3?mailboxPier(h,e,opening):undefined)
}

export const housingGLSL=`
  }else if(type<3.5){
   bool tower=type>2.5,small=type<1.5,walkup=!small&&!tower;
   float f=floor(z.y+.0001),q=cell.x;
   float raw=floor(vFamily.w+.5),band=mod(raw,5.);
   float family=floor(vSource.z+.5);
   bool aged=family==17.||(family>=24.&&family<=26.);
   bool stairBlock=family==17.||family==26.;
   bool revived=family==19.;
   bool recent=family>=20.&&family<=23.;
   bool ochre=family==20.,ash=family==21.,snow=family==22.,trimmed=family==23.;
   float period=facade>7.5?4.+mod(raw,2.):facade>5.5?4.:3.;
   float slot=mod(q+mod(raw,period),period);
   float span=facade>5.5&&(revived||tower&&(band!=2.||family>=20.))?2.:1.;
   bool primary=vUnit.w>=155.5||abs(n.z)>.62||facade>=8.5;
   bool fringe=!small&&((vUnit.w<90.5&&facade<7.5)||facade<2.5);
   bool blank=fringe&&(abs(q-floor(facade*.5))>.4||mod(raw,4.)>2.5);
   bool stair=!small&&!fringe&&facade>4.5&&abs(slot-period+1.)<.25&&(!primary||n.z<.13);
   bool balcony=!small&&primary&&slot<span&&q-slot>=-.05&&q-slot+span<facade+.1&&facade>=3.5;
   bool bay=!aged&&!small&&!balcony&&!stair&&!blank&&facade>2.5&&(mod(q+raw,3.)==1.||(band==4.&&tower));
   float halfw=small?.273:stair?(aged?.3065:.188):balcony?.433:bay?.35:tower?.311:.312;
   float bottom=stair?(aged?.0965:.197):small?.318:.325;
   float head=stair?(aged?.8795:.779):small?.813:.856;
   float shift=0.;
   bool intake=recent&&!stair&&!balcony&&!blank&&slot==span;
   if(recent&&!balcony){
    bottom=stair?.152:trimmed?.074:snow?.103:bay?.183:ochre?.209:.267;
    head=stair?.856:trimmed?.932:snow?.895:ochre?.831:.872;
    halfw=stair?(trimmed?.285:ochre?.211:.246):intake?(trimmed?.307:.285):trimmed?.421:snow?.394:bay?.368:.334;
    shift=intake?-.093:0.;
   }
   if(balcony&&(f>.5||recent)){bottom=.084;head=.887;}
   vec2 dims=vec2(halfw,.5*(head-bottom));
   vec2 center=vec2(.5+shift,.5*(head+bottom));
   vec2 local=grid-center;
   float opening=paneAA(grid,center,dims,dx);
   float border=paneAA(grid,center,dims+vec2(.021,.022),dx);
   float empty=paneAA(grid,center-vec2(.018,.025),dims+vec2(.023,.035),dx);
   float ledge=lineAA(grid.y-bottom+.034,.026,dx.y)*lineAA(grid.x-center.x,dims.x+.046,dx.x);
   float hr=lineAA(grid.x-.5,dims.x+.037,dx.x);
   float side=fract(raw*.04677);
   float risk=fract(dot(floor(n.xz*30.+.5),vec2(.4111111,.1875042)));
   float ident=floor(vUnit.z+.5)*.03537+risk;
   float unitDraw=hash21(vec2(ident+floor((cell.x+mod(raw,period))/period),cell.y));
   float mark=hash21(vec2(ident+cell.x,cell.y+raw*.13));
   float warm=hash21(vec2(mark+seed,cell.y+ident));
   vec3 porcelain=mix(vec3(.62,.602,.539),vec3(.72,.667,.596),side);
   vec3 accent=mix(vec3(.191,.171,.131),vec3(.45,.318,.245),fract(raw*.14457));
   if(era==1.)accent=mix(vec3(.246,.118,.071),vec3(.529,.412,.315),side);
   if(band==3.)accent=mix(vec3(.114,.138,.141),vec3(.32,.336,.342),side);
   float age=era==1.?.245:era==2.?.156:.086;
   vec2 meter=vec2(dot(vLoc.xz,vec2(n.z,-n.x)),vLoc.y);
   vec2 gridTile=meter*vec2(4.722,8.71);
   vec2 fwd=max(fwidth(gridTile),vec2(.0001));
   float grout=max(stripes(gridTile.x,.016,fwd.x),stripes(gridTile.y,.026,fwd.y));
   if(band==2.)grout*=.195;
   float wash=grain2(meter*vec2(2.65,.342));
   float dirt=grain2(meter*vec2(1.54,.741));
   float drip=grain2(meter*vec2(7.32,.162))*(1.-smoothstep(.182,.216,abs(grid.y-.109)))*hr;
   float fade=smoothstep(0.,1.,fine);
   float gap=stair?.64:balcony?.377:bay?.115:0.;
   float solidStrip=stair?0.:stripes((z.x+mod(raw,period))/period,.036,dx.x/period);
   float course=band==2.?stripes(z.y*.5,.054,dx.y*.5):stripes(z.y,.019,dx.y);
   float shaft=band==4.?0.:solidStrip*(tower?.438:.177);
   float gable=max(lineAA(edge,.114,dx.x),lineAA(levels-z.y,.146,dx.y));
   vec3 apron=base;
   if(band==1.)apron=mix(apron,porcelain,.15);
   apron=mix(apron,accent,clamp(foot*.612+gap+shaft+.173*course,.0,.931));
   apron=mix(apron,porcelain,.523*gable);
   apron*=.968+.044*bayid+.039*grain2(meter*.274)-.123*grout*fade;
   apron*=1.-.194*floorBand-age*(.317*wash+.222*dirt+.492*drip)*fade;
   if(aged){
    float bandTop=lineAA(grid.y-.965,.041,dx.y);
    vec3 stucco=family==17.?vec3(.654,.569,.476):family==25.?vec3(.728,.678,.513):family==24.?vec3(.405,.156,.083):vec3(.609,.559,.486);
    vec3 edgeTint=family==17.?vec3(.295,.054,.049):family==25.?vec3(.205,.317,.426):family==24.?vec3(.272,.096,.052):vec3(.221,.175,.149);
    stucco=mix(stucco,base,.223);
    float grime=grain2(meter*vec2(2.313,.389));
    float streaks=grain2(meter*vec2(9.7,.42))*grain2(meter*vec2(3.22,.136));
    float leaks=(1.-smoothstep(.016,.382,bottom-grid.y))*step(grid.y,bottom)*hr;
    float rim=stair?max(bandTop,lineAA(abs(grid.x-.5)-.381,.072,dx.x)):0.;
    if(family==24.||family==25.){
     vec2 bond=meter*(family==24.?vec2(4.017,13.812):vec2(6.74,13.46));
     vec2 width=max(fwidth(bond),vec2(.0001));
     if(family==24.)bond.x+=.5*mod(floor(bond.y),2.);
     float seams=max(stripes(bond.x,.026,width.x),stripes(bond.y,.051,width.y));
     float hue=hash21(floor(bond)+raw);
     float focus=1.-smoothstep(.274,1.47,max(width.x,width.y));
     stucco*=.851+.087*grime+focus*(.237*hue-.093);
     stucco=mix(stucco,family==24.?vec3(.441,.356,.251):vec3(.227,.223,.212),seams*focus*.682);
     if(family==25.)rim=max(rim,bandTop);
    }
    apron=mix(stucco,edgeTint,max(foot*.354,rim))*(.892+.116*wash+.136*grime);
    apron*=1.-.167*floorBand-.112*shaft-.137*step(.89,streaks)-(.206+.418*leaks)*streaks*fade;
    apron=mix(apron,apron*.661,smoothstep(.415,.812,streaks)*step(grid.y,.168));
   }
   if(recent||revived){
    vec3 pale=ochre?vec3(.698,.475,.294):ash?vec3(.448,.456,.439):snow?vec3(.778,.774,.702):trimmed?vec3(.418,.424,.409):vec3(.764,.698,.608);
    vec3 dark=ochre?vec3(.239,.145,.091):ash?vec3(.132,.147,.153):snow?vec3(.069,.099,.129):trimmed?vec3(.05,.056,.058):vec3(.374,.107,.054);
    vec3 lower=ochre?vec3(.251,.155,.091):ash?vec3(.146,.158,.168):trimmed?vec3(.06,.058,.048):vec3(.173,.169,.153);
    vec3 middle=ochre?vec3(.594,.371,.207):ash?vec3(.264,.289,.292):snow?vec3(.483,.492,.486):trimmed?vec3(.195,.185,.162):vec3(.696,.552,.418);
    float narrow=abs(grid.x-center.x);
    float around=lineAA(narrow-dims.x-.017,.028,dx.x);
    float stripe=lineAA(narrow,dims.x+.073,dx.x);
    float vertical=balcony?.38:stair?.69:bay?.23:.051;
    if(trimmed||snow)vertical=balcony?.763:stair?.886:bay?.977*stripe:.727*stripe;
    if(revived)vertical=stair?.045:.018;
    float bottomEdge=lineAA(grid.y-.031,.084,dx.y);
    float rib=lineAA(edge-.03,.119,dx.x);
    float cornice=lineAA(levels-z.y-.068,.179,dx.y);
    vec2 joints=meter*(revived?vec2(4.,13.6):ochre?vec2(1.512,3.22):ash?vec2(8.23,16.471):trimmed?vec2(.858,1.793):vec2(1.091,2.317));
    vec2 ja=max(fwidth(joints),vec2(.0001));
    bool clay=revived&&(fringe||stair&&narrow>.332||facade<=3.1);
    if(clay)joints.x+=.5*mod(floor(joints.y),2.);
    float focus=1.-smoothstep(.374,1.41,max(ja.x,ja.y));
    float stains=hash21(floor(joints));
    float grout0=max(stripes(joints.x,clay?.019:.008,ja.x),stripes(joints.y,clay?.047:.014,ja.y));
    apron=mix(middle,base,.242);
    if(!blank)apron=mix(apron,dark,vertical);
    if(ochre||ash)apron=mix(apron,pale,around*.43);
    apron=mix(apron,pale,max(max(cornice,.658*rib),bottomEdge*(ash?.259:ochre?.236:snow?.059:.044)));
    if(revived)apron=clay?dark:mix(pale,base,.156);
    apron=mix(apron,lower,foot*(revived?.317:.866));
    if(intake)apron=mix(apron,dark,lineAA(grid.x-.85,.122,dx.x));
    apron*=.989+.061*wash+.041*dirt+(stains-.5)*focus*(clay?.423:.126)-.09*drip;
    apron*=1.-.129*floorBand-.161*(balcony?1.:0.);
    apron=mix(apron,clay?vec3(.458,.361,.299):dark*.421,focus*grout0*.664);
    if(recent){accent=dark;porcelain=ochre?vec3(.133,.086,.049):ash?vec3(.211,.235,.249):vec3(.056,.071,.08);}
   }
   ${relief}
   float shadow=empty-border;
   apron*=1.-.286*shadow;
   if(blank||f<0.||f>=levels){
    surface=apron;
    if(f>=0.&&f<levels&&mod(f,2.)<.5&&mod(q,3.)==1.){
     float vent=paneAA(grid,vec2(.728,.674),vec2(.102,.068),dx);
     surface=mix(surface,vec3(.089,.095,.089)*(.71+.49*stripes(grid.y*24.,.14,dx.y*24.)),vent);
    }
   }else{
    vec2 uv=.5+local/(dims*2.);
    float railing=balcony&&f>.5&&!recent?1.:0.;
    float transom=step(.382,mark);
    float panes=recent?((trimmed||snow||stair||!bay&&!balcony)?2.:3.):stair?1.:bay||balcony||band==3.?3.:2.;
    float split=stripes(uv.x*panes,.024,dx.x*panes/(dims.x*2.));
    float bars=lineAA(uv.y-.758,.017,dx.y/(dims.y*2.));
    float trim=clamp(max(bars*(.52+.47*transom),split),0.,1.);
    vec3 reflected=vec3(.031,.058,.081);
    glass=mix(vec3(.034,.047,.053),vec3(.105,.162,.178),warm);
    float indoor=stair?smoothstep(.22,.632,unitDraw):smoothstep(.523,.71,unitDraw*.71+mark*.29);
    float shutter=fract(mark*7.39);
    vec3 warmth=mix(vec3(1.,.462,.179),vec3(1.,.846,.643),warm);
    if(warm>.82)warmth=mix(vec3(.674,.789,.814),vec3(.581,.765,1.),unitDraw);
    vec3 lit=warmth*(night+.074*uGold)*indoor*(.354+.343*shutter);
    vec3 view=reflect(eye,n);
    float value=mix(.109,.158,smoothstep(.091,.852,ramp));
    if(stairBlock&&stair&&f>.5){
     vec2 pattern=uv*vec2(5.,7.);
     vec2 aa=dx/(dims*2.)*vec2(5.,7.);
     float mesh=max(stripes(pattern.x,.157,aa.x),stripes(pattern.y,.156,aa.y));
     mesh=mix(mesh,.515,smoothstep(.38,1.,max(aa.x,aa.y)));
     glass=mix(vec3(.041,.038,.033),porcelain*(.79+wash*.189),mesh);
     lit=vec3(.227,.149,.065)*night*(.126+.439*unitDraw)*(1.-mesh);
    }else if(viewDist<358.&&opening>.012){
     reflected=reflectDistrict(vPoint,vLoc,view,value,fine);
     if(recent)glass*=ochre?vec3(1.024,.95,.781):ash?vec3(.939,.911,.907):vec3(.621,.747,.811);
     glass=windowSkin(glass,vPoint,n,uv,panes+(recent?(trimmed||snow?36.:ochre?32.:28.):16.),-eye,reflected,shutter,lit);
    }else {
     float drape=step(.665,shutter);
     glass=mix(glass,vec3(.246,.252,.231),drape*.671);
     glass=mix(glass,porcelain,trim*.74);
     lit=(lit+vec3(.049,.073,.087)*(1.-night)*(.457+.271*ramp))*(1.-trim*.73);
    }
    float topShade=1.-smoothstep(.016,.166,head-grid.y);
    glass*=1.-.357*topShade;
    float smallLine=stripes(z.x*12.,.081,dx.x*12.);
    float rail=railing*lineAA(grid.y-.313,.023,dx.y);
    float guard=railing*lineAA(grid.y-.19,.128,dx.y);
    surface=mix(apron,mix(accent*.87,porcelain,.312),border);
    surface=mix(surface,glass,opening);
    surface=mix(surface,porcelain,max(ledge*.762,rail*.591));
    surface=mix(surface,mix(vec3(.094,.128,.144),accent,.184),guard*(.628+.159*smallLine));
    wallLight=lit*opening*(1.-.83*guard)*(1.-.379*topShade);
    ${inset}
   }
   vec3 distant=base*(small?.834:tower?.572:.662);
   surface=mix(distant,surface,detailLevel);
   wallLight=mix(vec3(.034,.019,.009)*night,wallLight,detailLevel);
`;
