"""Convert each mapped envelope to a tiled compound with one or more skywells."""
from kuan_detail import *
# Court bookmarks in the local rotated frame. These are inferred voids
# within the measured OSM outlines, not surveyed interior walls.
YARDS={
 210:[(-377,23,9,10)],211:[(-350.5,23.1,13,11)],
 212:[(-316.5,22.3,18,10),(-291.7,24,7,8)],213:[(-268.3,26.2,13,10)],
 214:[(-239.6,24.4,12,11)],215:[(-213.4,22.2,13,10.8)],216:[(-184.5,22.1,12.5,13.5)],
 218:[(-125.7,26.1,12.8,11.2)],220:[(-86.1,20.2,8.,11.)],
 221:[(-65.6,15.8,9.6,10.7)],222:[(-37.3,17.1,8.8,13.5)],
 223:[(-16.9,17.55,10.56,12.48)],
 226:[(-350, -15,12,12.4),(-332,-15.1,10.8,12.4),(-356,-48,17.3,11.8),(-333,-45.5,12.8,14.1)],
 227:[(-296.4,-15.7,16,13.2),(-299.1,-48.6,12.2,12.2)],
 228:[(-265.7,-15.1,10,11.2)],229:[(-242.8,-14.9,9.1,12.5)],230:[(-220.3,-14.9,9.3,11.3)],
 231:[(-256.3,-42.4,6.3,6.3)],232:[(-239.5,-51.6,5.4,8.1)],233:[(-219.8,-51.1,8.6,8.1)],
 234:[(-199.9,-17.6,6.,14.3)],235:[(-193.6,-49.6,17.8,11.3),(-174.2,-49.8,7.,11.3)],
 236:[(-176.8,-18.9,10.1,13.7)],237:[(-152.2,-44.3,11.,16.8)],238:[(-151.5,-11.4,9.1,8.6)],
 239:[(-128.1,-13.4,7.4,8.8),(-128.2,-39.7,7.,7.2)],241:[(-109.6,-17.1,8.1,12.5)],
 242:[(-105.4,-49.1,11.8,12.7)],243:[(-89.6,-17.2,8.7,13.5),(-71,-17.2,9.1,13.5)],
 244:[(-81.4,-50.2,8.8,13.3)],245:[(-37.5,-18.8,10.,11.8),(-52.5,-44.3,5.3,15.9)],
 247:[(-34.5,-50.45,10.8,12.1)],248:[(-15.1,-19.4,9.4,12.6),(-10.7,-48.5,8.7,12.5)],
 249:[(-351.9,-85.9,8.3,8.3),(-319.3,-94.4,19.6,6.7)],
 251:[(-266.9,-87.6,11.1,15.5),(-252.2,-86.5,5.8,10.8)],252:[(-227.1,-88.1,18.2,15.7)],
 253:[(-198.9,-88.4,8.3,13.4)],254:[(-181.1,-86.7,6.7,13.7)],
 256:[(-146.1,-88.6,8.8,15)],257:[(-126.6,-88.8,7.4,15.3)],
 259:[(-109.7,-96.2,8.2,8.1)],260:[(-89,-90,9.3,14.3)],261:[(-65.3,-90.4,11.1,16.)],
 262:[(-44.8,-90.2,6.6,14.4)],264:[(-22.5,-85.9,8.7,10.4)]
}
def court(q):
 x,y,w,h=q
 return box(x-w*.5,y-h*.5,x+w*.5,y+h*.5)

