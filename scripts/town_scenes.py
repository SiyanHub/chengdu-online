"""Orbit framing and same-camera day/night checks on the running viewer."""
from town_preview import PREVIEW,VIEWS
import os,subprocess,json
TEST=PREVIEW.split(' for(const [i,[key,view]] of test.entries()){')[0]+r"""
 const output={}
 for(const [key,pose] of test){
  const named=await page.evaluate(({key,pose})=>{
   const q=window.cityQA
   if(q.foot.active)q.foot.stop(false)
   const [x,n,yaw,pitch,off,lens]=pose
   const a=yaw*Math.PI/180,t=pitch*Math.PI/180,d=key==='entry'?13:9
   const X=x+d*Math.sin(a)*Math.cos(t),N=n+d*Math.cos(a)*Math.cos(t)
   const Y=q.ht(x,n)+(off+1.752)+d*Math.sin(t)-q.ht(X,N)
   const cam=[X,N,d,(540-yaw)%360-180,-pitch,Y].map(x=>+x.toFixed(3))
   q.go('洛带古镇',...cam,0,false,lens)
   return [...cam,lens]
  },{key,pose})
  console.log(key,JSON.stringify(named))
  output[key]={pose:named,frames:[]}
  for(const hour of ['day','gold','night','day']){
   await page.evaluate(t=>cityQA.atlasUI.setTime(t),hour)
   await pause(388)
   await ready(page,211)
   const check=await page.evaluate(()=>{
    const q=cityQA
    return {view:q.view.map(x=>+x.toFixed(4)),camera:q.camera.position.toArray().map(x=>+x.toFixed(4)),
            hour:document.body.dataset.hour,visible:q.tiles.places.groups.get('town')?.visible,
            errors:q.report.errors}
   })
   if(check.hour!==hour||check.errors.length||!check.visible)throw Error(JSON.stringify(check))
   if((['entry','guangdong','gallery','home','diner'].includes(key)&&output[key].frames.length===0)||hour==='night')await page.screenshot({path:'checks/town/'+hour+'-'+key+'.jpg',quality:91})
   output[key].frames.push(check)
   console.log(hour,JSON.stringify(check.camera))
  }
  if(new Set(output[key].frames.map(a=>a.camera.join(','))).size!==1)throw Error('unexpected camera movement')
 }
 fs.writeFileSync('checks/town/lighting.json',JSON.stringify(output,null,2))
 if(page.errors.length)process.exitCode=2
}finally{await browser.close()}
"""
if __name__=='__main__':
 env={**os.environ,'TOWN_TRACK':'{}','TOWN_CAMERAS':json.dumps([[k,VIEWS[k]]for k in ('entry','guangdong','gallery','home','diner','upper')])}
 subprocess.run(['node','--input-type=module','-'],input=TEST,encoding='utf-8',env=env,check=True)
