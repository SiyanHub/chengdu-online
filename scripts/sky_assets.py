"""Acquire untouched CC0 panoramas as sky/lighting assets. Never bake photos into geometry."""
from fetch import *
import shutil
assets={'day':'kloppenheim_05_puresky','gold':'evening_road_01_puresky','night':'industrial_sunset_02_puresky','haze':'kloppenheim_06_puresky'}
root=P('city/v2/sky')
root.mkdir(parents=True,exist_ok=True)
def load(pair):
 k,name=pair
 r=requests.get('https://api.polyhaven.com/files/'+name,headers={'User-Agent':'Chengdu-Online/2.0 (local educational 3D viewer, research)'},timeout=38)
 r.raise_for_status();meta=r.json()['hdri']['2k']['hdr']
 fn=name+'_2k.hdr'
 get(fn,meta['url'],meta['md5'],meta['size'])
 with open(P('raw')/fn,'rb') as f:
  assert f.readline().startswith(b'#?')
 shutil.copyfile(P('raw')/fn,root/(k+'.hdr'))
 return dict(id=name,phase=k,licence='CC0 1.0',source='https://polyhaven.com/a/'+name,**meta)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  result=list(pool.map(load,assets.items()))
 (root/'sources.json').write_text(json.dumps(result,indent=2),encoding='utf8')
