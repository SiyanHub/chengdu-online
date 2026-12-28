import {strict as assert} from 'node:assert'
import {mkdirSync,writeFileSync} from 'node:fs'
import {setup,openBrowser,pause,target} from './shots.mjs'
import {destinations} from './district-list.mjs'
const home=process.env.COVER,focus=process.env.FOCUS||'nature'
const selected=destinations.findIndex(d=>d.id===focus)
assert.ok(selected>=0)
assert.ok(home&&home.endsWith('/'))
const folder=target,log=[],host=new URL(home).origin
const b=await openBrowser(),short=process.env.SHORT==='1'
const [w,h]=[+process.env.W,+process.env.H]
try{
 mkdirSync(folder,{recursive:true})
 for(const [width,height,touch]of w&&h?[[w,h,process.env.MOBILE==='1']]:[[1440,864,false],[390,844,true],[1280,720,false],[360,700,true],[844,390,true]]){
  const p=await setup(b,width,height,{hasTouch:touch,isMobile:touch})
  const requests=[],problems=[],arr=[]
  p.on('response',r=>{
   const url=r.url()
   if(!url.startsWith('http'))return
   if(!url.startsWith(home)||r.status()>=400)problems.push([url,r.status()])
   requests.push(url)
  })
  const touchEl=async s=>touch?p.locator(s).first().tap({timeout:14000}):p.locator(s).first().click({timeout:14000})
  const shot=async suffix=>{
   await pause(460)
   await p.screenshot({path:folder+'/cover-'+width+'-'+suffix+'.jpg',quality:94})
  }
  await p.goto(home,{waitUntil:'domcontentloaded',timeout:85000})
  await p.waitForFunction(n=>document.querySelectorAll('.tile').length===n,destinations.length)
  await p.evaluate(()=>document.fonts.ready)
  await shot('first')
  assert.equal(await p.evaluate(()=>document.body.scrollWidth>innerWidth),false)
  const select=async i=>{
   const name=destinations[i].id
   if(touch)await touchEl('#cards button:nth-child('+(i+1)+')')
   else for(let j=0;j<i;j++)await p.keyboard.press('ArrowRight')
   await p.waitForFunction(n=>document.getElementById('name').textContent===n,destinations[i].title)
   await p.waitForFunction(n=>document.querySelector('.backdrop img:last-child')?.src.endsWith('/'+n+'.jpg'),name)
   await shot(name)
  }
  await select(selected)
  assert.equal(requests.some(u=>u.includes('/scenes/')||u.endsWith('.wasm')),false)
  if(!short&&log.length<2){
   await touchEl(touch?'#enter':'#map')
   await p.waitForFunction(()=>document.getElementById('startup')?.hidden,null,{timeout:115000})
   if(touch&&focus==='caotang'){
    await p.waitForFunction(()=>document.querySelector('#poemPin'),null,{timeout:38000})
    const box=await p.locator('#stick').boundingBox()
    const a={x:box.x+box.width/2,y:box.y+box.height/2},cdp=await p.context().newCDPSession(p)
    const move=(type,touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
    await move('touchStart',[a])
    try{
     await move('touchMove',[{...a,y:a.y-box.width*.36}])
     await p.waitForFunction(()=>document.querySelector('#useNearby:not([hidden])')?.innerText.includes('接下一句'),null,{timeout:32000})
    }finally{await move('touchEnd',[]);await cdp.detach()}
    await touchEl('#useNearby')
    await p.waitForFunction(()=>document.querySelector('#poemBook[open] .poemOptions'))
   }else if(touch){
    await p.waitForFunction(()=>document.querySelector('#useNearby:not([hidden])'),null,{timeout:28000})
    await touchEl('#useNearby')
    await p.waitForFunction(()=>document.querySelector('#wingScope[open]'))
   }else await p.waitForFunction(()=>document.querySelector('#districtGuide[open]'),null,{timeout:35000})
   await shot('game')
   assert.equal(new URL(p.url()).origin,host)
   const current=await p.evaluate(()=>[document.body.dataset.district,document.documentElement.dataset.engine])
   assert.equal(current[0],focus)
   if(process.env.COMPAT!=='1')assert.equal(current[1],'rust-201')
   const models=requests.filter(u=>u.includes('/scenes/'))
   assert.equal(models.length,1)
   assert.ok(models[0].includes(focus+'-'))
   arr.push(current)
  }
  console.log(width,height,requests.length,arr,problems)
  assert.deepEqual(problems,[])
  assert.deepEqual(p.errors,[])
  log.push({width,height,touch,tests:arr,requests:requests.length})
  await p.close()
 }
 writeFileSync(folder+'/portal.json',JSON.stringify(log))
}finally{await b.close()}
