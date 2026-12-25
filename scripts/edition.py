"""Facade palette and contextual overrides. Does not write into the source usage,
building name, heights, survey, housing classification or address records."""
from base import *
from functools import lru_cache
import zlib
education={'school','kindergarten','college','university','education','research_institute'}
station={'bus_station','train_station','transportation','terminal'}
industrial={'industrial','warehouse','hangar','railway','factory','garage'}
services={'hospital','courthouse','police','townhall','library','fire_station','bank','community_centre','museum','clinic','post_office','school','kindergarten','university','college','theatre'}
campus=re.compile(r'行政楼|行政大楼|实验楼|教学楼|实训楼|综合楼|教学区|科研楼|研究所|实验室|图书馆|学生食堂|报告厅|博物馆|学校|校区|学院|中学|小学|幼儿园|服务大厅|门诊|医院|卫生院|疗养所|美术馆|艺术馆|街道办|人民政府|体育馆|篮球馆|游泳馆|文化馆|派出所|消防站|运动中心')
commerce=re.compile(r'购物中心|百货|商城|商场|商厦|超市|连锁|购物广场|商业中心|红旗连锁|便利店|门店|小吃|餐厅|面馆|饭馆|早茶|茶馆|汽修|酒楼|专卖店|生活馆|自助餐|娱乐会所|商务酒店|大酒店|电影院')
work=re.compile(r'银行|大厦|写字楼|办公楼|商务楼|公司|研发中心|金融中心|设计院|集团|研究院')
apt=re.compile(r'宿舍|小区|公寓|住宅|\d+栋|\d+幢|号楼|学生宿舍|斋$|学生寝室|家属区|家属院|家园|花苑|住宅区')
terminal=re.compile(r'机场航站|航站楼|汽车站|火车站|高铁站|客运站|游客中心|票务中心|候车厅|公交场站')
word=re.compile(r'\d{4}')
@lru_cache(maxsize=1)
def atlas():return read(BAKE/'precinct/guide.json') if (BAKE/'precinct/guide.json').exists() else [None]
def contents(key,rows):
 a=atlas();p=BAKE/'precinct'/(key+'.bin')
 if not p.is_file():return [None]*len(rows)
 ids=np.fromfile(p,'<u2')
 if len(ids)==len(rows):return [a[k] for k in ids]
 # Changes to retained/added records invalidate direct row addressing.
 if Path('cache/precinct/'+key+'.pkl').exists():
  byID={oid:a[q] for q,group in data('precinct/'+key).items() for oid in group}
  return [byID.get(r[1]) for r in rows]
 return [None]*len(rows)
def revise(mode,oid,title,t,kind,h,base,area,level,estate,usage,heritage,era):
 if mode==0 or mode>=9:return mode
 ctx=estate[1] if estate else ''
 amen=t.get('amenity','')
 named=t.get('shop','')
 # Roof-only parts, tiny extensions and below-ground components don't need a second facade.
 if t.get('building:part')=='roof' and h-base<11:return 0
 if t.get('building:part') in ('canopy','spire','column','chimney','awning','antenna','balcony','parapet','arch','stairs','wall','dome','tower') and (base>1 or h<6.77 or area<42):return 0
 if t.get('location')=='underground' or t.get('tunnel')=='yes' or title in ('厕所','公共厕所','公厕','岗亭','门卫室','门卫') or amen in ('toilets','shelter'):return 0
 if t.get('aeroway')=='terminal' or kind in station or amen in station or terminal.search(title):return 7
 if mode==6:return 6
 if kind in ('apartments','dormitory','residential','terrace','bungalow','detached','semidetached_house'):return mode
 if kind in ('industrial','greenhouse','warehouse','carport','hangar'):return mode
 if kind in ('yes','house','commercial','retail','civic','office','hospital','hospital_ward','kindergarten','public','university','university_building','hotel'):
  if named in ('mall','department_store','supermarket','shopping_centre') or amen=='marketplace' or t.get('leisure') in ('shopping_centre','marketplace'):return 8
  if kind=='house' and not campus.search(title):return mode
  if apt.search(title) and not (named or t.get('office') or kind in ('office','commercial','hotel') or ctx in ('retail','commercial') or '酒店' in title or work.search(title)):return 3 if h>25 else 2 if h>10 else 1
  if amen in services or campus.search(title) or kind in education or kind in ('hospital','fire_station') or t.get('tourism')=='museum':return 7
  if t.get('tourism') in ('hotel','hostel','guest_house') or kind=='hotel' or t.get('office') or work.search(title):return 4 if h>24 else 7
  if named or commerce.search(title) or amen in ('restaurant','cafe','pharmacy','bar','fast_food','cinema','food_court','bank','pub','post_office'):return 8 if h<32 else 4
 if t.get('_parent') and '广场' in title and base>10:return 4
 if kind=='yes' and ctx=='place_of_worship' and h<24:return 6
 if h>23 and (kind=='commercial' or ctx in ('retail','commercial')) and apt.search(title) and not re.search('住宅|公寓|宿舍|小区',title):return 4
 if kind=='yes' and ctx=='residential' and h>5.6 and area>54 and usage not in ('Office','Business','Public service'):return 3 if h>25 else 2 if h>11.91 else 1
 if kind in ('cbResidential','yes'):
  # Only use broad area labels to change large unidentified structures,
  # keeping tiny outbuildings and possible residential uses separate.
  if ctx in ('industrial','railway') and (area>245 or kind=='yes' and area>112) and h<29 and usage!='Residence':return 5
  if ctx in education|{'hospital','sports_centre','bus_station'} and (area>245 or kind=='yes') and usage!='Residence':return 7
  if ctx in ('marketplace','commercial','retail') and ((area>318 and h<29) or kind=='yes' or usage in ('Business','Office')) and usage!='Residence':return 8 if h<31 else 4
  if kind=='yes' and usage=='Public service':return 7
  if kind=='yes' and usage in ('Business','Office'):return 8 if h<23 else 4
 return mode
