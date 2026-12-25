import {allowedStreet} from './streets.js'
import {prop} from './streetobjects.mjs'
import {board} from './roadboards.mjs'
import {Lettering} from './letters.mjs'
import {Panels} from './workshop.mjs'
import {delta} from './mill.mjs'

// Supplied source imagery stays local. The geographic control mask and court
// SDF are resampled at the same pixel centres and baked by the Rust kernel.
export async function surfaceMap(file,tiles,center){
 const size=innerWidth>=730?1536:1024
 const canvas=document.createElement('canvas')
 canvas.width=canvas.height=size
 const ctx=canvas.getContext('2d',{willReadFrequently:true})
 ctx.imageSmoothingQuality='high'
 const m=file.core,len=size*size*4
 const ptr=m.cd_alloc(len*3)
 let base
 const layers=[d=>d.street.image,d=>d.control?.image,d=>d.court?.uCourt?.value?.image]
 for(const [i,layer]of layers.entries()){
  ctx.clearRect(0,0,size,size)
  for(const {land:t} of tiles){
   const raster=layer(t.userData)
   if(!raster)continue
   const v=delta(t.children[0].position.toArray(),center),r=size/512
   ctx.drawImage(raster,(v[0]-1792)*r,(v[2]-1792)*r,4096*r,4096*r)
  }
  const pixels=ctx.getImageData(0,0,size,size)
  new Uint8Array(m.memory.buffer,ptr+len*i,len).set(pixels.data)
  if(!i)base=pixels
 }
 if(!m.cd_paving(size,center[0],center[2]))throw Error('地表纹理大小有误')
 base.data.set(new Uint8Array(m.memory.buffer,ptr,len))
 ctx.putImageData(base,0,0)
 const png=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'))
 if(!png)throw Error('无法生成地表贴图')
 file.ground(new Uint8Array(await png.arrayBuffer()))
}
function foliage(file,canopy,center,inside){
 const openings=canopy.openings||[]
 const group=[]
 const put=(x,y,z,h,w,kind,seed,nd)=>{
  const v=seed*.00392156863,level=Math.min(2,Math.max(0,Math.floor(nd+1.5*v)))
  group.push(x-center[0],y-center[1],z-center[2],h,Math.min(w*1.19,h*.63),kind,v,level)
 }
 for(const [x,n,y,h,w,kind,seed]of canopy.sites||[])if(inside(x,-n))put(x,y,-n,h,w,kind,seed,.75)
 for(const feed of canopy.feeds.values()){
  if(!feed)continue
  const [x0,z0,a]=feed
  if(!inside(x0+2048,z0+2048,2048))continue
  for(let j=0;j<a.length;j+=6){
   if(a[j+3]<=0)continue
   const x=x0+a[j]*.2,z=z0+a[j+1]*.2
   if(!inside(x,z))continue
   if(openings.some(([e,n,w,t,c,s])=>Math.abs((x-e)*c-(z+n)*s)<w&&Math.abs(-(z+n)*c-(x-e)*s)<t))continue
   const h=.1*a[j+3],y=.2*a[j+2],width=(a[j+4]&255)*.05,seed=a[j+5]&255
   const hill=y>285||x< -33000
   const kind=hill&&seed>119?3:Math.sin(x*.008+z*.0065)+Math.cos(z*.017)>.95&&seed>198?2:seed<146?0:1
   put(x,y,z,h,width,kind,seed,(a[j+4]>>8)/31)
  }
 }
 if(!group.length)return
 file.send(7,file.node(0,'树木',{estimated:true,count:group.length/8}),Float32Array.from(group))
}
export function outdoors(file,tiles,center){
 const [cx,cy,cz]=center
 const inside=(x,z,extra=0)=>Math.abs(x-cx)<256+extra&&Math.abs(z-cz)<256+extra
 const {canopy,streets,sport,places}=tiles
 const sections={Pitches:'球场面层',Equipment:'球架与设施',Markings:'运动场划线'}
 for(const group of sport.loaded.values())if(group.visible){
  for(const m of group.children){
   const p=m.position
   if(!inside(p.x,p.z,2080))continue
   const node=file.node(0,sections[m.name]||m.name)
   file.mesh(node,m.geometry,0,m.geometry.index.count,delta(p.toArray(),center),{land:true,clip:256})
  }
 }
 const occupied=[]
 for(const g of places.groups.values())if(g.visible)for(const m of g.children){
  const zone=m.userData.place?.roadspace;if(zone)occupied.push(zone)
 }
 const panels=new Panels(file,0,'街灯、护栏与路标',center,3)
 const type=new Lettering(...tiles.cfg.fonts,240000)
 const write=(x,y,z,...args)=>type.add(x-cx,y-cy,z-cz,...args)
 for(const [key,g] of streets.loaded){
  if(!g.visible)continue
  const mesh=g.children[0],p=mesh.position
  if(!inside(p.x,p.z,2064))continue
  const n=file.node(0,'道路与交叉口',{markings:'按道路属性和交叉口间距推算'})
  file.mesh(n,mesh.geometry,0,mesh.geometry.index.count,delta(p.toArray(),center),{land:true,clip:256})
  const b=g.userData.props
  for(let i=0;i<b.length;i+=8){
   const x=p.x+b[i],z=p.z+b[i+2],id=b[i+4]
   if(id<=3||id===10||!inside(x,z)||!allowedStreet(x,z,id,occupied,places))continue
   prop(x,b[i+1],z,b[i+3],id,b[i+5],b[i+6],b[i+7],1,panels.box,panels.box)
  }
  for(const row of streets.plates[key]||[]){
   const [x,n]=row,road=streets.book.records[row[5]]
   if(!road||!inside(x,-n))continue
   if(occupied.some(([a,b,w,h,u,v])=>Math.abs((x-a)*u+(n-b)*v)<w&&Math.abs((x-a)*v-(n-b)*u)<h))continue
   board(panels.box,write,row,road)
  }
 }
 panels.flush()
 if(type.finish(null)){
  const id=file.node(0,'道路名称与方向',{estimated:true})
  file.mesh(id,type.geometry,0,type.k,[0,0,0])
 }
 if(canopy.valid)foliage(file,canopy,center,inside)
}
