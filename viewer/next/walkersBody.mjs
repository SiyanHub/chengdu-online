// Original low-poly street clothes, modelled directly in the rig bind pose.
// A vertex carries two joint numbers, an interpolation and a dye index. No
// downloaded models, texture images, skeleton files or motion clips.
import {BufferGeometry,Float32BufferAttribute,Color,Vector3} from 'three'

const {PI,sin,cos}=Math
export const styleCount=5,traveler=4
const skin=0,hair=1,coat=2,edging=3,shirt=4,pants=5,shoe=6,sole=7,pack=8,ink=9,metal=10,lip=11
export const dyeCount=12
const fabrics=[
 // coat, trim, knit, trousers, shoes, bag
 [0x326161,0x234047,0xe7e4df,0x383d49,0x334858,0xc88d50],
 [0xb95336,0x713332,0xf5e6cd,0x343435,0x533939,0x505869],
 [0x8197ad,0x546b84,0xffedda,0x2f3745,0x42505a,0x594633],
 [0xe9e2cf,0xbaa282,0x625748,0x4f6377,0xd4be9f,0x935543],
 [0x384359,0x20293e,0xe1d6b8,0x636059,0x313134,0x806555],
 [0x9c6e51,0x573c36,0xe3d5b5,0x2e3642,0x532e27,0x3c4449],
 [0x466e8a,0x2f4157,0xc5cbd0,0x3c4145,0x334356,0xab6844],
 [0xbfa061,0x87583d,0xf0eee2,0x343f47,0x5a4540,0x434436],
 [0xa75760,0x662f41,0xf0d7c9,0x3a333b,0x693836,0x75483e],
 [0x687653,0x424c3c,0xd9d5c3,0x473b33,0x50433c,0x963b2e],
 [0x8981a5,0x595777,0xeae8e4,0x373648,0x433848,0x87614c],
 [0x333e45,0x1e252c,0xdee1de,0x526172,0x202633,0xb36a48]
]
const tones=[0xd49572,0xe8b08c,0xbf8362,0xe3aa87,0xf2c29f]
const dyes=[0x221d1d,0x1d1b1c,0x30201c,0x251b17,0x353233]
export function outfit(id,style){
 const tone=tones[id%tones.length],top=style===3?0x898783:dyes[Math.floor(id/17)%dyes.length]
 const [a,b,c,d,e,f]=fabrics[Math.floor(id/7)%fabrics.length]
 const colors=[tone,top,a,b,c,d,e,0xece7dc,f,0x231d20,0xbeb8a9,0xa65d4d]
 return colors.map(c=>new Color(c))
}
class Tailor {
 constructor(far){
  this.far=far;this.pos=[];this.skin=[];this.shade=[];this.faces=[]
 }
 vertex(x,y,z,k,j,t,color,light=1){
  const index=this.shade.length
  this.pos.push(x,y,z);this.skin.push(k,j,t,color);this.shade.push(light)
  return index
 }
 // The waist, shoulders, wrists and knees are joined rings. Interpolated
 // weights across a fold keep sleeves attached during a greeting.
 tube(color,k,rows,n=this.far?5:9,axis=0){
  const start=this.shade.length
  for(let i=0;i<rows.length;i++){
   const [h,x,z,a,b,light=1,j=k,mix=0]=rows[i]
   for(let m=0;m<n;m++){
    const t=axis+2*PI*m/n
    const u=this.vertex(x+a*sin(t),h,z+b*cos(t),k,j,mix,color,light*(1-.045*absSin(t)))
    if(i){
     const v=m===n-1?u-n+1:u+1
     this.faces.push(u-n,v-n,u,v-n,v,u)
    }
   }
  }
  const top=start+n*(rows.length-1)
  for(let i=1;i<n-1;i++)this.faces.push(start,start+i+1,start+i,top,top+i,top+i+1)
 }
 oval(c,k,x,y,z,a,b,d,n=7,glow=1){
  this.tube(c,k,[[-.97,.25],[-.4,.935],[.365,.948],[.967,.27]].map(([h,r])=>
   [y+b*h,x,z,r*a,r*d,glow*(.942+.09*h)]),n)
 }
 // A raised seam, strap or metal frame. Orient the cross-section around
 // the segment itself to avoid changing thickness when the wearer turns.
 line(c,k,pts,r,bend=0,n=4){
  if(this.far)return
  const dir=new Vector3(),v=new Vector3(),w=new Vector3(),up=new Vector3(0,1,0)
  for(let i=0;i<pts.length;i++){
   const p=pts[i],a=pts[i?i-1:0],b=pts[i+1]||p
   dir.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize()
   if(Math.abs(dir.z)<.975)v.set(0,0,1)
   else v.copy(up)
   v.cross(dir).normalize();w.crossVectors(dir,v)
   for(let j=0;j<n;j++){
    const t=2*PI*j/n,x=r*cos(t),y=(bend||r)*sin(t)
    const u=this.vertex(p[0]+v.x*x+w.x*y,p[1]+v.y*x+w.y*y,p[2]+v.z*x+w.z*y,k,k,0,c)
    if(i){
     const q=j===n-1?u-n+1:u+1
     this.faces.push(u-n,q-n,u,q-n,q,u)
    }
   }
  }
 }
 panel(c,k,points,light=1){
  const f=points.map(([x,y,z])=>this.vertex(x,y,z,k,k,0,c,light))
  for(let i=1;i<f.length-1;i++)this.faces.push(f[0],f[i],f[i+1])
 }
 build(){
  const g=new BufferGeometry()
  g.setAttribute('position',new Float32BufferAttribute(this.pos,3))
  g.setAttribute('jointDye',new Float32BufferAttribute(this.skin,4))
  g.setAttribute('clothAO',new Float32BufferAttribute(this.shade,1))
  g.setIndex(this.faces);g.computeVertexNormals()
  return g
 }
}
const absSin=t=>Math.abs(sin(t))

