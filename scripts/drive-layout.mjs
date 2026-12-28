/** Inspect hit targets before and after a UI-only achievement fixture.
 * scripts/cab_job_test.mjs exercises a full shift with ordinary driving.
 */
import {app,openBrowser,setup,pause,target} from './shots.mjs'
import {driveSource} from './drive-source.mjs'
import {strict as assert} from 'node:assert'
const groups=[[320,568],[360,740],[375,812],[390,844],[412,915],[438,805],[680,766],[768,1024],[844,390],[667,375],[568,320]]
const browser=await openBrowser()
try{
 const p=await setup(browser,390,844,{isMobile:true,hasTouch:true})
 await driveSource(p,app)
 const goals=[]
 await p.goto(app+'?qa&aa=1&play=drive&traffic=0&walkers=0',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.foot.active&&!cityQA.foot.pending&&cityQA.play.probe()?.label==='上车',null,{timeout:62000})
 await p.locator('#useNearby').tap()
 await p.waitForFunction(()=>cityQA.play.drive.active&&document.body.classList.contains('driving'))
 for(const step of ['start','earned']){
  if(step==='earned'){
   await p.evaluate(()=>{
    const j=cityQA.play.trip
    j.complete('送达 4 单 · 平均 98 分')
    document.getElementById('goalName').textContent='玉林的士'
    document.getElementById('advanceQuest').textContent='查看游记'
   })
  }
  for(const [width,height]of groups){
   await p.setViewportSize({width,height})
   await pause(185)
   const errors=await p.evaluate(()=>{
    const covered=[]
    for(const b of document.querySelectorAll('.carSwitches button,.carSound button,.carTouch button,#useNearby,.taskTop button,#advanceQuest')){
     const r=b.getBoundingClientRect()
     if(!r.width||!r.height||getComputedStyle(b).visibility==='hidden')continue
     for(const u of [.2,.5,.8])for(const v of [.2,.5,.8]){
      const top=document.elementFromPoint(r.x+u*r.width,r.y+v*r.height)
      if(!b.contains(top))covered.push([b.id||b.dataset.pedal,top?.closest('button,section,div')?.id||top?.tagName])
     }
    }
    return [...new Set(covered.map(x=>x.join('/')))]
   })
   if(errors.length){goals.push({step,width,errors});console.log(step,width,errors)}
   if(width===390||errors.length)await p.screenshot({path:target+'/cab-layout-'+step+'-'+width+'.jpg',quality:90})
  }
 }
 assert.deepEqual(p.errors,[])
 assert.deepEqual(goals,[])
 console.log('Touch drive controls clear at',groups.length,'dimensions in both states.')
}finally{await browser.close()}
