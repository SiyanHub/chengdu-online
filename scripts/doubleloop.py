"""郫都双环。Offset ribbon sampled from relation r21128150, using
matched plan stations. The real rooftop walkway is reported as ~2.4km,
the two routes in this interpretation follow the roof edges.
"""
from sitework import *
from stock import stock
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
X=-22045;N=15165
ids=['r21128148','r21128149','r21128150']
planids=[f'w13036935{j}' for j in range(62,76)]+['w1413613018']
DARK=0x233544;GLAZE=0x335467;PEARL=0xE3E6E3;SLAB=0xD9DBD5;ICE=0xBACBD0
IRON=0x6C838D;PATH=0xAB413A;PAV=0x939796
COOL=(.717,.84,1)
ANGLE=-.322
def model():
 data={r[1]:r for r in stock('-5_4')[0] if r[1] in ids+planids}
 return data
class Spine:
 def __init__(self,g):
  q=np.array(g.geoms[0].simplify(.89).exterior.coords)-[X,N]
  assert len(q)==96 and q[0,0]<-260
  pairs=[(82,81),(83,80),(84,79),(85,78),(86,77),(87,76),(88,75),(89,74),(90,73),(91,71),(92,70),(93,69),(94,68),(0,67),(1,65),(2,64),(3,63),(4,62),(5,61),(6,60),(7,59),(9,58),(10,57),(11,56),(12,55),(14,53),(16,52),(17,51),(18,50),(19,49),(20,47),(21,45),(22,44),(23,43),(24,42),(25,40),(26,39),(27,38),(28,37),(29,36),(30,35),(31,34),(32,33)]
  a,b=q[np.array(pairs).T]
  xy=(a+b)*.5
  est=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
  ref=CubicSpline(est,xy,axis=0)
  u=np.linspace(0,est[-1],1651)
  c=gaussian_filter1d(ref(u),7,axis=0,mode='nearest')
  c[0]=xy[0];c[-1]=xy[-1]
  # Remove tiny discontinuities at the join between sparse stations.
  arclen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  self.l=arclen[-1]
  self.xy=CubicSpline(arclen,c,axis=0)
  edge=np.gradient(c,axis=0)
  normal=np.c_[-edge[:,1],edge[:,0]]/np.linalg.norm(edge,axis=1)[:,None]
  self.normal=CubicSpline(arclen,gaussian_filter1d(normal,7,axis=0,mode='nearest'),axis=0)
  self.normalization=arclen;self.knots=np.interp(est,u,arclen)
  # Measure the left and right half-widths by intersecting the source polygon
  # with each normal. Ignore distant portions on the far side of each court.
  local=affinity.translate(g,-X,-N)
  widths=[]
  for pt,vec in zip(c,normal):
   line=sh.LineString([pt-vec*31,pt+vec*31])
   paths=list(sh.get_parts(local&line))
   if paths:
    seg=min(paths,key=lambda s:s.distance(sh.Point(*pt)))
    width=(sh.get_coordinates(seg)-pt)@vec
    widths.append([float(width.max()),-float(width.min())])
   else:widths.append([12.5,12.5])
  widths=gaussian_filter1d(np.clip(widths,10.6,22.),12,axis=0,mode='nearest')
  self.width=CubicSpline(arclen,widths,axis=0)
  self.zero=arclen[np.argmin(np.square(c).sum(axis=1))]
  self.west=arclen[np.argmin(np.square(c-[-240,73]).sum(axis=1))]
  self.east=arclen[np.argmin(np.square(c-[240,-84]).sum(axis=1))]
  self.calc()
 def calc(self):
  b=self.zero
  z=[(0,8.52),(46,18.63),(113,26.15),(182,31.935),(237,33.014),(315,35.656),(402,41.731),(491,48.159),(552,50.02),(585,49.513),(650,49.256),(700,50.374),(766,51.436),(835,47.211),(902,43.338),(972,40.623),(1050,37.341),(1131,30.367),(1196,20.103),(self.l,9.136)]
  self.z=PchipInterpolator(*zip(*z))
  # Station numbers are along the curve, not Cartesian distances.
  self.spans=[(0,86),(99,self.west-46.4),(self.west+46.4,392),(407,472),(484,b-57.5),(b+57.5,756),(769,832),(849,self.east-51.7),(self.east+51.7,1113),(1125,self.l)]
  self.gaps=[(a[1],c[0]) for a,c in zip(self.spans,self.spans[1:])]
 def at(self,u,v=0,off=0):
  # v=1 at left, -1 at right. off is in metres, positive to the left.
  c=self.xy(u);w=self.width(u);d=self.normal(u)
  z=np.where(np.asarray(v)>=0,w[...,0],w[...,1])*v+off
  return c+np.expand_dims(z,axis=-1)*d
 def pt(self,s,v,h,off=0):
  x,y=self.at(s,v,off);return (x,y,h)
 def tangent(self,u):
  a,b=self.normal(u);return atan2(-a,b)
 def test(self,g):
  r=np.linspace(0,self.l,650);poly=sh.Polygon(np.vstack([self.at(r,-1),self.at(r[::-1],1)]))
  src=affinity.translate(g,-X,-N)
  print('s',round(self.l,2),self.zero,self.west,self.east,'area',poly.area,'overlap',poly.intersection(src).area/poly.union(src).area,'interior diff',poly.hausdorff_distance(src))
  for u in np.arange(0,self.l,50):print(round(u),*np.round(self.xy(u)).astype(int),*np.round(self.width(u)).astype(int))
