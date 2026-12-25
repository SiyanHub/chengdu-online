/* Regional residential finishes. Measured footprints and heights stay in the
   shell. Windows and domestic fittings are indicative, not household records.
   Widths/heights here are fractional bays and storey coordinates, matched in
   code with the metre-based built detail below. */
import {mountAlong} from './fittings.mjs'
import {sampleWall,steps,threshold} from './level.mjs'
import {foyer,nameplate} from './foyer.mjs'
import {overlaps} from './storefront.mjs'
import {variant} from './roofs.mjs'

export const hamletGLSL=`
  }else if(type==1.&&vSource.z>=6.5){
   float style=floor(vSource.z+.5),raw=floor(vFamily.w+.5);
   bool townhouse=style<8.5,red=style==14.,hall=style==12.||style==18.,settled=style==15.;
   bool country=!townhouse&&!settled;
   float freq=townhouse?3.:settled?4.:3.+mod(raw,2.);
   float place=mod(cell.x+mod(raw,freq),freq);
   bool side=vUnit.w<119.5&&facade<5.5;
   bool end=side&&(mod(raw,4.)!=2.||facade<2.5);
   bool blind=end&&(!townhouse||facade<2.5)&&(cell.x!=floor(facade*.5)||mod(raw,4.)<.5);
   bool porch=facade>3.5&&!side&&place<.5&&cell.y>.5&&cell.x>.5&&cell.x<facade-1.5&&(townhouse||settled||hall||!red&&mod(raw,3.)==0.);
   bool screen=side&&cell.x==floor(facade*.5)&&!townhouse;
   float halfw=porch?.391:screen?.163:townhouse?.29:hall?.293:red?.224:settled?.315:.25;
   float bottom=porch?.087:screen?.398:townhouse?.224:hall?.298:red?.361:.313;
   float head=porch?.842:screen?.753:townhouse?.814:hall?.802:red?.795:.822;
   vec2 extent=vec2(halfw,(head-bottom)*.5);
   vec2 center=vec2(.5,(head+bottom)*.5);
   vec2 uv=.5+(grid-center)/(extent*2.);
   float opening=paneAA(grid,center,extent,dx);
   float border=paneAA(grid,center,extent+vec2(.025,.024),dx);
   float shadow=paneAA(grid,center-vec2(.027,.012),extent+vec2(.028,.057),dx);
   vec2 meter=vec2(dot(vLoc.xz,vec2(n.z,-n.x)),vLoc.y);
   float id=vUnit.z*.03527+dot(floor(n.xz*17.),vec2(.131,.287));
   float choice=hash21(vec2(id+cell.x,cell.y+raw));
   float marks=hash21(vec2(id+cell.y,cell.x+raw));
   float age=grain2(meter*vec2(.441,1.15));
   float streak=grain2(meter*vec2(9.2,.411));
   float damp=grain2(meter*vec2(3.1,.318));
   float drop=pow(1.-grid.y,2.)*damp;
   float weather=smoothstep(.032,.963,fine);
   float detailGrain=grain2(meter*17.377);
   float band=fract(raw*.136);
   vec3 cornice=townhouse?vec3(.618,.554,.43):vec3(.416,.4,.346);
   vec3 timber=hall?vec3(.116,.049,.026):red?vec3(.112,.121,.114):townhouse?vec3(.06,.046,.029):vec3(.15,.17,.166);
   float tint=smoothstep(-.2,.2,band-.136);
   vec3 stone=townhouse?mix(vec3(.317,.227,.156),vec3(.436,.383,.28),tint):mix(vec3(.15,.149,.14),vec3(.223,.224,.211),band);
   vec3 plaster=base*(1.-.069*age+(.122*detailGrain-.13*streak*drop)*weather);
   float patina=.39*streak+.61*damp;
   float heightBand=style==18.?.213:hall?(levels>1.?1.022:.279):red?.16:townhouse?1.018:settled?.29:(mod(raw,2.)==0.?.756:.233);
   float plinth=1.-smoothstep(heightBand-.023-dx.y,heightBand+.01+dx.y,z.y);
   vec2 units=townhouse?vec2(1.423,3.322):vec2(3.812,13.33);
   vec2 brick=meter*units;
   vec2 gr=max(fwidth(brick),vec2(.0001));
   brick.x+=.5*mod(floor(brick.y),2.);
   float joint=max(stripes(brick.x,.024,gr.x),stripes(brick.y,.068,gr.y));
   float visible=1.-smoothstep(.31,1.78,gr.y);
   float unit=hash21(floor(brick));
   float facing=red?1.:hall?1.:townhouse?1.:step(.24,band);
   vec3 cement=mix(vec3(.363,.341,.318),vec3(.466,.393,.312),step(.5,float(red)));
   vec3 facingBrick=mix(plaster,stone,plinth)*(.78+.314*unit+.081*age);
   facingBrick=mix(facingBrick,cement,joint*.568);
   vec3 stucco=mix(plaster,stone*(.839+.137*patina),plinth);
   vec3 skin=mix(stucco,facingBrick,(red?1.:plinth)*facing*visible);
   float skirt=lineAA(z.y-heightBand,.023,dx.y);
   skin=mix(skin,mix(cornice,stone,.52),.834*skirt);
   float scum=1.-smoothstep(.031,.277+.09*streak,z.y);
   skin*=1.-.337*scum*patina-.164*patina*smoothstep(.771,.999,grid.y)*weather;
   float wrap=1.-smoothstep(.066,.212,levels-z.y);
   float course=stripes(z.y,.034,dx.y);
   float tie=townhouse?.83:red?.061:hall?.165:.082;
   skin=mix(skin,cornice,.629*course*tie);
   skin*=1.-.286*wrap-.133*lineAA(edge,.089,dx.x)-.117*course;
   if(blind||cell.y>=levels||cell.y<0.){
    surface=skin;
    if(end&&cell.x==floor(facade*.5)&&cell.y>=levels-1.){
     float louvre=paneAA(grid,vec2(.5,.735),vec2(.13,.065),dx);
     surface=mix(surface,timber*(.73+.56*stripes(grid.y*18.,.24,18.*dx.y)),louvre);
    }
   }else{
    float panes=porch||townhouse||settled&&band>.55?3.:2.;
    vec2 duv=dx/(extent*2.);
    float traces=max(stripes(uv.x*panes,.026,duv.x*panes),lineAA(uv.y-.781,.014,duv.y));
    float inner=max(stripes(uv.x,.037,duv.x),stripes(uv.y,.031,duv.y));
    float frame=max(traces,inner);
    vec3 glazing=mix(vec3(.037,.071,.085),vec3(.142,.205,.187),marks);
    vec3 refl=vec3(0.);
    float occupiedRoom=smoothstep(.572,.703,marks*.41+choice*.59);
    vec3 tone=mix(vec3(1.,.518,.163),vec3(1.,.829,.527),choice);
    if(marks>.78)tone=mix(vec3(.547,.74,1.),vec3(.852,.921,1.),choice);
    vec3 glow=tone*(night+.081*uGold)*occupiedRoom*(.234+.381*marks);
    if(viewDist<370.&&opening>.008){
     vec3 V=reflect(eye,n);
     refl=reflectDistrict(vPoint,vLoc,V,.147,fine);
     glazing=windowSkin(glazing,vPoint,n,uv,panes+16.,-eye,refl,choice,glow);
    }else{
     glazing=mix(glazing,vec3(.314,.311,.269),step(.54,choice)*.591);
    }
    float lip=lineAA(grid.y-bottom+.023,.013,dx.y)*lineAA(grid.x-.5,halfw+.054,dx.x);
    vec3 edgeTrim=hall||townhouse?timber:red?vec3(.223,.217,.187):mix(vec3(.419,.452,.423),vec3(.048,.105,.095),band);
    glazing=mix(glazing,edgeTrim,frame*.956);
    glazing*=.73+.271*smoothstep(.033,.227,head-grid.y);
    glow*=1.-.937*frame;
    float lattice=0.;
    if(hall&&!porch){
     vec2 u=uv*vec2(8.,7.);
     vec2 w=duv*vec2(8.,7.);
     float sides=max(stripes(uv.x,.113,duv.x),stripes(uv.y,.146,duv.y));
     lattice=max(stripes(u.x,.054,w.x),sides*max(stripes(u.x+.46,.045,w.x),stripes(u.y,.046,w.y)));
    }
    surface=mix(skin*(1.-.329*shadow),edgeTrim,border);
    surface=mix(surface,mix(glazing,timber,lattice),opening);
    surface=mix(surface,cornice,.512*lip);
    wallLight=glow*opening*(1.-.977*lattice);
   }
   surface=mix(base*(townhouse?.748:.796),surface,detailLevel);
   wallLight=mix(vec3(.032,.019,.009)*night,wallLight,detailLevel);
`

