"""Small, strict glTF 2 writer. Positions in metres. No external dependencies in .glb files."""
import numpy as np, struct, json
from pathlib import Path
def padded(b,c=b'\0'):return b+c*((-len(b))%4)
def linear(v):
 v=np.asarray(v,dtype='f4')/255.
 return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
class GLB:
 def __init__(self,extras=None):
  self.j={'asset':{'version':'2.0','generator':'Chengdu Online | City mesh','copyright':'OpenStreetMap contributors (ODbL), Zheng et al. CBMF v2, ESA WorldCover 2021, Copernicus DEM. See SOURCES.md'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[]}
  if extras:self.j['extras']=extras
  self.bin=bytearray()
  self.tris=0
 def view(self,b,target=0):
  aline=dict(buffer=0,byteOffset=len(self.bin),byteLength=len(b))
  if target:aline['target']=target
  self.j['bufferViews'].append(aline)
  self.bin.extend(padded(b))
  return len(self.j['bufferViews'])-1
 def acc(self,v,mode=34962,bounds=False,norm=False):
  a=np.ascontiguousarray(v)
  if a.dtype.kind=='f' and not np.isfinite(a).all():raise ValueError('nonfinite coordinates')
  ac=dict(bufferView=self.view(a.tobytes(),mode),componentType={'u1':5121,'u2':5123,'u4':5125,'f4':5126,'i1':5120,'i2':5122}[a.dtype.str[1:]],count=len(a),type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
  if norm:ac['normalized']=True
  if bounds:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  self.j['accessors'].append(ac)
  return len(self.j['accessors'])-1
 def material(self,name,color=(255,255,255),jpeg=None,rough=.84,metal=0,twoside=False):
  pbr=dict(baseColorFactor=[*linear(color).tolist(),1.0],metallicFactor=metal,roughnessFactor=rough)
  if jpeg is not None:
   imgs=self.j.setdefault('images',[])
   imgs.append(dict(bufferView=self.view(jpeg),mimeType='image/jpeg'))
   self.j['samplers']=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)]
   self.j.setdefault('textures',[]).append(dict(source=len(imgs)-1,sampler=0))
   pbr['baseColorTexture']=dict(index=len(imgs)-1)
  self.j['materials'].append(dict(name=name,pbrMetallicRoughness=pbr,doubleSided=twoside))
  return len(self.j['materials'])-1
 def mesh(self,name,pos,idx,mat,normals=None,colors=None,uv=None,translate=None,extras=None):
  pos=np.asarray(pos,dtype='<f4')
  if not len(pos) or np.size(idx)==0:return
  assert pos.ndim==2 and pos.shape[1]==3
  ids=np.asarray(idx).ravel()
  assert len(ids)%3==0 and ids.max()<len(pos) and ids.min()>=0
  self.tris+=len(ids)//3
  attr=dict(POSITION=self.acc(pos,bounds=True))
  if normals is not None:
   assert len(normals)==len(pos)
   attr['NORMAL']=self.acc(np.asarray(normals,dtype='<f4'))
  if uv is not None:
   assert len(uv)==len(pos)
   attr['TEXCOORD_0']=self.acc(np.asarray(uv,dtype='<f4'))
  if colors is not None:
   assert len(colors)==len(pos) and colors.shape[1]==4
   attr['COLOR_0']=self.acc(np.asarray(colors,dtype='u1'),norm=True)
  idacc=self.acc(ids.astype('<u2' if len(pos)<65535 else '<u4'),34963)
  node=dict(name=name,mesh=len(self.j['meshes']))
  if translate is not None:node['translation']=list(map(float,translate))
  if extras is not None:node['extras']=extras
  self.j['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,indices=idacc,material=mat)]))
  self.j['scenes'][0]['nodes'].append(len(self.j['nodes']))
  self.j['nodes'].append(node)
 def write(self,dest):
  self.j['buffers']=[dict(byteLength=len(self.bin))]
  a=padded(json.dumps(self.j,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),b' ')
  p=Path(dest)
  p.parent.mkdir(exist_ok=True,parents=True)
  with p.open('wb') as f:
   f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(a)+len(self.bin),len(a),b'JSON'))
   f.write(a);f.write(struct.pack('<I4s',len(self.bin),b'BIN\0'));f.write(self.bin)
  return self.tris

