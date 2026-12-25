"""Extract the original 10m raster blocks intersecting the city from public COGs."""
from terrain import *
from parts import chunk,ThreadPoolExecutor
import tifffile,requests,zlib
def download():
 limit=data('borders')[2110264][0].buffer(.002)
 jobs=[];entries=[]
 for k in ['N30E104','N30E103','N31E103','N31E104','N30E102']:
  url=f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{k[:3]}/ESA_WorldCover_10m_2021_v200_{k}_S2RGBNIR.tif'
  path=Path('raw/'+k+'.header')
  if not path.exists():
   r=requests.get(url,headers={'Range':'bytes=0-65535'},timeout=45)
   assert r.status_code==206
   path.write_bytes(r.content)
  with tifffile.TiffFile(path) as ti:
   p=ti.pages[0]
   assert p.tilewidth==p.tilelength==1024 and p.predictor==2 and p.samplesperpixel==4
   size=p.dataoffsets[-1]+p.databytecounts[-1]+4
   e,n=int(k[4:]),1+int(k[1:3])
   for j in range(12):
    row=[]
    for i in range(12):
     x,y=1024*i,1024*j
     roi=s.box(e+x/12000,n-min(y+1024,12000)/12000,e+min(x+1024,12000)/12000,n-y/12000)
     if not roi.intersects(limit):continue
     b=j*12+i
     row.append((p.dataoffsets[b],p.databytecounts[b],x,y))
    for a in range(0,len(row),4):
     items=row[a:a+4];start=items[0][0];end=items[-1][0]+items[-1][1]-1
     jobs.append(('rgb'+k,url,start,end,size))
     entries.append((k,e,n,start,items))
 print('ranges',len(jobs),'MB',sum(t[3]-t[2]+1 for t in jobs)/1e6,flush=True)
 dump('raw/s2_ranges.json',jobs)
 with ThreadPoolExecutor(5) as pool:
  files=list(pool.map(chunk,jobs))
 for k in set(v[0] for v in entries):
  f=Path('raw/S2_'+k+'.tif')
  if f.exists():continue
  with rio.open(f.with_suffix('.tmp'),'w',driver='GTiff',width=12000,height=12000,count=4,dtype='uint16',crs=4326,transform=Affine(1/12000,0,int(k[4:]),0,-1/12000,int(k[1:3])+1),tiled=True,blockxsize=512,blockysize=512,compress='deflate',predictor=2,nodata=0,sparse_ok=True) as dst:
   for file,(key,e,n,start,items) in zip(files,entries):
    if key!=k:continue
    block=file.read_bytes()
    for offset,count,x,y in items:
     buf=zlib.decompress(block[offset-start:offset-start+count])
     a=np.frombuffer(buf,dtype='<u2').reshape(1024,1024,4).cumsum(axis=1,dtype='uint16')
     a=a[:12000-y,:12000-x]
     dst.write(a.transpose(2,0,1),window=rio.windows.Window(x,y,a.shape[1],a.shape[0]))
  f.with_suffix('.tmp').replace(f)
  print('repacked',k,flush=True)
def project():
 # Surface reflectance is converted into a display layer for interactive inspection.
 scale=8
 transform=Affine(scale,0,L,0,-scale,U)
 for channel in range(1,5):
  arr=np.zeros(((U-B)//scale,(R-L)//scale),dtype='u2')
  for f in sorted(Path('raw').glob('S2_*.tif')):
   with rio.open(f) as src:
    warp.reproject(rio.band(src,channel),arr,dst_transform=transform,dst_crs=CRS,resampling=warp.Resampling.bilinear,init_dest_nodata=False,num_threads=3)
  # Retain reflectance as a raster lookup, in units of 1/500. Raw bands remain in raw/.
  np.save(gridfile('s2_'+str(channel)),np.minimum(arr//20,255).astype('u1'))
  print('band',channel,np.percentile(arr[arr>0][::256],[1,25,50,90,99]))
  del arr
if __name__=='__main__':download();project()

