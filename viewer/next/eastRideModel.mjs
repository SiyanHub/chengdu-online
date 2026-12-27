// Local, original geometry in metres. Coach noses point towards local -Z.
// Static trim is batched by material rather than issuing a draw per fitting.
import * as T from 'three'
import {angle,carIndex,doorZ,marker} from './eastRideTrack.mjs'

const pi=Math.PI
const body=0xf2f2ed,cream=0xe5ded0,black=0x181f27,ink=0x23313b
const dark=0x303b46,metal=0x9eacb6,red=0xb52b31,tint=0x1f384d
const blue=0x123857,yellow=0xe5bb57,white=0xfefefd,navy=0x25476a
const colours=new Map()
function rgb(k){
 if(!colours.has(k))colours.set(k,new T.Color(k).toArray())
 return colours.get(k)
}
class Parts{
 p=[];c=[];style=[]
 tri(a,b,c,k,lit=0){
  const colour=rgb(k)
  this.p.push(...a,...b,...c)
  this.c.push(...colour,...colour,...colour)
  this.style.push(lit,lit,lit)
 }
 q(a,b,c,d,k,lit=0){this.tri(a,b,c,k,lit);this.tri(c,d,a,k,lit)}
 loft(a,b,k,lit=0,closed=false){
  for(let i=0;i<a.length-(closed?0:1);i++){
   const j=(i+1)%a.length
   this.q(a[i],a[j],b[j],b[i],k,lit)
  }
 }
 box(x,y,z,w,h,d,k,lit=0){
  const u=w/2,v=h/2,t=d/2
  const layer=c=>[[x-u,y-v,c],[x+u,y-v,c],[x+u,y+v,c],[x-u,y+v,c]]
  const a=layer(z-t),b=layer(z+t)
  this.q(...a,k,lit);this.q(...b,k,lit);this.loft(a,b,k,lit,true)
 }
 cushion(x,y,z,w,h,d,colour,r=.038){
  const u=w*.5,v=h*.5,l=d*.5
  const rim=[[-u+r,-v],[u-r,-v],[u,-v+r],[u,v-r],[u-r,v],[-u+r,v],[-u,v-r],[-u,-v+r]]
  const face=dist=>rim.map(([a,b])=>[x+a,y+b,z+dist+b*.11])
  const a=face(-l),b=face(l)
  this.loft(a,b,colour,0,true)
  for(const [layer,depth] of [[a,-l-.018],[b,l+.004]]){
   const centre=[x,y,z+depth]
   for(let n=0;n<layer.length;n++)this.tri(centre,layer[n],layer[(n+1)%layer.length],colour)
  }
 }
 wheel(x,y,z){
  const ring=(u,r)=>Array.from({length:16},(_,i)=>[u,y+r*Math.cos(i*pi/8),z+r*Math.sin(i*pi/8)])
  const a=ring(x-.069,.417),b=ring(x+.069,.417)
  this.loft(a,b,metal,0,true)
  for(const side of [a,b]){
   const rim=ring(side[0][0],.324)
   this.loft(side,rim,dark,0,true)
   for(let i=0;i<rim.length;i++)this.tri([side[0][0],y,z],rim[i],rim[(i+1)%rim.length],0x545760)
  }
 }
 mesh(name,inside=false){
  const g=new T.BufferGeometry()
  for(const [key,data,n] of [['position',this.p,3],['color',this.c,3],['detail',this.style,1]]){
   g.setAttribute(key,new T.Float32BufferAttribute(data,n))
  }
  g.computeVertexNormals()
  const mat=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:45,specular:inside?0x111213:0x353938})
  mat.customProgramCacheKey=()=>inside?'east-ride-cabin':'east-ride-metal'
  mat.onBeforeCompile=sh=>{
   sh.vertexShader='attribute float detail;varying float vDetail;\n'+sh.vertexShader.replace(
    '#include <begin_vertex>','#include <begin_vertex>\n vDetail=detail;')
   sh.fragmentShader='varying float vDetail;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>',
    `#include <emissivemap_fragment>
     if(vDetail>0.)totalEmissiveRadiance+=vColor.rgb*vDetail;
     ${inside?'totalEmissiveRadiance+=vColor.rgb*.37;':''}`)
    .replace('#include <opaque_fragment>',`
     if(vDetail<-.5){
       float f=1.-abs(dot(normal,normalize(vViewPosition)));
       vec3 sky=reflect(-normalize(vViewPosition),normal);
       outgoingLight+=vec3(.12,.182,.24)*(.1+.84*pow(f,2.))*(1.+.39*sky.y);
     }
     #include <opaque_fragment>`)
  }
  const m=new T.Mesh(g,mat)
  m.name=name;m.castShadow=m.receiveShadow=true
  return m
 }
}

