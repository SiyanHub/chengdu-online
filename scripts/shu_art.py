"""Hand-drafted sculptural details for the civic plaza. Bronze/gold finishes,
trails, regional motifs and illumination are photo interpretations."""
from urban import *
MIDGOLD=0xE9AE46;GLINT=0xFCD271;BRONZE=0x325C57;DEEP=0x17433E
def sunbird(p):
 p.section('太阳神鸟 · 斜置石台与灯阵',STONE)
 p.revolve(0,0,[(-.16,7.41),(.25,7.41),(.34,7.21)],0x706454,bulb(AMBER,.09),N=96)
 light=bulb(AMBER,1.46)
 band(p,0,0,7.302,.262,.31,.12,GLINT,light,COPPER,n=96)
 def slope(u,v,h):return (u,v,.571+.026*v+h)
 p.extrude(disk(0,0,7.219,112),-.255,-.031,0x986939,bulb(AMBER,.126),COPPER,fn=slope)
 p.extrude(disk(0,0,7.193,112),-.031,.006,0x9E3925,(.58,.056,.015),CERAMIC,fn=slope)
 for r,w in [(7.183,.21),(6.805,.093),(4.071,.106)]:
  p.extrude(ring(0,0,r,r-w,112),.01,.091,GLINT,bulb(AMBER,.93),COPPER,fn=slope)
 for j,b in enumerate(angles(80)):
  x,y,z=slope(6.896*cos(b),6.896*sin(b),.09)
  p.block(x,y,z,.076,.125,.038,0xFFF5AE,bulb(WHITE,3.79),LED,b)
 # Twelve spinning cut-outs of the inner gilded ring.
 p.section('十二芒与四鸟 · 金色浮雕',COPPER)
 for ang in angles(12):
  outline=chain((1.532,0),[(2.64,.071),(3.613,.89),(3.76,1.441)],[(3.528,1.971),(3.171,2.39)],[(3.026,1.432),(2.18,.799),(1.532,0)],n=9)
  g=affinity.rotate(sh.Polygon(outline).buffer(0),ang,(0,0),use_radians=True)
  p.extrude(g,.015,.091,GLINT,bulb(AMBER,1.19),fn=slope)
 # Sketch the long-neck birds in angular/radial coordinates around the sun.
 contour=chain((.018,5.34),[(.17,5.86),(.44,6.49),(.94,6.48)],[(.68,6.18),(.28,5.65),(.24,5.34)],[(.5,5.68),(.7,5.92),(1.078,5.639)],[(.84,5.57),(.37,5.04),(.38,4.76)],[(.694,4.48),(1.115,4.308),(1.344,4.502)],[(1.403,4.543),(1.455,4.795),(1.558,4.969)],[(1.482,4.572),(1.45,4.235),(1.21,4.20)],[(.52,4.151),(.45,4.281),(.28,4.36)],[(.13,4.114),(.02,4.616),(.049,4.917)],[(.012,5.08),(-.039,5.23),(-.048,5.44)],[(.004,5.309),(.018,5.34)],n=7)
 for a in angles(4,.33,TAU+.33):
  outline=[(r*cos(a-u),r*sin(a-u)) for u,r in contour]
  g=sh.Polygon(outline).buffer(0)-disk(4.69*cos(a-.139),4.69*sin(a-.139),.1,12)
  p.extrude(g,.011,.115,GLINT,bulb(AMBER,1.27),fn=slope)
 for a in angles(16):
  x,y=8.715*cos(a),8.715*sin(a)
  p.revolve(x,y,[(0,.115),(.13,.15),(.89,.045),(.91,.061)],0x797568,bulb(AMBER,.06),METAL,8)
  p.ellipsoid(x,y,.965,.078,.078,.078,0xE9D8BF,bulb(WHITE,.5),METAL,N=7,K=4)
  b=a+TAU/16
  p.strip([xy(0,0,8.715,a,.838),xy(0,0,8.715,b,.838)],.03,.022,0x676767,m=METAL)
def cloud(p,x,y,z,r,height,count,cap=False):
 # Repeated incised scrolls on the shaft and underside.
 for a in angles(count):
  t=np.linspace(0,1,19);u=np.cos(2.91*pi*t)*(1-t*.735)
  v=np.sin(2.91*pi*t)*(1-t*.735)
  if cap:
   vec=[xy(x,y,r+f*height*.49,a+g*pi*.92/count,z+f*height*.054) for f,g in zip(u,v)]
  else:vec=[xy(x,y,r,a+g*pi*.885/count,z+f*height*.5) for f,g in zip(u,v)]
  pipepath(p,vec,.031 if r>1 else .023,MIDGOLD,bulb(AMBER,.9),COPPER,4,False)
