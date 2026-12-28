"""Geometry and evidence shared by the three courtyard groups, phase 1."""
from skyline_base import *
from resblock_source import *
SITE=DATA[ONE]=load_record('source24.json')
COURTYARDS=((1,4,7),(2,3,5,6,8),(9,10,11))
USED={i:[key]for i,key in NUMBERS.items()}
for identifier,j in CANDIDATES.items():USED[j].append(identifier)
LITERATURE=[
 'https://www.hkexnews.hk/listedco/listconews/sehk/2010/0423/ltn20100423562.pdf#page=11',
 'https://www.dcbbs.com/p-30874.html','https://www.adtomall.cn/news-4201',
 'https://m.dcbbs.com/p-42518.html','https://www.aoya-hk.com/index.php?a=show&c=index&catid=17&id=68&m=content',
 way(BLOCK)]
def tile(j):
 return shape(ONE,NUMBERS[j]if isinstance(j,int)else j)
def raw(identifier):
 return sh.from_wkt(SITE['rawCB'][identifier]['raw'])
def overlap(a,b):return a.intersection(b).area/a.area
def iou(a,b):return a.intersection(b).area/a.union(b).area
def surface(k):
 q=SITE['semantic'][k]
 # CHRUC date and optical parallax do not give survey-grade geometry.
 a=q['samples']
 return dict(roof=a[0],valid=a[10],road=a[11],greenOrSoil=a[14],tested_m2=q['area'])
def verify_site():
 lot=shape(ONE,BLOCK,True)
 records={}
 for j,k in NUMBERS.items():
  data=SITE['blocks'][k]
  assert not data['manual']and not data['levels']and data['bottom_m']==0.
  assert data['source']in('rule','sky','match','blend'),k
  assert SITE['map'][k]['name']==str(j)+'栋'and lot.covers(tile(j))
  assert tile(j).symmetric_difference(shape(ONE,k,True)).area<.01
  records[k]=dict(label=SITE['map'][k]['name'],surface=surface(k),old=data['top_m'])
 observations=[]
 for i,j in CONTROLS.items():
  assert not SITE['rawCB'][i]['inLibrary']
  a,b=raw(i),tile(j)
  d=np.subtract(b.centroid.coords[0],a.centroid.coords[0])
  assert iou(translate(a,*d),b)>.60
  observations.append(d)
 d0=np.median(observations,axis=0)
 assert np.linalg.norm(observations-d0,axis=1).max()<2.
 offsets=[np.median(np.delete(observations,k,axis=0),axis=0)for k in range(len(observations))]
 def test(i,offset):
  source=translate(raw(i),*offset)
  values=sorted(((overlap(source,tile(j)),j)for j in NUMBERS),reverse=True)
  return values[0][1],values[0][0],values[1][0]
 for idx,(i,j)in enumerate(CONTROLS.items()):
  target,hit,alt=test(i,offsets[idx])
  assert target==j and hit>.70 and alt==0
  records[i]=dict(control=NUMBERS[j],shift_m=observations[idx].round(4).tolist(),independentFraction=hit,
                  independentRunnerUp=alt,surface=surface(i))
 for i in [*CANDIDATES,*OTHER]:
  source=SITE['blocks'][i]
  j,hit,alt=test(i,d0)
  held=min(test(i,d)[1]for d in offsets)
  records[i]=dict(nearest=NUMBERS[j]if hit else None,shiftedFraction=hit,runnerUp=alt,
   leaveOneOutMin=held,surface=surface(i),old=source['top_m'],masked=i in CANDIDATES)
  if i in OTHER:
   assert hit<.50
   continue
  assert j==CANDIDATES[i]and alt==0 and hit>.79 and held>.78
  assert all(test(i,d)[0]==j and test(i,d)[2]==0 for d in offsets)
  assert raw(i).symmetric_difference(tile(i)).area<.01
  assert source['source']in ('blend','cb')and not source['manual']and not source['levels']and not source['name']
  assert surface(i)['valid']==100 and surface(i)['roof']<=34 and surface(NUMBERS[j])['roof']>=70
  assert tile(i).intersection(tile(j)).area<.01
 return dict(shift_m=d0.tolist(),controlCount=len(CONTROLS),records=records,lotArea_m2=lot.area)
LOBBY=5.30
STOREY=3.
ROWS=31
DECK=LOBBY+ROWS*STOREY
HIGH=DECK+3.84
MAROON=0x834e41
RUST=0x9c6051
FIRED=0xae6d56
SHALE=0x664639
TAN=0xc3ab8c
PALE=0xe7d9bf
HIGHLIGHT=0xf4e6ce
BROWN=0x5d4d40
BLACK=0x253035
IRON=0x555757
GLAZE=0x385764
BRASS=0xc2a264
NIGHT=(1.,.673,.32)
WARM=(1.,.863,.58)
class Residence(Tower):
 def __init__(self,j):
  self.no=j
  super().__init__(ONE,[NUMBERS[j]])
  self.rng=random.Random(31000+j*4261)
 def register(self,doc,h,**extra):
  j=self.no
  if j==12:
   basis='一期物业资料将 12 号楼列为与住宅分开的二层商业。地图属性曾标为住宅。'
   detail='按二层商业估高。铺面、茶座、字牌和灯光为游戏演绎，不代表现场商铺。'
  else:
   basis='一期物业与工程介绍均列 11 栋 32 层住宅。按含首层架空估算，部分房产平台另用 33 层口径。'
   detail='以 5.3 米门厅和 3 米层距推算，主体约 98.3 米，另加屋顶机房。开窗、栏杆及庭院布置为示意。'
  # Keep the selected floor area equal to the numbered OSM footprint.
  # Duplicate remote outlines are masked here, never unioned into the site.
  self.add(doc,'华润二十四城一期 · '+str(j)+'栋'+('商业'if j==12 else''),h,basis,detail,
   LITERATURE,floors=2 if j==12 else 32,use='commercial'if j==12 else'apartments',src='evidence',
   surveyed=False,**extra)
  doc.j['nodes'][-1]['extras']['replaces']=USED[j]
def art(build):
 proof=verify_site()
 doc=GLB(dict(reference=REF,audit='research/resblock.md',measurement='Published floor counts, inferred elevation'))
 build(doc)
 scratch=FOLDER/(ONE+'.glb')
 count=doc.write(scratch)
 assert len(doc.j['nodes'])==len(doc.j['meshes'])==12
 assert count<390000,count
 out=ASSET/(ONE+'.glb')
 scratch.replace(out)
 save('registration24.json',proof)
 print(ONE,len(doc.j['nodes']),count,out.stat().st_size)
