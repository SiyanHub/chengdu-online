// The archived geometry remains untouched. Fit these joints once while
// decoding a city tile, before computing any spatial or collision caches.
import * as T from 'three'
const {min,max,abs,hypot,round,ceil}=Math

// transport.py generated a 0.364 m floor at the low end of each elevated
// ribbon. The matching ground ribbon can be as low as 0.07 m. Where two
// terminal cross sections actually share the centreline and width, ease
// the final approach into the deck. Do not join different roads or levels.
function joinRamps(geometry){
 const {position,uv,lane}=geometry.attributes
 if(!lane||!uv)return 0
 const P=position.array,U=uv.array,L=lane.array,count=position.count
 const ends=new Map(),decks=new Map()
 let changed=0
 function visit(raised){
  for(let j=0;j<count;j++){
   const flags=L[j*4+1],kind=L[j*4]
   if(kind<3||kind>9||!!(flags&32)!==raised||U[j*2+1]>-1.46)continue
   const width=L[j*4+2]
   const n=raised?2:width>96?7:width>24?3:2
   const last=j+n-1
   if(last>=count||abs(U[last*2+1]+U[j*2+1])>.004||U[last*2]!==U[j*2])continue
   const first=U[j*2]===0
   if(!first&&last+1<count&&U[(last+1)*2]>U[j*2]&&L[4*last+5]===flags)continue
   const other=first?j+n:j-n
   if(other<0||other+n>count||L[other*4+1]!==flags||L[other*4]!==kind)continue
   const a=3*j,b=3*last
   const x=(P[a]+P[b])*.5,z=(P[a+2]+P[b+2])*.5
   const code=round(x*40)*200000+round(z*40)
   if(!raised&&!ends.has(code))continue
   const c=3*other,d=c+3*(n-1)
   const dx=(P[c]+P[d])*.5-x,dz=(P[c+2]+P[d+2])*.5-z
   const len=hypot(dx,dz)
   if(len<3.6||len>14.1)continue
   if(raised){
    const entry={a,b,width,u:dx/len,v:dz/len,y:(P[a+1]+P[b+1])*.5}
    const key=code*256+width
    const prev=decks.get(key)
    // A split on an elevated curve can leave a triangular opening under a
    // tyre: the two end normals differ. Meet at their common bisector only
    // for a pair of equal-width, co-level and nearly aligned sections.
    if(prev&&entry.u*prev.u+entry.v*prev.v<-.87&&abs(entry.y-prev.y)<.04){
     const rev=(P[prev.a]-P[prev.b])*(P[a]-P[b])+(P[prev.a+2]-P[prev.b+2])*(P[a+2]-P[b+2])<0
     for(const [p,q]of [[a,rev?prev.b:prev.a],[b,rev?prev.a:prev.b]]){
      P[p]=P[q]=(P[p]+P[q])*.5
      P[p+2]=P[q+2]=(P[p+2]+P[q+2])*.5
     }
     changed++
    }
    decks.set(key,decks.has(key)?null:entry)
    // Multiple elevated branches at one node are not a single approach.
    if(ends.has(code))ends.set(code,null)
    else ends.set(code,entry)
    continue
   }
   const e=ends.get(code)
   if(!e||e.width!==width||dx*e.u+dz*e.v>-.978*len)continue
   const rise=e.y-(P[a+1]+P[b+1])*.5
   if(rise<.15||rise>.44)continue
   let safe=true
   for(let i=0;i<n;i++){
    if(abs(e.y-P[c+3*i+1])>len*.17||abs(e.y-P[a+3*i+1])>.52)safe=false
   }
   if(!safe)continue
   const rev=(P[e.a]-P[e.b])*(P[a]-P[b])+(P[e.a+2]-P[e.b+2])*(P[a+2]-P[b+2])<0
   const ratio=abs(U[j*2+1]/U[e.a/3*2+1])
   for(let i=0;i<n;i++){
    const t=.5+(rev?-ratio:ratio)*(i/(n-1)-.5)
    P[a+i*3+1]=e.y
    P[a+i*3]=P[e.a]*(1-t)+P[e.b]*t
    P[a+i*3+2]=P[e.a+2]*(1-t)+P[e.b+2]*t
   }
   changed++
  }
 }
 visit(true)
 if(ends.size)visit(false)
 return changed
}

