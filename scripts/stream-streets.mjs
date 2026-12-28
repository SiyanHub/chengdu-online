/** Deliberately defer road.jpg until several frames after the game opens. */
import {app,openBrowser,setup,pause} from './shots.mjs'
import {strict as assert} from 'node:assert'
const browser=await openBrowser()
try{
 for(const district of ['nature','jinli','east']){
  const p=await setup(browser,1280,800)
  const warnings=[]
  p.on('console',m=>{if(m.type()==='warning'&&m.text().includes('Texture marked'))warnings.push(m.text())})
  let unblock,requests=0
  const streamed=new Promise(r=>{unblock=r})
  await p.route('**/material/road.jpg',async route=>{
   requests++
   await streamed
   await route.continue()
  })
  try{
   await p.goto(app+'?district='+district+'&qa&aa=1',{waitUntil:'domcontentloaded'})
   await p.waitForFunction(()=>window.cityQA?.foot&&document.getElementById('startup').hidden,null,{timeout:45000})
   await pause(400)
   const lookup=()=>p.evaluate(()=>{
    const roads=[]
    cityQA.scene.traverse(m=>{
     if(!m.geometry?.attributes.lane||!m.material?.map)return
     const t=m.material.map
     roads.push([t.repeat.x,t.repeat.y,t.image?.width||0,t.version])
    })
    return roads
   })
   const before=await lookup()
   const scale=district==='east'?.23:.25
   assert.equal(requests,1)
   assert.deepEqual(before,[[scale,scale,0,0]])
   unblock()
   for(let i=0;i<60&&!(await lookup())[0]?.[2];i++)await pause(100)
   const after=await lookup()
   assert.ok(after[0][2]>0&&after[0][3])
   assert.deepEqual(warnings,[])
   assert.deepEqual(p.errors,[])
   console.log(district,before,after,'one request, no premature texture updates')
  }finally{unblock();await p.close()}
 }
}finally{await browser.close()}