function board(w,h,paint){
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 const g=canvas.getContext('2d')
 g.textAlign='center';g.textBaseline='middle'
 const write=(text,x,y,size,ink='#f3f8ff',weight=650)=>{
  g.font=weight+' '+size+'px "Microsoft YaHei","Noto Sans SC",sans-serif'
  g.fillStyle=ink;g.fillText(text,x,y)
 }
 paint(g,write)
 const map=new T.CanvasTexture(canvas)
 map.colorSpace=T.SRGBColorSpace
 return map
}
function sign(parent,map,w,h,x,y,z,yaw=0){
 const face=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map}))
 face.position.set(x,y,z)
 face.rotation.y=yaw
 face.name='车站导向'
 parent.add(face)
 return face
}

function underframe(p,cab){
 p.box(0,.79,cab*-1.35,2.86,.53,cab?19.10:21.8,0x59636a)
 p.box(0,.49,0,2.63,.34,11.1,dark)
 for(const sign of [-1,1]){
  for(let i=-4;i<=4;i++)p.box(sign*1.435,.742,i*1.224,.039,.415,1.18,0x82898c)
  const z=8.54*sign
  p.box(0,.494,z,2.34,.39,3.43,dark)
  for(const axle of [z-1.17,z+1.17]){
   p.box(0,.436,axle,2.48,.145,.145,black)
   for(const side of [-1,1]){
    p.wheel(side*.717,.417,axle)
    p.box(side*1.156,.438,axle,.24,.285,.355,0x5b656b)
   }
  }
 }
}

function nose(p,r){
 const section=(x,y)=>[x,y]
 const skin=[section(-1.39,.59),section(-1.595,.91),section(-1.665,1.72),section(-1.64,2.97),
  section(-1.41,3.35),section(-.85,3.65),section(0,3.748),section(.85,3.65),section(1.41,3.35),
  section(1.64,2.97),section(1.665,1.72),section(1.595,.91),section(1.39,.59)]
 function ring(z,w,h){
  const lip=Math.max(0,.39-h)
  return skin.map(([x,y])=>[x*w,.59+(y-.59)*h+lip,r*z])
 }
 let prev=ring(4.25,1,1)
 for(const [z,w,h] of [[5.4,1,.975],[6.9,.988,.91],[7.7,.96,.816],[8.7,.914,.66],
  [9.84,.82,.48],[10.8,.71,.343],[11.65,.535,.251],[12.12,.31,.193],[12.36,.05,.115]]){
  const row=ring(z,w,h)
  for(let i=0;i<skin.length;i++){
   const j=(i+1)%skin.length
   const glass=i>=4&&i<=7&&z>=6.9&&z<=8.7
   const colour=glass?tint:i===0||i===11?0x606970:i===12?black:body
   p.q(prev[i],prev[j],row[j],row[i],colour,glass?-1:0)
  }
  prev=row
 }
 for(let i=0;i<prev.length;i++)p.tri([0,1.064,r*12.36],prev[i],prev[(i+1)%prev.length],body)
 for(const s of [-1,1]){
  p.q([s*1.669,2.876,r*4.25],[s*1.644,2.644,r*6.75],[s*1.667,2.085,r*6.76],[s*1.677,1.876,r*4.25],tint,-1)
  const stripe=[[4.25,1.678,1.47],[5.7,1.675,1.416],[7.6,1.635,1.29],[8.7,1.542,1.228],[9.84,1.395,1.148],[10.63,1.244,1.129]]
  for(let i=1;i<stripe.length;i++){
   const edge=([z,w,h])=>[[s*w,h-.08,r*z],[s*w,h+.08,r*z]]
   p.loft(edge(stripe[i-1]),edge(stripe[i]),red)
  }
  p.q([s*.47,1.48,r*12.01],[s*1.09,1.68,r*11.152],[s*1.12,1.48,r*11.166],[s*.53,1.31,r*12.009],black)
  p.q([s*.57,1.468,r*11.96],[s*1.033,1.605,r*11.326],[s*1.036,1.524,r*11.323],[s*.59,1.39,r*11.957],
   r<0?0xeaf6ff:0xf32d23,r<0?3.86:2.34)
 }
}

