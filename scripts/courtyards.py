"""Lightweight ground-detail fields for near views. Never used as building observations.
Combine mapped masks with canopy and ground cover evidence. A short connector may be
inferred between a facade and a mapped street. Exclusions and exact straight-line
clearance are applied. No additions to the road layer, routing graph or source maps.
"""
from stock import stock
from sino_register import *
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from PIL import Image
import sys
root=Path('city/v2/courts')
PAD=56
def init():
 global keys,flat
 cv2.setNumThreads(1)
 keys=set(read('city/v2/geometry.json'))
 flat=read('city/index.json')['tiles']
@lru_cache(maxsize=10)
def localrows(k):
 if k not in keys:return (np.array([],dtype=object),np.empty((0,4)),np.zeros(0,bool))
 rows=stock(k)[0]
 a=[r for r in rows if r[4]<1.8 and r[7] not in ('roof','water_tower','greenhouse','bridge','ruins','statue')]
 g=np.asarray([r[0] for r in a],dtype=object)
 optional=np.array([r[3]>=3.15 and r[7] not in ('garage','garages','service','tower','carport','shed','stadium','grandstand','temple','train_station','chapel','hangar') and not r[9].get('_parent') for r in a],bool)
 return g,s.bounds(g),optional
def buildings(i,j):
 l,b,r,u=rect(i,j);aa=[];ff=[]
 for x in range(i-1,i+2):
  for y in range(j-1,j+2):
   gg,B,q=localrows(tid(x,y))
   if len(gg):
    g=(B[:,0]<r+PAD)&(B[:,2]>l-PAD)&(B[:,1]<u+PAD)&(B[:,3]>b-PAD)
    aa.append(gg[g]);ff.append(q[g])
 if aa:return np.concatenate(aa),np.concatenate(ff)
 return np.empty(0,object),np.empty(0,bool)
def build_links(G,flags,drive,road_w,stop):
 if not len(drive) or not len(G):return [],[0,0]
 # First select one unblocked approach for each footprint from the closest
 # two or three plausible facades. Intersection tests include the edge of
 # surrounding buildings, track corridors and mapped water.
 area=s.area(G)
 ii=np.flatnonzero(flags&(area>43)&(area<3000))
 if not len(ii):return [],[0,0]
 drive=np.asarray(drive);rw=np.asarray(road_w)
 ix=s.STRtree(drive)
 start,nearest=ix.query_nearest(G[ii],max_distance=38.,all_matches=False)
 if not len(start):return [],[0,0]
 use=ii[start]
 # Candidate door locations halfway along a straight section, never a corner.
 poly,back=s.get_parts(G[use],return_index=True)
 main=np.where(s.get_type_id(poly)==3)[0]
 E,ring=s.get_coordinates(s.get_exterior_ring(poly[main]),return_index=True)
 U=use[back[main[ring]]]
 A=np.diff(E,axis=0);lens=np.linalg.norm(A,axis=1)
 maxlen=np.zeros(len(G))
 I=(np.diff(ring)==0)
 np.maximum.at(maxlen,U[:-1][I],lens[I])
 e=np.flatnonzero(I&(lens>=4.8)&(lens>maxlen[U[:-1]]*.44))
 if not len(e):return [],[0,0]
 mid=E[e]+A[e]*.5
 pi=s.points(mid)
 a,b=ix.query_nearest(pi,max_distance=44,all_matches=False)
 owner=U[e[a]]
 seg=s.shortest_line(pi[a],drive[b])
 p=s.get_coordinates(s.get_point(seg,0));q=s.get_coordinates(s.get_point(seg,-1))
 v=q-p;dist=np.linalg.norm(v,axis=1);v/=np.maximum(dist[:,None],.01)
 space=dist-rw[b]
 sz=lens[e[a]];along=np.abs(np.sum(v*A[e[a]],axis=1))/sz
 keep=(space>=1.45)&(space<37.)&(along<.735)
 # Avoid connections facing into the building and tangential exits.
 keep&=~s.contains_xy(G[owner],*(p+v*1.12).T)
 if not keep.any():return [],[0,0]
 o=owner[keep];p=p[keep];v=v[keep];space=space[keep]
 w=np.where(area[o]>500,1.21,np.where(area[o]>160,1.02,.82))
 end=p+v*(space[:,None]+.39)
 seg=s.linestrings(np.stack([p+v*.28,end],axis=1))
 unsafe=np.zeros(len(o),bool)
 a,b=s.STRtree(G).query(seg,predicate='dwithin',distance=w+.24)
 unsafe[a[o[a]!=b]]=True
 # Own profile must not turn back across the path.
 unsafe|=s.intersects(G[o],seg)
 if len(stop):
  a,b=s.STRtree(stop).query(seg,predicate='dwithin',distance=w+.75);unsafe[a]=True
 score=space+along[keep]*13+19.*(1.-sz[keep]/maxlen[o])
 good=np.where(~unsafe)[0]
 order=good[np.argsort(score[good],kind='stable')]
 subset=order[np.unique(o[order],return_index=True)[1]]
 lines=s.linestrings(np.stack([p[subset],end[subset]],axis=1))
 return list(zip(lines,w[subset])),[len(subset),round(float(s.length(lines).sum()),2)]
