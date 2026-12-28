/** Emit a static, subdirectory-safe edition of the same theatre. No server,
 * source checkout, user data or map layers are part of this publish tree. */
import {readFileSync as read,existsSync} from 'node:fs'
import {gzipSync,gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
import {build} from 'esbuild'

const packed={}
const revision=data=>createHash('sha256').update(data).digest('hex').slice(0,12)
const rooted=data=>data.toString().replace(/(["'`(])\/(city\/v2\/|fonts\/|SOURCES\.md)/g,'$1./$2')
const revisions=new Map()
function versioned(html){
 return html.replace(/(src|href)="\.\/([a-zA-Z/.0-9_-]+\.(?:js|css))"/g,(_,attr,file)=>{
  assert(revisions.has(file),'No digest for '+file)
  return attr+'="./'+file+'?v='+revisions.get(file)+'"'
 })
}
const playStyle=`
#startup .load:after{animation:none;transition:width .21s;width:var(--loaded,0%)}
#startup .load{height:4px;border-radius:4px}
#startup #startMsg{max-width:88vw;line-height:1.65;text-align:center}
`
export function webFile(name,data){
 name=name.replaceAll('\\','/')
 assert(!/(^|\/)(\.\.|\.|\.git|node_modules)(\/|$)/.test(name))
 if(name==='start.py'||name==='README.md')return
 const model=/^city\/v2\/places\/([a-z0-9]+)\.glb$/.exec(name)
 if(model){
  const gz=gzipSync(data,{level:9})
  assert(gunzipSync(gz).equals(data))
  const base='scenes/'+model[1]+'-'+revision(gz)+'.bin'
  packed[model[1]]={url:'./'+base,size:gz.length,raw:data.length}
  return [base,gz]
 }
 if(name.startsWith('viewer/next/'))name=name.slice('viewer/next/'.length)
 else if(name.startsWith('viewer/'))name=name.slice('viewer/'.length)
 if(name==='index.html'){
  const html=versioned(rooted(data))
  revisions.set('play.html',revision(html))
  return ['play.html',html]
 }
 if(name.endsWith('.css'))data=rooted(data)+(name==='stage.css'?playStyle:'')
 if(name==='app.js'){
  data=rooted(Buffer.from(data))
  const wasm=revisions.get('engine.wasm')
  if(wasm){
   const src='./engine.wasm'
   assert(data.includes(src),'Missing game engine URL')
   data=data.replaceAll(src,src+'?v='+wasm)
  }
  assert(!/["'`(]\/(city|fonts|viewer)\//.test(data),'Absolute URL in static build')
 }
 assert(/\.(css|woff2|js|jpg|json|txt|hdr|md|svg|wasm)$/.test(name),name)
 revisions.set(name,revision(data))
 return [name,data]
}
export const pageDefine=()=>({PACKED_SCENES:JSON.stringify(packed)})
export async function covers(out){
 const list=JSON.parse(read('demo/destinations.json'))
 for(const d of list){
  const art=d.id==='jinli'?['wuhou','anshun']:[d.id]
  d.size=art.reduce((n,key)=>n+packed[key].size,0)
  const file=(d.id==='jinli'?'':d.id+'/')+d.spot+'.jpg'
  assert(existsSync('demo/art/album/thumb/'+file))
  d.photo='./city/v2/thumb/'+file
  out('covers/'+d.id+'.jpg',read('demo/postcards/'+d.id+'.jpg'))
 }
 const js=await build({entryPoints:['demo/cover.mjs'],bundle:true,format:'iife',minify:true,write:false,target:'es2022',define:{SCENES:JSON.stringify(list),GAME_VERSION:JSON.stringify(revisions.get('play.html'))}})
 for(const [name,data] of [['cover.js',js.outputFiles[0].contents],['cover.css',read('demo/cover.css')]]){
  revisions.set(name,revision(data))
  out(name,data)
 }
 out('index.html',versioned(read('demo/cover.html','utf8')))
 out('.nojekyll','\n')
 console.log('Web:',list.length,'districts,',Object.keys(packed).length,'bundles,',Object.values(packed).reduce((n,v)=>n+v.size,0),'packed bytes')
}
