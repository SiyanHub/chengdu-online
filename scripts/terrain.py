from base import *
import rasterio as rio
from rasterio import warp,features
from affine import Affine
from scipy import ndimage as nd
# North-up raster with a vertex at every grid point incl. the origin, 32 m spacing.
STEP=32
L,R,B,U=-110592,86016,-69632,90112
W=(R-L)//STEP+1
D=(U-B)//STEP+1
TRANS=Affine(STEP,0,L-STEP/2,0,-STEP,U+STEP/2)
def gridfile(name):return 'cache/'+name+'.npy'
def raster(name):return np.load(gridfile(name),mmap_mode='r')
def podium(h):
 # The DSM still has an isolated depression beneath the shared IFS podium.
 # Use the median of a surrounding annulus as the block's common foundation level.
 cy,cx=(U+256)//STEP,(1472-L)//STEP
 roi=h[cy-12:cy+13,cx-12:cx+13]
 r=np.hypot(*np.mgrid[-12:13,-12:13])*STEP
 floor=float(np.median(roi[(r>=200)&(r<=270)]))
 alpha=np.clip((r-181)/125,0,1);alpha=alpha*alpha*(3-2*alpha)
 dump('checks/foundation.json',dict(east=1472,north=-256,oldCenter_m=float(roi[12,12]),localMedian_m=floor,flatRadius_m=181,blendEnd_m=306),True)
 roi[:]=floor+(roi-floor)*alpha
def sample(grid,x,y):
 # Interpolate the same triangles as those in the detail ground meshes.
 x=np.clip((np.asarray(x,dtype=np.float64)-L)/STEP,0,W-1.001)
 y=np.clip((U-np.asarray(y,dtype=np.float64))/STEP,0,D-1.001)
 ix=x.astype('i4');iy=y.astype('i4');fx=x-ix;fy=y-iy
 a=grid[iy,ix];b=grid[iy,ix+1];c=grid[iy+1,ix];d=grid[iy+1,ix+1]
 return np.where(fx+fy<=1,a+(b-a)*fx+(c-a)*fy,d+(c-d)*(1-fx)+(b-d)*(1-fy))
def setup():
 limit,ds=bounds()
 raw=np.full((D,W),np.nan,dtype='f4')
 for f in sorted(Path('raw').glob('N*.tif')):
  with rio.open(f) as src:
   print(f,src.width,src.height,src.crs,src.bounds,flush=True)
   warp.reproject(rio.band(src,1),raw,dst_transform=TRANS,dst_crs=CRS,init_dest_nodata=False,resampling=warp.Resampling.bilinear,num_threads=4)
 mask=features.geometry_mask([limit],out_shape=raw.shape,transform=TRANS,invert=True,all_touched=True)
 void=~np.isfinite(raw)
 print('no data',void.sum(),'within',void[mask].sum(),'cells',mask.sum(),flush=True)
 assert not np.any(void[mask]),'incomplete DEM'
 # Outside the city only. Fill nearest valid grid point to let filters run at raster edges.
 if void.any():
  raw[void]=raw[tuple(q[void] for q in nd.distance_transform_edt(void,return_distances=False,return_indices=True))]
 np.save(gridfile('raw'),raw)
 np.save(gridfile('mask'),mask)
 land=np.zeros((D,W),dtype='u1')
 with rio.open('raw/WorldCover.tif') as src:
  warp.reproject(rio.band(src,1),land,dst_transform=TRANS,dst_crs=CRS,resampling=warp.Resampling.nearest,num_threads=4)
 print('land classes',np.unique(land[mask],return_counts=True))
 np.save(gridfile('class'),land)
 # Avoid replicating DSM rooftops as terrain slopes then putting the mesh buildings on top of them.
 # Ground envelope smoothed most inside built-up low relief areas, negligible in the mountains.
 built=nd.gaussian_filter((land==50).astype('f4'),2.4)
 relief=nd.maximum_filter(raw,7)-nd.minimum_filter(raw,7)
 built=np.minimum(1,built*3.2)*np.clip((90-relief)/40.,0,1)
 low=nd.grey_opening(raw,size=(7,7))
 est=nd.gaussian_filter(low,2.45)
 h=nd.gaussian_filter(raw,.62)*(1-built)+np.minimum(raw,est)*built
 h=nd.gaussian_filter(h,.44).astype('f4')
 podium(h)
 np.save(gridfile('h'),h-H)
 print('ground at Tianfu',sample(h,0,0),sample(raw,0,0),flush=True)
 def span(a):return [float(a[mask].min()),float(a[mask].max())]
 dump('checks/grid.json',dict(rawDSM=span(raw),approxGround=span(h),cityGridSamples=int(mask.sum()),nodataInside=int(void[mask].sum()),step=STEP,areaLandCells=Counter(map(int,land[mask][::50]))),True)
 with rio.open('city/Chengdu_ground.tif','w',driver='GTiff',height=D,width=W,count=1,dtype='float32',crs=CRS,transform=TRANS,nodata=-9999.,compress='deflate',predictor=3,tiled=True) as dst:
  dst.write(np.where(mask,h,-9999.).astype('f4'),1)
  dst.update_tags(source='Modified Copernicus DEM GLO-30, elevation in m, EGM2008. Smoothed surface estimate.')
 print('done',flush=True)
if __name__=='__main__':setup()

