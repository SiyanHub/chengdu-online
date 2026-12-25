"""Flared lane guidance, centre strips and protective railing."""
from tollfloor import *
def guide(p,bed):
 if p.deck:return
 xs=p.setup;count=len(xs)-1
 if count<3:return
 p.section('分流岛 · 导向与防护栏')
 # Mirror exactly the apron interpolation. Limits are visual, not paint inventories.
 for q in (-1,1):
  face,rim=p.roadside(q)
  extent=abs(rim[0][-1][1]);length=abs(rim[0][1][1])
  if extent<17.1:continue
  edges=[sh.LineString(t) for t in rim]
  def borders(v):
   yy=q*v
   y0=[g.intersection(sh.LineString([(-p.W*2.,yy),(p.W*2.,yy)])) for g in edges]
   return [g.x for g in y0]
  def pt(r,y):
   l,b=borders(y)
   return (l+(b-l)*r,q*y)
  def ratio(x):return (x-xs[0]+.745)/(xs[-1]-xs[0]+1.49)
  def stripe(a,b,width=.132,c=PALE):
   seg=sh.LineString([a,b]).buffer(width*.5,cap_style='flat')&bed
   p.zone(seg,c,h=.024)
  divider=count//2
  leftToRight=not p.face
  times=np.arange(8.43,min(extent-1.,61.),2.14)
  if leftToRight and extent>17.5:
   # A narrow raised median starts at the centre toll island.
   zt=ratio(xs[divider])
   pts=[pt(zt,t)for t in times]
   med=sh.LineString(pts)
   if p.main:
    band=med.buffer(.586,cap_style='round',quad_segs=4)
    p.extrude(band,0.,.212,0xD5CDBD,BLANK,STONE,fn=lambda x,n,z:(x,n,p.grade(x,n,z)))
    p.zone(band.buffer(-.288),0x4C6435,.231)
    for e in (-1,1):
     line=med.parallel_offset(.411,'left'if e>0 else 'right')
     P=sh.get_coordinates(line.segmentize(2.07))
     z=sitegrade(p,P,p.surface0+.813)
     p.strip(np.c_[P,z],.1,.215,0xA6B3B3,bulb(WHITE,.103),METAL)
     for j,(x,y) in enumerate(P):
      p.up(x,y,.205,.071,.061,.685,0x9CABA7)
      if j%5==1:p.up(x,y,.899,.133,.127,.076,YELLOW,bulb(WARM,.804),LED)
    for x,y in pts[6::13]:
     z=p.grade(x,y);h=11.9
     p.revolve(x,y,[(z+.212,.139),(z+h,.065)],0x8A969A,BLANK,METAL,8)
     for e in (-1.,1.):
      p.beam((x,y,z+h-1.16),(x+2.673*e,y,z+h),.089,.109,0xA4AEB0,BLANK,METAL)
      p.block(x+e*2.608,y,z+h,.813,.266,.126,0xA8B1B3,BLANK,METAL)
      p.block(x+e*2.608,y,z+h-.066,.788,.234,.076,0xFCE3BA,bulb(WARM,3.),LED)
      p.luminaire(x+e*5.119,y,z+h,17.583,1.092)
   band=med.buffer(.95 if p.main else .287,quad_segs=2,cap_style='flat').boundary.buffer(.085,cap_style='flat')
   p.zone(band&bed,YELLOW,.034)
  for j in range(1,count):
   if j==divider and leftToRight:continue
   ratio1=ratio(xs[j])
   for y in np.arange(9.61,extent-4.16,6.242):
    stripe(pt(ratio1,y),pt(ratio1,y+3.15))
  if p.main:
   for k,(a,b)in enumerate(zip(xs,xs[1:])):
    sign=p.face or (1 if k>=divider else -1)
    f=ratio((a+b)*.5)
    y=24.412 if sign==-q else 17.542
    A=pt(f,y+q*sign*2.72);X=pt(f,y-q*sign*2.72)
    C=pt(f,y+q*sign*.821)
    stripe(C,X,.35)
    n=unit(np.subtract(A,X));normal=np.array([n[1],-n[0]])
    p.zone(sh.Polygon([A,C+normal*.867,C-n*.533,C-normal*.867]),PALE,h=.033)
   # Reflectors on the diverging pavement edges.
   for line in edges:
    for i in np.arange(14.91,line.length-4.3,6.94):
     x,y=line.interpolate(i).coords[0]
     p.up(x,y,.007,.177,.187,.093,YELLOW,bulb(WARM,.651),LED)