if __name__=='__main__' and 'test' in __import__('sys').argv:
 r=model();s=Spine(r[ids[-1]][0]);s.test(r[ids[-1]][0])


def emit(p,vs,color,lit=BLANK,m=METAL):
 if len(vs)==4:p.q(*vs,color,lit,m)
 else:p.tri(*vs,color,lit,m)
def striprow(p,lo,hi,c,lit=BLANK,m=METAL,smooth=True):
 # light utility for a pair of matched strips
 p.loft([lo,hi],c,lit,m,smooth)
def body(p,s,seq,number,fly=False):
 rng=random.Random(12651+number+fly*31)
 u,v=seq;long=v-u>21.
 segments=max(4,int(ceil((v-u)/(2.65 if long else 1.929))))
 t=np.linspace(u,v,segments+1);z=s.z(t)
 thickness=12.026 if fly and long and number!=4 else 6.985 if fly and long else 20.34
 floor=lambda i:np.minimum(np.maximum(z-thickness,8.975),z-5.63) if fly else np.zeros_like(t)-2
 bottom=floor(0)
 n=max(1,round(float(np.max(z-bottom))/3.75))
 alpha=np.zeros(len(z))
 if not fly:n=max(2,min(14,round(float(z.max()/3.75))))
 roll=np.linspace(0,1,len(t))
 # Slab floors follow roof curvature near the tip; the bright belt line defines
 # a continuous ascending terrace, unlike a series of disconnected boxes.
 left=s.at(t,1);right=s.at(t,-1)
 a,b=left.copy(),right.copy()
 yaw=s.normal(t)
 # Don't present recesses as windows into the building behind.
 def point(Q,j,h):return (*Q[j],float(h))
 def row(Q,h):return np.column_stack([Q,np.broadcast_to(h,len(Q))])
 if fly:
  striprow(p,row(left,bottom),row(right,bottom),0x838C8E,bulb(COOL,.137))
  # White longitudinal box girders and expansion joints
  for dx in [-.79,-.433,0,.433,.79]:
   Q=s.at(t,dx)
   striprow(p,row(Q-yaw*.223,bottom-.22),row(Q+yaw*.223,bottom-.22),SLAB,bulb(WHITE,.135))
  for j in range(1,segments,3):p.beam(point(left,j,bottom[j]-.16),point(right,j,bottom[j]-.16),.342,.534,0xA9ADAA,bulb(COOL,.071),METAL)
 else:
  # A darker recessed commercial lobby behind double-height colonnades.
  striprow(p,row(a,bottom),row(b,bottom),0x57626A)
 for sign,Q in ((1,a),(-1,b)):
  def path(h,d=0):return row(Q+yaw*sign*d,h)
  def ribbon(h1,h2,off1,off2,c,lit=BLANK,m=METAL):
   striprow(p,path(h1,off1),path(h2,off2),c,lit,m)
  # Main glazing. Modulate the last few rows under an inclined terrace.
  for i in range(n):
   k=i/n
   if fly:
    low=bottom+(z-bottom)*k
    high=bottom+(z-bottom)*(i+1)/n
   else:
    # Keep the floor-to-floor height near 3.75 m and put stepped bays
    # underneath the rising roof. The first level extends to the actual terrain.
    low=np.minimum(z-.24,5.49+(i-1)*3.671) if i else bottom
    high=np.minimum(z-.22,5.49+i*3.671) if i<n-1 else z-.22
   if not fly and i==0:
    high=np.maximum(high,4.857)
   valid=(high-low)>.14
   if not valid.any():continue
   depth=-.933 if i==0 and not fly else -.488
   if not long:depth-=.823
   edge=bulb(COOL,.103)
   foot=path(low,depth);head=path(high,depth)
   shade=rng.uniform(.884,1.023)
   for j in range(segments):
    if not (valid[j] or valid[j+1]):continue
    if j%3==0:
     warm=bulb(rng.choice(PALETTE),rng.uniform(.129,.509)) if rng.random()<(.196 if i else .641) else bulb(COOL,rng.uniform(.009,.063))
    c=scaled(GLAZE if long else 0x1A3746,shade*rng.uniform(.78,1.039))
    emit(p,(foot[j],foot[j+1],head[j+1],head[j]),c,warm,GLASS)
   if not fly and i==0:
    for j in range(0,len(t),3):
     loc=Q[j]-yaw[j]*sign*.53
     p.block(*loc,1.919,.859,.963,7.986,0xC4CED0,bulb(WHITE,.233),MARBLE,a=s.tangent(t[j]))
   # expressed steel bands; the fascia returns all the way to the glass.
   if not i and not fly:continue
   H=np.minimum(high-low,np.full_like(z,1.112 if long else .733))
   under=low+H*.03
   exposed=PEARL if long else 0x889EA7
   ribbon(under,under+H*.94,-.023,-.023,scaled(exposed,shade),bulb(COOL,.195 if long else .078))
   ribbon(under,under-.008,depth-.051,.01,0x7E8E94,bulb(COOL,.034))
   ribbon(under+H*.94,under+H,depth-.039,.012,0xC2D2D2,bulb(COOL,.148))
   ribbon(under+H*.726,under+H*.872,.003,.004,PALE,bulb(WHITE,.732 if long else .116),LED)
   if i and not i%4:ribbon(under+H*.04,under+H*.29,.02,.025,0x9EB1BC,bulb(COOL,.354))
  # Glazing fins, recessed vertical mullions, and spandrel cap
  for j in range(len(t)):
   h0=bottom[j];h1=z[j]
   a1,b1=Q[j]-yaw[j]*sign*.396
   p.block(a1,b1,(h1+h0)*.5,.093,.21,h1-h0,IRON,bulb(COOL,.119),METAL,s.tangent(t[j]))
   if j%7==0 and j>0 and j<len(t)-1:
    p.block(a1,b1,(h1+h0)*.5,.372,.249,h1-h0,0x657D86,bulb(COOL,.128),METAL,s.tangent(t[j]))
  ribbon(z-1.081,z+.115,-.024,.199,PEARL,bulb(WHITE,.293))
  ribbon(z-.134,z+.202,.199,.217,0xEEF3EE,bulb(WHITE,.982),LED)
  ribbon(z-1.075,z-1.081,-.956,-.023,0xB0B6B4,bulb(WHITE,.145))
 # Return walls perpendicular to the curve at the ends of the towers.
 for end in (0,-1):
  j=end;h0=bottom[j];h1=z[j]
  P=point(a,j,h0);Q=point(b,j,h0)
  p.q(P,Q,point(b,j,h1),point(a,j,h1),0x364E57,bulb(COOL,.068),GLASS)
  if fly:continue
  outward=1 if j==-1 else -1
  norm=s.normal(t[j]);vec=np.array([norm[1],-norm[0]])*outward
  A=a[j]+vec*.11;B=b[j]+vec*.11
  # Framed square ends that are visible under the sky bridges only.
  for k in np.linspace(0,1,11):
   pt=A*(1-k)+B*k
   p.block(*pt,(h0+h1)*.5,.253,.321,h1-h0,0xBACACF,bulb(COOL,.175),METAL,s.tangent(t[j]))
  for h in np.arange(5.49,h1-1,3.671):p.beam((*A,h),(*B,h),.262,.988,SLAB,bulb(COOL,.216),METAL)
  p.beam((*A,h1-.39),(*B,h1-.39),.404,.89,PEARL,bulb(WHITE,.359),METAL)
