"""Check local-only HTTP including archive access, then close the test process."""
import os, sys, zipfile, http.client,subprocess,json,random
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
def main(exe):
 child=subprocess.Popen([exe,'--serve','--port','0'],cwd=ROOT,stdout=subprocess.PIPE,encoding='utf-8',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  url=urlsplit(child.stdout.readline().strip())
  assert url.hostname=='127.0.0.1'
  client=http.client.HTTPConnection(url.hostname,url.port,timeout=12)
  def req(path,method='GET',code=200,headers=None):
   client.request(method,path,headers=headers or {})
   q=client.getresponse();buf=q.read()
   assert q.status==code,(q.status,path)
   return dict(q.getheaders()),buf
  info=json.loads(req('/engine/info')[1])
  assert info['library']>0
  print('loopback',url.port,info['library'],info['tiles'])
  rng=random.Random(6488)
  n=0
  for p in (ROOT/'city/library').glob('*.zip'):
   with zipfile.ZipFile(p) as z:
    files=z.namelist()
    for key in rng.sample(files,min(7,len(files))):
     path='/city/v2/'+key
     a,b=req(path);assert b==z.read(key),key
     assert str(len(b))==a.get('content-length')
     assert req(path,'HEAD')[1]==b''
     assert req(path,code=304,headers={'If-None-Match':a['etag']})[1]==b''
     n+=1
  req('/city/library/ground.zip',code=404)
  req('/raw/sources.jsonl',code=404)
  req('/%2e%2e/index.html',code=404)
  req('/engine/info','POST',405)
  req('/engine/info',code=421,headers={'Host':'not-the-bound-host.invalid'})
  assert req('/engine/tile/0_0')[1].startswith(b'CDM2')
  print('HTTP checks passed',n)
  client.close()
 finally:
  if child.poll() is None:child.terminate()
  child.wait(timeout=10)
if __name__=='__main__':main(sys.argv[1])
