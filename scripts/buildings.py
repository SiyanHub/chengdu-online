from terrain import *
import sys
# source codes, in priority order for a given footprint
SOURCES={'doc':'建筑资料核对','osm':'OSM 标注高度','tag':'OSM 标注估算','floor':'按标注层数换算','cb':'CBMF 遥感估高','match':'叠合 CBMF 估高','rule':'缺高，类型推算','roof':'建筑分部推算'}
SOURCES['grid']='CNBH 10 米栅格估高'
DOC={'w653498824':247.,'w653498825':247.,'w653498823':188.,'w653498822':198.,'w475895964':218.,'w475895965':218.,'r9109042':100.}
def splitosm():
 # Match building:part polygons to the smallest covering outline, keeping the documented min_height.
 a,tags,ids=projected('bld')
 p,pt,pid=projected('part')
 a=s.make_valid(a);p=s.make_valid(p)
 limit,ds=bounds();s.prepare(limit)
 tree=s.STRtree(a)
 pi,bi=tree.query(s.point_on_surface(p),predicate='within')
 ix=np.argsort(s.area(a[bi]),kind='stable')
 partmap={};assigned=defaultdict(list)
 for u,v in zip(pi[ix],bi[ix]):
  if u in partmap:continue
  partmap[u]=v;assigned[v].append(u)
 out=[];overrides=[];removed=Counter()
 for i,(g,t,oid) in enumerate(zip(a,tags,ids)):
  if t.get('building')=='construction' or t.get('construction') in ('building','yes'):
   overrides.append((g,t,oid));continue
  if not limit.covers(g.centroid) or g.area<1:continue
  if i in assigned:
   pieces=s.union_all(p[assigned[i]])
   if pieces.area>=g.area*.78 or oid in ('w1346091164','r19265449'):
    removed['whole']+=1;continue
   else:
    remain=g.difference(pieces)
    if remain.area>2:g=remain
    else:continue
    removed['partial']+=1
  out.append((g,t,oid))
 for i,(g,t,oid) in enumerate(zip(p,pt,pid)):
  if not limit.covers(g.centroid) or g.area<.05:continue
  v=partmap.get(i)
  if v is not None:
   if tags[v].get('building')=='construction':continue
   t=dict(t)
   t['_parent']=ids[v]
   t['_anchor']=a[v].centroid.coords[0]
   t['_ph']=num(tags[v].get('height'))
   if not label(t):t['name']=label(tags[v])
   t['building']=tags[v].get('building','yes')
  out.append((g,t,oid))
 # Separate in-progress design heights from the built layer.
 dump('city/construction.geojson',dict(type='FeatureCollection',features=[dict(type='Feature',geometry=s.geometry.mapping(lonlat(g)),properties={'id':oid,'name':label(t),'tagged_m':num(t.get('height'))}) for g,t,oid in overrides]))
 save('osm_outlines',out)
 save('construction',overrides)
 print('OSM renderable',len(out),'parts',len(p),'superseded',removed,'construction separate',len(overrides))
def infer(t,oid,area,match=None):
 kind=t.get('building','yes')
 floor=num(t.get('building:levels'))
 story=3.05 if kind in ('residential','apartments','house','dormitory','detached','bungalow','terrace') else 3.75 if kind in ('commercial','office','retail','hospital','university','school','hotel') else 3.2
 bottom=max(0.,num(t.get('min_height'),num(t.get('building:min_level'))*story))
 value=num(t.get('height'))
 if oid in DOC:top,src=DOC[oid],'doc'
 elif oid=='r19265450':top,src=55.,'roof'
 elif value>bottom and value<=400:top,src=value,('tag' if t.get('source:height')=='estimated' else 'osm')
 elif 0<floor<=90:top,src=floor*story+max(num(t.get('roof:height')),0),'floor'
 elif match and match[0]>0:top,src=match[0],'match'
 elif t.get('_ph'):top,src=t['_ph'],'roof'
 else:
  top={'bungalow':3.6,'house':6.4,'detached':6.4,'roof':4.,'greenhouse':3.,'shed':3.,'garage':3.5,'industrial':8.2,'warehouse':9.,'apartments':18.3,'residential':12.2,'university':16.,'school':14.,'hotel':22.,'hospital':16.,'office':22.,'dormitory':18.3,'commercial':15.,'retail':9.,'temple':8.,'train_station':16.,'hangar':15.}.get(kind,6.4 if area<120 else 9.6 if area<400 else 12.8)
  src='rule'
 if top<=bottom:top,src=bottom+story,'rule'
 return round(top,2),round(bottom,2),src,int(floor),kind
