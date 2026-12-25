// A local, full-scale fleet. X is forward, Y up and Z right. Geometry is original.
import * as T from 'three';
export const paints=[0xf0efeb,0xdeddd8,0xe5e5df,0xdfddd6,0xe3e2db,0x282d32,0x19222c,0x282622,0x303235,0x868d8d,0x788083,0x4b5760,0x2c3b52,0xf5f2eb,0xccd8da,0x942d22,0xcd4526,0x388489,0x333943,0x376d57,0xf0e6d1,0x376253];
export const paint=(kind,u)=>kind===2?(u>.63?0x43a671:u>.22?0x308689:0x3577a3):kind===3?(u>.52?0xdddfdd:u>.2?0x758aa1:0x426490):paints[Math.floor(u*paints.length)%paints.length];
// The simulated traffic, the parking lots and the controlled car share this
// dimensional variation and paint code. Taking a car never changes its size.
export const modelOf=(kind,u)=>kind===1&&Math.sin(u*439)>.51?8:kind
export const carLengthScale=u=>.929+.112*((u*9.845)%1)
export const carWidthScale=a=>a*.54+.45
export function vehicle(kind,detailed=false){
 const pts=[],attrs=[],lights=[],accent=[],car=kind===1||kind===8,van=kind===8,bus=kind===2,truck=kind===3;
 const base=0xfdfdfd,tyre=0x17191a,metal=0x939999,glass=0x293d48,back=0x263945,grey=0x424848,milk=0xf5f0d9,red=0xc82010;
 const colors=new Map;
 function tri(a,b,c,k,L=0){
  pts.push(...a,...b,...c);
  if(!colors.has(k))colors.set(k,new T.Color(k).toArray());
  let col=colors.get(k);
  attrs.push(...col,...col,...col);lights.push(L,L,L);const on=k===base?1:0;accent.push(on,on,on)
 }
 function q(a,b,c,d,k,l=0){tri(a,b,c,k,l);tri(a,c,d,k,l)}
 function box(x,y,z,w,h,d,k,lit=0){
  let p=[];for(let s of [-1,1])for(let [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]])p.push([x+a*w*.5,y+b*h*.5,z+s*d*.5]);
  for(let i=0;i<4;i++){let j=(i+1)%4;q(p[i],p[j],p[j+4],p[i+4],k,lit)}
  q(p[4],p[5],p[6],p[7],k,lit);q(p[0],p[3],p[2],p[1],k,lit)
 }
 function crossSection(levels,colors,endColors){
  let rings=levels.map(([y,x1,x2,w,inset=.09])=>[[x1+inset,y,-w],[x1,y,-w+inset],[x1,y,w-inset],[x1+inset,y,w],[x2-inset,y,w],[x2,y,w-inset],[x2,y,-w+inset],[x2-inset,y,-w]]);
  for(let i=0;i<rings.length-1;i++){
   const a=rings[i],b=rings[i+1];
   for(let j=0;j<8;j++)q(a[j],a[(j+1)%8],b[(j+1)%8],b[j],(j===1||j===5)?endColors[i]:colors[i],bus&&i===3?4:0)
  }
  const cap=rings.at(-1);for(let i=1;i<7;i++)tri(cap[0],cap[i],cap[i+1],base)
 }
 function wheel(x,z,r,d,side){
  let n=detailed?10:6;
  let center=[x,r,z+side*d*.52];
  function point(i,s,rad){const a=i*Math.PI*2/n;return [x+Math.cos(a)*rad,r+Math.sin(a)*rad,z+d*side*s]}
  for(let i=0;i<n;i++){
   let a=point(i,-.5,r),b=point(i+1,-.5,r),c=point(i+1,.5,r),g=point(i,.5,r);
   q(a,b,c,g,tyre);tri(center,g,c,tyre);
   if(detailed){
    const rim=[x,r,z+side*d*.567];tri(rim,point(i,.556,r*.625),point(i+1,.556,r*.625),i%2?metal:grey)
   }
  }
 }
 if(car){
  const h=van?1.73:1.474;
  crossSection([[.193,-2.103,2.119,.803,.223],[.375,-2.224,2.247,.88,.192],[.795,-2.182,2.228,.922,.152],[.917,-2.087,1.442,.89,.151],[h-.023,van?-1.78:-1.156,.404,van?.793:.71,.138],[h+.048,van?-1.61:-1.092,.218,.669,.102]],[tyre,base,base,glass,base],[grey,base,base,back,base]);
  if(detailed){
   box(2.243,.483,0,.028,.225,.997,tyre);
   box(-2.219,.496,0,.042,.149,.419,0x255e88);box(2.261,.513,0,.035,.131,.42,0x255e88);
   box(-.4,h+.047,0,.74,.039,1.062,glass);box(1.711,.846,0,.371,.036,1.297,base)
  }
  for(const s of [-1,1]){
   if(detailed){
    wheel(-1.409,s*.845,.322,.243,s);wheel(1.376,s*.845,.322,.243,s);
    box(.817,.972,s*.935,.213,.138,.234,base);
    box(.734,.954,s*1.017,.064,.102,.142,glass);
    box(-.392,(h+.911)*.5,s*(van?.827:.8),.118,h-.88,van?.134:.199,tyre);
    box(.036,.736,s*.926,.164,.045,.032,metal);box(-1.224,.736,s*.926,.164,.04,.032,metal);
    if(van)box(-.694,h+.09,.565*s,1.828,.056,.048,grey)
   }
   box(2.174,.666,.627*s,.119,.134,.34,milk,1);box(-2.157,.672,.649*s,.138,.151,.313,red,-1)
  }
 }else if(bus){
  crossSection([[.228,-5.44,5.34,1.04,.19],[.402,-5.567,5.479,1.173,.175],[1.18,-5.519,5.457,1.217,.16],[2.64,-5.52,5.431,1.2,.178],[2.876,-5.441,5.35,1.182,.21],[3.066,-5.34,5.188,1.10,.177]],[grey,base,glass,base,milk],[grey,base,glass,grey,milk]);
  box(-.834,3.114,0,3.485,.168,1.535,0xbfbeb9);
  for(const s of [-1,1]){
   if(detailed){
    for(let j=0;j<6;j++)box(-4.05+j*1.584,1.915,s*1.219,.064,1.5,.061,grey);
    wheel(-3.342,s*1.129,.487,.271,s);wheel(3.121,s*1.129,.487,.267,s);
    box(5.266,2.207,s*1.31,.158,.443,.168,tyre)
   }
   box(0,1.089,s*1.219,10.563,.112,.013,milk);
   box(5.478,.728,s*.89,.059,.148,.348,milk,1);box(-5.545,.752,.893*s,.069,.3,.246,red,-1)
  }
  for(let x of [4.39,-.792])box(x,1.394,1.233,1.187,2.344,.08,glass);
  box(5.419,2.63,0,.11,.211,1.29,0xd4812c,4);
 }else{
  box(0,.734,0,7.41,.379,1.979,tyre);
  box(-1.091,1.98,0,5.42,2.37,2.31,0xdad4c7);box(2.741,1.13,0,2.042,1.17,2.227,base);
  box(2.632,2.106,0,1.925,.858,2.145,glass);box(2.527,2.608,0,2.012,.272,2.273,base);
  for(const s of [-1,1]){
   if(detailed){
    wheel(2.669,s*1.055,.51,.3,s);wheel(-2.683,s*1.089,.51,.3,s);
    for(let i=0;i<10;i++)box(-3.56+.536*i,2.017,s*1.168,.055,2.183,.053,0xbab7af)
   }
   box(3.763,.726,.834*s,.048,.194,.316,milk,1);box(-3.826,.85,s*.854,.091,.195,.316,red,-1)
  }
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(pts,3));
 g.setAttribute('color',new T.Float32BufferAttribute(attrs,3));g.setAttribute('emission',new T.Float32BufferAttribute(lights,1));g.setAttribute('accent',new T.Float32BufferAttribute(accent,1));
 g.computeVertexNormals();g.computeBoundingSphere();
 return g
}