def promenade(p,s):
 p.section('双廊道 · 白色铝板、绿化和红色步道',STONE)
 t=np.linspace(0,s.l,617)
 z=s.z(t)
 normals=s.normal(t)
 def row(side,off,h):
  return np.column_stack([s.at(t,side,off),z+h])
 def belt(side,ia,ib,za,zb,c,lit=BLANK,m=STONE):
  striprow(p,row(side,side*ia,za),row(side,side*ib,zb),c,lit,m)
 striprow(p,row(-1,-.18,0),row(1,.18,0),0xA29D91,bulb(WHITE,.055),MARBLE)
 for side in [-1,1]:
  belt(side,-.312,.307,.197,.196,SLAB,bulb(WHITE,.332))
  belt(side,-.492,-.492,.015,.692,0xCED5CF,bulb(WHITE,.21))
  belt(side,.183,.172,.198,1.041,0xE4E6E2,bulb(COOL,.186))
  belt(side,.196,-.512,1.032,1.062,PEARL,bulb(WHITE,.58))
  belt(side,-.61,-3.614,.097,.097,PATH if side==1 else 0xBAB2A1,bulb(AMBER,.151 if side==1 else .069),CERAMIC)
  for v in [-.73,-3.516]:
   belt(side,v-.039,v+.039,.132,.133,0xF3DCC0,bulb(WHITE,.261),LED)
  belt(side,-3.754,-5.43,.164,.173,0x546A39,bulb(WHITE,.036),FOLIAGE)
  belt(side,-3.642,-3.72,.1,.23,PEARL,bulb(WHITE,.169))
  belt(side,-5.468,-5.554,.14,.252,SLAB,bulb(WHITE,.184))
  # White upper frame of the rooftop path.
  u=row(side,-.088*side,2.223);low=row(side,.053*side,1.02)
  striprow(p,u,u+[0,0,.201],0xE8E8E4,bulb(WHITE,.491))
  for j in range(1,len(t)-1,2):
   p.beam(low[j],u[j],.101,.134,ICE,bulb(WHITE,.291),METAL)
  striprow(p,low+[0,0,.264],low+[0,0,.322],SILVER,bulb(WHITE,.217))
  t0=row(side,side*-3.578,2.863);t1=row(side,.109*side,2.443)
  for v in (.0,.215,.475,.72,1.):
   line=t0*(1-v)+t1*v
   striprow(p,line,line+[0,0,.126],0xC9D4D7,bulb(COOL,.159))
  for j in range(0,len(t),3):
   p.beam(t0[j],t1[j],.197,.213,PEARL,bulb(WHITE,.34),METAL)
   foot=t0[j]-[0,0,2.72]
   p.beam(t0[j],foot,.126,.155,ICE,bulb(WHITE,.17),METAL)
   p.beam(t1[j],low[j],.143,.167,ICE,bulb(WHITE,.143),METAL)
  # transverse expansion joints in garden paths
  for j in range(2,len(t),13):
   u=t[j];p.beam(s.pt(u,side,z[j]+.161,-side*.614),s.pt(u,side,z[j]+.161,-side*3.612),.045,.042,0x54443D,m=METAL)