function portrait(t,style){
 const bob=style===1,cap=style===2,gray=style===3,k=2
 t.tube(skin,1,[[1.381,0,0,.063,.054,.66],[1.529,0,.012,.05,.051,.73,2,.85]],t.far?5:8)
 const head=[
  [1.484,0,.036,.044,.045,.72],[1.508,0,.018,.069,.071,.87],
  [1.559,0,.004,.087,.095,.99],[1.615,0,.001,.088,.094,.98],
  [1.657,0,-.004,.085,.09,.93],[1.706,0,-.009,.061,.069,.84]]
 t.tube(skin,k,t.far?[head[0],head[2],head[3],head[5]]:head,t.far?6:12)
 t.tube(hair,k,[[bob?1.449:1.555,0,-.047,.081,.05,.72],
   [1.611,0,-.031,.096,.086],[1.656,0,-.004,.098,.108],
   [1.706,-.009,-.011,.08,.089],[1.732,-.016,-.008,.042,.041]],t.far?6:11)
 if(cap){
  t.tube(edging,k,[[1.631,0,0,.105,.119],[1.697,0,-.01,.102,.107],[1.746,0,-.008,.059,.068]],t.far?6:10)
  t.tube(coat,k,[[1.633,0,.106,.102,.09],[1.648,0,.107,.097,.084]],t.far?6:10)
  if(!t.far)t.oval(sole,k,0,1.685,.099,.017,.017,.003,6)
 }else if(bob)t.oval(hair,k,-.024,1.618,-.118,.068,.073,.063,t.far?5:8)
 else if(!t.far)t.oval(hair,k,-.039,1.661,.066,.062,.033,.049)
 if(t.far)return
 for(const s of [-1,1]){
  // Shadow under the brow, tapered brows and a single reflected highlight.
  const q=s*.036
  t.oval(skin,k,.088*s,1.566,-.007,.014,.029,.016,6)
  t.oval(lip,k,.098*s,1.567,-.005,.005,.014,.008,5,.85)
  t.oval(sole,k,q,1.585,.09,.0152,.0067,.0045,6,.69)
  t.oval(ink,k,q,1.585,.094,.007,.007,.0027,6)
  t.oval(sole,k,q-.002,1.588,.0968,.0019,.002,.0016,4)
  t.line(hair,k,[[.014*s,1.606,.095],[.038*s,1.611,.089],[.057*s,1.607,.078]],.0026,.0037)
  if(bob){
   t.tube(hair,k,[[1.451,s*.081,-.024,.023,.047],[1.481,s*.082,-.026,.033,.061],
     [1.596,s*.084,-.017,.02,.067],[1.662,s*.071,.006,.03,.073]],7)
   t.oval(metal,k,.092*s,1.546,.023,.005,.01,.007,5)
  }else t.tube(hair,k,[[1.565,.085*s,.036,.005,.008],
   [1.615,.083*s,.026,.014,.04],[1.664,.071*s,.031,.02,.05]],5)
  if(gray){
   const lens=[]
   for(let i=0;i<=12;i++){
    const a=i*PI/6
    lens.push([s*(.036+.026*cos(a)),1.584+.019*sin(a),.104-.007*cos(a)])
   }
   t.line(ink,k,lens,.0024)
   t.line(ink,k,[[s*.062,1.584,.098],[s*.087,1.576,.024],[s*.09,1.577,-.009]],.0025)
  }
 }
 if(gray)t.line(ink,k,[[-.011,1.589,.108],[0,1.591,.111],[.011,1.589,.108]],.002)
 if(bob){
  t.oval(hair,k,-.044,1.656,.064,.052,.034,.05)
  t.oval(hair,k,.057,1.672,.051,.048,.046,.053)
  t.line(metal,k,[[.087,1.648,.068],[.094,1.66,.049]],.004)
 }
 t.tube(skin,k,[[1.545,0,.098,.013,.009,.85],[1.553,0,.103,.014,.014,1],
   [1.574,0,.096,.007,.011,1.02],[1.598,0,.09,.005,.007,1.02]],6)
 t.line(lip,k,[[-.021,1.533,.09],[-.01,1.529,.092],[0,1.528,.094],[.01,1.529,.092],[.021,1.533,.09]],.0026,.003)
}