def preposm(use_matches=False):
 out=data('osm_outlines')
 matches=data('matches') if use_matches else {}
 grid=raster('h')
 if use_matches:
  from height import read_heights
  assert len(list(Path('raw').glob('CNBH*.tif')))==2
  gg=np.asarray([r[0] for r in out])
  mid=s.get_coordinates(s.point_on_surface(gg))
  offsets=np.array([[0,0],[4,0],[-4,0],[0,4],[0,-4]])
  loc=mid[:,None,:]+offsets[None,:,:]
  vals=read_heights(loc.reshape(-1,2)).reshape(-1,5)
  for j in range(1,5):
   vals[~s.contains_xy(gg,*loc[:,j,:].T),j]=0
  valid=(vals>0).sum(axis=1)
  cnh=np.ma.median(np.ma.masked_equal(vals,0),axis=1).filled(0.)
  cnh[valid<3]=vals[valid<3,0]
  print('raster samples',np.sum(cnh>0))
 bytile=defaultdict(list);places=[]
 for ix,(g,t,oid) in enumerate(out):
  z=infer(t,oid,g.area,matches.get(ix))
  if use_matches and z[2]=='rule' and 3.0<=cnh[ix]<=125 and z[4] not in ('roof','garage','shed','greenhouse','bungalow','temple','industrial','warehouse') and '_parent' not in t:
   z=(round(float(cnh[ix]),2),z[1],'grid',z[3],z[4])
  anchor=t.get('_anchor') or g.centroid.coords[0]
  if oid in ('r19265450','r19265451','r19265449','r9109042'):anchor=(-271,-9805)
  if oid in DOC and oid.startswith('w653'):anchor=(1460,-280)
  if oid in ('w475895964','w475895965'):anchor=(-100,-8287)
  x,y=g.centroid.coords[0];i,j=tile_of(np.array([x,y]))
  attr={k:t[k] for k in ('roof:shape','roof:height','roof:direction','building:colour','building:material','_parent','source:height','height') if k in t}
  if z[2]=='match':attr['cbmf']=matches[ix][1]
  if label(t) and '_parent' not in t:places.append([label(t),round(x,1),round(y,1),t.get('name:en',''),oid])
  if oid in ('w459158597','w459158599') or t.get('_parent')=='w1346091164':
   anchor=(2753,543)
  bytile[tid(i,j)].append((g,oid,label(t),*z,anchor,attr))
 save('bld_places',places)
 folder=Path('cache/ob');folder.mkdir(exist_ok=True)
 for key,vals in bytile.items():save('ob/'+key,vals)
 print('OSM tiles',len(bytile),'total',sum(map(len,bytile.values())),flush=True)
def inputs(i,j):
 key=tid(i,j);a=[];path=Path('cache/ob/'+key+'.pkl')
 if path.exists():a=data('ob/'+key)
 path=Path('cache/cb/'+key+'.pkl')
 if path.exists():
  gg,ids,heights,classes=data('cb/'+key)
  cen=s.get_coordinates(s.centroid(gg))
  for g,oid,h,kind,z in zip(gg,ids,heights,classes,cen):
   height,src=(round(float(h),2),'cb') if .5<=h<=400 else (6.4 if g.area<200 else 12.,'rule')
   a.append((g,'c'+str(oid),'',height,0.,src,0,'cb'+str(kind),tuple(z),{}))
 return a
if __name__=='__main__':
 if 'merge' not in sys.argv:splitosm()
 preposm('merge' in sys.argv)

