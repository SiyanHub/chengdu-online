"""Prepare a reversible preview. --install publishes the approved module only."""
from pathlib import Path
import argparse,json,struct,zipfile
import numpy as np
from ghosts_field import correction

OUT=Path('checks/ghosts')
STRUCTURES=Path('city/library/solid.zip')
def read(name):return json.loads((OUT/name).read_text(encoding='utf8'))

def geometry(raw):
 magic,version,total,length,t=struct.unpack_from('<4sIIII',raw)
 assert magic==b'glTF'and version==2 and total==len(raw)and t==0x4e4f534a
 doc=json.loads(raw[20:20+length])
 primitive=doc['meshes'][doc['nodes'][0]['mesh']]['primitives'][0]
 def acc(slot,points=False):
  a=doc['accessors'][slot];b=doc['bufferViews'][a['bufferView']]
  offset=28+length+b.get('byteOffset',0)+a.get('byteOffset',0)
  assert 'byteStride'not in b
  if points:
   assert a['componentType']==5126 and a['type']=='VEC3'
   return np.frombuffer(raw,dtype='<u4',count=a['count']*3,offset=offset).reshape(-1,3)
  return np.frombuffer(raw,dtype={5125:'<u4',5123:'<u2'}[a['componentType']],count=a['count'],offset=offset)
 return acc(primitive['indices']),acc(primitive['attributes']['POSITION'],True)

def canonical(item):
 if isinstance(item,list):return list(map(canonical,item))
 if isinstance(item,float)and item.is_integer():return int(item)
 return item

def guard(rows,geometry,claim):
 src=claim['id'];ix,P=geometry
 j,=[i for i,r in enumerate(rows)if r[1]==src]
 row=rows[j];first=rows[j-1][0]if j else 0
 assert not row[4]and not row[12]and row[5]==claim['code'] and row[7]==claim['kind']
 assert abs(row[8]-claim['size'])<.011 and abs(row[3]-claim['h'])<.011
 if src.startswith('c'):
  assert not row[2]and not row[6]and row[7]=='cbResidential'and row[5]in ('cb','blend')
  assert row[3]>=12 and claim['roof']<=5 and claim['independent']<=.08
 else:
  assert src[:1]in ('w','r')and row[7]in ('yes','apartments','residential')
  assert claim['roof']>=83 and claim['residential']>=.30
 text=json.dumps(canonical([first,row]),separators=(',',':'),allow_nan=False,ensure_ascii=False)
 h=2166136261
 for char in np.frombuffer(text.encode('utf-16-le'),dtype='<u2'):
  h=((h^int(char))*16777619)&0xffffffff
 assert 0<=first<row[0]<=len(ix)//3
 for index in ix[3*first:3*row[0]]:
  for value in (index,*P[index]):h=((h^int(value))*16777619)&0xffffffff
 return [src,j,h]

def export(install=False):
 chosen=read('selected.json')
 assert read('report.json')['unique']==len(chosen)
 records=[];all_ids=[];patches={}
 with zipfile.ZipFile(STRUCTURES)as z:
  for claim in chosen:
   k=claim['key'];prefix='solid/'+k
   rows=json.loads(z.read(prefix+'.json'));g=geometry(z.read(prefix+'.glb'))
   assert len(g[0])==rows[-1][0]*3
   a=guard(rows,g,claim['source']);b=guard(rows,g,claim['target'])
   all_ids.extend([a[0],b[0]])
   patch,patches[a[0]]=correction(k,rows,g,a[1])
   records.append([k,len(rows),a,b,patch])
 assert len(set(all_ids))==len(all_ids)
 # A source ID cannot also address a different tile, even if a future
 # archive revision reuses its numeric suffix.
 counts=dict.fromkeys(all_ids,0)
 with zipfile.ZipFile(STRUCTURES)as z:
  for p in z.namelist():
   if p.startswith('solid/')and p.endswith('.json'):
    for r in json.loads(z.read(p)):
     if r[1]in counts:counts[r[1]]+=1
 assert set(counts.values())<={1}
 tpl=Path(__file__).with_name('ghosts_runtime.mjs').read_text(encoding='utf8')
 assert tpl.count('/*PROPOSALS*/ []')==1
 build=tpl.replace('/*PROPOSALS*/ []',json.dumps(records,separators=(',',':')))
 (OUT/'ghosts.mjs').write_text(build,encoding='utf8',newline='\n')
 (OUT/'fields.json').write_text(json.dumps(patches,indent=1)+'\n',encoding='utf8')
 if install:
  allowed={('c672276','w1352577583'),('c504413','w1357138780'),
           ('c1614184','w1588214169'),('c3450687','w1354148249')}
  assert {(a[0],b[0])for k,n,a,b,_ in records}==allowed
  target=Path('viewer/next/ghosts.mjs')
  target.write_text(build,encoding='utf8',newline='\n')
 print(len(records),'guarded proposals',len(build.encode('utf8')),'bytes')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--install',action='store_true')
 export(parser.parse_args().install)