function coach(cab=0,inside=false){
 const p=new Parts(),a=cab===-1?-4.25:-12.27,b=cab===1?4.25:12.27
 const mid=(a+b)/2,length=b-a
 underframe(p,cab)
 if(cab)nose(p,cab)
 p.box(0,1.025,mid,3.1,.221,length,0x626f77)
 const roof=z=>[[-1.64,2.93,z],[-1.53,3.216,z],[-1.31,3.47,z],[-.81,3.666,z],[0,3.748,z],
  [.81,3.666,z],[1.31,3.47,z],[1.53,3.216,z],[1.64,2.93,z]]
 p.loft(roof(a),roof(b),body)
 for(const s of [-1,1]){
  if(cab!==s){
   p.box(0,2.12,s*12.209,3.09,2.31,.15,metal)
   p.box(0,2.02,s*12.36,1.99,2.28,.314,black)
   p.box(0,3.174,s*12.259,2.74,.413,.13,dark)
   p.box(0,3.546,s*12.248,1.72,.33,.14,body)
  }
  function side(l,r){
   const z=(l+r)*.5,d=r-l
   p.box(s*1.565,1.426,z,.19,1.136,d,body)
   p.box(s*1.669,1.482,z,.025,.163,d,red)
   p.box(s*1.672,1.324,z,.023,.035,d,red)
   p.box(s*1.606,1.896,z,.137,.181,d,ink)
   p.box(s*1.609,2.906,z,.127,.19,d,ink)
   p.box(s*1.563,3.029,z,.148,.099,d,body)
  }
  if(inside&&s<0){side(a,doorZ-.747);side(doorZ+.747,b)}else side(a,b)
  let last=a
  const spans=[]
  for(let i=0;i<12;i++){
   const z=(i-5.5)*1.3
   if(z-.52>=a&&z+.52<=b)spans.push([z-.52,z+.52,false])
  }
  for(const u of [-1,1])if(cab!==u)spans.push([-doorZ*u-.748,-doorZ*u+.748,true])
  for(const [l,r,door] of spans.sort((a,b)=>a[0]-b[0])){
   if(l>last)p.box(s*1.59,2.4,(l+last)*.5,.145,.889,l-last,ink)
   const z=(l+r)/2
   if(door){
    if(!(inside&&s<0&&z<0)){
     p.box(s*1.654,2.099,z,.095,2.055,1.435,metal)
     p.box(s*1.708,2.123,z,.016,1.953,1.343,body)
     p.box(s*1.718,2.423,z,.024,.825,.472,tint,-1)
     p.box(s*1.73,1.487,z,.015,.148,1.349,red)
    }
    p.box(s*1.658,3.153,z,.058,.052,1.382,0xe1b562,.42)
   }else if(!inside){
    p.box(s*1.591,2.417,z,.151,.884,1.049,0x284559,-1)
    // Tinted glass only needs a light strip and the silhouettes of nearby
    // seats in the seven unoccupied coaches. Car 03 has a full interior.
    const edge=s*1.668
    p.q([edge,2.745,z-.515],[edge,2.745,z+.515],[edge,2.784,z+.515],[edge,2.784,z-.515],0xe2ebdf,.48)
    for(const back of [z-.32,z+.255]){
     const x=s*1.669
     p.q([x,1.997,back-.064],[x,1.997,back+.064],[x,2.377,back+.103],[x,2.377,back-.045],0x1b3042,-1)
     p.q([x,2.377,back-.045],[x,2.377,back+.103],[x,2.443,back+.074],[x,2.443,back-.034],0x93a8ac,.065)
    }
    p.box(s*1.668,2.817,z,.016,.024,.975,metal)
   }
   last=r
  }
  if(last<b)p.box(s*1.59,2.4,(b+last)*.5,.145,.889,b-last,ink)
 }
 for(const z of [-3.25,.16,3.25]){
  p.box(0,3.738,z,1.52,.179,2.28,0x959ea1)
  for(let i=-7;i<=7;i++)p.box(0,3.842,z+i*.124,1.11,.061,.046,0x565f64)
 }
 return p.mesh('模拟动车 · 外壳和转向架')
}

