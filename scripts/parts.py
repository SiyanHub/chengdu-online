from fetch import *
from concurrent.futures import ThreadPoolExecutor
import shutil
def chunk(task):
 name,url,offset,end,total=task
 p=P('cache')/f'{name}.{offset}'
 if p.is_file() and p.stat().st_size==end-offset+1:return p
 t=time.time()
 for attempt in range(10):
  start=offset+(p.stat().st_size if p.exists() else 0)
  if start>end:return p
  try:
   with requests.get(url,stream=True,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'},timeout=(20,32)) as r:
    if r.status_code==429:
     time.sleep(max(int(r.headers.get('Retry-After','60')),45));continue
    r.raise_for_status()
    assert r.status_code==206 and r.headers.get('Content-Range')==f'bytes {start}-{end}/{total}',repr(r.headers.get('Content-Range'))
    with p.open('ab') as f:
     for buf in r.iter_content(131072): f.write(buf)
    assert p.stat().st_size==end-offset+1
    print(name,offset,'ok',round(time.time()-t,2),flush=True)
    return p
  except Exception as e:print(name,offset,'retry',str(e)[:90],flush=True);time.sleep(3+attempt*3)
 raise RuntimeError(name)
def segmented(t,n=5,step=12582912):
 name,url,md5,size=(*t,None,None)[:4]
 dest=P('raw')/name
 if dest.exists():return
 tmp=P('raw')/(name+'.part')
 offset=tmp.stat().st_size if tmp.exists() else 0
 if not size:
  r=requests.head(url,timeout=35)
  r.raise_for_status()
  size=int(r.headers['Content-Length'])
 jobs=[(name,url,a,min(a+step,size)-1,size) for a in range(offset,size,step)]
 with ThreadPoolExecutor(n) as pool: chunks=list(pool.map(chunk,jobs))
 new=P('cache')/(name+'.full')
 with new.open('wb') as w:
  for p in [tmp,*chunks]:
   if p.exists():
    with p.open('rb') as f:shutil.copyfileobj(f,w)
 with new.open('rb') as f:check=hashlib.file_digest(f,'md5').hexdigest()
 if md5:assert check==md5,check
 assert new.stat().st_size==size
 new.replace(dest)
 with lock,(P('raw')/'sources.jsonl').open('a',encoding='utf8') as f:
  print(json.dumps(dict(name=name,url=url,bytes=size,md5=check,accessed=str(datetime.datetime.now().date()))),file=f)
 for p in [tmp,*chunks]:p.unlink(missing_ok=True)
 print(name,'COMPLETE',check,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(5) as pool:
  fs=[pool.submit(segmented,t,5 if 'rar' in t[0] else 2,12582912 if 'rar' in t[0] else 8388608) for t in tasks if len(sys.argv)==1 or t[0] in sys.argv[1:]]
  for f in fs:f.result()

