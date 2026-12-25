"""Inspect only the published tower table with metric height, name, floor count and year.
Ziyang Chen, Ting Chen, Yatang Lin, Jin Wang (2024) CC BY 4.0 doi:10.17632/6572d94szh.1
Original points and dates require independent matching against present building outlines.
"""
from base import *
import zipfile,hashlib,struct,requests
path=Path('raw/skyscraper_replication.zip')
def download():
 meta=Path('raw/6572d94szh.json')
 if not meta.exists():
  r=requests.get('https://data.mendeley.com/public-api/datasets/6572d94szh/files?folder_id=root&version=1',timeout=45);r.raise_for_status()
  meta.write_bytes(r.content)
 u=read(meta)[0]['content_details']
 if not path.exists():
  r=requests.get(u['download_url'],timeout=45);r.raise_for_status()
  assert hashlib.sha256(r.content).hexdigest()==u['sha256_hash']
  path.write_bytes(r.content)
 assert hashlib.sha256(path.read_bytes()).hexdigest()==u['sha256_hash']
def points():
 download()
 with zipfile.ZipFile(path) as z:
  A=z.read('2023_Skyscraper/rawdata/data_skyscraper_raw.dta')
  nt=z.read('2023_Skyscraper/ReadMe.txt').decode('utf-8','ignore')
  p=nt.find('data_skyscraper_raw.dta')
  print(nt[p:p+380].replace('\r','').strip())
 tag=lambda nm:A.split(('<'+nm+'>').encode(),1)[1].split(('</'+nm+'>').encode(),1)[0]
 assert tag('release')==b'118' and tag('byteorder')==b'LSF'
 typ=np.frombuffer(tag('variable_types'),'<u2')
 names=[v.split(b'\0')[0].decode() for v in np.frombuffer(tag('varnames'),'S129')]
 dtypes={65530:'i1',65529:'i2',65528:'i4',65527:'f4',65526:'f8'}
 cols=np.dtype([(n,dtypes.get(c,'S'+str(c))) for n,c in zip(names,typ)])
 print(cols)
 table=np.frombuffer(tag('data'),cols)
 if False:print(table[0])
 assert len(table)==int.from_bytes(tag('N'),'little')
 return [{n:(v.split(b'\0')[0].decode() if isinstance(v,bytes) else v.item()) for n,v in zip(names,row)} for row in table if str(row['citycode']).startswith('5101')]
if __name__=='__main__':
 a=points();print(len(a),a[:1]);dump('research/tower-notes.json',a,True)