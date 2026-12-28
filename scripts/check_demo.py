"""Run one integration test against the portable package, including its own local server."""
from pathlib import Path
import os,sys,subprocess,json,urllib.request
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
def isolated(folder,cmd):
 root=Path(folder).resolve(strict=True)
 if root == ROOT or not (root/'viewer/next/index.html').is_file():raise ValueError(root)
 quiet=getattr(subprocess,'CREATE_NO_WINDOW',0)
 if (root/'成都 Online.exe').is_file():
  svc=[str(root/'成都 Online.exe'),'--serve','--port','0']
 else:svc=[sys.executable,'-u','start.py','--quiet']
 child=subprocess.Popen(svc,cwd=root,creationflags=quiet,stdout=subprocess.PIPE,encoding='utf8')
 try:
  url=child.stdout.readline().strip()
  link=urlsplit(url)
  assert link.hostname=='127.0.0.1' and link.port is not None,url
  print('Arcade',url,flush=True)
  def json_at(k):
   with urllib.request.urlopen(url+k,timeout=8) as r:return json.load(r)
  status=json_at('city/v2/summary.json')
  assert status['edition']=='jinli' and status['tiles']==1 and not status['georeferenced']
  if '--serve' in svc:
   info=json_at('engine/info')
   expected=len(json.loads((ROOT/'demo/destinations.json').read_bytes()))+1
   assert info['tiles']==1 and info['name']=='成都 Online' and info['library']==(expected if (root/'city/library/places.zip').is_file() else 0)
  out=ROOT/'checks/demo'
  out.mkdir(parents=True,exist_ok=True)
  runner=(ROOT/'scripts'/cmd[0]).resolve(strict=True)
  if runner.parent!=ROOT/'scripts' or runner.suffix!='.mjs':raise ValueError(runner)
  return subprocess.run(['node',str(runner),*cmd[1:]],cwd=ROOT,env={**os.environ,'VIEWER':url,'OUT':str(out)},timeout=420).returncode
 finally:
  child.terminate()
  child.wait(timeout=8)
if __name__=='__main__':
 sys.exit(isolated(os.environ.get('DEMO_DIR',ROOT/'dist/jinli'),sys.argv[1:] or ['demo-check.mjs']))
