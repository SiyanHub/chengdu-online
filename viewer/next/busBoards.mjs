import * as T from 'three'
import {stops} from './busTrack.mjs'
import {env} from './atmosphere.js'

export function artwork(width,height,paint){
 const canvas=document.createElement('canvas')
 canvas.width=width;canvas.height=height
 const g=canvas.getContext('2d',{alpha:false})
 paint(g,width,height)
 const texture=new T.CanvasTexture(canvas)
 texture.colorSpace=T.SRGBColorSpace
 texture.anisotropy=4
 const material=new T.MeshBasicMaterial({map:texture,toneMapped:false})
 const draw=fn=>{fn(g,width,height);texture.needsUpdate=true}
 return {material,draw}
}

export function lettering(g,value,x,y,size,color,align='left',limit=2100){
 g.textAlign=align;g.textBaseline='middle';g.fillStyle=color
 g.font='700 '+size+'px "Microsoft YaHei","Segoe UI",sans-serif'
 g.fillText(value,x,y,limit)
}
export function panel(root,art,x,y,z,w,h,yaw){
 const mesh=new T.Mesh(new T.PlaneGeometry(w,h),art.material)
 mesh.position.set(x,y,z);mesh.rotation.y=yaw
 root.add(mesh)
 return mesh
}

function diagram(point){
 return (g,w,h)=>{
  g.fillStyle='#f7f3e9';g.fillRect(0,0,w,h)
  g.fillStyle='#07595d';g.fillRect(0,0,w,168)
  lettering(g,'1 路',w/2,85,100,'#ffefd0','center')
  lettering(g,'锦里  →  盐市口',w/2,228,46,'#104f4f','center',w-48)
  g.fillStyle='#16786e';g.fillRect(61,322,9,550)
  stops.forEach(({name},i)=>{
   const y=322+i*110
   const active=i===point.index
   g.fillStyle=active?'#da5b31':'#156669'
   g.beginPath();g.arc(65,y,active?26:15,0,Math.PI*2);g.fill()
   if(active){
    g.fillStyle='#fffaf3';g.beginPath();g.arc(65,y,10,0,Math.PI*2);g.fill()
   }
   lettering(g,name,107,y,active?45:42,active?'#c84f2d':'#183c41','left',w-133)
  })
  lettering(g,'游戏班次  /  区间体验',w/2,968,34,'#55635c','center',w-54)
 }
}
function canopy(point){
 return (g,w,h)=>{
  g.fillStyle='#084b51';g.fillRect(0,0,w,h)
  g.fillStyle='#efbb68';g.fillRect(0,0,214,h)
  lettering(g,'1 路',107,72,75,'#133d40','center')
  lettering(g,point.name,276,72,73,'#f7f3e8','left',656)
  lettering(g,point.index===stops.length-1?'区间终点':'往  盐市口  →',w-55,72,49,'#d9eee5','right')
 }
}

// Reuse the real shelter origin and rotation from the local street layer.
// Only its two sign faces need new geometry. The bench remains interactive.
export class BusBoards{
 constructor(host){this.host=host}
 update(){
  const {foot,streets,scene}=this.host
  const {x,z}=foot.eye
  const stop=stops.find(p=>(p.x-x)**2+(p.z-z)**2<142**2)
  if(!stop||document.getElementById('streets')?.checked===false){this.clear();return}
  if(this.stop!==stop||this.token!==streets.token||!this.tile?.visible){
   this.clear()
   for(const group of streets.loaded.values()){
    if(!group.visible)continue
    const o=group.children[0].position,b=group.userData.props
    if(Math.abs(o.x-stop.x)>2068||Math.abs(o.z-stop.z)>2068)continue
    for(let i=0;i<b.length;i+=8){
     if(b[i+4]!==12||Math.hypot(b[i]+o.x-stop.x,b[i+2]+o.z-stop.z)>.13)continue
     const root=this.root=new T.Group()
     root.name='1 路 · '+stop.name
     root.position.set(o.x+b[i],b[i+1],o.z+b[i+2])
     root.rotation.y=-b[i+3]
     this.tile=group;this.stop=stop;this.token=streets.token
     this.height=b[i+1]
     panel(root,artwork(512,1024,diagram(stop)),-3.713,1.89,-.737,.812,1.824,Math.PI)
     panel(root,artwork(1536,144,canopy(stop)),0,2.56,-1.076,6.33,.566,Math.PI)
     scene.add(root)
     this.host.wake()
     return
    }
   }
  }
  if(this.root)for(const panel of this.root.children)panel.material.color.setScalar(.9-env.uNight.value*.42)
 }
 clear(){
  if(!this.root)return
  disposeTree(this.root)
  this.root=this.stop=this.tile=null
 }
}

export function disposeTree(root){
 const materials=new Set(),geometry=new Set()
 root.traverse(m=>{if(m.isMesh){geometry.add(m.geometry);materials.add(m.material)}})
 root.removeFromParent()
 for(const g of geometry)g.dispose()
 for(const m of materials){m.map?.dispose();m.dispose()}
}
