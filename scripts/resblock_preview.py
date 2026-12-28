"""Local QA using the current viewer and camera coordinate system."""
import json,os,subprocess,sys
from resblock_source import *
from skyline_preview import TEST as BASE

POSES={
 'courtyards':(ONE,[5095,-875,456,30,43,38,0,False,47]),
 'tower-eight':(ONE,[5145,-892,111,166,24,55,0,False,56]),
 'street':(ONE,[4941,-904,115,-119,12,33,0,False,51]),
 'gate':(ONE,[4956.32,-949.47,10.27,8.,.18,71.]),
 'tea':(ONE,[4925.35,-911.42,105.77,-4.5,.18,70.]),
 'west':(ONE,[5042.,-864.,26.,8.,.15,70.]),
 'middle':(ONE,[5158.,-855.,16.,9.,.15,70.]),
 'door8':(ONE,[5166.,-868.8,181.,8.,.14,70.]),
 'porch-night':(ONE,[5166.,-871.62,179.,8.,.14,71.]),
 'balcony':(ONE,[5163,-880,29,180,-4,29,0,False,51]),
 'east':(ONE,[5140.,-950.,167.,12.,.18,70.]),
 'shops-night':(ONE,[4923.58,-913.223,105.77,4.,.18,70.]),
 'buildings-night':(ONE,[5095,-875,382,-35,29,40,0,False,49]),
}
SCRIPT=BASE.replace('checks/skyline/','checks/resblock/').replace('viewer.json','viewer24.json')
def preview(args):
 before='--baseline'in args
 script=SCRIPT
 if before:
  args=[s for s in args if s!='--baseline']
  script=script[:script.index('  const state=')]+script[script.index('  await page.screenshot'):]
  script=script.replace('for(const ref of refs)',r"""for(const ref of refs)contents=contents.replace(/^\s*\[\s*['"]resblock24['"].*$/gm,'')
     for(const ref of [])""")
  script=script.replace("path:'checks/resblock/'","path:'checks/resblock/old-'")
 env={**os.environ,'SKY_REFS':json.dumps([REF]),'SKY_CAMERAS':json.dumps([[s,*POSES[s]]for s in args or POSES])}
 if not args and not before:env['SKY_SAVE']='1'
 subprocess.run(['node','--input-type=module','-'],input=script,encoding='utf8',env=env,check=True)
if __name__=='__main__':preview(sys.argv[1:])
