"""Repeatable seat test in a real viewer on desktop or emulated touch."""
from resblock_preview import *
from skyline_scan import load_glb
import math
RUN_TEA=r"""
 const mobile=process.env.RES_MOBILE==='1'
 const steps=JSON.parse(process.env.SEAT_COORDS)
 const result={}
 for(const [i,{pose,seat}]of steps.entries()){
  const hour=i===1?'night':'day'
  await page.evaluate(({pose,hour})=>{
   const q=window.cityQA
   if(q.foot.active)q.foot.stop(false)
   q.atlasUI.setTime(hour)
   q.foot.start(pose)
  },{pose,hour})
  await page.waitForFunction(()=>window.cityQA?.foot?.active&&!cityQA.foot.pending&&cityQA.tiles.places.groups.get('resblock24')?.visible,null,{timeout:95000})
  await ready(page,296)
  const before=await page.evaluate(()=>{
   const q=cityQA.play.life.probe()
   return {coords:cityQA.foot.coords,mode:q?.mode,seat:[q?.eye?.x,-q?.eye?.z],errors:cityQA.report.errors}
  })
  console.log('seat',i,before)
  if(before.mode!=='tea'||Math.hypot(seat[0]-before.seat[0],seat[1]-before.seat[1])>.04)throw Error('wrong table')
  const use=()=>mobile?page.locator('#useNearby').tap({timeout:10000}):page.keyboard.press('f')
  await use()
  await page.waitForFunction(()=>{const l=cityQA.play.life;return l.mode==='tea'&&l.elapsed>1.98&&l.cup.loan?.display?.visible===false},null,{timeout:19000})
  await page.screenshot({path:'checks/resblock/'+(mobile?'touch-':'keyboard-')+i+'-sip.jpg',quality:88})
  await page.waitForFunction(()=>{const l=cityQA.play.life;return l.drank&&l.item.serving.display.visible},null,{timeout:18000})
  await use()
  await page.waitForFunction(()=>!cityQA.play.life.active,null,{timeout:12000})
  const after=await page.evaluate(()=>({coords:cityQA.foot.coords,cupReturned:cityQA.play.life.probe()?.serving?.display?.visible,errors:cityQA.report.errors}))
  if(!after.cupReturned||JSON.stringify(before.coords)!==JSON.stringify(after.coords)||before.errors?.length||after.errors?.length)throw Error('cup or pose not restored')
  result[i]={mobile,hour,seat,pose,before,after}
 }
 if(page.errors.length)throw Error(page.errors.join(','))
 fs.writeFileSync('checks/resblock/'+(mobile?'touch':'keyboard')+'-tea.json',JSON.stringify(result,null,2))
}finally{await browser.close()}
"""
def test(mobile=False):
 script=SCRIPT[:SCRIPT.index(" let prev='day'")]+RUN_TEA
 script=script.replace('const browser=await openBrowser(),result={}','const browser=await openBrowser()')
 if mobile:script=script.replace("&clean&","&").replace('await setup(browser,','await setup({newPage:opts=>browser.newPage({...opts,hasTouch:true,isMobile:true})},')
 glb=load_glb(Path('city/v2/places')/(ONE+'.glb'))
 rows=[]
 for n in glb['nodes']:
  for seat in n['extras'].get('teaSeats',[]):
   x,y,z,a,b,h,s=seat
   length=math.hypot(a-x,b-y);assert .58<length<.75
   u=(a-x)/length;v=(b-y)/length
   rows.append(dict(seat=seat,pose=[x-u*1.457+v*.131,y-v*1.457-u*.131,math.degrees(math.atan2(u,v)),-12.,.16,74 if mobile else 66]))
 assert len(rows)==2
 env={**os.environ,'RES_MOBILE':'1'if mobile else'0','SKY_REFS':json.dumps([REF]),'SKY_CAMERAS':'[]',
      'W':'390'if mobile else '1060','H':'844'if mobile else '624','SEAT_COORDS':json.dumps(rows)}
 subprocess.run(['node','--input-type=module','-'],input=script,encoding='utf8',env=env,check=True)
if __name__=='__main__':test('--touch'in sys.argv)
