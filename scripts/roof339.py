"""Segmented roof terraces around twin inclined glazing bands."""
from crescent import *
def glassgrid(p,g,fn,lens=0x3F5361,shift=0.):
 # Immovable seams in the roof plane. Clip to every angled OSM bay.
 for a,b in edge_loop(g):
  p.beam((*a,fn(*a)+.021),(*b,fn(*b)+.021),.101,.108,NICKEL,bulb(AZUR,.142),METAL)
 x,y=g.centroid.coords[0]
 a=atan2(49.5-x,y+3.66) if y>0 else shift
 co,si=cos(a),sin(a)
 for i in (0,1):
  for t in np.arange(-15,15,1.377 if i else 1.982):
   path=sh.LineString([axis(x,y,a,*((u,t) if i else (t,u))) for u in [-31,31]])
   for line in sh.get_parts(g & path):
    if line.geom_type!='LineString' or line.length<.01:continue
    A,B=line.coords[0],line.coords[-1]
    p.beam((*A,fn(*A)+.028),(*B,fn(*B)+.028),.067,.086,0x76848F,bulb(AZUR,.117),METAL)
def Bdeck(p,rows,rng):
 parts=[(r,sh.orient_polygons(into(r[0],p))) for r in rows if r[3]>22]
 roof=sh.orient_polygons(sh.union_all([g for r,g in parts]))
 seams={}
 const={4223:52.5,4224:45.,4225:39.38,4226:30.,4227:33.75,4228:26.25,
        4230:28.12,4231:31.88,4232:35.62,4233:45.,4017:24.62,4018:41.25}
 for r,g in parts:
  h=r[3];t=r[9];num=int(r[1][-4:])
  glass=t.get('roof:shape')=='skillion'
  if glass:
   a=pi*.5-float(t.get('roof:direction',180))*pi/180-ORIENT
   vector=np.array((cos(a),sin(a)))
   d=sh.get_coordinates(g)@vector
   base=d.min();rise=(h-const.get(num,h-3.75))/(d.max()-base)
   def level(x,y):return float(h-((x*vector[0]+y*vector[1])-base)*rise)
  else:
   def level(x,y):return h-.222
  p.extrude(g,11.199,h,0x657381 if glass else 0xA39D92,bulb(AZUR,.071) if glass else bulb(WHITE,.042),FINS if glass else STONE,
    fn=lambda x,y,z:(x,y,level(x,y) if z>12 else 11.227))
  for a,b in edge_loop(g):
   for X in (a,b):seams[X]=max(seams.get(X,0),level(*X))
  if glass:
   glassgrid(p,g,level)
  else:
   perimeter(p,g,h-.18,.222,.35,CHALK,bulb(AZUR,.068),METAL)
   x,y=g.centroid.coords[0]
   d=g.minimum_rotated_rectangle
   if g.area<25 or not g.contains(sh.Point(x,y)):continue
   pts=list(d.exterior.coords)
   u,v=max(zip(pts,pts[1:]),key=lambda q:hypot(*np.subtract(*q)))
   a=atan2(v[1]-u[1],v[0]-u[0])
   if num==4246:
    p.extrude(g.buffer(-1.34),h-.201,h+.022,0xB4B3A7,bulb(BLUE,.055),METAL)
    for u in (-3.3,0.,3.3):
     rect(p,x,y,a,u,0,h+.076,1.576,3.836,.118,0x606970,m=METAL)
     for v in range(9):rect(p,x,y,a,u,.381*(v-4),h+.173,1.591,.121,.133,NICKEL,m=METAL)
   else:
    # HVAC heads are set back from the roof edge. A bare portion separates
    # adjacent landings and the raised glazing.
    for u in ([2.571,-2.571] if g.area>94 else [0]):
     X,Y=axis(x,y,a,u,0)
     if not g.buffer(-.693).contains(sh.Point(X,Y)):continue
     d=min(g.boundary.distance(sh.Point(X,Y))*1.419,2.921)
     if d<1.:continue
     ht=.895 if h<59.9 else .666
     p.block(X,Y,h+.014,3.863,d,.377,0x848885,bulb(BLUE,.044),METAL,a)
     p.block(X,Y,h+.11+.5*ht,3.638,d-.126,ht,0xB6B8B3,bulb(WHITE,.036),METAL,a)
     for s in (-.911,.911):
      xx,yy=axis(X,Y,a,s,0)
      p.revolve(xx,yy,[(h+.113+ht,.665),(h+.149+ht,.665)],0x40484C,m=METAL,N=12)
      for k in range(3):p.block(xx,yy,h+.189+ht,1.147,.178,.056,0x939999,m=METAL,a=a+k*pi/3)
 # Map the top of the exposed curtain to the maximum adjacent parapet.
 for a,b in edge_loop(roof):
  L=hypot(*np.subtract(b,a))
  A=seams.get(a,30.)+.245;B=seams.get(b,30.)+.245
  def H(x,y):return A+(B-A)*hypot(x-a[0],y-a[1])/L
  p.q((*a,11.226),(*b,11.226),(*b,B),(*a,A),0x474F58,bulb(AZUR,.057),0)
  gridface(p,a,b,11.22,H,3.75,rng,spacing=1.423,c=0x696371,led=.377,heavy=4,edge=.054,onlylight=True)
  p.beam((*a,A),(*b,B),.291,.187,0xC9C3B4,bulb(BLUE,.299),METAL)
 for x,y in [(-1.,55.),(27.,75.),(69.,75.),(83.,51.),(67.,61.)]:
  z=max((r[3] for r,g in parts if g.distance(sh.Point(x,y))<.05),default=0.)
  if not z:continue
  p.pipe((x,y,z-.58),(x,y,z+.334),.055,0x717B7B,m=METAL,N=6)
  p.ellipsoid(x,y,z+.369,.137,.137,.116,0xED4837,(3.689,.049,.008),LED,8,5)
 return roof

