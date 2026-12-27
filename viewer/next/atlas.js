import {TrainFront,BookOpen,Armchair,Lightbulb,Volleyball,Coffee,CarFront,SlidersHorizontal,Store,ArrowUpRight,ChevronLeft,ChevronRight,ChevronDown,Moon,Sunset,Sun,X,MapPin,Map,Navigation,Search,Camera,Construction,Trees,Route,Scan,Info,Plus,Minus,Grid2X2,Layers,Ruler,Maximize,House,Building2,Eye,LocateFixed,Download,Box,Copy,Landmark,PanelTopOpen,Footprints,Move3d,RotateCcw,ScanLine,ChevronsRight,Link,ArrowUp,Mouse,MousePointer2} from 'lucide';
const icons={rail:TrainFront,book:BookOpen,bench:Armchair,bulb:Lightbulb,ball:Volleyball,tea:Coffee,car:CarFront,tool:SlidersHorizontal,store:Store,arrow:ArrowUpRight,left:ChevronLeft,right:ChevronRight,down:ChevronDown,moon:Moon,sunset:Sunset,sun:Sun,x:X,pin:MapPin,map:Map,nav:Navigation,search:Search,photo:Camera,site:Construction,tree:Trees,road:Route,fit:Scan,info:Info,plus:Plus,minus:Minus,gallery:Grid2X2,layers:Layers,ruler:Ruler,full:Maximize,house:House,detail:Building2,show:Eye,center:LocateFixed,download:Download,block:Box,copy:Copy,source:Landmark,outline:PanelTopOpen,foot:Footprints,drone:Move3d,reset:RotateCcw,level:ScanLine,fast:ChevronsRight,link:Link,up:ArrowUp,mouse:Mouse,pointer:MousePointer2};
export const icon=k=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons[k].map(([t,attrs])=>'<'+t+' '+Object.entries(attrs).map(([key,v])=>key+'="'+v+'"').join(' ')+'/>').join('')+'</svg>';
const $=id=>document.getElementById(id),all=q=>Array.from(document.querySelectorAll(q)),pad=n=>String(n).padStart(2,'0');
import {extraInfo} from './itinerary.mjs';
export const names=[
 ['锦江区','Chengdu IFS',1],['城市原点','Tianfu Square',1],['成华区','Panda Tower',1],
 ['高新区','Financial City',1],['高新区','Global Center',1],['锦江','Anshun Bridge',2],
 ['青羊区','Kuanzhai Alley',2],['武侯区','Wuhou Shrine',2],['成华区','East Station',3],
 ['成华区','Eastern Suburb Memory',2],['武侯区','Sichuan University',3],['成华区','Panda Base',4],
 ['简阳','Tianfu Airport',3],['双流区','Shuangliu Airport',3],['天府新区','Xinglong Lake',4],
 ['都江堰市','Chengdu Neusoft University',3],['都江堰市','Mount Qingcheng',4],['都江堰市','Dujiangyan',4],
 ['大邑县','Xiling Snow Mountain',4],['青羊区','Changcheng Garden',3],['四川','Chengdu',4],
 ['龙泉驿区','Greenland Tower',1],['天府新区','Tianfu Center',1],...extraInfo
];
export const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
export function atlas({spots,visit,hide,resetSelection,style,capture,first}){
 let active=0,filter=0,hoverTimer,spot='',hour='gold',section=null;
 const address=new URLSearchParams(location.search);
 const menu=$('toolMenu'),controls=$('controls')
 function compact(open){
  controls.classList.toggle('expanded',open)
  menu.setAttribute('aria-expanded',String(open))
  menu.setAttribute('aria-label',(open?'收起':'展开')+'视角与工具')
  menu.querySelector('i').innerHTML=icon(open?'x':'tool')
 }
 menu.onclick=()=>compact(!controls.classList.contains('expanded'))
 document.addEventListener('pointerdown',ev=>{if(controls.classList.contains('expanded')&&!controls.contains(ev.target))compact(false)})
 controls.addEventListener('click',ev=>{
  if(ev.target.closest('#pitch,#ruler,#photo,#full,#focus'))compact(false)
 })
 document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&controls.classList.contains('expanded'))compact(false)})
 const hideAfter=()=>{document.body.classList.add('active');clearTimeout(hoverTimer);hoverTimer=setTimeout(()=>document.body.classList.remove('active'),1650)};
 const clean=on=>{
  hide();resetSelection();document.body.classList.toggle('clean',on);
  if(on){hideAfter();if(!capture)document.querySelector('#space canvas')?.focus()}
 };
 $('photo').onclick=()=>clean(true);$('returnUI').onclick=()=>clean(false);
 window.addEventListener('pointermove',e=>{if(document.body.classList.contains('clean')&&(e.pointerType==='touch'||e.clientX>innerWidth-120&&e.clientY<125))hideAfter()});
 window.addEventListener('touchstart',()=>{if(document.body.classList.contains('clean'))hideAfter()},{passive:true});
 function cycle(step){visit((active+step+spots.length)%spots.length)}
 $('prev').onclick=()=>cycle(-1);$('next').onclick=()=>cycle(1);
 function setTime(t){
  if(!['day','gold','night'].includes(t))return;
  hour=t;document.body.dataset.hour=t;
  all('[data-hour]').filter(e=>e.tagName==='BUTTON').forEach(el=>{
   const selected=el.dataset.hour===hour;
   el.classList.toggle('sel',selected);el.setAttribute('aria-pressed',selected)
  });
  style(hour)
 }
 all('#hours button').forEach(el=>el.onclick=()=>setTime(el.dataset.hour));
 $('mini').onclick=()=>{const show=$('overview').hidden;hide();resetSelection();$('overview').hidden=!show};
 all('[data-close]').forEach(el=>el.onclick=hide);
 $('more').onclick=()=>{
  const show=$('gallery').hidden;hide();resetSelection();$('gallery').hidden=!show;
  if(show){
   if(filter&&names[active]?.[2]!==filter)category(0);
   const chosen=$('sights').children[active];if(chosen)chosen.scrollIntoView({block:'nearest'})
  }
 };
 $('totalSpots').textContent=spots.length;
 function category(idx){
  filter=idx;
  all('#filters button').forEach((el,i)=>{el.classList.toggle('sel',i===idx);el.setAttribute('aria-pressed',i===idx)});
  all('#sights button').forEach((el,i)=>el.hidden=!!idx&&names[i]?.[2]!==idx);
  $('sights').scrollTop=0
 }
 for(const [n,v] of ['全部','地标','人文','城市','山水'].entries()){
  let b=document.createElement('button');b.textContent=v;b.onclick=()=>category(n);$('filters').append(b)
 }
 for(const [i,s] of spots.entries()){
  const b=document.createElement('button');b.dataset.i=i;
  b.innerHTML='<span class="thumb" style="background-image:url(/city/v2/thumb/'+i+'.jpg)"></span><b>'+esc(s[0])+'</b>';
  b.onclick=()=>visit(i);$('sights').append(b)
 }
 category(0);
 $('clear').onclick=()=>{let f=$('search');f.value='';$('clear').hidden=true;f.focus();f.dispatchEvent(new Event('input'))};
 $('search').addEventListener('input',()=>{$('clear').hidden=!$('search').value});
 $('search').addEventListener('focus',resetSelection);
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape')document.body.classList.remove('clean');
  if(e.target.localName==='input'||e.ctrlKey||e.metaKey||document.querySelector('dialog[open]'))return;
  if(e.code==='KeyH')clean(!document.body.classList.contains('clean'));
  if(e.code==='BracketRight')cycle(1);
  if(e.code==='BracketLeft')cycle(-1);
 });
 setTime(address.get('hour')||'gold');
 if(address.has('clean'))document.body.classList.add('clean');
 return {
  setTime,
  update(name,i,zone){
   if(spot===name&&active===i&&section===zone)return;
   section=zone;
   spot=name;active=i;
   const at=spots[i]?.[0]===name,[cat,en]=at?(names[i]||['成都','Chengdu']):['成都','Chengdu'];
   $('category').textContent=zone?.[7]||cat;$('english').textContent=zone?(zone[1]==='residential'?'Neighbourhood':'Site plan'):en;
   $('cover').classList.toggle('local',!at);
   $('place').innerHTML=esc(name).replace(' · IFS',' <span class="latin">IFS</span>');
   $('number').innerHTML=pad(i+1)+'<span>/</span><span>'+pad(spots.length)+'</span>';
   all('#sights button').forEach((el,k)=>el.classList.toggle('sel',k===i&&at))
  }
 }
}
