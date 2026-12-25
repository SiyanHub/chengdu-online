"""Public data used by Chengdu Online. Run at project root. Resumes partial files."""
import hashlib, concurrent.futures, json, time, os, sys, pathlib, requests, threading, datetime
P=pathlib.Path
P('raw').mkdir(exist_ok=True)
P('cache').mkdir(exist_ok=True)
lock=threading.Lock()
def get(name,url,md5=None,size=None):
 dest=P('raw')/name
 tmp=dest.with_suffix(dest.suffix+'.part')
 if dest.exists() and (md5 is None or hashlib.md5(dest.read_bytes()).hexdigest()==md5):return
 for attempt in range(6):
  try:
   offset=tmp.stat().st_size if tmp.exists() else 0
   with requests.get(url,headers={'Range':f'bytes={offset}-','Accept-Encoding':'identity'} if offset else {'Accept-Encoding':'identity'},stream=True,timeout=(22,75)) as r:
    r.raise_for_status()
    if r.status_code==200: offset=0
    if offset:assert r.headers.get('Content-Range','').startswith(f'bytes {offset}-')
    expected=size or (int(r.headers['Content-Length'])+offset if 'Content-Length' in r.headers else None)
    print(name,'start',offset,expected,flush=True)
    with tmp.open('ab' if offset else 'wb') as f:
     for chunk in r.iter_content(256*1024):f.write(chunk)
    if expected:assert tmp.stat().st_size==expected
    check=hashlib.file_digest(tmp.open('rb'),'md5').hexdigest()
    if md5 and check!=md5:
     tmp.unlink()
     raise ValueError('digest mismatch')
    tmp.replace(dest)
    with lock,(P('raw')/'sources.jsonl').open('a',encoding='utf8') as f:
     print(json.dumps(dict(name=name,url=url,bytes=dest.stat().st_size,md5=check,accessed=str(datetime.datetime.now().date()),etag=r.headers.get('ETag'))),file=f)
    print(name,'done',check,flush=True);return
  except Exception as e:
   print(name,'retry',str(e)[:160],flush=True);time.sleep(3*(attempt+1))
 raise RuntimeError(name)
tasks=[('Sichuan.gdb.rar','https://zenodo.org/api/records/18595960/files/Sichuan.gdb.rar/content','d64c904f8cd1aac51f4cd78cde4d0fdc',598704187)]
for lon,lat in [(104,30),(103,30),(104,31),(103,31),(102,30)]:
 k=f'Copernicus_DSM_COG_10_N{lat}_00_E{lon}_00_DEM'
 tasks.append((f'N{lat}E{lon}.tif',f'https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{k}/{k}.tif'))
tasks.append(('sichuan.osm.pbf','https://download.geofabrik.de/asia/china/sichuan/sichuan-261223.osm.pbf','e40e1b0d02ad5ce4f133a937d4f664c5',110462357))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(7) as pool:
  list(pool.map(lambda t:get(*t),[t for t in tasks if len(sys.argv)==1 or t[0] in sys.argv[1:]]))

