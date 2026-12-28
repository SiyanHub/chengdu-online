// Orthographic survey of the current game set. The colour pass is independent
// of lighting, time, hardware colour space and the heading of the flight camera.
// Temporary meshes share buffers, never materials, with the running scene.
import * as T from 'three'
const {round,floor,ceil,abs,hypot,min,max,sin,cos}=Math
const cap=(x,a,b)=>max(a,min(b,x))
const LAND=1,GREEN=2,STREET=3,BLOCK=4,DETAIL=5,COURT=6,WALK=7
function sheet(cfg,w,h){
 const [l,r,b,t]=cfg.bounds
 const renderer=cfg.host.renderer
 const target=new T.WebGLRenderTarget(w,h,{depthBuffer:true,stencilBuffer:false,generateMipmaps:false})
 const camera=new T.OrthographicCamera(l,r,-b,-t,1,840)
 camera.position.y=400;camera.rotation.x=-Math.PI/2
 const scene=new T.Scene()
 const palette=new Map()
 const glsl=key=>{
  if(!palette.has(key))palette.set(key,new T.ShaderMaterial({
   side:T.DoubleSide,blending:T.NoBlending,toneMapped:false,uniforms:{key:{value:key}},
   vertexShader:`
    varying vec3 world;
    varying vec3 norm;
    void main(){
      vec4 v=modelMatrix*vec4(position,1.);
      world=v.xyz;
      norm=mat3(modelMatrix)*normal;
      gl_Position=projectionMatrix*viewMatrix*v;
    }`,
   fragmentShader:`
    varying vec3 world;
    varying vec3 norm;
    uniform float key;
    void main(){
      float fixedY=floor(clamp(32.+world.y,0.,255.)*256.+.5);
      float slope=dot(norm,vec3(-.64,.25,-.59));
      gl_FragColor=vec4(key,floor(fixedY/256.),mod(fixedY,256.),127.+125.*slope)/255.;
    }`
  }))
  return palette.get(key)
 }
 const collect=(group,kind)=>{
  group.updateWorldMatrix(true,true)
  group.traverse(o=>{
   if(!o.isMesh||!o.geometry.attributes.position)return
   const code=typeof kind==='function'?kind(o):kind
   if(!code)return
   const p=new T.Mesh(o.geometry,glsl(code))
   p.matrixAutoUpdate=false;p.matrix.copy(o.matrixWorld);p.frustumCulled=false
   scene.add(p)
  })
 }
 collect(cfg.land,m=>/林地|绿化|草场|草地/.test(m.name)?GREEN:LAND)
 collect(cfg.blocks,BLOCK)
 collect(cfg.sports,COURT)
 collect(cfg.strips,m=>m.geometry.attributes.lane?STREET:0)
 for(const g of cfg.groups)collect(g,m=>m.userData.place?.use==='bridge'?WALK:DETAIL)
 const rgba=new Uint8Array(w*h*4)
 const old=renderer.getRenderTarget(),color=renderer.getClearColor(new T.Color()),alpha=renderer.getClearAlpha()
 const auto=renderer.autoClear
 try{
  renderer.setRenderTarget(target)
  renderer.setClearColor(0,0)
  renderer.autoClear=true
  renderer.render(scene,camera)
  renderer.readRenderTargetPixels(target,0,0,w,h,rgba)
 }finally{
  renderer.setRenderTarget(old)
  renderer.setClearColor(color,alpha);renderer.autoClear=auto
  for(const m of palette.values())m.dispose()
  target.dispose()
  cfg.host.wake()
 }
 return rgba
}
function relief(data,w,h,kind,high,ctx){
 const tiles=ctx.createImageData(w,h),dest=tiles.data
 const ink=[[238,235,224],[238,234,219],[213,224,195],[255,253,246],[216,208,194],[195,185,167],[199,218,197],[191,164,130],[172,209,211],[228,223,206],[194,211,186]]
 const at=(x,y)=>cap(y,0,h-1)*w+cap(x,0,w-1)
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const k=x+y*w,code=kind[k],height=high[k]
  const [r,g,b]=ink[code]
  const a=at(x-1,y),u=at(x,y-1),e=at(x+1,y),s=at(x,y+1)
  let shade=0
  if(code===4||code===5||code===7){
   const rim=min(high[a],high[u],high[e],high[s])
   shade=(data[((h-1-y)*w+x)*4+3]-157)*.137
   if(height-rim>1.9)shade-=20
   else if(abs(high[a]-height)>.92||abs(high[u]-height)>.92)shade+=9
  }else if(code===STREET){
   if([a,u,e,s].some(i=>kind[i]!==STREET))shade-=21
  }else if(code===8){
   if(kind[a]!==8||kind[u]!==8)shade-=19
   else if((y+round(2*sin(x*.119)))%17===0&&(x+y*7)%32<20)shade+=11
  }
  if(high[at(x-3,y-4)]>height+2)shade-=20
  else if(high[at(x-5,y-7)]>height+4)shade-=10
  else if(high[at(x-8,y-10)]>height+7)shade-=5
  const dst=k*4
  dest[dst]=r+shade;dest[dst+1]=g+shade;dest[dst+2]=b+shade*.89;dest[dst+3]=255
 }
 ctx.putImageData(tiles,0,0)
}
function treeCanopy(cfg,context,factor,kind,w,h){
 const [l,,b]=cfg.bounds
 const crown=(x,y,d,fill)=>{
  context.beginPath();context.arc(x,y,d,0,Math.PI*2);context.fillStyle=fill;context.fill()
 }
 for(const g of cfg.groups)for(const mesh of g.children){
  const group=mesh.userData.place?.planting
  if(!group)continue
  for(const [x,n,y,height,radius]of group){
   const a=(x-l)*factor,c=(-n-b)*factor
   const q=kind[floor(a)+w*floor(c)]
   if(!q||q===BLOCK||q===DETAIL||q===STREET||q===8||!Number.isFinite(radius))continue
   const d=cap(radius,1.08,5.5)*factor*.88
   crown(a+d*.22,c+d*.27,d*1.09,'#49653f24')
   crown(a,c,d,'#9eb888e0')
   crown(a-d*.17,c-d*.24,d*.77,'#b4ca9c')
  }
 }
}
export function districtPrint(cfg){
 const [l,r,b,t]=cfg.bounds
 const factor=min(3.8,(innerWidth<710?1248:1728)/max(r-l,t-b))
 const w=ceil((r-l)*factor),h=ceil((t-b)*factor)
 const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h
 const context=canvas.getContext('2d',{alpha:false})
 const kind=new Uint8Array(w*h),high=new Float32Array(w*h)
 const rgba=sheet(cfg,w,h),{ht,district}=cfg.host
 const train=district==='east'
 let visible=0
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const p=x+y*w,a=((h-y-1)*w+x)*4,q=rgba[a],height=rgba[a+1]+rgba[a+2]/256-32
  const e=l+(x+.5)/factor,n=-(b+(y+.5)/factor)
  if(q)visible++
  high[p]=q?height:0
  let code=q
  if(q===DETAIL&&!train){
   const relative=height-ht(e,n)
   code=relative>2.5?DETAIL:relative>.72?10:9
  }
  if(district==='jinli'&&cfg.host.foot.mask.water(e,-n)&&q!==WALK&&q!==DETAIL)code=8
  if(train&&q===DETAIL&&height<18)code=9
  kind[p]=code
 }
 if(!visible)throw new Error('No geometry in district print')
 relief(rgba,w,h,kind,high,context)
 treeCanopy(cfg,context,factor,kind,w,h)
 const sample=(x,n)=>{
  const i=floor((x-l)*factor),j=floor((-n-b)*factor)
  if(i<0||j<0||i>=w||j>=h)return null
  const k=j*w+i,c=kind[k]
  if(!c)return null
  return {x,n,y:high[k],type:c,obstacle:c===8||c===DETAIL||c===BLOCK,road:c===STREET}
 }
 return {canvas,sample}
}
