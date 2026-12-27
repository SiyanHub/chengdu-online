"""One-time capture of the official city records and immediate tower surroundings.

Only run when rebuilding these records from the project's pre-bake caches.
The archived snapshot is sufficient to rebuild the artwork offline.
"""
from skyline_scan import write,SOLID,record
from base import data,s,np,xy,CRS,inv
from stock import stock
from terrain import raster,sample
from zipfile import ZipFile
import json
SITES={
 'oppochengdu':('0_-4',1417,-15795,84,('w1212154634','w1212154635','w1436936198')),
 'shimaochengdu':('1_0',2739,1454,66,('w727119938','w695763872','w695763873')),
 'shawan':('0_1',-1622,3852,191,('w1360901703','w889116395'))}
def capture():
 out={}
 with ZipFile(SOLID)as z:
  for name,(key,e,n,r,context)in SITES.items():
   rows={a[1]:record(key,a)for a in json.loads(z.read(f'solid/{key}.json'))}
   area=s.Point(e,n).buffer(r)
   rec=out[name]=dict(key=key,centre=[e,n],wgs84=inv.transform(e,n),roads={},map={},blocks={})
   for g,oid,title,h,mn,src,lv,kind,pt,t in stock(key)[0]:
    if not area.intersects(g)and oid not in context:continue
    original=rows[oid]
    assert abs(original['top_m']-h)<.056 and abs(original['area_m2']-g.area)<1.1,(oid,original,h,g.area)
    rec['blocks'][oid]=dict(original,outline=s.to_wkt(g,rounding_precision=5))
   for oid,g,rank,width,level,*rest in data('traffic/'+key)[0]:
    if level or not area.intersects(g):continue
    rec['roads'][oid]=dict(rank=int(rank),width_m=round(float(width),2),line=s.to_wkt(g.intersection(area.envelope),rounding_precision=3))
   w=32*((e-r-34)//32);t=-32*((-n-r-34)//32)
   level=sample(raster('h'),*np.meshgrid(np.arange(w,e+r+67,32),np.arange(t,n-r-67,-32)))
   rec['terrain']=dict(west_m=w,north_m=t,step_m=32,matrix=level.tolist())
 for layer in ('bld','part','land','park'):
  need={oid:rec for key,rec in out.items()for oid in (*SITES[key][4],*rec['blocks'])}
  for g,t,oid in data(layer):
   site=need.get(oid)
   if site is None:continue
   site['map'][oid]=dict(tags=t,raw=s.to_wkt(xy(g),rounding_precision=5))
 for t,e,n,en,oid in data('places'):
  for place in out.values():
   if oid in place['roads']:place['roads'][oid]['name']=t
 print([(name,len(d['blocks']),len(d['map']))for name,d in out.items()])
 write('source.json',dict(crs=CRS,sites=out))
if __name__=='__main__':capture()
