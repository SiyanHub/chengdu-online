"""Local integration fixture. In-memory registration only if the host has no refs yet."""
from skyline_base import *
import os,json,subprocess,sys
VIEWS={
 'oppo':(OPPO,[1417,-15795,312,-116,14,108,0,False,45]),
 'oppo-night':(OPPO,[1417,-15795,226,-131,6,137,0,False,45]),
 'oppo-entry':(OPPO,[1414.85,-15750.,165.,14.,.26,73.]),
 'oppo-tops':(OPPO,[1417,-15795,182,128,39,156,0,False,48]),
 'shimao':(SHIMAO,[2734,1455,301,-109,16,95,0,False,47]),
 'shimao-night':(SHIMAO,[2734,1455,297,-101,9,99,0,False,47]),
 'shimao-entry':(SHIMAO,[2737.25,1409.46,22.,12.,.26,71.]),
 'shawan':(SHAWAN,[-1610,3850,446,48,21,120,0,False,42]),
 'shawan-night':(SHAWAN,[-1533,3845,384,56,6,121,0,False,46]),
 'shawan-entry':(SHAWAN,[-1434.352,3776.277,304.86,56.5,1.04,66.]),
 'shawan-crown':(SHAWAN,[-1533,3845,209,54,4,181,0,False,44]),
}
TEST=r"""
import {setup,openBrowser,ready,pause} from './scripts/shots.mjs'
import fs from 'node:fs'
import {build} from 'esbuild'
const root=process.env.VIEWER||'http://127.0.0.1:18761/next/candidate.html'
const refs=JSON.parse(process.env.SKY_REFS),tests=JSON.parse(process.env.SKY_CAMERAS)
const browser=await openBrowser(),result={}
try{
 const page=await setup(browser,Number(process.env.W||1060),Number(process.env.H||624))
 const script=new URL(root.endsWith('candidate.html')?'candidate.js':'app.js',root).href
 if(!process.env.PUBLIC_BUILD){
  const res=await build({entryPoints:['viewer/next/main.js'],bundle:true,minify:true,format:'esm',write:false,target:'es2022',plugins:[{
   name:'skyline-preview',setup(builder){
    builder.onLoad({filter:/places\.js$/},async({path})=>{
     let contents=fs.readFileSync(path,'utf8')
     for(const ref of refs)if(!contents.includes("'"+ref[0]+"'")&&!contents.includes('"'+ref[0]+'"'))
      contents=contents.replace(/(const refs=[^\n]*?\[\r?\n)/,m=>m+JSON.stringify(ref)+',')
     return {contents,loader:'js'}
    })
   }
  }]})
  await page.route(script,route=>route.fulfill({contentType:'text/javascript',body:res.outputFiles[0].text}))
 }
 await page.goto(root+'?qa=1&clean&aa='+(process.env.AA||1)+'&hour=day',{waitUntil:'domcontentloaded'})
 await ready(page,190)
 let prev='day'
 for(const [key,name,view] of tests){
  const hour=process.env.HOUR||(key.includes('night')||key==='shawan-entry'?'night':'day')
  await page.evaluate(({view,key,hour,prev})=>{
   const q=window.cityQA
   if(q.foot.active)q.foot.stop(false)
   if(hour!==prev)q.atlasUI.setTime(hour)
   if(view.length===6)q.foot.start(view)
   else q.go(key,...view)
  },{view,key,hour,prev})
  await pause(prev===hour?310:740);prev=hour
  await ready(page,317)
  const state=await page.evaluate(name=>{
   const q=window.cityQA,p=q.tiles.places,g=p.groups.get(name)
   if(!g?.visible)throw Error('Missing '+name)
   const mask=g.children.flatMap(m=>m.userData.place.replaces)
   const tile=q.tiles.tiles.get(g.children[0].userData.place.key)
   const m=tile?.blocks?.children[0],geom=m?.geometry,rows=m?.userData.rows
   function folded(){
    if(!rows)return []
    const ids=[]
    for(let j=0;j<rows.length;j++)if(mask.includes(rows[j][1])){
     const a=3*(j?rows[j-1][0]:0),b=3*rows[j][0]
     if(geom.index.array.subarray(a,b).every(t=>t===geom.index.array[a]))ids.push(rows[j][1])
    }
    return ids
   }
   const before=folded()
   g.visible=false;p.synchronise()
   const restored=folded()
   g.visible=true;p.synchronise()
   const after=folded()
   return {models:g.children.length,mask,folded:before.length,restored:restored.length,again:after.length,
      pose:q.foot.active?q.foot.coords:q.view,errors:q.report.errors}
  },name)
  console.log(key,JSON.stringify(state))
  result[key]={name,hour,view,...state}
  if(state.folded!==state.mask.length||state.restored||state.again!==state.mask.length||state.errors?.length)
   throw Error('Failed fold/restore validation '+key)
  await page.screenshot({path:'checks/skyline/'+key+'.jpg',quality:89})
 }
 if(page.errors.length)throw Error(JSON.stringify(page.errors))
 if(process.env.SKY_SAVE)fs.writeFileSync('checks/skyline/viewer.json',JSON.stringify(result,null,2))
}finally{await browser.close()}
"""
def run(keys):
 env={**os.environ,'SKY_REFS':json.dumps([approach(k)for k in REFS if (ASSET/(k+'.glb')).is_file()]),
  'SKY_CAMERAS':json.dumps([[k,*VIEWS[k]]for k in keys or VIEWS])}
 if not keys:env['SKY_SAVE']='1'
 subprocess.run(['node','--input-type=module','-'],input=TEST,encoding='utf8',env=env,check=True)
if __name__=='__main__':run(sys.argv[1:])
