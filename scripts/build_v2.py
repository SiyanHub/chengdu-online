"""V2 pickable city. Keep old height and source in each changed record and retain conflicts separately."""
from mesh import *
import mesh
from architecture import design,RES
from stock import stock,bases
dest=BAKE/'solid'
review=BAKE/'review'
def init2():
 mesh.h=raster('h')
def make(key):
 i,j=map(int,key.split('_'))
 rows,parked,changes,totals,excluded=stock(key)
 profile=design(key,rows)
 v,idx,n,colors,uv,meta,sources,cen=mesh.extrude(i,j,rows,profile)
 orig=read('city/buildings/'+key+'.json')
 wanted=[r for r in orig if r[1] not in excluded]
 added=[r[1] for flag,r in bases().get(key,{}).values() if flag]
 assert len(meta)==len(wanted)+len(added) and [r[1] for r in meta]==[r[1] for r in wanted]+added,key
 for row in meta:
  if row[1] in changes:row.extend([None,changes[row[1]]])
 mask=[r[1] not in excluded for r in orig]
 tone=np.fromfile('city/roof/'+key+'.bin','u1').reshape(-1,4)
 assert len(tone)==len(orig)
 tone=tone[mask]
 if added:tone=np.vstack([tone,np.zeros((len(added),4),'u1')])
 tone.tofile(dest/(key+'.tint'))
 if len(rows)!=len(meta):
  lut={r[1]:k for k,r in enumerate(rows)};keep=[lut[t[1]] for t in meta]
 else:keep=slice(None)
 modes=profile['attrs'][keep]
 features=np.column_stack((modes,profile['levels'][keep],np.rint(50*profile['rise'][keep]))).clip(0,255).astype('u1')
 assert len(features)==len(meta)
 writer=GLB({'tile':key,'units':'m','index':key+'.json','version':2,'geometry':'Source-aligned volume and inferred roofs. Corrected heights carry baseline values in JSON index 15.'})
 mat=writer.material('Buildings | roof and envelope',rough=.7)
 writer.mesh('Buildings_'+key,v,idx,mat,normals=n,colors=colors,uv=uv,translate=[i*T,0,-j*T])
 count=writer.write(dest/(key+'.glb'))
 dump(dest/(key+'.json'),meta)
 features.tofile(dest/(key+'.bin'))
 profile['forms'][keep].tofile(dest/(key+'.form'))
 dump(dest/(key+'.facts.json'),profile['facts'])
 pending=0
 if parked:
  q,ix,m,c,st,info,sc,ce=mesh.extrude(i,j,parked)
  for row in info:row.extend([None,None,excluded[row[1]]])
  obj=GLB(dict(tile=key,units='m',status='Separated candidates. Not part of the visible model.'))
  mat=obj.material('Review · excluded footprint',color=(229,92,117),twoside=True)
  obj.mesh('Review_'+key,q,ix,mat,normals=m,translate=[i*T,0,-j*T])
  obj.write(review/(key+'.glb'));dump(review/(key+'.json'),info)
  pending=len(info)
 assert len(orig)+len(added)==len(meta)+pending
 housing=sum(1 for a in meta if not a[12] and a[7] in RES)
 direct=sum(1 for a in meta if not a[12] and a[7] in RES and a[1][0]!='c')
 return [key,len(meta),count,dict(Counter(map(int,features[:,0]))),dict(Counter(map(int,features[:,2]))),len(profile['facts']),len(changes),dict(sources),pending,housing,direct]
def stats(graph):
 stats=dict(tiles=len(graph),entries=sum(v[0] for v in graph.values()),triangles=sum(v[1] for v in graph.values()),families=Counter(),pitches=Counter(),linked=sum(v[4] for v in graph.values()),sources=Counter(),changed=0,parked=0,housing=0,direct=0)
 for v in graph.values():
  for cat,n in v[2].items():stats['families'][str(cat)]+=n
  for cat,n in v[3].items():stats['pitches'][str(cat)]+=n
  if len(v)<10:continue
  stats['changed']+=v[5];stats['sources'].update(v[6]);stats['parked']+=v[7];stats['housing']+=v[8];stats['direct']+=v[9]
 print(stats)
 dump('checks/v2/geometry.json',stats,True)
 dump(BAKE/'summary.json',stats)
def run():
 dest.mkdir(exist_ok=True,parents=True);review.mkdir(exist_ok=True,parents=True)
 keys=[r.stem for r in Path('city/buildings').glob('*.json')]
 keys.sort(key=lambda k:sum(int(n)**2 for n in k.split('_')))
 if 'trial' in sys.argv:keys=['0_0','1_0','0_-2','0_-1','1_-1','-11_6','4_2','-1_0','0_1','-1_1']
 elif 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 graph={};start=now()
 if Path('city/v2/geometry.json').is_file():graph=read('city/v2/geometry.json')
 with ProcessPoolExecutor(5,initializer=init2) as p:
  for i,k in enumerate(p.map(make,keys,chunksize=2)):
   graph[k[0]]=k[1:]
   if i%60==0 or len(keys)<15:print(i,k[:3],k[4],round(now()-start,2),flush=True)
 dump(BAKE/'geometry.json',graph);stats(graph)
if __name__=='__main__':run()
