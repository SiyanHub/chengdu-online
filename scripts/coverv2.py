"""Classification fusion. Use no rendered map screenshots in the terrain.
Blue channel in controls is street light, red water, green vegetation/arable.
"""
from sino_register import *
from functools import lru_cache

def sample_channels(key,jl,n):
 result=np.zeros((n,n),'u1')
 countJ=0;countS=0
 if SINO.is_file() and not (jl is not None and len(jl)>2 and np.all(jl)):
  i,j=map(int,key.split('_'))
  offset=correction(key)
  if offset is not None:
   L=LABELS[regrid(i,j,min(n,2048),offset)]
   if len(L)!=n:L=cv2.resize(L,(n,n),interpolation=cv2.INTER_NEAREST)
   result=L
 if jl is not None and len(jl)>2:
  m=jl if len(jl)==n else cv2.resize(jl,(n,n),interpolation=cv2.INTER_NEAREST)
  cv2.copyTo(m,m,result);countJ=int(cv2.countNonZero(m))
 countS=int(cv2.countNonZero(result))-countJ
 log=Path('cache/palette');log.mkdir(exist_ok=True,parents=True)
 dump(log/(key+'.json'),[n,countJ,countS,n*n-countJ-countS])
 return result
def correction(key):return (0,0)

def classify(key,coarse,jl,n):
 use=cv2.resize(coarse,(n,n),interpolation=cv2.INTER_NEAREST)
 fine=sample_channels(key,jl,n)
 cv2.copyTo(fine,fine,use)
 return use,(fine==0)
def cover_fields(k,i,j,n,fallback,use,sl,albedo,veg,soil,h):
 """Keep fine boundaries. Avoid rectangular jumps in poorly resolved classes.
 A green channel of 0.56 means natural cover and 1.0 means fields."""
 sz=T/n
 mask=np.zeros(256,'u1');mask[[1,2,8,12]]=[146,149,255,144]
 plant=mask[use]
 loose=fallback&np.isin(use,(1,2,3,4,6,8,14))
 if loose.any():
  mix=cv2.GaussianBlur(plant,(0,0),max(4.6/sz,.58))
  plant[loose]=mix[loose]
  # Angular seams in an 8/10 m classification are not parcel boundaries.
  soft=cv2.GaussianBlur(albedo,(0,0),max(4.8/sz,.61))
  albedo[loose]=soft[loose];del soft
 green=cv2.resize(veg,(n,n),interpolation=cv2.INTER_LINEAR)
 exposed=np.isin(use,(4,6)) & (green>.58)
 if exposed.any():
  # Sealed labels beside strong green returns often contain gardens,
  # particularly in the lower resolution fallback.
  a=np.clip((green-.56)*1.59,0,.58)
  for c,v in enumerate([103,116,85]):
   b=albedo[:,:,c];b[exposed]=(b[exposed]+a[exposed]*(v-b[exposed].astype('f4'))).astype('u1')
  plant[exposed]=(a[exposed]*136).astype('u1')
  del a
 del green
 # Remove improbable isolated water classifications smaller than about 20 m²
 # upstream, leaving OSM water boundaries unchanged.
 lo,bo,ri,up=rect(i,j)
 elev=h[(U-up)//STEP:(U-bo)//STEP+1,(lo-L)//STEP:(ri-L)//STEP+1]
 if elev.max()>1380:
  dz,dx=np.gradient(elev,STEP)
  slope=np.hypot(dz,dx)
  rock=np.clip((elev-2410.)/1500.+(slope-.25)*.61,0,1)
  vals=np.clip(.81+.15*slope+.16*np.sin(elev*.015),.63,1.13)
  light=cv2.resize(vals,(n,n))
  rocky=cv2.resize(rock,(n,n))*np.minimum(1.,np.clip(.94-(cv2.resize(veg,(n,n))-.13)*1.47,.07,1.))
  rocky[(use==14)|(use==5)]=0
  for c,v in enumerate([145,138,129]):
   src=albedo[:,:,c]
   src[:]=np.clip(src+(v*light-src)*rocky,0,255).astype('u1')
  plant[:]=(plant*(1.-rocky)).astype('u1')
 return plant
def pond_filter(use,n):
 w=use==5
 if not w.any() or n<1024:return
 # These are pure classifier labels only. Do not erode vector water features.
 if T/n<=2:
  z=w.astype('u1')
  v=cv2.boxFilter(z,cv2.CV_32F,(5,5))
  bad=w&(cv2.dilate(v,np.ones((3,3),'u1'))<.27)
  if bad.any():use[bad]=2
