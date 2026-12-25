"""A physically toned basemap from classified numeric surfaces (not a basemap download).
OSM takes precedence over the 2024 label layer; spectral values tune the palette.
Control channels are authored as lossless height/lighting data sampled by the scene shader.
"""
from surface_data import *
from coverv2 import classify,pond_filter,cover_fields
from panorama import save_low
import ground
from PIL import Image
from glb import GLB
from concurrent.futures import ProcessPoolExecutor
import cv2
out=Path('city/v2/ground')
def initG():
 global metric,density,basecover,bands
 cv2.setNumThreads(1)
 ground.init()
 metric=raster('h')
 density=read('city/index.json')['tiles']
 basecover=raster('cover8')
 bands=[raster('s2_'+str(i)) for i in range(1,5)]
def resized(a,n,smooth=True):
 if len(a)==n:return a
 return cv2.resize(a,(n,n),interpolation=(cv2.INTER_AREA if len(a)>n else cv2.INTER_LINEAR) if smooth else cv2.INTER_NEAREST)
def colorize(i,j,li,n):
 k=tid(i,j);l,b,r,u=rect(i,j);step=T/n
 tr=Affine(step,0,l,0,-step,u)
 sl=np.s_[(U-u)//8:(U-b)//8,(l-L)//8:(r-L)//8]
 grid=basecover[sl];raw=np.stack([a[sl] for a in bands],axis=2).astype('f4')
 ndvi=(raw[:,:,3]-raw[:,:,0])/(raw[:,:,3]+raw[:,:,0]+.1)
 reflect=np.clip((raw[:,:,:3]-[7.,9.,13.])/[119.,115.,105.],0,1)**.65
 avg=reflect.mean(2);var=reflect-avg[:,:,None]
 # Grey high-reflectance urban pixels, landscape cells shaded by actual spectral response.
 vegetation=np.clip((ndvi-.14)/.44,0,1)
 soil=np.clip((raw[:,:,0]-raw[:,:,2]-4)/51,0,.79)
 urban=((grid==50)|(grid==60))
 table=np.zeros(256,'u1')
 for code,grp in ((10,1),(20,2),(30,2),(40,8),(50,4),(60,3),(70,14),(80,5),(90,1),(95,1),(100,2)):table[code]=grp
 jl=array(k,'lc')
 jl_data=jl is not None and len(jl)>1 and jl.any()
 use,fallback=classify(k,table[grid],jl,n);del jl
 pond_filter(use,n)
 # Refine rough ground use with mapped boundaries, maintaining interior rings.
 groups=defaultdict(list)
 for t in li:groups[t[0]].append(t)
 zones=[]
 for key in ('land','park','paving','water'):
  for _,g,kind in sorted(groups[key],key=lambda t:-t[1].area):
   if key=='land':
    val={'industrial':9,'construction':3,'commercial':10,'railway':11}.get(kind,4)
    if kind not in ('construction','railway'):continue
   elif key=='park':
    if kind not in ('pitch','playground','golf_course','garden','wood','grass','grassland','forest'):continue
    val={'pitch':12,'garden':2,'wood':1,'forest':1,'golf_course':2,'playground':13}.get(kind,2)
   elif key=='paving':val=10
   else:val=5
   zones.append((g,val))
 if zones:features.rasterize(zones,out=use,transform=tr)
 la=[]
 for key in ('river','road','rail','runway'):
  vals=[t for t in sorted(groups[key],key=lambda t:t[2]) if t[4]<=0 and t[3]>=step*.58]
  if not vals:continue
  buffers=s.buffer([v[1] for v in vals],[v[3]/2 for v in vals],quad_segs=2)
  for g,(_,_,rank,width,z,_) in zip(buffers,vals):
   value=5 if key=='river' else 11 if key=='rail' else 17 if key=='runway' else 10 if rank<3 else 15 if rank<5 else 16
   la.append((g,value))
 if la:features.rasterize(la,out=use,transform=tr)
 # The retained waterfront is derived from the mapped water boundary. Coarser
 # classification assigns some shaded grass on the dry side to the river as well.
 if groups['water'] and (i in (0,1) and j in (-1,0)):
  shore=features.rasterize([(g,1) for _,g,k1 in groups['water']],out_shape=(n,n),transform=tr,dtype='u1')
  inside=features.rasterize([(s.Point(1926,-1732).buffer(570),1)],out_shape=(n,n),transform=tr,dtype='u1')
  use[(inside>0)&(use==5)&(shore==0)]=2
  use[(inside>0)&(shore>0)]=5
 from shoreline import restore_bank
 fp=[];obs=Path('cache/ob/'+k+'.pkl');cb=Path('cache/cb/'+k+'.pkl')
 if obs.is_file():fp.extend(v[0] for v in data('ob/'+k))
 if cb.is_file():fp.extend(data('cb/'+k)[0])
 footprint=restore_bank(k,use,tr,zones,la,fp,grid,vegetation,(i,j),jl_data)
 p=np.array([[119,124,99],[76,90,71],[109,119,86],[149,132,110],[143,143,137],[55,102,108],[145,141,133],[110,114,113],[126,128,97],[145,143,140],[165,161,149],[104,103,94],[87,121,99],[154,118,91],[215,217,217],[117,121,118],[82,89,92],[109,113,114]],'u1')
 color=p[use]
 # Coarse satellite values only modulate dry-land chroma. Darker patches under real crown heights.
 grass=np.clip(vegetation*1.09-soil*.52,0,1)
 base=np.clip(.88+(avg-.38)*.67,.78,1.25)
 a=np.stack([base*39-grass*6,base*38+grass*1.5,base*37-grass*6],2)+np.clip(var*42,-16,16)-35
 a[raw[:,:,3]<4]=0
 for ch in range(3):
  color[:,:,ch]=np.clip(color[:,:,ch].astype('i2')+resized(a[:,:,ch].astype('f4'),n),0,255).astype('u1')
 natural=cover_fields(k,i,j,n,fallback,use,sl,color,grass,soil,metric)
 del fallback
 canopy=array(k,'chm')
 if canopy is not None:
  cover=resized(np.clip(canopy.astype('f4')*.16,0,1),n)
  faded=cv2.boxFilter(cover,-1,(5,5))
  cover=np.minimum(1.,.23*cover+.81*faded)
  cover[np.isin(use,(5,11,12,16,17))]=0
  for ch,v in enumerate((69,83,62)):
   channel=color[:,:,ch]
   channel[:]=(channel+(v-channel.astype('f4'))*cover*.76).astype('u1')
 # Building footprint / canopy ambient term.
 water=(use==5)
 if len(fp):
  mask=footprint
  shadow=.15*cv2.blur(mask.astype('f4'),(9,9))+.31*cv2.blur(mask.astype('f4'),(3,3))
  shadow=resized(shadow,n)
  for ch in range(3):color[:,:,ch]=(color[:,:,ch]*(1.-shadow)).astype('u1')
  del mask,shadow
 color[water]=[55,99,109]
 # Water, natural cover and road illumination at a separate resolution for shader classification.
 edge=min(2048,n)
 save_low(k,color,water)
 lights=np.zeros((edge,edge),'u1')
 roadlanes=[(t[1],min(255,55+20*t[2])) for t in groups['road'] if t[4]>=0 and t[2]>=3]
 if roadlanes:
  features.rasterize(roadlanes,out=lights,transform=Affine(T/edge,0,l,0,-T/edge,u),all_touched=True)
  a=max(.76,5.4*edge/T);streak=cv2.GaussianBlur(lights.astype('f4'),(0,0),a)*a*1.8
  lights=np.clip(streak,0,255).astype('u1')
 mask=np.stack([resized(water.astype('u1')*255,edge),resized(natural,edge),lights],2)
 temp=out/(k+'.mask.part');Image.fromarray(mask).save(temp,format='PNG',compress_level=4);temp.replace(out/(k+'.png'))
 return Image.fromarray(color)
def one(pair):
 i,j=pair;k=tid(i,j);li=load_lines(i,j)
 q=density[k];n=q[2]
 # Keep dense surroundings detailed while leaving uninhabited and remote blocks light.
 if len(li)>285 or q[3]>1900:n=max(n,2048)
 if q[3]>400 or len(li)>33:n=max(1024,n)
 if q[3]<270 and len(li)<80:n=min(n,1024)
 if q[3]>=880 or len(li)>132:n=max(n,2048)
 if 'quick' in sys.argv:n=1024
 p,idx,no,uv=ground.mesh(i,j)
 if i in (0,1) and j in (0,-1):
  from waterfront import flatten
  flatten(p,i,j)
 if not len(idx):return [k,0,0,n]
 m=GLB(dict(tile=k,spacing_m=32,origin=[i*T,j*T],surface='OSM + CHRUC 2024 + SinoLC-1 + WorldCover + CHMv2 / local palette'))
 field=colorize(i,j,li,n)
 mat=m.material('Chengdu | land cover and pavement',jpeg=ground.jpg(field,91 if n<2048 else 88))
 from foundation import patch
 p,idx,no,uv,lids=patch(p,idx,no,uv,i,j)
 m.mesh('Ground_'+k,p,idx,mat,normals=no,uv=uv,translate=[i*T,0,-j*T],extras=lids)
 from spans import put as add_spans
 bridges=add_spans(m,i,j)
 if i==0 and j==0:
  from anshun import build
  build(m);bridges+=1
 temp=out/(k+'.part');count=m.write(temp);temp.replace(out/(k+'.glb'))
 return [k,count,bridges,n]
def run():
 out.mkdir(exist_ok=True,parents=True)
 pairs=tiles(bounds()[0])
 if 'trial' in sys.argv:pairs=[(0,0),(0,-2),(1,0),(0,-1),(-11,6),(-5,4),(-11,9),(-5,7),(1,-7),(-21,1),(-20,2)]
 if 'keys' in sys.argv:pairs=[tuple(map(int,k.split('_'))) for k in sys.argv[sys.argv.index('keys')+1:]]
 stats=[];start=now()
 with ProcessPoolExecutor(4,initializer=initG) as pool:
  for i,r in enumerate(pool.map(one,pairs,chunksize=1)):
   if i%50==0 or i<7:print(i,r,round(now()-start,1),flush=True)
   stats.append(r)
 if len(pairs)>500:
  dump('checks/v2/surface.json',stats)
  levels={tid(i,j):read('cache/palette/'+tid(i,j)+'.json') for i,j in pairs}
  dump('checks/v2/palette.json',dict(pixelOrder=['side','CHRUC','SinoLC','WorldCover'],note='entire squares before applying OSM or clipping',perTile=levels))
 print('done',len(stats),sum(r[1] for r in stats),Counter(t[3] for t in stats))
if __name__=='__main__':run()
