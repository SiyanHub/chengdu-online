"""A local-only viewer for the built assets. No packages needed; never serves raw sources."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,unquote
from http.client import HTTPConnection
import sys,webbrowser,os,zipfile
ROOT=Path(__file__).resolve().parent
def open_libraries():
 # One seekable ZipFile per layer. ZipFile.open creates a streaming reader for
 # each request and verifies CRC on EOF. No expanded copy is written to disk.
 libraries={}
 for p in sorted((ROOT/'city'/'library').glob('*.zip')):
  if p.resolve()!=p:raise ValueError(p)
  if not hasattr(zipfile,'ZIP_ZSTANDARD'):
   raise SystemExit('请使用成都 Online.exe 或 Python 3.14 以上版本打开压缩版。')
  z=zipfile.ZipFile(p)
  for item in z.infolist():
   key=item.filename
   if not key.startswith(p.stem+'/') or any(not a or a.startswith('.') or '\\' in a or ':' in a for a in key.split('/')):raise ValueError(key)
   if item.file_size>192*1024**2:raise ValueError(key)
   libraries['city/v2/'+key]=z,item
 return libraries
LIBRARIES=open_libraries()
class Local(SimpleHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.glb':'model/gltf-binary','.js':'text/javascript; charset=UTF-8','.mjs':'text/javascript; charset=UTF-8','.md':'text/plain; charset=UTF-8','.json':'application/json; charset=UTF-8'}
 def send_head(self):
  key=unquote(urlparse(self.path).path).lstrip('/')
  if key not in LIBRARIES:return super().send_head()
  z,item=LIBRARIES[key]
  tag='W/"%x.%08x"'%(item.file_size,item.CRC)
  fresh=self.headers.get('If-None-Match')==tag
  self.send_response(304 if fresh else 200)
  self.send_header('Content-Type',self.guess_type(key))
  self.send_header('Content-Length',str(item.file_size))
  self.send_header('ETag',tag)
  self.end_headers()
  return None if fresh else z.open(item)
 def translate_path(self,path):
  url=unquote(urlparse(path).path).strip('/')
  if not url or url=='index.html':url='next/index.html'
  if url=='next':url='next/index.html'
  if url.startswith('city/library/'):return str(ROOT/'__missing__')
  if '/' not in url and url!='SOURCES.md':url='next/'+url
  if url.startswith('research/') and url.endswith('.md'):
   page=(ROOT/url).resolve()
   if page.parent==ROOT/'research' and page.suffix=='.md' and page.is_file():return str(page)
  p=(ROOT/('' if url.startswith('city/') or url=='SOURCES.md' else 'viewer')/url).resolve()
  if (p.is_relative_to(ROOT/'city') or p.is_relative_to(ROOT/'viewer') or p==ROOT/'SOURCES.md') and p.is_file():return str(p)
  return str(ROOT/'__missing__')
 def end_headers(self):
  self.send_header('Cache-Control','no-cache')
  self.send_header('X-Chengdu-Engine','wasm')
  self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; connect-src 'self' blob:; frame-ancestors 'none'")
  super().end_headers()
 def log_message(self,fmt,*args):
  if len(args)>1 and str(args[1]) not in ('200','304'):print(fmt%args,flush=True)
class Threads(ThreadingHTTPServer):
 request_queue_size=60
 allow_reuse_address=os.name!='nt'
 def handle_error(self,request,client_address):
  if not isinstance(sys.exc_info()[1],ConnectionError):super().handle_error(request,client_address)
def active(port):
 conn=HTTPConnection('127.0.0.1',port,timeout=1.2)
 try:
  conn.request('GET','/')
  res=conn.getresponse()
  return res.status==200 and '成都 Online · 三维城市模型'.encode() in res.read(1400)
 except Exception:return False
 finally:conn.close()
if __name__=='__main__':
 for port in range(18761,18781):
  home=f'http://127.0.0.1:{port}/'
  if active(port):
   print(home,flush=True)
   if '--quiet' not in sys.argv:webbrowser.open(home)
   sys.exit(0)
  try:app=Threads(('127.0.0.1',port),Local);break
  except OSError:continue
 else:raise RuntimeError('No free port near 18761')
 print(home,flush=True)
 if '--quiet' not in sys.argv:webbrowser.open(home)
 try:app.serve_forever()
 except KeyboardInterrupt:pass