def roof_plants(p,s):
 rng=random.Random(95732)
 p.section('屋面 · 观景平台与盆景',METAL)
 for i,u in enumerate(np.linspace(22,s.l-19,24)):
  w0=min(s.width(u))-6.573;z=float(s.z(u))
  a=s.tangent(u);x,y=s.at(u)
  side=(-1)**i
  # Raised planters follow the actual slope of the parapet.
  for dx,sg in [(-2.38,1),(2.361,-1)]:
   v=u+dx
   xx,yy=s.at(v,0,side*w0*.69)
   h=float(s.z(v))
   p.revolve(xx,yy,[(h-.33,1.691),(h+.394,1.873),(h+.48,1.967),(h+.518,1.77)],0xABA394,bulb(WHITE,.098),STONE,N=13,d=.861)
   p.ellipsoid(xx,yy,h+.43,1.816,1.572,.251,0x465D36,bulb(COOL,.045),FOLIAGE,11,5)
   mid=(xx+.245,yy-.058,h+1.64);pt=(xx-.284,yy+.26,h+2.85)
   p.line([(xx,yy,h+.52),mid,pt],.114,0x614434,m=WOOD)
   for j in range(5):
    r=rng.uniform(.59,1.31);t=j*2.517
    target=xx+r*cos(t),yy+r*sin(t),h+1.93+j*.235
    p.pipe(mid,target,.088,0x74543C,m=WOOD,N=5,caps=False)
    p.ellipsoid(*target,rng.uniform(.939,1.22),rng.uniform(.766,1.268),rng.uniform(.435,.768),rng.choice([0x4D662F,0x657743,0x536834,0x666D37]),bulb(WHITE,.055),FOLIAGE,N=8,K=4,smooth=False)
  p.ellipsoid(x,y,z+.539,1.018,1.204,.769,0x665E53,bulb(AMBER,.12),STONE,8,4,smooth=False)
  for v in (-5.21,5.21):
   xx,yy=s.at(u+v,0,-side*.001);h=float(s.z(u+v))
   p.block(xx,yy,h+.246,.473,5.384,.455,0x72604C,bulb(AMBER,.135),WOOD,a=a)
   p.block(xx,yy,h+.473,.592,5.439,.174,0xBD9265,bulb(AMBER,.26),WOOD,a=a)
 p.section('屋面 · 机房花园与光伏组件',METAL)
 for i,(a,b) in enumerate(s.spans):
  u=a+(b-a)*.641
  ang=s.tangent(u);x,y=s.at(u);z=float(s.z(u))
  roofh=z+min(3.963,1.939+float(abs(s.z(u+7)-z)))
  p.block(x,y,(z-1.795+roofh)/2,14.851,10.333,roofh-z+1.795,0xA4B0B3,bulb(WHITE,.117),METAL,a=ang)
  p.block(x,y,roofh+.094,15.13,10.657,.175,0xCACEC9,bulb(WHITE,.114),MARBLE,a=ang)
  for side in [-1,1]:
   rect(p,x,y,ang,0,side*5.223,roofh-1.038,13.27,.169,1.886,0x354B55,bulb(COOL,.072),GLASS)
   for k in range(10):rect(p,x,y,ang,0,side*5.35,roofh-1.826+k*.178,13.34,.157,.068,SILVER,bulb(COOL,.142),METAL)
  for q in range(3):hvac(p,*axis(x,y,ang,q*4.425-4.425,.14),roofh+.12,ang,width=3.165,depth=5.562,h=1.32)
 for j,(a,b) in enumerate(s.gaps):
  if b-a<45:continue
  for u in np.arange(a+7,b-3,4.991):
   r=(.425 if j==4 else .679)*float(min(s.width(u)))
   for v in np.linspace(-r,r,7):
    x,y=s.at(u,0,v);a0=s.tangent(u);z=float(s.z(u))
    p.block(x,y,z+.247,4.786,2*r/6-.087,.352,0x919597,bulb(WHITE,.056),METAL,a=a0)
    p.block(x,y,z+.456,4.568,2*r/6-.25,.112,0x34465B,bulb(BLUE,.056),GLASS,a=a0)
    rect(p,x,y,a0,0,0,z+.521,.05,2*r/6-.094,.059,0xC3BFAF,bulb(WHITE,.055),METAL)
