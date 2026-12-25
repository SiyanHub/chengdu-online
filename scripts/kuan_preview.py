"""Exercise the local viewer without altering its entry point or published bundle."""
from kuan_base import en,lane,BROAD,NARROW,WELL
from kuan_interior import WALKTOUR
import subprocess,os,sys,json
def enter(x,y,heading=298.,tilt=3.5,fov=67):
 a,b=en(x,y)
 return [round(a,3),round(b,3),heading,tilt,.16,fov]
VIEWS={
 'east':enter(7.25,.024,298,4.35,69),
 'brand':enter(19.3,3.587,337.4,1.15,58),
 'kuan':enter(-11.16,.137,298,3.5,70),
 'k2':enter(-17.,-.302,27.4,11.,74),
 'water':enter(-16.9,11.9,27.4,2.,75),
 'gallery':enter(-16.9,24.967,27.4,2.,79),
 'stairs':enter(-19.573,25.13,349.4,6.,76),
 'bar':enter(-15.434,28.364,27.4,2.,70),
 'kailu':enter(-54.425,-1.79,153.,5.4,68),
 'inn':enter(-109.736,lane(BROAD,-109.736)+.543,206.75,8.,69),
 'tea':enter(-121.431,3.276,27.4,5.,69),
 'sit':enter(-121.838,4.654,27.4,-8.,68),
 'deep':enter(-216.,lane(BROAD,-216.),297.4,2.,69),
 'west':enter(-397.,1.13,117.4,3.,68),
 'zhai':enter(-13.29,lane(NARROW,-13.29),289.,3.,68),
 'hitch':enter(-208.952,-68.06,27.4,2.,68),
 'jing':enter(-53.42,lane(WELL,-53.42),287.,1.3,67),
 'well':enter(-67.21,lane(WELL,-67.21),2.4,1.85,63),
 'aerial':[-1172,703,454,31,55,4,0,False,47],
 'portal':[-1003.9,654.3,28,62,8,2.4,0,False,54],
}
# Follow a real controller route from outside through the shop and back,
# with a second hop to the oblique gate and its other exit on the same alley.
OUT=[(-16.9,-.389),(-16.9,5.),(-16.9,18.41),*WALKTOUR['gallery-stairs']]
TOUR=[*OUT,*OUT[-2::-1],(-53.982,.265),(-51.766,-6.089),(-50.233,-7.612),
      (-38.87,-18.804),(-37.512,-17.114),(-37.5,.409)]
PREVIEW=r"""
import {setup,openBrowser,ready,pause} from './scripts/shots.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
const root=process.env.VIEWER||'http://127.0.0.1:18761/next/candidate.html'
const test=JSON.parse(process.env.KUAN_CAMERAS)
const browser=await openBrowser()
try{
 const page=await setup(browser,Number(process.env.W||1040),Number(process.env.H||615))
 const script=new URL(root.endsWith('candidate.html')?'candidate.js':'app.js',root).href
 if(!process.env.PUBLIC_BUILD){
  const res=await build({entryPoints:['viewer/next/main.js'],bundle:true,minify:true,format:'esm',write:false,target:'es2022',plugins:[{
   name:'single-place-preview',setup(builder){
    builder.onLoad({filter:/places\.js$/},async({path})=>{
      const source=fs.readFileSync(path,'utf8')
      const contents=source.includes("'kuanzhai'")?source:source.replace('const refs=[',"const refs=[['kuanzhai',-1172,703,975],")
      return {contents,loader:'js'}
    })
   }
  }]})
  await page.route(script,route=>route.fulfill({contentType:'text/javascript',body:res.outputFiles[0].text}))
 }
 const first=test[0][1]
 const base=first.length===6?'&walk='+first.join(','):''
 await page.goto(root+'?qa=1&clean&aa='+(process.env.AA||1)+'&hour='+(process.env.HOUR||'day')+base,{waitUntil:'domcontentloaded'})
 await ready(page,210)
 for(const [i,[key,view]] of test.entries()){
  if(!base||i>0){
   await page.evaluate(({view,key})=>{
    const q=window.cityQA
    if(q.foot.active)q.foot.stop(false)
    if(view.length===6)q.foot.start(view)
    else q.go('宽窄巷子',...view)
   },{key,view})
   await pause(290)
   await ready(page,221)
  }
  const state=await page.evaluate(()=>{
    const q=window.cityQA,g=q.tiles.places.groups.get('kuanzhai')
    return {active:g?.visible,items:g?.children.length,pos:q.foot.active?q.foot.coords:q.view,tri:q.report.triangles,errors:q.report.errors}
  })
  console.log(key,state)
  if(!state.active)throw Error('Kuanzhai group not active')
  const label=process.env.HOUR&&process.env.HOUR!=='day'?process.env.HOUR+'-':''
  await page.screenshot({path:'checks/kuanzhai/'+label+key+'.jpg',quality:91})
  if(key==='east'&&process.env.KUAN_WALK==='1'){
   const trail=await page.evaluate(points=>{
    const p=window.cityQA.foot,items=[]
    let highest=p.floor,lowest=p.floor,rise=0,count=0
    p.keys.add('KeyW')
    try{
     for(const [x,n]of points){
      const distance=()=>Math.hypot(x-p.eye.x,n+p.eye.z)
      const total=distance(),limit=Math.floor(total*24+48)
      let i=0
      while(distance()>.066&&i++<limit){
       const h=p.floor
       p.yaw=Math.atan2(x-p.eye.x,n+p.eye.z)
       p.tick(1/30)
       highest=Math.max(highest,p.floor);lowest=Math.min(lowest,p.floor)
       rise=Math.max(rise,Math.abs(p.floor-h))
       count++
      }
      const delta=+distance().toFixed(3)
      items.push({goal:[x,n],end:p.coords.slice(0,2),z:+p.floor.toFixed(3),delta})
      if(delta>.071)break
     }
    }finally{p.keys.clear();p.face()}
    return {complete:items.length===points.length&&items.at(-1)?.delta<=.071,steps:count,metres:+p.distance.toFixed(3),
         maxChange:+rise.toFixed(4),highest:+highest.toFixed(3),lowest:+lowest.toFixed(3),targets:items}
   },JSON.parse(process.env.KUAN_TRACK))
   fs.writeFileSync('checks/kuanzhai/controller.json',JSON.stringify(trail,null,2))
   console.log('Controller',trail.complete,trail.metres,trail.steps,trail.maxChange,trail.targets.at(-1))
   if(!trail.complete||trail.maxChange>.31)process.exitCode=2
  }
 }
 if(page.errors.length)process.exitCode=2
}finally{await browser.close()}
"""
def run(keys):
 keys=keys or ['east','kuan','tea']
 env={**os.environ,'KUAN_CAMERAS':json.dumps([[key,VIEWS[key]]for key in keys]),
      'KUAN_TRACK':json.dumps([[round(v,4)for v in en(x,y)]for x,y in TOUR])}
 subprocess.run(['node','--input-type=module','-'],input=PREVIEW,encoding='utf-8',env=env,check=True)
if __name__=='__main__':run(sys.argv[1:])
