from pathlib import Path
import pickle, json, math, re, time, os
import shapely as s, pyproj as pj, numpy as np
from collections import Counter,defaultdict
# A full rebuild may take a while. Generate mutually indexed files outside
# the public tree, verify them, then publish the matching set together.
BAKE=Path('cache/staged') if os.getenv('CHENGDU_STAGE')=='1' else Path('city/v2')
T=4096
H=500.
ORIGIN=[104.063299,30.659797]
CRS=f'+proj=tmerc +lat_0={ORIGIN[1]} +lon_0={ORIGIN[0]} +k_0=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m +no_defs +type=crs'
proj=pj.Transformer.from_crs('EPSG:4326',CRS,always_xy=True)
inv=pj.Transformer.from_crs(CRS,'EPSG:4326',always_xy=True)
def now():return time.monotonic()
def data(k):
 with open('cache/'+k+'.pkl','rb') as f:return pickle.load(f)
def save(k,it):
 with open('cache/'+k+'.pkl','wb') as f:pickle.dump(it,f,protocol=5)
def dump(f,obj,pretty=False):
 Path(f).write_text(json.dumps(obj,ensure_ascii=False,indent=2 if pretty else None,separators=(',',':'),allow_nan=False),encoding='utf8')
def read(f):return json.loads(Path(f).read_text(encoding='utf8'))
def xy(g):return s.transform(g,proj.transform,interleaved=False)
def lonlat(g):return s.transform(g,inv.transform,interleaved=False)
def projected(k):
 vals=data(k)
 a=xy(np.array([v[0] for v in vals]))
 return a,[v[1] for v in vals],[v[2] for v in vals]
def tid(x,y):return f'{x}_{y}'
def tile_of(x):return np.floor((x+T/2)/T).astype(np.int32)
def rect(i,j):return (i*T-T//2,j*T-T//2,i*T+T//2,j*T+T//2)
def bounds():
 borders=data('borders')
 return xy(borders[2110264][0]),{t['name']:xy(g) for i,(g,t) in borders.items() if t['admin_level']=='6'}
def tiles(limit):
 x1,y1,x2,y2=tile_of(np.asarray(limit.bounds))
 tiles=[(i,j) for i in range(x1,x2+1) for j in range(y1,y2+1) if limit.intersects(s.box(*rect(i,j)))]
 return sorted(tiles,key=lambda ij:ij[0]**2+ij[1]**2)
def num(v,default=0):
 if v is None:return default
 m=re.match(r'\s*([-+]?(?:\d+\.?\d*|\.\d+))',str(v))
 if not m:return default
 n=float(m.group(1))
 if re.search(r"(ft|feet|')",str(v)):n*=0.3048
 return n
def parts(g,kind='Polygon'):
 if g.is_empty:return
 if g.geom_type==kind:yield g
 elif hasattr(g,'geoms'):
  for p in g.geoms:yield from parts(p,kind)
def label(t):return t.get('name:zh') or t.get('name') or t.get('name:en') or ''
def flat(g):return np.round(s.get_coordinates(g),2).tolist()
if __name__=='__main__':
 g,ds=bounds()
 check=s.union_all(list(ds.values()))
 print(g.bounds,g.area/1e6,len(tiles(g)),g.symmetric_difference(check).area/1e6)
 print('districts',[(k,round(v.area/1e6,1)) for k,v in ds.items()])
 d={'type':'FeatureCollection','features':[dict(type='Feature',properties={'name':t['name'],'osm':i,'level':t['admin_level']},geometry=s.geometry.mapping(p)) for i,(p,t) in data('borders').items() if t['admin_level'] in ('5','6')]}
 dump('city/boundary.geojson',d)
 line=lambda p:[flat(i.exterior) for i in parts(p.simplify(35))]
 dump('city/borders.json',dict(outline=line(g),districts={k:line(v) for k,v in ds.items()}))
 geod=pj.Geod(ellps='WGS84')
 samples=[]
 for loc in [(-0.002,0.001),(0,1376),(16000,0),(-93000,13000),(71000,-23000),(-46000,63000)]:
  a=inv.transform(*loc);b=inv.transform(loc[0]+1000,loc[1])
  length=geod.inv(*a,*b)[2]
  samples.append(dict(x=loc[0],y=loc[1],wgs84=list(a),end=list(b),map_m=1000,ellipsoid_m=length,abs_error_m=abs(length-1000)))
 print('metres',samples)
 dump('checks/metric.json',dict(origin=ORIGIN,crs=CRS,verticalOrigin_m=H,area_km2=g.area/1e6,nTiles=len(tiles(g)),districtMismatch_km2=g.symmetric_difference(check).area/1e6,checks=samples),True)

