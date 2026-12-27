"""Second pass of reversible, survey-independent city detail models."""
from skyline_base import *
from skyline_more_source import TX,JY,CHECKS,read_extra,save_extra

RANGES={TX:2840,JY:1860}
DATA.update(read_extra('source.json')['sites'])

def ref(name):
 return [name,*DATA[name]['centre'],RANGES[name]]

def build_extra(name,compile_nodes):
 doc=GLB(dict(reference=ref(name),audit='research/skyline_more.md',
              measurement='Project or estimated heights. No field survey.'))
 compile_nodes(doc)
 scratch=CHECKS/(name+'.glb')
 triangles=doc.write(scratch)
 header=load_glb(scratch)
 assert len(header['nodes'])==len(header['meshes'])
 assert triangles<140000,(name,triangles)
 out=ASSET/(name+'.glb')
 scratch.replace(out)
 print(name,triangles,'triangles',out.stat().st_size,'bytes',len(header['nodes']),'nodes')
