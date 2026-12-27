/** Compare field pixels before and after lossless packing in an actual WebGL context. */
import {strict as assert} from 'node:assert'
import {openBrowser,app,setup,pause} from './shots.mjs'
import fs from 'node:fs'
const root=new URL('/candidate.html',app).href
const old=process.env.BASELINE||'http://127.0.0.1:18763/candidate.html'
const runs=[]
const browser=await openBrowser()
async function test(url,kind){
 const page=await setup(browser,1096,700)
 const t=Date.now(),results={}
 page.on('worker',w=>console.log('worker',new URL(w.url()).pathname))
 const ready=async()=>{await pause(250);await page.waitForFunction(()=>window.cityQA?.ready,null,{timeout:130000})}
 await page.goto(url+'?qa&aa=2&spot=78&hour=night'+(kind==='compatible'?'&compat':''),{waitUntil:'domcontentloaded'})
 for(const [idx,i]of [78,6,64,86,8,37].entries()){
  if(idx)await page.evaluate(i=>cityQA.visit(i,0),i)
  await ready()
  if(idx===0)await page.evaluate(()=>document.getElementById('onFoot').click())
  await ready()
  const data=await page.evaluate(()=>{
   const image=(s,side)=>{
    const c=document.createElement('canvas')
    c.width=s.width;c.height=s.height
    const g=c.getContext('2d',{willReadFrequently:true})
    g.drawImage(s,0,0)
    const v=g.getImageData(0,0,c.width,c.height).data
    let h=0
    for(let k=0;k<v.length;k+=4*73)h=(Math.imul(h,16777619)+v[k]*97+v[k+1]*7+v[k+2])>>>0
    return [c.width,c.height,h]
   }
   const q=cityQA,fields={}
   for(const [k,t] of q.tiles.tiles){
    if(!t.land)continue
    const u=t.land.userData
    if(u.control?.image)fields[k+':base']=image(u.control.image)
    if(u.court?.uCourt?.value?.image)fields[k+':courtyard']=image(u.court.uCourt.value.image)
   }
   return {stats:q.surfaceStats,view:q.view,foot:q.foot.active?q.foot.coords:null,fields,errors:q.tiles.errors}
  })
  if(idx===0)assert(!!data.foot)
  assert.deepEqual(data.errors,[])
  if(kind!=='before'){
   assert(data.stats[kind]>0)
   assert.equal(data.stats.failover,0)
  }
  assert(Object.keys(data.fields).length>0)
  results[i]=data
  if(idx===0)await page.keyboard.press('g')
  console.log(kind,i,Object.keys(data.fields).length,Date.now()-t)
 }
 assert.deepEqual(page.errors,[])
 await page.close()
 return results
}
try{
 const baseline=await test(old,'before')
 for(const k of ['rust','compatible']){
  const after=await test(root,k)
  let n=0
  for(const [i,a] of Object.entries(after)){
   const info=baseline[i]
   for(const [t,x]of Object.entries(info.fields)){
    assert.deepEqual(a.fields[t],x,k+' view '+i+' tile '+t)
    n++
   }
   if(info.foot)assert.deepEqual(a.foot,info.foot)
  }
  console.log('matched',k,n)
  runs.push({mode:k,matched:n,results:after})
 }
 fs.writeFileSync('checks/v2/field-render.json',JSON.stringify(runs,null,2))
}finally{await browser.close()}