def inner(m,records):
 for oid in planids:
  g0,ref,title,h,b,source,lvl,use,point,t=records[oid]
  isround=oid=='w1413613018'
  name='圆形门厅' if isround else '庭院展厅' if oid in planids[:4] else '配套楼'
  p=Place(*g0.centroid.coords[0])
  g=sh.simplify(into(g0,p),.274,preserve_topology=True)
  p.section('围护面 · '+name,GLASS)
  ribbon=oid==planids[1]
  for j,(a,c) in enumerate(edge_loop(g)):
   if hypot(a[0]-c[0],a[1]-c[1])<.026:continue
   screen(p,a,c,-1.687,h-.413,max(1,lvl),2.04,0x426776,0x789199,0xC6D1CD,.766,.09,.193,5,glow=.637,seed=18+j,edge=(.086,.102,.115))
   for z in np.linspace(0,h-.624,lvl+1)[1:]:side_line(p,a,c,.232,.416,.366,0xD6D9D6,z,bulb(COOL,.328))
  p.section('露台 · 檐口和灯带',STONE)
  p.extrude(g,h-.58,h-.062,0x608141 if ribbon else 0xADB0A8,bulb(WHITE,.083),FOLIAGE if ribbon else MARBLE)
  perimeter(p,g,h-.389,.543,.676,PEARL,bulb(WHITE,.269),METAL)
  perimeter(p,g,h+.071,.581,.123,0xE3DFD0,bulb(WHITE,.563),LED)
  if isround:
   p.extrude(g.buffer(-.857),h,h+.2,0xDBDCD7,bulb(WHITE,.124),MARBLE)
   p.extrude(g.buffer(-4.253),h+.19,h+.379,0x335974,bulb(BLUE,.18),GLASS)
  if not isround and not ribbon and oid not in planids[:4]:
   pt=g.buffer(-3.931).representative_point()
   if not pt.is_empty:
    for u in [-2.224,2.224]:
     hvac(p,pt.x+u,pt.y,h-.074,angle=ANGLE,width=2.99,depth=5.133,h=1.028)
  p.export(m,'双环园区 · '+name,oid=oid,use='commercial',span=h,area=round(g0.area,2),floors=lvl,key='-5_4',source='floor',replaces=[oid],basis='OSM 标注层数换算',detailText='依地图轮廓、朝向与楼层建模。外墙和屋顶附件为外观估算。')