def fret(p,x,y,z,r,width,count,vertical=False):
 for a in angles(count):
  for dx,dy,w,h in [(.5,.09,1,.18),(.092,.55,.182,.9),(.385,.91,.766,.18),(.68,.674,.17,.589),(.531,.446,.383,.158)]:
   b=a+TAU*dx/count
   if not vertical:
    rr=r+width*(dy-.5);p.block(x+rr*cos(b),y+rr*sin(b),z,.037*.84+h*width,w*TAU*rr/count+.01,.042,MIDGOLD,bulb(AMBER,.675),COPPER,b)
   else:
    rr=r;p.block(x+rr*cos(b),y+rr*sin(b),z+width*(dy-.5),.036,w*TAU*rr/count+.01,h*width,MIDGOLD,bulb(AMBER,.511),COPPER,b)
def dragon(p,x,y,base,high,phase,side):
 p.section(side+' · 青铜柱与金纹',COPPER)
 # Datum is floor of lower court in the east and edge of the pool in the west.
 z=base;H=high
 p.revolve(x,y,[(z-.1,2.14),(z+.17,2.14),(z+.31,1.23),(z+.48,1.125),(z+.56,.859),(z+.623,.695),(z+.69,.597),(H-4.06,.597),(H-3.78,.93),(H-3.64,1.26)],DEEP,(.014,.112,.11),N=32)
 for t in np.arange(z+1.101,H-4.12,.906):
  band(p,x,y,.627,t+.363,t+.422,.05,BRASS,bulb(AMBER,.82),n=32)
  cloud(p,x,y,t,.613,.762,6)
 fret(p,x,y,H-4.248,.61,.303,12,True)
 p.section(side+' · 开口铜盘与连续回纹',COPPER)
 # Dish underside, lip, and open concave top in separate materials.
 p.revolve(x,y,[(H-3.783,.814),(H-3.71,2.167),(H-3.555,4.11),(H-3.29,6.01),(H-3.079,7.07),(H-2.744,7.958),(H-2.539,8.199),(H-2.438,8.248)],0x3E7971,(.02,.306,.35),N=80,caps=False)
 p.revolve(x,y,[(H-2.44,8.25),(H-2.322,8.256),(H-2.323,8.082),(H-2.401,7.944),(H-2.651,7.343),(H-3.011,6.142),(H-3.282,3.671),(H-3.35,1.),(H-3.35,.22)],0x839696,(.183,.247,.25),METAL,80,caps=False)
 band(p,x,y,8.257,H-2.378,H-2.306,.13,0xF2DDAC,bulb(WHITE,1.46),LED,n=96)
 for r in [6.197,6.95]:
  band(p,x,y,r,H-3.393+.234*(r-6.214),H-3.32+.234*(r-6.214),.063,BRASS,bulb(AMBER,.94),n=96)
 # Plane of the motif follows the dished surface.
 start=len(p.v);fret(p,x,y,H-3.286,6.539,.571,60)
 for k in range(start,len(p.v)):
  u,v,q=p.v[k];p.v[k]=(u,v,q+(hypot(u-x,v-y)-6.539)*.203)
 cloud(p,x,y,H-3.789,2.116,1.699,10,True)
 p.pipe((x,y,H-3.521),(x,y,H-.357),.168,0xF4E8CA,bulb(WHITE,.29),METAL,N=16)
 p.section(side+' · 三道镀金螺旋飘带',COPPER)
 # Section changes gradually from a narrow tail to broad ridged ribbons.
 def spiral(u,offset=0,dz=0):
  a=phase+u*TAU*1.269
  rr=np.interp(u,[0,.1,.32,.43,.60,.674,.77,.83,.90,.95,1],[4.51,6.879,7.668,7.968,8.239,8.674,8.67,7.2,4.735,2.88,.19])
  el=np.interp(u,[0,.145,.346,.6,.692,.758,.87,.96,1],[z+.13,(z*.84+(H-3.6)*.16),z*.46+(H-3.649)*.54,H-4.616,H-3.411,H-1.994,H-.971,H-.58,H-.56])
  return xy(x,y,rr+offset,a,el+dz*(.365+.635*min(u*6,1)))
 t=np.linspace(0,1,201)
 for tier in range(3):
  lo=(tier-1)*.334
  cross=[(-.26,-.142),(.192,-.142),(.248,-.073),(.252,.088),(.203,.143),(-.21,.143),(-.26,.096),(-.26,-.142)]
  for i,(A,B) in enumerate(zip(cross,cross[1:])):
   aa,bb=A;cc,dd=B
   c=0xCF8925 if i==0 else 0xFFDD76 if i in (3,4) else 0xEEB039
   p.loft([[spiral(q,aa,lo+bb) for q in t],[spiral(q,cc,lo+dd) for q in t]],c,bulb(AMBER,[.693,1.72,1.36,2.304,1.52,.973,.746][i]),COPPER,True)
 # Upturned head, brows, stylised snout. Coils pass the lip at its tangent.
 end=phase+1.269*TAU;dx,dy,_=spiral(1)
 def head(v,f,h):return (*axis(dx,dy,end,v,f),H+h)
 p.beam(head(.22,0,-.459),head(-.398,.26,-.295),.423,.32,0xF3BE51,bulb(AMBER,1.6),COPPER)
 for s in [-1,1]:
  pipepath(p,[head(.24,s*.183,-.404),head(.356,s*.351,-.28),head(.604,s*.446,-.116),head(.723,s*.484,-.064)],[.099,.081,.049,.026],GLINT,bulb(AMBER,1.83),COPPER,6)
  p.ellipsoid(*head(-.128,s*.234,-.267),.09,.088,.091,0x6D4030,bulb(AMBER,.16),N=7,K=4)
 p.ellipsoid(*head(-.397,.136,-.201),.229,.226,.197,BRASS,bulb(AMBER,1.68),N=10,K=6)
