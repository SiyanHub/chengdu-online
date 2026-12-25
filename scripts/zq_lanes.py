from zhanqi import *
from porches import lines
from courtpaths import access
from scipy.spatial import cKDTree
import numpy as np
import time
from random import Random
def drape(p,g,h,col,lit=BLANK,m=MARBLE,seed=None):
 # Cut long surfaces into non-overlapping 64 m cells before conforming to the
 # terrain so the per-triangle intersection never has to scan an entire village.
 import sitework
 if g.is_empty:return
 world=outside(g,p)
 a,b,c,d=world.bounds
 for l in range(int(a//64)*64,int(c)+1,64):
  for v in range(int(b//64)*64,int(d)+1,64):
   patch=sh.clip_by_rect(world,l,v,l+64,v+64)
   if patch.is_empty:continue
   if not patch.is_valid:patch=patch.buffer(0)
   cell=into(patch,p)
   sitework.drape(p,cell,h,col,lit,m,seed)
def clean(g):
 if not g.is_valid:g=sh.make_valid(g)
 return sh.set_precision(g,.008)
def group(shapes):
 return clean(sh.union_all(shapes))
def step(t,w):
 return LineString(t).buffer(w/2,cap_style='flat',quad_segs=3,join_style='bevel')
def paths(p,rows,select,net,district,road,block,porch,wood):
 stamp=time.time()
 entries=[];doors=[];pads=[]
 for i,j,pt,v,length in zip(*lines(np.array([r[0]for r in rows]),select)):
  if porch[i,0]!=j+1:continue
  h=rows[i]
  u=pt+v*porch[i,1]*.01
  n=porch[i,3]*.01
  left=np.asarray([v[1],-v[0]])
  a=np.asarray(p.local(*u));b=np.asarray(p.local(*(u+left)))
  facing=b-a
  w=min(1.966,n*.783)
  entries.append((h[1],a,a+facing*w))
  doors.append(step([a,a+facing*min(n*.881,3.9)],2.679))
  pads.append(step([a,a+facing*min(n*.843,2.36)],min(max(3.81,length*.671),8)))
 service=clean(p.backcourt.buffer(.16))
 widths=group(doors)
 floor=group(pads)
 walks,n,count=access(district,block,(road|service),entries,wood,step=.516)
 print('entry',n,len(entries),'walks',round(walks.area,2),'t',round(time.time()-stamp,2))
 open_area=clean(district-(block.buffer(.06,quad_segs=3)|road|service))
 walks=clean((walks|widths|floor)&open_area).simplify(.151)
 # Uniform ash or warm concrete near doors, with a narrow pale stone edge.
 p.section('扇形院落 · 推估门前路与共享巷道')
 drape(p,walks,.104,0xb2aa9d)
 drape(p,clean(walks.buffer(.137,quad_segs=2)-walks)&open_area,.119,0xcdc5b3)
 drape(p,clean((widths&walks).buffer(-.04,quad_segs=1)),.125,0xc2b9a5)
 courtyard=clean((block.buffer(1.966,quad_segs=2)-walks.buffer(.14,quad_segs=2))&open_area)
 drape(p,courtyard,.076,0xb9b3a6)
 # A broader, clay-coloured sidewalk along the middle street, behind the plaza.
 core=into(next(revised(o,g)for o,g,*r in data('traffic/'+KEY)[0] if o=='w772750683'),p)
 sidewalk=clean((core.buffer(5.281,quad_segs=4,cap_style='flat')-road)&open_area)
 drape(p,sidewalk,.147,0xb86857)
 border=clean((core.buffer(3.92,quad_segs=4,cap_style='flat')-road)&open_area)
 drape(p,border,.162,0xcec3b7)
 clear=clean(open_area-(walks|courtyard|sidewalk))
 # Rounded planting beds with small gravel margins. Gaps under a metre remain paving.
 green=clean(clear.buffer(-.478,quad_segs=2).buffer(.369,quad_segs=2)).simplify(.192)
 drape(p,green,.116,0x657946,BLANK,FOLIAGE,seed=5343)
 print('land',round(district.area),round(block.intersection(district).area),round(green.area),len(p.v),'t',round(time.time()-stamp,2))
 return green,walks,courtyard,open_area,widths,n
def lanes(p,plants,known,drop,rng):
 district=Polygon([(2.27,9.9),(-236.81,240.65),(-206.56,346.216),(-75.87,479.66),(-48.45,505.57),(21.31,512.18),(261.16,267.63)])
 world=outside(district,p)
 region=world.buffer(45)
 rows=stock(KEY)[0]
 select=np.array([r[0].intersects(world) and r[1] not in (A,B,PAV) and r[0].area>17 for r in rows])
 district=clean(district|Polygon([(-196,348),(-185,409),(-60,494),(34,518),(284,272),(229,258),(22,471),(-64,452)]).buffer(.5))
 solids=[into(r[0],p) for r in rows if r[0].intersects(region) and r[4]<.3]
 block=group(solids)
 extend=group([into(outside(box(-13.974,-16,13,6.2),info(B)[0]),p),into(outside(box(-11.65,-11.73,5.207,9.2),info(PAV)[0]),p),into(outside(box(-18.105,-7.3,18.11,6.824),info(A)[0]),p)])
 trees=known[sh.contains_xy(district,*known.T)&(~drop)]
 roadparts=[];net=[]
 for oid,g,r,w,layer,*more in data('traffic/'+KEY)[0]:
  if layer or r>9 or not g.intersects(region):continue
  a=into(revised(oid,g),p)
  wd=w*.5+((min(w*.142,1.64) if r>4 else .69) if 4<=r<=7 and w>4.54 else 0)
  net.append(a)
  roadparts.append(a.buffer(wd+.042,quad_segs=3))
 road=group(roadparts)
 porch=np.fromfile('city/v2/porches/'+KEY+'.bin','<u2').reshape(-1,4)
 green,walks,yards,open_area,doors,n=paths(p,rows,select,net,district,road,block|extend,porch,trees)
 dmask=sh.contains_xy(district,*known.T)
 # Preserve all named/mapped tree points; omit synthetic canopy samples on pavement.
 off=sh.contains_xy(walks.buffer(.41)|road|extend,*known.T)&dmask
 nearby=known[dmask&~off&~drop]
 edge=cKDTree(nearby)
 areas=clean(green.buffer(-.229,quad_segs=2))
 sh.prepare(block);sh.prepare(areas)
 x0,y0,x1,y1=areas.bounds
 X=rng.getstate()
 samples=np.random.default_rng(88926).uniform([x0,y0],[x1,y1],(45606,2))
 good=sh.contains_xy(areas,*samples.T)
 Q=samples[good]
 ok=edge.query(Q)[0]>4.423
 Q=Q[ok]
 D=sh.distance(block,sh.points(Q))
 Q=Q[D>2.17]
 D=D[D>2.17]
 n0=len(plants);touched=[];shrubs=0;lamps=0
 near=[];hedge=[];gaps={}
 def clear(x,y,d):
  i,j=int(x//9),int(y//9)
  for u in range(i-1,i+2):
   for v in range(j-1,j+2):
    for a,b in gaps.get((u,v),[]):
     if (x-a)**2+(y-b)**2<d*d:return False
  return True
 def record(x,y):gaps.setdefault((int(x//9),int(y//9)),[]).append((x,y))
 for (x,y),d in zip(Q,D):
  if not clear(x,y,rng.uniform(5.373,8.463)):continue
  r=min(d-.397,rng.uniform(2.387,4.279))
  h=min(11.36,r*rng.uniform(2.116,3.198))
  plants.append([*np.round([*p.geo(x,y),p.elev+p.surface(x,y)+.065,h,r],3),rng.choice([0,1,0,1,0,1,0,1,0,0,1,0,1,0,2]),rng.randrange(180)])
  record(x,y);touched.append((x,y))
 p.section('乡间花圃 · 院树与矮篱')
 for (x,y),d in zip(Q,D):
  if shrubs>=431:break
  if not clear(x,y,3.074) or rng.random()<.27:continue
  if d>4.9:continue
  r=rng.uniform(.606,1.105)
  c=rng.choice([0x60793f,0x475f31,0x496138,0x516b34,0x5c7335])
  p.ellipsoid(x,y,p.surface(x,y)+r*.566,r,.793*r,.804*r,c,BLANK,FOLIAGE,N=7,K=4)
  shrubs+=1;record(x,y)
 t=cKDTree(np.vstack([nearby,np.array(touched)]))
 posts=[]
 sh.prepare(green)
 for j,line in enumerate(net):
  for l in np.arange(12,line.length,39):
   end=line.interpolate(l+1);pt=line.interpolate(l)
   a=atan2(end.y-pt.y,end.x-pt.x)
   for s in (-1,1):
    d=5.663
    x,y=pt.x-s*d*sin(a),pt.y+s*d*cos(a)
    if not sh.contains_xy(green,x,y)or t.query([x,y])[0]<1.59:continue
    if any((x-u)**2+(y-v)**2<17**2 for u,v in posts):continue
    z=p.surface(x,y)
    lightpost(p,x,y,z,4.165,a+pi/2)
    p.luminaire(x,y,z+4,8.13,.854)
    posts.append((x,y));break
 stats=dict(key=KEY,roads=len(net),entries=int(n),walk_m2=round(walks.area),yard_m2=round(yards.area),green_m2=round(green.area),existing=len(nearby),replanted=len(plants)-n0,shrubs=shrubs,streetlights=len(posts))
 dump('checks/v2/zhanqi.json',stats,True)
 print(stats)
 return off
