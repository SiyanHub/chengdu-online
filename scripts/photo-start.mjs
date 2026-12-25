/** Cold-start regression. Press the shutter as soon as it is offered. */
import {openBrowser,setup,app,target} from './shots.mjs'
import {strict as assert} from 'node:assert'
const browser=await openBrowser()
try{
 const p=await setup(browser,1280,764)
 const t0=Date.now()
 await p.goto(app+'?qa&play=photo',{waitUntil:'domcontentloaded'})
 await p.waitForFunction(()=>window.cityQA?.play?.trip?.focus&&!document.querySelector('#useNearby').hidden,null,{timeout:90000})
 const start=await p.evaluate(()=>[cityQA.play.trip.host.photoReady,document.querySelector('#useLabel').textContent])
 await p.keyboard.press('f')
 const post=await p.evaluate(()=>({wish:cityQA.play.trip.wish,ready:cityQA.play.trip.host.photoReady}))
 assert(post.ready||post.wish)
 console.log('shutter',start,post,Date.now()-t0)
 if(post.wish)await p.screenshot({path:target+'/shutter-wait.jpg',quality:92})
 await p.waitForFunction(()=>!document.querySelector('#tripSave').hidden,null,{timeout:90000})
 const shot=await p.evaluate(async()=>{
  const a=document.querySelector('#tripSave')
  const img=await (await fetch(a.href)).blob()
  const bitmap=await createImageBitmap(img)
  return [img.type,img.size,bitmap.width,bitmap.height,!!cityQA.play.trip.finished,cityQA.play.trip.host.photoReady]
 })
 console.log('capture',shot,Date.now()-t0)
 assert.equal(shot[0],'image/jpeg')
 assert(shot[1]>12000&&shot[2]>500&&shot[3]>380&&shot[4]&&shot[5])
 assert.deepEqual(p.errors,[])
}finally{await browser.close()}