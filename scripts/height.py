"""Extract a second building height model for areas lacking footprint-level heights."""
from base import *
import rasterio as rio
from parts import segmented
from concurrent.futures import ThreadPoolExecutor
def run():
 d=read('raw/7923866.json')
 fs=[f for f in d['files'] if f['key'] in ('CNBH10m_X103Y31.tif','CNBH10m_X105Y31.tif')]
 with ThreadPoolExecutor(2) as pool:
  list(pool.map(lambda f:segmented((f['key'],f['links']['self'],f['checksum'][4:],f['size']),n=2,step=10485760),fs))
 print('raster data')
 for f in fs:
  with rio.open('raw/'+f['key']) as src:
   print(src.crs,src.bounds,src.nodata)
   a=src.read(1,out_shape=(1600,1500));print(np.percentile(a[a>0],[5,50,85,95,99,100]))
def read_heights(coords):
 heights=np.zeros(len(coords))
 for f in Path('raw').glob('CNBH*.tif'):
  with rio.open(f) as src:
   x,y=pj.Transformer.from_crs(CRS,src.crs,always_xy=True).transform(*coords.T)
   col,row=(~src.transform)*(x,y)
   ok=(col>=0)&(row>=0)&(col<src.width)&(row<src.height)
   if not ok.any():continue
   row=row[ok].astype(int);col=col[ok].astype(int)
   a=src.read(1,window=rio.windows.Window(col.min(),row.min(),np.ptp(col)+1,np.ptp(row)+1))
   values=a[row-row.min(),col-col.min()]
   heights[ok]=np.maximum(np.where((values>=2)&(values<=200),values,0),heights[ok])
 return heights
if __name__=='__main__':run()