export function cabinSlot(h,e,k,f){
 const {seed,form}=h
 const town=form===7||form===8,red=form===14,hall=form===12||form===18,row=form===15
 const period=town?3:row?4:3+seed%2
 const side=Math.round(255*e.bays/h.main.bays)<119.5&&e.bays<5.5
 const end=side&&(seed%4!==2||e.bays<2.5)
 const mid=k===Math.floor(e.bays*.5)
 const blank=end&&(!town||e.bays<2.5)&&(!mid||seed%4===0)
 const porch=e.bays>=4&&!side&&(k+seed)%period===0&&f>0&&k>0&&k<e.bays-1.5&&(town||row||hall||!red&&seed%3===0)
 const screen=side&&mid&&!town
 const shape=porch?.391:screen?.163:town?.29:hall?.293:red?.224:row?.315:.25
 const lo=porch?.087:screen?.398:town?.224:hall?.298:red?.361:.313
 const hi=porch?.842:screen?.753:town?.814:hall?.802:red?.795:.822
 return {town,red,hall,row,period,side,end,blank,porch,screen,shape,lo,hi}
}


const oak=0x683f29, redwood=0x783d25, rail=0x423b32, ink=0x343b39, alloy=0xa8ada7, slate=0x454a4b, tile=0x585f61, bronze=0x694a39
const chalk=0xe5e0d3, tan=0xbba78a, concrete=0xb3ac9b, grey=0x8c8980, white=0xe1e1d8, steel=0x657983
const slates=[0x52595a,0x686e6f,0x4a5150,0x627073]
function gutter(h,e,j,at,near,close,roof){
 const {base,top}=h,L=e.len,mid=L*.5,town=h.form<9,H=top-base
 if(roof&&near&&L>2.1){
  // Tile drip edge, exposed rafters and wall plate.
  at(mid,top-.087,.302,L+.782,.112,.398,roof,43,0,-.151)
  at(mid,top-.168,.497,L+.746,.076,.085,roof,23)
  at(mid,top-.209,.106,L+.422,.129,.334,town?bronze:h.form===14?oak:0x77614f,40)
  if(close){
   const n=Math.ceil(L/.431)
   for(let i=0;i<n;i++)at((i+.5)*L/n,top-.146,.217,.074,.082,.474,h.form===13?0xc7bca9:oak,40,0,-.171)
  }
 }
 if(!near||L<4.04)return
 const count=Math.ceil(L/16.82),step=L/count
 at(mid,top-.242,.476,L+.411,.089,.123,0x797f7d,23)
 for(let q=0;q<count;q++){
  const a=(q+.5)*step
  let x=Math.round((a-step*.421)*e.bays/L)*L/e.bays
  x=Math.max(.198,Math.min(L-.198,x))
  const p=h.porch?.j===j?h.porch:null
  if(p&&Math.abs(x-p.x)<p.w/2+.547){
   const v=L/e.bays
   const pivot=Math.round(x/v)
   const fit=[pivot-1,pivot+1,pivot-2,pivot+2].map(k=>k*v).find(t=>t>.181&&t<L-.181&&Math.abs(t-p.x)>p.w/2+.554&&!overlaps(e,t,.19))
   if(fit===undefined)continue
   x=fit
  }
  if(overlaps(e,x,.19))continue
  const y=sampleWall(h,e,x,.133)
  if(top-y<1.5)continue
  const u=0x8f9793
  at(x,(y+top)*.5-.174,.151,.091,top-y-.521,.098,u,23)
  at(x,top-.318,.306,.103,.109,.401,u,23,0,.196)
  if(close){
   for(let t=0;t<h.floors;t++){
    const pt=base+(t+.342)*H/h.floors
    if(pt>y+.3)at(x,pt,.09,.135,.044,.251,0x555f60,23)
   }
   at(x,y+.125,.226,.109,.103,.222,u,23,0,-.045)
   at(x,y+.081,.341,.094,.058,.014,ink)
  }
 }
}
function verandah(h,e,at,q,lo,fh,D,f,near,close,trim,metal,mark,k,j){
 const town=h.form<9
 const r=h.random
 const w=Math.max(1.136,D-.22),ext=Math.min(town?1.342:.941,w*.486)
 const cad=town?.18:.142
 const plumb=f===h.floors-1
 // Rails terminate at a jamb instead of hovering at the ends.
 at(q,lo+.127,ext*.479,w+.231,cad,ext+.092,trim,16)
 at(q,lo+.213,ext+.018,w+.347,.083,.127,town?0xd7c7a6:0x97492d,16)
 if(plumb)at(q,lo+fh-.113,.47*ext,w+.372,.164,ext+.253,trim,16)
 const H=Math.min(.914,fh*.361),bot=lo+.269
 for(let s of [-1,1]){
  const x=q+s*(w/2-.045)
  if(town||h.form===12||h.form===18){
   at(x,lo+fh*.5,ext-.071,.166,fh,.193,trim,16)
   if(near){
    at(x,lo+fh-.245,ext-.071,.285,.211,.297,concrete,16)
    at(x,lo+.425,ext-.071,.248,.438,.28,concrete,16)
   }
  }else at(x,bot+H*.5,ext,.064,H,.059,metal,23)
  at(x,bot+H,.478*ext,.067,.067,ext,metal,23)
  if(close){
   const sides=Math.ceil(ext/.147)
   for(let i=1;i<sides;i++)at(x,bot+H*.5,i*ext/sides,.021,H,.019,metal,23)
   at(x,bot+.071,.478*ext,.039,.046,ext,metal,23)
  }else at(x,bot+H*.5,.478*ext,.049,H,ext,metal,20)
 }
 at(q,bot+H,ext,w+.043,.078,.081,metal,23)
 if(close){
  at(q,bot+.067,ext,w,.039,.044,metal,23)
  const n=Math.ceil(w/(town?.144:.136))
  for(let i=1;i<n;i++){
   const x=q+w*(i/n-.5)
   at(x,bot+H*.5,ext,i%4===0?.041:.019,H,.026,metal,23)
   if(town&&i%2===0)at(x,bot+H*.681,ext,.057,.091,.047,0x80613e,23)
  }
  if(town)at(q,bot+H*.814,ext,w-.027,.026,.038,metal,23)
  const prop=mountAlong(e,mark)
  if(prop&&r(290+j,k,f)>.35){
   const which=r(710,j,k+f)
   prop(q+(r(13,j,k)>.5?1:-1)*w*.289,lo+.22,ext*.56,which<.33?'terracotta':which<.59?'jade':'cycad',.796+.266*which,which*4)
  }
  if(!town&&prop&&r(156,j,k+f)>.73)prop(q,lo+fh-.345,ext*.75,'linen',Math.min(1,w/1.87),.016)
 }else at(q,bot+H*.5,ext,w-.116,H-.07,.039,metal,20)
}
function frame(at,x,a,b,w,thin,c){
 const y=(a+b)*.5
 for(const side of [-1,1])at(x+side*w*.5,y,.041,thin,b-a+.061,.098,c,23)
 for(const Y of [a,b])at(x,Y,.041,w+thin,thin,.101,c,23)
}
function fret(at,x,a,b,w,c,ornate){
 // Outer guard and stepped-square returns on the four window corners.
 const H=b-a,mid=(a+b)*.5
 const n=ornate?8:Math.ceil(w/.157)
 for(let i=1;i<n;i++)at(x+w*(i/n-.5),mid,.121,.017,H,.022,c,23)
 for(const s of [-1,1]){
  at(x,mid+s*H*.43,.121,w+.036,.016,.025,c,23)
  at(x+s*w*.493,mid,.087,.026,H,.093,c,23)
 }
 if(ornate){
  for(const s of [-1,1]){
   const y=mid+s*H*.334
   at(x,y,.121,w,.022,.029,c,23)
   for(const v of [-1,1]){
    const u=x+v*w*.313
    at(u,mid+s*H*.298,.117,.019,.267,.024,c,23)
    at(u+v*.054,mid+s*H*.202,.117,.127,.017,.025,c,23)
   }
  }
 }
}
export function cottage(h,e,j,lod,at,eye,mark){
 const r=h.random||(h.random=variant(h.id))
 const {top,base,floors:F,seed}=h
 const L=e.len,D=L/e.bays,mid=L*.5,H=top-base,fh=H/Math.max(1,F)
 if(lod<1||D<1.33||H<2.2||fh<2.3)return
 const m=cabinSlot(h,e,0,0)
 const {town,hall,red,row}=m
 const roof=h.pitch?town?0x594435:slates[(seed>>>2)%4]:0
 const frameColor=town?rail:hall?oak:red?0x615449:seed%4<2?0xb9c2bc:0x365959
 const railTone=town?0x393431:hall?0x5c4234:0x788082
 const trim=town?seed%3===0?0xb59875:0xdec9a3:hall?0x8b6e50:red?0xb9ab94:row?0xc8bcae:0xd9d8ce
 const primary=h.porch?.j===j
 const range=eye?Math.hypot(eye.x-e.sx-e.ux*mid,eye.z-e.sz-e.uz*mid,Math.max(0,eye.y-top,base-eye.y)):0
 const near=lod>=3&&range<210,close=lod>=4&&range<62
 const grade=(h.form===18?.213:hall?(F>1?1.022:.279):red?.16:town?1.018:row?.29:seed%2===0?.756:.233)*fh
 if(h.form===18&&h.pitch===2&&Math.abs(j-h.edge.indexOf(h.main))%2===0){
  const units=Math.max(1,Math.round(h.longest/10.78))
  const gap=L/units
  for(let i=1;i<units;i++){
   const q=gap*i
   at(q,base+H*.5,.073,.261,H,.221,0xebe6dd,16)
   if(near)at(q+.005,base+grade*.5,.11,.303,grade,.244,0x888779,16)
  }
  if(lod>=2&&H>5.2){
   at(mid,base+fh,.21,L+.49,.16,.468,0x555957,43,0,-.122)
   at(mid,base+fh-.135,.417,L+.49,.087,.108,0x413d35,40)
   if(near){
    const k=Math.ceil(L/.629)
    for(let i=0;i<k;i++)at(L*(i+.5)/k,base+fh-.156,.209,.078,.09,.397,oak,40,0,-.116)
   }
  }
 }
 if(town){
  for(const x of [.164,L-.164]){
   at(x,base+H/2,.092,.315,H,.225,trim,16)
   if(near)at(x,base+grade*.5,.166,.383,grade,.171,0x98856b,16)
   if(close)for(let f=.262;f<grade;f+=.337)at(x,base+f,.233,.39,.033,.072,concrete)
  }
 }
 if(lod<2)return
 if(grade<H-.332)at(mid,base+grade,.045,L+.048,town?.191:.068,town?.246:.13,town?trim:hall?grey:0xa09e92,16)
 if(near){
  if(town||row){
   at(mid,top-.439,.148,L+.432,.237,.321,town?0xc1ad8b:concrete,16)
   at(mid,top-.557,.181,L+.39,.047,.266,bronze)
  }
  // Vertical end-wall timbering only on the actual gable triangles.
  if(h.pitch===2&&h.edge.length===4&&Math.abs(h.edge.indexOf(h.main)-j)%2===1&&h.rise>.71){
   const d=h.rise
   for(const s of [-1,1]){
    at(mid+s*L*.25,top+d*.5-.041,.103,mid+.029,.136,.234,roof,23,-s*d)
    const h1=.51*d
    at(mid+s*L*.238,top+h1*.5,.05,.103,h1,.131,hall?oak:trim,16)
   }
   at(mid,top+d*.498,.072,.122,d,.166,hall?oak:trim,40)
  }
 }
 gutter(h,e,j,at,near,close,roof)
 for(let k=0;k<e.bays;k++){
  const q=(k+.5)*D
  const landing=primary&&Math.abs(q-h.porch.x)<h.porch.w*.5+D*.306+.117
  for(let f=0;f<F;f++){
   if(!f&&(landing||overlaps(e,q,D)))continue
   const w=cabinSlot(h,e,k,f),y=base+fh*f
   if(w.blank){
    if(near&&f===F-1&&k===Math.floor(e.bays*.5))at(q,y+.737*fh,.04,D*.32,fh*.19,.098,grey,24)
    continue
   }
   const a=y+fh*w.lo,b=y+fh*w.hi,span=2*D*w.shape
   if(w.porch)verandah(h,e,at,q,y,fh,D,f,near,close,trim,railTone,mark,k,j)
   if(!near)continue
   if(town||hall||close)frame(at,q,a,b,span+.041,town?.091:hall?.081:.057,frameColor)
   const ledge=town?.377:hall?.24:red?.101:.158
   if(!w.porch){
    at(q,a-.079,.417*ledge,span+(town?.414:.182),.133,ledge+.08,trim,16)
    if(town||hall||red||row)at(q,b+.069,.071,span+(town?.397:.189),town?.136:.088,town?.316:.206,town?trim:hall?oak:concrete,16)
    if(town&&close){
     const foot=a-.167
     if(seed%3!==2){
      for(let s of [-1,1])at(q+s*(span/2+.088),.5*(a+b),.078,.12,b-a+.077,.187,trim,16)
      at(q,foot,.108,span+.161,.067,.205,tan,16)
     }else{
      at(q,foot+.287,.344,span+.124,.054,.059,railTone,23)
      at(q,foot+.414,.344,span+.122,.063,.065,railTone,23)
      const n=Math.ceil(span/.145)
      for(let i=0;i<=n;i++)at(q+span*(i/n-.5),foot+.31,.344,.022,.266,.025,railTone,23)
     }
    }
   }
   if(!close)continue
   const yy=(a+b)*.5
   if(!w.porch){
    const rd=r(703,j,k+17*f)
    const grill=hall||!town&&(f===0&&rd>.421||red&&rd>.67)
    if(grill)fret(at,q,a,b,span,hall?0x4e3123:0x556060,hall)
    if(!town&&!red&&!hall&&(k+seed)%3!==1&&rd>.66&&!(f===F-1&&fh<3.09)){
     const d=Math.min(.68,D*.229)
     at(q,b+.046,d*.5,span+.259,.073,d+.105,slate,43,0,-.199)
     for(const s of [-1,1])at(q+s*span*.446,b-.064,d*.404,.042,.042,d*.773,steel,23,0,.115)
    }
    if(!town&&f>0&&!landing&&(k+seed)%3===1&&rd<.61&&a-y>.775){
     const cx=q+(r(91,j,k)>.5?-.199:.199)*D
     const by=a-.471
     at(cx,by,.262,.806,.542,.371,r(351,k+j,f)>.3?0xdddcd1:0xcac9bb,11)
     at(cx,by-.311,.222,.886,.071,.511,alloy,23)
     if(hall)at(cx,by,.503,.879,.627,.044,0x6a503b,44)
     for(const v of [-1,1])at(cx+v*.273,by-.457,.128,.042,.049,.261,steel,23,0,.267)
    }
   }
   // Offset the bars in front of the window skin.
   const n=w.porch||town||row&&((seed*.136)%1)>.55?3:2
   for(let a1=1;a1<n;a1++)at(q+span*(a1/n-.5),yy,.042,.033,b-a,.072,frameColor,23)
   at(q,a+(b-a)*.781,.052,span,.033,.063,frameColor,23)
  }
 }
 if(primary){
  if(!town&&!row)villageDoor(h,e,j,lod,at,eye,mark)
  else foyer(h,e,j,lod,at,eye,mark)
 }
}


