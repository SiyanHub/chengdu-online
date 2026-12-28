import {sceneIds,destinations} from './district-list.mjs'
import {app,target,setup,openBrowser,pause} from './shots.mjs'
import {mkdirSync,writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
const card=process.env.RENDER_CARDS==='1',photos=process.env.PHOTO==='1'
const touch=process.env.MOBILE==='1',quick=process.env.QUICK==='1'
const keys=process.argv.slice(2),rows={}
const list=keys.length?keys:sceneIds.filter(id=>id!=='jinli')
const browser=await openBrowser()
try{
 for(const key of list){
  const p=await setup(browser,Number(process.env.W||(touch?390:card?710:1276)),Number(process.env.H||(touch?844:card?397:764)),{isMobile:touch,hasTouch:touch})
  const outside=new Set()
  p.on('request',e=>{const u=new URL(e.url());if(['http:','https:'].includes(u.protocol)&&u.origin!==new URL(app).origin)outside.add(u.host)})
  const folder=card?'demo/art/album/thumb/'+key:target+'/'+(touch?'mobile-':'')+key
  mkdirSync(folder,{recursive:true})
  const save=async name=>{
   await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:70000})
   await p.evaluate(()=>document.fonts.ready);await pause(132)
   await p.screenshot({path:folder+'/'+name+'.jpg',quality:93})
  }
  const logs=rows[key]=[]
  await p.goto(app+'?district='+key+'&qa&aa='+(card?4:2)+(card?'&clean':''),{waitUntil:'domcontentloaded'})
  await p.waitForFunction(()=>window.cityQA?.ready,null,{timeout:120000})
  const stage=await p.evaluate(()=>({id:cityQA.district,spots:cityQA.spots,rect:document.getElementById('episode').getBoundingClientRect().width}))
  console.log(key,stage.id,stage.spots.length,'controls',stage.rect)
  assert.equal(stage.id,key)
  assert.equal(stage.spots.length,destinations.find(d=>d.id===key).views,key+' views')
  for(const [i,s]of stage.spots.entries()){
   await p.evaluate(i=>cityQA.visit(i),i)
   await pause(190)
   if(card||photos||i===0)await save(i)
   if(card||quick)continue
   await p.keyboard.press('KeyG')
   await p.waitForFunction(()=>cityQA.foot.active&&!cityQA.foot.pending,null,{timeout:15000})
   const pos=await p.evaluate(()=>({p:cityQA.foot.coords,stats:cityQA.foot.lastStats,action:cityQA.play.probe()?.label,scene:cityQA.report}))
   const d=Math.hypot(s[4][0]-pos.p[0],s[4][1]-pos.p[1])
   console.log(key,i,s[0],d.toFixed(2),pos.stats.kind,pos.action||'-',pos.scene.triangles)
   logs.push(pos)
   if(d>2.1){process.exitCode=1;await save(i+'-adjusted')}
   if(photos||/茶|二楼|展厅|路边/.test(s[0]))await save(i+'-ground')
   if(/茶/.test(s[0])&&!/路边/.test(s[0])){
    assert.match(pos.action||'',/喝茶/)
    await p.keyboard.press('KeyF')
    await p.waitForFunction(()=>cityQA.play.life.mode==='tea'&&cityQA.play.life.drank,null,{timeout:15500})
    console.log('tea done',key)
    await p.keyboard.press('KeyF')
    await p.waitForFunction(()=>!cityQA.play.life.active)
   }
   if(/路边/.test(s[0])){
    assert.equal(pos.action,'上车',s[0])
    await p.keyboard.press('KeyF')
    await p.waitForFunction(()=>cityQA.play.drive.active,null,{timeout:6200})
    const ride=await p.evaluate(()=>({g:cityQA.play.drive.car.ground,key:cityQA.play.drive.car.key}))
    assert.equal(ride.g,5,'car in marked lane')
    assert(ride.key.startsWith('P:'))
    await save(i+'-car')
    await p.keyboard.press('KeyF')
    await p.waitForFunction(()=>!cityQA.play.drive.active,null,{timeout:5600})
    console.log('car done',key)
   }
   await p.keyboard.press('KeyG')
   await p.waitForFunction(()=>!cityQA.foot.active)
  }
  assert.equal(p.errors.length,0,key)
  assert.equal(outside.size,0)
  await p.close()
  if(!card)writeFileSync(target+'/districts-'+(touch?'mobile':'pc')+'.json',JSON.stringify(rows))
 }
}finally{await browser.close()}
