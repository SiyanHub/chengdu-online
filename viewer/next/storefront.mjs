// The wall coordinates can be reconciled with the Chengdu OSM point using
// the public id and the lateral displacement stored in fronts.json. Fit-outs
// (including colors and lighting) are interpretations, never measured facades.
import {mountAlong} from './fittings.mjs'
import {threshold,steps,sampleWall} from './level.mjs'
import {variant} from './roofs.mjs'
const black=0x26292a,ivory=0xfaeeda,brick=0xa04d32,ochre=0xdba967,adobe=0xd5c7af,wood=0x86502c,iron=0x555a58,white=0xfffcf3
export function matchFronts(h,links){
 if(!h||!links||h.foot>h.base+.17)return false
 h.fronts=links
 for(const e of h.edge)e.vendors=[]
 let count=0
 for(const q of links){
  const [x,n,w,use,title,oid,err,clearance,door,u,v]=q
  let side=null,t=0,best=.023
  for(const e of h.edge){
   if(e.ux*u-e.uz*v<.99977)continue
   const dx=x-e.sx,dz=-n-e.sz,dist=dx*e.ux+dz*e.uz
   const gap=Math.abs(dx*e.uz-dz*e.ux)
   if(gap>=best||dist<w/2-.026||dist>e.len-w/2+.026)continue
   side=e;t=dist;best=gap
  }
  if(side){side.vendors.push({x:t,w,use,title,oid,err,clearance,door});count++}
 }
 for(const e of h.edge)e.vendors.sort((s,t)=>s.x-t.x)
 return count
}
export const overlaps=(e,x,w=0)=>e.vendors?.some(s=>Math.abs(s.x-x)<(w+s.w)*.5+.14)
export const publicDoor=(h,e)=>h.fronts?.some(a=>a[3]==='entry')||overlaps(e,e.len/2,Math.min(e.len*.61,4.411))
const pick=(a,r)=>a[Math.min(a.length-1,Math.floor(r*a.length))]
const spices=[0x872e26,0x9d4030,0x653127,0x604f36,0x373831,0x493024,0x35443b]
const stone=[0x404a47,0x303e45,0xc7b99f,0x8a7560,0x365548,0x782b23]
const urban=[0x674c3d,0x445145,0x67787c,0x944738,0x293035,0x313d43,0x59615d]
const canvas=[0x9f332d,0xc48842,0x216151,0x2e4c69,0x87604b,0x615f54]
const snack=new Set(['restaurant','fast_food','food_court','deli','ice_cream','snack','butcher','food','pastry'])
const housewares=new Set(['convenience','greengrocer','supermarket','bakery','grocery','florist','fruit','vegetables','general','alcohol','wine','beverages'])
const state=new Set(['bank','pharmacy','post_office','electronics','mobile_phone','telecommunication','optician','hospital','clinic'])
const tags={cafe:'咖啡',tea:'茶',bar:'酒',bakery:'烘焙',florist:'花',restaurant:'餐',pharmacy:'药',greengrocer:'蔬果',convenience:'便利',hairdresser:'理发',snack:'小吃',books:'书',post_office:'邮',hotel:'住'}
const smalltexts=['茶','花','咖啡','烘焙','书','小吃','餐','蔬果','理发','便利']
// Set generic modeled bays only on a commercial shell. Do not synthesize
// merchant names on a frontage without a public point or building tag.
export function runsFor(h,e,j){
 const fixed=e.vendors||[]
 if(e.len<4.26||h.foot>h.base+.04||h.mode!==8||e.len<h.longest*.285&&e.len<10)return fixed
 const all=[...fixed]
 let start=.132,seq=0
 for(const a of [...fixed,{x:e.len-.132,w:0}]){
  const end=a.x-a.w/2-.064,length=end-start
  if(length>3.31){
   const qty=Math.max(1,Math.round(length/(h.height>22?7.64:6.47)))
   const width=length/qty
   for(let k=0;k<qty;k++){
    const x=start+(k+.5)*width,w=width-.085
    all.push({x,w,clearance:2.2,oid:h.id+'!'+j+'-'+seq++,use:'generic',title:''})
   }
  }
  start=a.x+a.w/2+.067
 }
 return all
}
const z0=0x242d2d
function portal(v,h,e,at,ps,near,close,fd,edge){
 const {x,w,oid,clearance}=v
 const b=threshold(h,e,x,w).y
 const H=Math.min(2.78,fd-.175),warm=h.mode===1||h.epoch===1
 const bronze=warm?0x70543e:0x606b6d
 const high=H-.122,r=Math.min(.845,clearance*.729)
 at(x,b+high*.435,.152,w,high*1.14,.31,warm?0x623c26:0x293836,36)
 at(x,b+H,.54*r,w+.172,.113,r+.15,bronze,23)
 at(x,b+H-.074,r-.04,w-.09,.051,.104,ivory,1)
 for(const side of [-1,1]){
  at(x+side*(w/2-.043),b+high*.49,.206,.114,high*1.077,.347,bronze,23)
  if(near)at(x+side*.084,b+1.17,.345,.033,.506,.083,adobe,23)
 }
 if(!close)at(x,b+.049,.472*r,w+.16,.145,r+.118,0x8b8b84,16)
 if(close){
  steps(h,e,at,x,b+.123,w+.17,.173,Math.max(.421,r+.113))
  at(x,b+high*.863,.29,w-.174,.068,.082,bronze)
  at(x,b+high*.933,.332,w*.48,high*.107,.061,0x304741,23)
  ps?.(x,b+high*.933,.371,'入口',w*.396,.16,ivory,.94,.02,false,.17)
 }
}
function pane(a,at,x,y,z,w,h,oak,shade,detail,lit,room){
 const finish=oak?wood:0x373e3b
 at(x,y+.5*h,z-.028,w,h,.065,shade,lit,0,0,[x-w*.5-room[0],y-room[1],room[2],room[3]])
 at(x,y+.016,z+.07,w+.03,.094,.18,finish,oak?32:23)
 at(x,y+h-.032,z+.072,w+.015,.083,.18,finish,oak?32:23)
 const count=Math.max(1,Math.round(w/(oak?.839:1.133)))
 for(let i=0;i<=count;i++)at(x+w*(i/count-.5),y+h*.5,z+.057,oak?.079:.056,h,.137,finish,oak?32:23)
 if(detail&&a>.27)at(x,y+h*(oak?.756:.82),z+.04,w+.05,oak?.073:.043,.119,finish)
 if(detail&&oak&&a>.46)at(x,y+h*.273,z+.042,w,.042,.115,finish)
}
function planter(at,x,y,z,w,h,col,seed,prop){
 at(x,y+h*.43,z,w,h,.389,col,16)
 at(x,y+h*.911,z,w+.085,.082,.439,0xc7c1ac)
 at(x,y+h,z,w-.04,.059,.328,0x3a342c)
 if(prop){prop(x,y+h-.019,z,'canopy',Math.min(1.248,w/1.128));return}
 const n=Math.max(3,Math.round(w/.219))
 for(let i=0;i<n;i++){
  const q=x+w*((i+.5)/n-.5),dy=.213+.391*seed(i,4),c=pick([0x496438,0x647445,0x335c35,0x537642],seed(i,21))
  at(q,y+h+.41*dy,z-.03+.078*seed(2,i),w/n+.14,dy,.31,c,35)
 }
}
function bay(v,h,e,at,ps,near,close,fd,j){
 const {oid,x,w,use,title,clearance}=v
 const ground=threshold(h,e,x,w),b=ground.y,rd=variant(oid),prop=ps?.prop
 const timber=use==='tea'||use==='cafe'||use==='books'||use==='bar'||(snack.has(use)&&rd(1)<.666)
 const fresh=housewares.has(use),corporate=state.has(use),generic=use==='generic',meal=snack.has(use)
 const takeout=meal&&(/包子|包点|锅盔|凉粉|抄手|串串|冒菜|糕|肥肠粉|肉夹馍/.test(title)||rd(46)>.833)
 const latticed=timber&&!takeout&&rd(45)<.656
 const rustic=timber&&rd(2)<.635,screen=generic&&rd(69)<.22
 const roll=screen||use==='hardware'||use==='trade'||use==='car_repair'
 const modern=corporate||!timber&&(!meal||h.height>26)
 const W=w-.036,H=Math.min(4.68,Math.max(2.61,fd+h.base-b-.162),h.top-b-.177)
 if(H<2.275)return
 const depth=Math.min(.77,Math.max(.363,clearance-.073))
 const metal=rustic?0x704127:modern?0x313b3b:0x55382d
 let paint=v.paint??pick(meal?spices:timber?stone:urban,rd(11))
 if(/红旗连锁/.test(title))paint=0xb22221
 else if(/舞东风/.test(title))paint=0xdb4823
 else if(/星巴克/.test(title))paint=0x254637
 else if(/工商银行|建设银行|中国银行|交通银行/.test(title))paint=0xe2e0d9
 else if(use==='pharmacy')paint=0x176859
 else if(use==='bank')paint=0x3d5770
 else if(use==='post_office'||use==='greengrocer')paint=0x24674a
 else if(use==='bakery'||use==='florist')paint=pick([0xe7d5b0,0xac5a43,0x4c6861],rd(1))
 const signheight=Math.max(.436,Math.min(1.127,H*(corporate?.261:rustic?.187:.23)))
 const top=H-signheight,trim=timber?pick([0x845433,0x965534,0x875234,0x5f4636],rd(9)):pick([0x485357,0x606568,0x30393c,0x787367],rd(44))
 const textcolor=v.ink??(paint===0xe2e0d9||paint===0xe7d5b0||paint===0xc7b99f?0x563637:timber?0xffe2ac:meal&&rd(28)<.35?0xffce62:white)
 const thickness=corporate?.464:timber?.363:.409
 const highSign=b+H-.5*signheight
 const label=title||v.caption||tags[use]||''
 const raised=rustic&&w>4&&label.length<8
 const frame=raised?Math.min(W*.727,Math.max(1.913,label.length*.628+.41)):W-.045
 const inner=metal
 // A built shop base conceals the ground-floor shader aperture, with cap,
 // sides, glazed entrance, and a shadowed return to the upper facade.
 at(x,b+H*.41,.119,W,H*1.164,.245,inner,16)
 at(x,b-.113,.245,W,.558,.56,0x65625b,16)
 const extension=Math.max(.01,b-Math.min(ground.left,ground.right))
 if(extension>.204)at(x,b-.05-extension*.51,.163,W-.009,extension+.372,.387,0x625f57,16)
 at(x,b+top-.068,.161,W,.125,.46,trim,23)
 if(raised)at(x,highSign,.169,W,signheight+.041,.43,trim,32)
 const offset=raised?.497:thickness
 at(x,highSign,offset-.079,frame,signheight,.177,paint,raised?32:29)
 if(near){
  at(x,highSign-signheight*.49,offset-.047,frame+.014,.042,.178,metal)
  at(x,highSign+signheight*.48,offset-.032,frame+.043,.062,.193,trim,23)
  if(modern)at(x,highSign+signheight*.415,offset+.017,frame-.087,.019,.025,ivory,1)
 }
 if(label){
  ps?.(x,highSign,offset+.013,label,frame*(raised?.868:.832),signheight*(title?.614:.57),textcolor,paint===0xe2e0d9?.093:timber?.702:.986,near?.037:.013,timber||meal&&rd(18)>.28,label.length<6?.17:.061,false,1.17)
 }else if(generic&&near&&!screen){
  // Unidentified businesses get patterned backlit panels without text.
  const L=2+Math.floor(3*rd(85))
  for(let a=-L;a<=L;a++)at(x+a*.173,highSign,offset+.021,.087,signheight*(.25+.29*Math.cos(a*.553)),.061,0xc3baa5,rd(17)>.45?1:0)
 }
 for(const s of [-1,1])at(x+s*(W*.5-.098),b+top*.421,.198,.197,top*1.159,.438,trim,modern?23:32)
 if(near&&!roll)ps?.lamp?.(x,b+1.591,.378,W,timber?0:corporate?2:1,corporate?.397:generic?.229:.335)
 if(!near){
  at(x,b+top*.527,.284,W-.297,top-.071,.091,roll?0x9a9b97:0x46585a,roll?33:26)
  return
 }
 if(roll){
  at(x,b+top*.51,.29,W-.376,top-.129,.159,0x939785,33)
  at(x,b+.174,.352,W-.343,.105,.123,0x34393a,23)
  if(close)at(x,b+.911,.374,.39,.049,.12,0xc5c4b8,23)
  return
 }
 const gate=Math.min(W*.49,timber?1.162:corporate?1.887:1.591)
 const storeKind=use==='bakery'?39:fresh||use==='pharmacy'||use==='books'?31:timber||meal?34:30
 const room=[x-W*.5+.117,b,W-.234,top]
 const left=-W*.5+.175,right=W*.5-.175
 const delta=rd(3)<.38?0:(rd(6)>.55?-1:1)*(W*.5-gate*.5-.25)
 const wide=gate>1.445
 for(let k=0;k<(wide?2:1);k++){
  const part=wide?gate/2:gate,s=wide?(k===0?-1:1):delta>0?-1:1
  const t=x+delta+(wide?s*part/2:0)
  pane(.9,at,t,b+.129,.276,part,top-.212,timber,z0,close,storeKind,room)
  if(close){
   at(t,b+.263,.336,part-.061,.241,.083,metal,23)
   const xx=t-s*(part/2-.156)
   at(xx,b+1.211,.432,.036,timber?.516:.746,.057,0xd1c3a0,23)
   for(const y of [1.082,1.353])at(xx,b+y,.376,.047,.054,.127,0xbdb292,23)
  }
 }
 for(const [l,r] of [[left,delta-gate/2],[delta+gate/2,right]]){
  const t=x+.5*(l+r),w=r-l
  if(w<.219)continue
  const open=takeout&&w>1.978
  const sill=open?.917:timber?.691:rd(18)<.56?.238:.446
  at(t,b+sill*.5,.294,w,sill,.172,trim,timber?32:16)
  if(open&&close){
   at(t,b+.5*(top+sill)-.013,.26,w,top-sill-.039,.065,0x445552,storeKind,0,0,[t-.5*w-room[0],sill,room[2],room[3]])
   const cap=top-sill
   for(const side of [-1,1]){
    at(t+side*(w*.5-.029),b+sill+cap*.5,.322,.074,cap,.144,metal,32)
    at(t+side*(w*.5-.039),b+sill*.5,.395,.081,sill,.108,metal,32)
   }
   at(t,b+top-.267,.331,w,.469,.132,metal,32)
   at(t,b+top-.227,.397,w-.152,.252,.063,rd(317)>.537?0x8c2e1d:0x533a26,29)
   const count=Math.max(4,Math.floor(w/.399))
   for(let l=1;l<count;l++)at(t+w*(l/count-.5),b+top-.267,.418,.038,.46,.086,trim,32)
   at(t,b+sill+.043,.529,w+.03,.11,.639,0xb8b9ad,23)
   // Counter hardware and service crockery
   const s=delta<0?1:-1
   if(w>1.752){
    const p=t+s*(w*.5-.407)
    at(p,b+sill+.293,.548,.61,.396,.373,0x59676a,23)
    at(p,b+sill+.327,.745,.528,.246,.034,0x354144,17)
    at(p,b+sill+.478,.576,.623,.039,.464,0xddcca8,23)
    for(let k=-1;k<=1;k++)at(p-s*(.514+k*.154),b+sill+.203,.589,.102,.203,.107,k?0x942c21:0x443d31,27)
   }
   for(let k=0;k<6;k++)at(t-s*(w*.5-.312),b+sill+.129+.037*k,.626,.259,.053,.23,ivory)
  }else pane(rd(15),at,t,b+sill,.262,w,top-sill-.046,timber,0x324746,close,storeKind,room)
  if(close){
   at(t,b+sill-.031,.394,w+.034,.077,.221,trim,23)
   if(latticed&&w>.769){
    const small=Math.max(2,Math.round(w/.251)),high=.221*Math.min(top-sill,1.91)
    const area=b+top-.027-high
    if(high>.179){
     at(t,area,.36,w,.046,.061,metal,32)
     at(t,area+.09,.369,w,.022,.058,trim,32)
     for(let k=0;k<small;k++){
      let o=t+w*((k+.5)/small-.5)
      at(o,area+high*.5,.373,.024,high,.043,trim,32)
      if(k%2)at(o,area+high*.697,.384,w/small*1.947,.022,.047,trim)
     }
    }
   }
   if(timber&&w>.71){
    const bays=Math.max(2,Math.round(w/.58))
    for(let i=0;i<=bays;i++)at(t+w*(i/bays-.5),b+sill*.55,.387,.058,sill-.151,.067,metal,32)
   }
  }
 }
 if(!close)return
 const apron=Math.min(1.57,clearance-.18)
 if(apron>.635){
  const l=Math.min(.95,apron-.101)
  const step=steps(h,e,at,x+delta,b+.118,gate+.194,.131,l+.071,0xbdb6a7)
  if(step)at(x+delta,b+.134,(.231+step.front)*.5,gate-.03,.027,Math.max(.088,step.front-.267),rd(42)>.48?0x713d2d:0x3e4340,27)
 }
 // Projecting shallow rain hoods, timber cills, lamplit soffits.
 let roof=.0
 if(apron>.83&&(v.shade??(timber||fresh||rd(93)>.741||meal))&&top>2.123){
  const reach=Math.min(apron,1.061+.402*rd(22)),drop=timber?.156:.208
  roof=reach
  const paint2=v.shadeColour??(timber?pick([0x8b3c2d,0xbca586,0x50614c],rd(74)):pick(canvas,rd(23)))
  at(x,b+top-.042,reach*.511,W+.024,.056,reach+.137,paint2,timber?25:38,0,-drop)
  at(x,b+top-.122-drop*.5,reach+.067,W+.024,.147,.042,paint2,timber?25:38)
  at(x,b+top-.16,.617,W-.286,.043,.041,ivory,1)
  for(const s of [-1,1])at(x+s*(W*.5-.216),b+top-.219,.5*(.299+reach),.042,.048,reach-.271,metal,23,0,.163)
 }
 const side=delta<=0?1:-1
 if((meal||use==='tea')&&roof>.75&&top>2.21&&prop&&rd(47)>.19){
  const pair=rd(57)<.648
  const scale=Math.min(.972,(top-1.7)/.897)
  for(const s of pair?[-1,1]:[side]){
   const t=x+s*(W*.5-.407)
   if(Math.abs(t-x-delta)<gate*.5+.2&&top<2.782)continue
   prop(t,b+top-.137,roof-.101,'crimson',scale)
  }
 }
 if(use==='pharmacy'&&apron>.895){
  const offset=x+side*(W*.5-.269),z=Math.min(1.166,apron-.073)
  const size=Math.min(.556,z-.302),midY=highSign-.033
  at(offset,midY+.2,z*.551,.062,.064,z-.14,iron,23)
  for(const d of [-1,1]){
   const q=offset+d*.056,depth=z-.083
   at(q,midY,depth,.099,size*.298,size,0x15986c,5)
   at(q+d*.001,midY,depth,.101,size,size*.29,0x15986c,5)
  }
 }
 if(timber&&W>4.75&&apron>1.23){
  const u=x+(delta<=0?1:-1)*(W*.5-.838)
  const foot=sampleWall(h,e,u,.889,b-.08)
  planter(at,u,foot-.021,.877,1.133,.442,0x65594e,rd,prop)
 }else if(fresh&&W>4.334&&apron>1.23&&rndCrate(use)){
  const u=x+(delta<=0?1:-1)*(W*.5-.958)
  for(let j=0;j<2;j++){
   const z=b+.183+j*.33,xx=u+.094*j
   at(xx,z,.773,1.265,.297,.612,j?0x627556:0x495e50,27)
   for(let a=0;a<6;a++)at(xx+(a-2.5)*.18,z+.201,.789,.19,.158,.357,rd(j,a)<.4?0xb34827:0xca8c3a,35)
  }
 }
 if(!generic&&prop&&apron>.961){
  const plant=(o,z,key,s,rot)=>prop(o,sampleWall(h,e,o,z),z,key,s,rot)
  const plantRoom=clearance>1.643&&Math.abs(ground.grade)<.319
  if(plantRoom&&W>4.211&&(rd(45)>.384||use==='florist'||timber)&&!rndCrate(use)){
   const o=x+delta+side*(gate*.5+.54)
   if(Math.abs(o-x)<W*.5-.413&&(Math.abs(o-x-side*(W*.5-.838))>1.115||!timber)){
    plant(o,.869,rd(56)<.53?'jade':'terracotta',.744+.297*rd(202),rd(109)*.5)
   }
  }
  if((meal||use==='cafe'||use==='bar'||use==='tea')&&plantRoom&&W>4.97){
   const q=x+side*(W*.5-1.139)
   const a=clearance>2.783&&rd(49)>.52&&Math.abs(q-x-delta)>1.786
   if(a){
    const d=1.874
    plant(q,d,'teatable',.873,rd(314)*Math.PI)
    for(let i of [-1,1])plant(q+i*.659,d+.105,'chair',.922,i*(1.74+rd(31,i)*.281))
   }else if(clearance>2.27){
    plant(q,1.493,'chalk',.916+rd(49)*.212,side*(.076+rd(51)*.408))
   }
  }
  if(!meal&&!corporate&&plantRoom&&W>3.772&&rd(46)<.38&&use!=='cafe'){
   const o=x+side*(W*.5-.47)
   plant(o,.883,'jade',.89+rd(23)*.24,rd(117)*1.17)
   plant(o-side*.486,.833,'terracotta',.734,rd(12)*2.)
  }
 }
}
const rndCrate=use=>use==='greengrocer'||use==='fruit'||use==='supermarket'
export function storefront(h,e,j,lod,at,eye,mark,explicit=null){
 if(lod<2||h.top-h.foot<2.63||h.foot>h.base+.174||e.len<2.213)return
 const slots=explicit||runsFor(h,e,j)
 if(!slots.length)return
 const fd=Math.min(Math.max(2.7,(h.top-h.base)/Math.max(1,h.floors)),h.top-h.base)
 const stamp=mark&&((o,y,t,...rest)=>mark(e.sx+e.ux*o-e.uz*t,y,e.sz+e.uz*o+e.ux*t,e.ux,e.uz,...rest))
 if(mark?.prop)stamp.prop=mountAlong(e,mark)
 if(mark?.lamp)stamp.lamp=(o,y,t,w,k,lux)=>mark.lamp(e.sx+e.ux*o-e.uz*t,y,e.sz+e.uz*o+e.ux*t,w,e.ux,e.uz,k,lux)
 for(const v of slots){
  const m=v.x,d=eye?Math.hypot(eye.x-e.sx-m*e.ux,eye.z-e.sz-m*e.uz,eye.y-h.base-2):0
  const near=lod>2&&d<192,close=lod>3&&d<91
  if(v.use==='entry')portal(v,h,e,at,stamp,near,close,fd,j)
  else bay(v,h,e,at,stamp,near,close,fd,j)
 }
}
