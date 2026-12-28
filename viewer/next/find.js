/** Pulse-free, offline address lookup. 256+32+1 small files keep the citywide
 * CBMF/OSM index off the startup path. The four nonnumeric derived IDs are explicit. */
import {get} from './render.js';
import {address} from './engine.mjs';
export const foldTitle=s=>String(s||'').normalize('NFKC').toLowerCase().replace(/[\s·•—\-，,、.。]/gu,'');
const tags=awaitData('tags'),names=awaitData('names'),references=awaitData('references');
function awaitData(k){
 return get('/city/v2/'+(k==='references'?'':'find/')+k+'.json').then(r=>r.json()).catch(()=>({}))
}
export function identify(q){
 const raw=String(q||'').normalize('NFKC').replace(/\s+/g,'').toLowerCase().replace(/^cbmf(\d)/,'c$1').replace(/^osm(?=[wr])/,'');
 return /^(?:[cwr]\d{1,10}|d:[a-z0-9-]{1,65})$/.test(raw)?raw:''
}
export class Gazetteer {
 constructor(){
  this.book={};this.refs={};this.names=[];this.blocks=new Map;
  this.ready=Promise.all([tags,names,references]).then(([extra,ids,ref])=>{
   this.book=extra;this.refs=ref;
   this.names=Object.entries(ids).map(([id,[title,x,n,h,key,r]])=>{
    let p=ref[id];return {title,x,n,h,key,r,id,match:foldTitle(title),alias:foldTitle([p?.research_name,p?.original?.[0]].join(' '))}
   }).filter(r=>r.match.length>=2&&!/^\d+$/.test(r.match));
  })
 }
 async at(id){
  await this.ready;
  id=identify(id);if(!id)return;
  if(Object.hasOwn(this.book,id)){
   const [title,x,n,h,key,r]=this.book[id];return {id,title,x,n,h,key,r}
  }
  if(id.startsWith('d:'))return;
  const f=id[0],value=Number(id.substring(1));
  const slot=f+(value%({w:32,r:1,c:256})[f]);
  if(!this.blocks.has(slot)){
   if(this.blocks.size>=6)this.blocks.delete(this.blocks.keys().next().value)
   this.blocks.set(slot,get('/city/v2/find/'+slot+'.bin').then(r=>r.arrayBuffer()).then(b=>new DataView(b)))
  }
  let buf;
  try{buf=await this.blocks.get(slot)}catch(e){this.blocks.delete(slot);throw e}
  const pos=address(buf,value)
  if(pos===-1)return
  for(let b=pos??0;b<buf.byteLength;b+=18){
   if(buf.getUint32(b,true)!==value)continue;
   const x=buf.getInt32(b+4,true)/100,n=buf.getInt32(b+8,true)/100,h=buf.getUint16(b+12,true)/10,
     key=buf.getInt8(b+14)+'_'+buf.getInt8(b+15),r=buf.getUint16(b+16,true)/10;
   return {title:this.names.find(q=>q.id===id)?.title|| (f==='c'?'CBMF '+value:'OSM '+id),id,x,n,h,key,r}
  }
 }
 matches(text,x,n){
  const q=foldTitle(text);if(!q)return [];
  const list=this.names.filter(b=>b.match.includes(q)||b.alias.includes(q))
  const score=b=>Number(b.match!==q)*3000+Number(!b.match.startsWith(q))*400+Math.sqrt(Math.hypot(b.x-x,b.n-n))*.62+b.match.length*7-Math.min(100,b.h)*.19;
  list.sort((a,b)=>score(a)-score(b))
  return list
 }
}
export function lookupObject(id,key,tiles,places){
 const retained=places.ghosts?.get(id)
 id=retained??id
 const buf=[];places.hit(buf)
 for(const m of buf)if(m.userData.rows[0]?.[1]===id||m.userData.place?.oid===id)return {object:m,faceIndex:0}
 if(places.replaced.has(id)){
  const target=buf.find(m=>m.userData.place?.replaces?.includes(id))
  if(target)return {object:target,faceIndex:0}
  return
 }
 const raw=tiles.tiles.get(key)?.blocks?.children?.[0],rows=raw?.userData.rows
 if(!rows)return
 const i=rows.findIndex(r=>r[1]===id)
 if(i<0)return
 const face={object:raw,faceIndex:i?rows[i-1][0]:0}
 if(retained){
  // Only the loaded, validated pair may redirect the camera. Keep the
  // original address database available to the source and housing views.
  const r=rows[i]
  face.retained={id,key,title:r[2]||'OSM '+id,x:r[10],n:r[11],h:r[3],r:Math.sqrt(r[8])}
 }
 return face
}
export function refLinks(ref,el){
 if(!ref)return;
 const dst=document.createElement('p')
 dst.className='links'
 const sites={'news.ifeng.com':'凤凰网 · 街区实景','sichuan.scol.com.cn':'四川在线','cbgc.scol.com.cn':'川观新闻','cd.esf.fang.com':'房天下相册','cd.zu.anjuke.com':'安居客','gy.esf.58.com':'本地楼盘资料','ysfp.com.cn':'印山辅拍 · 外景','wap.centanet.com':'中原地产','www.dongchengob.cn':'办公楼资料','www.focus.cn':'焦点','www.cdryrgf.cn':'楼宇资料','chuang.cdcyl.org.cn':'创业载体资料','i.ifeng.com':'凤凰网 · 实景','www.sohu.com':'搜狐 · 实景','m.leju.com':'乐居楼盘资料','house.leju.com':'乐居资料','static.sse.com.cn':'项目披露文件','cd.esf.58.com':'楼盘解读','m.fang.com':'房天下','ricem.tongji.edu.cn':'同济大学','www.600496.com':'精工钢构','www.architechcn.com':'幕墙分析','sybarite.com':'建筑设计','www.fieldoperations.net':'景观设计','www.gooood.cn':'项目实景','m.thepaper.cn':'设计方访谈','www.openstreetmap.org':'地图标注','www.cd-339.cn':'写字楼影像','www.txlsfgjds.cn':'建筑立面','www.thepaper.cn':'澎湃新闻','wap.alighting.cn':'照明工程','www.nsu.edu.cn':'校园平面图','nsu.edu.cn':'影像东软','lib.nsu.edu.cn':'华天图书馆','www.skyscrapercenter.com':'高层建筑中心','doi.org':'研究数据','www.swireproperties.com':'太古地产','pyarchitects.com':'建筑师事务所','www.rfchina.com':'富力集团','www.aedas.com':'Aedas','www.cabep.com.cn':'成都楼宇经济促进会','www.ly-jz.com':'幕墙工程','www.doka.com':'施工案例'}
 const used=new Set;
 for(const link of ref.links){
  const u=new URL(link)
  if(u.protocol!=='https:'||used.has(u.hostname))continue
  used.add(u.hostname)
  const a=document.createElement('a')
  a.textContent=(sites[u.hostname]||u.host)+' ↗';a.href=u.href;a.target='_blank';a.rel='noreferrer noopener'
  dst.append(a)
 }
 if(dst.children.length)el.append(dst)
}

