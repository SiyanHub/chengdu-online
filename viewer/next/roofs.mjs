/* Meter-based roof layouts. Descriptive, deterministic additions to a surveyed or
   inferred shell. Position in a basis parallel to the longest wall. Clearance
   uses the full set of rings, including holes and disjoint floor plates.
   No equipment location is claimed to be measured. */
const C={
  dark:0x515759,ink:0x3d4547,duct:0x858c89,al:0xb1b5b1,zinc:0x9a9f9d,white:0xd8d7cc,marble:0xc2b8a6,
  tan:0xb59f88,curb:0x85847d,soot:0x444845,brick:0x967663,blue:0x668394,sky:0x527285,
  solar:0x294449,plant:0x405a39,green:0x56744a,wood:0x835e43,decal:0xb83621
};
export const TAG={ac:11,hvac:12,louvre:13,solar:14,skylight:15,cladding:16,flue:17,stair:18,glass:19,grille:20,green:21,deck:22,metal:23,screen:24,shade:25,shop:26,crate:27,arch:28,sign:29};
export function variant(id){
 let seed=2166136261;
 for(let i=0;i<id.length;i++)seed=Math.imul(seed^id.charCodeAt(i),16777619);
 return (a,b=0,c=0)=>{
  let z=seed^Math.imul(a|0,0x9e3779b9)^Math.imul(b|0,0x6a09e667)^Math.imul(c|0,0x85ebca77);
  z=Math.imul(z^z>>>16,0x7feb352d);z=Math.imul(z^z>>>15,0x846ca68b);
  return ((z^z>>>16)>>>0)/4294967296
 }
}
function axes(h){
 const {ux,uz}=h.main,x0=h.x,z0=h.z;
 const corners=[],segments=[];let a=1e9,b=a,u=-a,v=-b;
 for(const e of h.edge){
  const x=e.sx-x0,z=e.sz-z0;
  const X=x*ux+z*uz,Y=z*ux-x*uz;
  const dx=(e.ux*ux+e.uz*uz)*e.len,dy=(e.uz*ux-e.ux*uz)*e.len;
  segments.push([X,Y,dx,dy,Math.abs(dx),Math.abs(dy)]);
  a=Math.min(a,X);u=Math.max(u,X);b=Math.min(b,Y);v=Math.max(v,Y);
 }
 // Convert taller, attached parts to exclusion polygons. Their roofs have a
 // separate, higher plate, so a stair shaft need not go through another tower.
 const overlap=[];
 for(const o of h.above||[]){
  const rows=[];
  for(const e of o.edge){
   const x=e.sx-x0,z=e.sz-z0;
   const dx=(e.ux*ux+e.uz*uz)*e.len,dy=(e.uz*ux-e.ux*uz)*e.len;
   rows.push([x*ux+z*uz,z*ux-x*uz,dx,dy,Math.abs(dx),Math.abs(dy)])
  }
  overlap.push(rows)
 }
 // Adjacent edges must agree exactly at a shared vertex. Repeated addition of a
 // projected direction and an origin can put a ray through that vertex twice.
 for(const ring of [segments,...overlap])for(const e of ring){
  const q=a=>Math.round(a*1e6)*.000001
  const x2=q(e[0]+e[2]),y2=q(e[1]+e[3])
  e[0]=q(e[0]);e[1]=q(e[1])
  e[2]=x2-e[0];e[3]=y2-e[1]
  e[4]=Math.abs(e[2]);e[5]=Math.abs(e[3]);e[6]=y2
 }
 function hit(lines,x,y,w,d,desired){
  // Center point containment plus exact separating-axis test on every segment.
  let inside=false;
  for(let k=0;k<lines.length;k++){
   let e=lines[k],X=e[0]-x,Y=e[1]-y,dx=e[2],dy=e[3];
   if((e[1]>y)!==(e[6]>y)&&((X*dy>Y*dx)===(dy>0)))inside=!inside;
   if(Math.abs(2*X+dx)>=2*w+e[4]||Math.abs(2*Y+dy)>=2*d+e[5])continue;
   if(Math.abs(X*dy-Y*dx)<w*e[5]+d*e[4]+.0001)return false
  }
  return inside===desired
 }
 function contained(x,y,W,D,pad=.2){
  const w=W*.5+pad,d=D*.5+pad;
  if(x-w<a||x+w>u||y-d<b||y+d>v)return false;
  if(!hit(segments,x,y,w,d,true))return false;
  for(const other of overlap)if(!hit(other,x,y,w,d,false))return false;
  return true
 }
 return {a,b,u,v,w:u-a,d:v-b,contained}
}
export function fit(h,rect,pad=.2){return axes(h).contained(...rect,pad)}
export function plan(h){
 if(h.layout!==undefined)return h.layout;
 const X=axes(h),r=variant(h.id),seed=h.seed;
 const {a,b,w,d,contained}=X,area=h.area;
 let out=h.layout=[];
 if(h.pitch||h.mode===6||area<34||w<3||d<3||h.height<3.4)return out;
 const apartment=h.mode===3,walk=h.mode===2,home=walk||apartment,office=h.mode===4,shed=h.mode===5,tiny=h.mode===1;
 const spacing=office?46.2:apartment?30.8:walk?21.7:32.3;
 const tall=office||h.height>47;
 const occupied=[];
 const reserve=(kind,x,y,W,D,key,k=.24)=>{
  if(W<.24||D<.24||!contained(x,y,W,D,k))return false;
  for(const o of occupied)if(2*Math.abs(o.x-x)<o.w+W+.55&&2*Math.abs(o.y-y)<o.d+D+.55)return false;
  let o={kind,x,y,w:W,d:D,key};
  occupied.push(o);out.push(o);
  return true
 };
 // Align circulation cores on strips. Long floor plates get more than one stair.
 const cw=Math.min(.57*w,office?9.7:apartment?7.32:walk?5.13:tiny?3.34:5.94);
 const cd=Math.min(.46*d,office?7.29:apartment?5.36:walk?3.96:tiny?2.21:4.616);
 const planned=!shed&&(!tiny||area>90&&r(1)<.624)&&area>53&&h.height>5.01;
 const nx=Math.min(office?3:6,Math.max(1,Math.round(w/spacing))),ny=Math.min(office?2:3,Math.max(1,Math.floor(d/(office?56:38))));
 if(planned){
  for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){
   const ind=i*7+j,side=(seed+i)%2?1:-1;
   const bx=a+(i+.5+.055*(r(0,ind)-.5))*w/nx;
   const by=b+(j+.5+.205*(r(3)-.5))*d/ny;
   for(const [f,g] of [[0,0],[0,.225],[0,-.225],[.231,0],[-.231,0],[.222,.222],[-.222,-.222],[.218,-.218],[-.218,.218]]){
    const xx=bx+f*side*w/nx,yy=by+g*d/ny;
    if(reserve('access',xx,yy,cw,cd,ind,.474))break
   }
  }
  if(!out.length&&area>75){
   const m=Math.min(h.edge.length>49?4:10,Math.max(3,Math.round(w/6.232)));
   const n=Math.min(6,Math.max(3,Math.round(d/6.628)));
   outer:for(let j=0;j<n;j++)for(let i=0;i<m;i++){
    if(reserve('access',a+w*(i+.5)/m,b+d*(j+.5)/n,Math.max(2.25,cw*.73),Math.max(1.97,cd*.725),71,.37))break outer
   }
  }
 }
 if(area<45)return out;
 const cores=out.slice();
 // Branches and two trunk lines emerge near the core. Bounds checked, then
 // reserve their entire run before fitting condensers or flues elsewhere.
 for(const c of cores){
  const side=r(35,c.key)<.5?1:-1;
  const L=Math.min((w/nx-c.w-2)*.367,office?9.76:5.98);
  if(L>1.96)for(const sign of [side,-side]){
   let xx=c.x+sign*(.5*(L+c.w)+.346);
   if((office||apartment)&&reserve('machine',xx,c.y,L,Math.min(c.d,3.54),51+c.key+(sign+1)*11))continue;
   if((walk||home||tall||r(5,c.key)<.744)&&reserve('duct',xx,c.y,L,.75,21+c.key+(sign+1)*11))continue
  }
  if(!tiny&&c.d>2.5){
   for(const sign of [side,-side]){
    const Y=c.y+sign*(c.d*.5+1.445);
    if(reserve(office?'machine':walk&&r(4,c.key)<.36?'tank':'vent',c.x,Y,c.w*.845,2.19,28+c.key))break
   }
  }
 }
 // Fill the remaining space with type-specific banks. Keep unroofed areas free.
 const px=Math.min(h.edge.length>52?8:16,Math.max(1,Math.floor(w/(shed?8.5:6.322))));
 const py=Math.min(h.edge.length>52?6:11,Math.max(1,Math.floor(d/(shed?6.91:4.95))));
 const cover=Math.max(1,Math.min(64,Math.floor(area/(shed?143:office?179:tiny?121:158)*(.66+r(56)*.86)-cores.length*(office?2.3:.95))));
 let left=cover;
 const primaryRows=Math.min(py,Math.max(1,Math.round(py*(.235+.242*r(669)))));
 const firstSlab=Math.floor((py-primaryRows+1)*r(673));
 const light=seed%8;
 const skylight=shed&&r(6)>.21;
 const green=!shed&&!office&&light<3;
 const panels=(shed&&light<3)||walk&&r(6)<.241||tiny&&r(7)<.234||(!home&&h.mode!==8&&light===0);
 outer:for(let i=0;i<px;i++)for(let m=0;m<py;m++){
  const j=(i+seed)%2?m:py-1-m;
  let xx=a+(i+.5)*w/px,yy=b+(j+.5)*d/py,key=500+23*i+j;
  const u=r(11,i,j);
  if((u>.811||!shed&&j<firstSlab&&u>.352||!shed&&j>=firstSlab+primaryRows&&u>.293)&&px*py>5)continue;
  let W=Math.min(w/px-.891,6.46),D=Math.min(d/py-1,3.57);
  if(W<2.1||D<1.65)continue;
  let k;
  if(shed)k=panels?'solar':skylight?'lightwell':'vent';
  else if(office)k=(j<firstSlab||j>=firstSlab+primaryRows)?(seed%3===0?'beds':u<.166?'duct':'lightwell'):u<.621?'machine':u<.72?'duct':'vent';
  else if(tiny)k=u<.46?'flue':panels?'solar':u<.49?'tank':'vent';
  else if(green&&(j===0||j===py-1)&&(u<.533||r(32,j)<.239))k=u<.097&&px>=4?'pergola':'beds';
  else if(panels&&u>.325)k='solar';
  else if(walk||apartment)k=u<.328?'flue':u<.518?'vent':u<.63&&walk?'tank':u<.739?'duct':u<.774?'lightwell':apartment?'machine':'flue';
  else k=u<.38?'vent':u<.53?'duct':u<.661?'lightwell':u<.736?'flue':'machine';
  switch(k){
   case 'flue':W=1.19;D=1.108;break;
   case 'vent':W=Math.min(W,4.29);D=Math.min(D,1.91);break;
   case 'tank':W=Math.min(W,2.796);D=1.842;break;
   case 'duct':D=.67;break;
   case 'beds':D=Math.min(2.24,D);break;
   case 'solar':D=Math.min(2.606,D);break;
   case 'machine':W=Math.min(5.43,W);D=Math.min(2.982,D);break;
   case 'lightwell':D=Math.min(1.83,D);break;
  }
  if(reserve(k,xx,yy,W,D,key)&&--left<=0)break outer
 }
 return out
}

