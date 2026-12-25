"""Profile surviving cut candidates at the scale of each piece, not their union."""
from stock import *
from concurrent.futures import ProcessPoolExecutor
import sys
def work(key):
 cells=cuts().get(key,{})
 r0,r1=road_cuts(key),span_cuts(key)
 cut={**cells,**r0,**r1}
 if not len(cut):return []
 rows=stock(key,fine=False)[0]
 output=[]
 for g,oid,name,h,b,src,f,k,xy,t in rows:
  if oid not in cut or oid in manual() or not oid.startswith('c')or b or t.get('_frame'):continue
  loss=cut[oid][1]
  gg=s.get_parts(g)
  for p in gg:
   if p.geom_type!='Polygon' or p.is_empty:continue
   V=s.maximum_inscribed_circle(p,tolerance=.124).length*2
   output.append([key,oid,k,h,float(p.area),float(g.area),float(loss),V,len(gg),'span' if oid in r1 else 'road' if oid in r0 else 'other'])
 return output
def main():
 keys=list(read('city/v2/geometry.json'))
 result=[]
 if 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 with ProcessPoolExecutor(5) as pool:
  for i,a in enumerate(pool.map(work,keys,chunksize=6)):
   result.extend(a)
   if i%175==0:print(i,len(result),flush=True)
 save('fracture_census',result)
 R=np.array([a[3:9] for a in result])
 H,S,A,B,W,C=R.T
 for c in ['road','span','other']:
  m=np.array([a[-1]==c for a in result])
  print(c,'total',int(m.sum()),'separate',int((m&(C>1)).sum()),'gt6',int(((H>W*6)&m).sum()),'gt4 w <5',int(((H>W*4)&m&(W<5)).sum()),'cut in half',int((m&(B>.5)).sum()))
if __name__=='__main__':main()