"""Dry-land check for rendered water. The source rasters, mapped rivers,
wetland polygons and road/bridge geometry remain unmodified.

Water defined by a river line, a lake or river polygon is never demoted.
Inside building outlines give it precedence over a conflicting building.
Unmapped pixels must clear the building mask. A dry strip between mapped
water and waterfront buildings is favoured when uncorroborated.
A small detached pool not next to a building is not culled by its area.
"""
import cv2
import numpy as np
from pathlib import Path
from rasterio import features
from base import T,dump
from sino_register import SINO,regrid
from affine import Affine
STATS=Path('cache/water_metrics')
def raster(items,tr,n):
 if not items:return np.zeros((n,n),'u1')
 return features.rasterize(items,out_shape=(n,n),transform=tr,dtype='u1',default_value=1)
def rs(a,n,mode=cv2.INTER_NEAREST):
 return a if len(a)==n else cv2.resize(a,(n,n),interpolation=mode)
def near(z,r,step):
 size=max(1,round(r/step))*2+1
 return cv2.dilate(z,np.ones((size,size),'u1'))
def restore_bank(k,use,tr,zones,lines,fp,coarse,green,pair,from_jl):
 n=len(use);e=min(n,2048);step=T/e
 t=Affine(step,0,tr.c,0,-step,tr.f)
 mask=raster(fp,t,e)
 wet=(use==5).astype('u1')
 kmult=(T/n)**2
 report={'step':step,'before_m2':int(cv2.countNonZero(wet)*kmult),'after_m2':0,
         'removed_m2':0,'mappedLoss_m2':0,'onFootprint_m2':0,'leftOnFootprint_m2':0}
 def end():
  STATS.mkdir(parents=True,exist_ok=True)
  dump(STATS/(k+'.json'),report)
  return mask
 if not report['before_m2'] or not fp or n<1024:
  report['after_m2']=report['before_m2'];return end()
 shapes=[g for g,v in zones if v==5]+[g for g,v in lines if v==5]
 # Match exact vector rasterization at the same resolution as use.
 v=raster(shapes,tr,n)
 untrusted=wet & (1-v)
 if not untrusted.any():
  report['after_m2']=report['before_m2'];return end()
 core=rs(mask,n)
 report['onFootprint_m2']=int(cv2.countNonZero(untrusted&core)*kmult)
 report['trusted_m2']=int(cv2.countNonZero(wet&v)*kmult)
 coastal=near(rs(v,e),28.,step)
 street=near(mask,16.9,step)
 tight=near(mask,3.36,step)
 maybe=rs((coastal&street)|tight,n)&untrusted
 # Compare water on both products at approximately 2 m before changing any
 # contiguous area outside the footprints. Unmapped green courtyards can
 # include real ponds, so avoid size-only and colour-only tests.
 remove=core & untrusted
 if cv2.countNonZero(maybe):
  corroborated=(rs((coarse==80).astype('u1'),e)!=0).astype('u1')
  if from_jl and SINO.is_file():
   sino=regrid(*pair,e)
   corroborated|=near((sino==9).astype('u1'),4.8,step)
  # In a narrow margin directly outside a mapped bank, require a second
  # observation or room between mapped shore and built-up area.
  test=maybe & rs(1-corroborated,n)
  remove|=test
  path=near(rs(v,e),15.,step)&near(mask,42.,step)
  remove|=untrusted&rs(path&(1-corroborated),n)
  # At very close range, a coarse 8 m classification overlapping a real
  # shoreline is a weak confirmation, so mapped geometry governs.
  remove|=untrusted&rs(near(rs(v,e),7.4,step)&street,n)
  # A classified inland sliver separated from the mapped channel by a path
  # or road is usually a tower shadow. On a developed bank discard those
  # slivers, unless both fine products indicate water beyond the bank.
  developed=near(mask,47.3,step)
  walkway=near(rs(np.isin(use,(10,15,16)).astype('u1'),e),12.1,step)
  margin=near(rs(v,e),22.,step) & developed & walkway
  if from_jl and SINO.is_file():margin&=1-near((sino==9).astype('u1'),2.3,step)
  else:margin&=1-corroborated
  remove|=untrusted&rs(margin,n)
 # Draw shading material for recovered ground, retaining vegetation evidence.
 if remove.any():
  g=rs(green,n,cv2.INTER_LINEAR)
  repl=np.where(g[remove!=0]>.337,2,4)
  use[remove!=0]=repl
 report['removed_m2']=int(cv2.countNonZero(remove)*kmult)
 report['after_m2']=report['before_m2']-report['removed_m2']
 report['leftOnFootprint_m2']=int(cv2.countNonZero((untrusted-remove)&core)*kmult)
 report['mappedLoss_m2']=int(cv2.countNonZero(remove&v)*kmult)
 assert report['mappedLoss_m2']==0 and report['leftOnFootprint_m2']==0
 return end()
