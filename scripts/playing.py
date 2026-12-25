"""Outdoor sports layouts in the planes of the published OSM activity areas.
The area, orientation and type are observations. Fitting stripes, surface
palette, number of individual courts in grouped pitches and equipment to
rule dimensions is interpretation. No venue is certified for competition.
"""
from sitework import *
from base import data,read,dump,tid,tile_of,T,parts,Counter,defaultdict,now,save,num
from glb import GLB,linear
from stock import stock
from concurrent.futures import ProcessPoolExecutor
from math import acos
import sys
ROOT=Path('city/v2/sport')
ROOT.mkdir(exist_ok=True,parents=True)
LINE=0xf8f6e9
RUBBER=0x9c5649
TURF=0x508450
STEEL=0x263e40
NET=0xc7d2ca
def properties(g):
 box=g.minimum_rotated_rectangle
 d=np.diff(sh.get_coordinates(box)[:3],axis=0)
 u=np.linalg.norm(d,axis=1)
 i=np.argmax(u);dx,dy=d[i]
 angle=(atan2(-dx,dy)+pi*.5)%pi-pi*.5
 p=Place(*box.centroid.coords[0],angle,0)
 return p,angle,*sorted(u),g.area/(u[0]*u[1])
def kind(tag,d,w,l,r):
 k=d.get('sport','')
 if d.get('indoor')=='yes' or d.get('building','no')!='no' or d.get('location','') in ['roof','rooftop','underground'] or num(d.get('level')):return None
 if tag=='track':
  if k in ['running','athletics','multi',''] and .81<r<.954 and 29<w<105 and 57<l<195 and 1.62<l/w<2.71:return 'track'
  return None
 if r<.726:return None
 if k=='soccer' and 10<w<110 and 20<l<146 and .938<l/w<2.46:return k if w>=31 and l>=53 else 'small'
 if k=='futsal' and 12<w<55 and 21<l<69 and 1.19<l/w<2.64:return 'small'
 if k in ['basketball','tennis','badminton','volleyball','table_tennis'] and w<112 and l<152:return k
def lot():
 items=[]
 for g,t,d,oid in data('street_lines'):
  if t not in ('pitch','track') or not g.is_ring:continue
  poly=sh.Polygon(g)
  if not poly.is_valid or poly.area<2:continue
  p,a,w,l,r=properties(poly)
  k=kind(t,d,w,l,r)
  if not k:continue
  items.append((poly,t,d,oid,k))
 # Nested courts take precedence over enclosing collective outlines.
 tree=sh.STRtree([it[0] for it in items])
 result=defaultdict(list)
 for j,(poly,t,d,oid,k) in enumerate(items):
  if k!='track':
   other=[items[i][0] for i in tree.query(poly,predicate='intersects') if i!=j and items[i][4]!='track' and (items[i][0].area,i)<(poly.area,j)]
   if other and poly.intersection(sh.union_all(other)).area>.16*poly.area:continue
  result[tid(*tile_of(np.array(poly.centroid.coords[0])))].append((poly,d,oid,k))
 return result
