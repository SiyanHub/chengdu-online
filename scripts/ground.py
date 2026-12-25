from terrain import *
from roads import load_lines
from glb import GLB,linear
from PIL import Image, ImageDraw, ImageFilter
import io,sys
# The mesh contains cartographic textures derived from numeric land-cover classes and OSM features.
def jpg(im,quality=90):
 b=io.BytesIO();im.save(b,format='JPEG',quality=quality,subsampling=0);return b.getvalue()
def landgrid():
 # Reproject the single landcover raster once at 8m. Memory mapped afterwards.
 path=gridfile('cover8')
 if Path(path).exists():return
 a=np.lib.format.open_memmap(path,mode='w+',shape=((U-B)//8,(R-L)//8),dtype='u1')
 with rio.open('raw/WorldCover.tif') as src:
  warp.reproject(rio.band(src,1),a,dst_transform=Affine(8,0,L,0,-8,U),dst_crs=CRS,resampling=warp.Resampling.nearest,num_threads=4)
 a.flush()
def init(satellite=False):
 global h,mask,cover,limit,regions,channels
 h=raster('h');mask=raster('mask');cover=raster('cover8')
 limit,regions=bounds();s.prepare(limit)
 channels=[raster('s2_'+str(b)) for b in range(1,5)] if satellite else None
def mesh(i,j,step=32):
 x0,y0,x1,y1=rect(i,j)
 dx=T//step+1
 x=np.arange(x0,x1+1,step);y=np.arange(y1,y0-1,-step)
 col=(x-L)//STEP;row=(U-y)//STEP
 X,Y=np.meshgrid(x,y);C,Rw=np.meshgrid(col,row)
 z=h[Rw,C]
 verts=np.stack([X-i*T,z,j*T-Y],2).reshape(-1,3).astype('f4')
 A=np.arange(dx*dx,dtype='i4').reshape(dx,dx)[:-1,:-1].ravel()
 idx=np.stack([A,A+dx,A+1,A+1,A+dx,A+dx+1],axis=1).reshape(-1,3)
 if not limit.covers(s.box(x0,y0,x1,y1)):
  mid=verts[idx][:,:,[0,2]].mean(axis=1)
  keep=s.contains_xy(limit,i*T+mid[:,0],j*T-mid[:,1])
  idx=idx[keep]
  if not len(idx) and step==32:
   keep=s.intersects_xy(limit.buffer(16),i*T+mid[:,0],j*T-mid[:,1])
   idx=np.stack([A,A+dx,A+1,A+1,A+dx,A+dx+1],axis=1).reshape(-1,3)[keep]
 gx=(h[Rw,C+1]-h[Rw,C-1])*.5/STEP
 gz=(h[Rw+1,C]-h[Rw-1,C])*.5/STEP
 nor=np.stack([-gx,np.ones_like(gx),-gz],2).reshape(-1,3)
 nor/=np.linalg.norm(nor,axis=1)[:,None]
 tex=(verts[:,[0,2]]+T*.5)/T
 return verts,idx,nor,tex
def basemap(i,j):
 l,b,r,u=rect(i,j)
 land=cover[(U-u)//8:(U-b)//8,(l-L)//8:(r-L)//8]
 palette=np.full((256,3),[178,185,155],dtype='u1')
 for k,c in {10:(92,137,109),20:(131,159,117),30:(155,174,124),40:(182,187,135),50:(197,196,183),60:(193,177,149),70:(233,239,238),80:(72,143,152),90:(114,157,125),95:(86,140,111),100:(158,169,135)}.items():palette[k]=c
 rgb=palette[land]
 return Image.fromarray(rgb).filter(ImageFilter.GaussianBlur(.6))
def satellite(i,j):
 l,b,r,u=rect(i,j)
 sl=np.s_[(U-u)//8:(U-b)//8,(l-L)//8:(r-L)//8]
 z=np.stack([c[sl] for c in channels],2).astype('f4')
 # Reflectance display curve. Gain/saturation for readability, no generated imagery.
 a=np.clip((z[:,:,:3]-[7.,9.,13.])/[119.,115.,105.],0,1)**.66
 m=a.mean(2,keepdims=True)
 rgb=np.clip((a-m)*1.28+m,0,1)*255.
 valid=(z[:,:,:3].max(axis=2)>0)
 rgb[~valid]=np.array(basemap(i,j))[~valid]
 return Image.fromarray(rgb.astype('u1')), int(np.sum(~valid))
def paint(i,j,items,n,overview=False):
 x0,y0,x1,y1=rect(i,j)
 f=n/T
 im=basemap(i,j).resize((n,n),Image.Resampling.BILINEAR)
 draw=ImageDraw.Draw(im,'RGBA')
 def pix(a):
  pts=s.get_coordinates(a);pts=(pts-[x0,y1])*[f,-f]
  return pts.ravel().tolist()
 col={'park':(109,161,117,236),'land':(200,198,186,238),'water':(71,148,160,255),'paving':(222,215,198,255)}
 # Overlapping holes are cut into a mask rather than filling in islands.
 layers=defaultdict(list)
 for obj in items:layers[obj[0]].append(obj)
 for k in ('land','park','paving','water'):
  if not layers[k]:continue
  ink=Image.new('L',(n,n),0);d=ImageDraw.Draw(ink)
  for _,g,kind in sorted(layers[k],key=lambda p:-p[1].area):
   tone=255
   if k=='park' and kind in ('nature_reserve','forest','wood','orchard'):tone=85
   if k=='land' and kind in ('industrial','school','education','university','residential'):tone=190
   d.polygon(pix(g.exterior),fill=tone)
   for hole in g.interiors:d.polygon(pix(hole),fill=0)
  if col[k][3]!=255:ink=ink.point(lambda v:v*col[k][3]/255)
  im.paste(col[k][:3],(0,0,n,n),ink)
 for _,g,_,w,_,_ in layers['river']:
  if n<512 and w<6:continue
  draw.line(pix(g),fill=(76,150,161,255),width=max(1,round(w*f)),joint='curve')
 ways=sorted(layers['road']+layers['rail']+layers['runway'],key=lambda x:(x[4],x[2]))
 paths=[]
 for typ,g,pr,w,z,ramp in ways:
  if n<512 and pr<5:continue
  if n<=256 and pr<7 and w<12:continue
  if n<=128 and typ=='rail':continue
  pts=pix(g)
  wide=max(1,round(w*f))
  paths.append((typ,pts,pr,w,z,wide))
 for typ,pts,pr,w,z,wide in paths:
  if pr>=3 and n>=1024:draw.line(pts,fill=(221,218,205,235),width=wide+max(1,int(3*f)),joint='curve')
 for typ,pts,pr,w,z,wide in paths:
  if typ=='rail':color=(111,112,108,188)
  elif typ=='runway':color=(128,134,131,255)
  elif pr<=2:color=(222,215,196,230)
  elif pr<=4:color=(152,155,151,224)
  else:color=(107,119,122,248) if pr<9 else (102,111,114,248)
  if n<512:color=(225,218,184,195) if pr>=7 else (157,154,138,140)
  draw.line(pts,fill=color,width=wide,joint='curve')
  if typ=='rail' and wide>=3:draw.line(pts,fill=(192,187,172,210),width=max(1,wide-2))
  if w>8 and pr>4 and n>=2048:
   draw.line(pts,fill=(218,206,168,135),width=1)
  if typ=='runway' and n>=1024:draw.line(pts,fill=(228,225,199,212),width=1)
 return im
def decks(writer,i,j,items,patches=None):
 overlaps={}
 # Raised structures only. Deck heights and width without explicit tags are proxies.
 batches=[];x0,y0,x1,y1=rect(i,j);box=s.box(x0,y0,x1,y1)
 for obj in items:
  if len(obj)<6:continue
  k,g,priority,width,level,ends=obj
  if level<1 or k not in ('road','rail') or g.length<1:continue
  if i==j==0 and priority==1 and g.distance(s.Point(1926,-1732))<12:continue
  for line in parts(g.intersection(box),'LineString'):
   if line.length<.2:continue
   a=s.get_coordinates(s.segmentize(line,14))
   diff=np.diff(a,axis=0)
   dist=np.r_[0,np.cumsum(np.linalg.norm(diff,axis=1))]+g.project(s.Point(a[0]))
   w=np.ones(len(dist))*level
   for t,v in ((dist,ends[0]),(g.length-dist,ends[1])):
    start=np.clip(t/min(72,max(g.length*.45,1)),0,1)
    w=np.minimum(w,v+(level-v)*start)
   height=sample(h,a[:,0],a[:,1])+np.maximum(.18,w*5.2)+.12
   d=np.gradient(a,axis=0);d=np.stack([-d[:,1],d[:,0]],1)
   d=d/np.maximum(.0001,np.linalg.norm(d,axis=1)[:,None])*(width/2)
   a-=np.array([i*T,j*T])
   sides=np.stack((a+d,a-d),axis=1)
   top=np.stack((sides[:,:,0],np.broadcast_to(height[:,None],sides[:,:,0].shape),-sides[:,:,1]),axis=2)
   pts=np.concatenate((top,top-[0,.92,0]),1).reshape(-1,3)
   tri=(np.arange(len(a)-1)[:,None]*4+np.asarray([0,1,4,1,5,4,0,4,2,2,4,6,1,3,5,3,7,5,2,6,3,3,6,7])).ravel()
   if patches:
    for name,area,rank in patches:
     if rank==priority and k=='road' and area.covers(line):overlaps.setdefault(name,[]).append([sum(len(batch[1]) for batch in batches),int(tri.size)])
   batches.append((pts,tri))
 if batches:
  mat=writer.material('Elevated road and rail',(143,150,148),twoside=True)
  offs=np.cumsum([0]+[len(t[0]) for t in batches])
  writer.mesh('Decks',np.concatenate([t[0] for t in batches]),np.concatenate([t[1]+o for t,o in zip(batches,offs)]),mat,translate=[i*T,0,-j*T],extras={'overlaps':overlaps} if overlaps else None)
 return len(batches)
def detail(pair):
 i,j=pair;key=tid(i,j)
 items=load_lines(i,j)
 n=4096 if (abs(i)<=2 and -3<=j<=2 or (i,j) in ((-11,6),(-11,9),(9,-9),(-3,-3),(0,-7))) else 2048 if len(items)>230 else 1024 if len(items)>28 else 512
 p,idx,no,uv=mesh(i,j)
 if len(idx)==0:return [key,0,0,n]
 writer=GLB({'tile':key,'spacing_m':32,'origin':[i*T,j*T]})
 im=paint(i,j,items,n)
 mat=writer.material('Land cover / Streets',jpeg=jpg(im,91 if n<2048 else 88))
 writer.mesh('Ground_'+key,p,idx,mat,normals=no,uv=uv,translate=[i*T,0,-j*T])
 nbridges=decks(writer,i,j,items)
 if i==j==0:
  from anshun import build
  build(writer)
  nbridges+=1
 count=writer.write('city/ground/'+key+'.glb')
 return [key,count,nbridges,n]
def sat_tile(pair):
 i,j=pair;key=tid(i,j)
 im,void=satellite(i,j)
 im.save('city/aerial/'+key+'.jpg',quality=91,subsampling=0)
 return [key,void]
def overview():
 # Ground overview. Each node matches one detail cell so the viewer can swap levels.
 side=128
 ii=tiles(limit)
 xmin,xmax=min(i for i,j in ii),max(i for i,j in ii)
 ymin,ymax=min(j for i,j in ii),max(j for i,j in ii)
 nx,ny=xmax-xmin+1,ymax-ymin+1
 im=Image.new('RGB',(nx*side,ny*side),(124,155,145))
 for a,(i,j) in enumerate(ii):
  tile=paint(i,j,load_lines(i,j),side,True)
  im.paste(tile,((i-xmin)*side,(ymax-j)*side))
  if a%150==0:print('atlas',a,flush=True)
 im.save('city/landscape.jpg',quality=90)
 writer=GLB()
 mat=writer.material('Chengdu landscape',jpeg=jpg(im))
 for i,j in ii:
  v,idx,n,uv=mesh(i,j,128)
  if not len(idx):v,idx,n,uv=mesh(i,j)
  uv=(uv*(1-1/side)+.5/side+[i-xmin,ymax-j])/[nx,ny]
  writer.mesh('C_'+tid(i,j),v,idx,mat,normals=n,uv=uv,translate=[i*T,0,-j*T])
 print('overview',writer.write('city/Chengdu.glb'))
def run(mode):
 from concurrent.futures import ProcessPoolExecutor
 qs=tiles(bounds()[0])
 if mode in ('all','atlas','detail','sample'):landgrid()
 if mode=='atlas':
  init();overview();return
 if mode=='sample':
  init()
  for q in [(0,0),(1,0),(0,-2),(-11,6)]:print(detail(q))
  return
 if mode=='sat':Path('city/aerial').mkdir(exist_ok=True)
 out=[]
 with ProcessPoolExecutor(5,initializer=init,initargs=(mode=='sat',)) as pool:
  for z,it in enumerate(pool.map(sat_tile if mode=='sat' else detail,qs,chunksize=3)):
   out.append(it)
   if z%80==0:print(mode,z,it,flush=True)
 if mode=='sat':
  xmin,xmax=min(i for i,j in qs),max(i for i,j in qs)
  ymin,ymax=min(j for i,j in qs),max(j for i,j in qs)
  atlas=Image.new('RGB',((xmax-xmin+1)*128,(ymax-ymin+1)*128),(124,155,145))
  for i,j in qs:
   with Image.open('city/aerial/'+tid(i,j)+'.jpg') as im:
    atlas.paste(im.resize((128,128),Image.Resampling.LANCZOS),((i-xmin)*128,(ymax-j)*128))
  atlas.save('city/aerial.jpg',quality=91,subsampling=0)
 dump('checks/'+mode+'.json',out)
 print('done',len(out))
if __name__=='__main__':run(sys.argv[1])