def grouping(estate,n,x,mode,h,ch):
 if not estate:return None
 oid,family,name,_,_,w,a=estate[:7]
 # On a named urban residential plot, use a common bay and roof palette
 # across the housing ensemble. Large settlements keep their street groups.
 if family=='residential':
  if mode not in (1,2,3) or w>930 or a>485000 or not name and a>127500:return
 elif family in education:
  if mode not in (2,3,7) or w>1850:return
 elif family in ('commercial','hospital','industrial','retail','marketplace'):
  if mode not in (4,5,7,8) or w>980:return
 else:return
 return zlib.crc32(f'{oid}-{mode}'.encode())
def category(h,m,kind,t,name,estate,a):
 # Detail subfamilies do not assert that the modeled decoration is present.
 if m==7:
  if kind in station or t.get('amenity') in station or terminal.search(name):return 4
  if t.get('amenity') in ('hospital','clinic') or kind in ('hospital','cbMedical'):return 3
  if kind in education or kind=='cbEducation' or t.get('amenity') in education or estate and estate[1] in education:return 1
  if t.get('office') or work.search(name) or campus.search(name):return 2
  return 2 if h>32 else 0
 if m==8:
  if t.get('shop') in ('mall','department_store','shopping_centre') or re.search('购物中心|商业广场|商场|百货',name):return 6
  if a>780 and h<28:return 5
  return 0
 if m==1:
  if kind in ('terrace','semidetached_house'):return 7
  if kind=='detached':return 8
 return 0


# Subfamilies affect only derived appearance, never the use, source, year
# or recorded number of households. 7/8 individual homes, 12-14 low fabric,
# 15 compact low block, 17 older walk-ups. Broad clusters stay coherent.
claywork=((164,105,79),(172,117,89),(156,92,66),(166,112,86),(173,128,103))
chalkwork=((223,220,207),(228,224,211),(213,212,207),(212,208,193),(218,211,201),(226,223,214))
slatework=((75,82,85),(74,79,78),(86,90,89),(92,96,96),(102,104,100),(104,113,116),(109,125,131))
framed=((220,206,179),(203,183,152),(214,197,167),(198,185,165))
def lowrise(m,form,t,kind,title,estate,h,a,x,y,block,seed,era,epoch,density,groups):
 if m not in (1,2) or form or '_form' in t or t.get('_parent'):return form
 group=groups.get(estate[0]) if estate else None
 if estate and estate[0]=='w1537908435' and m==1 and 13<a<588 and h>3.48:
  from zq_layout import village
  if village(x,y):return 18
 if density is None:return form
 near,broad,tower=map(int,density)
 ring=x*x+(y+1800)**2
 if m==2:
  if (epoch==1 or group and group[0] and not era) and h<25:return 17
  if not era and h<22 and group and group[4]<19.5 and group[5]==0 and (ring<16000000 or any(k in estate[2]for k in ('家属','宿舍','大院','单位','号院'))):return 17
  if not epoch and ring<62000000 and h<18.3 and (block>>4)%3<2:return 17
  return form
 if kind=='house' and h>7 and group and group[2]>=3 and a>88:return 7
 if kind=='house' and h>7 and group and group[1]>=3 and t.get('building:levels') and group[4]<14.5 and a>76:return 8
 if a<21 or h<3.35 or t.get('shop') or t.get('amenity') or t.get('tourism'):return form
 if estate and estate[1] not in ('residential',):return form
 if kind not in ('cbResidential','bungalow','residential','house','yes','farm'):return form
 rural=ring>125000000 and (not estate or not estate[2] or re.search('村|乡|镇|院落|新居|农庄|田园',estate[2]))
 if rural and broad<123 and near<232 and tower<26 and a<720:
  if t.get('building:material')=='brick' or (not era or era<1999) and (block>>5)%7==2 and (h<7.8 or seed%4==1):return 14
  if (block>>7)%5 in (1,3) or kind in ('house','bungalow') and seed%3:return 12
  return 13
 if h>6.8 and a>78 and kind!='yes':return 15
 return form
def palette(style,block,seed,wall,roof,pitch):
 t=(block>>6)+int((seed&7)==4)
 if style>=12 and style<=14:
  wall=claywork[t%5] if style==14 else chalkwork[t%6]
  if pitch:roof=slatework[(t+(seed%6==4))%len(slatework)]
 if style==19:wall=((217,196,161),(206,202,190),(209,183,162))[block%3]
 if style==22:wall=((223,222,214),(226,224,215),(217,219,210))[block%3]
 if style==18:
  wall=((234,232,224),(229,226,219),(235,234,224),(224,222,213))[seed%4]
  if pitch:roof=((69,75,76),(78,82,81),(82,87,85),(77,83,86),(88,88,87),(74,81,84))[seed%6]
 if style in (7,8):
  wall=framed[t%4]
  if pitch:roof=((92,79,71),(85,82,79),(129,83,58),(91,82,74))[block%4]
 return wall,roof


# A subset of the long residential facades on the public Yulin corridor.
# The internal lanes retain their other, pre-refurbishment styles.
YULIN={'w1346161298','w1346161299','w1346161300','w1346161306','w1193454812',
 'w1193454813','w1332884839','w1332884848','w1332884867'}
def compound(form,oid,m,estate,h):
 if m not in (2,3) or form not in (0,17):return form
 if oid in YULIN:return 19
 if estate and estate[0] in ('w975386508','w975386509','w975386510') and h>=13:return 22
 return form
