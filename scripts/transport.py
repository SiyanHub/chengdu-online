"""Metric ribbon meshes, bridge guard rails, lane hints, and street furniture catalogue.
Material coordinates run along and transverse to a projected line, in metres.
Private GLB semantic _LANE stores rank, lane+oneway+level bits, half width x8, junction fade.
"""
from roads import *
from terrain import sample,raster
from glb import GLB,linear
from junctions import ref,conform,signed
import sys,zlib,random
from concurrent.futures import ProcessPoolExecutor
out=Path('city/v2/streets')
OUTLINE={1:0xBCB5A6,2:0xB6B1A4,3:0x8B8A83,4:0x757774,5:0x5D6466,6:0x555F64,7:0x535D60,8:0x555D61,9:0x50595C,10:0x766D64,11:0x686F74,12:0x737976,13:0x7B5551,14:0xA7A7A0,15:0xF3F2EA,16:0x565F63}
col={k:(linear([(v>>16)&255,(v>>8)&255,v&255])*255+.5).astype('u1') for k,v in OUTLINE.items()}
# Objects are projected along road direction. IDs 1..9 are simulated entourage and viaduct structures.
TAGS={'crossing':10,'traffic_signals':11,'bus_stop':12,'street_lamp':13,'bench':14,'stop':15,'bollard':16,'subway_entrance':17,'waste_basket':18,'shelter':19,'bicycle_parking':20,'gate':21,'lift_gate':22,'flagpole':23}
def init():
 global h
 h=raster('h')
