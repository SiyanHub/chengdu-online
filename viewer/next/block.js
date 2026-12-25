import * as T from 'three';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {config} from './render.js';

// Leave the source meshes untouched. Every object has an origin at its own ground reference.
function section(original,indices,offset){
 const g=new T.BufferGeometry(),ids=[],vertices=[],dict=new Map();
 for(const id of indices){
  if(!dict.has(id)){dict.set(id,vertices.length);vertices.push(id)}
  ids.push(dict.get(id))
 }
 g.setIndex(ids);
 for(const name of ['position','normal','color','uv']){
  const src=original.attributes[name];if(!src)continue;
  const n=src.itemSize,arr=new src.array.constructor(n*vertices.length);
  for(let j=0;j<vertices.length;j++){
   const k=vertices[j]*n;
   for(let i=0;i<n;i++)arr[n*j+i]=src.array[k+i]+(name==='position'?offset[i]:0)
  }
  g.setAttribute(name,new T.BufferAttribute(arr,n,src.normalized))
 }
 return g
}
function canvas(n){
 const c=document.createElement('canvas');c.width=c.height=n;return c.getContext('2d')
}
function paint(ctx,repeat){
 const tex=new T.CanvasTexture(ctx.canvas);tex.colorSpace=T.SRGBColorSpace;tex.flipY=false;
 if(repeat)tex.wrapS=tex.wrapT=T.RepeatWrapping;
 return tex
}
function fronts(tower){
 const ctx=canvas(128),box=(c,x,y,w,h)=>{ctx.fillStyle=c;ctx.fillRect(x,y,w,h)};
 box('#ffffff',0,0,128,128);
 if(tower){
  box('#b6d9f1',2,3,124,122);box('#88a4b4',3,4,122,19);box('#65889f',2,23,124,2);
  box('#dcecf6',5,5,2,118);box('#8ca8bb',123,5,2,119);
  box('#557889',4,120,121,5)
 }else{
  box('#b1b3b1',20,30,88,74);box('#788383',24,33,80,68);
  const grad=ctx.createLinearGradient(0,34,0,99);
  grad.addColorStop(0,'#516368');grad.addColorStop(.7,'#788e92');grad.addColorStop(1,'#4b5c63');
  box(grad,26,35,76,64);box('#d1d6d4',62,34,3,66);box('#c2cccb',25,77,77,2);
  box('#dfdfde',17,28,94,5);box('#c5c2bd',8,7,112,3)
 }
 const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.72,map:paint(ctx,true)});
 mat.name=tower?'玻璃幕墙示意':'窗格示意';return mat
}
export async function saveBlock(tiles,row,crs){
 const x=32*Math.round(row[10]/32),n=32*Math.round(row[11]/32),h=row[9];
 const inside=(e,r)=>e>=x-256&&e<x+256&&r>=n-256&&r<n+256;
 const nearby=[];
 for(const [key,t] of Object.entries(tiles.cfg.tiles)){
  const [i,j]=key.split('_').map(Number);
  if(Math.abs(i*4096-x)>=2304||Math.abs(j*4096-n)>=2304)continue;
  const tile=tiles.tiles.get(key);
  if(!tile?.land||(t[3]&&!tile.blocks))throw Error('请先居中查看，等周围建筑加载完成再导出');
  nearby.push(tile)
 }
 if(!nearby.length)throw Error('请先居中查看这栋楼');
 if(tiles.inProgress)nearby.push({land:{children:tiles.inProgress.children.filter(obj=>obj.visible)}});
 const scene=new T.Scene();scene.name='Chengdu · 512 m';
 scene.userData={east_m:x,north_m:n,elevation_EGM2008_m:h,crs,width_m:512,source:'OpenStreetMap contributors · Zheng et al. CBMF · 3D-GloBFP · CNBH · Copernicus DEM · ESA WorldCover 2021. See SOURCES.md',facades:config.windows.value?'Illustrative only':'None'};
 const flat=new T.MeshStandardMaterial({vertexColors:true,roughness:.8,side:T.DoubleSide});flat.name='原始体块';
 const road=new T.MeshStandardMaterial({color:0x8f9694,side:T.DoubleSide});road.name='桥面';
 const wall=fronts(false),glass=fronts(true),ctx=canvas(512);
 const base=new T.MeshStandardMaterial({map:paint(ctx,false)});base.name='道路与地表';
 const materials=[base,flat,road,wall,glass];
 try{
  for(const tile of nearby){
   for(const obj of [...tile.land.children,...(tile.blocks?.children||[])]){
    const g=obj.geometry,z=g.index.array,P=g.attributes.position,t=obj.position;
    const delta=[t.x-x,t.y+500-h,t.z+n],meta=obj.userData.rows;
    if(meta){
     let j=0;
     for(const rec of meta){
      const end=rec[0]*3;
      if(inside(rec[10],rec[11])){
       const rel=[rec[10]-x,rec[9]-h,n-rec[11]];
       const geo=section(g,z.subarray(j,end),delta.map((a,b)=>a-rel[b]));
       const C=geo.attributes.color;
       const mat=(!config.windows.value||rec[7]==='bridge'||rec[12]==='w1346091164')?flat:(C&&C.getZ(0)>C.getX(0)+.05?glass:wall);
       const mesh=new T.Mesh(geo,mat);
       mesh.name=(rec[2]?rec[2]+' · ':'')+rec[1];
       mesh.position.fromArray(rel);
       mesh.userData={source_id:rec[1],class:rec[7],height_m:rec[3],min_h_m:rec[4],height_src:rec[5],base_m:rec[9],floors_tag:rec[6],east_m:rec[10],north_m:rec[11],parent_osm:rec[12],cbmf_match:rec[13]};
       if(rec[14])mesh.userData.progress=rec[14];
       scene.add(mesh)
      }
      j=end
     }
    }else{
     const subset=[];
     for(let i=0;i<z.length;i+=3){
      const a=z[i],b=z[i+1],c=z[i+2];
      if(inside(t.x+(P.getX(a)+P.getX(b)+P.getX(c))/3,-t.z-(P.getZ(a)+P.getZ(b)+P.getZ(c))/3))subset.push(a,b,c)
     }
     if(!subset.length)continue;
     const geo=section(g,subset,delta),land=obj===tile.land.children[0];
     if(land){
      const p=geo.attributes.position,uv=geo.attributes.uv;
      for(let j=0;j<p.count;j++)uv.setXY(j,p.getX(j)/512+.5,p.getZ(j)/512+.5);
      ctx.drawImage(tile.land.userData.street.image,delta[0]-1792,delta[2]-1792,4096,4096)
     }
     const m=new T.Mesh(geo,land?base:road);m.name=obj.name;scene.add(m)
    }
   }
  }
  base.map.needsUpdate=true;
  const data=await new GLTFExporter().parseAsync(scene,{binary:true,onlyVisible:false});
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}));
  a.download='Chengdu_E'+x+'_N'+n+'_512m.glb';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
 }finally{
  scene.traverse(o=>o.geometry?.dispose());
  for(const mat of materials){mat.map?.dispose();mat.dispose()}
 }
}
