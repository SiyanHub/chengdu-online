"""Read the final mesh back from disk. Report training-point residuals only.
They are pixel residuals of hand observations with fitted intrinsics/extrinsics,
not position accuracy in Chengdu, or a test on independent imagery.
"""
import json
from ifs_bundle import *
from ifs_mall import place,PLAZA
from inspect_city import glb
from scipy.spatial import cKDTree
from pathlib import Path
def check():
 t=fit3()
 model=place()
 item,V,F,_=glb('city/v2/places/ifsmall.glb')[0]
 loc=V.astype('f8')+np.array(item['translation'])
 xyz=np.c_[np.stack(model.local(loc[:,0],-loc[:,2]),axis=-1),loc[:,1]-model.elev-PLAZA]
 out=[]
 k=0
 for a,name in item['extras']['sections']:
  if name.startswith('外凸店面'):
   pts=xyz[F[k:a]]
   # Largest four-sided top surface (two triangles) of each light box.
   tri=pts[(np.ptp(pts[:,:,2],axis=1)<.001)&(pts[:,0,2]>5)]
   areas=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,2]*.5
   roof=np.unique(tri[np.argsort(areas)[-2:]].reshape(-1,3),axis=0)
   assert len(roof)==4
   dist,idx=cKDTree(roof).query(roofcorners(t)[len(out)])
   assert len(set(idx))==4 and dist.max()<.23
   out.append(roof[idx])
  k=a
 assert len(out)==4
 res=[]
 for i,img in enumerate(observations()[0]):
  projected=project(projection(t,i),np.stack(out))
  err=np.linalg.norm(projected-img,axis=2)
  res.append(dict(median=round(float(np.median(err)),2),worst=round(float(err.max()),2),RMS=round(float((np.mean(err**2))**.5),2)))
 result=dict(domain='In-sample pixel residuals of selected roof corners. These are NOT mapping accuracy.',cameraFit=details(t),mesh=res,localXYZ=np.stack(out).round(4).tolist(),triangles=len(F))
 Path('checks/v2/ifs.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 print(res)
if __name__=='__main__':check()
