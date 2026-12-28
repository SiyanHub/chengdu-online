/** Reproduce camera framing, raw-number lookup and cancellation for the four reviewed pairs.
 * GHOST_SOURCE=1 builds in memory and additionally blocks the redirected freeView
 * promise so delayed cleanup and repeated-click races are deterministic. */
import {setup,openBrowser,ready,app} from './shots.mjs'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const source=process.env.GHOST_SOURCE==='1',mobile=process.env.MOBILE==='1'
const cases=JSON.parse(readFileSync('checks/ghosts/selected.json','utf8'))
const browser=await openBrowser()
try{
 const p=await setup(browser,mobile?430:1210,mobile?900:790,mobile?{hasTouch:true,isMobile:true}:{})
 if(source){
  const {build}=await import('esbuild')
  const inject={name:'delay-camera',setup(builder){
   builder.onLoad({filter:/[\\/]find\.js$/},({path})=>{
    const fn='export async function freeView(item,size,terrain){'
    const original=readFileSync(path,'utf8')
    assert.ok(original.includes(fn))
    return {contents:original.replace(fn,fn+
     'if(window.delayId===item.id){window.delayId=null;await new Promise(r=>{window.releaseDelayed=r})}')}
   })
  }}
  const bundle=await build({entryPoints:['viewer/next/main.js'],bundle:true,write:false,
   minify:true,format:'esm',target:'es2022',plugins:[inject]})
  const script=new URL(app.endsWith('candidate.html')?'candidate.js':'app.js',app).href
  await p.route(script,req=>req.fulfill({contentType:'text/javascript',body:bundle.outputFiles[0].text}))
 }
 await p.goto(app+'?qa=1&hour=day&aa=1',{waitUntil:'domcontentloaded'})
 await ready(p,250)
 const press=async selector=>{
  const control=p.locator(selector).first()
  if(mobile)await control.tap({timeout:8000})
  else await control.click({timeout:8000})
 }
 const choose=async id=>{
  const field=p.locator('#search')
  await field.fill('')
  await field.fill(id)
  await press('#matches button.address')
 }
 const check=async({key,source:{id:src},target:{id:dst}},raw=false)=>{
  const id=raw?src:dst
  await p.waitForFunction(id=>{
   const card=document.querySelector('#inspect')
   return !card.hidden&&card.dataset.current===id
  },id,{timeout:25000})
  await ready(p,210)
  const pos=await p.evaluate(({key,id})=>{
   const q=cityQA,r=q.tiles.tiles.get(key).blocks.children[0].userData.rows.find(r=>r[1]===id)
   const v=q.camera.position.clone().set(r[10],r[9]-500+r[3]*.5,-r[11]).project(q.camera)
   const card=document.getElementById('inspect').getBoundingClientRect()
   const x=Math.round((1+v.x)*innerWidth/2),y=Math.round((1-v.y)*innerHeight/2)
   const bottom=card.width>=innerWidth*.7 && card.top>innerHeight*.32
   return {x,y,w:Math.round(bottom?innerWidth:card.left),h:Math.round(bottom?card.top:innerHeight),z:v.z}
  },{key,id})
  console.log(src,id,pos)
  assert.ok(pos.z>-1&&pos.z<1&&Math.abs(pos.x/pos.w-.5)<.12&&Math.abs(pos.y/pos.h-.5)<.2,
   'Retained building hidden by card or outside frame')
 }
 for(const c of cases){await choose(c.source.id);await check(c)}
 // Clear the selection and verify that a new click cannot reopen an old card.
 await p.keyboard.press('Escape')
 assert.ok(await p.locator('#inspect').isHidden())
 await choose(cases[0].source.id)
 await choose(cases[1].source.id)
 await check(cases[1])
 // Toggle off the placement corrections and verify the original record is searchable.
 await press('#layers')
 await press('#layersPanel label:has(#windows)')
 await press('#layers')
 await choose(cases[1].source.id)
 await check(cases[1],true)
 await press('#layers')
 await press('#layersPanel label:has(#windows)')
 await press('#layers')
 if(source){
  const delayed=async()=>{
   await p.evaluate(id=>{window.releaseDelayed=null;window.delayId=id},cases[1].target.id)
   await choose(cases[1].source.id)
   await p.waitForFunction(()=>!!window.releaseDelayed,null,{timeout:10000})
  }
  const release=async()=>{
   await p.evaluate(()=>{window.releaseDelayed();window.releaseDelayed=null})
   await p.waitForTimeout(1080)
   await ready(p,130)
  }
  const camera=()=>p.evaluate(()=>cityQA.view)
  const fixed=async()=>{
   await ready(p,350)
   const prior=await camera()
   await release()
   const now=await camera()
   assert.ok(now.every((val,j)=>Math.abs(val-prior[j])<.01),'Delayed request moved camera')
   assert.ok(await p.locator('#inspect').isHidden(),'Delayed request reopened dismissed card')
  }
  await delayed()
  await p.keyboard.press('Escape')
  await fixed()
  if(!mobile){
   await delayed()
   await p.mouse.move(470,420)
   await p.mouse.down({button:'right'})
   await p.mouse.move(565,406,{steps:8})
   await p.mouse.up({button:'right'})
   await fixed()
  }
  for(const next of [cases[1],cases[2]]){
   await delayed()
   await choose(next.source.id)
   await check(next)
   const prior=await camera()
   await release()
   await check(next)
   assert.deepEqual(await camera(),prior)
  }
 }
 assert.deepEqual(p.errors,[])
 console.log(source?'Source with delayed search passed':'Unmodified bundle passed',mobile?'simulated touch':'desktop')
}finally{await browser.close()}