def garden(p,s,r):
 p.section('双环外部 · 园区树阵与铺装',MARBLE)
 campus=sh.union_all([into(r[k][0],p) for k in planids+ids[2:]]).buffer(.126)
 local=sh.concave_hull(campus,ratio=.275).buffer(10.14,quad_segs=5)
 roads=roadclip(p,'-5_4',outside(local,p),minRank=3,shoulder=-.075)
 ways=roadclip(p,'-5_4',outside(local,p),minRank=1,shoulder=-.032)
 solid=local-ways
 paths=sh.union_all([campus.buffer(4.21,quad_segs=6),roads.buffer(2.237,quad_segs=6)])
 drape(p,solid,.089,0x727B49,bulb(WHITE,.031),FOLIAGE)
 drape(p,paths.intersection(solid),.129,0xB9B5AA,bulb(WHITE,.093),MARBLE)
 islands=sh.simplify((solid-paths).buffer(-.51,quad_segs=4).buffer(.449,quad_segs=4),.383)
 drape(p,islands,.149,0x527141,bulb(WHITE,.036),FOLIAGE)
 coping(p,islands,.162,.173,.136,0xB5B6A1,bulb(WHITE,.072))
 # Main arrival circle and illuminated pedestrian refuges
 for q in sh.get_parts(roads.buffer(1.962,quad_segs=4).intersection(solid)):
  if q.area<30:continue
  edges=sh.boundary(q)
  if edges.geom_type=='MultiLineString':continue
  for u in np.arange(3.612,edges.length,28):
   v=edges.interpolate(u)
   if v.distance(campus)>1.261 and v.distance(roads)>.51:lightpost(p,v.x,v.y,p.surface(v.x,v.y),4.239)
 rg=random.Random(288)
 positions=[]
 grow=(islands.buffer(-1.583)&local.buffer(-3.99))-campus.buffer(5)
 sh.prepare(grow)
 for _ in range(2700):
  x,y=rg.uniform(-287,313),rg.uniform(-185,221)
  if not grow.contains(sh.Point(x,y)):continue
  if any(hypot(x-x1,y-y1)<6.71 for x1,y1 in positions):continue
  positions.append((x,y))
  tree(p,x,y,p.surface(x,y),rg.uniform(3.912,6.732),rg.uniform(1.72,2.578),rg.randrange(65535),rg.choice([0x456D3E,0x396740,0x57743A,0x557042]))
  if len(positions)>=104:break
 print('courts',len(positions),'plantings')
