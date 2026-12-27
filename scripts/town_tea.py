"""Reuse the common Playwright tea test and keep only a compact summary."""
from pathlib import Path
import os,subprocess,tempfile,json
HERE=Path('checks/town')
def test(mobile):
 src=Path('checks/v2/wuhou-probe.mjs').read_text(encoding='utf8')
 src=src.replace('../../scripts/shots.mjs','./scripts/shots.mjs')
 with tempfile.TemporaryDirectory(dir=HERE,prefix='teaproof-')as tmp:
  src=src.replace("'wuhou'","'town'").replace('-1568,-1315,1360','25167,-2206,1470')
  src=src.replace('checks/v2/wuhou-',Path(tmp).as_posix()+'/')
  env={**os.environ,'WH_SITE':'town','WH_CLEAN':'0','WH_MOBILE':str(int(mobile)),
      'W':'390'if mobile else'1040','H':'844'if mobile else'615','VIEWER':'http://127.0.0.1:18761/next/candidate.html'}
  args=['node','--input-type=module','-',*[f'tea{i},{i}' for i in range(4)]]
  r=subprocess.run(args,input=src,encoding='utf8',capture_output=True,env=env)
  if r.returncode:print(r.stdout,r.stderr,flush=True)
  else:print('Successful', 'touch emulation'if mobile else'desktop F',flush=True)
  r.check_returncode()
  rows=[]
  for line in r.stdout.splitlines():
   key,_,value=line.partition(' ')
   if key.startswith('tea')and value.startswith('{'):rows.append(json.loads(value))
  assert len(rows)==4 and r.stdout.count('picked up, sipped, returned and stood back at start')==4
  if mobile:(Path(tmp)/'tea0-sip.jpg').replace(HERE/'tea-mobile.jpg')
  return dict(device='touch emulation'if mobile else'desktop F',passed=len(rows),views=rows)
if __name__=='__main__':
 results=[test(mobile)for mobile in (False,True)]
 (HERE/'tea.json').write_text(json.dumps(results,indent=2),encoding='utf8')