class Studio:
 def __init__(self,p):
  self.floor=p
  self.lines=Place(*p.xy,atan2(p.si,p.co),0)
  self.kit=Place(*p.xy,atan2(p.si,p.co),0)
  self.cx=0;self.cy=0;self.spin=False
  self.mark=0
  self.cells=[]
 def point(self,x,y):
  return (-y+self.cx,x+self.cy) if self.spin else (x+self.cx,y+self.cy)
 def wash(self,g,h,col):drape(self.floor,g,h,col)
 def rect(self,w,l,x=0,y=0):
  a,b=self.point(x,y);u,v=(l/2,w/2) if self.spin else (w/2,l/2)
  return sh.box(a-u,b-v,a+u,b+v)
 def ink(self,pts,width=.065,z=.169,col=LINE,closed=False):
  # Join adjacent pressure-painted edges at the bisector. Segmentize at 1.35m intervals
  # so that the elevation applied in finish() follows the same triangulated DEM surface.
  v=np.asarray(pts,'f8')
  if self.spin:v=np.c_[-v[:,1],v[:,0]]
  v=v+(self.cx,self.cy)
  if closed and np.linalg.norm(v[0]-v[-1])>1e-5:v=np.vstack((v,v[0]))
  if len(v)<2:return
  if np.linalg.norm(np.diff(v,axis=0),axis=1).max()>1.38:v=sh.get_coordinates(sh.segmentize(sh.LineString(v),1.35))
  keep=np.r_[True,np.linalg.norm(np.diff(v,axis=0),axis=1)>.0001];v=v[keep]
  if len(v)<2:return
  tang=np.diff(v,axis=0);tang/=np.linalg.norm(tang,axis=1)[:,None]
  n=tang[:,::-1]*[1,-1]
  joint=np.vstack((n[-1] if closed else n[0],n))+np.vstack((n,n[0] if closed else n[-1]))
  off=joint*width/np.maximum(.44,np.sum(joint*joint,axis=1)[:,None])
  u=np.column_stack([np.stack([v+off,v-off],axis=1).reshape(-1,2),np.full(len(v)*2,z)])
  start=np.arange(len(v)-1)*2
  f=(start[:,None]+np.array([[0,2,1,1,2,3]])).reshape(-1,3)
  self.lines.mesh(u,f,col)
 def finish(self):
  p=self.lines
  if len(p.v):
   a=np.array(p.v,dtype='f8')
   a[:,2]+=sitegrade(p,a[:,:2])
   p.v=a
  return self.floor,self.lines,self.kit
 def segment(self,x,y,u,v,*arg,**kw):self.ink(((x,y),(u,v)),*arg,**kw)
 def boundary(self,w,l,*arg,**kw):
  a=w/2;b=l/2;self.ink([(-a,b),(-a,-b),(a,-b),(a,b)],*arg,closed=True,**kw)
 def disk(self,x,y,r,h,c):self.wash(sh.Point(*self.point(x,y)).buffer(r,quad_segs=9),h,c)
 def regular(self,cx,cy,w,l,spin):
  self.cx,self.cy,self.spin=cx,cy,spin
  self.cells.append([*np.round(self.floor.geo(cx,cy),3),round(w,3),round(l,3),int(spin)])
 def soccer(self,w,l,small=False):
  a=w*.5;b=l*.5
  factor=min(1,w/55,l/93)
  rc=9.15*factor
  pen=16.5*factor;post=11*factor
  gate=7.32 if l>=82 else 5 if l>=48 else 3
  box=pen+gate*.5
  stripe=.105 if l>=75 else .084
  self.wash(self.rect(w,l),.106,TURF)
  m=20 if l>82 else 12
  for i in range(m):
   mid=-a+(i+.5)*w/m
   self.wash(self.rect(w/m,l,mid,0),.118,0x688847 if i%2 else 0x5b8046)
  self.boundary(w,l,stripe)
  self.segment(-a,0,a,0,stripe)
  self.ink(circular(0,0,rc,n=58),stripe,closed=True);self.disk(0,0,.156,.172,LINE)
  for end in (-1,1):
   y=b*end
   for u in (-1,1):
    self.ink([(u*(a-factor*cos(aa)),end*(b-factor*sin(aa))) for aa in np.linspace(0,pi/2,10)],stripe)
   spot=end*(b-post)
   self.disk(0,spot,.135,.175,LINE)
   alpha=acos((pen-post)/rc)
   self.ink([(rc*sin(t),spot-end*rc*cos(t)) for t in np.linspace(-alpha,alpha,20)],stripe)
   for depth,span in ((pen,box),(5.5*factor,5.5*factor+gate*.5)):
    self.ink([(-span,y),(-span,y-end*depth),(span,y-end*depth),(span,y)],stripe)
   self.goal(gate,2.44 if gate>5 else 2,y,end)
 def goal(self,width,height,y,s):
  p=self.kit;z=p.surface(*self.point(0,y))+.135;h=z+height
  reach=min(2.2,width*.28)
  def q(x,t,a):return (*self.point(x,y+s*t),a)
  a=width/2
  for x in [-a,a]:
   p.pipe(q(x,0,z-.26),q(x,0,h),.06,LINE,N=6)
   p.pipe(q(x,0,h),q(x,.872,h-.11),.04,LINE,N=5,caps=False)
   p.pipe(q(x,.872,h-.11),q(x,reach,z),.034,LINE,N=5,caps=False)
  p.pipe(q(-a,0,h),q(a,0,h),.06,LINE,N=7)
  p.pipe(q(-a,reach,z),q(a,reach,z),.04,LINE,N=5)
  for i in range(1,11):
   t=i/11;dz=h-.11-(height-.11)*t;off=.87+(reach-.87)*t+.12*sin(t*pi)
   p.q(q(-a,off,dz-.013),q(a,off,dz-.013),q(a,off,dz+.012),q(-a,off,dz+.012),NET)
  for x in np.linspace(-a,a,int(width/.235)+1):
   c=[]
   for t in (0,.25,.5,.75,1):
    dz=h-.11-(height-.11)*t;off=.87+(reach-.87)*t+.12*sin(t*pi)
    c.append((q(x-.008,off,dz),q(x+.008,off,dz)))
   p.loft(c,NET,smooth=True)

 def hoop(self,y,s):
  p=self.kit;z=p.surface(*self.point(0,y))+.14
  center=y-s*1.575
  ang=pi*.5 if self.spin else 0
  def at(x,t,a):return (*self.point(x,y-s*t),z+a)
  def block(x,t,a,w,d,h,c):p.block(*at(x,t,a),w,d,h,c,a=ang)
  block(0,-1.42,.21,1,1.56,.41,0x215358)
  block(0,-1.32,.46,.88,1.29,.13,0x1c4943)
  p.beam(at(0,-1.12,.38),at(0,-.5,3.12),.286,.267,0x2e695b)
  p.beam(at(0,-1.56,.51),at(0,-.613,2.52),.116,.101,0x224d45)
  p.beam(at(0,-.58,3),at(0,1.18,3.34),.223,.161,0x1e664e)
  for x in (-.6,.6):p.pipe(at(0,-.47,3.1),at(x,1.19,3.56),.046,0x315e48,N=5,caps=False)
  block(0,1.2,3.425,1.8,.045,1.05,0xa7babc)
  for d,h,o in [(.86,.493,3.425),(.295,.225,3.275)]:
   for sign in (-1,1):
    block(d*sign,1.232,o,.05,.028,h*2,LINE)
    block(0,1.232,o+sign*h,d*2+.05,.028,.05,LINE)
  block(0,1.323,3.02,.136,.193,.064,0xc8421f)
  p.line([at(x,t,3.05) for x,t in circular(0,1.575,.225,n=18)],.016,0xf15012,N=4,caps=False)
  for a in np.linspace(0,2*pi,11)[:-1]:
   pts=[at(cos(a+v)*r,1.575+sin(a+v)*r,h) for v,r,h in ((0,.219,3.05),(.24,.153,2.83),(0,.14,2.65))]
   p.loft([[[x-.008,y-.006,h],[x+.008,y+.006,h]]for x,y,h in pts],LINE,smooth=True)
 def basketball(self,w,l,theme):
  s=min(1,w/15,l/28);r=1.8*s;a=w*.5;b=l*.5
  fg,bg,base=theme
  self.wash(self.rect(w,l),.117,fg)
  self.disk(0,0,r,.129,bg)
  self.boundary(w,l,.06)
  self.segment(-a,0,a,0)
  self.ink(circular(0,0,r,n=32),closed=True)
  for k in (-1,1):
   y=k*b;spot=k*(b-1.575)
   def at(x,d):return (x,y-k*d)
   def arc(r,d,start=-pi/2,end=pi/2,n=25):
    return [at(sin(t)*r,cos(t)*r+d)for t in np.linspace(start,end,n)]
   # Free throw lines, restricted area, lane spaces, three point arcs and .90 m side offsets.
   self.ink(arc(r,5.8*s))
   for j in range(6):self.ink(arc(r,5.8*s,pi/2+pi*j/6,pi/2+pi*(j+.58)/6,4))
   x=2.45*s;d=5.8*s
   self.wash(self.rect(2*x,d,0,k*(b-d/2)),.13,bg)
   self.ink([at(-x,0),at(-x,d),at(x,d),at(x,0)])
   for side in (-1,1):
    for h in (1.75,2.6,3.,3.85,4.7):self.ink([at(side*x,h*s),at(side*(x+.135),h*s)])
   self.ink([at(-1.25,1.20),*arc(1.25,1.575),at(1.25,1.2)])
   v=min(a-.9*s,6.6*s)
   phi=acos(min(1,v/(6.75*s)))
   self.ink([at(-v,0),*arc(6.75*s,1.575,phi-pi/2,pi/2-phi,40),at(v,0)])
   self.hoop(y,k)
 def screen(self,a,y,h,low,dip):
  p=self.kit;z0=p.surface(*self.point(-a,y))+.107;z1=p.surface(*self.point(a,y))+.107
  angle=pi/2 if self.spin else 0
  def pt(x,t):
   k=(x/a+1)/2
   return (*self.point(x,y),z0*(1-k)+z1*k+t-dip*(1-(x/a)**2)*((t-low)/(h-low)))
  for x in (-a,a):
   p.pipe(pt(x,-.18),pt(x,h+.03),.053,STEEL,N=6)
   p.pipe(pt(x,max(0,low-.2)),pt(x,h-.24),.091,0x316c68,N=6)
  for t in np.linspace(low,h-.03,8):
   anchors=np.linspace(-a,a,7);wide=.008 if t<h-.04 else .037
   p.loft([(pt(x,t-wide),pt(x,t+wide)) for x in anchors],0x283638 if t<h-.04 else LINE,smooth=True)
  for x in np.linspace(-a,a,max(2,int(2*a/.285))):
   p.q(pt(x-.008,low),pt(x+.008,low),pt(x+.008,h),pt(x-.008,h),0x33443c)
 def racket(self,k,w,l,col):
  a=w/2;b=l/2
  self.wash(self.rect(w,l),.12,col)
  self.boundary(w,l,.068)
  if k=='tennis':
   self.screen(a+.914,0,1.07,.06,.156)
   x=4.115*w/10.97;d=6.4*l/23.77
   for s in (-1,1):
    self.segment(x*s,-b,x*s,b)
    self.segment(-x,d*s,x,d*s)
    self.segment(0,b*s,0,s*(b-.11))
   self.segment(0,-d,0,d)
  elif k=='badminton':
   self.screen(a+.04,0,1.55,.79,.026)
   for s in (-1,1):
    self.segment(s*(a-.46),-b,s*(a-.46),b,.042)
    self.segment(-a,s*1.98,a,s*1.98,.042)
    self.segment(-a,s*(b-.76),a,s*(b-.76),.042)
    self.segment(0,s*1.98,0,s*b,.042)
  elif k=='volleyball':
   self.screen(a+.76,0,2.43,1.43,0)
   for y in (-3,0,3):self.segment(-a,y,a,y,.063)
 def table(self):
  p=self.kit;z=p.surface(*self.point(0,0))+.112;angle=pi/2 if self.spin else 0
  def block(x,y,a,w,d,h,c):p.block(*self.point(x,y),z+a,w,d,h,c,a=angle)
  block(0,0,.705,1.525,2.74,.11,0x235a79)
  for s in (-1,1):
   block(0,s*.814,.322,1.16,.187,.668,0x49787b)
   block(0,s*1.354,.765,1.52,.026,.008,LINE)
   block(.748*s,0,.765,.024,2.735,.008,LINE)
  block(0,0,.765,.014,2.73,.008,LINE)
  block(0,0,.839,1.78,.024,.152,0x263c45)
  block(0,0,.921,1.788,.028,.023,LINE)

 def track(self,w,l,d):
  # OSM leisure=track is generally the centre line. Match its radius to a set
  # of 1.22m lanes, with a 400 m inner lap only for full-sized tracks.
  std=74<=w<=92 and 155<=l<=178 and 76<=l-w<=93
  lanes=int(np.clip(num(d.get('lanes'),8 if w>80 else 6 if w>53 else 4),2,10))
  space=1.22
  y=42.195 if std else (l-w)/2
  dim=lanes*space
  r=36.5 if std else max(w*.5-dim*.5,7.2)
  self.regular(0,0,2*r,2*(y+r),False)
  strip=sh.LineString([(0,-y),(0,y)])
  def capsule(z):
   return strip.buffer(z,quad_segs=36)
  self.wash(capsule(r+dim+.36),.046,0xB5A999)
  self.wash(capsule(r),.065,0x894941 if std else 0x528457)
  self.wash(capsule(r+dim).difference(capsule(r)),.101,RUBBER)
  for i in range(lanes+1):
   radius=r+i*space
   self.ink(list(capsule(radius).exterior.coords),.081 if i in (0,lanes)else .058,.146,LINE,True)
   if i==lanes:break
   # 400 m starts offset along the first turn, plus common finish.
   dist=max(0,2*pi*(space*i-(.1 if i else 0)))
   phi=dist/(radius+.2)
   def start(q,col,width=.086):
    self.ink([((radius+u)*cos(q),y+(radius+u)*sin(q))for u in (0,space)],width,.149,col)
   start(phi,LINE)
   if i:start(phi*.5,0x96d3c2,.1)
   for side in (-1,1):
    self.segment(side*radius,side*y,side*(radius+space),side*y,.14,.152)
    # Seven-segment lane numbers.
    glyph=['bc','abged','abgcd','fgbc','afgcd','afegcd','abc','abcdefg','fgabc','abfcde']
    def glyphline(x,u,a,v):
     self.segment(side*(radius+.262+.69*x),side*(y-2.11+1.3*u),side*(radius+.262+.69*a),side*(y-2.11+1.3*v),.108,.164)
    for ch in glyph[i]:
     glyphline(*[(0,1,1,1),(1,1,1,.5),(1,.5,1,0),(1,0,0,0),(0,.5,0,0),(0,1,0,.5),(0,.5,1,.5)]['abcdefg'.index(ch)])
    for q in range(1,int(2*y//10+1)):
     h=(y-10*q)*side
     self.segment(side*radius,h,side*(radius+.19),h,.08,.147,0xefd05d)
  return [lanes,r,round(2*pi*(r+.3)+4*y,2)]
# (width,length,allocationWidth,allocationLength)
sizes={'basketball':(15,28,17.35,32.12),'tennis':(10.97,23.77,16.18,34.24),'badminton':(6.1,13.4,7.8,16.1),'volleyball':(9,18,12.4,22.4),'table_tennis':(1.525,2.74,4.1,6.85)}
paints=[
 (0x4b897f,0xc07050,0x367067),(0x5e9280,0x397074,0xb26047),
 (0x4686a0,0xbb5944,0x486f89),(0x529489,0xa9513e,0x3b766d),
 (0xb76049,0x498674,0x477369)]
def grid_shape(w,l,k):
 cw,cl,a,b=sizes[k]
 options=[]
 for rotate in (0,1):
  u,v=(l,w) if rotate else (w,l)
  for i in range(1,min(38,max(2,int(u/(a*.82))+1))):
   for j in range(1,min(24,max(2,int(v/(b*.838))+1))):
    rw,rl=u/i,v/j
    factor=min(rw/cw,rl/cl)
    if factor<(.863 if i*j==1 else .998):continue
    if i>1 and rw<max(cw+.515,a*.83) or j>1 and rl<max(cl+1.42,b*.839):continue
    pen=(np.log(rw/a)**2+np.log(rl/b)**2)+.43*abs(np.log((rw/rl)/(a/b)))+.029*rotate
    options.append((pen,i,j,rotate,rw,rl))
 return min(options) if options else None
def layout(poly,d,oid,k):
 p,angle,w,l,r=properties(poly)
 s=Studio(p);g=into(poly,p);x,y=p.xy;track=None
 strategy='area'
 if k=='track':track=s.track(w,l,d)
 elif k in ('soccer','small'):
  a,b=(68,105) if k=='soccer' else (20,40)
  if k=='small' and w>=23 and l>38:a,b=w-1.68,l-2.62
  u,v=min(a,w-.38),min(b,l-.65)
  if k=='soccer' and v<80:u=min(w-.72,55)
  if v/u<1.24 or v/u>2.65:return
  while s.rect(u,v).difference(g).area>.016*u*v:
   u-=.46;v-=.52
   if u<w*.71 or v<l*.71:return
  s.regular(0,0,u,v,0)
  s.wash(g,.096,0x4c7d44)
  s.soccer(u,v,k=='small')
 else:
  plan=grid_shape(w,l,k)
  if not plan:return
  _,nx,ny,rot,W,L=plan
  a,b,_,_=sizes[k]
  u,v=min(a,W-.074),min(b,L-.084)
  if k=='table_tennis':
   if W<1.48 or L<2.66:return
   u,v=a,b
  seed=int(sum(ord(c) for c in oid)+int(x+y))
  theme=paints[seed%len(paints)]
  base={'basketball':theme[2],'badminton':0x388473,'volleyball':0x46928e,'tennis':0x4f8961,'table_tennis':0x789483}[k]
  fill=0x296f61 if k=='badminton' else 0xc97645 if k=='volleyball' else 0x406fa0
  if k=='tennis' and d.get('surface')in ('clay','fine_gravel'):base,fill=0xab6044,0xbc6948
  s.wash(g,.091,base)
  for i in range(nx):
   for j in range(ny):
    cx=W*(i+.5-nx/2);cy=L*(j+.5-ny/2)
    if rot:cx,cy=-cy,cx
    s.cx,s.cy,s.spin=cx,cy,rot
    trial=s.rect(u,v)
    if trial.difference(g).area>.032*u*v:continue
    s.regular(cx,cy,u,v,rot)
    if k=='basketball':s.basketball(u,v,theme)
    elif k=='table_tennis':s.table()
    else:s.racket(k,u,v,fill)
  if nx*ny>1:strategy='group'
 if not s.cells:return
 shape=outside(sh.LineString([(0,-(s.cells[0][3]-s.cells[0][2])/2),(0,(s.cells[0][3]-s.cells[0][2])/2)]).buffer(track[1]+track[0]*1.22),p)if track else poly
 return s.finish(),dict(id=oid,kind=k,label=d.get('name',''),tag=d.get('sport',''),surface=d.get('surface',''),angle=round(float(angle),6),basis=strategy,box=[*np.round([x,y,w,l,r],3)],units=s.cells,lap=track),shape
def fold(m,built,title,origin):
 coords=[];shades=[];faces=[];n=0;bx,by=origin
 for p in built:
  if not len(p.v):continue
  x,y,z=np.asarray(p.v).T
  coords.append(np.c_[x*p.co-y*p.si+(p.xy[0]-bx),z+p.elev,-(x*p.si+y*p.co+(p.xy[1]-by))])
  shades.append(np.asarray(p.rgb,dtype='u1'))
  faces.append(np.asarray(p.f,'i4')+n);n+=len(x)
 if not n:return
 colors=np.c_[(linear(np.vstack(shades))*255+.5).astype('u1'),np.full(n,255,'u1')]
 mat=m.material(title,twoside=True)
 m.mesh(title,np.vstack(coords),np.vstack(faces),mat,colors=colors,translate=[bx,0,-by])
def one(job):
 key,batch=job
 p=ROOT/key
 meshes=[];report=[];shapes=[];stats=Counter()
 for g,d,oid,k in batch:
  try:res=layout(g,d,oid,k)
  except Exception as e:raise RuntimeError((oid,d)) from e
  if not res:continue
  objs,meta,area=res
  meshes.append(objs);report.append(meta);shapes.append((area,oid,k))
  stats[k]+=len(meta['units'])
 if not meshes:return
 m=GLB(dict(type='Outdoor sports • Chengdu',basis='Mapped areas with fitted playing lines and illustrative equipment',count=len(meshes)))
 for label,group in zip(('Pitches','Markings','Equipment'),zip(*meshes)):fold(m,group,label,tuple(int(v)*T for v in key.split('_')))
 m.write(p.with_suffix('.glb'))
 dump(p.with_suffix('.json'),report)
 save(('sport-seen/' if Path('cache/sports_omit.json').exists() and 'raw' not in sys.argv else 'sport/')+key,shapes)
 return key,[len(report),sum(stats.values()),m.tris,p.with_suffix('.glb').stat().st_size],stats
if __name__=='__main__':
 (Path('cache/sport')).mkdir(exist_ok=True)
 (Path('cache/sport-seen')).mkdir(exist_ok=True)
 start=now()
 lots=lot()
 raw='raw' in sys.argv
 if not raw:
  omit=read('cache/sports_omit.json')
  lots={k:[i for i in a if i[2] not in omit] for k,a in lots.items()}
  lots={k:v for k,v in lots.items() if v}
 print('input',sum(map(len,lots.values())),len(lots))
 path=Path('cache/sports_raw.json') if raw else ROOT/'summary.json'
 summary=read(path) if len(sys.argv)>1 and not raw and path.is_file() else {}
 jobs=[(k,v) for k,v in lots.items() if raw or len(sys.argv)==1 or k in sys.argv[1:]]
 jobs.sort(key=lambda o:-len(o[1]))
 stats=Counter()
 with ProcessPoolExecutor(max_workers=min(5,max(1,len(jobs))))as proc:
  for j,out in enumerate(proc.map(one,jobs)):
   if not out:continue
   k,counts,c=out;summary[k]=counts;stats.update(c)
   if j%20==0:print(j,k,counts,round(now()-start,2),flush=True)
 dump(path,summary)
 print('summary',stats,np.sum(list(summary.values()),axis=0),round(now()-start,2))