"""Read-only skyline inventory. Operates on the installed city ZIP and GLB metadata.

Keeps only high-rise, named-landmark, or unusual use records in the report.
No public tiles are unpacked or modified and no downloads occur.
"""
from pathlib import Path
import collections,json,math,re,struct,zipfile
ROOT=Path('checks/skyline')
SOLID=Path('city/library/solid.zip')
LANDMARKS=re.compile('国金中心|中海天府中心|银泰中心|环球中心|保利国际|绿地蜀峰|时代1号|世纪空间|世茂大厦|天府熊猫塔|成都中心|龙之梦|国际环球贸易广场|天府国际金融|东方希望天祥|绿地中心|西部国际金融|国际金融中心|阿玛尼|来福士|环球贸易广场|光年中心|中海国际中心|华置广场|明宇金融|仁恒置地')
def load_glb(path):
 with path.open('rb')as f:
  magic,version,total,length,t=struct.unpack('<4sIIII',f.read(20))
  assert magic==b'glTF'and version==2 and t==0x4e4f534a
  return json.loads(f.read(length))
def write(name,data):
 ROOT.mkdir(parents=True,exist_ok=True)
 (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
def load(name):
 return json.loads((ROOT/name).read_text(encoding='utf8'))
OVERLAYS={'oppochengdu.glb','shimaochengdu.glb','shawan.glb','tianxiang.glb','jinchengyi.glb'}
def places(include_overlays=False):
 high=[];masks={};milestones=[]
 for file in [Path('city/Construction.glb'),*sorted(Path('city/v2/places').glob('*.glb'))]:
  if not include_overlays and file.name in OVERLAYS:continue
  doc=load_glb(file)
  for node in doc['nodes']:
   extras=node.get('extras',{})
   name=node.get('name','')
   e,h,s=node.get('translation',(0.,0.,0.))
   if 'mesh'not in node:continue
   access=[doc['accessors'][a['attributes']['POSITION']] for a in doc['meshes'][node['mesh']]['primitives']]
   y=max((q.get('max',[0,0])[1]for q in access),default=0.)
   oid=extras.get('oid',extras.get('sourceId',''))
   info=dict(oid=oid,name=name,file=file.name,east_m=round(e,2),north_m=round(-s,2),
      base_relative_m=round(h,3),mesh_top_m=round(y,3),recorded_m=extras.get('extent',extras.get('modelTop_m')),source=extras.get('source'),levels=extras.get('floors'))
   if file.name=='Construction.glb':
    milestones.append(dict(**info,month=extras['phase'],plan_m=extras['planned_m'],deck_m=extras['deck_m']))
    continue
   for key in extras.get('replaces',[]):masks[key]=file.name
   if y>=110 or extras.get('extent',0)>=110:high.append(info)
 return sorted(high,key=lambda a:-a['mesh_top_m']),masks,milestones
def record(key,row):
 _,oid,name,h,base,src,lv,use,area,ter,x,n,*_=row
 return dict(oid=oid,name=name,key=key,top_m=h,bottom_m=base,source=src,levels=lv,use=use,area_m2=area,east_m=x,north_m=n)
def inventory():
 high,masks,milestones=places()
 hist=collections.Counter();unsplit=collections.Counter();uses=collections.Counter();tall=[]
 marked=collections.Counter();count=0;tiles=0;split=[];odd=[]
 with zipfile.ZipFile(SOLID)as city:
  for name in city.namelist():
   found=re.fullmatch(r'solid/(-?\d+_-?\d+)\.json',name)
   if not found:continue
   key=found[1];tiles+=1
   for row in json.loads(city.read(name)):
    _,oid,title,m,base,source,_,kind,area,*_=row
    count+=1
    if m>=150:hist[source]+=1
    if oid in masks:
     if m>=150:marked[masks[oid]]+=1
     continue
    if base>0:
     if m>=150:split.append(record(key,row))
     continue
    if m>=150:
     unsplit[source]+=1;uses[kind]+=1
    if m>=150 or title and m>=50 and LANDMARKS.search(title):tall.append(record(key,row))
    if m>=100 and (area<102. or area>=10000 or kind in ('cbIndustrial','cbEducation','school','service','cbGovernment') or m/area**.5>9):
     odd.append(record(key,row))
 data=dict(tiles=tiles,sourceRows=count,threshold=150,above=hist,maskedAbove=marked,aboveUngrouped=unsplit,
  uses=uses,unmaskedRaised=split,places=high,milestones=milestones,tall=sorted(tall,key=lambda a:-a['top_m']),inspect=sorted(odd,key=lambda a:-a['top_m']))
 write('baseline.json',data)
 print('rows',count,'tiles',tiles,'height >=150',sum(hist.values()),'masked',sum(marked.values()),'raised',len(split),
 'standalone',sum(unsplit.values()),'detailed nodes >=110',len(high),'possible use/shape checks',len(odd))
if __name__=='__main__':inventory()