def groundside(p,s):
 p.section('地面 · 庭院与环行步道',STONE)
 # Existing street centre-lines retain priority at junctions.
 roads=find_in('road',(X-271,N-192,X+287,N+209))
 avoid=sh.union_all([into(v,p).buffer(7.1) for k,v in roads.items() if k.startswith('w145130')])
 def follow(sx,off,half,color,lum,mat,base=.211):
  t=np.linspace(0,s.l,445)
  low=s.at(t,sx,off*sx);hi=s.at(t,sx,(off+half)*sx)
  z=lambda pts:np.column_stack([pts,sample(ground(),*np.array([p.geo(*q) for q in pts]).T)-p.elev+base])
  a=z(low);b=z(hi)
  for i in range(len(t)-1):
   if avoid.intersects(sh.LineString((low[i],hi[i]))):continue
   p.q(a[i],a[i+1],b[i+1],b[i],color,lum,mat)
 for sx in (-1,1):
  follow(sx,.259,5.818,0xA19F93,bulb(WHITE,.068),MARBLE,.269)
  follow(sx,6.118,1.252,0x486036,bulb(WHITE,.026),FOLIAGE,.233)
  follow(sx,7.348,3.664,PATH,bulb(AMBER,.059),CERAMIC,.286)
  for h in [7.39,10.812]:follow(sx,h,.116,0xD9C9A8,bulb(WHITE,.235),METAL,.304)
  for u in np.arange(18,s.l,18.411):
   x,y=s.at(u,sx,sx*6.8)
   if avoid.distance(sh.Point(x,y))<.42:continue
   z=p.surface(x,y)
   p.block(x,y,z+.484,.189,.189,1.02,0x353F41,bulb(AMBER,.022),METAL)
   p.block(x,y,z+.96,.237,.237,.242,0xF6DBA3,bulb(WHITE,2.01),LED)
def assemble():
 r=model();g=r[ids[-1]][0];s=Spine(g)
 m=GLB();p=Place(X,N)
 for i,seq in enumerate(s.spans):
  p.section('弧形办公楼 '+str(i+1).zfill(2),GLASS)
  body(p,s,seq,i)
 for i,seq in enumerate(s.gaps):
  p.section(('大跨度连廊 ' if seq[1]-seq[0]>24 else '短连廊 ')+str(i+1).zfill(2),GLASS)
  body(p,s,seq,i,True)
 promenade(p,s)
 roof_plants(p,s)
 garden(p,s,r)
 groundside(p,s)
 p.export(m,'成都国盾融合创新中心 · 双环',oid=ids[-1],key='-5_4',use='commercial',span=52.5,floors=14,area=round(g.area,2),source='floor',replaces=ids+['c3889890','c3890001','c3890003','c3890010'],basis='14 层 × 3.75 米估算',detailText='按平面拟合双环曲线和十段弧形楼体。连廊开口、红色步道、24 处屋顶景观和光伏板参考现场报道与航拍。檐高、连廊位置和坡度属估算，屋面设备另计。')
 inner(m,r)
 publish(m,'doubleloop')
if __name__=='__main__' and 'test' not in __import__('sys').argv:assemble()