"""Numbered homes in Pidu. Preserve metre-scale OSM footprints and archive heights.

An independent local check for this overlay only. No change to the source
tags, compiled tile or the city's height estimator.
"""
from resblock_towers import *
from resblock_fsource import *

ESTATE=DATA[TWO]=load_record('sourceF.json')
HOMES={j:shape(TWO,i) for j,i in NUMBER_F.items()}
LOT=shape(TWO,SITE_ID,True)
CANDIDATE={i:sh.from_wkt(v['raw']) for i,v in ESTATE['rawCB'].items()}
LANES={i:sh.from_wkt(v['line']) for i,v in ESTATE['roads'].items() if v['level']==0 and v['rank']==1}
GHOSTS={'c3895752':5,'c3895793':6,'c3895772':11,'c3895809':12,'c3895838':13,'c3895875':14}
FRAGMENTS={'c3895615':3,'c3895643':3}
REPLACES={j:[i] for j,i in NUMBER_F.items()}
for _i,_j in {**GHOSTS,**FRAGMENTS}.items():REPLACES[_j].append(_i)
READING=[
 'https://www1.hkexnews.hk/listedco/listconews/sehk/2009/1106/ltn20091106024.pdf#page=176',
 'https://www.longfor.com/detail/220_8d184f91f814cc6c4bc3ee14be9279bb.html',
 'https://www.dcbbs.com/p-67951.html','https://www.dcbbs.com/p-184320.html',
 'https://m.dcbbs.com/d-59165.html','https://m.fang.com/xiaoqu/cd-3210545666.html',
 way(SITE_ID)]
def roof_summary(i):
 part=ESTATE['semantic'][i];v=part['samples']
 return dict(roof=v[0],usable=v[10],road=v[11],greenOrSoil=v[14],sampleArea_m2=part['area'])
def difference(a,b):
 return np.subtract(b.centroid.coords[0],a.centroid.coords[0])
def match(t):
 scores=sorted(((overlap(t,g),j)for j,g in HOMES.items()),reverse=True)
 return scores[0][1],scores[0][0],scores[1][0]
def verify_estate():
 records={}
 for j,i in NUMBER_F.items():
  tag,old,g=ESTATE['map'][i],ESTATE['blocks'][i],HOMES[j]
  assert not old['manual'] and old['bottom_m']==0
  assert tag['name']==str(j)+'幢' and LOT.covers(g) and tag['kind']=='residential'
  assert g.symmetric_difference(shape(TWO,i,True)).area<.01
  assert all(g.intersection(h).area<.01 for n,h in HOMES.items() if n!=j)
  if j==23:
   assert old['top_m']==34 and not old['levels'] and old['source']=='osm'
   assert tag['height']=='34' and not tag['levels']
  else:
   lv=8 if j<20 else (33 if j==24 else 34)
   assert old['source']=='floor' and int(tag['levels'])==old['levels']==lv
   assert not tag['height'] and math.isclose(old['top_m'],lv*3.05)
  records[i]=dict(name=tag['name'],heightTag=tag['height'],levelsTag=tag['levels'],
    originalTop_m=old['top_m'],projectedArea_m2=g.area,semantic=roof_summary(i))
 # Comparing the polygons cannot establish the vertical elevation. Record
 # the raw alternative as well as the floor-based model and negative cases.
 same={}
 for j in (20,21,22,24):
  a,b=HOMES[23],HOMES[j]
  delta=difference(a,b);moved=translate(a,*delta)
  same[j]=dict(shift_m=delta.tolist(),centredIoU=iou(moved,b),
               quarterTurnIoU=iou(rotate(moved,90,origin='centroid'),b))
 assert same[20]['centredIoU']>.999 and same[22]['quarterTurnIoU']>.972
 assert max(same[j][key] for key in ('centredIoU','quarterTurnIoU') for j in (21,24))<.35
 # Find plausible *whole* counterparts first. Require an adjacent numbered
 # footprint, similar area and shape after translation, with no scaling.
 pairs={}
 for i,g in CANDIDATE.items():
  assert ESTATE['rawCB'][i]['inLibrary']
  for j,b in HOMES.items():
   d=difference(g,b)
   if np.linalg.norm(d)>23:continue
   t=translate(g,*d)
   if iou(t,b)>.50:
    assert i not in pairs
    pairs[i]=j
 assert pairs==GHOSTS
 shifts=np.array([difference(CANDIDATE[i],HOMES[j])for i,j in pairs.items()])
 median=np.median(shifts,axis=0)
 assert np.linalg.norm(shifts-median,axis=1).max()<2.8
 holds={i:np.median(np.delete(shifts,n,axis=0),axis=0)for n,i in enumerate(pairs)}
 pieces={}
 for i,g in CANDIDATE.items():
  old=ESTATE['blocks'][i]
  summary=roof_summary(i)
  j,hit,rival=match(translate(g,*median))
  tests={c:match(translate(g,*d)) for c,d in holds.items()}
  lowest=min(q[1]for q in tests.values())
  routes={o:round(g.intersection(l).length,4)for o,l in LANES.items()if g.crosses(l) or g.contains(l)}
  record=records[i]=dict(shiftedFraction=hit,runnerUp=rival,nearest=NUMBER_F[j]if hit else None,
     minAcrossSubsets=lowest,semantic=summary,crossing_m=routes,oldTop_m=old['top_m'],
     status='kept',projectedArea_m2=g.area)
  if i in pairs:
   shift=difference(g,HOMES[j])
   record.update(status='probableDuplicate',centredIoU=iou(translate(g,*shift),HOMES[j]),
      shift_m=shift.tolist(),independentFraction=tests[i][1])
   assert j==pairs[i] and hit>.89 and tests[i][1]>.88 and lowest>.88
  elif (routes and min(routes.values())>4.5 and summary['roof']<40 and
        hit>.999 and lowest>.999 and g.area<.2*HOMES[j].area):
   pieces[i]=j
   record.update(status='possibleFragment')
  else:continue
  assert old['source'] in ('near','cb','thin')and not old['name']and not old['manual']and not old['levels']
  assert old['bottom_m']==0 and LOT.covers(g) and g.symmetric_difference(shape(TWO,i)).area<.01
  assert match(g)[1]<1.e-7 and rival==0 and all(t[0]==j and not t[2]for t in tests.values())
  assert summary['usable']==100 and summary['roof']<=61 and roof_summary(NUMBER_F[j])['roof']>=85
 assert pieces==FRAGMENTS
 assert all(records[i]['status']=='kept' for i in ('c3895690','c3895909','c3895999'))
 return dict(lotArea_m2=LOT.area,candidates=len(CANDIDATE),fullMatches=len(pairs),
   fragments=len(pieces),shift_m=median.tolist(),records=records,
   building23={str(j):v for j,v in same.items()})