def nearby_roads(i,j):
 # Input way collections are replicated into all tiles they cross.
 # Clip their influence to a small area surrounding the current tile.
 drive=[];width=[];hard=[];guard=[];walks=[]
 reg=s.box(*np.asarray(rect(i,j))+[-PAD,-PAD,PAD,PAD])
 for row in load_lines(i,j):
  t,g=row[:2]
  if not reg.intersects(g):continue
  if t=='water' or (t=='park' and row[2] in ('pitch','golf_course','playground')) or (t=='land' and row[2] in ('construction','railway')):
   hard.append(g);guard.append(g)
  elif t=='paving':hard.append(g)
  elif t in ('road','runway','rail','river'):
   rank,w,z=row[2:5]
   if z!=0:continue
   rad=max(.35,w*.5)
   if t=='road' and rank<7:
    drive.append(g);width.append(rad)
   if t=='road' and rank<3:
    walks.append((g,rad))
   elif t!='road' or rank>=7:
    shape=s.buffer(g,rad+.19,quad_segs=2);guard.append(shape);hard.append(shape)
   else:hard.append(s.buffer(g,rad+.07,quad_segs=2))
 return drive,width,hard,guard,walks
def dist_field(mask,sz,scale,mid,edge):
 if not np.any(mask):return np.full((edge,edge),255,'u1')
 outside=cv2.distanceTransform(1-mask,cv2.DIST_L2,5)
 inside=cv2.distanceTransform(mask,cv2.DIST_L2,5)
 x=outside-inside+(mask.astype('f4')-.5)
 del outside,inside
 x*=scale*sz
 x+=mid
 np.clip(x,1,255,out=x)
 if len(x)!=edge:x=cv2.resize(x,(edge,edge),interpolation=cv2.INTER_AREA)
 return np.rint(x).astype('u1')
def asarray(a,n):
 if a is None or len(a)<=1:return np.zeros((n,n),'u1')
 if len(a)==n:return a
 return cv2.resize(a,(n,n),interpolation=cv2.INTER_NEAREST)
