/** Coverage for street selection and live driving. No direct car reposition. */
import {sceneIds} from './district-list.mjs'
import {app,target,openBrowser,pause,setup} from './shots.mjs'
import {strict as assert} from 'node:assert'
import {writeFileSync} from 'node:fs'
const b=await openBrowser()
const report=[],ids=process.argv.slice(2)
try{
 for(const district of ids.length?ids:sceneIds){
  const p=await setup(b,1000,714)
  const wait=(f,t=25000)=>p.waitForFunction(f,null,{timeout:t})
  await p.goto(app+'?district='+district+'&play=map&qa&aa=1&walkers=0&traffic=0',{waitUntil:'domcontentloaded'})
  await wait(()=>window.cityQA?.guide.map.paper&&cityQA.ready,77000)
  const points=await p.evaluate(()=>{
   const g=cityQA.guide
   return g.host.wayfinding.edges.flatMap(({name,x,z,d,a,b})=>[.115,.29,.5,.736,.89].map(k=>({name,x:x+a*d*k,n:-z-b*d*k,k})))
  })
  for(const {name,x,n,k}of points){
   await p.evaluate(([x,n,street])=>{
    const g=cityQA.guide
    if(!g.visible)g.open()
    g.dropAt(x,n)
    if(g.choice.road.name!==street&&g.choice.other?.name===street){
     const swap=document.getElementById('stageSwap')
     if(!swap.hidden)swap.click()
    }
    g.enter(true)
   },[x,n,name])
   await wait(()=>cityQA.foot.active&&!cityQA.foot.pending&&cityQA.guide.pending===null)
   await pause(80)
   const state=await p.evaluate(()=>{
    const {guide,play,foot}=cityQA,d=play.drive,r=guide.choice.road
    const car=d.active&&d.car
    const alignment=car?Math.abs(car.u*Math.sin(r.axis)-car.v*Math.cos(r.axis)):0
    return {ok:!!car&&car.ground===5&&alignment>.97,alignment,road:r.name,y:foot.floor,deck:r.deck,adjusted:foot.lastStats?.adjusted,
     dist:car&&Math.hypot(car.x-r.x,car.z+r.n),error:d.active?'':document.getElementById('status').textContent}
   })
   report.push({district,name,x,n,k,...state})
   if(!state.ok||state.road!==name)console.log('miss',district,name,k,JSON.stringify(state))
  }
  const rows=report.filter(r=>r.district===district)
  console.log(district,rows.filter(s=>s.ok).length,'/',points.length,'max',Math.max(...rows.map(r=>r.dist)))
  assert.deepEqual(p.errors,[])
  writeFileSync(target+'/spawn.json',JSON.stringify(report))
  await p.close()
 }
 const misses=report.filter(s=>!s.ok||s.road!==s.name)
 console.log('attempts',report.length,'misses',misses.length)
 assert.equal(misses.length,0)
}finally{await b.close()}
