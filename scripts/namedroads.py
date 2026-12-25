"""Name search, curbside cues and pedestrian location labels.
Input is the same projection and road geometry as the transport model.
Only original roads and their names are used. Segment connectivity is inferred.
"""
from base import *
from areas import avoid_paths
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
import pyogrio
from roads import TYPES
from pypinyin import lazy_pinyin
from functools import lru_cache
src='city/Chengdu_vectors.gpkg'
def spell(name):
 # Phonetic guide only. Keep polyphonic local town names explicit.
 name=re.sub('长(?=[顺江益寿城青春虹安华天发福生])','常',name)
 for old,new in [('郫','皮'),('乐山','勒山'),('乐至','勒至'),('筇竹','穷竹'),('重庆','崇庆'),('成都音乐','成都音月')]:
  name=name.replace(old,new)
 return ' '.join(lazy_pinyin(name,errors=lambda x:[x])).upper().replace('V','Ü')
def ways():
 meta,_,w,(oids,labels,kinds,widths,layers)=pyogrio.raw.read(src,layer='road')
 tags={oid:t for _,t,oid in data('road')}
 lines=s.from_wkb(w)
 entries=[]
 for g,oid,name,kind,width,layer in zip(lines,oids,labels,kinds,widths,layers):
  if oid in avoid_paths or g.length<.01:continue
  t=tags[oid]
  if layer<0:
   if t.get('location')!='underground' and (t.get('tunnel')=='building_passage' or t.get('covered')=='yes' and t.get('tunnel') in (None,'no')):layer=0
   else:continue
  if oid=='w265592587':name='玉林东路'
  if t.get('access')=='no' and t.get('highway')=='construction':continue
  name=(name or '').strip()
  rank=TYPES.get(kind.replace('_link',''),(3,4.2))[0]
  if re.search(r'@|微信|电话|https?:|\d{6}',name) or len(name)>55:name=''
  entries.append((g,oid,name,kind,float(width),int(layer),rank))
 return entries
def connected(G):
 if len(G)<2:return np.zeros(len(G),np.uint32)
 a,b=s.STRtree(G).query(G,predicate='dwithin',distance=108.)
 return connected_components(csr_matrix((np.ones(len(a)),(a,b)),(len(G),len(G))),directed=False)[1]
def loc(G,W,rank,level):
 # Pick a real point on the named street, near its length-weighted centre,
 # biased toward the longest contiguous, at-grade part.
 L=s.length(G)
 use=np.flatnonzero((level==0)&(L>15))
 if not len(use):use=np.arange(len(L))
 x,y=np.average(s.get_coordinates(s.centroid(G)),axis=0,weights=L)
 center=s.Point(x,y)
 proj=s.line_locate_point(G[use],center)
 margin=np.minimum(37,L[use]*.37)
 delta=np.clip(proj,margin,L[use]-margin)
 cand=s.line_interpolate_point(G[use],delta)
 idx=int(np.argmin(s.distance(cand,center)-np.minimum(350,L[use])*.107))
 best=cand[idx];num=use[idx]
 a=s.line_interpolate_point(G[num],max(delta[idx]-12,0))
 b=s.line_interpolate_point(G[num],min(delta[idx]+12,L[num]))
 bearing=int(round(math.degrees(math.atan2(b.x-a.x,b.y-a.y))))%180
 x0,n0,x1,n1=s.total_bounds(G)
 size=int(round(math.hypot(x1-x0,n1-n0)))
 return [round(best.x,2),round(best.y,2),size,bearing,round(W[num],1),int(rank[num]),int(level[num])]
def build():
 rows=ways()
 by=defaultdict(list)
 for i,r in enumerate(rows):
  if r[2]:by[r[2]].append(i)
 rowsByName={}
 table=[];coords=[];slices=[];count=0
 _,towns=bounds()
 for g in towns.values():s.prepare(g)
 for name,indices in sorted(by.items()):
  G=np.array([rows[j][0]for j in indices])
  group=connected(G)
  for a in np.unique(group):
   ii=np.flatnonzero(group==a)
   jj=[indices[i] for i in ii]
   W,L,R=[np.array([rows[j][f]for j in jj])for f in [4,5,6]]
   focus=loc(G[ii],W,R,L)
   dist=next((k for k,g in towns.items()if g.intersects(s.Point(*focus[:2]))),'')
   index=len(table)
   table.append([name,*focus,dist,spell(name)])
   for k in jj:
    g,oid,title,kind,w,l,r=rows[k]
    rowsByName[k]=index
    v=s.get_coordinates(g)
    coords.append(v)
    count+=len(v)
    slices.append([count,index,w,l])
 dump('city/v2/roads.json',table)
 # Float32 accuracy is <=8 mm here. Every original vertex retained.
 with open('city/v2/roads.bin','wb')as f:
  np.array([len(slices),count,1,0],'<u4').tofile(f)
  np.array(slices,'<f4').tofile(f)
  np.concatenate(coords).astype('<f4').tofile(f)
 save('plaque_rows',(rows,rowsByName))
 stats=dict(segments=len(slices),vertices=count,groups=len(table),labels=len(by))
 print(stats)
 dump('checks/v2/road_names.json',stats,True)
if __name__=='__main__':build()
