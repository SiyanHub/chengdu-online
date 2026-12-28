"""Sparse signed-wall-distance corrections for four reviewed display masks.

Use only installed triangle geometry and court fields. No mutable GIS cache is
required. The original plant, footpath and road values are never regenerated.
"""
from pathlib import Path
import base64,io,json,struct,zipfile
from PIL import Image
import cv2
import numpy as np
import shapely as s
from rasterio.features import rasterize
from rasterio.transform import Affine
from compact_fields import decode

def field(mask):
 # Same two-by-two reduction and 1 m chamfer distance as courtyards.py.
 n=len(mask)//2
 if not mask.any():return np.full((n,n),255,'u1')
 outside=cv2.distanceTransform(1-mask,cv2.DIST_L2,5)
 inside=cv2.distanceTransform(mask,cv2.DIST_L2,5)
 x=(outside-inside+(mask.astype('f4')-.5))*11+49
 x=np.clip(x,1,255)
 return np.rint(cv2.resize(x,(n,n),interpolation=cv2.INTER_AREA)).astype('u1')

def compact(values):
 # New red distances are strictly positive. Zero means "leave unchanged".
 raw=bytearray();values=bytes(values)
 i=0
 while i<len(values):
  j=i+1
  while j<len(values)and values[j]==values[i]and j<i+255:j+=1
  if j-i>3 or values[i]==0:raw.extend((0,j-i,values[i]))
  else:raw.extend(values[i:j])
  i=j
 return base64.b64encode(raw).decode('ascii')

def signature(rgba):
 h=2166136261
 for i in rgba.tobytes():h=((h^i)*16777619)&0xffffffff
 return h

def ground_samples(k):
 # Numeric ground class palette from surface_model.py. No aerial imagery.
 with zipfile.ZipFile('city/library/ground.zip')as z:
  glb=z.read('ground/'+k+'.glb')
 n=struct.unpack_from('<I',glb,12)[0]
 doc=json.loads(glb[20:20+n])
 assert doc['nodes'][0]['name']=='Ground_'+k
 image=doc['images'][0]
 assert image['mimeType']=='image/jpeg'
 buf=doc['bufferViews'][image['bufferView']]
 start=28+n+buf.get('byteOffset',0)
 with Image.open(io.BytesIO(glb[start:start+buf['byteLength']]))as bitmap:
  assert bitmap.width==bitmap.height and bitmap.width in (2048,4096)
  return np.asarray(bitmap.convert('RGB'))

def ambient(k,alone,others,L,B):
 # The two box filters contribute the ambient term at 2048 cells per tile.
 # Derive the inverse attenuation attributable solely to the removed outline.
 ground=ground_samples(k)
 scale=len(ground)//2048
 def ambient_field(mask):
  # 5 / 2700 = .15 / 81. 93 / 2700 = .31 / 9. Integer weights
  # keep this equivalent to the two box filters, even in the browser.
  kernel=np.full((9,9),5,'f4');kernel[3:6,3:6]+=93
  a=cv2.filter2D(mask.astype('f4'),-1,kernel)
  if scale==2:a=cv2.resize(a,(160,160),interpolation=cv2.INTER_LINEAR)
  return a.astype('f8')
 before=ambient_field(alone|others)
 after=ambient_field(others)
 code=np.floor((before-after)*510/(2700-after)+.5).astype('u1')
 y,x=np.nonzero(code)
 x0,x1=int(x.min()),int(x.max())+1
 y0,y1=int(y.min()),int(y.max())+1
 patch=code[y0:y1,x0:x1]
 Y=B//2*scale+y0;X=L//2*scale+x0;W=x1-x0;H=y1-y0
 assert X>=0 and Y>=0 and X+W<len(ground)and Y+H<len(ground)
 rgb=ground[Y:Y+H,X:X+W]
 dark=patch>=175
 # JPEG decoder rounding is platform-dependent. Check a coarse palette
 # signature instead of shipping original RGB pixels or raw coordinates.
 expected=np.rint(rgb[dark].mean(axis=0)).astype(int).tolist()
 assert len(expected)==3 and dark.sum()>=50
 # Store two bits per local mask cell. The four source rasters and colour
 # maps stay in the installed archives. No other ground is reconstructed.
 sx=x0//scale-6;sy=y0//scale-6
 ex=(x1+scale-1)//scale+6;ey=(y1+scale-1)//scale+6
 assert min(sx,sy)>=0 and max(ex,ey)<=len(alone)
 mask=np.where(others,2,alone)[sy:ey,sx:ex].ravel()
 mask=np.pad(mask,(0,(-len(mask))%4)).reshape(-1,4)
 packed=(mask*np.array([1,4,16,64],'u1')).sum(axis=1).astype('u1')
 capsule=[X,Y,W,H,len(ground),expected,signature(patch),ex-sx,ey-sy,
          x0-sx*scale,y0-sy*scale,base64.b64encode(packed).decode('ascii')]
 return capsule,dict(
   width=W,height=H,bytes=4*W*H,changed=int(np.count_nonzero(patch)))

