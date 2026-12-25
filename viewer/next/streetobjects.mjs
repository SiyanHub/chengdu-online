// Street reconstruction, metres. Called by the renderer and editable export.
export function prop(x,y,z,theta,id,u,w,r,detail,box,ramp){
 const co=Math.cos(theta),si=Math.sin(theta);
 function place(f,h,s,l,v,d,col,lit=0,slope=0){
  if(Math.abs(slope)>.013&&ramp)ramp(x+f*co-s*si,y+h,z+f*si+s*co,co,si,l,v,d,col,lit,slope);
  else box(x+f*co-s*si,y+h,z+f*si+s*co,co,si,l,v,d,col,lit)
 }
 const zinc=0x979c9c,steel=0x686e6d,dark=0x303740,ivory=0xe3ded0,wood=0x9d7351,navy=0x27617a,blue=0x1c638e,red=0xcb4723;
 if(id===4||id===13){
  const h=id===13?6.6:r>7?11.2:r>5?9.25:7.4,sign=w>0?-1:1;
  place(0,h*.5,0,.112,h,.112,zinc);
  if(detail>0){
   place(0,.284,0,.258,.569,.258,steel);
   place(0,h+.009,.966*sign,.093,.123,2.,zinc);
   place(0,h+.07,1.84*sign,.353,.146,.841,steel);
   place(0,h-.036,1.86*sign,.314,.119,.744,0xffdda1,4)
  }else place(0,h,.75*sign,.252,.146,1.56,0xffdda1,1)
 }else if(id===5){
  const h=r===10?.76:.82;
  place(0,.19,0,w,.55,.25,0x999b95,0,u);
  place(0,h,0,w,.124,.131,steel,0,u);
  if(detail){
   let m=Math.max(1,Math.round(w/3.55));
   for(let i=0;i<m;i++){let f=i/m-.5;place(f*w,.524+f*u,0,.16,.63,.181,zinc)}
  }
 }else if(id===6){
  const length=Math.min(3.1,Math.max(.69,w*.176));
  place(0,-1.176,0,length+.365,.79,w*.928,0x9e9c8f);
  let n=w>12?2:1;
  for(let i=0;i<n;i++){
   const side=n===1?0:w*(i-.5)*.495;
   place(0,-u*.5-.65,side,length,Math.max(.5,u-1.1),length*.9,0xacaba0);
   if(detail)place(0,-1.63,side,length+.18,.54,length+.96,0xbcb8a6)
  }
 }else if(id===7){
  place(0,3.915,2.55,.14,7.83,.14,zinc);
  place(0,6.705,1.021,.158,.128,3.8,steel);
  if(detail)place(0,6.231,.127,.166,.998,.136,steel)
 }else if(id===11){
  place(0,3.12,0,.174,6.24,.174,steel);
  const k=Math.min(6.,Math.max(1.41,w*.366));
  place(0,6.08,-.5*k,.126,.153,k+.22,steel);
  for(const j of [0,-k+.33]){
   place(0,5.256,j,.287,1.44,.466,dark);
   for(let a=0;a<3;a++){
    const active=(u<.542?0:2)===a;
    place(-.165,5.659-.408*a,j,.078,.292,.293,active?[0xef3a15,0xF6CC52,0x2aed97][a]:0x253432,active?(a===2?5:3):0)
   }
  }
  if(detail){place(0,2.11,-.334,.266,.748,.362,dark);place(0,2.26,-.538,.182,.184,.043,red,3)}
 }else if(id===12||id===19){
  const c=id===12?navy:steel;
  place(0,2.859,0,6.6,.159,2.13,c);place(0,2.703,-.917,6.36,.154,.082,ivory,2);
  for(let a of [-2.945,0,2.945])place(a,1.41,.575,.143,2.821,.133,steel);
  place(0,1.479,.832,5.97,2.09,.091,0x54757a);
  place(0,.516,.226,4.675,.114,.526,wood);
  if(detail){
   for(let a of [-1.85,1.85]){
    place(a,.252,.247,.121,.497,.393,steel);
    place(a,1.636,.732,1.873,1.386,.129,0xccd6c9,6);
    place(a,2.182,.666,1.764,.242,.062,c)
   }
   place(-3.713,1.466,-.493,.181,2.942,.181,zinc);
   place(-3.713,1.893,-.493,.844,1.887,.278,blue);
   place(-3.713,1.59,-.667,.623,1.15,.087,ivory,6)
  }
 }else if(id===14){
  place(0,.564,0,1.968,.106,.58,wood);place(0,.754,.274,1.954,.48,.083,wood);
  for(const f of [-.749,.749])place(f,.251,0,.197,.5,.42,dark)
 }else if(id===15){
  place(0,1.251,0,.105,2.5,.104,zinc);place(0,2.582,0,.067,.734,.734,red)
 }else if(id===16){
  place(0,.44,0,.153,.88,.155,dark);place(0,.714,0,.158,.101,.16,0xeacc41)
 }else if(id===17){
  place(0,1.407,0,1.18,2.826,.388,navy);
  place(0,2.548,0,1.065,.679,.406,ivory,2);
  place(0,2.571,0,.502,.429,.437,blue);
  place(0,.147,0,1.228,.297,.456,steel)
 }else if(id===18){
  place(0,.487,0,.742,.975,.519,0x4d5f5b);place(0,1.033,0,.799,.104,.542,dark)
 }else if(id===20){
  for(let a=-2;a<2.8;a+=.8){
   place(a,.31,0,.066,.631,.079,steel);place(a,.648,0,.401,.064,.092,zinc)
  }
 }else if(id===21||id===22){
  for(const s of [-1,1])place(0,.675,s*1.978,.387,1.366,.33,steel);
  place(0,1.068,0,.091,.14,3.931,ivory);
  for(let s=-1.69;s<2;s+=.63)place(0,1.068,s,.116,.162,.244,red)
 }else if(id===23){
  place(0,5.871,0,.098,11.758,.099,zinc);
  place(0,.234,0,1.05,.49,1.05,steel)
 }
}