// OSM w663989638 crosses Zongfu Road. Both ends meet the *middle* of a
// mapped staircase (w663989639, w663989640). The original generic approach
// profile incorrectly descended over both carriageways. Match all four
// surveyed cross sections, in both the asphalt and the concrete mesh.
const N=[713.19562,148.90241],S=[713.96506,107.84965]
const levels=[-.855932,2.837249,2.843932,-.841661]
const deck=4.155
function footbridge(geometry,concrete){
 const {position,lane}=geometry.attributes
 const P=position.array,hits=[]
 for(let i=0;i<P.length;i+=3){
  const x=P[i],n=-P[i+2]
  if(x<712.17||x>714.99||n<107.8||n>148.95)continue
  if(!concrete&&lane.array[i/3*4]!==1)continue
  const row=round((N[1]-n)/13.68425)
  if(row<0||row>3)continue
  const dir=x>N[0]+row*.25648?1:-1
  if(abs(x-N[0]-row*.25648-dir*.999824)>.004||abs(n-N[1]+row*13.68425-dir*.01874)>.004)continue
  const drop=levels[row]-P[i+1]
  if(concrete?min(abs(drop-.058),abs(drop-.449))>.004:abs(drop)>.004)continue
  hits.push([i,drop])
 }
 if(hits.length!==(concrete?32:8))return false
 for(const [i,drop]of hits)P[i+1]=deck-drop
 return true
}

// Model the landings at the measured crossing points. Widths, railing
// details, risers and the estimated ±5.36 m rise are simulation geometry.
function stairs(group){
 const unit=new T.BoxGeometry(),box=unit.attributes.position.array
 const p=[],c=[],idx=[]
 const pale=new T.Color(0xbcbcb6),stone=new T.Color(0x898e90)
 const dark=new T.Color(0x485b62),steel=new T.Color(0x687679),edge=new T.Color(0xe9c573)
 // Input coordinates are east, north, height. Each beam slopes along its
 // axis while the tread, landings and baluster cross sections stay level.
 function beam([x,n,h],[a,b,y],width,depth,col){
  const len=hypot(x-a,n-b),u=(a-x)/len,v=(b-n)/len,base=p.length/3
  for(let i=0;i<box.length;i+=3){
   const t=box[i]+.5,r=box[i+2]*width
   p.push(x+t*(a-x)+v*r,h+t*(y-h)+depth*box[i+1],-n+t*(n-b)+u*r)
   c.push(col.r,col.g,col.b)
  }
  for(const id of unit.index.array)idx.push(base+id)
 }
 function post(x,n,h,y,w,col){beam([x-.5*w,n,(h+y)*.5],[x+.5*w,n,(h+y)*.5],w,abs(y-h),col)}
 function rail(a,b){
  const point=(u,h)=>[a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),a[2]+u*(b[2]-a[2])+h]
  const count=ceil(hypot(b[0]-a[0],b[1]-a[1])/1.55)
  for(let i=0;i<=count;i++){
   const [x,n,h]=point(i/count,0)
   post(x,n,h-.06,h+1.108,.062,dark)
  }
  for(const h of [.28,.59,.91,1.12])beam(point(0,h),point(1,h),.075,h>1?.088:.042,h>1?steel:dark)
 }
 for(const side of [-.965,.965])rail([S[0]+side,S[1]+1.21,deck],[N[0]+side,N[1]-1.21,deck])
 for(const [mid,base,left,right]of [
  [S,-1.206,[696.1004,106.9505,-1.253],[732.9894,108.1059,-1.163]],
  [N,-1.220,[691.0853,147.748,-1.267],[729.6418,148.9035,-1.197]]
 ]){
  const [x,n]=mid
  post(x,n,base-.24,deck-.18,.79,stone)
  beam([x-1.28,n,deck-.19],[x+1.28,n,deck-.19],2.57,.38,pale)
  for(const [x0,n0,h0]of [left,right]){
   const len=hypot(x-x0,n-n0),u=(x-x0)/len,v=(n-n0)/len
   const run=len-1.23,rise=deck-h0-.08
   const steps=ceil(rise/.166),dh=rise/steps
   function at(d,h,lateral=0){return [x0+d*u+v*lateral,n0+d*v-u*lateral,h0+.08+h]}
   beam(at(0,-.13),at(run,rise-.13),2.42,.31,stone)
   for(let j=1;j<=steps;j++){
    const a=(j-1)*run/steps,b=j*run/steps
    beam(at(a,j*dh-.111),at(b,j*dh-.111),2.45,.222,pale)
    beam(at(a,j*dh+.005),at(a+.043,j*dh+.005),2.35,.012,j%7===1?edge:stone)
   }
   for(const side of [-1.184,1.184])rail(at(.12,.11,side),at(run,rise,side))
  }
 }
 unit.dispose()
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(p,3))
 g.setAttribute('color',new T.Float32BufferAttribute(c,3))
 g.setIndex(idx);g.computeVertexNormals()
 const m=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}))
 m.name='总府路 · 行人天桥梯道';m.receiveShadow=m.castShadow=true
 group.add(m)
}