function torso(t,style){
 const slim=style===1,v=slim?.931:1,n=t.far?6:10
 t.tube(pants,0,[[.845,0,-.017,.158,.087,.73],[.912,0,-.012,.183,.105,.92],[1.021,0,0,.148,.098,.66]],n)
 const lo=slim?.821:.933
 t.tube(coat,1,[[lo,0,-.011,.194*v,.133,.77,0,.92],[.994,0,-.013,.177*v,.121,.96,0,.73],
  [1.114,0,-.01,.162*v,.109,.92,0,.35],[1.302,0,.007,.187*v,.117],
  [1.394,0,-.001,.2,.1,.98],[1.451,0,-.016,.089,.085,.9]],n)
 t.tube(edging,0,[[lo-.006,0,-.011,.19*v,.132,.84],[lo+.023,0,-.01,.198*v,.138,.94]],n)
 if(style===0){
  t.tube(edging,1,[[1.332,0,-.103,.113,.072,.79],[1.42,0,-.076,.157,.106],[1.473,0,-.051,.107,.096]],n)
  for(const s of [-1,1])t.line(sole,1,[[s*.042,1.423,.075],[s*.048,1.33,.126],[s*.056,1.263,.13]],.0035)
 }else t.tube(edging,1,[[1.42,0,-.006,.111,.099],[1.466,0,-.006,.084,.087]],n)
 if(t.far)return
 if(style!==0){
  const opening=[[1.194,.002,.115],[1.302,.036,.129],[1.356,.049,.115],
    [1.394,.056,.104],[1.42,.061,.101],[1.451,.057,.092]]
  for(const s of [-1,1]){
   const fold=opening.map(([h,a,b])=>[s*a,h,b-.134*a])
   for(let i=1;i<opening.length;i++){
    const [a,,z]=opening[i-1],[b,,Z]=opening[i]
    const patch=[[0,a,z],fold[i-1],fold[i],[0,b,Z]]
    t.panel(shirt,1,s>0?patch:patch.reverse())
   }
   t.line(edging,1,fold,.006,.005)
   t.line(edging,1,[[s*.068,1.449,.079],[s*.082,1.402,.092],[s*.066,1.356,.109],[s*.015,1.223,.119]],.008)
  }
  t.line(edging,1,[[0,1.192,.119],[0,1.112,.103],[0,1.013,.111]],.004)
  if(style===3||slim)for(const h of [1.182,1.104,1.021])t.oval(metal,1,.009,h,.111,.006,.006,.005,4)
 }else{
  t.line(edging,1,[[-.12,1.026,.079],[-.073,1.12,.101],[.073,1.12,.101],[.12,1.026,.079]],.004)
 }
 if(slim){
  t.line(pack,1,[[-.139,1.438,.027],[-.129,1.369,.089],[-.071,1.266,.127],
   [.044,1.14,.122],[.17,1.005,.062]],.014,.009)
  t.tube(pack,0,[[.833,.16,.082,.071,.035],[.864,.161,.078,.104,.049],
   [1.013,.161,.074,.094,.038],[1.027,.153,.076,.067,.037]],7)
  t.line(edging,0,[[.071,.956,.094],[.142,.946,.13],[.232,.953,.106]],.006)
  t.oval(metal,0,.149,.939,.129,.014,.013,.003,5)
 }else if(style!==3){
  for(const s of [-1,1]){
   t.line(pack,1,[[s*.116,1.28,-.17],[s*.132,1.417,-.095],[s*.142,1.435,.021],
    [s*.14,1.363,.082],[s*.137,1.264,.101],[s*.169,1.151,.022],[s*.139,1.096,-.116]],.021,.012)
   t.line(metal,1,[[s*.125,1.26,.113],[s*.15,1.259,.109]],.006)
  }
 }
}
function bag(t,style){
 if(style===1||style===3)return
 t.tube(pack,1,[[.992,0,-.171,.118,.056,.71],[1.039,0,-.175,.159,.086,.82],
   [1.31,0,-.168,.151,.084],[1.383,0,-.139,.111,.063]],t.far?5:9)
 if(!t.far){
  t.tube(edging,1,[[1.042,0,-.226,.12,.048],[1.17,0,-.23,.118,.043],[1.205,0,-.209,.087,.04]],7)
  t.line(metal,1,[[-.087,1.156,-.259],[0,1.159,-.279],[.083,1.157,-.257]],.003)
  t.oval(sole,1,0,1.263,-.251,.033,.023,.005,6)
 }
}
function limbs(t,side,style){
 const k=side===-1?3:9,a=k+3,s=side*.19,r=side*.092,n=t.far?5:8
 const dark=style===3||style===1
 const knee=[.497,r,.004,.075,.086,.86,k+1,.41]
 const rows=[[.101,r,.001,.061,.061,.72,k+1,1],[.223,r,-.007,.059,.061,.94,k+1,1],
  [.337,r,-.013,.069,.081,.93,k+1,1],[.454,r,.004,.072,.077,.88,k+1,.91],
  knee,[.549,r,-.002,.077,.078,.96,k+1,.11],[.723,r,-.007,.088,.098,.97],
  [.896,r,-.014,.093,.106,.83],[.955,r,-.014,.084,.1,.84,0,.84]]
 t.tube(pants,k,t.far?[rows[0],rows[3],knee,rows[5],rows[8]]:rows,n)
 // Distinct heel, tapered last, contrasting rubber sole and a raised tongue.
 t.tube(dark?ink:sole,k+2,[[0,r,.053,.053,.119,.61],[.019,r,.053,.061,.126,.9],[.031,r,.053,.059,.124]],n)
 t.tube(shoe,k+2,[[.029,r,.052,.058,.124],[.062,r,.046,.059,.117],[.112,r,-.002,.055,.067]],n)
 if(!t.far){
  t.tube(pants,k+1,[[.088,r,0,.057,.057,.78],[.128,r,-.003,.066,.068,1.1]],n)
  for(let j=0;j<3;j++)t.line(dark?edging:sole,k+2,
   [[r-.027,.097-j*.009,.063+j*.019],[r,.103-j*.009,.069+j*.019],[r+.027,.097-j*.009,.063+j*.019]],.003)
  if(!dark)t.line(sole,k+2,[[r+side*.055,.046,.091],[r+side*.056,.071,.04],[r+side*.051,.079,.007]],.005)
 }
 const sleeve=[
  [.841,s,.003,.044,.048,.81,a+1,1],[.967,s,-.003,.057,.063,1,a+1,1],
  [1.071,s,-.005,.056,.062,.84,a+1,.93],[1.094,s,.001,.06,.067,.96,a+1,.51],
  [1.142,s,.003,.061,.066,.96,a+1,.04],[1.315,s,-.004,.066,.078,.99],
  [1.388,s,-.004,.062,.069,.97],[1.424,s-.013*side,-.003,.035,.048,.98,1,.56]]
 t.tube(coat,a,t.far?[sleeve[0],sleeve[2],sleeve[3],sleeve[4],sleeve[6],sleeve[7]]:sleeve,n)
 t.tube(edging,a+1,[[.822,s,.001,.039,.04],[.864,s,-.003,.048,.053]],n)
 if(t.far)t.tube(skin,a+2,[[.689,s,.009,.025,.018,.92],[.765,s,.005,.038,.024],[.837,s,.003,.027,.021,.83]],4)
 if(!t.far){
  t.tube(skin,a+2,[[.748,s,0,.038,.014,.92],[.769,s,0,.044,.021],
   [.804,s,.002,.035,.022],[.837,s,.003,.027,.021,.86]],7)
  // Thumb is on the medial side when the waving palm faces the viewer.
  t.tube(skin,a+2,[[.741,s-side*.064,-.009,.007,.006,.86],
    [.752,s-side*.062,-.008,.011,.011],[.78,s-side*.047,-.005,.014,.012],
    [.798,s-side*.029,0,.012,.013,.94]],5)
  for(let j=0;j<4;j++){
   const x=s+side*(j-1.5)*.019,d=[.063,.074,.068,.055][j]
   const spread=side*(j-1.5)*.004
   t.tube(skin,a+2,[[.756-d,x+spread,-.009,.006,.006,.93],
    [.763-d,x+spread,-.007,.0085,.0082],[.758-d*.48,x+spread*.48,-.002,.0094,.009],
    [.758,x,0,.01,.011,.96]],5)
  }
  if(style===2)t.tube(shirt,a,[[1.226,s,-.001,.066,.074],[1.243,s,-.001,.066,.074]],n)
 }
}
// A four-wheel cabin case. It follows the free wrist, but the shell stays
// upright and the wheels use the same independent floor profile as the feet.
function luggage(t){
 const k=15
 function rounded(y0,y1,x,z,w,d,c,r=.026){
  const ring=[[w-r,d],[-w+r,d],[-w,d-r],[-w,-d+r],[-w+r,-d],
              [w-r,-d],[w,-d+r],[w,d-r]]
  const side=h=>ring.map(([a,b])=>[x+a,h,z+b])
  const high=side(y1),low=side(y0)
  for(let i=0;i<8;i++){
   const j=(i+1)%8
   t.panel(c,k,[low[i],high[i],high[j],low[j]],i%2?.86:1)
  }
  t.panel(c,k,high.reverse(),1.03);t.panel(c,k,low,.65)
 }
 rounded(.05,.546,.02,0,.117,.166,pack)
 rounded(.059,.538,.022,0,.014,.169,edging,.009)
 for(const side of [-1,1]){
  const z=.075*side
  t.tube(metal,k,[[.541,0,z,.008,.009],[.802,0,z,.008,.009]],4)
  if(!t.far){
   for(const x of [-.068,.105]){
    t.oval(ink,k,x,.033,.131*side,.017,.031,.03,6)
    t.oval(metal,k,x+.013,.033,.131*side,.008,.016,.016,5)
   }
   t.line(edging,k,[[.021,.545,.167*side],[.021,.421,.167*side],[.021,.056,.167*side]],.008)
  }
 }
 if(!t.far){
  for(const x of [-.098,.137])for(let i=-2;i<=2;i++)
   t.line(pack,k,[[x,.106,i*.051],[x,.489,i*.051]],.009,.008)
  t.panel(metal,k,[[.142,.326,-.022],[.142,.369,-.022],[.142,.369,.022],[.142,.326,.022]])
  t.line(edging,k,[[.051,.551,-.045],[.051,.572,-.04],[.051,.572,.04],[.051,.551,.045]],.008)
 }
 rounded(.786,.807,0,0,.013,.087,ink,.007)
}
export function body(style,far=false,accessorize=null){
 const t=new Tailor(far)
 const cut=style===traveler?0:style
 portrait(t,cut);torso(t,cut);bag(t,cut)
 for(const s of [-1,1])limbs(t,s,cut)
 if(style===traveler)luggage(t)
 accessorize?.(t)
 const g=t.build()
 g.name='成都街头 · '+['连帽衫','斜挎包','鸭舌帽','针织衫','行李箱'][style]+(far?' 远景':' 近景')
 return g
}
