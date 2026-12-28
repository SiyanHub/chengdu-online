/** Recreate two local journal thumbnails from a running full-city renderer. */
import {app,openBrowser,setup,pause} from './shots.mjs'
import assert from 'node:assert/strict'
assert.equal(new URL(app).hostname,'127.0.0.1')
const b=await openBrowser()
try{
 for(const id of ['cab','bus']){
  const p=await setup(b,740,520)
  await p.goto(app+'?play='+id+'&qa&aa=2',{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA?.play.probe()?.label,null,{timeout:67000})
  if(id==='cab'){
   await p.keyboard.press('KeyF')
   await p.waitForFunction(()=>cityQA.play.drive.active)
  }else{
   await p.keyboard.press('KeyF')
   await p.waitForFunction(()=>cityQA.play.bus.stage==='ready'&&cityQA.play.bus.open===1,null,{timeout:27000})
  }
  // Hide controls only in this test browser. No editing of the rendered pixels.
  await p.addStyleTag({content:'body>:not(#space){visibility:hidden!important} #space :not(canvas){visibility:hidden!important} #space canvas{visibility:visible!important}'})
  await pause(620)
  await p.screenshot({path:'checks/v2/field-'+id+'.jpg',quality:92})
  if(id==='bus'){
   await p.keyboard.press('KeyF')
   await p.waitForFunction(()=>cityQA.play.bus.stage==='ride')
   await p.keyboard.press('KeyC');await pause(500)
   await p.screenshot({path:'checks/v2/field-cabin.jpg',quality:91})
   await p.keyboard.press('KeyC');await pause(1320)
   await p.screenshot({path:'checks/v2/field-bus-out.jpg',quality:91})
  }
  assert.deepEqual(p.errors,[])
  console.log('photographed',id)
  await p.close()
 }
}finally{await b.close()}