function seating(p,x,z,index,window){
 const c=index%3===0?0x315a78:0x315877
 p.box(x,1.34,z,.307,.39,.394,0x65717e)
 p.box(x,1.58,z-.04,.438,.16,.491,c)
 p.box(x,1.68,z-.18,.443,.035,.115,navy)
 p.cushion(x,1.94,z+.196,.44,.723,.119,c,.059)
 p.cushion(x,1.922,z+.107,.351,.511,.075,0x355e7d)
 p.cushion(x,2.291,z+.237,.433,.319,.147,c,.05)
 p.cushion(x,2.353,z+.141,.305,.186,.023,0xe9f0ed,.024)
 p.box(x,2.452,z+.247,.293,.012,.177,0xdfe6e4)
 p.box(x,2.347,z+.111,.061,.006,.004,0x356b9c)
 p.box(x,2.333,z+.111,.084,.008,.004,0x3375aa)
 p.box(x,1.998,z+.278,.347,.36,.058,0xb8c1c4)
 p.box(x,2.145,z+.313,.098,.029,.023,0x4d5d63)
 p.box(x,1.789,z+.296,.285,.086,.046,0x2b3a4b)
 if(!window)p.box(x+.211,1.838,z,.048,.076,.419,ink)
}

function cabin(parent){
 const p=new Parts(),glass=new Parts()
 p.box(0,1.14,0,3.087,.062,23.92,0x465869)
 p.box(-.194,1.174,0,.426,.014,23.51,0x34485b)
 for(const s of [-1,1]){
  p.box(-.194+s*.227,1.185,0,.027,.014,22.47,0xb0ac95)
  p.box(0,2.14,11.76*s,3.01,2.091,.175,cream)
  p.box(0,2.13,11.643*s,1.28,2.04,.064,metal)
  p.box(0,2.13,11.594*s,1.149,1.938,.046,ink)
  p.box(0,2.327,11.563*s,.972,1.212,.026,0x42546a,-1)
  p.box(0,2.129,11.543*s,.036,1.938,.042,metal)
  p.box(0,2.836,8.235*s,2.985,.042,.41,metal)
  p.box(0,2.929,8.267*s,1.591,.272,.195,ink)
  p.box(s*1.258,1.943,8.296*s,.48,1.543,.135,cream)
  p.box(s*.797,1.948,8.297*s,.405,1.508,.12,cream)
  p.box(s*.702,2.137,8.359*s,.079,1.524,.127,metal)
  p.box(0,3.109,8.312*s,2.977,.102,.171,cream)
  p.box(s*.738,3.099,0,.31,.077,23.52,0xfaf6e7,.9)
  p.box(s*.944,3.091,0,.075,.082,23.52,0x7c817d)
  p.box(s*1.224,2.934,0,.462,.079,15.98,cream)
  p.box(s*.995,2.986,0,.057,.15,16.23,metal)
  p.box(s*1.216,2.867,0,.044,.028,15.85,0xfef0d2,.82)
  for(let i=-5;i<=5;i++){
   const z=i*1.3+.64
   if((i*3+s)%5===0){
    p.box(s*1.278,3.026,z,.354,.135,.636,i<0?0x7b6660:0x414f68)
    for(let a=-3;a<=3;a++)p.box(s*1.094,3.034,z+a*.071,.032,.101,.029,ink)
    p.box(s*1.047,3.051,z,.058,.025,.125,metal)
   }
   p.box(s*1.129,2.887,z,.142,.034,.272,metal)
   for(const a of [-1,1])p.box(s*1.129,2.865,z+.079*a,.069,.016,.058,0xfff3c4,1.31)
  }
  for(let i=-6;i<=6;i++){
   const z=i*1.3
   p.box(s*1.244,2.992,z,.528,.158,.066,metal)
  }
  // Recessed reveals surround actual openings. No exterior wall is drawn
  // across the seat window, even when viewed obliquely from the aisle.
  p.box(s*1.463,1.568,0,.094,.779,15.96,0xd4d4ce)
  p.box(s*1.467,2.853,0,.102,.152,15.96,cream)
  for(let i=0;i<12;i++){
   const z=(i-5.5)*1.3
   for(const side of [-1,1]){
    p.box(s*1.518,2.391,z+.65*side,.156,.873,.281,0xd7dad7)
    p.box(s*1.476,2.396,z+.502*side,.093,.77,.031,0x70818a)
    p.box(s*1.518,2.394+side*.397,z,.214,.066,1.01,0x9dabb2)
    p.box(s*1.473,2.395+side*.376,z,.115,.022,.991,ink)
   }
   p.box(s*1.403,2.001,z,.168,.046,1.16,cream)
   p.box(s*1.42,2.732,z,.107,.069,1.026,0xd0c8b3)
   glass.q([s*1.575,2.003,z-.513],[s*1.575,2.795,z-.513],
    [s*1.575,2.795,z+.513],[s*1.575,2.003,z+.513],0x83a3b9)
  }
 }
 p.box(0,3.155,0,3.18,.139,23.97,0xf7efdf)
 for(const x of [-.48,-.433,.435,.48])p.box(x,3.083,0,.026,.031,23.48,0x878888)
 for(let i=-6;i<=6;i++)p.box(0,3.076,i*1.3,1.347,.028,.017,0x999b99)
 // The far vestibule door is closed, including its inner frame and lock.
 p.box(1.424,2.132,doorZ,.126,2.052,1.559,metal)
 p.box(1.344,2.129,doorZ,.066,1.974,1.339,cream)
 p.box(1.302,2.39,doorZ,.049,.875,.551,ink)
 p.box(1.267,2.388,doorZ,.032,.797,.479,tint,-1)
 p.box(1.279,1.979,doorZ+.468,.117,.248,.051,dark)
 p.box(1.287,2.234,doorZ+.463,.074,.081,.076,0x37c795,.96)
 for(let i=-5;i<=5;i++)p.box(1.281,1.229,doorZ+i*.112,.118,.102,.112,i%2?ink:yellow)
 for(let i=0;i<15;i++)for(const [j,x] of [-1.167,-.69,.201,.678,1.155].entries()){
  seating(p,x,-7.307+1.04*i,i+j,j===4)
 }
 const text=board(1024,144,(g,write)=>{
  g.fillStyle='#0e181e';g.fillRect(0,0,1024,144)
  write('03 车',151,75,72,'#81f6b4')
  write('成都东   CHENGDUDONG',629,75,58,'#f8b36c')
 })
 for(const s of [-1,1])sign(parent,text,1.482,.218,0,2.93,s*8.158,s>0?pi:0)
 const pane=glass.mesh('模拟动车 · 隔热玻璃')
 pane.material.dispose()
 pane.material=new T.MeshBasicMaterial({color:0x8ca4b9,transparent:true,opacity:.067,side:T.DoubleSide,depthWrite:false})
 pane.castShadow=false
 parent.add(p.mesh('模拟动车 · 03 车座席和门厅',true),pane)
}

