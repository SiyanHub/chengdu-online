"""Capture a compact, location-specific snapshot for offline reconstruction.

Read only the existing project caches. Preserve building IDs and dimensions.
Do not collect addresses below building level or any resident information.
"""
from pathlib import Path
import json
FOLDER=Path('checks/resblock')
ONE='resblock24'
BLOCK='w573406767'
KEY='1_0'
REF=[ONE,5095,-875,2080]
NUMBERS={1:'w578700364',2:'w578700365',3:'w578700366',4:'w578700368',
 5:'w578700369',6:'w578700367',7:'w578700370',8:'w578700371',
 9:'w578700372',10:'w578700363',11:'w573410348',12:'w578700373'}
CONTROLS={'c501581':1,'c501580':2,'c501839':7,'c501976':9}
CANDIDATES={'c501567':3,'c501582':3,'c501711':5,'c501712':6,'c501808':8,'c501944':10,'c501981':11}
OTHER=['c1647790','c1647816','c1647820']
def save(label,item):
 FOLDER.mkdir(exist_ok=True,parents=True)
 (FOLDER/label).write_text(json.dumps(item,separators=(',',':'),ensure_ascii=False,allow_nan=False),encoding='utf8')
def load_record(label):return json.loads((FOLDER/label).read_text(encoding='utf8'))

def capture_site(KEY,BLOCK,NUMBERS,controls,candidates,other,ref,title_expected,filename,elevation_tags=False):
 from base import data,xy,rect,s,np,CRS
 from zipfile import ZipFile
 from stock import stock,manual
 from street_evidence import mapping,steps
 from terrain import raster,sample
 from skyline_scan import SOLID,record
 def wkt(g):return s.to_wkt(g,rounding_precision=5)
 site=next(xy(g)for g,t,i in data('land')if i==BLOCK and t['name']==title_expected)
 snapshot=dict(crs=CRS,key=KEY,centre=ref[1:3],blocks={},roads={},map={BLOCK:dict(raw=wkt(site))},
               semantic={},steps=steps,rawCB={},trees=[])
 zone=site.buffer(22.)
 with ZipFile(SOLID)as archive:
  old={r[1]:record(KEY,r)for r in json.loads(archive.read('solid/'+KEY+'.json'))}
 active,held,_,_,excluded=stock(KEY)
 for g,oid,title,h,mn,src,lv,kind,_,_ in active:
  if not zone.intersects(g):continue
  row=old[oid]
  assert abs(row['top_m']-h)<.056 and abs(row['area_m2']-g.area)<1.1
  snapshot['blocks'][oid]=dict(row,outline=wkt(g),manual=oid in manual())
 for g,t,oid in data('bld'):
  if oid in NUMBERS.values():
   snapshot['map'][oid]=dict(raw=wkt(xy(g)),kind=t['building'],name=t['name'])
   if elevation_tags:snapshot['map'][oid].update(height=t.get('height'),levels=t.get('building:levels'))
 for oid,g,rank,width,level,*_ in data('traffic/'+KEY)[0]:
  if not zone.intersects(g):continue
  snapshot['roads'][oid]=dict(width_m=float(width),rank=int(rank),level=int(level),line=wkt(g.intersection(zone.envelope)))
 for title,e,n,en,oid in data('places'):
  if oid in snapshot['roads']:snapshot['roads'][oid]['name']=title
 evid=mapping(KEY)
 target=set(NUMBERS.values())|set(controls)|set(candidates)|set(other)
 for oid in sorted(target):
  vals,area=evid[oid]
  snapshot['semantic'][oid]=dict(samples=np.average(vals,axis=0,weights=area).round(2).tolist(),
    area=round(float(area.sum()),2),parts=len(vals))
 gg,ids,_,_=data('cb/'+KEY)
 for g,i in zip(gg,ids):
  oid='c'+str(int(i))
  if oid in target:
   snapshot['rawCB'][oid]=dict(inLibrary=oid in old,raw=wkt(g))
 x,y,r,t=site.buffer(68).bounds
 west=32*int(x//32);north=-32*int(-t//32)
 elev=sample(raster('h'),*np.meshgrid(np.arange(west,r+34,32),np.arange(north,y-34,-32)))
 snapshot['terrain']=dict(west_m=west,north_m=north,step_m=32,matrix=elev.tolist())
 with ZipFile(SOLID.with_name('wood.zip'))as archive:
  trees=np.frombuffer(archive.read('wood/'+KEY+'.bin'),'<i2').reshape(-1,6)
 west,_,_,north=rect(*map(int,KEY.split('_')))
 for j in np.flatnonzero(s.contains_xy(zone,west+.2*trees[:,0],north-.2*trees[:,1])):
  u,v,h,tr,sw,rand=trees[j].tolist()
  snapshot['trees'].append([int(j),round(west+u*.2,1),round(north-v*.2,1)])
 print('sources',len(snapshot['blocks']),len(snapshot['rawCB']),len(snapshot['trees']),list(snapshot['roads']))
 save(filename,snapshot)

def capture():
 capture_site(KEY,BLOCK,NUMBERS,CONTROLS,CANDIDATES,OTHER,REF,'华润二十四城一期','source24.json')
if __name__=='__main__':capture()
