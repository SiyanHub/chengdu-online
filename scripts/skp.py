"""As-built visual approximation for Jincheng Plaza East.
The 13 m facade on SKP-S controls the vertical scale. Lighting, interiors
visible from outside, exact levels and intermediate steps are estimates.
"""
from skpmoss import *

def sidewall(p,q,low=L2,z=PL,reverse=False,split=LL,doors=False,close=False):
 # Illuminated recessed lattice under two white stone fascias.
 ring=sh.orient_polygons(q,exterior_cw=reverse).exterior
 t=sh.get_coordinates(ring)
 def pt(x):return np.c_[t,np.full(len(t),x)]
 def band(h,k,c,l,m):
  if k<h+.001:return
  p.loft((pt(h),pt(k)),c,l,m)
 for j,(h,k) in enumerate(((low,min(split,z)),(max(low,split),z))):
  if k<=h:continue
  deep=k-h>5.84
  offset=1.223 if j==0 and deep else .846
  band(h,h+.235,0x82705E,bulb(TAN,.165),METAL)
  band(h+.235,k-offset,0xAA8660 if j else 0x9A7954,bulb(TAN,.145 if j else .213),LACE)
  band(k-offset,k-offset+.126,0xEEE4C4,bulb(TAN,1.13),LED)
  band(k-offset+.126,k-offset+.233,0x564439,bulb(TAN,.235),METAL)
  band(k-offset+.233,k-.203,ALABASTER,bulb(WHITE,.442),MARBLE)
  band(k-.203,k,BRONZE,bulb(TAN,.246),METAL)
  # Shadow line and strip running around rounded corners.
  for H,w,d,c,l,m in [(k-offset+.239,.182,.197,BRONZE,bulb(TAN,.438),METAL),(k-.146,.159,.221,TILE,bulb(WHITE,.512),STONE)]:
   p.strip(pt(H),w,d,c,l,m)
  if deep:
   for d in np.arange(3.,ring.length,6.234):
    x,y=ring.interpolate(d).coords[0]
    p.block(x,y,(k-offset+h)*.5,.126,.122,k-offset-h,BRONZE if j else GRAPHITE,bulb(WHITE,.135),METAL)
  if j==0 and doors:
   arc=0.
   for a,b in zip(t,t[1:]):
    length=np.linalg.norm(a-b)
    if length<8.61:continue
    angle=atan2(b[1]-a[1],b[0]-a[0])
    width=length/(max(1,int(length/13.3)))
    for step in np.arange(width*.5,length-.02,width):
     ax,ay=a+(b-a)*(step/length)
     if close and abs(ax+208.92)<2 and -742.<ay<-701.:continue
     w=width*.833
     x0,y0=axis(ax,ay,angle,-w*.5,-.167);x1,y1=axis(ax,ay,angle,w*.5,-.167)
     screen(p,(x0,y0),(x1,y1),h,k-offset-.231,1,spacing=1.727,sill=.136,fin=.071,seed=int(2000+ax+ay),glass=0x56656D,night=.748,glow=.701)
     for s in (-1,1):rect(p,ax,ay,angle,s*w*.5,-.115,(k-offset+h)*.5,.389,.351,k-offset-h,BRONZE,bulb(TAN,.287),METAL)
 for t0 in np.arange(0,ring.length,9.42 if not reverse else 13.184):
  x,y=ring.interpolate(t0).coords[0]
  p.luminaire(x,y,low+1.25,8.742,.931)
def cap(p):
 p.section('地下二层 · 室外街巷与步行地坪')
 flat(p,CUT,L2-.022,0x9C988F,bulb(TAN,.158),MARBLE)
 flat(p,CUT-CUT.buffer(-1.372),L2+.012,0xD2C7B6,bulb(TAN,.335),MARBLE)
 sidewall(p,CUT,reverse=True,doors=True)
 p.section('上层 · 外环走廊')
 # Blend back into the terrain at the upper perimeter.
 ring=CUT.buffer(2.947)-CUT
 def grade(v):
  pts=sh.points(v);return PL+np.clip(sh.distance(CUT,pts)/2.947,0,1)*(sitegrade(p,v,.076)-PL)
 fitted(p,ring,grade,TILE,MARBLE,bulb(WHITE,.16),3.138)
 p.gdn.clear(-16.,-724.75,566.1,168.1)
 for x,y,w,d in [(-92.,-620.7,378.,54.),(191.,-628.,141.,41.),(-38.,-820.1,427.,44.)]:
  p.gdn.clear(x,y,w,d)
def baseModels(p):
 plot,ponds=whorls(p)
 p.section('南馆 · 圆角立面')
 sidewall(p,plot,doors=True,close=True)
 sidewalk(p,plot.boundary,cut=sh.box(-258.374,-812.,-237.92,-624.))
 return plot,ponds

def render():
 p=Field();m=GLB();p.prelim()
 ts=[tower(m,p,i) for i in range(6)]
 cap(p)
 plot,ponds=baseModels(p)
 for t in ts:
  q=sh.Point(t['x'],t['y'])
  inside=[(i,g)for i,g in enumerate(ponds)if g.covers(q)]
  assert len(inside)==1
  i,g=inside[0];t['basin']='w124241380'+str(i+5)
  t['splashClearance']=round(q.distance(g.boundary)-t['radius']-.548,3);assert t['splashClearance']>0
 print('spill check',ts)
 # CBMF includes pre-construction huts, subway works and vent shafts. In the finished
 # park and sponge garden, those footprints survive only in the sources view.
 old=outside(sh.box(-346.,-869.5,317.,-570.),p)
 used=[r[1] for r in registry().values() if r[1].startswith('c') and old.contains(r[0].centroid)]
 # Incorporate the additional levels, bridges and central shopping street.
 from skpgalleria import court
 from skpgarden import park
 from skpgates import approach
 court(m,p)
 park(m,p)
 used=sorted(set(used+approach(p)))
 centre(p,-95.,-723.)
 info=dict(towers=ts,masked=used,trees=len(p.gdn.sites),poolArea_m2=round(sum(u.area for u in ponds),2),deckArea_m2=round(plot.area,2),cutArea_m2=round(CUT.area,2),paths=sorted(p.used),lights=len(p.pools))
 print('SKP',info['trees'],'trees',info['lights'],'lights','paths',len(p.used),'masked',len(used))
 dump('checks/v2/skp.json',info,True)
 p.export(m,'成都 SKP · 下沉街区与屋顶公园',mirror=p.mirrors,replaces=used,**p.gdn.export())
 publish(m,'skp')
if __name__=='__main__':render()
