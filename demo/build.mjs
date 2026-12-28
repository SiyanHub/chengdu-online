/** Build the independent, offline arcade. No GIS downloads or city directory. */
import {mkdirSync,readFileSync as read,writeFileSync as write,existsSync,copyFileSync as copy,readdirSync,lstatSync} from 'node:fs'
import {dirname,join,resolve,relative,sep} from 'node:path'
import {fileURLToPath} from 'node:url'
import {brotliDecompressSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {build} from 'esbuild'
import {webFile,covers,pageDefine} from './pages.mjs'
import {strict as assert} from 'node:assert'
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..')
process.chdir(root)
const site=process.argv.includes('--pages')
const dest=resolve(site?'dist/pages':'dist/jinli'),v='viewer/next/',assets='city/v2/'
const isDesktop=process.argv.includes('--desktop')
assert(!(site&&isDesktop),'Choose either desktop or static hosting')
const manifestFiles=[]
function out(name,data){
 if(site){
  const file=webFile(name,data)
  if(!file)return
  name=file[0];data=file[1]
 }
 save(name,data)
}
function save(name,data){
 if(!name||(name.startsWith('.')&&name!=='.nojekyll')||name.includes('..')||resolve(dest,name)===dest||!resolve(dest,name).startsWith(dest+sep))throw Error('Unsafe asset '+name)
 const file=join(dest,name)
 for(let p=file;p!==root;p=dirname(p)){
  if(existsSync(p)&&lstatSync(p).isSymbolicLink())throw Error('Indirect output '+p)
 }
 mkdirSync(dirname(file),{recursive:true})
 write(file,data)
 if(site)manifestFiles.push([name.replaceAll('\\','/'),createHash('sha256').update(data).digest('hex')])
}
const utf=f=>read(f,'utf8')
function tree(src,tgt,pattern){
 for(const f of readdirSync(src,{withFileTypes:true})){
  if(f.isDirectory())tree(join(src,f.name),join(tgt,f.name),pattern)
  else if(f.isFile()&&pattern.test(f.name))out(join(tgt,f.name),read(join(src,f.name)))
 }
}
const art='demo/art/',manifest=JSON.parse(utf(art+'manifest.json'))
for(const [key,r]of Object.entries(manifest)){
 const data=read(art+key)
 assert.equal(data.length,r.size,key)
 assert.equal(createHash('sha256').update(data).digest('hex'),r.sha256,key)
 if(key.endsWith('.glb.br'))out(assets+'places/'+key.slice(0,-3),brotliDecompressSync(data))
 else out(assets+key,data)
}
out(assets+'geometry.json','{"0_0":[1]}\n')
out(assets+'summary.json',JSON.stringify({tiles:1,edition:'jinli',units:'metre',georeferenced:false})+'\n')
out(assets+'roadboards.json','{}\n')
if(existsSync(art+'album'))tree(art+'album',assets,/\.jpg$/)
tree('viewer/fonts','viewer/fonts',/\.(?:woff2|css|txt)$/)
for(const name of ['THREE','LUCIDE']){
 const path='viewer/'+name+'-LICENSE.txt'
 out(path,read(path))
}
for(const file of readdirSync(v).filter(n=>n.endsWith('.css')&&!['driveGuide.css','cabJob.css','bus.css'].includes(n)||n==='seal.svg'))out(v+file,read(v+file))
out(v+'stage.css',utf('demo/stage.css')+'\n'+utf('demo/districtMap.css'))
const page=utf(v+'index.html').replaceAll('\r','')
function section(a,b){
 const x=page.indexOf(a),y=page.indexOf(b,x+1)
 assert(x>=0&&y>x,'Missing HUD element '+a)
 return page.slice(x,y)
}
const pref=section('<!doctype',' <div id="lookup">')
 .replace('<html lang="zh-CN">','<html lang="zh-CN" data-album="chengdu.jinli.v1">')
 .replace('成都 Online · 三维城市模型','成都 Online · 蓉城漫游')
 .replace('成都三维地图','蓉城漫游互动街区')
 .replace('<link rel="stylesheet" href="./driveGuide.css">','')
 .replace('<link rel="stylesheet" href="./cabJob.css">','')
 .replace('<link rel="stylesheet" href="./bus.css">','')
 .replace('</head>','<link rel="stylesheet" href="./stage.css">\n</head>')
const widgets=section('<aside id="inspect"','<div id="geoTools">')
 .replaceAll('查看全市','俯瞰整个街区').replace(/ *<button id="ruler"[^\n]+\n/,'')
 .replace('地点集','街区漫游')
const html=pref+
 '<button id="episode" class="glass" title="切换街区  B" aria-haspopup="dialog">换街区</button><div id="matches" hidden></div>\n'+
 section(' <div class="right">','<aside id="layersPanel"').replaceAll('地图图层','街区设置').replace('<span>图层</span>','<span>设置</span>')+
 '<aside id="layersPanel" class="glass box" aria-label="街区设置" hidden><div class="panel-head"><h2>街区设置</h2><button class="x" data-close aria-label="关闭"><i data-icon="x"></i></button></div><div class="switches">'+
 '<label><i data-icon="car"></i>街头车流<input type="checkbox" id="traffic" checked></label>'+
 '<label><i data-icon="foot"></i>街头行人<input type="checkbox" id="walkers" checked></label>'+
 '<label><i data-icon="sun"></i>日照阴影<input type="checkbox" id="shadows" checked></label>'+
 '<label><i data-icon="fast"></i>移动时优先流畅<input type="checkbox" id="flow" checked></label>'+
 '</div><p class="note">自由步行时出现行人和车辆。驾车挑战与游记拍照时暂停街头活动。</p></aside>\n'+
 widgets+'<footer><a id="credit" href="/SOURCES.md" target="_blank" rel="noopener">独立游戏场景 · © OpenStreetMap 贡献者 · 资料</a></footer>\n'+
 section('<button class="glass" id="returnUI"',' <h2>成都三维城市模型')+
 '<h2>蓉城漫游</h2><p>按 B 换街区，按 N 打开街区地图，点选步行落点或附近上车点。按 M 打开游记，挑个挑战。每个场景保留建筑的米制尺寸，街区之间独立布景，外围道路和街坊按游戏编排。</p>\n'+
 section(' <h3>自由飞行',' <p>也可输入').replace('<span>聚焦建筑</span><b>选中后 F / 双击</b>','<span>聚焦</span><b>双击目标</b>')+
 section('<h3>成都游记','<h3>查找楼栋').replace(/<p class="guideHelp">.*?<\/p>/,'')+
 '<a href="/SOURCES.md" target="_blank" rel="noopener">资料与署名 <i data-icon="arrow"></i></a>\n'+
 page.slice(page.lastIndexOf('</dialog>')).replace('正在载入三维模型','正在载入街区')
for(const css of ['stage','poems','wingWatch','drive','eastRide','journal']){
 assert(html.includes('href="./'+css+'.css"'),'Missing style in game page '+css)
}
assert(!/href="\.\/(bus|driveGuide|cabJob)\.css"/.test(html),'Unexpected city stylesheet')
const wasmPath=process.env.DEMO_WASM||v+'engine.wasm'
const hasWasm=existsSync(wasmPath)
if(hasWasm)out(v+'engine.wasm',read(wasmPath))
if(isDesktop){
 const exe=process.env.DEMO_EXE||'成都 Online.exe'
 assert(hasWasm&&existsSync(exe),'Build both the WebAssembly core and the desktop application before packaging.')
 out('成都 Online.exe',read(exe))
}
out('start.py',utf('start.py').replace('成都 Online · 三维城市模型','成都 Online · 蓉城漫游').replace('range(18761,18781)','range(18821,18841)').replace('near 18761','near 18821'))
out('SOURCES.md',read('demo/ATTRIBUTION.md'))
out('README.md',read('demo/README.md'))
const thumbs=readdirSync(art+'album/thumb',{recursive:true}).filter(n=>n.endsWith('.jpg')).map(f=>f.split(sep).join('/')).sort()
const result=await build({entryPoints:['demo/main.mjs'],bundle:true,minify:true,format:'esm',target:'es2022',write:false,legalComments:'inline',define:{...(site?pageDefine():{}),CHENGDU_ARCADE:'true',HAS_WASM:JSON.stringify(hasWasm),STAGE_THUMBS:JSON.stringify(thumbs)}})
// Avoid pulling the city camera catalogue, parking routes or tile list
// into the browser runtime when modules are reused between editions.
const output=result.outputFiles[0]
for(const s of ['-25930,31331','7247,-3169','-15795,','-3097.705','-3094.7','-586.876','-22410,','-44819,25735','-1732.16','gates-5_1','drive.bin','context.bin','7519.756,2312','5095,-875','-16645.531','-16788.973','7520,2300','-3753.246,221.736','-3718.6897','-1448.57,-1405.31','c672276','c504413','c1614184','c3450687']){
 assert(!output.text.includes(s),'Unexpected city catalogue data in arcade '+s)
}
out(v+'app.js',output.contents)
out(v+'index.html',html)
if(site){
 await covers(save)
 if(hasWasm&&existsSync('dist/jinli/THIRD-PARTY.txt'))save('THIRD-PARTY.txt',read('dist/jinli/THIRD-PARTY.txt'))
 assert.equal(manifestFiles.length,new Set(manifestFiles.map(r=>r[0])).size)
 write('dist/pages-files.json',JSON.stringify(Object.fromEntries(manifestFiles),null,1)+'\n')
}
console.log(relative(root,dest),hasWasm?'Rust + WebGL':'WebGL fallback',isDesktop?'Desktop':'Browser')