def botanical(i,j,k,edge):
 # Use a second classifier only as supplementary evidence in generic
 # 'developed' or 'sealed' classes. A crown alone need not imply soft ground.
 size=edge
 leaf=array(k,'chm');jl=asarray(array(k,'lc'),size)
 if leaf is not None:
  trees=cv2.resize(np.minimum(leaf,8).astype('u1'),(size,size),interpolation=cv2.INTER_AREA)
 else:trees=np.zeros((size,size),'u1')
 sino=regrid(i,j,size) if SINO.is_file() else np.zeros_like(trees)
 table=np.zeros(256,'u1');table[[1,2,3,4,5,6,7,8,9,10,12]]=[0,154,127,181,49,3,19,0,0,95,74]
 herb=table[sino].astype('f4')
 shrub=(trees>=3).astype('f4');shade=cv2.GaussianBlur(shrub,(0,0),1.21)
 herb+=8.*trees+shade*49.
 herb[jl==7]*=.27
 herb[(jl==1)|(jl==2)|(jl==4)]+=76.
 herb[(jl==3)|(jl==5)]*=.28
 herb[(jl==0)&(sino==5)]*=.15
 herb[(sino==1)&(trees<4)]=0
 herb=np.clip(herb,0,255)
 herb=herb*.55+cv2.GaussianBlur(herb,(0,0),.93)*.45
 return np.clip(herb,0,255).astype('u1')
def one(k):
 i,j=map(int,k.split('_'))
 l,b,r,u=rect(i,j)
 gg,opts=buildings(i,j)
 if not len(gg):return k,0,0,0,0
 drive,width,hard,guard,walks=nearby_roads(i,j)
 connectors,count=build_links(gg,opts,drive,width,guard)
 # At least two sub-samples per pixel in both directions. Clamp signed
 # distances in metres before reducing storage. R=wall, G=plant, B=walk.
 edge=2048 if len(gg)>118 or len(drive)>73 else 1024
 N=edge*2;step=T/N;tr=Affine(step,0,l,0,-step,u)
 def burn(shapes):
  if not len(shapes):return np.zeros((N,N),'u1')
  return features.rasterize(shapes,out_shape=(N,N),transform=tr,dtype='uint8',default_value=1)
 red=dist_field(burn(gg),step,11,49,edge)
 green=botanical(i,j,k,edge)
 if hard:
  protected=cv2.resize(burn(hard)*255,(edge,edge),interpolation=cv2.INTER_AREA)
  green=(green.astype('u2')*(255-protected)//255).astype('u1')
  red=np.maximum(red,protected)
 # Approaches are an inferred material, not extra source geometry.
 masks=walks+connectors
 if masks:
  g,w=zip(*masks)
  pads=s.buffer(g,w,quad_segs=3,join_style='bevel')
  blue=dist_field(burn(pads),step,29,105,edge)
 else:blue=np.full_like(red,255)
 # Keep these high detail PNGs compact on outer tiles. No per-pixel
 # values are passed off as measured distances in the UI.
 green[red>=253]=0
 green=(green//8)*8
 rgb=np.stack((red,green,blue),2)
 dest=root/(k+'.png');tmp=root/(k+'.tmp')
 Image.fromarray(rgb).save(tmp,format='PNG',compress_level=4)
 tmp.replace(dest)
 return k,edge,*count,dest.stat().st_size
def run():
 keys=list(read('city/v2/geometry.json'))
 if 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 if 'trial' in sys.argv:keys=['0_0','1_0','0_-2','-1_0','0_-1','7_-4','-5_4','-11_6','-11_9','0_-3']
 stats=read(root/'summary.json') if (root/'summary.json').exists() else {}
 if 'resume' in sys.argv:keys=[k for k in keys if k not in stats]
 t0=now();root.mkdir(exist_ok=True,parents=True)
 with ProcessPoolExecutor(4,initializer=init) as p:
  for i,row in enumerate(p.map(one,keys,chunksize=1)):
   stats[row[0]]=row[1:]
   if i<12 or i%40==0:print(i,row,round(now()-t0,2),flush=True)
   if i%32==0:
    dump(root/'next.json',stats)
    (root/'next.json').replace(root/'summary.json')
 dump(root/'next.json',stats)
 (root/'next.json').replace(root/'summary.json')
 print('areas',len(stats),'approaches',sum(v[1] for v in stats.values()),'m',round(sum(v[2] for v in stats.values()),1),'bytes',sum(v[3] for v in stats.values()))
if __name__=='__main__':run()