def correction(k,rows,geometry,j):
 with zipfile.ZipFile('city/library/courts.zip')as z:
  original=decode(z.read('courts/'+k+'.bin'))
 assert original.shape==(2048,2048,3)
 # Mesh coordinates are in metres east and south of the current tile centre.
 ix,P=geometry
 tri=ix.reshape(-1,3)
 xy=P.view('f4')[:,[0,2]].astype('f8')+2048
 first=rows[j-1][0]if j else 0
 src=xy[tri[first:rows[j][0]].reshape(-1)]
 # Keep integer sample centres aligned with the original two-metre texture.
 cx,cy=(np.rint((src.min(0)+src.max(0))/4).astype(int)*2).tolist()
 L,B=cx-80,cy-80
 valid=[r[4]<1.8 and r[7]not in ('roof','water_tower','greenhouse','bridge','ruins','statue')for r in rows]
 idx=np.repeat(np.arange(len(rows)),np.diff([0]+[r[0]for r in rows]))
 faces=xy[tri];lo=faces.min(1);hi=faces.max(1)
 keep=(hi[:,0]>=L)&(hi[:,1]>=B)&(lo[:,0]<L+160)&(lo[:,1]<B+160)&np.array(valid)[idx]
 # Downward caps trace true wall rings including holes, without roof overhangs.
 edge=faces[:,1:]-faces[:,:1]
 keep&=edge[:,0,0]*edge[:,1,1]-edge[:,0,1]*edge[:,1,0]>1.e-9
 area=s.area(s.polygons(faces[keep&(idx==j)])).sum()
 assert abs(area-rows[j][8])<.10,(k,area,rows[j][8])
 def burn(mask,step=1):
  n=160//step
  if not mask.any():return np.zeros((n,n),'u1')
  shape=s.union_all(s.polygons(faces[mask]))
  return rasterize([shape],out_shape=(n,n),transform=Affine(step,0,L,0,step,B),dtype='uint8')
 alone=burn(keep&(idx==j));neighbours=burn(keep&(idx!=j))
 before=field(alone|neighbours)
 after=field(neighbours)
 assert not (after<before).any()
 top=B//2;left=L//2
 # The entire correction must fit in one tile, with spare distance for
 # surrounding structures. Skip protected road clamps and all unexplained
 # differences from the archive.
 y0=max(0,-top);x0=max(0,-left)
 y1=min(80,2048-top);x1=min(80,2048-left)
 region=np.s_[y0:y1,x0:x1]
 y=top+y0;x=left+x0
 red=original[y:top+y1,x:left+x1,0]
 changes=(after[region]>before[region])
 mismatch=changes&(red!=before[region])
 alter=changes&~mismatch
 assert alter.any()
 u,v=np.nonzero(alter)
 y0,y1=int(u.min()),int(u.max())+1
 x0,x1=int(v.min()),int(v.max())+1
 Y=y+y0;X=x+x0;W=x1-x0;H=y1-y0
 assert min(Y,X,2048-Y-H,2048-X-W)>9
 assert W<64 and H<64
 window=np.s_[y0:y1,x0:x1]
 rgba=np.full((H,W,4),255,'u1')
 rgba[:,:,:3]=original[Y:Y+H,X:X+W,:]
 values=np.where(alter,after[region],0)[window]
 active=values>0
 assert np.all(values[active]>rgba[:,:,0][active])
 old=signature(rgba);rgba[:,:,0][active]=values[active]
 info=dict(width=W,height=H,changed=int(alter.sum()),protected=int(mismatch.sum()),
   wallSamples=int((alter&(red<=83)).sum()),bytes=W*H*4,old=old,new=signature(rgba))
 shade,info['ambient']=ambient(k,burn(keep&(idx==j),2),burn(keep&(idx!=j),2),L,B)
 return [[X,Y,W,H,old,info['new'],compact(values)],shade],info

if __name__=='__main__':
 from ghosts_export import geometry,read,STRUCTURES
 with zipfile.ZipFile(STRUCTURES)as z:
  for item in read('selected.json'):
   k=item['key'];name=item['source']['id']
   rows=json.loads(z.read('solid/'+k+'.json'))
   g=geometry(z.read('solid/'+k+'.glb'))
   j=next(i for i,r in enumerate(rows)if r[1]==name)
   patch,info=correction(k,rows,g,j)
   print(k,name,info,[len(p[-1])for p in patch])
