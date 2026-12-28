import {level,runtime,startCore,usage} from './engine.mjs';
import landscapeTrim from './landscapes.json';
import * as T from 'three';
import {EarlyFrames} from './daybreak.mjs'
import {precache} from './warm.js'
import {Precincts} from './precinct.js'
import {ShopList} from './retail.mjs'
import {fontFiles} from './wordmarks.js'
import {Walking} from './walk.js';
import {LandingTool} from './landing.js'
import {Wayfinding,nearestStart} from './wayfinding.mjs';
import {landings} from './landings.mjs';
import {surfaceStats} from './field-loader.mjs'
import {Play} from './play.js'
import {Navigator} from './navigator.mjs'
import {driveIndex} from './driveIndex.mjs'
import {CabJob,cabJourney} from './cabJob.mjs'
import {DriveGuide} from './driveGuide.mjs'
import {EastRide,gatePose} from './eastRide.mjs'
import {BusRide} from './bus.mjs'
import {Flight} from './flight.mjs';
import {cityEngine} from './engine.mjs';
import {get,config,initScene,vec,sourceCode} from './render.js';
import {Tiles} from './stream.js';
import {exportsFor} from './parcel.js';
import {groundTextures,groundStyle,River} from './land.js';
import {Playing} from './playing.js';
import {Grounds} from './grounds.js';
import {outside} from './foyer.mjs'
import {Architecture,getStructure} from './instances.js';
import {Streets} from './streets.js';
import {Places,warmLandmarks} from './places.js';
import {towerLight} from './screens.js';
import {Canopy} from './trees.js';
import {local,wgs} from './geo.mjs';
const $=id=>document.getElementById(id),all=q=>Array.from(document.querySelectorAll(q));
import {Gazetteer,foldTitle,identify,lookupObject,refLinks,freeView} from './find.js';
import {atlas,icon,esc} from './atlas.js';
import {extraScenes,extraHeight,extraFov} from './itinerary.mjs';
all('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon));
const json=async u=>(await get('/city/'+u+'.json')).json();
const f=n=>n.toLocaleString('zh-CN');
const rad=Math.PI/180,clamp=T.MathUtils.clamp;
let dirty=true,raf=0,elapsed=0;
const wake=()=>{dirty=true};
async function main(){
 const city=get('/city/index.json').then(async r=>Object.assign(await r.json(),{kernel:r.headers.get('X-Chengdu-Engine')}))
 const [c,outline,dem,buf,fronts,fonts,storeListing,numbers,estates,trimDrives,trimSport,geometry,totals]=await Promise.all([city,json('borders'),json('elevation'),get('/city/elevation.bin').then(r=>r.arrayBuffer()),json('v2/fronts'),fontFiles(),json('v2/find/shops'),json('v2/precinct/numbers'),json('v2/precinct/guide'),json('v2/porches/trim'),json('v2/sport/prune'),json('v2/geometry'),json('v2/summary')]);
 await startCore(c.kernel,c,dem,buf)
 document.documentElement.dataset.engine=runtime()
 if(new URLSearchParams(location.search).has('qa'))window.cityCore=usage
 for(const patch of Object.values(landscapeTrim))
  for(const [key,indices] of Object.entries(patch))trimSport[key]=(trimSport[key]||[]).concat(indices);
 for(const [key,indices]of Object.entries(trimDrives))trimSport[key]=(trimSport[key]||[]).concat(indices);
 c.numbers=numbers;c.estates=estates;
 const retail=new ShopList(fronts,storeListing);let currentShop=null,currentRoad=null;
 c.detail=geometry;c.fronts=fronts;c.fonts=fonts;
 c.entries=totals.entries;c.fieldEncoding=totals.fieldEncoding;
 Object.assign(c.sources,{sky:'形体与影像等资料估高',estate:'小区资料与照片估高',blend:'多源楼高校正估值',narrow:'狭小轮廓按比例推算',thin:'按轮廓短边修正估值',near:'邻近同形建筑参照估值',photo:'参考照片比例估算',local:'地方公开资料',evidence:'建筑资料与轮廓推算',base:'据上段起点补回底座'});
 const h=new Int16Array(buf),[l,u,step,w,depth,m]=dem;
 function ht(x,y){
  const at=level(x,y);if(at!==undefined)return at
  const col=clamp((x-l)/step,0,w-1.01),row=clamp((u-y)/step,0,depth-1.01),a=Math.floor(col),b=Math.floor(row),i=b*w+a,r=col-a,s=row-b;
  return ((h[i]*(1-r)+h[i+1]*r)*(1-s)+(h[i+w]*(1-r)+h[i+w+1]*r)*s)/m
 }
 const {renderer,scene,camera,light,setTime,draw,pass}=initScene($('space'),wake),canvas=renderer.domElement;
 groundTextures(wake);
 const preview=new EarlyFrames(renderer,scene,camera)
 const linked=warmLandmarks(renderer,camera,scene,pass).then(()=>{performance.mark('city-landmark-shaders')})
 const keys=new Set()
 const ctr=new Flight(camera,canvas,ht,keys),aim=ctr.target;
 ctr.update()
 // Give close architectural views a street-height lens. Maintain the larger
 // terrain clearance for city-scale orbits and long-distance transitions.
 function eyeFloor(d){
  const t=clamp((d-25)/59,0,1)
  return ht(camera.position.x,-camera.position.z)+1.94+(8-1.94)*t*t*(3-2*t)
 }
 const tiles=new Tiles(scene,c,wake),canopy=new Canopy(scene,wake,renderer,trimSport),arch=new Architecture(scene,tiles,wake);
 const preparing=precache(renderer,scene,camera,pass,arch).then(()=>{performance.mark('city-core-shaders')})
 const wayfinding=new Wayfinding(get)
 const [transport,sportBook,courts,rivers]=await Promise.all(['v2/transport','v2/sport/summary','v2/courts/summary','v2/water'].map(json))
 const places=new Places(tiles),streets=new Streets(tiles,transport,wayfinding);
 const sport=new Playing(tiles,sportBook);
 const grounds=new Grounds(tiles,courts);
 Object.assign(tiles,{canopy,sport,grounds})
 const water=new River(renderer,camera,scene,tiles,rivers);
 const landmarks=c.spots.map(p=>p.slice()).concat(extraScenes),whole=landmarks.findIndex(row=>row[0]==='成都市域');
 const params=new URLSearchParams(location.search),capture=params.has('clean'),first=0;
 if(!params.has('original')){
  landmarks[0].splice(1,6,1484,-246,538,-152,17,113);
  landmarks[15].splice(1,6,-44849.57,25807.29,151,-40.17,10.65,11.46);
  landmarks[2].splice(1,6,2752.59,543.03,552,39,7.5,162);
  landmarks[1].splice(1,6,0,0,293,20,49,9.3);
  landmarks[5].splice(1,6,1926.35,-1732.16,103,72.65,7.8,9.2);
  landmarks[3].splice(1,6,-100,-8287,442,-91.9,11,105);
  landmarks[4].splice(1,6,-211.02,-9797.38,783,73.7,11,48);
  landmarks[6].splice(1,6,-1003.9,654.3,44,62,11,3.2);
  landmarks[7].splice(1,6,-1565,-1328,245,-14,33,4);
  landmarks[8].splice(1,6,7148,-3133,619,-97,20,28.7);
  landmarks[13].splice(1,6,-10460,-9440,2450,114,48,18);
 }
 let precincts;
 const atlasUI=atlas({spots:landmarks,visit,hide,resetSelection,style:hour=>{setTime?.(hour);wake()},capture,first});
 let foot,play,landingTool;
 let beforeFlight=null,lastFlightAt=-10000;
 let label='',destination=0,anim=null,mode='normal',mouse=null,selected,measure=false,ptA=null,line=null,hint='',hideHint;
 const gazetteer=new Gazetteer();
 let pendingFocus=null,matchSerial=0,focusSerial=0,framed=false;
 function frame(){
  const card=$('inspect')
  if(framed&&!card.hidden){
   const slot=card.getBoundingClientRect()
   const bottom=slot.width>=innerWidth*.7 && slot.top>innerHeight*.32;
   const x=bottom?0:(innerWidth-slot.x)*.464;
   const y=bottom?Math.max(0,(innerHeight-slot.top-90)*.49):0;
   camera.setViewOffset(innerWidth,innerHeight,x,y,innerWidth,innerHeight)
  }else if(camera.view?.enabled)camera.clearViewOffset()
  wake()
 }
 let posed=null,locations=[],currentIndex=0,lastSet='',lastRequest=0,isUser=false,oldLook=0,loading=true;
 const searchable=json('search').then(a=>{locations=retail.combine(a)}).catch(e=>console.warn('地点索引',e.message));

 const map=$('map'),ctx=map.getContext('2d'),unit=0.00174;
 const mapx=x=>(x+11500)*unit+map.width/2,mapy=y=>map.height/2-(y-11000)*unit;
 const outlinePath=new Path2D();
 function poly(list,path){
  for(const ring of list){
   ring.forEach(([x,y],n)=>n?path.lineTo(mapx(x),mapy(y)):path.moveTo(mapx(x),mapy(y)));path.closePath()
  }
 }
 poly(outline.outline,outlinePath);
 const districtsPath=new Path2D();Object.values(outline.districts).forEach(a=>poly(a,districtsPath));
 function inset(d){
  ctx.clearRect(0,0,map.width,map.height);ctx.fillStyle='#67747c';ctx.fill(outlinePath);ctx.strokeStyle='#ced7d4';ctx.lineWidth=1.4;ctx.stroke(districtsPath);ctx.strokeStyle='#faf7ee';ctx.stroke(outlinePath);
  const a=mapx(aim.x),b=mapy(-aim.z),r=Math.max(6,unit*d*.45);
  ctx.fillStyle='#fe89664d';ctx.strokeStyle='#ff8767';ctx.lineWidth=1.6;
  ctx.save();ctx.translate(a,b);ctx.rotate(-ctr.getAzimuthalAngle());
  ctx.fillRect(-r,-r*.72,r*2,r*1.44);ctx.strokeRect(-r,-r*.72,r*2,r*1.44);ctx.restore();
  ctx.beginPath();ctx.arc(a,b,5.7,0,2*Math.PI);ctx.fillStyle='#ff7751';ctx.fill();ctx.strokeStyle='#fff';ctx.lineWidth=2;ctx.stroke()
 }
 const boundLines=new T.Group(),lineMat=new T.LineBasicMaterial({color:0xfff6b4,transparent:true,opacity:.83,depthTest:false});
 for(const array of Object.values(outline.districts))for(const ring of array){
  let verts=ring.map(([x,y])=>vec(x,ht(x,y)+4,-y)),obj=new T.Line(new T.BufferGeometry().setFromPoints(verts),lineMat);
  obj.renderOrder=6;boundLines.add(obj)
 }
 scene.add(boundLines);boundLines.visible=false;
 function pin(text,x,n,z,region=false){
  const b=document.createElement('div');b.textContent=text;b.className='pin'+(region?' region':'');$('pins').append(b);
  return {b,p:vec(x,ht(x,n)+z,-n),text}
 }
 const signs=landmarks.filter((_,i)=>i!==whole).map(([name,x,y,d,rot,elev,z],i)=>pin(name,x,y,([265,5,350,225,132,22,26,28,35,30,32,29,32,32,6,25,10,50,50,75,406,374,...extraHeight])[i]||z));
 const reg=Object.entries(c.districts).map(([name,[x,n]])=>pin(name,x,n,20,true));
 const locator=pin('坐标定位',0,0,0);
 function pins(d){
  const names=d>35000?reg:signs;
  const occupied=[];
  locator.b.hidden=true;
  for(const p of [...reg,...signs])p.b.hidden=true;
  if(!($('labels').checked||d>35000||label===locator.text)||document.body.classList.contains('clean'))return;
  for(const p of (label===locator.text?[locator,...names]:[...names]).sort((a,b)=>(b.text===label)-(a.text===label))){
   if(p.text.endsWith('在建')&&(!tiles.showSites||!tiles.on))continue;
   const pos=p.p.clone().project(camera);
   if(pos.z>1||pos.z<-1||Math.abs(pos.x)>.98||Math.abs(pos.y)>.94)continue;
   const x=(pos.x+1)*innerWidth/2,y=(1-pos.y)*innerHeight/2-20;
   if(y<120||y>innerHeight-73||x<60||x>innerWidth-65)continue;
   if(occupied.some(([xx,yy])=>Math.abs(xx-x)<(names===reg?76:118)&&Math.abs(yy-y)<38))continue;
   if(names===signs&&p.p.distanceTo(aim)>Math.max(1500,d*1.65))continue;
   p.b.hidden=false;p.b.classList.toggle('hero',p.text===label);p.b.style.left=x+'px';p.b.style.top=y+'px';occupied.push([x,y])
  }
 }
 function hide(){
  $('layersPanel').hidden=true;$('matches').hidden=true;$('gallery').hidden=true;$('overview').hidden=true;$('hoverInfo').hidden=true
 }
 function flash(t,duration=2400){clearTimeout(hideHint);hint=t;$('status').textContent=t;$('status').hidden=false;hideHint=setTimeout(()=>{hint='';wake()},duration)}
 function resetSelection(){
  precincts?.close();pendingFocus=null;focusSerial++;
  if(framed){framed=false;frame()}
  if(selected){selected.removeFromParent();selected.geometry.dispose();selected.material.dispose();selected=null}
  $('inspect').hidden=true;wake()
 }
 function stopRuler(){
  if(line){line.removeFromParent();line.geometry.dispose();line.material.dispose();line=null}
  measure=false;ptA=null;$('ruler').classList.remove('sel');canvas.style.cursor='';hint='';wake()
 }
 const orbit=(d,a,p)=>vec(d*Math.sin(a)*Math.cos(p),d*Math.sin(p),d*Math.cos(a)*Math.cos(p));
 function go(name,x,n,d=1600,bearing=-23,pitch=42,e=15,duration=850,keep=false,lens=43){
  if(foot?.active)foot.stop(false);
  ctr.stop();keys.clear();landingTool?.stop();
  hide();stopRuler();if(!keep)resetSelection();
  if(matchMedia('(prefers-reduced-motion:reduce)').matches)duration=0;
  const b=vec(x,ht(x,n)+e,-n),end=orbit(d,bearing*rad,pitch*rad);
  posed=null;oldLook=e;label=name;lastSet='';if(currentShop?.title!==name)currentShop=null;currentRoad=null;
  all('#dests button').forEach(btn=>btn.classList.toggle('sel',btn.textContent===label));
  if(!duration){camera.fov=lens;camera.updateProjectionMatrix();aim.copy(b);camera.position.copy(b).add(end);anim=null;ctr.update()}
  else{
   const a=ctr.getAzimuthalAngle(),delta=Math.atan2(Math.sin(bearing*rad-a),Math.cos(bearing*rad-a));
   anim={start:performance.now(),duration,lens,startLens:camera.fov,from:aim.clone(),to:b,a,delta,startD:camera.position.distanceTo(aim),endD:d,p0:Math.PI/2-ctr.getPolarAngle(),p1:pitch*rad}
  }
  tiles.select(b,d,b.clone().add(end));wake()
 }
 function compose(i){
  const pose=[...landmarks[i]];
  if(i!==whole&&camera.aspect<1.15)pose[3]*=Math.min(2.1,Math.pow(1.15/camera.aspect,.66));
  if(i===whole)pose[3]=Math.max(pose[3],259000/camera.aspect);
  let lens=extraFov[i-23]||43
  if(i===60&&camera.aspect<1.15){
   pose.splice(1,6,-994,-10858,141,-30,16,37)
   lens=73
  }
  if(i===67&&camera.aspect<1.15){
   const a=Math.min(1,Math.max(0,(1.15-camera.aspect)/.57))
   pose[3]=100;pose[5]+=10.21*a;pose[6]-=17.52*a
   lens=Math.min(109,Math.atan(Math.tan(44.117*Math.PI/360)*1.552/camera.aspect)*360/Math.PI)
  }
  if(i===68&&camera.aspect<1.15){
   pose[3]=24
   lens=Math.min(95,Math.atan(Math.tan(57*Math.PI/360)*1.12/camera.aspect)*360/Math.PI)
  }
    if(i>=69&&landmarks[i][3]<70&&camera.aspect<1.15){
     pose[3]=landmarks[i][3]
     lens=Math.min(106,Math.atan(Math.tan(lens*Math.PI/360)*1.17/camera.aspect)*360/Math.PI)
     pose[5]-=Math.min(7,(1.15-camera.aspect)*11.5)
     pose[6]+=landmarks[i][3]*(Math.sin(landmarks[i][5]*rad)-Math.sin(pose[5]*rad))
    }
  return {pose,lens}
 }
 function visit(i,duration=850){
  destination=i;
  if(landmarks[i][0].endsWith('在建')){
   $('sites').checked=$('houses').checked=true;mode='normal';style()
  }
  const {pose,lens}=compose(i)
  go(...pose,duration,false,lens)
  posed=i
 }
 function changeView(d,a,p){
  const h=aim.y-ht(aim.x,-aim.z)
  if(ctr.busy)ctr.stop()
  go(label,aim.x,-aim.z,clamp(d,ctr.minDistance,ctr.maxDistance),a,p,h,330,false,camera.fov)
 }
 const bearing=()=>foot?.active?-foot.yaw/rad:ctr.getAzimuthalAngle()/rad,pitch=()=>foot?.active?-foot.up/rad:90-ctr.getPolarAngle()/rad,distance=()=>camera.position.distanceTo(aim);
 ctr.addEventListener('change',wake)
 ctr.sample=(x,y)=>hit({clientX:x,clientY:y},false)
 ctr.addEventListener('start',()=>{
  if(!anim&&(!beforeFlight||performance.now()-lastFlightAt>2300)){
   beforeFlight={params:[label,aim.x,-aim.z,distance(),bearing(),pitch(),aim.y-ht(aim.x,-aim.z),0,false,camera.fov],index:destination,posed}
  }
  anim=null;isUser=true;posed=null;pendingFocus=null;focusSerial++
  clearTimeout(readTimer);$('hoverInfo').hidden=true
  if(!$('matches').hidden||!$('gallery').hidden||!$('layersPanel').hidden)hide()
 })
 ctr.addEventListener('end',()=>{isUser=false;lastFlightAt=performance.now();wake()})
 function previousView(){
  if(foot?.active)return
  const past=beforeFlight
  if(!past){visit(destination,350);return}
  beforeFlight=null;destination=past.index;go(...past.params);posed=past.posed
 }
 function focusPoint(ev){
  if(foot?.active||measure)return
  if(selected&&!$('inspect').hidden){$('inspect').querySelector('button.action')?.click();return}
  const q=hit(ev||{clientX:innerWidth*.5,clientY:innerHeight*.5},false)
  if(!q)return
  if(q.object.userData.rows){
   inspect(q)
   $('inspect').querySelector('button.action')?.click()
  }else{
   const d=Math.max(13,Math.min(distance(),q.distance)*.29)
   go('自由浏览',q.point.x,-q.point.z,d,bearing(),clamp(pitch(),19,67),0,435)
  }
 }
 $('plus').onclick=()=>changeView(distance()*.57,bearing(),pitch());
 $('minus').onclick=()=>changeView(distance()*1.74,bearing(),pitch());
 $('north').onclick=()=>{if(foot.active){foot.yaw=0;foot.face()}else changeView(distance(),0,pitch())};
 $('pitch').onclick=()=>changeView(distance(),bearing(),pitch()>78?38:89.9);
 $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
 $('all').onclick=$('focus').onclick=()=>visit(whole);
 $('home').onclick=()=>visit(first);
 $('layers').onclick=()=>{const show=$('layersPanel').hidden;hide();resetSelection();$('layersPanel').hidden=!show};
 $('help').onclick=()=>{landingTool?.stop();keys.clear();ctr.stop();hide();$('intro').showModal()};
 $('intro').querySelector('.x').onclick=()=>$('intro').close();
 $('totals').textContent='全域 '+f(c.area)+' 平方公里，分为 '+f(Object.keys(c.tiles).length)+' 块。共 '+f(c.entries)+' 条建筑与分部记录，含楼体、裙楼和独立屋顶。';
 map.onclick=e=>{
  const r=map.getBoundingClientRect(),a=(e.clientX-r.left)*map.width/r.width,b=(e.clientY-r.top)*map.height/r.height;
  if(!ctx.isPointInPath(outlinePath,a,b))return;
  go('市域定位',(a-map.width/2)/unit-11500,(map.height/2-b)/unit+11000,5800,0,54,8)
 };
 const style=()=>{
  places.enabled=$('windows').checked;towerLight.value=$('mediaArt').checked?1:0;
  const src=mode==='source';config.windows.value=$('windows').checked?1:0;groundStyle(mode==='sat',$('streets').checked);config.source.value=mode==='home'?2:src?1:0;
  $('housing').hidden=mode!=='home';
  boundLines.visible=$('borders').checked;
  tiles.showSites=$('sites').checked;
  $('legend').hidden=!src;
  tiles.review=src&&$('review').checked;$('reviewMsg').hidden=!tiles.review;
  all('.styles button').forEach(b=>b.classList.toggle('sel',b.dataset.style===mode));
  tiles.styles(mode,$('houses').checked);lastSet='';wake()
 };
 all('#layersPanel input').forEach(o=>o.onchange=()=>{if(!$('houses').checked||['sites','windows'].includes(o.id))resetSelection();style()});
 all('.styles button').forEach(o=>o.onclick=()=>{
  if(o.dataset.style==='sat'&&!c.aerial){flash('卫星影像还在处理');return}
  mode=o.dataset.style;if(mode==='source'||mode==='home')$('houses').checked=true;style()
 });
 async function followPlace(item,duration=860){
  const token=++focusSerial;hide();
  if(!$('houses').checked){$('houses').checked=true;style()}
  const {title,x,n,h,r}=item;
  const big=Math.max(34,h*2.7,r*4.6);
  const size=big*clamp(1.14/camera.aspect,1,3.2);
  const [theta,angle]=await freeView(item,size,ht)
  if(token!==focusSerial)return
  go(title,x,n,size,theta,angle,Math.max(2,h*.49),duration)
  pendingFocus=capture?null:item;
  wake()
 }
 function shopVisit(row,immediate=true){
  const {title,x,n,angle,w,d}=row
  if(row.blocked){
   currentShop=null
   go(title,x,n,101.3,angle,59,6,0)
   pendingFocus=capture?null:{id:row.oid,key:row.key}
   if(!capture)flash('巷道较窄，已定位到关联楼栋',4150)
   return
  }
  if(mode!=='normal'||!tiles.on||!places.enabled){mode='normal';$('houses').checked=$('windows').checked=true;style()}
  go(title,x,n,Math.max(75,w*10.166),angle,57,4.31,0)
  currentShop=row
  if(immediate)foot.start(retail.opening(row,camera.aspect))
 }
 function showZone(z,duration=780){
  const zone=estates[z];if(!zone||!zone[8])return
  if(!$('houses').checked){$('houses').checked=true;style()}
  const [oid,family,title,x,n,w,area,dist,count,mean,high]=zone
  const width=Math.max(110,1.435*w+high*.92)*clamp(1.32/camera.aspect,1,2.9)
  go(title||'用地范围',x,n,width,-26.5,44,mean*.45,duration)
  if(!capture)precincts.show(z)
 }
 precincts=new Precincts({book:estates,numbers,tiles,scene,sample:arch.surface,ht,json,follow:followPlace,open:showZone,wake,closed:resetSelection,frame:()=>{framed=true;frame()},flash,card:$('inspect')})
 async function showMatches(districts){
  const ticket=++matchSerial;
  hide();resetSelection();const m=$('matches');m.className=districts?'glass areas':'glass';m.replaceChildren();m.hidden=false;
  function button(name,x,n,action,building=null,vendor=null,road=null){
   const b=document.createElement('button');b.innerHTML=(districts?'':'<i>'+icon('pin')+'</i>')+esc(name)+(districts?'':'<small>'+((Math.hypot(x-aim.x,-n-aim.z))/1000).toFixed(1)+' km</small>');
   if(building){
    b.querySelector('i').innerHTML=icon('detail');b.className='address';
    b.querySelector('small').textContent='约 '+Math.round(building.h)+' m'
   }
   if(vendor){
     b.className='shop';b.innerHTML='<i>'+icon('store')+'</i><span>'+esc(name)+(vendor.street?'<em>近'+esc(vendor.street)+'</em>':'')+'</span><small>'+(vendor.blocked?'看楼栋':'看门面')+' '+icon('right')+'</small>'
     b.title=(vendor.blocked?'定位所在楼栋 · ':'从街面查看 · ')+(Math.hypot(x-aim.x,-n-aim.z)/1000).toFixed(2)+' km'
    }
   if(road){
    b.className='shop road'
    const hint=road.rank>7?'快速路':road.rank>2?'道路':'步道'
    b.innerHTML='<i>'+icon('road')+'</i><span>'+esc(road.name)+'<em>'+esc([road.district,hint].filter(Boolean).join(' · '))+'</em></span><small>'+(Math.hypot(x-aim.x,-n-aim.z)/1000).toFixed(1)+' km</small>'
    b.title=road.latin
   }
   b.onclick=()=>{action();$('search').value='';$('clear').hidden=true;$('search').blur()};m.append(b)
  }
  if(districts){
   for(const [name,[x,n,a]] of Object.entries(c.districts))button(name,x,n,()=>go(name,x,n,clamp(Math.sqrt(a)*460,4700,15300),0,53,0));
   return
  }
  const q=$('search').value.trim().toLowerCase();
  const xy=q.match(/^(\d{2,3}(?:\.\d+)?)[,，\s]+(\d{2,3}(?:\.\d+)?)$/);
  if(xy){
   let lon=+xy[1],lat=+xy[2];
   if(lon<lat)[lon,lat]=[lat,lon];
   const [x,n]=local(lon,lat,c.origin);
   if(lon<102||lon>106||lat<29||lat>32||!ctx.isPointInPath(outlinePath,mapx(x),mapy(n))){
    m.innerHTML='<div>坐标超出市域，请使用 WGS84 经纬度</div>';return
   }
   button('WGS84 · '+lon+', '+lat,x,n,()=>{
    locator.p.set(x,ht(x,n)+5,-n);go(locator.text,x,n,370,0,70,7)
   });return
  }
  const code=identify(q);
  if(code){
   if(precincts.lookup.has(code)){
    const b=document.createElement('button');precincts.result(b,precincts.lookup.get(code));m.append(b)
   }
   const t=document.createElement('div');t.textContent='查找建筑编号…';m.append(t)
   try{
    const entry=await gazetteer.at(code);
    if(ticket!==matchSerial||m.hidden)return;
    if(!entry){if(m.querySelector('button')){t.remove();return}t.textContent='未找到编号，也可能已隔离。可切到高度来源图层查验。';return}
    t.remove();button(entry.title,entry.x,entry.n,()=>followPlace(entry),entry)
   }catch(e){t.textContent='编号索引载入失败，请重试'}
   return
  }
  const set=new Set,positioned=[];
  if(q&&foldTitle(q)){
   await Promise.all([gazetteer.ready,searchable,wayfinding.ready])
   if(ticket!==matchSerial||m.hidden)return
  }
  landmarks.forEach(([name,x,n],i)=>{if((!q&&i<6)||(q&&(name.toLowerCase().includes(q)||foldTitle(q)&&foldTitle(name).includes(foldTitle(q))))||(q&&i===24&&('成都国盾融合创新中心'.includes(q)))){button(name,x,n,()=>visit(i));set.add(name)}});
  if(q){
   const q2=foldTitle(q)
   const matches=locations.filter(([n,x,y,en,m])=>n.toLowerCase().includes(q)||en.toLowerCase().includes(q)||(q2&&m.includes(q2))).sort((a,b)=>(b[0]===q)-(a[0]===q)||a[0].length-b[0].length||Math.hypot(a[1]-aim.x,a[2]+aim.z)-Math.hypot(b[1]-aim.x,b[2]+aim.z));
   const roads=wayfinding.matches(q,aim.x,-aim.z)
   const addRoad=({a})=>{
    const {x,n,name,bearing,level,rank,span}=a
    if(set.has(name)||positioned.some(([t,u,v])=>name===t&&Math.hypot(x-u,n-v)<2680))return
    const pinned=landmarks.findIndex(v=>v[0]===name&&Math.hypot(x-v[1],n-v[2])<700)
    if(pinned!==-1){button(name,x,n,()=>visit(pinned));set.add(name);return}
    button(name,x,n,()=>{
     const scale=clamp(span*.549,152,rank>=8?1860:716)
     go(name,x,n,scale*clamp(1.11/camera.aspect,1,1.67),-bearing-16.85,43,7+level*5.3)
     if(!level&&rank<=7)currentRoad=a
    },null,null,a)
    positioned.push([name,x,n])
   }
   roads.filter(r=>r.exact).slice(0,3).forEach(addRoad)
   const scope=precincts.matches(q,aim.x,-aim.z).slice(0,4)
   const addZone=([z])=>{
    const it=estates[z],btn=document.createElement('button')
    precincts.result(btn,z);m.append(btn);positioned.push([it[2],it[3],it[4]])
   }
   scope.filter(s=>s[2]).forEach(addZone)
   const direct=matches.filter(a=>a[5]&&(a[5].id===q2||q2.length>1&&(a[5].match===q2||a[5].match+foldTitle(a[5].street)===q2))).slice(0,3)
   for(const [name,x,n,,,r] of direct){
    button(name,x,n,()=>shopVisit(r),null,r);positioned.push([name,x,n])
   }
   for(const item of gazetteer.matches(q,aim.x,-aim.z).slice(0,18)){
    const {title,x,n}=item;
    if(set.has(title)||positioned.some(([t,u,v])=>foldTitle(t)===item.match&&Math.hypot(u-x,v-n)<64))continue;
    button(title,x,n,()=>followPlace(item),item);positioned.push([title,x,n]);
    if(positioned.length>=5)break
   }
   roads.filter(r=>!r.exact).slice(0,3).forEach(addRoad)
   scope.filter(s=>!s[2]).slice(0,3).forEach(addZone)
   for(const [name,x,n,,,store] of matches.slice(0,52)){
    if(set.has(name)||positioned.some(([t])=>t===name)||positioned.some(([t,u,v])=>Math.hypot(u-x,v-n)<107&&(foldTitle(t).includes(foldTitle(name))||foldTitle(name).includes(foldTitle(t)))))continue;
    positioned.push([name,x,n]);
    button(name,x,n,store?()=>shopVisit(store):()=>go(name,x,n,1020,-25,46,15),null,store);
    if(m.children.length>=13)break
   }
  }
  if(!m.children.length)m.innerHTML='<div>没有匹配地点，可试试街道或区县名称</div>'
 }
 $('search').onfocus=$('search').oninput=()=>showMatches(false);
 $('search').onkeydown=e=>{
  if(e.isComposing)return;
  const buttons=all('#matches button');
  if(e.key==='Enter')($('matches').querySelector('button.highlight')||buttons[0])?.click();
  if(e.key.startsWith('Arrow')&&buttons.length&&['ArrowUp','ArrowDown'].includes(e.key)){
   e.preventDefault();let i=buttons.findIndex(b=>b.classList.contains('highlight'));
   if(i>=0)buttons[i].classList.remove('highlight');
   const el=buttons[(i+(e.key==='ArrowDown'?1:i<0?0:-1)+buttons.length)%buttons.length];el.classList.add('highlight');el.scrollIntoView({block:'nearest'})
  }
 };
 $('areas').onclick=()=>{$('matches').classList.contains('areas')&&!$('matches').hidden?hide():showMatches(true)};
 const ray=new T.Raycaster();
 function hit(e,ground){
  const b=canvas.getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2),camera);
  return tiles.intersect(ray,ground)
 }
 function inspect(q){
  resetSelection();
  const obj=q.object,rows=obj.userData.rows;
  let a=0,b=rows.length-1;
  while(a<b){const k=(a+b)>>1;if(q.faceIndex<rows[k][0])b=k;else a=k+1}
  const [last,oid,name,height,min,src,level,kind,area,base,x,n,parent,cb,work]=rows[a];
  const prev=a?rows[a-1][0]:0;
  const old=obj.geometry,idx=old.index.array.slice(prev*3,last*3),pos=old.attributes.position;
  const v=new Float32Array(idx.length*3);
  idx.forEach((id,i)=>{v.set([pos.getX(id),pos.getY(id),pos.getZ(id)],3*i)});
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(v,3));
  selected=new T.Mesh(g,new T.MeshBasicMaterial(pass.enabled?{colorWrite:false,depthWrite:true,side:T.DoubleSide}:{color:0xff9956,transparent:true,opacity:.18,depthWrite:false,polygonOffset:true,polygonOffsetUnits:-4,polygonOffsetFactor:-2}));
  selected.position.copy(obj.position);(pass.enabled?pass.pickScene:scene).add(selected);
  const titles={gateway:'门楼',cbResidential:'住宅',cbCommercial:'商业建筑',cbIndustrial:'工业建筑',cbGovernment:'政务建筑',cbMedical:'医疗建筑',cbPublic:'公共建筑',cbEducation:'教育建筑',apartments:'住宅楼',dormitory:'宿舍楼',house:'住宅',residential:'住宅',yes:'建筑',university:'大学建筑',hospital:'医院',school:'学校',office:'办公楼',commercial:'商业建筑',hotel:'酒店',retail:'商业建筑',temple:'寺庙',industrial:'工业建筑',warehouse:'仓库'};
  const type=titles[kind]||({bungalow:'平房',detached:'独立住宅',terrace:'联排住宅',semidetached_house:'双拼住宅',bridge:'廊桥'})[kind]||'建筑';
  const card=$('inspect'),id=oid[0]==='c'?'CBMF '+oid.substring(1):oid.startsWith('d:')?'建模分部 '+oid.slice(2):/^[wnr]\d+$/.test(oid)?'OSM '+oid:oid;
  const data=[['高度依据',c.sources[src]],['分部起高',min?min+' m':''],['标注层数',level?level+' 层':''],['轮廓面积',f(area)+' m²'],['基准高程','约 '+f(base)+' m'],['图源编号',id],['匹配记录',cb?cb.replace('c','CBMF '):''],['所属轮廓',parent]];
  const custom=obj.userData.place,baseline=rows[a][15],suspended=rows[a][16];
  if(baseline&&(baseline[0]!==height||baseline[1]!==src)){
   data.splice(1,0,['原记录高度',f(baseline[0])+' m'],['原高度依据',c.sources[baseline[1]]||baseline[1]]);
  }
  if(suspended){
   const reasons={setback:'分割后轮廓存疑',elevated:'重叠高架投影',road:'重叠道路',court:'重叠运动场',rail:'重叠轨道',runway:'重叠机场道面',underground:'地下空间',landmark:'已由地标替代',duplicate:'重叠轮廓',joined:'并入相接的楼体',displaced:'位置存疑的轮廓',inside:'被完整体量覆盖'};
   data.unshift(['隔离原因',reasons[suspended[0]]||'需核对']);
   if(suspended[0]!=='underground'&&suspended[1]<1)data.splice(1,0,['重叠面积占比',(suspended[1]*100).toFixed(1)+'%'])
  }
  if(custom){
   data[0]=['高度依据',custom.basis||'照片比例估算'];
   data.splice(1,0,['模型分组',custom.sections.length+' 项']);
   const floors=data.find(a=>a[0]==='标注层数');
   if(floors)floors[0]=custom.campus?'楼层估计':src==='osm'?'标注层数':src==='doc'?'资料层数':'建模层数';
   if(custom.campus&&custom.campusUnit==='e5')data[0]=['高度依据','同类建筑估计 · 低置信度'];
   if((custom.campus||custom.estimate)&&area){const footprint=data.find(v=>v[0]==='轮廓面积');if(footprint)footprint[0]='模型水平投影'}
   if(!area)data.splice(data.findIndex(a=>a[0]==='轮廓面积'),1);
  }
  if(work)data.splice(0,1,['进度参考',work.phase],['高度依据',work.planned_m===468?'外框约 400 米':'核心筒示意，按进度估算'],['参考层数',work.floor+' 层'],['规划楼高',work.planned_m+' m']);
  data.push(['中心 WGS84',wgs(x,n,c.origin).map(v=>v.toFixed(6)).join(', ')],['模型分块',work?.key||custom?.key||(obj.name.startsWith('Buildings_')?obj.name.slice(10):obj.name.startsWith('Review_')?obj.name.slice(7):'0_0')]);
  const gi=obj.parent?.userData.groups,partInfo=gi?.get(parent||oid),spec=obj.parent?.userData.style;
  if(partInfo){
   data.splice(1,0,['整组最高点',(Math.max(height,partInfo.highest))+' m'],['已标注分部',partInfo.total+' 个']);
   const floor=data.find(item=>item[0]==='标注层数');if(floor&&!parent)floor[0]='整体层数标注';
  }
  const shape=spec?.[a*6+2],computedFloors=spec?.[a*6+4],family=spec?.[a*6];
  if(spec){
   const kind=['建筑分部','低层住宅','多层住宅','高层住宅','写字楼','厂房','传统建筑','公共建筑','商业裙房','双塔','IFS 塔楼','环球中心'][family];
   if(kind)data.push(['外观示意',['','校园建筑','办公楼','医疗建筑','客运建筑','商铺','购物中心','联排住宅','独立住宅'][obj.parent?.userData.subform?.[a]]||kind]);
   if(numbers[oid])data.splice(1,0,['楼号或门牌',numbers[oid]]);
   if(shape)data.push(['坡顶推算',['','四坡顶','双坡顶','厂房双坡顶','复合四坡顶'][shape]],['屋脊高差',(spec[a*6+5]/50).toFixed(2)+' m']);
   if(!level&&computedFloors&&family)data.push(['外观估算层数',computedFloors+' 层']);
  }
  const doors=obj.parent?.userData.fronts?.[oid]||[];
  const shell=spec&&obj.parent?.userData.porches&&obj.name.startsWith('Buildings_')?getStructure(obj.parent,a):null;
  if(shell?.porch){
   shell.sample=arch.surface;
   data.push(['楼门位置','结合周边净空和道路推算'])
  }
  const verified=gazetteer.refs[oid];
  if(verified&&!custom){
   data[0]=['高度依据',verified.basis]
   const floor=data.find(a=>a[0]==='标注层数');if(floor)floor[0]=verified.estimated?'参考层数':'资料层数';
   if(verified.parts?.length>1)data.push(['合并轮廓',verified.parts.join(' / ')]);
   if(verified.original[3]&&verified.original[3]!==level)data.push(['原图层数',verified.original[3]+' 层'])
  }
  const values=data.filter(k=>k[1]);
  const list=items=>'<dl>'+items.map(([u,v])=>'<dt>'+u+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl>';
  const isEst=!['doc','osm'].includes(src);
  const note=suspended?(['inside','duplicate','landmark','joined','displaced','setback'].includes(suspended[0])&&typeof suspended[2]==='string'?suspended[2]:'这是原始记录的示意体块，未并入地上建筑模型。'):custom?.detailText||baseline?.[2]||(src==='blend'?'结合成都其他街区的楼高与层数样本、邻域遥感值和轮廓特征估算。':src==='narrow'?'该轮廓面积很小，原估高与形体比例异常，按轮廓尺寸下调。':'按轮廓建模。外立面细节为示意。');
  const use=suspended?'已隔离 · 原始记录':custom?.campus?'校园建筑 · 外观推定':custom?'精细地标 · 外观复原':work?'施工阶段示意':oid[0]==='c'?'用途推断 · '+type:parent?'建筑分部 · '+type:'建筑轮廓 · '+type;
  card.innerHTML='<button class="x" title="关闭建筑信息">'+icon('x')+'</button><em>'+esc(use)+'</em><h2>'+esc(name||type)+'</h2><div class="value"><strong>'+f(height)+'</strong><b>m</b>'+(work?'进度参考高度':min?'分部顶部高度':partInfo?'底座相对高度':custom?'模型高度':isEst?'估计楼高':'建筑高度')+'</div>'+list(values.slice(0,3))+'<details><summary>几何与数据来源'+icon('down')+'</summary>'+list(values.slice(3))+'<p class="note">'+esc(note)+'</p></details><button class="action primary">'+icon('center')+'居中查看</button>';
  const tileKey=obj.name.startsWith('Buildings_')?obj.name.slice(10):null;
  card.dataset.current=oid;card.scrollTop=0;
  const zid=obj.parent?.userData?.precinct?.[a]
  if(zid)precincts.attach(card,zid)
  refLinks(verified||(custom?.links?custom:custom?.campus?{links:['https://www.nsu.edu.cn/HTML/service/article_129.html','https://nsu.edu.cn/HTML/image/article_201.html',...(oid==='d:nsu-a11'?['https://lib.nsu.edu.cn/2023/8fde1980-c089-4c14-867f-7c33b527b762.html']:[])]}:null),card.querySelector('details'));
  if(doors.length){
   const form=document.createElement('details');form.className='doorList';
   form.innerHTML='<summary>临街标注 · '+doors.length+' 处'+icon('down')+'</summary><p class="note">名称来自 OpenStreetMap。墙面位置、装修、陈设按周边关系和参考照片推演。米数是图上点位到拟放位置的距离。</p>'+doors.map(a=>'<div><strong>'+esc(a[4]||(a[3]==='entry'?'入口':'商铺'))+'</strong><br><a href="https://www.openstreetmap.org/'+({w:'way',r:'relation',n:'node'}[a[5][0]])+'/'+a[5].slice(1)+'" target="_blank" rel="noopener">OSM '+a[5]+'</a> · '+(a[5][0]==='n'?a[6]+' m':'建筑标注')+'</div>').join('');
   for(const [k,b] of Array.from(form.querySelectorAll('div')).entries()){
     const store=retail.entries.get(doors[k][5])
     if(!store||store.blocked)continue
     const show=document.createElement('button')
     show.innerHTML=icon('foot')+' 看门面'
     show.onclick=()=>shopVisit(store);b.prepend(show)
    }
    card.querySelector('details').after(form)
  }
  const infoName=card.querySelector('h2');
  if(identify(oid)&&!suspended&&!work){
   const a=document.createElement('button');a.className='copyMini';a.title='复制这栋建筑的本地链接';a.setAttribute('aria-label',a.title);a.innerHTML=icon('copy')
   a.onclick=async()=>{
    const p=new URL(location.href);p.search='';p.hash='';p.searchParams.set('building',oid);
    if(mode!=='normal')p.searchParams.set('layer',mode)
    try{await navigator.clipboard.writeText(p.href);flash('已复制这栋建筑的本地链接')}
    catch(err){const field=document.createElement('input');field.className='privateUrl';field.readOnly=true;field.value=p.href;infoName.after(field);field.select();a.hidden=true}
   };
   infoName.append(a)
  }
  if(tileKey&&c.detail?.[tileKey]?.[4]){
   const ref=obj.parent.userData;
   ref.cmab??=json('v2/solid/'+tileKey+'.facts').catch(()=>null);
   ref.cmab.then(sheet=>{
    const v=sheet?.[oid];if(!v||card.dataset.current!==oid)return;
    const source=card.querySelector('details dl');if(!source)return;
    const details=[['CMAB 交并比',(v[5]*100).toFixed(1)+'%'],['CMAB 另估楼高',v[2]+' m'],['CMAB 编号',v[0]+' / '+v[1]]];
    source.insertAdjacentHTML('beforeend',details.map(([u,r])=>'<dt>'+u+'</dt><dd>'+esc(r)+'</dd>').join(''))
   })
  }
  card.hidden=false;card.querySelector('.x').onclick=resetSelection;
  card.querySelector('.action').onclick=()=>{
   if(suspended||work){go(name||type,x,n,Math.max(116,Math.sqrt(area)*3.8,height*3),bearing(),32,height*.49,580,true);framed=true;frame()}
   else followPlace({x,n,title:name||type,id:oid,h:height,key:tileKey||custom?.key||'0_0',r:Math.sqrt(area)},580)
  };
  const street=shell&&outside(shell,camera.aspect,0,-3)
  if(street){
   const door=document.createElement('button')
   door.className='action streetStart'
   door.innerHTML=icon('foot')+'到楼下看看'
   door.title='入口和装饰均为推演，以现场实际出入口为准'
   door.onclick=()=>{
    const pos=outside(shell,camera.aspect,0,-3)
    if(foot.active)foot.stop(false)
    currentShop=null
    const zone=estates[zid],text=zone?.[2]?(shell.label?zone[2]+' · '+shell.label:name||zone[2]):name||type
    label=text
    if(mode!=='normal'||!places.enabled){mode='normal';$('houses').checked=$('windows').checked=true;style()}
    foot.start(pos)
    $('walkSpot').textContent=text
    flash('入口与外观按周边环境推算',4250)
   }
   card.append(door)
  }
  exportsFor(card,obj,a,tiles,icon,flash);
  wake()
 }
 $('ruler').onclick=()=>{
  landingTool?.stop()
  if(measure){stopRuler();return}
  resetSelection();hide();measure=true;canvas.style.cursor='crosshair';$('ruler').classList.add('sel');flash('测距 · 点击地面起点',1000000)
 };
 function ruler(p){
  if(!ptA){if(line){line.removeFromParent();line.geometry.dispose();line.material.dispose();line=null}ptA=p.clone();flash('测距 · 点击地面终点',1000000);return}
  line=new T.Line(new T.BufferGeometry().setFromPoints([ptA,p]),new T.LineBasicMaterial({color:0xe86715,depthTest:false,depthWrite:false}));line.renderOrder=1000;scene.add(line);
  const d=Math.hypot(p.x-ptA.x,p.z-ptA.z);
  flash('水平距离 '+(d<1000?d.toFixed(1)+' m':(d/1000).toFixed(3)+' km')+'  ·  高差 '+Math.abs(p.y-ptA.y).toFixed(1)+' m',1000000);
  ptA=null;wake()
 }
 let readTimer;
 canvas.addEventListener('pointermove',ev=>{
  clearTimeout(readTimer);const tip=$('hoverInfo');tip.hidden=true;
  if(landingTool?.active||play?.capture||ev.pointerType!=='mouse'||ev.buttons||isUser||measure||anim||distance()>1800||!$('inspect').hidden||document.body.classList.contains('clean'))return;
  readTimer=setTimeout(()=>{
   if(isUser||measure||anim||!$('inspect').hidden||document.body.classList.contains('clean'))return;
   const q=hit(ev,false),rows=q?.object.userData.rows;if(!rows)return;
   let a=0,b=rows.length-1;
   while(a<b){const k=(a+b)>>1;if(q.faceIndex<rows[k][0])b=k;else a=k+1}
   const [,oid,name,h,,src]=rows[a];
   if(!name)return;
   tip.textContent=name+'  ·  '+(['doc','osm'].includes(src)?'':'约 ')+h+' m';tip.hidden=false;
   tip.style.left=Math.min(innerWidth-tip.offsetWidth-32,ev.clientX)+'px';
   tip.style.top=Math.min(innerHeight-70,ev.clientY)+'px'
  },280)
 });
 canvas.addEventListener('pointerleave',()=>{clearTimeout(readTimer);$('hoverInfo').hidden=true;mouse=null});
 canvas.onpointerdown=e=>{
  clearTimeout(readTimer);hide();document.activeElement?.blur?.()
  mouse=(e.button===0&&e.isPrimary&&!play?.capture)?[e.clientX,e.clientY,e.pointerId]:null
 };
 canvas.onpointerup=e=>{
  if(!mouse||mouse[2]!==e.pointerId)return
  const start=mouse;mouse=null
  if(!foot?.active&&!ctr.tap||play?.capture||e.button!==0||Math.hypot(e.clientX-start[0],e.clientY-start[1])>(e.pointerType==='touch'?8:4)||anim)return
  if(landingTool?.active||(!measure&&e.shiftKey&&!foot?.active)){landingTool?.drop(e);return}
  if(document.body.classList.contains('clean'))return;
  const q=hit(e,measure);
  if(measure){if(q)ruler(q.point);return}
  if(q?.object.userData.rows)inspect(q);else resetSelection()
 };
 canvas.ondblclick=e=>{
  if(foot?.active||landingTool?.active||measure||document.body.classList.contains('clean'))return
  focusPoint(e)
 };
 window.addEventListener('keydown',e=>{
  if($('journal').open||play?.navigation?.openNow||play?.table?.openNow||play?.wings?.openNow||play?.poems?.openNow)return
  if(e.key==='Escape'){
   if(ctr.holding){ctr.stop();keys.clear();return}
   if(landingTool?.active){landingTool.stop();return}
   if(play?.escape())return
   if(foot?.active&&!$('intro').open&&$('inspect').hidden&&$('matches').hidden&&!document.body.classList.contains('clean'))foot.stop()
   hide();stopRuler();resetSelection();$('search').blur()
  }
  if(e.target.closest?.('input,select,textarea,[contenteditable=true]')||e.ctrlKey||e.metaKey||e.isComposing||$('intro').open)return
  if(!foot?.active){
   if(e.code==='Space'&&e.target.localName==='button'&&!ctr.holding)return
   if(['Space','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home'].includes(e.code))e.preventDefault()
   if(!e.repeat&&e.code==='KeyP'){landingTool?.toggle();return}
   if(!e.repeat&&e.code==='KeyF'&&!landingTool?.active){focusPoint();return}
   if(!e.repeat&&e.code==='KeyZ'){previousView();return}
   if(!e.repeat&&e.code==='KeyR'){ctr.tune(0);return}
  }
  keys.add(e.code);
  if(e.key==='Home')visit(first);if(e.key==='/'){e.preventDefault();$('search').focus()}
 });
 document.addEventListener('focusin',e=>{if(e.target.matches('input,textarea,select')){keys.clear();ctr.stop()}})
 window.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',()=>keys.clear());
 function fitScreen(){
  const W=Math.max(1,$('space').clientWidth),H=Math.max(1,$('space').clientHeight);
  if(precincts.id&&camera.aspect&&Math.abs(camera.aspect/(W/H)-1)>.14&&!anim){
   const ratio=ar=>clamp(1.32/ar,1,2.9)
   camera.position.sub(aim).multiplyScalar(ratio(W/H)/ratio(camera.aspect)).add(aim)
   ctr.update()
  }
  const prior=camera.aspect
  camera.aspect=W/H
  if(foot&&!foot.active&&!anim&&!precincts.id&&posed!==null&&Math.abs(prior-camera.aspect)>.0002){
   const {pose,lens}=compose(posed)
   const [,x,n,d,bearing,angle,e]=pose
   camera.fov=lens;oldLook=e
   aim.set(x,ht(x,n)+e,-n)
   camera.position.copy(aim).add(orbit(d,bearing*rad,angle*rad))
   camera.position.y=Math.max(camera.position.y,eyeFloor(d))
   ctr.update();lastSet=''
  }
  camera.updateProjectionMatrix();renderer.setSize(W,H,false);frame();
  $('search').placeholder=W<413?'搜索地点或建筑':W<790?'搜索地点、建筑、坐标':'搜索地点、建筑或经纬度'
 }
 window.onresize=fitScreen;
 const boundsObserver=new ResizeObserver(fitScreen);boundsObserver.observe($('space'));
 fitScreen();
 foot=new Walking({camera,aim,canvas,ctr,tiles,streets,sport,canopy,arch,keys,ht,wake,flash,wayfinding,
  around(x,n,h){const m=nearestStart(x,n,landings,whole,h);return m.d<=48?landmarks[m.id]?.[0]:''},
  read(){
   const site=landmarks[destination]
   const store=currentShop&&Math.hypot(aim.x-currentShop.x,-aim.z-currentShop.n)<9.84?currentShop:null
   const road=currentRoad&&Math.hypot(aim.x-currentRoad.x,aim.z+currentRoad.n)<9?currentRoad:null
   let curb=null
   if(road){
    const {x,n,bearing,w,rank}=road
    const a=bearing*rad,b=rank<3?-.31:w/2+1.783
    curb=[x+Math.cos(a)*b,n-Math.sin(a)*b,bearing-5.5,6,undefined,camera.aspect<1?76:66]
   }
   return {road,store:store?.id,landing:store?retail.opening(store,camera.aspect):curb,name:label,match:!!road||site?.[0]===label&&Math.hypot(aim.x-site[1],-aim.z-site[2])<Math.min(100,Math.max(26,distance()*.15)),index:destination,az:bearing(),dist:distance()}
  },
  begin(){
   landingTool?.stop()
   hide();resetSelection();stopRuler();isUser=false;anim=null;lastSet=''
   if(mode!=='normal'||!tiles.on||!places.enabled){mode='normal';$('houses').checked=$('windows').checked=true;style()}
  },
  beforeStop(){play?.reset()},
  captured:()=>play?.capture,
  dismiss(){hide();resetSelection();lastSet=''},
  returnAt(x,n,a,h){go('自由浏览',x,n,85,a,41,Math.max(-9,h)+1.64,0)}
 })
 landingTool=new LandingTool({canvas,camera,ctr,tiles,streets,sport,foot,wayfinding,ht,flash,
  busy:()=>!!anim,
  dismiss(){hide();resetSelection();stopRuler();keys.clear()},
  toStreet(a){
   currentShop=null;currentRoad=null
   foot.start(a.coords,a)
  }
 })
 document.addEventListener('pointerdown',e=>{
  if(landingTool.active&&e.target.closest('header,#cover,#controls,#geoTools')&&!e.target.closest('#chooseStreet,#north,#plus,#minus,#pitch'))landingTool.stop()
 })
 const host={camera,aim,scene,renderer,canvas,foot,tiles,streets,arch,canopy,sport,grounds,places,keys,ht,wake,flash,icon,engine:cityEngine,ctr,
  setTime:atlasUI.setTime,
  get photoReady(){return preview.finished&&!places.busy&&!tiles.busy},
  cancel(){landingTool.stop();hide();resetSelection();stopRuler();keys.clear();ctr.stop();anim=null;$('search').blur()},
  travel(pose,name){
    for(const id of ['streets','yards','windows','houses']){
     const field=$(id)
     if(!field.checked){field.checked=true;field.dispatchEvent(new Event('change'))}
    }
    currentShop=null;currentRoad=null
    go(name,pose[0],pose[1],110,-pose[2],42,3,0)
    foot.start(pose)
  },
  dismiss(){hide();resetSelection()},jump(x,n,yaw=0){
    if(foot.active)foot.stop(false)
    go('自由浏览',x,n,110,-yaw,44,4,0)
    foot.start([x,n,yaw,4,undefined,67])
  }}
 host.teaCorner={place:'大慈寺 · 东厢茶堂',pose:landings[88],hour:'gold'}
 host.railJourney={id:'rail',mark:'旅',title:'东站发车',place:'成都东站',icon:'rail',hour:'day',pose:gatePose,
  hint:'从 B15 检票',desc:'走到黄线内，等列车进站',range:10}
 host.wingPose=landings[114]
 host.poemPose=landings[118]
 host.rail=new EastRide(host)
 host.bus=new BusRide(host)
 host.busJourney=host.bus.journey
 host.makeNavigator=driver=>new Navigator(host,driver)
 host.cabJourney=cabJourney
 host.makeCab=p=>new CabJob(p)
 play=new Play(host)
 play.navigation=new DriveGuide(play,driveIndex({
  landmarks,landings,whole,districts:c.districts,roads:wayfinding,precincts,estates,
  inside:({x,n})=>ctx.isPointInPath(outlinePath,mapx(x),mapy(n)),
  fromGeo:(lon,lat)=>local(lon,lat,c.origin),book:gazetteer,locations:()=>locations,searchable
 }))
 let t0=0,lastMove=-1000
 const seenAt=new T.Vector3(),facing=new T.Quaternion()
 function changing(t){
  const moving=camera.position.distanceToSquared(seenAt)>.0000001||1-Math.abs(facing.dot(camera.quaternion))>1e-10
  facing.copy(camera.quaternion);seenAt.copy(camera.position)
  if(moving&&(anim||isUser||foot.active||ctr.engaged))lastMove=t
  return (t-lastMove<122||play.traffic?.moving||play.rail?.moving||play.bus?.moving||play.visitors.moving)&&!play.trip.nextShot&&!play.wings.nextShot&&!document.body.classList.contains('clean')
 }
 function animate(t){
  requestAnimationFrame(animate);const dt=clamp((t-t0)/1000,.0001,.092);t0=t;
  if(foot.active){if(!play?.tick(dt))foot.tick(dt)}
  else if(anim&&[...keys].some(k=>/^(Key[QEWASD]|Arrow)/.test(k)))ctr.tick(dt);
  else if(anim){
   const a=anim,q=clamp((t-a.start)/a.duration,0,1),v=q*q*(3-2*q);
   aim.lerpVectors(a.from,a.to,v);
   if(a.lens&&a.startLens!==a.lens){camera.fov=a.startLens+(a.lens-a.startLens)*v;camera.updateProjectionMatrix()}
   const d=a.startD*(1-v)+a.endD*v+Math.sin(Math.PI*v)*a.from.distanceTo(a.to)*.41;
   const eyePitch=a.p0+(a.p1-a.p0)*v
   const approach=.122*Math.sin(Math.PI*v)*Math.min(1,a.from.distanceTo(a.to)/200)
   camera.position.copy(aim).add(orbit(d,a.a+a.delta*v,Math.min(1.5698,eyePitch+approach)));
   if(eyePitch<.121)camera.position.y=Math.max(camera.position.y,eyeFloor(d))
   ctr.update();wake();
   if(q>=1)anim=null
  }else{
   ctr.tick(dt)
   if(dirty&&!ctr.busy)ctr.update()
  }
  play.updateVisitors(dt)
  if(pass.moving&&t-lastMove>=122&&!play.traffic?.moving&&!play.rail?.moving&&!play.bus?.moving&&!play.visitors.moving)dirty=true
  if(!dirty){
   if(preview.finished&&!isUser&&!loading&&!tiles.busy&&!tiles.jobs.length&&!arch.pending&&!canopy.pending&&!streets.busy&&!grounds.busy&&!sport.busy&&!places.busy)pass.progress(t);
   return;
  }
  dirty=false;
  const d=distance(),a=foot.active?-foot.yaw:ctr.getAzimuthalAngle();
  if(d>850&&!tiles.bg&&!tiles.farPending){
   tiles.background().catch(e=>{console.warn(e);flash('全域底图加载失败')})
  }
  if(!anim){
   const id=[Math.round(aim.x/400),Math.round(aim.z/400),Math.round(Math.log(d)*6),Math.round(a*6),d<23500].join();
   if(lastSet!==id){
    if(t-lastRequest>180||!isUser){lastSet=id;lastRequest=t;tiles.select(aim,d,camera.position)}
    else wake()
   }
  }
  if(!hint){ 
   $('status').hidden=!tiles.errors.length;
   if(tiles.errors.length)$('status').textContent='有 '+tiles.errors.length+' 个分块载入异常'
  }
  places.update(aim,d,camera.position);precincts.update();
  if(pendingFocus&&(!anim||places.ghosts.has(pendingFocus.id))&&!places.busy){
   const it=pendingFocus,face=lookupObject(it.id,it.key,tiles,places);
   if(face?.retained){
    // Consume the old request before the asynchronous view search. The
    // usual focusSerial guard cancels it on another search or manual input.
    pendingFocus=null
    followPlace(face.retained,Math.max(245,anim?anim.start+anim.duration-performance.now():0))
   }else if(face){inspect(face);framed=true;frame()}
   else if(!tiles.busy&&!tiles.jobs.length){pendingFocus=null;flash('已定位到轮廓中心')}
  }
  sport.update(aim,camera.position,d,$('yards').checked&&tiles.on&&mode==='normal',anim);
  grounds.update(aim,camera.position,d,$('yards').checked&&tiles.on&&mode==='normal',anim);
  canopy.update(tiles.want,aim,d,$('canopy').checked&&mode==='normal',camera.position,anim,places);
  arch.update(aim,d,camera.position,tiles.on&&config.windows.value&&mode==='normal',anim);

  streets.update(aim,d,camera,$('streets').checked&&mode==='normal',anim);
  if(foot.pending)foot.ready();
  landingTool?.render();play.project()
  light(aim,d,$('shadows').checked)
  if(preview.finished){
   water.update(aim,d,!anim&&mode==='normal'&&!params.has('dry'))
   draw(changing(t))
   play.trip.captureFrame();play.wings.captureFrame()
  }else preview.paint()
  pins(d);inset(d);precincts.project(camera,!!anim);
  $('north').children[0].style.transform='rotate('+(a)+'rad)';
  $('pitch').textContent=pitch()>78?'3D':'2D';
  const zone=estates[precincts.id];
  const home=landmarks.find(k=>k[0]===label)||(zone?[label,zone[3],zone[4]]:null);
  atlasUI.update(home&&Math.hypot(aim.x-home[1],-aim.z-home[2])>Math.max(450,d*.5)?'自由浏览':label,destination,zone);
  const [lon,lat]=wgs(foot.active?camera.position.x:aim.x,foot.active?-camera.position.z:-aim.z,c.origin);
  $('coord').textContent=lat.toFixed(4)+'° N    '+lon.toFixed(4)+'° E';
  $('metric').textContent='E '+f(Math.round(aim.x))+'   N '+f(Math.round(-aim.z))+' m   ·   视距 '+(d<1000?Math.round(d)+' m':(d/1000).toFixed(2)+' km');
  $('miniReading').textContent=$('coord').textContent;
  const mpp=d*2*Math.tan(camera.fov*rad/2)/innerHeight;
  let bar=1;
  for(const step of [1,2,5,10,20,50,100,200,500,1000,2000,5000,10000,20000,50000])if(step<115*mpp)bar=step;
  $('scale').style.width=bar/mpp+'px';$('scale').textContent=bar>=1000?bar/1000+' km':bar+' m';
  if(loading&&(Array.from(tiles.tiles.values()).some(t=>t.blocks)||(tiles.bg&&(d>23500||Array.from(tiles.tiles.values()).some(t=>t.land&&!tiles.busy))))){
   loading=false;$('startup').style.opacity=0;setTimeout(()=>$('startup').hidden=true,450)
  }
  if(tiles.errors.length&&loading)$('startMsg').textContent='分块读取失败，请确认模型文件完整'
 }
 let entry=params.has('spot')?Number(params.get('spot')):first;
 const v=(params.get('walk')||'').split(',').map(Number)
 const exact=(v.length>=4&&v.length<=6&&v.every(Number.isFinite)&&Math.abs(v[0])<104000&&Math.abs(v[1])<87000&&Math.abs(v[4]||0)<800)
 let explicitStart=false
 if(exact&&!params.has('shop')){
  const near=nearestStart(v[0],v[1],landings,whole,v[4])
  const landing=landings[entry]
  if(!params.has('spot')||!landing||Math.hypot(v[0]-landing[0],v[1]-landing[1])>130){
   if(near.d<83)entry=near.id
   else explicitStart=true
  }
 }
 const area=params.get('area');
 const point=(params.get('view')||'').split(',').map(Number);
 const findId=identify(params.get('building'));
 const found=findId?await gazetteer.at(findId).catch(()=>null):null
 const shop=retail.entries.get(params.get('shop'))
 const z=precincts.lookup.get(params.get('estate'))
 if(shop)shopVisit(shop,false)
 else if(z)showZone(z,0)
 else if(found)await followPlace(found,0);
 else if(point.length===6&&point.every(Number.isFinite)&&Math.abs(point[0])<110000&&Math.abs(point[1])<91000&&point[2]>=3.2&&point[2]<=760000&&point[4]<=90&&point[4]>=-89.001&&Math.abs(point[5])<2000){
  destination=landmarks[entry]?entry:first;go(landmarks[destination][0],...point,0,false,clamp(+params.get('fov')||43,20,109))
 }else if(explicitStart)go('自由浏览',v[0],v[1],110,-v[2],39,(v[4]||0)+1.64,0)
 else if(Object.hasOwn(c.districts,area)){
  const [x,n,a]=c.districts[area];go(area,x,n,clamp(Math.sqrt(a)*460,4700,15300),0,53,0,0);
 }else visit(Number.isInteger(entry)&&landmarks[entry]?entry:0,0);
 if(['sat','source','home'].includes(params.get('layer')))mode=params.get('layer');
 style();
 if(params.get('play')==='book')play.trip.open()
 else if(params.get('play')==='map')play.navigation.open()
 else if(params.has('play')&&play.trip.start(params.get('play'),params.get('route'))){}
 else if(shop&&!shop.blocked||params.has('walk')){
  foot.start(exact?v:null)
 }
 Promise.allSettled([preparing,linked]).then(()=>{
  performance.mark('city-detailed-shaders')
  preview.finish();wake()
 })
 requestAnimationFrame(animate);
 if(params.has('qa'))window.cityQA={surfaceStats,get view(){return [aim.x,-aim.z,distance(),bearing(),pitch(),aim.y-ht(aim.x,-aim.z)]},ctr,hit,ht,keys,light,get play(){return play},get landing(){return landingTool},get ready(){return preview.finished&&!dirty&&!ctr.engaged&&pass.settled&&!precincts.loading&&!loading&&foot.isReady&&!tiles.reviewBusy&&!tiles.farPending&&!streets.busy&&!grounds.busy&&!sport.busy&&!places.busy&&!canopy.pending&&!arch.pending&&!anim&&tiles.busy===0&&tiles.jobs.length===0},get report(){return {view:this.view,feet:foot.active?[foot.coords,foot.lastStats]:undefined,ssaa:pass.done,places:places.groups.size,courts:grounds.cache.size,sport:sport.loaded.size,streetTiles:streets.loaded.size,cars:streets.fleet.amount,streetProps:streets.lamps.p,roadLabels:streets.wordmarks.items,roadMissing:streets.wordmarks.skipped,trees:canopy.total,nearTrees:canopy.closeCount,facades:arch.total,pieces:arch.forms.p,shops:arch.signs.items,streetItems:arch.fittings.records.length,missingSigns:arch.signs.skipped,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,memory:renderer.info.memory,errors:tiles.errors}},visit,go,tiles,camera,scene,renderer,atlasUI,arch,pass,wake,foot,retail,shopVisit,precincts,showZone};
 if(distance()>850||params.has('panorama'))tiles.background().catch(e=>{console.warn(e);flash('全域底图加载失败')})
 
}
main().catch(err=>{console.error(err);$('startMsg').textContent='载入失败 · '+err.message});

