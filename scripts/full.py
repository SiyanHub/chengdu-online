"""Assemble the exact tile geometry into a single, standards-based binary glTF without re-encoding."""
from base import *
from glb import padded
import struct,shutil
def parse(p):
 with p.open('rb') as f:
  magic,ver,size,length,typ=struct.unpack('<4sIII4s',f.read(20))
  assert magic==b'glTF' and typ==b'JSON' and ver==2 and size==p.stat().st_size
  d=json.loads(f.read(length))
  length2,typ2=struct.unpack('<I4s',f.read(8))
  assert typ2==b'BIN\0' and length2==size-28-length
  return d,length+28,length2
def pack(output,keys):
 paths=[]
 for k in keys:
  for name in ('ground','buildings'):
   p=Path('city')/name/(k+'.glb')
   if p.exists():paths.append((k,p))
 doc={'asset':{'version':'2.0','generator':'Chengdu Online','copyright':'OpenStreetMap contributors · CBMF v2 · ESA WorldCover 2021 · Copernicus DEM · CNBH. See SOURCES.md'},'scene':0,'scenes':[{'name':'Chengdu','nodes':[]}],'extras':{'horizontalCRS':CRS,'heightOriginEGM2008_m':H,'coordinates':'X east, Y up, Z south (metres)'}}
 for key in ('nodes','meshes','materials','accessors','bufferViews','textures','images','samplers'):doc[key]=[]
 streams=[];offset=0;parents={};triangles=0
 for tile,p in paths:
  d,start,length=parse(p)
  if tile not in parents:
   ix=len(doc['nodes']);doc['scenes'][0]['nodes'].append(ix)
   parents[tile]=dict(name='Chengdu_'+tile,children=[])
   doc['nodes'].append(parents[tile])
  base={k:len(v) for k,v in doc.items() if type(v)==list}
  for n in d['nodes']:
   n['mesh']+=base['meshes']
   parents[tile]['children'].append(len(doc['nodes']))
   doc['nodes'].append(n)
  for me in d['meshes']:
   for pr in me['primitives']:
    triangles+=d['accessors'][pr['indices']]['count']//3
    pr['indices']+=base['accessors'];pr['material']+=base['materials']
    for k in pr['attributes']:pr['attributes'][k]+=base['accessors']
  for mat in d['materials']:
   pbr=mat['pbrMetallicRoughness']
   if 'baseColorTexture' in pbr:pbr['baseColorTexture']['index']+=base['textures']
  for tx in d.get('textures',[]):tx['source']+=base['images'];tx['sampler']+=base['samplers']
  for a in d['accessors']+d.get('images',[]):a['bufferView']+=base['bufferViews']
  for view in d['bufferViews']:view['byteOffset']+=offset
  for k in ('meshes','materials','textures','images','samplers','accessors','bufferViews'):doc[k].extend(d.get(k,[]))
  streams.append((p,start,length));offset+=length
 doc['buffers']=[{'byteLength':offset}]
 a=padded(json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode(),b' ')
 total=offset+len(a)+28
 assert total<2**32
 print(output,len(parents),'tiles',len(paths),'files',len(doc['meshes']),'nodes',triangles,'faces',total,flush=True)
 tmp=Path(output).with_suffix('.writing')
 with tmp.open('wb') as dst:
  dst.write(struct.pack('<4sIII4s',b'glTF',2,total,len(a),b'JSON'));dst.write(a)
  dst.write(struct.pack('<I4s',offset,b'BIN\0'))
  for p,start,length in streams:
   with p.open('rb') as src:
    src.seek(start);shutil.copyfileobj(src,dst,1024*1024)
 d,start,length=parse(tmp)
 assert d['buffers'][0]['byteLength']==length
 for b in d['bufferViews']:assert b['byteOffset']+b['byteLength']<=length
 for acc in d['accessors']:assert acc['bufferView']<len(d['bufferViews'])
 assert len(d['scenes'][0]['nodes'])==len(keys)
 for n in d['nodes']:
  if 'mesh' not in n:continue
  for p in d['meshes'][n['mesh']]['primitives']:
   assert p['material']<len(d['materials'])
   idx=d['accessors'][p['indices']]
   assert idx['count']%3==0 and idx['type']=='SCALAR'
   assert d['accessors'][p['attributes']['POSITION']]['type']=='VEC3'
 for p in d['textures']:assert p['source']<len(d['images']) and p['sampler']<len(d['samplers'])
 tmp.replace(output)
 return dict(path=str(output),bytes=total,faces=triangles,tiles=len(parents),meshes=len(doc['meshes']))
if __name__=='__main__':
 root=Path('Models');root.mkdir(exist_ok=True)
 keys=list(read('city/index.json')['tiles'])
 reports=[pack(root/'Chengdu_Centre.glb',['0_0','1_0','0_-1','1_-1','0_-2']),pack(root/'Chengdu_All.glb',keys)]
 dump('checks/assembled.json',reports,True)

