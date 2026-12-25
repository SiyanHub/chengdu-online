"""City-specific additions. Preserve public metadata, IDs and published checksums."""
from fetch import *
def article(id,fn):
 p=P('raw')/(str(id)+'.json')
 if not p.exists():
  r=requests.get('https://api.figshare.com/v2/articles/'+str(id),timeout=45);r.raise_for_status()
  p.write_bytes(r.content)
 d=json.loads(p.read_bytes())
 f=next(i for i in d['files'] if i['name']==fn)
 get(('CMAB_' if id==27992417 else 'CHRUC_')+fn,f['download_url'],f['computed_md5'],f['size'])
def rights(doi):
 get(doi+'.rights.json','https://api.datacite.org/dois/10.6084/m9.figshare.'+doi)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as pool:
  tasks=[pool.submit(article,k,f) for k,f in [(35011330,'Chengdu.tif'),(27992417,'sichuan.zip'),(27992417,'metadata.csv'),(27992417,'README.txt')]]
  tasks += [pool.submit(rights,k) for k in ('35011330.v1','27992417')]
  for t in concurrent.futures.as_completed(tasks):t.result()