# Convenient axes for free-standing landscaping only. Every building uses
# its unsnapped exterior, including skew walls, recesses and chamfers.
ANGLE_F=math.radians(-33.3)
def world_f(x,y):
 return (REF_F[1]+cos(ANGLE_F)*x-sin(ANGLE_F)*y,
         REF_F[2]+sin(ANGLE_F)*x+cos(ANGLE_F)*y)
STUCCO=22
CREAM=0xefe4cb
DUNE=0xdac3a0
SAND=0xcba47a
TERRA=0xbd7351
CLAY=0xa55438
REDTILE=0xb25b3c
STONEWALL=0x95735b
SILL=0xebd4b3
BRONZE=0x47382e
DARKWOOD=0x553829
RAIL=0x37312a
CANAL=0x2f625d
LEAF=0x56764b
WINE=0x733934
GLAZES=(0x415e68,0x455c61,0x536e76,0x34494f,0x465455,0x47626d,0x37484b)
class GardenHome(Tower):
 def __init__(self,j):
  self.no=j;self.low=j<20
  self.levels=8 if self.low else (33 if j==24 else 34)
  self.maximum=round(3.05*self.levels,2)
  self.pitch=2.86 if self.low else 2.94
  self.lobby=self.pitch if self.low else 3.60
  self.eave=round(self.lobby+(self.levels-1)*self.pitch,2)
  super().__init__(TWO,[NUMBER_F[j]])
  self.rng=random.Random(4862+2039*j)
  self.relief=(SAND,0xd9b088,0xc58360,0xd19a72,0xc17954)[j%5]
  self.shade=(0xe3c9a7,0xebd4b3,0xf0dfc8,0xe5d2b4)[j%4]
 def record(self,doc,**detail):
  j=self.no
  links=READING[:]
  if self.low:
   basis='地图记为 8 层。项目也有 5+1、7+1、8+1 等口径，各幢未独立核实。'
   info='按 8 层估高至屋脊，参考花园洋房的石材、退台与花园。拱廊、阳台和色彩为推演。'
  elif j==23:
   basis='原地图高度标签为 34 米。房天下列 33 层，另有 34 层口径。与 20、22 幢平面轮廓相近，按相邻同形楼的 34 层估高。'
   info='使用与 20、22 幢相同的层数换算，未修改原始地图。33 层估算约 100.65 米。'
   links.extend(way(NUMBER_F[k])for k in (20,22))
  else:
   basis='地图记为 '+str(self.levels)+' 层，按既有住宅层高规则估算。'
   if j==22:basis+=' 房天下另列 33 层。'
   info='保留原轮廓和推算总高，立面节奏、窗台、屋顶及灯光按场景设计。'
   if j==24:info+=' 街角茶廊为游戏设施。'
  self.add(doc,TITLE+' · '+str(j)+'幢',self.maximum,basis,info,links,
   floors=self.levels,use='apartments',src='evidence',surveyed=False,
   originalTop_m=ESTATE['blocks'][NUMBER_F[j]]['top_m'],nominalLevelPitch_m=self.pitch,
   deck_m=self.eave,modelWindowBands=self.levels-1,**detail)
  doc.j['nodes'][-1]['extras']['replaces']=REPLACES[j]
if __name__=='__main__':
 report=verify_estate()
 save('registrationF.json',report)
 print(report['shift_m'],report['building23'])
