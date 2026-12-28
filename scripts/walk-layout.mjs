/** Regression for the first-person shortcut strip, including the extra
 * map button. Resize the same live scene and replay the transient walk hint. */
import {app,target,openBrowser,setup,pause} from './shots.mjs'
import {mkdirSync,writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const b=await openBrowser()
const report=[],variant=process.env.ARCADE==='1'?'arcade':'city'
try{
 for(const touch of [false,true]){
  const p=await setup(b,touch?390:1264,touch?844:792,{isMobile:touch,hasTouch:touch})
  const spot=variant==='arcade'?'district=nature&spot=0':'spot=109'
  await p.goto(app+'?qa&aa=1&'+spot+'&walk&walkers=0&traffic=0',{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.ready&&cityQA.foot.active,null,{timeout:75000})
  await p.evaluate(()=>document.fonts.ready)
  for(const [width,height]of touch?[[390,844],[360,780],[430,932],[768,1024],[844,390]]:[[1264,792],[1440,810],[920,600],[919,620],[768,640],[640,524],[1280,400]]){
   await p.setViewportSize({width,height})
   await p.evaluate(()=>document.body.classList.add('instructions'))
   await pause(475)
   const r=await p.evaluate(()=>{
    const ids=['walkBar','stick','walkHelp','trail','north','right','useNearby']
    const nodes=ids.map(k=>document.getElementById(k)).filter(n=>n&&n.offsetWidth&&getComputedStyle(n).visibility==='visible'&&Number(getComputedStyle(n).opacity)>.25)
    const boxes=nodes.map(n=>{
     const {x,y,right,bottom}=n.getBoundingClientRect()
     return [n.id,x,y,right,bottom]
    })
    const hits=[]
    for(const [i,[id,x,y,r,b]]of boxes.entries()){
     if(x<-.1||y<-.1||r>innerWidth+.1||b>innerHeight+.1)hits.push(id+' outside')
     for(const [k,x0,y0,r0,b0]of boxes.slice(0,i)){
      const w=Math.min(r,r0)-Math.max(x,x0),h=Math.min(b,b0)-Math.max(y,y0)
      if(w>.5&&h>.5)hits.push([id,k,w,h])
     }
    }
    return {boxes,hits}
   })
   console.log(width,height,touch?'tap':'pc',r.hits)
   report.push({width,height,touch,...r})
   if(r.hits.length||width===1264||width===390)await p.screenshot({path:target+'/walk-layout-'+variant+'-'+width+'.jpg',quality:92})
  }
  assert.deepEqual(p.errors,[])
  await p.close()
 }
 mkdirSync(target,{recursive:true})
 writeFileSync(target+'/walk-layout-'+variant+'.json',JSON.stringify(report,null,1))
 assert.ok(report.every(r=>!r.hits.length))
}finally{await b.close()}
