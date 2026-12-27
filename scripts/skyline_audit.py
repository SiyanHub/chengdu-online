"""Static source, datum, mask and glTF tests for the tower overlays."""
import hashlib,subprocess,zipfile,collections
from skyline_scan import SOLID,record,places
from skyline_base import *
from skyline_shawan import geometry,TWINS,WEST
from skyline_oppo import IDS,MAIN
from skyline_shimao import TOWER,SITE
KST=r"""
const validator=require('gltf-validator'),fs=require('fs')
validator.validateBytes(new Uint8Array(fs.readFileSync(process.argv[1])),{maxIssues:8})
 .then(d=>process.stdout.write(JSON.stringify(d.issues)))
 .catch(e=>{console.error(e);process.exit(1)})
"""
def check_asset(file,source,city,seen,masked):
 doc=load_glb(file)
 assert len(doc['nodes'])==len(doc['meshes'])
 validation=json.loads(subprocess.check_output(['node','-e',KST,file.as_posix()]))
 assert validation['numErrors']==validation['numWarnings']==0,validation
 result=dict(file=file.name,bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
  reference=doc['extras']['reference'],triangles=0,nodes=[],validation=validation)
 key=source['key']
 data={a[1]:record(key,a)for a in json.loads(city.read(f'solid/{key}.json'))}
 shapes=[]
 for q in doc['nodes']:
  extra=q['extras'];o=extra['oid'];target=extra['extent'];ids=extra['replaces']
  assert o not in seen and extra['key']==key and extra['links']
  assert ids and not set(ids).intersection(masked)
  seen.add(o);masked.update(ids)
  old=[data[k]for k in ids]
  assert all(all(v==source['blocks'][r['oid']][k]for k,v in r.items())for r in old)
  g=sh.union_all([sh.from_wkt(source['blocks'][i]['outline'])for i in ids])
  assert len(sh.get_parts(g))==1 and g.is_valid and abs(g.area-extra['area'])<.011
  assert max((g.intersection(g2).area for g2 in shapes),default=0.)<.011
  shapes.append(g)
  e,h,s=q['translation'];assert g.centroid.distance(Point(e,-s))<.001
  tris=0;bounds=[]
  for part in doc['meshes'][q['mesh']]['primitives']:
   assert '_LUMEN'in part['attributes']
   tris+=doc['accessors'][part['indices']]['count']//3
   bounds.append(doc['accessors'][part['attributes']['POSITION']]['max'][1])
  assert tris==extra['sections'][-1][0]
  assert abs(max(bounds)-target)<1.e-3
  result['triangles']+=tris
  result['nodes'].append(dict(oid=o,title=q['name'],old=old,source=extra['source'],basis=extra['basis'],
    top_m=target,meshTop_m=round(max(bounds),5),surveyed=False,siteBase_m=h,area_m2=extra['area'],triangles=tris))
 return result
def main():
 _,old_masks,_=places()
 seen=set();masked=set(old_masks)
 assets={}
 with zipfile.ZipFile(SOLID)as city:
  for name in REFS:
   assets[name]=check_asset(ASSET/(name+'.glb'),DATA[name],city,seen,masked)
 shapes=sh.union_all([shape(OPPO,i)for i in IDS])
 envelope=shape(OPPO,MAIN,True)
 assert shapes.symmetric_difference(envelope).area<.002
 assert shape(SHIMAO,SITE,True).contains(shape(SHIMAO,TOWER))
 edges,angle,mid,base=geometry()
 assert all(shape(SHAWAN,'w889116395',True).covers(shape(SHAWAN,t))for t in TWINS)
 totals=dict(files=len(assets),nodes=len(seen),masks=len(masked)-len(old_masks),
     triangles=sum(q['triangles']for q in assets.values()),bytes=sum(q['bytes']for q in assets.values()))
 assert totals['nodes']==8 and totals['masks']==14
 report=dict(totals=totals,assets=assets,
  oppoMaskDifference_m2=shapes.symmetric_difference(envelope).area,shawanBase_m=base,shawanCombinedArea_m2=edges.area,
  shawanBridge=dict(axis_deg=math.degrees(angle),midpoint=mid.tolist(),gap_m=shape(SHAWAN,TWINS[0]).distance(shape(SHAWAN,TWINS[1]))))
 write('assets.json',report)
 print(totals)
if __name__=='__main__':main()