function access(parent){
 const leaf=new Parts()
 leaf.box(0,2.109,0,.133,1.984,1.45,body)
 leaf.box(-.079,2.364,0,.068,.942,.564,ink)
 leaf.box(-.118,2.364,0,.022,.834,.476,tint,-1)
 leaf.box(.076,2.364,0,.048,.891,.541,0x526373,-1)
 leaf.box(-.077,1.488,0,.026,.156,1.45,red)
 leaf.box(-.082,1.326,0,.026,.031,1.45,red)
 for(const s of [-1,1]){
  leaf.box(0,2.104,.714*s,.162,1.979,.037,dark)
  leaf.box(-.101,1.878,.537*s,.056,.241,.084,metal)
 }
 const door=leaf.mesh('模拟动车 · 塞拉门')
 door.position.set(-1.645,0,doorZ)
 parent.add(door)
 const lamp=new T.Mesh(new T.BoxGeometry(.062,.066,.328),new T.MeshBasicMaterial({color:0xf09a41}))
 lamp.position.set(-1.707,3.072,doorZ)
 parent.add(lamp)
 const number=board(256,285,(g,text)=>{
  g.fillStyle='#0c2b41';g.fillRect(0,0,256,285)
  text('03',127,101,154)
  text('二等座',127,224,54,'#cae9f8')
 })
 sign(parent,number,.337,.374,-1.692,2.551,doorZ+.979,-pi/2)
 const info=board(1024,202,(g,text)=>{
  g.fillStyle='#0d1b22';g.fillRect(0,0,1024,202)
  text('成都东',249,98,103,'#a0e7bd')
  text('CHENGDUDONG',733,103,63,'#f7e1a1')
 })
 sign(door,info,1.137,.213,-.091,2.958,0,-pi/2)
 return {door,lamp}
}