def norm(v):return v/np.linalg.norm(v,axis=1,keepdims=True).clip(1e-8)
from spans import SpanBook,surface,deckheight
def one(k):
 spans=SpanBook(k)
 i,j=map(int,k.split('_'));l,b,r,u=rect(i,j)
 clip=s.box(l,b,r,u);records,points=data('traffic/'+k)
 rough=abs(i)>=5 or abs(j)>=5
 v=[];ix=[];t=[];attrs=[];paint=[];count=0;things=[];aux=[];offset=0
 mileage=0;tagCount=Counter();visible=Counter()
 overlaps=defaultdict(list)
 from stock import open_roofs
 canopies=[q for q in open_roofs().get(k,{}).values() if q['gate']]
 joints,patches=data("junctions/"+k) if Path("cache/junctions/"+k+".pkl").is_file() else ({},[])
 troads={w:'tianfu' for w in ('w843832285','w636491567','w636491568','w636491569','w636491570','w636491572','w636491573','w815853377','w512988921','w929666465','w929666466','w1395271425','w1395277303','w1395277302','w843832286','w929666446','w1395271428')}
 troads.update({w:'jiaozi' for w in ('w987278581','w1257145819','w1257145820','w1257145821','w1257145822','w1257145824')})
 if k=='-3_5':troads['w1149685189']='queqiao'
 if k=='0_-2':
  # Mapped stairs and paths are modelled with their individual deck and landing heights.
  troads.update({oid:'skp' for oid,g,rank,width,*r in records if (rank in (1,14) and oid.startswith('w12424') and (13790<=int(oid[-5:])<=13794 or 13810<=int(oid[-5:])<=13831 or 32399<=int(oid[-5:])<=32528)) and not 32503<=int(oid[-5:])<=32514})
 def prop(x,n,y,theta,kind,seed,w,flags,extra=None):
  if not (l<=x<r and b<=n<u):return
  if extra:aux.append([len(things),*extra])
  things.append([x-i*T,y,-n+j*T,theta,kind,seed,w,flags]);tagCount[int(kind)]+=1
 def mesh(a,z,uv,indices,rank,width,lanes,flags,cut):
  nonlocal count
  size=len(a);p=np.column_stack([a[:,0]-i*T,z,-a[:,1]+j*T]).astype('f4')
  q=np.empty((size,4),'u1');q[:,0]=rank;q[:,1]=lanes+flags;q[:,2]=round(min(255,max(1,width*4)));q[:,3]=cut
  colors=np.empty((size,4),'u1');colors[:,:3]=col[rank];colors[:,3]=255
  v.append(p);ix.append(indices.astype('u4').ravel()+count);t.append(uv.astype('f4'));attrs.append(q);paint.append(colors)
  count+=size
 def strip(oid,g,a,rank,width,level,ends,lanes,drive,clear,speed,L,dist0):
  nonlocal mileage
  diff=np.diff(a,axis=0);mag=np.linalg.norm(diff,axis=1)
  if (mag<.01).any():
   a=a[np.r_[True,mag>.01]]
   if len(a)<2:return
   diff=np.diff(a,axis=0);mag=np.linalg.norm(diff,axis=1)
  dist=dist0+np.r_[0,np.cumsum(mag)];mileage+=dist[-1]-dist0;visible[rank]+=1
  # Use a clipped miter join at bends, avoiding bowties at sharp transitions.
  unit=diff/mag[:,None]
  u0=np.vstack([unit[0],unit]);u1=np.vstack([unit,unit[-1]])
  tan=norm(u1+u0);outward=tan[:,::-1]*[1.,-1.]
  joins=np.clip((u1*tan).sum(1),.794,1)
  half=width*.5;curb=0
  if not level and 4<=rank<=7 and width>4.54:
   curb=min(width*.142,1.64) if rank>4 else .69
  if width>24:cross=7
  elif width>=9 or (not level and width>6):cross=3
  else:cross=2
  if level:cross=2
  points=np.linspace(-half-curb,half+curb,cross)
  B=(a[:,None,:]+outward[:,None,:]*(points[None,:,None]/joins[:,None,None])).reshape(-1,2)
  # Slight priority offset. Ground follows the exact triangle sampler. Elevated tops use centerline elevation.
  eps=.034+.009*rank if rank<=12 else .052
  if level:
   heights=surface(h,a,oid,level,ends,dist,L)
   spans.add(oid,rank,level,width,a,B,heights,troads.get(oid))
   y=heights.repeat(cross)
  else:
   y=sample(h,*B.T)+eps
   heights=(y.reshape(-1,cross).mean(1) if cross==2 else y[cross//2::cross])
  index=np.arange(len(B),dtype='u4').reshape(-1,cross)[:-1,:-1].ravel()
  tri=index[:,None]+np.array([0,1,cross,1,1+cross,cross])[None,:]
  # Right is positive across the road. Reverse winding handled by front-facing normals.
  uv=np.column_stack([dist.repeat(cross),np.tile(points,len(dist))])
  cutpoints=joints.get(ref(oid,g)) if 4<=rank<=7 and not level else None
  limits=np.minimum(signed(dist,cutpoints),24.)
  if clear[0]:limits=np.minimum(limits,dist-clear[0])
  if clear[1]:limits=np.minimum(limits,L-clear[1]-dist)
  # Store a clamped signed distance so interpolated stripes end near a junction.
  skip=np.rint(np.clip(6*limits+74,0,255)).astype('u1').repeat(cross)
  flags=16*int(drive!=0)+32*int(level>0)+64*int(drive<0)+128*int(curb>0)
  if oid in troads:overlaps[troads[oid]].append([sum(o.size for o in ix),int(tri.size)])
  mesh(B,y,uv,tri,rank,width,lanes,flags,skip)
  seed=zlib.crc32(oid.encode());rng=random.Random(seed)
  def locate(s,dx=0):
   index=min(len(mag)-1,max(0,np.searchsorted(dist,s,'right')-1))
   dir=unit[index];x,n=a[index]+(s-dist[index])*dir+np.array([dir[1],-dir[0]])*dx
   z=heights[index]+(heights[index+1]-heights[index])*(s-dist[index])/mag[index]
   return x,n,z,math.atan2(-dir[1],dir[0])
  # Each item has a stable position when streamed from different viewpoints and neighbouring cells.
  if level and width>=2.3 and rank not in (11,12):
   for m in range(len(a)-1):
    le=mag[m];theta=math.atan2(-unit[m,1],unit[m,0])
    if le<.42:continue
    for side in (-1,1):
     off=side*(half-.132)
     x=(a[m,0]+a[m+1,0])*.5+unit[m,1]*off;n=(a[m,1]+a[m+1,1])*.5-unit[m,0]*off
     prop(x,n,(heights[m]+heights[m+1])*.5,theta,5,heights[m+1]-heights[m],le+.08,rank)
   if rank>=4:
    for jn in np.arange(math.floor(max(12,dist[0])/28)*28+14,dist[-1],28):
     if jn<dist[0] or jn>dist[-1] or jn>L-6:continue
     x,n,z,theta=locate(jn);base=float(sample(h,x,n))
     if z-base>2.8:prop(x,n,z,theta,6,z-base,width,level)
  if rank==10 and L>=31:
   for s0 in range((int(dist[0])//53)*53+25,int(dist[-1]),53):
    if s0>dist[0]:
     x,n,z,t=locate(s0)
     prop(x,n,z,t,7,rng.random(),width,level)
  def occupied(value,extend):
   if cutpoints is None:return False
   j=np.searchsorted(cutpoints[:,0],value)
   for at in range(max(0,j-2),min(j+2,len(cutpoints))):
    if abs(cutpoints[at,0]-value)<cutpoints[at,1]+extend:return True
   return False
  urban=abs((a[0,0]-2200)/25000)**2+abs((a[0,1]+2900)/24000)**2<1.
  if not (4<=rank<=9) or L<14 or width<4.32:return
  # Road lighting points where no actual node exists are a display inference.
  if rank>=5 and (rank>=7 or urban):
   spacing=36 if rank>=8 else 31
   start=seed%spacing
   begin=start+max(0,math.ceil((dist[0]-start)/spacing))*spacing
   for m in range(begin,math.ceil(dist[-1]),spacing):
    if m<max(2,clear[0]) or m>L-max(2,clear[1]):continue
    if occupied(m,1.607):continue
    sign=-1 if drive==-1 else 1
    if drive==0 and (m//spacing)%2:sign=-1
    x,n,z,t=locate(m,sign*(half+(.38 if not level else -.28)))
    prop(x,n,z if level else float(sample(h,x,n)),t,4,rng.random(),sign*width,rank)
  if lanes>width/2.25 or rank==4 and L<42:return
  # Seeded, non-live lane traffic. No route or safety interpretation.
  space=(43 if urban else 89)*(1.35 if rank>7 else 1. if rank>4 else 2.16)
  laneWidth=(width-.5)/lanes
  for lane in range(min(6,lanes)):
   dir=drive if drive else 1 if lane>=lanes//2 else -1
   src=random.Random((seed+lane*3719)&0xffffffff)
   phase=src.random()*space
   start0=max(0,math.floor((dist[0]-phase)/space))
   last=math.floor((dist[-1]-phase)/space)+1
   for q in range(start0,last+1):
    rr=random.Random(seed+q*5479+lane*3719)
    s0=phase+q*space+rr.random()*(space-16)*.87
    if s0<max(dist[0],7.,clear[0]+5.5) or s0>=min(dist[-1],L-max(6.,clear[1]+5.5)):continue
    side=laneWidth*(lane+.5-lanes*.5)+rr.uniform(-.085,.085)
    x,n,z,t=locate(s0,side)
    if not level:z=eps+float(sample(h,x,n))
    chance=rr.random();kind=3 if rank>=7 and chance>.937 else 2 if rank>=5 and urban and .2<chance<.236 else 1
    if kind in (2,3) and laneWidth<2.6:kind=1
    if occupied(s0,2.729 if kind==1 else 6.192):continue
    prop(x,n,z,t if dir>0 else t+math.pi,kind,rr.random(),laneWidth,rank)
 for oid,g,rank,w,layer,ends,lane,drive,clear,speed in records:
  if g.is_empty:continue
  if k=="-6_8" and oid=="w772750683":
   from zq_layout import revised
   g=revised(oid,g);clear=(clear[0],7.3)
  L=g.length
  if L<.26:continue
  step=14 if layer else 12 if rough else 8
  if rank>=11 or w>23:step=7.
  if rank==10:step=12
  use=g if clip.covers(g) else g.intersection(clip)
  for part in parts(use,'LineString'):
   if part.length<.16:continue
   A=s.get_coordinates(s.segmentize(part,step))
   dist0=0 if use is g else g.project(s.Point(A[0]))
   strip(oid,g,A,rank,w,layer,ends,lane,drive,clear,speed,L,dist0)
 spans.write()
 # A continuous, unmarked asphalt patch covers all ground-level arms.
 # Match asphalt to the highest-priority road at each intersection.
 # A single display colour used to leave dark boxes on local roads.
 for cls in sorted(set(rank for face,rank in patches)):
  buf=conform([patch for patch in patches if patch[1]==cls])
  if buf:
   pos,tri=buf
   mesh(pos,sample(h,*pos.T)+.136,np.zeros_like(pos),tri,16,0.,1,0,0)
   paint[-1][:,:3]=col[cls]
 # Mapped items: snap signals to outside of carriageway, zebra aligned across it.
 for x,n,dx,dn,w,rank,sg,kind,oid,title,oneway in points:
  if not (l<=x<r and b<=n<u):continue
  theta=math.atan2(-dn,dx)+(math.pi if sg<0 else 0)
  y=float(sample(h,x,n))
  if kind=='crossing':
   cols=min(17,max(3,2*round(w/6)+1))
   a=np.array([x,n]);tan=np.array([dx,dn]);right=np.array([dn,-dx])
   wide=min(5.,max(2.95,w*.354));half=w*.473
   along=np.linspace(-wide/2,wide/2,3);across=np.linspace(-half,half,cols)
   U,V=np.meshgrid(along,across,indexing='ij')
   uv=np.column_stack([U.ravel(),V.ravel()]);B=a+uv@np.array([tan,right])
   Z=sample(h,*B.T)+.176
   index=np.arange(len(B),dtype='u4').reshape(-1,cols)[:-1,:-1].ravel()
   tri=index[:,None]+np.array([0,1,cols,1,cols+1,cols])[None,:]
   mesh(B,Z,uv,tri,15,w,1,0,0)
  seed=(zlib.crc32(oid.encode())&65535)/65536
  prop(x,n,y,theta,TAGS[kind],seed,w,rank,[oid,title])
 # Test motor vehicle locations against crossing and road furniture positions. Exclude those on zebra stripes.
 if things:
  from scipy.spatial import cKDTree
  q=np.asarray(things,'<f4')
  markers=q[q[:,4]==10]
  if len(markers):
   positions=np.where(q[:,4]<=3)[0]
   if len(positions):
    d,_=cKDTree(markers[:,[0,2]]).query(q[positions][:,[0,2]])
    q[positions[d<6.7],4]=0 # keep index stability for auxiliary names
  # Keep centreline lanes but remove decorative poles and vehicles which
  # would collide with the modelled toll islands. Detailed lanes add their own traffic.
  for roof in canopies:
   x,n=roof['anchor'];co=math.cos(roof['angle']);sn=math.sin(roof['angle'])
   a=q[:,0]+i*T-x;b=j*T-q[:,2]-n
   dx=np.abs(a*co+b*sn);dy=np.abs(-a*sn+b*co-roof['axis'])
   zone=(dx<roof['width']*.5+1.45)&(dy<max(24.,roof['depth']*.5+14.7))
   above=q[:,1]-float(sample(h,x,n))
   mask=(q[:,4]<=4)|(q[:,4]==6)|(q[:,4]==13)
   if roof.get('deck'):
    zone&=(above>2.4)
    mask|=(q[:,4]==5)&(dy<17.1)
   elif roof.get('over'):zone&=((above<4.)|(q[:,4]==6))
   q[zone&mask,4]=0
  things=q
 if v:
  m=GLB(dict(tile=k,material='road metric UV, see transport.py'))
  mat=m.material('Rail and street network',twoside=True)
  xyz=np.concatenate(v);indices=np.concatenate(ix)
  normal=np.zeros_like(xyz);normal[:,1]=1
  m.mesh('Routes_'+k,xyz,indices,mat,normals=normal,colors=np.concatenate(paint),uv=np.concatenate(t),translate=[i*T,0,-j*T],extras=({'overlaps':overlaps} if overlaps else None))
  m.j['meshes'][0]['primitives'][0]['attributes']['_LANE']=m.acc(np.concatenate(attrs))
  tr=m.write(out/(k+'.glb'))
  np.asarray(things,'<f4').tofile(out/(k+'.bin'))
  dump(out/(k+'.json'),aux)
  kinds=Counter(map(int,things[:,4])) if len(things) else {}
  return [k,tr,len(things),round(mileage,3),kinds,visible]
 return [k,0,0,0,{},{}]
def run():
 out.mkdir(exist_ok=True,parents=True)
 keys=list(read('checks/v2/transport_sources.json')['tiles'])
 keys.sort(key=lambda k:sum(int(x)**2 for x in k.split('_')))
 if 'trial' in sys.argv:keys=['0_0','0_-1','0_-2','1_0','1_-1','-11_6','9_-9','-10_7']
 if 'keys' in sys.argv:keys=sys.argv[sys.argv.index('keys')+1:]
 t0=now();rs=[];counts=Counter();features=Counter()
 with ProcessPoolExecutor(5,initializer=init) as pool:
  for j,r in enumerate(pool.map(one,keys,chunksize=1)):
   if j<8 or j%50==0:print(j,r[:4],round(now()-t0,2))
   rs.append(r);counts.update(r[4]);features.update(r[5])
 idx={item[0]:item[1:4] for item in rs if item[1]}
 totals=[len(idx),sum(a[1] for a in rs),sum(a[2] for a in rs),round(sum(a[3] for a in rs),2)]
 print(totals,counts)
 if 'keys' not in sys.argv and 'trial' not in sys.argv:
  dump('city/v2/transport.json',idx)
  dump('checks/v2/transport.json',dict(summary=totals,props=counts,ribbons=features,tiles=idx),True)
if __name__=='__main__':run()
