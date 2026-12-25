"""Independent readback of GLB binary ranges, image references and local databases."""
from full import parse
from base import *
from inspect_city import glb
import hashlib,sqlite3
from PIL import Image
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
def compare(row):
 p=Path(row['path']);master,begin,length=parse(p)
 assert master['buffers'][0]['byteLength']==length and master['extras']['horizontalCRS']==CRS
 parts=master['scenes'][0]['nodes'];stat=dict(files=0,triangles=0,images=0,tiles=len(parts))
 names=set()
 with p.open('rb') as big:
  digest=hashlib.sha256(big.read(begin))
  for ip in parts:
   tile=master['nodes'][ip];k=tile['name'][len('Chengdu_'):]
   assert k not in names
   names.add(k);siblings=iter(tile['children'])
   for folder in ['ground','buildings']:
    f=Path('city')/folder/(k+'.glb')
    if not f.exists():
     assert folder=='buildings' and not catalog['tiles'][k][3];continue
    info,b,n=parse(f)
    with f.open('rb') as g:g.seek(b);sub=g.read()
    offset=big.tell()-begin;full=big.read(n);assert sub==full
    digest.update(full);stat['files']+=1
    def acc(doc,idx):
     a=doc['accessors'][idx];v=doc['bufferViews'][a['bufferView']]
     return (a['count'],a['componentType'],a['type'],a.get('normalized',False),v['byteLength'],v['byteOffset'])
    for item in info['nodes']:
     node=master['nodes'][next(siblings)]
     for k1 in ('name','translation','extras'):assert item.get(k1)==node.get(k1)
     a=master['meshes'][node['mesh']]['primitives'][0];b=info['meshes'][item['mesh']]['primitives'][0]
     aa=dict(**a['attributes'],I=a['indices']);bb=dict(**b['attributes'],I=b['indices'])
     assert aa.keys()==bb.keys()
     for key in aa:
      x=acc(master,aa[key]);y=acc(info,bb[key])
      assert x[:-1]==y[:-1] and x[-1]==y[-1]+offset
     stat['triangles']+=master['accessors'][a['indices']]['count']//3
     mat=master['materials'][a['material']];m=info['materials'][b['material']]
     assert mat['name']==m['name']
     if 'baseColorTexture' in m['pbrMetallicRoughness']:
      tx=master['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
      im=master['images'][tx['source']];v=master['bufferViews'][im['bufferView']]
      idx=v['byteOffset']-offset
      assert 0<=idx<len(full)
      with Image.open(BytesIO(full[idx:idx+v['byteLength']])) as image:image.verify()
      stat['images']+=1
   assert next(siblings,None) is None
  assert not big.read(1)
 assert stat['tiles']==row['tiles']==stat['images'] and stat['triangles']==row['faces']
 if row['tiles']>5:assert names==set(catalog['tiles'])
 stat['sha256']=digest.hexdigest()
 return stat
def view(k):
 n=catalog['tiles'][k][3]
 if n:
  assert Path('city/roof/'+k+'.bin').stat().st_size==4*n
 assert Path('city/trees/'+k+'.bin').exists()
 with Image.open('city/aerial/'+k+'.jpg') as image:
  assert image.size==(512,512)
  image.verify()
 return n
if __name__=='__main__':
 result={};catalog=read('city/index.json')
 for r in read('checks/assembled.json'):
  result[r['path']]=v=compare(r);print(r['path'],v,flush=True)
 with ThreadPoolExecutor(6) as pool:assert sum(pool.map(view,catalog['tiles']))==catalog['entries']
 result['viewer_assets']='ok'
 stages=glb('city/Construction.glb')
 assert len(stages)==2
 for node,points,idx,attrs in stages:
  assert abs(points[:,1].max()-node['extras']['modelTop_m'])<.01
 result['construction_examples']=[d[0]['name'] for d in stages]
 for name in ['buildings','vectors']:
  with sqlite3.connect('file:city/Chengdu_'+name+'.gpkg?mode=ro',uri=True) as con:
   assert con.execute('pragma quick_check').fetchone()==('ok',)
   if name=='buildings':
    n,ids,t=con.execute("select count(*),count(distinct source_id),count(distinct tile) from buildings").fetchone()
    assert n==ids==catalog['entries']
    result['gis']={'entries':n,'ids':ids,'tiles':t}
   else:result['gis']['layers']=[r[0] for r in con.execute('select table_name from gpkg_contents')]
 for p in Path('checks').glob('IFS Tower 2_*.glb'):
  node,pts,q,att=glb(p)[0]
  assert np.isclose(np.ptp(pts[:,1]),247.,atol=.0001)
  result['sample']=dict(path=p.name,height=float(np.ptp(pts[:,1])),triangles=len(q))
 result['places']=len(read('city/search.json'))
 result['construction']=len(read('city/construction.geojson')['features'])
 result['roofTintGt002']=sum(v for _,v in read('checks/roof.json'))
 result['canopySamples']=sum(v for _,v in read('checks/canopy.json'))
 dump('checks/readback.json',result,True);print(result)
