/** Render cover photographs directly from the game without interface chrome.
 * Use only the released local theatre, without a network connection. */
import {app,openBrowser,setup,pause} from './shots.mjs'
import {destinations} from './district-list.mjs'
import {strict as assert} from 'node:assert'
import {mkdirSync} from 'node:fs'
const keys=process.argv.slice(2)
const b=await openBrowser()
const out='demo/postcards'
mkdirSync(out,{recursive:true})
try{
 for(const {id,spot}of destinations){
  if(keys.length&&!keys.includes(id))continue
  const p=await setup(b,1816,1080)
  await p.goto(app+'?district='+id+'&qa&aa=3&clean&spot='+spot,{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.ready&&document.getElementById('startup').hidden,null,{timeout:82000})
  await p.evaluate(()=>document.fonts.ready)
  await pause(415)
  assert.equal(await p.evaluate(()=>cityQA.district),id)
  assert.deepEqual(p.errors,[])
  await p.screenshot({path:out+'/'+id+'.jpg',quality:89})
  console.log(id,spot,'rendered')
  await p.close()
 }
}finally{await b.close()}
