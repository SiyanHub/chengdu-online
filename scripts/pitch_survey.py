"""Quantify competition between mapped outdoor fields and projected building candidates.
Flag when no architectural evidence supports high aerial segmentation confidence.
"""
from stock import *
# Query all candidate buildings, including previous sports review entries.
reviewed=sports_adjustments()
reviewed.clear()
from concurrent.futures import ProcessPoolExecutor
import sys
def scan(args):
 key,objects=args
 rows=stock(key)[0]
 geo=np.array([r[0] for r in rows])
 if not rows:return []
 out=[]
 tree=s.STRtree(geo)
 for k,g,a,sport in objects:
  for j in tree.query(g,predicate='intersects'):
   f,oid,title,h,base,src,n,use,p,d=rows[j]
   ov=f.intersection(g).area
   if ov<1.65:continue
   out.append([k,a,sport,int(g.area),key,oid,use,title,int(f.area),round(h,2),round(base,2),round(ov,1),round(ov/f.area,4),round(ov/g.area,4)])
 return out
if __name__=='__main__':
 sets=defaultdict(list)
 known=read('city/v2/geometry.json')
 for key in read('cache/sports_raw.json'):
  for g,a,sport in data('sport/'+key):
   l,b,r,u=tile_of(np.array(g.bounds)+[-75,-75,75,75])
   for i in range(l,r+1):
    for j in range(b,u+1):
     if tid(i,j)in known:sets[tid(i,j)].append((key,g,a,sport))
 result=[]
 with ProcessPoolExecutor(max_workers=5)as pool:
  for rows in pool.map(scan,sets.items()):result.extend(rows)
 dump('checks/v2/sport_conflicts.json',result)
 print('all',len(result),Counter((row[5][0],row[2])for row in result))
 print('more than .75 of building',Counter((row[5][0],row[2])for row in result if row[-2]>.75))
 print('more than .3 of field',Counter((row[5][0],row[2])for row in result if row[-1]>.3))

 groups=defaultdict(list)
 for row in result:groups[row[1]].append(row)
 decisions={};actions=defaultdict(dict)
 for ref,rows in groups.items():
  # Preserve mapped structures and large overhead enclosures. Leave unresolved fields
  # unmarked in the main model. The raw masks are retained for future revisits.
  review=[r for r in rows if r[5][0]=='c' and r[8]<450 and r[9]<15 and r[-2]>.69 and r[-1]<.34 and r[5] not in manual()]
  pending=[r for r in rows if r not in review]
  left=sum(r[-1]for r in pending)
  for r in pending:
   if r[5][0]!='c' and r[6] in ('roof','stadium','yes') and r[-1]>.02:left=1.
  if left>.012 or sum(r[11]for r in pending)>53:
   decisions[ref]=[round(left,4),[r[5]for r in pending]];continue
  for r in review:
   actions[r[4]][r[5]]=['court',r[-2],f'与已标注的室外运动区 {r[1]} 范围重叠。小型遥感轮廓暂列待核，仍可能存在附属用房或棚顶。']
 dump('cache/sports_review.json',actions)
 dump('cache/sports_omit.json',decisions)
 print('omit sites',len(decisions),'review buildings',sum(map(len,actions.values())),'keys',len(actions))