// Separate construction for courtyard doors, split timber canopies and
// lintel vents. The occupied area stays within the computed approach box.
const beams=[0x5c3625,0x683320,0x6c4129,0x553321,0x624636]
function villageDoor(h,e,j,lod,at,eye,mark){
 const {x,w,clear,cx,cz,ux:u,uz:v}=h.porch
 const r=h.random,fd=(h.top-h.base)/h.floors
 const hall=h.form===12||h.form===18,brick=h.form===14
 const code=hall?0:brick?(r(727)>.5?1:2):Math.floor(r(777)*5)
 const iron=code===2||code===4,wood=beams[(h.seed>>1)%5]
 const tint=iron?code===4?0x526766:0x813e32:wood
 const line=iron?0xaaaba5:0xca9156
 const bright=code===3||code===0&&!hall&&r(433)<.45
 const shale=slates[(h.seed>>>2)%4]
 const palisade=hall||code===0||code===3
 const rest=eye?Math.hypot(cx-eye.x,cz-eye.z,h.base+1.6-eye.y):0
 const close=lod>=4&&rest<64,near=lod>=3&&rest<155
 const ground=threshold(h,e,x,w+.237,.25)
 const ext=Math.min(clear-.057,hall?1.66:palisade?1.27:brick?.977:.886)
 const front=sampleWall(h,e,x,ext+.078)
 const base=Math.min(front+.394,Math.max(ground.y+.067,front+.079))
 if(Math.abs(ground.grade)>.676||base<h.base-1.056||Math.abs(base-ground.y)>.426)return
 const top=Math.min(h.base+fd-.214,base+(palisade?2.715:2.57))
 const canopy=Math.min(.38*ext,Math.max(.044,top-base-2.259))
 const height=top-base-.063
 if(height<1.844)return
 const bottom=Math.min(base-.127,front-.094,ground.left-.166,ground.right-.166,h.base-.144)
 const lip=base+Math.min(2.147,height-.021)
 const width=w-(hall?.383:.266)
 const W=Math.min(w+.694,Math.min(x,e.len-x)*2-.03)
 const column=palisade&&ext>1.19||ext>1.22&&r(475)>.662
 // Stone reveals and weathered threshold.
 at(x,(bottom+top)*.5,.047,w+.208,top-bottom+.038,.112,brick?0x8a806d:hall?0x716d63:0xaba795,16)
 at(x,base+height*.5,.107,width+.036,height,.122,bright?0x355659:tint,bright?36:iron?42:40)
 const center=(base+lip)*.5
 for(const s of [-1,1]){
  const frame=x+s*(w+width)*.25
  at(frame,(base+top)*.5,.131,(w-width)*.5,top-base,.219,iron?0x685e51:wood,iron?23:40)
  at(frame,base+.133,.136,.044+(w-width)*.5,.302,.268,0x706b61,16)
  if(near){
   at(frame-s*.068,center,.238,.038,lip-base,.047,iron?0x403d39:0x41251c,23)
   const x0=x+s*width*.25
   if(iron){
    at(x0,center,.171,width*.469,lip-base-.039,.044,tint,42)
    for(const f of [.175,.823]){
     at(x0,base+(lip-base)*f,.186,width*.355,.466,.077,tint,23)
     if(close)at(x0,base+(lip-base)*f,.221,width*.315,.412,.035,code===4?0x627b76:0x884941,42)
    }
    if(close)for(let l=-2;l<=2;l++)at(x0+.093*l,center,.223,.033,.626,.021,0x2e3737,23)
   }else{
    const dh=(lip-base)
    if(!bright)for(let l=0;l<4;l++)at(x0+width*(l-1.5)*.107,center,.191,width*.103,dh-.057,.052,wood,40)
    for(const [rat,span] of (bright?[[.176,.254]]:[[.213,.296],[.704,.456]])){
     const yy=base+rat*dh,ws=width*.36
     at(x0,yy,.226,ws+.026,span*dh,.048,wood,40)
     at(x0,yy,.258,ws-.102,span*dh-.108,.031,code===1?0x59371d:0x875031,40)
     if(hall&&close&&rat>.5){
      at(x0,yy,.274,ws-.142,span*dh-.144,.029,0x4a3926,40)
      for(let t=-2;t<=2;t++)at(x0+ws*.143*t,yy,.312,.024,span*dh-.162,.027,0x845835,40)
      for(const Y of [-.313,.313])at(x0,yy+Y*span*dh,.317,ws-.145,.031,.037,0x815032,40)
     }
    }
    for(const rat of [.061,.418,.949])at(x0,base+dh*rat,.207,width*.466,.101,.072,wood,40)
   }
   // Handles and door furniture bolt onto the leaves.
   at(x+s*.066,base+1.041,.269,.076,.268,.041,0x3e3930,23)
   at(x+s*.066,base+1.046,.326,.031,.214,.056,line,23)
   if(close)for(const d of [-.084,.084])at(x+s*.066,base+1.047+d,.301,.034,.041,.076,line,23)
  }
  if(column){
   const sx=x+s*(w*.5+.083),lo=Math.min(base-.274,sampleWall(h,e,sx,ext-.217)-.059)
   const y=top-.096-canopy*.875
   at(sx,(lo+y)*.5,ext-.227,.136,y-lo,.142,hall?chalk:wood,hall?16:40)
   at(sx,base+.137,ext-.227,.208,.312,.208,grey,16)
   if(near)at(sx,y-.044,ext-.227,.274,.136,.191,wood,40)
  }
 }
 at(x,lip,.193,width+.053,.091,.194,iron?ink:wood,23)
 at(x,center,.197,.064,lip-base,.122,iron?ink:wood,23)
 if(top-lip>.217){
  at(x,(top+lip)*.5,.161,width,top-lip-.063,.067,0x3a4140)
  if(near){
   const n=Math.ceil(width/(iron?.116:.139))
   for(let i=1;i<n;i++)at(x+width*(i/n-.5),.5*(lip+top),.213,.023,top-lip,.052,tint,23)
   at(x,.5*(lip+top),.212,width,.029,.052,tint,23)
  }
 }
 const total=ext+.147,drip=top-canopy
 if(!palisade&&r(77)>.712){
  at(x,top-.056,ext*.461,W,.127,total,0x8f897b,16)
  at(x,top+.026,ext*.471,W+.023,.054,total+.062,grey,16)
  at(x,top-.055,ext+.063,W+.037,.088,.058,grey,23)
 }else{
  at(x,top-.5*canopy,.49*ext,W,.098,total,shale,43,0,-canopy)
  at(x,drip-.079,ext+.035,W+.059,.126,.102,shale,43)
  at(x,drip-.167,ext-.065,W-.22,.108,.148,wood,40)
  at(x,top+.015,.072,W+.067,.122,.169,slate,23)
  if(close){
   const n=Math.ceil(W/.251)
   for(let i=0;i<n;i++)at(x+W*((i+.5)/n-.5),top-.5*canopy-.091,.49*ext,.067,.107,total-.112,wood,40,0,-canopy*.939)
  }
 }
 if(near){
  for(const side of [-1,1]){
   const offset=x+side*(w*.484)
   const depth=.621*ext
   if(!column)at(offset,top-.379-canopy*.4,.338*ext,.057,.061,depth,wood,40,0,.453-canopy*.4)
   if(close&&palisade)at(offset,top-.191-canopy*.36,.417*ext,.096,.096,ext*.879,wood,40,0,-.843*canopy)
  }
  if(!iron&&(hall||r(310)>.63)&&height>2.19){
   for(const s of [-1,1])at(x+s*(w+width)*.25,base+height*.527,.252,.095,Math.min(1.92,height*.753),.016,0x9a261a)
   at(x,lip+.062,.277,width*.621,.112,.028,0x9a281b)
  }
  if(top-lip>.256)nameplate(h,e,at,mark,x,.51*lip+.49*top,.272,Math.min(.651,width*.6),Math.min(top-lip-.069,.298))
  at(x,top-.5*canopy-.169,.48*ext,.279,.055,.172,0xdbd0b3,1)
  mark?.lamp?.(cx-v*ext*.48,top-.5*canopy-.199,cz+u*ext*.48,w+.27,u,v,1,.238)
 }
 const reach=Math.min(clear-.062,ext+.249)
 steps(h,e,at,x,base+.017,w+.319,.038,reach,0x958f82,near)
 if(!close||clear<1.137)return
 const f=mountAlong(e,mark)
 if(!f)return
 const side=r(76)>.49?1:-1
 const set=['orchid','cycad','vase','jade','vase','terracotta']
 const cluster=hall||r(636)>.423
 for(const s of [side,-side]){
  if(s!==side&&r(846)<.63)continue
  const count=cluster&&s===side?2+r(721):r(411)>.851?0:1
  for(let i=0;i<count;i++){
   const X=x+s*(w*.5+.53+i*.563)
   const Z=.519+Math.min(.625,clear-.827)*r(660,i,s)
   const y=sampleWall(h,e,X,Z)
   if(X>.449&&X<e.len-.449&&Math.abs(base-y)<.542&&!overlaps(e,X,.733)){
    const choice=set[Math.floor(r(206,i,s)*set.length)]
    f(X,y+.001,Z,choice,.712+.457*r(399,i,s),5.049*r(36,i,s))
   }
  }
 }
}
