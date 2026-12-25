"""Public-facing frontage cues from the same Sichuan OSM extract.
Retain only street/community entrances, visible store uses and short public sign text.
Exclude personal contact fields, apartment numbers and private/internal doors.
"""
from base import *
import osmium
shopTags=set('restaurant cafe fast_food bank pharmacy post_office bar marketplace ice_cream cinema food_court internet_cafe bicycle_rental car_wash'.split())
ban=set('car_repair fuel car caravan construction funeral_directors wholesale vacant outpost no'.split())
def category(t):
 shop=t.get('shop')
 if shop and shop not in ban:return shop
 if (a:=t.get('amenity')) in shopTags:return a
 return ''
def ground(t):
 # OSM encodes the ground floor normally as 0. Exclude ambiguous multi-level and upper-level entries.
 return t.get('level') in (None,'0','0.0','G','ground','0;1') and t.get('location') not in ('underground','roof','rooftop') and t.get('indoor') not in ('yes','room','area') and t.get('access') not in ('private','no','customers_only','staff') and t.get('layer') not in ('-1','-2','-3')
def safe_title(t):
 # Keep the actual public name. Do not create fictitious addresses or branch names.
 n=re.sub(r'\s+',' ',label(t)).strip()
 if not n or len(n)>28 or len(re.sub(r'[A-Za-z0-9 ]{2}', 'a', n))>15:return ''
 if re.search(r'(\d[\s\-]*){6,}|[;/\\<>\[\]|]|@|网址|电话|微信|http|(?:[2-9二三四五六七八九]楼|B[123]层|负一层)',n):return ''
 return n
def build():
 begin=now()
 p=osmium.FileProcessor('raw/sichuan.osm.pbf',osmium.osm.NODE).with_filter(osmium.filter.KeyFilter('entrance','shop','amenity'))
 a=[];big=data('borders')[2110264][0];s.prepare(big)
 for n in p:
  if not n.location.valid() or not 102.86<n.location.lon<105.02 or not 30.002<n.location.lat<31.52:continue
  t=n.tags
  kind=category(t);entrance=t.get('entrance') in ('yes','main','entrance','public','shop')
  if (not kind and not entrance) or not ground(t):continue
  if t.get('railway') or t.get('aeroway') or t.get('highway') or t.get('tunnel')=='yes':continue
  a.append((n.location.lon,n.location.lat,kind or 'entry',safe_title(t) if kind else '',str(n.id),bool(entrance),t.get('level') is not None))
 ll=np.array([r[:2] for r in a])
 keep=s.contains_xy(big,*ll.T)
 left=np.array(proj.transform(*ll[keep].T)).T
 pts=[(float(x),float(y),*r[2:]) for (x,y),r in zip(left,(p for p,b in zip(a,keep) if b))]
 save('addresses_on_foot',pts)
 mapped={}
 for g,t,k in data('osm_outlines'):
  if ground(t) and category(t) and safe_title(t) and category(t) not in ['mall','department_store','shopping_centre'] and 30<g.area<1720:mapped[k]=(category(t),safe_title(t))
 save('civic_stores',mapped)
 print('nodes',len(pts),'signs',sum(bool(i[3])for i in pts),'building uses',len(mapped),Counter(i[2] for i in pts).most_common(12),'seconds',round(now()-begin,2))
if __name__=='__main__':build()
