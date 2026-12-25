import fs from 'node:fs'
import path from 'node:path'
import {app,openBrowser,setup,ready} from './shots.mjs'
import validator from 'gltf-validator'
import {glb} from './plates.mjs'
const dir=process.env.SAVEDIR||'cache/exports'
fs.mkdirSync(dir,{recursive:true})
const out=process.env.SAVELOG||'checks/v2/savecheck.json'
const log=[]
async function verify(file,result){
 const {doc,buf}=glb(file)
 const issues=await validator.validateBytes(buf,{maxIssues:20,ignoredIssues:['UNUSED_OBJECT']}).then(v=>v.issues)
 const byName=doc.nodes.map(n=>n.name)
 const stats={...result,file,megabytes:+(buf.length/1048576).toFixed(2),nodes:doc.nodes.length,meshes:doc.meshes.length,
  faces:doc.meshes.reduce((a,m)=>a+m.primitives.reduce((b,p)=>b+doc.accessors[p.indices].count/3,0),0),
  windowGroups:byName.filter(t=>t==='开窗与窗格').length,rooftops:byName.filter(t=>t==='屋脊与屋顶设备').length,
  materials:doc.materials.map(m=>m.name),extras:doc.nodes[0].extras,issues}
 console.log(result.id,result.kind,stats.megabytes,stats.nodes,stats.faces,stats.windowGroups,stats.rooftops,issues.numErrors,issues.numWarnings,result.ms)
 if(issues.numErrors+issues.numWarnings)console.log(issues.messages.slice(0,4))
 if(issues.numErrors||!stats.nodes||!stats.faces||doc.asset.generator!=='Chengdu Online / Rust')throw Error('GLB validation failed')
 return stats
}
const browser=await openBrowser()
try{
 const page=await setup(browser,1280,784)
 let last
 for(const action of process.argv.slice(2)){
  const [id,kind='house',label]=action.split(',')
  if(id!==last){
   await page.goto(app+'?qa=1&building='+encodeURIComponent(id))
   await ready(page,180)
   await page.waitForSelector('#inspect[data-current] [data-save="house"]',{timeout:13000})
   last=id
  }
  const model=await page.locator('#inspect').getAttribute('data-current')
  console.log('ready',await page.evaluate(()=>document.documentElement.dataset.engine),id,model)
  const start=Date.now()
  const wait=page.waitForEvent('download',{timeout:60000})
  await page.locator('[data-save="'+kind+'"]').click()
  const dl=await wait
  const target=path.join(dir,label?label+'.glb':dl.suggestedFilename())
  await dl.saveAs(target)
  const result={id,kind,model,ms:Date.now()-start}
  log.push(await verify(target,result))
  fs.writeFileSync(out,JSON.stringify(log,null,2))
  await dl.delete()
  if(page.errors.length)throw Error('render errors')
 }
}finally{await browser.close()}
