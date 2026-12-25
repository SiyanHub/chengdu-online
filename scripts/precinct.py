"""Identify building surroundings by footprint overlay. A residential boundary does
not certify the use of each individual building, nor is it a cadastral parcel.
Every association is reversible and tied to an OSM way or relation.
"""
from base import *
from stock import stock
from concurrent.futures import ProcessPoolExecutor
import sys,zlib,struct
from functools import lru_cache
dest=BAKE/'precinct'
accepted={'residential','school','university','college','education','kindergarten','industrial','hospital','railway','commercial','retail','marketplace','bus_station','place_of_worship','research_institute','sports_centre'}
groups={'school','university','kindergarten','college','education','hospital','research_institute'}
def store():
 area,towns=bounds()
 tab=[];regs=[];seen=set()
 for layer in ('land','site'):
  G,A,K=projected(layer)
  for g,t,k in zip(G,A,K):
   family=t.get('amenity') or t.get('landuse') or t.get('leisure') or ''
   if k in seen or family not in accepted or g.area<32 or not area.intersects(g):continue
   if not g.is_valid:g=s.make_valid(g)
   if g.is_empty:continue
   seen.add(k)
   x0,y0,x1,y1=g.bounds
   w=x1-x0;d=y1-y0
   nm=label(t)
   if len(nm)>46:nm=''
   if re.search(r'\d{6,}|微信|电话|https?:|@',nm):nm=''
   a=round(g.area,2)
   cx=(x0+x1)/2;cy=(y0+y1)/2
   p=s.Point(cx,cy) if g.contains(s.Point(cx,cy)) else g.representative_point()
   district=next((name for name,d0 in towns.items() if d0.intersects(p)),'')
   tab.append([k,family,nm,round(cx,2),round(cy,2),round(max(w,d),2),a,district])
   regs.append(g)
 print('available',len(regs),Counter(t[1]for t in tab))
 assert len(tab)<65534
 save('precinct',(regs,tab))
 return tab
def prepare():
 global region,I,table,size
 G,table=data('precinct')
 region=np.asarray(G);I=s.STRtree(region)
 size=s.area(region)
 s.prepare(region)
def choose(geom):
 # Most specific (smallest) region covering >=62% wins. Suppress ambiguous
 # partial intersections that cross the center of a second district.
 F=np.zeros(len(geom),np.uint16)
 left,right=I.query(geom,predicate='intersects')
 if not len(left):return F
 gg=region[right];base=geom[left]
 mask=s.covers(gg,base)
 candidates=np.nonzero(~mask)[0]
 if len(candidates):
  E,H=gg[candidates],base[candidates]
  areas=s.area(H)
  try:shared=s.area(s.intersection(E,H))
  except Exception:
   shared=s.area(s.intersection(s.make_valid(E),s.make_valid(H),grid_size=.004))
  mask[candidates]=(shared>areas*.616)&(areas>0)
 left,right=left[mask],right[mask]
 order=np.lexsort((right,size[right],left))
 if len(order):
  left,right=left[order],right[order]
  ix=np.r_[True,np.diff(left)>0]
  F[left[ix]]=right[ix]+1
 return F
def identify_name(title,tag,btype):
 if btype not in ('apartments','residential','dormitory','house','yes','terrace','commercial','office','school','retail','university','hospital','college'):return ''
 # Only repeat mapped, publicly visible block numbers. Never generate
 # door, apartment, or unit numbers or identify private residents.
 pair=re.search(r'(?<!\d)(\d{1,2})[ 、](\d{1,2})幢$',title)
 if pair:return pair.group(1)+'、'+pair.group(2)+'幢'
 q=re.search(r'(?<![0-9零一二三四五六七八九十])([ABCD东西南北新老]?(?:[0-9]{1,3}|[一二三四五六七八九十]{1,3}|[A-Z])[栋幢座](?:楼)?|[A-Z]?\d{1,3}号楼)$',title)
 if q:return q.group(1)
 if btype in ('apartments','residential','school','commercial','office','hospital','university','college'):
  number=tag.get('addr:housenumber') or ''
  if tag.get('addr:street') and re.fullmatch('[0-9]{1,4}号?',number):return number.rstrip('号')+'号'
 return ''
def job(k):
 rows=stock(k)[0];p=np.array([r[0] for r in rows])
 zone=choose(p)
 zone.tofile(dest/(k+'.bin'))
 summary=defaultdict(list);byuse=Counter();groups0=defaultdict(dict);named={}
 for i,(g,oid,title,h,z,src,level,btype,pt,attr) in enumerate(rows):
  pos=int(zone[i])
  if pos:
   region=table[pos-1]
   groups0[pos][oid]=[i,oid,round(h,1),level,btype,round(g.area,1),title]
   if not attr.get('_parent'):
    summary[pos].append((oid,pt,h,btype))
    byuse[region[1],btype]+=1
  if not title and 'addr:housenumber' not in attr:continue
  sign=identify_name(title,attr,btype)
  if sign:named[oid]=sign
 save('precinct/'+k,groups0)
 deck={l:[len(v),round(sum(t[2]for t in v)/len(v),1),round(max(t[2]for t in v),1)] for l,v in summary.items()}
 return [deck,byuse,len(zone),int(np.count_nonzero(zone)),named]
def assemble(out,book):
 count=Counter();eligible=Counter();named={};tables=defaultdict(list);m=0
 for k,(deck,byuse,size,match,number) in out.items():
  count['scoped']+=match;count['total']+=size
  eligible.update(byuse)
  named.update(number)
  for l,(n,mean,high) in deck.items():tables[l].append([k,n,mean,high])
 marks=[None]
 for l,line in enumerate(book,1):
  rows=tables[l];n=sum(a[1] for a in rows)
  high=max((a[3]for a in rows),default=0)
  mean=round(sum(a[1]*a[2]for a in rows)/n,1) if n else 0
  keys=[a[0] for a in rows]
  if line[1]=='residential':
   count['compounds']+=1
   if n:
    count['withFootprints']+=1;count['inCompounds']+=n
    if line[2]:
     count['namedWithFootprints']+=1;count['inNamed']+=n
  marks.append(line+[n,mean,high,keys])
 count['numberTags']=len(named)
 allgroups=Counter()
 for (a,b),c in eligible.items():allgroups[a]+=c
 report=dict(count=count,types=allgroups,association={a:{k:v for (i,k),v in eligible.items() if i==a} for a in allgroups})
 print('totals',count)
 print('regions',allgroups)
 dump('checks/v2/precinct.json',report,True)
 dump(dest/'guide.json',marks)
 dump(dest/'numbers.json',named)
 save('precinct/stats',out)
def main():
 t=now()
 (Path('cache')/'precinct').mkdir(parents=True,exist_ok=True);dest.mkdir(parents=True,exist_ok=True)
 book=store()
 keys=sorted(read('city/v2/geometry.json'),key=lambda k:sum(int(i)**2 for i in k.split('_')))
 old={}
 if 'keys' in sys.argv:
  old=data('precinct/stats');keys=sys.argv[sys.argv.index('keys')+1:]
 with ProcessPoolExecutor(5,initializer=prepare) as pool:
  for i,result in enumerate(pool.map(job,keys,chunksize=3)):
   old[keys[i]]=result
   if i%80==0:print('tile',i,'time',round(now()-t,2),flush=True)
  print('elapsed',round(now()-t,1))
 assemble(old,book)
if __name__=='__main__':main()