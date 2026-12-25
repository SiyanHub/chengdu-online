"""Validate delivered binary files and IDs, height datums, tile registration and district totals."""
from buildings import *
import struct
from concurrent.futures import ThreadPoolExecutor
RES={'cbResidential','apartments','house','residential','detached','bungalow','semidetached_house','terrace','dormitory'}
def glb(path):
 blob=Path(path).read_bytes()
 magic,version,size,js,typ=struct.unpack_from('<4sIII4s',blob)
 assert magic==b'glTF' and version==2 and size==len(blob) and typ==b'JSON',path
 info=json.loads(blob[20:20+js])
 offset=28+js
 assert info['buffers'][0]['byteLength']==len(blob)-offset
 def get(ix):
  a=info['accessors'][ix];b=info['bufferViews'][a['bufferView']]
  dims={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
  flat=np.frombuffer(blob,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*dims,offset=offset+b['byteOffset'])
  assert np.isfinite(flat).all() and b['byteLength']==flat.nbytes,path
  return flat.reshape(a['count'],dims)
 result=[]
 for n in info['nodes']:
  pr=info['meshes'][n['mesh']]['primitives'][0]
  att={k:get(i) for k,i in pr['attributes'].items()}
  v=att['POSITION'];idx=get(pr['indices']).reshape(-1,3)
  assert idx.max()<len(v) and all(len(t)==len(v) for t in att.values()),path
  result.append((n,v,idx,att))
 return result
def one(row):
 key,count,expected,src,dc,skips=row
 i,j=map(int,key.split('_'))
 terrain=glb('city/ground/'+key+'.glb')
 _,p,indices,_=terrain[0]
 assert len(p)==129*129 and len(indices)>0
 assert terrain[0][0]['translation']==[i*T,0,-j*T]
 q=p[:,1].reshape(129,129)
 a,b,c,d=rect(i,j)
 assert np.array_equal(q,grid[(U-d)//STEP:(U-b)//STEP+1,(a-L)//STEP:(c-L)//STEP+1])
 out=Counter(terrainTriangles=sum(len(t[2]) for t in terrain),groundFiles=1)
 if not count:return out
 n,v,ids,attrs=glb('city/buildings/'+key+'.glb')[0]
 assert n['translation']==[i*T,0,-j*T] and len(ids)==expected
 meta=read('city/buildings/'+key+'.json')
 assert len(meta)==count and meta[-1][0]==len(ids) and Counter(t[5] for t in meta)==Counter(src)
 assert all(r[3]>r[4]>=0 for r in meta)
 starts=np.r_[0,[t[0] for t in meta[:-1]]].astype('i4')
 assert (np.diff(starts)>0).all()
 high=v[ids,1].max(1);low=v[ids,1].min(1)
 tops=np.maximum.reduceat(high,starts)
 bottoms=np.minimum.reduceat(low,starts)
 bases=np.array([t[9] for t in meta])-H
 deviation=np.abs(tops-bases-np.array([t[3] for t in meta]))
 heights=np.array([t[3] for t in meta])
 independent=np.array([not t[12] and not t[4] for t in meta])
 # Center anchors near city ground. Record disagreement at ordinary ground-level structures.
 xy=np.asarray([r[10:12] for r in meta])
 measured=sample(grid,*xy.T)
 out.update(files=1,features=count,triangles=len(ids),floorAnchors=int(independent.sum()),
  modelTopDiffOver2cm=int((deviation>.02).sum()),anchorDiffOver1m=int(((np.abs(bases-measured)>1)&independent).sum()),
  floorAboveCenterOver25cm=int(((bottoms-measured>.25)&independent).sum()),roofBelowCenter=int(((tops<=measured)&independent).sum()),
  residential=sum((r[7] in RES and not r[12]) for r in meta),parts=sum(bool(r[12]) for r in meta),tall100=int((heights>=100).sum()))
 if (deviation>.02).any():
  print('top error',key,[(meta[k][1],round(float(deviation[k]),3)) for k in np.nonzero(deviation>.02)[0][:6]],flush=True)
 return out
if __name__=='__main__':
 grid=raster('h')
 info=read('city/index.json')
 checks=read('checks/buildings.json')
 total=Counter()
 with ThreadPoolExecutor(4) as pool:
  for ix,stats in enumerate(pool.map(one,checks)):
   total.update(stats)
   if ix%150==0:print(ix,stats['features'],flush=True)
 assert sum(info['districtCounts'].values())==total['features']==info['entries'] and total['triangles']==info['triangles']
 coarse=glb('city/Chengdu.glb')
 total.update(overviewNodes=len(coarse),overviewTriangles=sum(len(t[2]) for t in coarse))
 print('result',total,flush=True)
 dump('checks/verified.json',total,True)

