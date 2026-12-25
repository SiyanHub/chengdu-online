"""Untouched, local CC0 material assets for use in the viewer."""
from fetch import *
import shutil
jobs={
 'concrete_pavement_03':{'Diffuse':'walk','nor_gl':'walkN'},
 'concrete_tiles_02':{'Diffuse':'slab'},
 'clean_asphalt':{'Diffuse':'road','nor_gl':'roadN'},
 'aerial_grass_rock':{'Diffuse':'field'},
 'red_brick_03':{'Diffuse':'brick'},
 'roof_tiles_14':{'Diffuse':'tile'},
 'tree_small_02':{'leaves_diff':'leaf','leaves_alpha':'leafA','Diffuse':'trunk'}
}
root=P('city/v2/material')
def one(item):
 asset,targets=item
 p=P('cache')/('ph_'+asset+'.json')
 if not p.exists():
  r=requests.get('https://api.polyhaven.com/files/'+asset,headers={'User-Agent':'Chengdu-Online/2.0 (local educational 3D viewer, research)'},timeout=40)
  r.raise_for_status();p.write_bytes(r.content)
 meta=json.loads(p.read_bytes())
 out=[]
 for sub,name in targets.items():
  fmt='jpg'
  sel=meta[sub]['1k']
  if fmt not in sel:fmt='png'
  ref=sel[fmt];fn=ref['url'].split('/')[-1]
  get(fn,ref['url'],ref['md5'],ref['size'])
  target=name+'.'+fmt
  shutil.copyfile(P('raw')/fn,root/target)
  out.append(dict(id=asset,kind=sub,file=target,site='https://polyhaven.com/a/'+asset,licence='CC0',**ref))
 return out
if __name__=='__main__':
 root.mkdir(exist_ok=True,parents=True)
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  rows=[x for v in pool.map(one,jobs.items()) for x in v]
 (root/'sources.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 print(len(rows))
