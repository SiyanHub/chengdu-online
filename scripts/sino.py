"""Retrieve only relevant layers from public data archives, using HTTP Range.
No imagery or map tile services. Keeps the record metadata, checks CRC after extraction.
"""
import zipfile,io,zlib,json,requests,hashlib,struct,datetime,time,os
from pathlib import Path
import shutil
raw=Path('raw');scratch=Path('cache')
def meta(key):
 p=raw/f'Sino_{key}.json'
 if not p.exists():
  r=requests.get(f'https://zenodo.org/api/records/{key}',timeout=30)
  r.raise_for_status();p.write_bytes(r.content)
 return json.loads(p.read_text(encoding='utf8'))
def interval(url,a,b,path):
 # b exclusive, resume byte-for-byte and verify offsets.
 if path.is_file() and path.stat().st_size==b-a:return
 dest=path.with_suffix(path.suffix+'.part')
 for n in range(8):
  offset=dest.stat().st_size if dest.exists() else 0
  if offset==b-a:break
  try:
   i=a+offset
   with requests.get(url,headers={'Range':f'bytes={i}-{b-1}','Accept-Encoding':'identity'},timeout=(18,80),stream=True) as r:
    r.raise_for_status()
    if r.status_code!=206 or not r.headers.get('Content-Range','').startswith(f'bytes {i}-{b-1}/'):
     raise ValueError('No range data '+str(r.status_code)+' '+r.headers.get('Content-Range',''))
    with dest.open('ab') as out:
     last=offset//67108864
     for ch in r.iter_content(524288):
      out.write(ch)
      if out.tell()//67108864>last:
       last+=1;print(path.name,out.tell(),'of',b-a,flush=True)
   if dest.stat().st_size==b-a:break
  except Exception as e:
   print(str(e)[:210],flush=True)
   time.sleep(3*(n+1))
 if dest.stat().st_size!=b-a:raise IOError('incomplete '+str(path))
 dest.replace(path)
class Slice:
 def __init__(self,b,sz):self.i=io.BytesIO(b);self.q=sz-len(b)
 def tell(self):return self.i.tell()+self.q
 def read(self,n=-1):return self.i.read(n)
 def seek(self,n,op=0):return self.i.seek(n-self.q if op==0 else n,op)+self.q
def directory(key,fname):
 src=next(a for a in meta(key)['files'] if a['key']==fname)
 n=src['size'];url=src['links']['self']
 path=scratch/(str(key)+'_'+fname+'.dir')
 interval(url,max(0,n-131072),n,path)
 return url,zipfile.ZipFile(Slice(path.read_bytes(),n)).infolist()
def member(url,q,output):
 dest=raw/output
 if dest.exists() and dest.stat().st_size==q.file_size:return dest
 path=scratch/(output+'.compressed')
 print('extracting',q.filename,output,q.file_size,hex(q.CRC))
 interval(url,q.header_offset,q.header_offset+q.compress_size+min(2048,30+len(q.filename.encode('utf8'))+len(q.extra)),path)
 tmp=dest.with_suffix(dest.suffix+'.part')
 with path.open('rb') as f,tmp.open('wb') as out:
  h=f.read(30)
  assert h[:4]==b'PK\3\4' and not q.flag_bits&1
  m,n=struct.unpack_from('<HH',h,26)
  f.seek(m+n,1)
  z=zlib.decompressobj(-15) if q.compress_type==zipfile.ZIP_DEFLATED else None
  assert z or q.compress_type==zipfile.ZIP_STORED
  crc=0;left=q.compress_size;md5=hashlib.md5()
  while left>0:
   block=f.read(min(left,524288))
   if not block:raise IOError('partial ZIP member')
   left-=len(block)
   b=z.decompress(block) if z else block
   out.write(b);md5.update(b);crc=zlib.crc32(b,crc)
  if z:assert z.eof
  assert out.tell()==q.file_size and q.CRC==crc
 tmp.replace(dest);path.unlink()
 with (raw/'sources.jsonl').open('a',encoding='utf8') as f:
  print(json.dumps(dict(name=output,url=url,member=q.filename,offsetBytes=q.header_offset,compressedBytes=q.compress_size,bytes=q.file_size,md5=md5.hexdigest(),crc32=hex(crc),accessed=str(datetime.datetime.now().date()))),file=f)
 print('CRC OK',output,md5.hexdigest())
 return dest
if __name__=='__main__':
 u,entries=directory(7707462,'Southwest_Sichuan.zip')
 e=next(q for q in entries if q.filename=='Southwest_Sichuan_Chengdu.tif')
 member(u,e,'SinoLC1_Chengdu.tif')