function wayfinding(){
 const station=board(1280,336,(g,text)=>{
  g.fillStyle='#f5f6f2';g.fillRect(0,0,1280,336)
  g.fillStyle='#185095';g.fillRect(0,274,1280,62)
  text('成  都  东',640,104,140,'#102844',690)
  text('Chengdudong',640,219,68,'#102844',550)
  text('成 都 东 站',640,307,36)
 })
 const platform=west=>board(1344,288,(g,text)=>{
  g.fillStyle='#164582';g.fillRect(0,0,1344,288)
  g.fillStyle='#0d2c51';g.fillRect(366,0,612,288)
  text(west?'14':'15',125,124,162);text('道',263,144,84)
  text(west?'15':'14',1102,124,162);text('道',1244,144,84)
  text('8 站台',672,101,138)
  text('PLATFORM',672,221,58,'#b2d6fb')
 })
 return {station,platform:[platform(false),platform(true)]}
}

function platform(root,track){
 const p=new Parts(),{station,platform}=wayfinding()
 // This temporary platform trim follows the existing deck. It has no
 // effect on walking in the concourse or on the grade of any other track.
 for(const s of [-1,1]){
  for(let y=120;y<225;y+=1.5){
   const a=y*s,b=(y+1.5)*s
   const step=v=>[[33.18,track.top(v)+.028,-v],[34.06,track.top(v)+.034,-v],
    [34.06,track.top(v)-.47,-v],[33.2,track.top(v)-.56,-v]]
   p.loft(step(a),step(b),0xbabcbc)
   p.q([33.91,track.top(a)+.048,-a],[34.035,track.top(a)+.048,-a],
    [34.035,track.top(b)+.048,-b],[33.91,track.top(b)+.048,-b],y%3===0?black:yellow)
   p.q([31.97,track.top(a)+.033,-a],[32.26,track.top(a)+.033,-a],
    [32.26,track.top(b)+.033,-b],[31.97,track.top(b)+.033,-b],0xdbbc6d)
  }
 }
 for(const y of [-207,-155,155,207]){
  const h=track.top(y)
  p.box(28.8,h+3.79,-y,4.52,1.16,.34,blue,.125)
  for(const s of [-1,1])sign(root,platform[s>0?1:0],4.43,.991,28.8,h+3.79,-y+s*.177,s===1?0:pi)
 }
 for(const y of [-215,-137,-52,-10.5,52.5,132,183,218]){
  const h=track.top(y)
  p.box(28.8,h+2.387,-y,.203,1.049,4.048,blue,.12)
  sign(root,station,3.992,1.027,28.914,h+2.391,-y,pi/2)
  for(const s of [-1,1])p.box(28.8,h+1.046,-y+s*1.53,.145,2.42,.146,metal)
 }
 // Light the underside of the central concourse. The neighbouring rails,
 // roof trusses and static trains are the original East Station model.
 for(let i=-3;i<=3;i++){
  const y=i*21,h=track.top(y),rise=15.5-h
  for(const x of [7.62,28.8,49.65,72.24]){
   p.box(x,h+rise*.5,-y,1.197,rise,1.151,0xbcc3c7,.176)
   p.box(x,h+.81,-y,1.19,1.71,1.23,0x707c88,.195)
   p.box(x,15.088,-y,13.2,.918,2.26,0x7c8389,.177)
   p.box(x,h+5.516,-y,7.493,.171,.217,metal,.27)
   p.box(x,h+5.422,-y,7.18,.051,.147,0xfafffe,1.85)
  }
 }
 root.add(p.mesh('成都东站 · 站台导向和铺装'))
}