def Adeck(p,base,g,H):
 # Two curving ribbons. Their direction is fixed by the slots between the
 # polygon's branches. The roof heights are interpolated as on the façade.
 p.section('商业顶层 · 曲面采光带与设备台')
 paths=[([(-37.15,-42.742),(-29.1,-58.1),(-16.92,-73.91),(-8.21,-88.65),(-1.36,-103.32),(2.07,-120.27),(1.67,-141.552),(-.082,-159.663)],3.959),
        ([(-42.01,-78.4),(-27.21,-90.29),(-18.61,-102.67),(-13.42,-114.796),(-10.524,-133.71),(-10.668,-151.07)],2.592)]
 for pts,w in paths:
  sketch=sh.LineString(pts)
  gg=sketch.buffer(w,cap_style='flat',join_style='mitre')&g.buffer(-.918)
  gg=sh.segmentize(gg,2.483)
  h=lambda x,y:H(x,y)+.187
  # Segmenting the boundary alone leaves long interior chords in earcut.
  # Limit every triangle span along the axis of curvature.
  for yy in np.arange(-164,-36,2.):
   piece=gg&sh.box(-55,yy,18,yy+2)
   if piece.area>.0001:
    p.extrude(piece,0,0,0x495965,bulb(BLUE,.109),FINS,fn=lambda x,y,z:(x,y,H(x,y)+.161))
  p.extrude(gg,-.108,.161,0x465661,bulb(BLUE,.091),METAL,fn=lambda x,y,z:(x,y,H(x,y)+z),tops=False)
  for a,b in edge_loop(gg):
   p.beam((*a,h(*a)),(*b,h(*b)),.194,.209,NICKEL,bulb(WHITE,.121),METAL)
  for k in np.arange(.336,sketch.length,1.855):
   pt=sketch.interpolate(k);coord=pt.coords[0];x,y=coord
   a=sketch.interpolate(max(0,k-.196)).coords[0];b=sketch.interpolate(k+.196).coords[0]
   tx=atan2(b[1]-a[1],b[0]-a[0])
   line=sh.LineString([axis(x,y,tx,0,s*w*1.27)for s in (-1,1)])
   for f in sh.get_parts(line&gg):
    if f.length<.16:continue
    a=f.coords[0];b=f.coords[-1]
    p.beam((*a,h(*a)),(*b,h(*b)),.089,.08,0x819298,bulb(WHITE,.068),METAL)
  for off in (-.726*w,0,.726*w):
   line=sh.offset_curve(sketch,off,join_style='mitre')
   for f in sh.get_parts(line&gg):
    if f.length<1:continue
    p.strip([(x,y,h(x,y)) for x,y in sh.segmentize(f,2.62).coords],.085,.091,0x70889A,bulb(WHITE,.058),METAL)
 # Small trapezoidal equipment pads flank the east ribbon.
 for j in range(17):
  sketch=sh.LineString(paths[0][0]);d=5+j*7.284
  a=sketch.interpolate(d-.824).coords[0];b=sketch.interpolate(d+.824).coords[0]
  X,Y=sketch.interpolate(d).coords[0];t=atan2(b[1]-a[1],b[0]-a[0])
  x,y=axis(X,Y,t,0,7.991)
  f=sh.Polygon([axis(x,y,t,u,v)for u,v in [(-3.43,-3.68),(3.43,-3.68),(3.43,3.674),(-3.43,3.674)]])
  f=(f & g.buffer(-.381))-sketch.buffer(4.23)
  if f.area<11:continue
  h=max(H(x,y)for x,y in sh.get_coordinates(f))
  p.extrude(f,h-2.723,h+.129,0xBAB6AA,bulb(BLUE,.039),STONE)
  perimeter(p,f,h+.293,.183,.387,0xD9D8D3,bulb(BLUE,.146))
  box=sh.Polygon([axis(x,y,t,u,v)for u,v in [(-1.65,-1.95),(1.65,-1.95),(1.65,1.95),(-1.65,1.95)]])
  if f.contains(box) and j%3:
   hvac(p,x,y,h+.132,angle=t,width=3.106,depth=3.694,h=1.106,N=1)
 # Two cantilevers visible above the riverbank.
 for j in range(2):
  p.block(-71.164,-89.184,15.363+4.781*j,22.179,4.822,.587,0xC3BBAF,bulb(WHITE,.136),MARBLE,.084)
  p.block(-71.491,-89.192,15.026+4.781*j,22.173,4.803,.127,0x756F6A,bulb(WHITE,.481),METAL,.084)
 p.block(-66.88,-88.477,17.729,1.346,4.802,4.956,0xBFBAB2,bulb(WHITE,.11),MARBLE,.084)
 p.block(-60.87,-88.272,17.529,1.291,4.806,4.556,0xB5B2AE,bulb(WHITE,.11),MARBLE,.084)
 for i in range(14):
  x=-40.347-i*1.217;y=-57.135-i*.643
  if base.contains(sh.Point(x,y).buffer(.9)) and g.distance(sh.Point(x,y))>1.156:
   p.block(x,y,15.19,1.44,1.449,.78,0x746657,m=MARBLE)
   p.ellipsoid(x,y,15.91,1.07,1.061,.678,0x4A6236,bulb((.323,.475,.299),.064),FOLIAGE,N=8,K=6)