// The Y-shaped second crossing along the same boulevard has shared
// elevated landings on w465126586/587/588 and w1493434123. Each row
// identifies a pair of measured edge vertices, old top, new top. Match
// the original archived samples exactly; never move unrelated geometry.
const upper=[
 [1201.253,87.727,1200.289,85.975,-1.828,3.192],
 [1212.689,81.439,1211.725,79.686,-.390,2.56],
 [1224.125,75.151,1223.161,73.398,.873,1.92],
 [1235.561,68.862,1234.598,67.11,.702,1.28],
 [1246.997,62.574,1246.034,60.821,-2.079,.64],
 [1258.434,56.286,1257.47,54.533,-4.397,0],
 [1269.87,49.997,1268.906,48.245,-6.491,-.64],
 [1275.98,24.984,1277.887,25.588,-4.605,.48],
 [1272.207,36.902,1274.114,37.505,-2.990,-.08],
 [1268.269,49.699,1270.507,48.543,-1.785,-.64],
 [1279.927,53.55,1280.537,51.646,-3.244,-.73],
 [1290.41,56.911,1291.742,55.238,-4.538,-.84],
 [1296.023,66.343,1297.742,65.32,-6.833,-7.08]
]
const steps=[
 [1251.041,41.785,1249.784,39.623,-4.139,-4.40],
 [1256.345,38.701,1255.088,36.54,-2.731,-3.42],
 [1261.649,35.618,1260.392,33.456,-.933,-2.45],
 [1266.953,32.534,1265.697,30.373,.803,-1.48],
 [1272.257,29.45,1271.001,27.289,-.037,-.50],
 [1277.555,26.371,1276.312,24.201,-1.885,.48],
 [1282.024,23.847,1280.795,21.67,-3.216,-2.02],
 [1286.5,21.32,1285.271,19.143,-4.274,-4.53]
]
function westLanding(geometry,concrete,props){
 const {position,lane}=geometry.attributes,P=position.array
 const rows=upper.concat(steps),matched=[]
 for(let i=0;i<P.length;i+=3){
  const x=P[i],n=-P[i+2]
  if(x<1199||x>1298||n<19||n>88)continue
  if(!concrete&&![1,14].includes(lane.array[i/3*4]))continue
  for(const [a,b,c,d,h,y]of rows){
   if((abs(x-a)>.004||abs(n-b)>.004)&&(abs(x-c)>.004||abs(n-d)>.004))continue
   const drop=h-P[i+1]
   if(concrete?min(abs(drop-.058),abs(drop-.449),abs(drop-.816))>.004:abs(drop)>.004)continue
   matched.push([i,y-drop])
   break
  }
 }
 if(matched.length!==rows.length*(concrete?8:2))return false
 for(const [i,v]of matched)P[i+1]=v
 if(props)for(let i=0;i<props.length;i+=8){
  if(props[i+4]!==5||props[i+7]!==14)continue
  const x=props[i],n=-props[i+2]
  if(x<1248||x>1288||n<18||n>43)continue
  for(let j=1;j<steps.length;j++){
   const a=steps[j-1],b=steps[j]
   const dx=x-(a[0]+a[2]+b[0]+b[2])*.25
   const dn=n-(a[1]+a[3]+b[1]+b[3])*.25
   if(abs(hypot(dx,dn)-1.118)>.035)continue
   props[i+1]=.5*(a[5]+b[5])
   props[i+5]=b[5]-a[5]
  }
 }
 return true
}

