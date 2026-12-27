import {apartmentCode} from './aptstyle.mjs'
import {citySurface} from './engine.mjs'
import {wallIndex} from './wall.mjs'
import * as THREE from 'three';
const T=THREE;
export const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const config={windows:{value:1},source:{value:0}};
export const get=async path=>{const r=await fetch(path);if(!r.ok)throw Error(path+' '+r.status);return r};
export async function texture(src){
 const bitmap=await createImageBitmap(typeof src==='string'?await (await get(src)).blob():src);
 const t=new T.Texture(bitmap);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;t.needsUpdate=true;return t
}
export function dispose(root){
 const maps=new Set,materials=new Set;
 root.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material)materials.add(o.material)});
 for(const m of materials){if(m.map)maps.add(m.map);m.dispose()}
 if(root.userData.satellite)maps.add(root.userData.satellite);
 if(root.userData.street)maps.add(root.userData.street);
 if(root.userData.field)maps.add(root.userData.field);
 if(root.userData.control)maps.add(root.userData.control);
 for(const m of maps){m.image?.close?.();m.dispose()}
 root.removeFromParent();
}
import {mkFacade} from './facade.js';
export async function fieldData(path){
 const bitmap=await createImageBitmap(path instanceof Blob?path:await (await get(path)).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 return fieldTexture(bitmap)
}
export function fieldTexture(bitmap){
 const t=new T.Texture(bitmap);t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=T.NearestFilter;t.colorSpace=T.NoColorSpace;t.needsUpdate=true;return t
}
export const sourceCode=s=>['doc','osm'].includes(s)?1:['cb','match','grid'].includes(s)?2:s==='floor'?3:['blend','narrow','thin','near','sky'].includes(s)?5:4;
const homeClass=new Set(['apartments','house','residential','detached','bungalow','semidetached_house','terrace','dormitory']);
export async function readGLB(path,metadata,tint,attrs,field,subform,provided){
 // Our files use an embedded JPEG and aligned, uncompressed glTF buffer views.
 const buf=provided??await (await get(path)).arrayBuffer();
 const v=new DataView(buf),len=v.getUint32(12,true);
 if(v.getUint32(0,true)!==0x46546c67||v.getUint32(8,true)!==buf.byteLength)throw Error('GLB 文件不完整 '+path);
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,len))),off=28+len;
 function acc(id){
  const a=doc.accessors[id],b=doc.bufferViews[a.bufferView],size=({SCALAR:1,VEC2:2,VEC3:3,VEC4:4})[a.type];
  const cls=({5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType];
  return new T.BufferAttribute(new cls(buf,off+b.byteOffset+(a.byteOffset||0),a.count*size),size,!!a.normalized)
 }
 const obj=new T.Group;obj.userData.field=field;
 const mats=await Promise.all(doc.materials.map(async m=>{
  const p=m.pbrMetallicRoughness;
  if(metadata)return mkFacade(config,field);
  const opts={color:new T.Color(...p.baseColorFactor.slice(0,3)),side:m.doubleSided?T.DoubleSide:T.FrontSide};
  if(p.baseColorTexture){
   const b=doc.bufferViews[doc.images[doc.textures[p.baseColorTexture.index].source].bufferView];
   opts.map=await texture(new Blob([new Uint8Array(buf,off+b.byteOffset,b.byteLength)],{type:'image/jpeg'}));
   obj.userData.street=opts.map
  }
  return new T.MeshLambertMaterial(opts)
 }));
 for(const node of doc.nodes){
  const p=doc.meshes[node.mesh].primitives[0],g=new T.BufferGeometry();
  for(const [k,id] of Object.entries(p.attributes))g.setAttribute(({POSITION:'position',NORMAL:'normal',TEXCOORD_0:'uv',COLOR_0:'color',_LUMEN:'lamp',_LANE:'lane'})[k],acc(id));
  g.setIndex(acc(p.indices));
  if(!p.attributes.NORMAL&&p.attributes.NORMAL!==0)g.computeVertexNormals();
  if(metadata){
   const z=g.index.array,normal=g.attributes.normal.array,uv=g.attributes.uv.array;
   let j=0,offset=0,q=0;const groups=new Map(),P=g.attributes.position.array;
   const count=g.attributes.position.count;
   const rust=citySurface(metadata,attrs,tint,subform,z,P,normal,uv,sourceCode,homeClass)
   const {klass,housing,form,roof,units,arch}=rust??{klass:new Uint8Array(count),housing:new Uint8Array(count),form:new Uint8Array(count),roof:new Uint8Array(count*4),units:new Uint8Array(count*4),arch:new Uint8Array(count*4)}
   if(rust){
    g.userData.picking=rust.boxes
    obj.userData.wallOffsets=rust.wallOffsets;obj.userData.wallBases=rust.wallBases
   }
   for(const row of metadata){
    if(row[12]){
     const it=groups.get(row[12])||{total:0,highest:0};
     it.total++;it.highest=Math.max(row[3],it.highest);groups.set(row[12],it);
    }
    if(rust)continue
    const s=(row[1]==='w475895964'||row[1]==='w475895965')?0:sourceCode(row[5]);
    const hc=row[7]==='cbResidential'?1:homeClass.has(row[7])?2:0;
    const style=attrs[q],epoch=attrs[q+1],shape=attrs[q+2],seed=attrs[q+3],floors=attrs[q+4],rise=attrs[q+5];q+=6;
    // Building-local roof basis and side length as a fraction of the main frontage.
    let longest=0,theta=0;
    for(let f=j;f<row[0]*3-5;f+=3){
     let id=wallIndex(z,f,P),o=id*3;if(id===-1)continue;
     let dx=P[o+3]-P[o],dz=P[o+5]-P[o+2],u=dx*dx+dz*dz;
     if(u>longest){longest=u;theta=Math.atan2(dz,dx)}
     f+=3
    }
    let angle=Math.round(255*((theta/Math.PI+2)%1));
    let unitSeed=(Math.imul(Math.round(row[10]*3.7),569)^Math.imul(Math.round(row[11]*2.8),737))&255;
    let span=Math.max(1,Math.round(Math.sqrt(longest)/2.65));
    const appearance=apartmentCode(subform?.[offset>>2]||0,style,seed,epoch);
    for(let e=row[0]*3;j<e;j++){
     const v=z[j];klass[v]=s;housing[v]=hc;form[v]=appearance;
     const o=4*v;arch[o]=style;arch[o+1]=epoch;arch[o+2]=shape;arch[o+3]=seed;
     const id=v-(v%6)+3;
     units[o]=Math.abs(normal[v*3+1])<.01&&v%6>=2&&uv[id*2]>0?Math.min(255,Math.round(uv[id*2])):0;
     units[o+1]=floors;units[o+2]=units[o]?unitSeed:rise;units[o+3]=units[o]?Math.min(255,Math.round(255*units[o]/span)):angle;
     if(tint&&tint[offset+3]&&normal[3*v+1]>.4){
      const a=4*v;roof[a]=tint[offset];roof[a+1]=tint[offset+1];roof[a+2]=tint[offset+2];roof[a+3]=tint[offset+3];
     }
    }
    offset+=4;
   }
   g.setAttribute('arch',new T.BufferAttribute(arch,4));
   g.setAttribute('units',new T.BufferAttribute(units,4));
   obj.userData.style=attrs;obj.userData.groups=groups;
   g.setAttribute('evidence',new T.BufferAttribute(klass,1));
   g.setAttribute('roofTone',new T.BufferAttribute(roof,4,true));
   g.setAttribute('form',new T.BufferAttribute(form,1));
   g.setAttribute('housing',new T.BufferAttribute(housing,1));
  }
  const m=new T.Mesh(g,mats[p.material]);m.name=node.name;
  if(node.translation)m.position.fromArray(node.translation);
  m.castShadow=!!metadata||node.name==='Decks'||node.name==='Anshun_Bridge';m.receiveShadow=true;
  m.userData.rows=metadata;
  if(node.extras?.slabs||node.extras?.overlaps)m.userData.panel=node.extras;
  if(node.extras?.detail){
   const r=node.extras,p=m.position;
   m.userData.place=r;
   if(r.oid)m.userData.rows=[[g.index.count/3,r.oid,node.name,r.extent,0,r.source||'roof',r.floors||0,r.use||'landmark',r.area||0,Number((500+p.y).toFixed(2)),p.x,-p.z,'','']];
  }
  if(node.extras?.phase){
   const r=node.extras,p=m.position;
   m.castShadow=true;m.material.vertexColors=true;
   m.userData.rows=[[g.index.count/3,r.sourceId,node.name,r.modelTop_m,0,'work',0,'work',r.footprint_m2,Number((500+p.y).toFixed(2)),p.x,-p.z,'','',r]];
  }
  if(node.name==='Decks'&&g.attributes.color)m.material.vertexColors=true;
  if(node.name==='Anshun_Bridge'){
   m.material.vertexColors=true;
   m.userData.rows=[[g.index.count/3,'w842690147','安顺廊桥',node.extras.height_m,0,'roof',2,'bridge',1429.6,Number((500+m.position.y).toFixed(2)),1926,-1732,'','']];
  }
  g.computeBoundingSphere();obj.add(m)
 }
 return obj
}
export {initScene} from './atmosphere.js';