def ridge(p,g,z,step,front,axis=0):
 """Pitched, polygon-clipped tile planes. Front and back wings meet the
 side wings at the gable. The horizontal footprint is unchanged below eaves."""
 if g.is_empty:return
 if g.geom_type!='Polygon':
  for q in pieces(g,.25):ridge(p,q,z,step,front,axis)
  return
 a,b,c,d=g.bounds
 if axis is None:axis=1 if d-b>c-a else 0
 if axis:u,v,b,t=b,d,a,c
 else:u,v,t,b=a,c,d,b
 mid=(b+t)*.5;half=(t-b)*.5
 if half<.61 or v-u<1.:
  p.extrude(g,z-.057,z+.153,TILE,m=CLAY)
  return
 rise=min(1.76,max(.62,half*step))
 r=min(.55,.184*half+.137)
 def pt(x,y,h):return (y,x,h) if axis else (x,y,h)
 def val(x,y):return z+rise*(1.-abs((x if axis else y)-mid)/half)
 # A shallow gable infill keeps the eave shadow separate from the tile plane.
 for poly in pieces(g,.25):
  for l,q in outlines(poly):
   i=axis==0
   cuts=[l,q]
   if (l[i]-mid)*(q[i]-mid)<-.00001:
    cuts.insert(1,at(l,q,(mid-l[i])/(q[i]-l[i])))
   for x,y in zip(cuts,cuts[1:]):
    p.q((*x,z-.027),(*y,z-.027),(*y,val(*y)),(*x,val(*x)),front,BLANK,BRICK)
 # Clip to the actual polygon expanded only at roof height.
 roof=sh.buffer(g,r,join_style='mitre',mitre_limit=1.81)
 cutter=box(-900,-900,mid,900) if axis else box(-900,-900,900,mid)
 for j,patch in enumerate((roof.intersection(cutter),roof.difference(cutter))):
  for points,tri in triangulate(patch):
   p.mesh([(x,y,val(x,y)+.119)for x,y in points],tri,TILE if j else 0x4b5558,BLANK,CLAY)
   p.mesh([(x,y,val(x,y)-.006)for x,y in points],tri[:,::-1],0x514239,BLANK,WOOD)
  for x,y in outlines(patch):
   if abs(x[0 if axis else 1]-mid)+abs(y[0 if axis else 1]-mid)<.01:continue
   ex=val(*x);ey=val(*y)
   p.q((*x,ex-.047),(*y,ey-.047),(*y,ey+.121),(*x,ex+.121),RIM,BLANK,CERAMIC)
 # Original walls, including irregular wings, define actual ridge extents.
 crest=LineString([pt(u-1,mid,0)[:2],pt(v+1,mid,0)[:2]]).intersection(roof)
 for line in sh.get_parts(crest):
  if line.geom_type!='LineString' or line.length<1:continue
  x,y=line.coords[0],line.coords[-1]
  h=z+rise+.146
  p.beam((*x,h),(*y,h),.236,.186,RIM,m=CERAMIC)
  p.beam((*x,h+.112),(*y,h+.112),.134,.084,0x626965,m=CERAMIC)
  for l,q in ((x,y),(y,x)):
   r=min(.25,.75/max(line.length,.1))
   p.beam((*at(l,q,r),h+.128),(*at(l,q,-r*.23),h+.314),.123,.085,TILE,m=CERAMIC)

def wings(g,yards):
 # Split a row of repeated courts only through masonry or a party wall.
 # A pair actually aligned vertically shares a side ridge split in depth.
 if not yards:
  yield g,None;return
 if len(yards)>1:
  choices=[]
  for dim in range(2):
   order=sorted(yards,key=lambda q:q[dim])
   for j in range(1,len(order)):
    left=max(q[dim]+q[dim+2]*.5 for q in order[:j]);right=min(q[dim]-q[dim+2]*.5 for q in order[j:])
    choices.append((right-left,dim,(left+right)/2,order[:j],order[j:]))
  _,dim,j,u,v=max(choices)
  cutter=box(-900,-900,900,j)if dim else box(-900,-900,j,900)
  yield from wings(g.intersection(cutter),u)
  yield from wings(g.difference(cutter),v)
  return
 x,y,w,d=yards[0]
 half=d/2
 low=box(-900,-900,900,y-half)
 high=box(-900,y+half,900,900)
 mid=box(-900,y-half,900,y+half)
 for area,axis in ((g.intersection(low),0),(g.intersection(high),0),(g.intersection(mid).difference(court(yards[0])),1)):
  for part in pieces(area,.5):yield part,axis

def roofline(p,g,yards,z,seed,color):
 for j,(part,axis)in enumerate(wings(g,yards)):
  if part.area<.4:continue
  crest=z+.015*j
  ridge(p,part,crest,.362+.014*(seed%4),color,axis)

def wood_eave(f,z,depth=.676,seed=0,hero=False):
 # Set the lower edge of the eave out from the structural facade.
 f.band(z-.242,.278,.237,0x473229,.189)
 f.band(z-.429,.136,.096,CHESTNUT,.176)
 f.band(z-.128,.193,.162,0x413129,depth-.098)
 f.band(z-.041,.12,.076,RIM,depth)
 f.band(z-.189,.094,.039,0x916446,depth-.038)
 x=f.w*.5;t=f.xyz
 f.p.q(t(-x,.083,z-.186),t(-x,depth,z-.207),t(x,depth,z-.207),t(x,.083,z-.186),0x423226,BLANK,WOOD)
 f.p.q(t(-x,.072,z+.192),t(-x,depth,z+.018),t(x,depth,z+.018),t(x,.072,z+.192),TILE,BLANK,CLAY)
 n=max(3,round(f.w/.232))
 for j in range(n):
  u=((j+.5)/n-.5)*f.w
  f.panel(u,depth+.017,z-.044,.143,.128,0x535a59 if (j+seed)%3 else 0x626b6c,CERAMIC)
  if j%2==1:
   f.panel(u,depth-.078,z-.227,.105,.121,0x886043)
   if hero:
    f.box(u,(depth+.09)/2,z-.224,.106,depth-.063,.098,0x795139)
  if hero:
   f.p.q(t(u-.047,.08,z+.214),t(u-.053,depth+.061,z+.032),t(u+.053,depth+.061,z+.032),t(u+.047,.08,z+.214),0x6b7372,BLANK,CLAY)
   f.p.pipe(t(u,depth+.017,z-.039),t(u,depth+.078,z-.039),.076,0x535b5a,BLANK,CERAMIC,N=6,caps=False)
