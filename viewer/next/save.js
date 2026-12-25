// Preserve the picked geometry, with its pivot at footprint centroid and source attributes in extras.
export function saveFeature(mesh,rows,k,group){
 const row=rows[k],key=row[12]||row[1],src=mesh.geometry,members=[];
 let prev=0;
 for(const item of rows){
  if((group&&(item[12]||item[1])===key)||item===row)members.push([prev,item[0]*3,item]);
  prev=item[0]*3
 }
 const remap=new Map,ids=[],orig=[];
 for(const [a,b] of members)for(let j=a;j<b;j++){
  const index=src.index.array[j];
  if(!remap.has(index)){remap.set(index,orig.length);orig.push(index)}
  ids.push(remap.get(index))
 }
 const material={name:'Architectural volume',doubleSided:true,pbrMetallicRoughness:{metallicFactor:0,roughnessFactor:.75}};
 const baseX=row[10],baseN=row[11],baseH=row[9],title=row[2]||key;
 const extra={east:baseX,north:baseN,baseEGM2008:baseH,sourceId:row[1],height_m:row[3],minHeight_m:row[4],method:row[5],parent:row[12],records:members.map(m=>m[2][1])};
 if(row[14])extra.progress=row[14];
 const doc={asset:{version:'2.0',generator:'Chengdu Online',copyright:'OpenStreetMap contributors · CBMF Zheng et al. · 3D-GloBFP · Copernicus DEM · CNBH-10m. See SOURCES.md'},scene:0,scenes:[{nodes:[0]}],nodes:[{mesh:0,name:title,extras:extra}],meshes:[],materials:[material],buffers:[],bufferViews:[],accessors:[]};
 const chunks=[];
 let size=0;
 function add(buf,width,min,max){
  const i=doc.bufferViews.length;
  doc.bufferViews.push({buffer:0,byteOffset:size,byteLength:buf.byteLength,target:width===1?34963:34962});
  doc.accessors.push({bufferView:i,componentType:width===1?5125:5126,count:buf.length/width,type:width===1?'SCALAR':'VEC'+width,min,max});
  chunks.push(buf);size+=buf.byteLength;return i
 }
 const attributes={};
 for(const [name,semantic] of Object.entries({position:'POSITION',normal:'NORMAL',color:'COLOR_0',uv:'TEXCOORD_0'})){
  const attr=src.getAttribute(name);if(!attr)continue;
  const w=attr.itemSize,buf=new Float32Array(w*orig.length),mn=[Infinity,Infinity,Infinity],mx=[-Infinity,-Infinity,-Infinity];
  for(const [j,index] of orig.entries())for(let u=0;u<w;u++){
   let v=attr.getComponent(index,u);
   if(name==='position'){
    v+=[mesh.position.x-baseX,mesh.position.y-baseH+500,mesh.position.z+baseN][u];
    if(u===1&&row[7]!=='bridge'){
     if(v<0.005)v=0;
     if(Math.abs(v-row[3])<.006)v=row[3];
    }
   }
   buf[j*w+u]=v;
   if(name==='position'){mn[u]=Math.min(mn[u],buf[j*w+u]);mx[u]=Math.max(mx[u],buf[j*w+u])}
  }
  attributes[semantic]=name==='position'?add(buf,w,mn,mx):add(buf,w)
 }
 doc.meshes.push({primitives:[{attributes,indices:add(Uint32Array.from(ids),1),material:0}]});
 doc.buffers.push({byteLength:size});
 const js=new TextEncoder().encode(JSON.stringify(doc)),pad=new Uint8Array((4-js.byteLength%4)%4).fill(32),jl=js.byteLength+pad.byteLength;
 const blob=new Blob([new Uint32Array([0x46546c67,2,28+jl+size,jl,0x4e4f534a]),js,pad,new Uint32Array([size,0x004e4942]),...chunks],{type:'model/gltf-binary'});
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=(title+'_'+(group?key:row[1])).replace(/[\\/:*?"<>|]/g,'-')+'.glb';
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