def cultural(p,x,y,spin=0):
 p.section('十二文化柱 · 青铜纹饰与金球',COPPER)
 p.revolve(x,y,[(-.12,1.17),(.225,1.17),(.246,1.026),(.803,1.014),(.963,.84),(1.21,.765),(1.346,.626),(9.786,.632),(10.321,.746),(11.876,.778),(12.272,.93),(12.39,.846),(12.482,1.087),(12.604,1.077),(12.928,.64),(13.107,.56)],0x2D5753,(.033,.127,.102),N=20)
 for h,r in [(.864,1.013),(1.194,.805),(1.424,.69),(9.643,.729),(9.893,.75),(10.326,.828),(12.21,.937),(12.463,1.116),(13.019,.62)]:
  band(p,x,y,r,h,h+.097,.257,0xBC9153,bulb(AMBER,.478),COPPER,n=20)
 p.ellipsoid(x,y,13.974,.997,.99,1.027,MIDGOLD,bulb(AMBER,.687),N=16,K=10)
 for a in angles(4,spin,spin+TAU):
  for z in [2.32,4.01,5.69,7.35,9.015]:
   r=.641
   p.block(x+r*cos(a),y+r*sin(a),z,.047,.298,1.482,0x34504B,bulb(AMBER,.064),COPPER,a)
   for h in [-.468,.468]:
    p.block(x+(r+.024)*cos(a),y+(r+.024)*sin(a),z+h,.072,.318,.1,0xD8AF6A,bulb(AMBER,.286),COPPER,a)
  for z,r,R in [(11.12,.785,.53),(13.952,.941,.373)]:
   p.pipe(xy(x,y,r-.105,a,z),xy(x,y,r+.061,a,z),R,0x962C1F,(.362,.035,.01),COPPER,N=12)
   for b in angles(5):
    p.beam(xy(x,y,r+.069,a,z),xy(x,y,r+.076,a+sin(b)*.33,z+cos(b)*R*.72),.051,.034,GLINT,bulb(AMBER,.441),COPPER)
def floodlight(p,x,y):
 p.section('高杆灯 · 25 米',METAL)
 p.revolve(x,y,[(-.12,.578),(.336,.578),(.384,.442),(1.201,.392),(1.264,.269),(23.549,.181),(24.393,.181)],0xBEBDBC,bulb(WHITE,.08),METAL,N=12)
 band(p,x,y,1.326,23.594,23.698,1.218,0x656868,bulb(WHITE,.131),n=22)
 for i,a in enumerate(angles(8)):
  p.beam((x,y,24.53),xy(x,y,1.269,a,23.662),.052,.051,0x74786F)
  for z in (23.813,24.421):
   p.block(*xy(x,y,1.239,a,z),.31,.628,.509,0x424644,a=a)
   p.block(*xy(x,y,1.393,a,z),.045,.529,.421,0xFAF6F1,bulb(WHITE,7.512),LED,a)
  p.block(*xy(x,y,1.251,a,23.533),.591,.563,.063,0xFAEEDD,bulb(WHITE,5.691),LED,a)
 p.revolve(x,y,[(24.37,.21),(24.78,.105),(25,.036)],SILVER,N=8)
