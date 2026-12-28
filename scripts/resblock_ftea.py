"""Run the existing tea seat regression for the Pidu street arcade."""
from resblock_tea import RUN_TEA,SCRIPT,load_glb
from resblock_fsource import REF_F,TWO
from pathlib import Path
import math,os,json,sys,subprocess

def test_f(mobile=False):
 script=SCRIPT[:SCRIPT.index(" let prev='day'")]+RUN_TEA.replace('resblock24',TWO).replace("checks/resblock/'","checks/resblock/f-'")
 script=script.replace('const browser=await openBrowser(),result={}','const browser=await openBrowser()')
 if mobile:
  script=script.replace("&clean&","&").replace('await setup(browser,','await setup({newPage:opts=>browser.newPage({...opts,hasTouch:true,isMobile:true})},')
 glb=load_glb(Path('city/v2/places')/(TWO+'.glb'))
 rows=[]
 for node in glb['nodes']:
  for seat in node['extras'].get('teaSeats',[]):
   x,y,z,a,b,h,s=seat
   dst=math.hypot(a-x,b-y);assert .58<dst<.75
   dx=(a-x)/dst;dy=(b-y)/dst
   rows.append(dict(seat=seat,pose=[x-dx*1.457+dy*.131,y-dy*1.457-dx*.131,
      math.degrees(math.atan2(dx,dy)),-12.,.14,74 if mobile else 66]))
 assert len(rows)==2
 env={**os.environ,'RES_MOBILE':'1'if mobile else '0','SKY_REFS':json.dumps([REF_F]),
      'SKY_CAMERAS':'[]','W':'390'if mobile else '1060','H':'844'if mobile else '624',
      'SEAT_COORDS':json.dumps(rows)}
 subprocess.run(['node','--input-type=module','-'],input=script,encoding='utf8',env=env,check=True)
if __name__=='__main__':test_f('--touch'in sys.argv)
