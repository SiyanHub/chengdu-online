/** Exercise the actual layers controls and normal-mode GPU texture lifecycle.
 * By default no browser route or viewer module is replaced. */
import {setup,openBrowser,ready,app} from './shots.mjs'
import {checkField} from './ghosts_readback.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const source=process.env.GHOST_SOURCE==='1',mobile=process.env.MOBILE==='1'
const code=readFileSync('viewer/next/ghosts.mjs','utf8')
const cases=JSON.parse(code.match(/^const records=(.*)$/m)[1])
const browser=await openBrowser(),report={bundled:!source,simulatedTouch:mobile,visits:[]}
try{
 const page=await setup(browser,mobile?430:1210,mobile?900:790,mobile?{hasTouch:true,isMobile:true}:{})
 if(source){
  const {build}=await import('esbuild')
  const bundle=await build({entryPoints:['viewer/next/main.js'],bundle:true,write:false,
   minify:true,format:'esm',target:'es2022'})
  const script=new URL(app.endsWith('candidate.html')?'candidate.js':'app.js',app).href
  await page.route(script,req=>req.fulfill({contentType:'text/javascript',body:bundle.outputFiles[0].text}))
 }
 await page.goto(app+'?qa=1&hour=day&aa=1',{waitUntil:'domcontentloaded'})
 await ready(page,220)
 const valid=await page.evaluate(()=>!!window.cityQA.tiles.places.ghosts)
 assert.ok(valid,'Bundle does not include the new placement module')
 const press=async sel=>{
  const node=page.locator(sel)
  if(mobile)await node.tap({timeout:6500})
  else await node.click({timeout:6500})
  await page.waitForTimeout(175)
  await ready(page,180)
 }
 for(const spec of [...cases,cases[0]]){
  const [key,,[src,j],[dst,k]]=spec
  const response=await page.request.get(new URL('/city/v2/solid/'+key+'.json',app).href)
  assert.equal(response.ok(),true)
  const rows=await response.json(),a=rows[j],b=rows[k]
  assert.equal(a[1],src);assert.equal(b[1],dst)
  await page.evaluate(([x,y])=>cityQA.go('住宅轮廓',x,y,210,-63,58,27,0,false,46),a.slice(10,12))
  await page.waitForTimeout(425);await ready(page,250)
  const states=[]
  async function state(mode,want,review=false){
   const value=await page.evaluate(({key,j,k,src,dst})=>{
    const q=window.cityQA,{tiles}=q,p=tiles.places
    const m=tiles.tiles.get(key).blocks.children[0],ix=m.geometry.index.array
    const folded=i=>{
     const rows=m.userData.rows,lo=3*(i?rows[i-1][0]:0),hi=3*rows[i][0]
     return ix.subarray(lo,hi).every(v=>v===ix[lo])
    }
    return [
      tiles.mode,!!tiles.review,p.ghosts?.get(src)===dst,p.replaced.has(src),
      p.replaced.has(dst),folded(j),folded(k),tiles.errors
    ]
   },{key,j,k,src,dst})
   assert.deepEqual(value,[mode,review,want,want,false,want,false,[]])
   states.push([mode,want,review])
  }
  const fields=async corrected=>{
   const hashes=[]
   for(const ambient of [false,true]){
    const hit=await page.evaluate(checkField,{spec,key,src,ambient,corrected})
    assert.equal(!!hit.changed,corrected)
    hashes.push(hit.hash)
   }
   return hashes
  }
  await state('normal',true)
  const active=await fields(true)
  await press('#layers')
  await press('#layersPanel label:has(#windows)')
  await state('normal',false)
  const original=await fields(false)
  await press('#layersPanel label:has(#windows)')
  await state('normal',true)
  assert.deepEqual(await fields(true),active)
  await press('[data-style="home"]')
  await state('home',false)
  await press('[data-style="source"]')
  await state('source',false)
  await press('#layersPanel label:has(#review)')
  await state('source',false,true)
  await press('#layersPanel label:has(#review)')
  if(await page.evaluate(()=>!!cityQA.tiles.cfg.aerial)){
   await press('[data-style="sat"]')
   await state('sat',false)
  }
  await press('[data-style="normal"]')
  await state('normal',true)
  assert.deepEqual(await fields(true),active)
  await press('#layers')
  console.log(src,states.length,'states, both GPU fields restored and reapplied')
  report.visits.push({src,states,active,original})
 }
 assert.deepEqual(page.errors,[])
 if(!source){
  const file=mobile?'touch':'live'
  writeFileSync('checks/ghosts/'+file+'.json',JSON.stringify(report,null,1)+'\n')
 }
}finally{await browser.close()}
