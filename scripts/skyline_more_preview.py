"""Preview the current viewer, injecting only references the host still lacks."""
import os,json,sys,subprocess
from skyline_more import *
from skyline_preview import TEST as BASE

VIEWS={
 'tianxiang':(TX,[197,-11654,352,55,16,114,0,False,45]),
 'tianxiang-night':(TX,[197,-11654,343,64,8,113,0,False,45]),
 'tianxiang-roof':(TX,[197,-11654,194,-123,41,173,0,False,46]),
 'tianxiang-gate':(TX,[252.106,-11623.17,270.,9.,-1.62,69.]),
 'tianxiang-west-night':(TX,[136.353,-11684.08,90.,11.,1.09,72.]),
 'jinchengyi':(JY,[1101,-15270,333,-62,45,11,0,False,47]),
 'jinchengyi-dining':(JY,[1123,-15202,101,-35,38,8,0,False,47]),
 'jinchengyi-dining-night':(JY,[1123,-15202,106,-39,17,9,0,False,48]),
 'jinchengyi-study':(JY,[1164,-15356,141,42,31,10,0,False,47]),
 'jinchengyi-west':(JY,[1025,-15234,97,-8,18,11,0,False,49]),
}
TEST=BASE.replace('checks/skyline/','checks/skyline_more/')
def run(keys):
 env={**os.environ,'SKY_REFS':json.dumps([ref(k)for k in RANGES if (ASSET/(k+'.glb')).is_file()]),
  'SKY_CAMERAS':json.dumps([[k,*VIEWS[k]]for k in keys or VIEWS])}
 if not keys:env['SKY_SAVE']='1'
 subprocess.run(['node','--input-type=module','-'],input=TEST,encoding='utf8',env=env,check=True)
 if not keys:
  states=read_extra('viewer.json')
  assert set(states)==set(VIEWS)
  for key,v in states.items():
   assert v['name']==VIEWS[key][0]
   assert v['models']==len(v['mask'])==(2 if v['name']==TX else 7)
   assert np.allclose(v['view'][:6],v['pose'],atol=.001)
if __name__=='__main__':run(sys.argv[1:])