function ramp(track){
 const surface=track.top(marker[1]),parked=track.pose(-189.5)
 const rise=parked.h+1.172+Math.sin(parked.pitch)*(-doorZ)-surface
 const p=new Parts()
 for(let k=0;k<13;k++){
  const x=k*.101+.05,y=rise*(k+.5)/13
  p.box(x,y-.005,0,.107,.073,1.365,k%2===0?0x78838c:metal)
  for(const s of [-1,1])p.box(x,y+.035,s*.626,.105,.031,.114,k%2===0?yellow:ink)
 }
 const m=p.mesh('模拟动车 · 伸缩渡板')
 m.position.set(33.149,surface+.045,-marker[1])
 m.visible=false
 return m
}

function guide(){
 const root=new T.Group()
 const mat=new T.MeshBasicMaterial({color:0xf8bc61,transparent:true,opacity:.95,side:T.DoubleSide})
 const ring=new T.Mesh(new T.RingGeometry(.674,.764,48),mat)
 ring.rotation.x=-pi/2
 const shape=new T.Shape()
 shape.moveTo(-.34,.24);shape.lineTo(0,-.108);shape.lineTo(.34,.24)
 shape.lineTo(.34,.04);shape.lineTo(0,-.308);shape.lineTo(-.34,.04);shape.closePath()
 const arrow=new T.Mesh(new T.ShapeGeometry(shape),mat)
 root.name='候车点'
 root.add(ring,arrow)
 return root
}

export class EastTrain{
 constructor(scene,track){
  const root=this.root=new T.Group()
  root.position.set(track.originX,0,track.originZ)
  root.rotation.y=-angle
  root.name='成都东站 · 站台体验'
  this.track=track
  platform(root,track)
  this.bridge=ramp(track)
  this.guide=guide()
  this.guide.position.set(marker[0],track.top(marker[1])+.094,-marker[1])
  root.add(this.bridge,this.guide)
  const standard=coach()
  this.coaches=[]
  for(let i=0;i<8;i++){
   const group=new T.Group()
   group.name='模拟动车 · '+(i+1)+' 号车'
   const shell=i===carIndex?coach(0,true):i===0?coach(-1):i===7?coach(1):standard.clone()
   group.add(shell)
   if(i===carIndex){
    this.cabin=group
    cabin(group)
    Object.assign(this,access(group))
   }
   this.coaches.push(group)
   root.add(group)
  }
  this.set(-231,0,0)
  scene.add(root)
  this.wasVisible=track.staticTrain.visible
  track.staticTrain.visible=false
 }
 set(nose,door,bridge){
  this.nose=nose
  for(let i=0;i<8;i++){
   const m=this.coaches[i]
   const {x,y,h,pitch,yaw}=this.track.pose(nose-12.5-i*25)
   m.position.set(x,h,-y)
   m.rotation.set(pitch,yaw,0,'YXZ')
  }
  this.door.position.set(-1.645-Math.min(1,door*8)*.184,0,doorZ-door*1.516)
  this.lamp.material.color.setHex(door>.984?0x52f7a1:0xf5bb3e)
  this.bridge.visible=bridge>.01
  this.bridge.scale.set(Math.max(.001,bridge),Math.max(.001,bridge),1)
 }
 arrow(t,yaw,distance){
  // Lower the arrow into the ring as the visitor arrives. It would fill
  // a portrait viewport at arm's length if it stayed at chest height.
  const arrow=this.guide.children[1]
  const f=T.MathUtils.smoothstep(distance,1.83,4.6)
  arrow.visible=f>0
  arrow.scale.setScalar(f)
  arrow.position.y=.18+f*(.91+.12*Math.sin(t*2.61))
  arrow.rotation.y=angle-yaw
 }
 dispose(){
  this.track.staticTrain.visible=this.wasVisible
  this.root.removeFromParent()
  const geometry=new Set(),materials=new Set(),maps=new Set()
  this.root.traverse(m=>{
   if(m.geometry)geometry.add(m.geometry)
   if(m.material)materials.add(m.material)
   if(m.material?.map)maps.add(m.material.map)
  })
  for(const s of [geometry,materials,maps])for(const m of s)m.dispose()
 }
}