// Numeric RG-height / B-feature field, generated directly from the metric model.
// Sample each proposed view at five heights and 5 lateral positions. Prefer
// low oblique views that see the entrance and both edges without crossing a roof.
const heights=new Map;
async function elevationField(key){
 if(heights.has(key))return heights.get(key);
 if(heights.size>1)heights.delete(heights.keys().next().value);
 const buffer=await (await get('/city/v2/field/'+key+'.png')).blob()
 const data=await createImageBitmap(buffer,{premultiplyAlpha:'none',colorSpaceConversion:'none'});
 const cv=document.createElement('canvas');const w=cv.width=data.width;cv.height=data.height;
 const c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(data,0,0);
 const pixels=c.getImageData(0,0,data.width,data.height).data;
 data.close();cv.width=cv.height=1
 const [i,j]=key.split('_').map(Number),minX=i*4096-w*2,maxN=j*4096+w*2;
 const grid=(x,n)=>{
  const a=Math.floor((x-minX)/4),b=Math.floor((maxN-n)/4)
  if(a<0||a>=w||b<0||b>=w)return 0
  let p=(a+b*w)*4;
  return (pixels[p]<<16)|(pixels[p+1]<<8)|pixels[p+2]
 };
 heights.set(key,grid);return grid
}
export async function freeView(item,size,terrain){
 const {x,n,key,h,r}=item,rad=Math.PI/180,ground=terrain(x,n);
 let grid;try{grid=await elevationField(key)}catch(e){return [-29,h>70?23:37]}
 const path=grid(x,n),own=path&255;
 const approx=(path>>8)*.1-1024-ground;
 const ignore=Math.abs(approx-h)<Math.max(3,h*.13);
 let best=-Infinity,plan;
 const tilt=h>70?23:h<6?38:31;
 for(const p of [tilt,tilt+10,tilt+20,tilt+30,70]){
  const range=Math.cos(p*rad)*size,y=Math.sin(p*rad)*size+h*.49;
  for(let i=0;i<32;i++){
   const a=((-29+11.25*(i%2===0?i/2:-(i+1)/2)+540)%360)-180;
   const sx=Math.sin(a*rad),sn=-Math.cos(a*rad);
   const cx=x+sx*range,cn=n+sn*range;
   const ob=grid(cx,cn);
   if((ob&&y<(ob>>8)*.1-1024-ground+2)||terrain(cx,cn)-ground+3>y)continue;
   let score=-Math.abs(p-tilt)*.34 - Math.abs(Math.sin((a+29)*.5*rad))*5.5;
   const step=Math.max(2,range/146),start=Math.max(2,r*.21)
   for(const alpha of [-.52,-.27,0,.27,.52]){
    let cutoff=0,xx=alpha*r*sn,nn=-alpha*r*sx;
    for(let dist=start;dist<range;dist+=step){
     const u=dist/range;
     const g=grid(x+dist*sx+xx*(1-u),n+dist*sn+nn*(1-u))
     if(g===0||(ignore&&(g&255)===own&&dist<r*1.65))continue;
     const other=(g>>8)*.1-1024-ground;
     if(dist<r*.44&&Math.abs(other-h)<2.1)continue;
     cutoff=Math.max(cutoff,(other+.91-y*u)/(1-u))
     if(cutoff>h+1)break
    }
    for(const level of [.08,.25,.51,.72,.92])if(cutoff<h*level)score+=(alpha===0?5:Math.abs(alpha)>.5?2:4)
   }
   if(score>best){plan=[a,p];best=score}
  }
 }
 return plan||[-29,tilt]
}