export function roofDetail(h,lod,put,viewer){
 const {x,z,main,top,edge,pitch,seed,area,mode,height}=h;
 // Only features that are visible from the street are needed when below the cap.
 const below=viewer&&viewer.y<top-1.25;
 const r=h.random||(h.random=variant(h.id));
 if(pitch){
  // Geometry matches the six roof triangles generated in roofgen.py.
  if(pitch<4&&edge.length===4&&h.rise>.17&&lod>0){
   const sides=[0,1,2,3].map(i=>edge[(i+edge.indexOf(main))%4]);
   const [a,b,c,d]=sides;
   const x0=(a.sx+d.sx)*.5,z0=(a.sz+d.sz)*.5,x1=(b.sx+c.sx)*.5,z1=(b.sz+c.sz)*.5;
   const length=Math.hypot(x1-x0,z1-z0);
   const end=pitch===1?Math.min(.43,.39*(d.len+b.len)*.5/length):0.;
   const u=(x1-x0)/length,v=(z1-z0)/length;
   const old=mode===6,roofY=top+h.rise;
   const ridge=old?.388:pitch===3?.226:.197;
   const clay=old?0x3f4343:pitch===3?0x7a9197:seed%3===0?0x6a6158:0x595b5a;
   put((x0+x1)/2,roofY+.037,(z0+z1)/2,u,v,length*(1-2*end)+.287,ridge*.65,ridge,clay,23);
   // Individual party walls under the raised tile caps of the village's attached homes.
   if(h.form===18&&pitch===2){
    const units=Math.max(1,Math.round(h.longest/10.78))
    for(let i=0;i<=units;i++){
     const f=i/units,hx=x0+f*(x1-x0),hz=z0+f*(z1-z0)
     for(const [s,t] of [[a,b],[d,c]]){
      const ex=s.sx+f*(t.sx-s.sx),ez=s.sz+f*(t.sz-s.sz),d=Math.hypot(hx-ex,hz-ez)
      const rx=(hx-ex)/d,rz=(hz-ez)/d,midX=(hx+ex)/2,midZ=(hz+ez)/2
      const y=top+h.rise/2+(i&&i<units?.198:.153)
      put(midX,y-.123,midZ,rx,rz,d+.23,.372,.217,0xd9d6cb,16,h.rise*(1+.23/d))
      put(midX-.122*rx,y+.095-.122*h.rise/d,midZ-.122*rz,rx,rz,d+.56,.131,.36,0x41484a,23,h.rise*(1+.56/d))
     }
     put(hx,roofY+.367,hz,u,v,.423,.185,.576,0x484c49,23)
    }
   }
   if(lod>1){
    const startX=x0+end*length*u,startZ=z0+end*length*v,lastX=x1-end*length*u,lastZ=z1-end*length*v;
    for(let k=0;k<4;k++){
     const e=sides[k],right=k===1||k===2;
     const X=right?lastX:startX,Z=right?lastZ:startZ;
     const l=Math.hypot(X-e.sx,Z-e.sz);
     if(l>.6)put((X+e.sx)/2,top+h.rise*.5+.041,(Z+e.sz)/2,(X-e.sx)/l,(Z-e.sz)/l,l+.154,ridge*.541,ridge,clay,23,h.rise)
    }
    // Gutter downpipes and rain head on the eaves.
    for(let k of [0,2]){
     const e=sides[k];
     if(e.len<5.6||lod<3&&!old||mode===1&&h.form>=7)continue;
     put(e.sx+e.ux*e.len/2-e.uz*.341,top-.14,e.sz+e.uz*e.len/2+e.ux*.341,e.ux,e.uz,e.len+.58,.116,.134,C.duct,23);
     for(const end of [.52,e.len-.52]){
      const x=e.sx+e.ux*end-e.uz*.121,z=e.sz+e.uz*end+e.ux*.121;
      put(x,(h.foot+top)*.5-.118,z,e.ux,e.uz,.096,top-h.foot-.06,.101,0x8a8c87,23);
      put(x-e.uz*.119,top-.237,z+e.ux*.119,e.ux,e.uz,.116,.12,.37,C.duct,23)
     }
    }
   }
   if(lod>1&&pitch===3&&area>268&&length>18&&!below){
    // Trapezoidal industrial skylights align to each plane.
    for(const e of [a,c]){
     let count=Math.min(18,Math.max(2,Math.round(e.len/10.5)));
     for(let i=0;i<count;i++){
      const f=(i+.5)/count,xx=e.sx+e.ux*f*e.len,zz=e.sz+e.uz*f*e.len;
      const end=e===a?f:1-f,ex=x0+end*(x1-x0),ez=z0+end*(z1-z0);
      const len=Math.hypot(ex-xx,ez-zz);
      if(len<=3.33)continue;
      put((xx+ex)*.5,top+h.rise*.5+.069,(zz+ez)*.5,(ex-xx)/len,(ez-zz)/len,len*.628,.079,1.432,C.blue,TAG.skylight,h.rise*.628)
     }
    }
   }
  }
  return
 }
 const big=height>43||mode===4;
 const tiny=mode===1;
 if(below&&(lod===0||(!big&&lod===1))||h.mode===6||area<34)return;
 const count=plan(h);
 const {ux,uz}=main;
 let limit=below?Math.min(1,lod):lod;
 if(lod===0&&area<96)return;
 for(const item of count){
  const {x:s,y:t,w,d,kind,key}=item;
  const ox=x+s*ux-uz*t,oz=z+s*uz+ux*t;
  const rand=(n)=>r(key+47,n,8);
  const core=kind==='access';
  if(!core&&(below||limit===0&&(!big||w<2.69)||limit<2&&kind==='flue'))continue;
  // Vertical deltas at the end support pitched sheet and solar surfaces.
  const box=(a,hh,b,W,H,D,c,m=0,delta=0,drop=0)=>put(ox+ux*a-uz*b,top+hh,oz+uz*a+ux*b,ux,uz,W,H,D,c,m,delta,drop);
  const detail=limit>=3,closer=limit>=4;
  switch(kind){
   case 'access':{
    const hue=[0xc4b8a9,0xb6b6ac,0xc5c1b0,0xaba59b,0xc7b9a6,0xb9b0a2][seed%6];
    const H=Math.min(height*.195,tiny?1.77:big?3.29:2.655,w*.715);
    const over=Math.min(.334,d*.127);
    box(0,H*.5,0,w,H,d,hue,TAG.cladding);
    box(0,H+.067,0,w+over,.154,d+over,C.white,TAG.deck);
    if(big&&seed%4!==1){
     let height2=1.01+rand(23)*1.42;
     box(0,H+.142+height2*.5,0,w*.687,height2,d*.643,C.marble,TAG.louvre);
     if(limit>0)box(0,H+.14+height2,0,w*.724,.148,d*.709,C.al,22);
     if(limit>1&&seed%3===0){
      for(const sgn of [-1,1]){
       for(const q of [-1,1])box(sgn*w*.439,H+1.37,q*d*.436,.197,2.553,.219,C.al);
       box(sgn*w*.439,H+2.65,0,.202,.243,d*.974,C.white);
       box(0,H+2.65,sgn*d*.436,w*.97,.243,.202,C.white)
      }
     }
    }
    if(limit>0){
     const f=rand(12)>.5?1:-1;
     box(w*.191*f,Math.min(1.042,H*.43),d*.5+.029,Math.min(.966,w*.33),Math.min(2.082,.861*H),.063,C.dark,13);
     box(-w*.192*f,H*.645,d*.5+.032,w*.322,H*.224,.076,C.al,TAG.louvre);
     if(big&&seed%5!==0){
      const mastHeight=(seed%3===1?3.213:2.141)+rand(53)*2.74;
      const arm=w*.417;
      box(arm,H+mastHeight*.5,0,.064,mastHeight,.072,C.al);
      box(arm,H+mastHeight+.093,0,.176,.182,.172,C.decal,3);
      if(detail){
       for(let j=0;j<3;j++)box(arm,H+mastHeight-.246-j*.431,0,.96-j*.133,.05,.044,C.zinc);
       box(arm,H+.323,0,.256,.52,.24,C.ink)
      }
     }
    }
    if(limit>=2){
     box(0,H-.175,0,w+.138,.085,d+.136,C.zinc);
     box(0,H+.156,0,w-.24,.041,d-.24,C.duct,TAG.deck);
     box(w*.5+.023,H*.645,0,.067,H*.271,d*.552,C.zinc,TAG.louvre);
     box(0,.103,0,w+.219,.201,d+.162,C.curb);
     if(detail){
      for(let e of [-1,1]){
       box(-w*.5-.045,H*.503,.267*e,.065,H+.394,.052,C.duct);
       box(w*.417*e,H*.506,-d*.5-.076,.101,H+.177,.114,C.al)
      }
      for(let f=.231;f<H+.3;f+=.35)box(-w*.5-.086,f,0,.049,.044,.581,C.ink);
      box(.018,H+.213,-d*.404,w*.849,.12,.105,C.al)
     }
    }
    break
   }
   case 'machine':case 'vent':{
    const long=kind==='machine',h0=long?1.545:1.078;
    const b0=.137,H=h0*(.923+.169*rand(3)),W=w-.148,D=d-.148;
    const c=long?C.zinc:C.al;
    if(!limit){box(0,H*.5,0,W,H,D,c,TAG.hvac);break}
    box(0,.086,0,w,.172,d,C.curb,22);
    const n=Math.max(1,Math.round(W/(long?2.213:1.387))),stride=W/n;
    for(let j=0;j<n;j++){
     const a=-W*.5+stride*(.5+j);
     box(a,H*.5+b0,0,stride-.109,H,D,c,TAG.hvac);
     if(limit>=2){
      const rotor=Math.min(stride-.26,D-.19);
      box(a,b0+H+.059,0,rotor,.131,rotor,0x89908f,TAG.hvac);
      if(detail){
       box(a,H+b0+.144,0,rotor*.206,.045,rotor*.206,C.al);
       box(a,H*.52+b0,D*.5+.036,stride*.784,H*.686,.069,C.zinc,TAG.louvre);
       for(let side of [-1,1])box(a+stride*.411*side,H*.5+b0,D*.5+.034,.08,H,.086,C.white)
      }
     }
    }
    if(limit>=2){
     box(0,.271,-D*.5-.045,w,.121,.122,C.ink);
     if(detail)for(let q of [-1,1])box(q*w*.412,.431,-D*.5-.031,.099,.52,.11,C.duct)
    }
    break
   }
   case 'tank':{
    let H=.785;
    box(0,.203,0,w,.399,d,C.duct,TAG.cladding);
    box(0,H,0,w*.794,.82,d*.794,C.al,23);
    box(0,1.249,0,w*.827,.103,d*.838,C.zinc,22);
    if(detail)for(const y of [.517,1.046])box(0,y,0,w*.827,.046,d*.837,C.white,23);
    break
   }
   case 'flue':{
    const H=.606+.703*rand(62);
    box(0,H*.5,0,w*.738,H,d*.738,C.marble,TAG.flue);
    box(0,H-.013,0,w,.127,d,C.al,22);
    if(detail)box(0,.084,0,w,.178,d,C.curb);
    break
   }
   case 'lightwell':{
    box(0,.139,0,w,.28,d,0x6d736f,22);
    box(0,.362,0,w-.175,.18,d-.164,C.blue,TAG.skylight);
    if(detail)for(let x=-w*.5+.173;x<=w*.5-.091;x+=1.512)box(x,.464,0,.069,.094,d-.16,C.al);
    break
   }
   case 'beds':case 'pergola':{
    box(0,.232,0,w,.446,d,mode===2?C.brick:C.curb,TAG.deck);
    if(kind==='pergola'&&limit>=2){
     for(const sign of [-1,1]){
      for(const b of [-1,1])box(.458*w*sign,1.64,.421*d*b,.116,2.44,.132,C.wood);
      box(0,2.804,d*.421*sign,w,.17,.119,C.wood)
     }
     for(let x=-w*.5+.12;x<w*.5;x+=detail?.324:.791)box(x,2.901,0,.128,.169,d,C.wood)
     box(0,.47,0,w-.137,.062,d-.111,C.tan)
    }else{
     box(0,.595,0,w-.132,.381,d-.115,seed%2?C.green:C.plant,TAG.green);
     if(limit>=2)for(let j=.563;j<w-.33;j+=.913){
      const Y=.462+rand(Math.round(10*j))*.77;
      box(-w*.5+j,.566+Y*.403,.091,.741,Y,Math.min(.861,d-.22),rand(Math.floor(j))>.5?C.plant:C.green,TAG.green)
     }
    }
    break
   }
   case 'solar':{
    const north=ux>0?1:-1,delta=.491*north;
    if(detail)for(let sign of [-1,1])box(0,.351-.212*sign*north,d*.404*sign,w-.237,.681-.399*sign*north,.069,C.duct);
    else box(0,.211,0,w*.873,.398,d*.72,C.zinc);
    box(0,.628,0,w,.093,d,C.solar,TAG.solar,0,-delta);
    if(detail){
     for(const sign of [-1,1])box(.491*w*sign,.691,0,.072,.076,d,C.al,0,0,-delta);
     for(let a=1.116;a<w-.267;a+=1.246)box(-w*.5+a,.696,0,.05,.05,d,C.al,0,0,-delta)
    }
    break
   }
   case 'duct':{
    const n=detail?2:1;
    for(let j=0;j<n;j++){
     const y=j?-.17:.112;
     box(0,.362,y,w,.198,.226,C.al,23);
     for(let s of [-1,1])box(w*.47*s,.173,y,.202,.354,.203,C.duct,23)
    }
    if(detail)for(let s of [-1,1])box(w*.267*s,.169,0,.175,.311,d,C.curb);
   }
  }
 }
}