// Two same-direction ramps (w776160064, w311853851) share a junction
// and a deck at the station. Their separately generated inside guardrails
// continued through both lanes. Clip only rail portions over the other
// paved surface. Leave all outer spans, piers and the non-overlap intact.
const mainline=[
 [7198.862,2758.129],[7200.258,2768.383],[7199.547,2780.412],
 [7197.698,2788.611],[7195.848,2796.811]
]
const ramp=[
 [7192.659,2757.468],[7194.7,2764.634],[7196.742,2771.8],
 [7197.209,2780.746],[7196.528,2788.778],[7195.848,2796.811]
]
function merge(props){
 function covered(x,z,rows,half){
  for(let i=1;i<rows.length;i++){
   const [a,b]=rows[i-1],[c,d]=rows[i]
   const dx=c-a,dz=d-b
   const t=max(0,min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
   if(hypot(x-a-t*dx,z-b-t*dz)<half)return true
  }
  return false
 }
 for(let i=0;i<props.length;i+=8){
  const rank=props[i+7],kind=props[i+4]
  if(kind!==5&&kind!==4||rank!==4&&rank!==5)continue
  const x=props[i]+8192,z=props[i+2]+4096
  if(x<7188||x>7207||z<2757||z>2796.9||abs(props[i+1]-12.35)>.10)continue
  const near=(a,b)=>rank===4?covered(a,b,mainline,3.86):covered(a,b,ramp,2.61)
  if(kind===4){
   if(near(x,z))props[i+4]=0
   continue
  }
  const len=props[i+6],u=Math.cos(props[i+3]),v=Math.sin(props[i+3])
  const inside=t=>near(x+t*u,z+t*v)
  let lo=-len*.5,hi=len*.5
  while(lo<hi&&inside(lo))lo+=.085
  while(hi>lo&&inside(hi))hi-=.085
  if(hi-lo<.24){props[i+4]=0;continue}
  if(hi-lo===len)continue
  props[i]+=u*(lo+hi)*.5;props[i+2]+=v*(lo+hi)*.5
  props[i+1]+=props[i+5]*(lo+hi)*.5/len
  props[i+5]*=(hi-lo)/len
  props[i+6]=hi-lo
 }
}

export function groundJoints(tile,group){
 if(tile!=='0_0')return
 const g=group.children.find(m=>m.name==='Decks')?.geometry
 if(!g)return
 const west=westLanding(g,true),first=footbridge(g,true)
 if(!first&&!west)return
 g.attributes.position.needsUpdate=true
 g.computeBoundingSphere()
 if(first)stairs(group)
}

export function roadJoints(tile,group){
 const g=group.children[0]?.geometry
 if(!g?.attributes.lane)return
 const count=joinRamps(g)
 const props=group.userData.props
 const lifted=tile==='0_0'&&footbridge(g,false)
 const west=tile==='0_0'&&westLanding(g,false,props)
 if(tile==='2_-1')merge(props)
 if(count||lifted||west){
  g.attributes.position.needsUpdate=true
  g.computeBoundingSphere()
 }
 return {count,lifted,west}
}
