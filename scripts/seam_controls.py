"""Targeted negative and positive controls. No manual changes to base records."""
from seam_proof import sample,offset
from stock import stock,manual
from base import *
from extract import batch

def controls():
 keys=('0_-3','0_-4','0_-5','1_-1','2_-2')
 pairs={'c672803':'c3564346','c672809':'c3564330','c672819':'c3564356',
    'c672693':'c3564563','c672696':None,'c667886':None,
    'c504255':'w1356625384','c504324':'w1356625386','c504454':'w1356625397',
    'c3369293':'w459228878','c3369335':'w459228870','c3369355':'w459228871'}
 ids=set(pairs)|set(pairs.values())
 raw={};seen={}
 for k in keys:
  gs,ix,_,_=batch(Path('cache/cbraw')/(k+'.pkl'))
  for g,i in zip(gs,ix):
   oid='c'+str(int(i))
   if oid in ids:raw[oid]=(k,g)
  for r in data('ob/'+k):
   if r[1] in ids:raw[r[1]]=(k,r[0])
  active,held,_,_,excluded=stock(k)
  for r in active+held:
   oid=r[1]
   if oid in ids:seen[oid]=(k,r[0],excluded.get(oid))
 def desc(oid):
  ko,source=raw[oid]
  k,g,note=seen.get(oid,(ko,source,None))
  return dict(id=oid,key=k,stage=('before-stock'if oid not in seen else 'separated' if note else 'active'),old=note,
    revised=bool(oid in manual()),area=round(g.area,2),centre=np.round(g.centroid.coords[0],2).tolist(),surface=sample(g))
 result={}
 for a,b in pairs.items():
  result[a]={'source':desc(a)}
  if not b:continue
  g,h=raw[a][1],raw[b][1]
  v=np.subtract(h.centroid.coords[0],g.centroid.coords[0]);shifted=offset(g,v)
  iou=shifted.intersection(h).area/shifted.union(h).area
  result[a].update(keep=desc(b),rawShift=v.round(3).tolist(),centredRawIoU=round(iou,4))
 return result

def calibrated(pairs,record):
 # One additional proposed control, jointly anchored by two earlier road
 # setbacks in the adjacent output cell. Require both raw references and
 # both retained shapes. A third candidate has a different offset and is
 # deliberately not part of this estimate.
 if record['source']['id']!='c672693' or record['keep']['id']!='c3564563':return False
 if record['alternative'] or record['reg']['prior'] or record['reg']['matched']<2:return False
 if record['reg']['delta']>1 or record['regIoU']<.62 or record['nearRoof']>2:return False
 if record['regLand']['roof']<95 or record['keep']['surface']['roof']<95:return False
 for oid in ('c672803','c672809'):
  x=pairs[oid];a=x['source'];b=x['keep']
  if a['stage']!='separated' or a['old'][0]!='setback' or b['stage']!='active':return False
  if a['surface']['road']<80 or b['surface']['roof']<95 or a['surface']['roof']>5:return False
  if not any(p[0]==oid and p[1]==b['id']for p in record['reg']['examples']):return False
  if np.linalg.norm(np.subtract(x['rawShift'],pairs['c672693']['rawShift']))>=3:return False
 return True

if __name__=='__main__':
 p=controls()
 for oid,r in p.items():
  a=r['source'];c=a['surface']
  print(oid,a['stage'],r.get('rawShift'),c['roof'],c['road'],c['mappedRoad'],r.get('keep',{}).get('surface',{}).get('roof'))
