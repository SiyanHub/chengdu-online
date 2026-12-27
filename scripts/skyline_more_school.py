"""Photo-guided low-rise massing on the archived Jincheng school footprints.

Window rhythm and heights are indicative. No part of this file describes
a surveyed building, room, access route or present school operations.
"""
from skyline_more import *
CAMPUS='w946734508'
DINING='w729995061'
# The third value is the visible band count chosen for the model, not a
# verified floor count. roof projections are included in the declared height.
HALLS=[
 ('w729995059','公寓群南折翼',7),
 ('w729995060','公寓群北折翼',7),
 ('w729995063','公寓群北侧短翼',6)]
WINGS=[
 ('c3509372','西侧教学翼',5),
 ('c3509295','南区北翼',6),
 ('c670141','南区南翼',6)]
LINKS=['https://intl.jpgzx.com/environment.aspx?t=9',
       'https://www.sohu.com/a/393267096_120051834',way(CAMPUS)]
PLASTER=0xe5e7df
MOSS=0xa6c54b
IVY=0x8eb137
CHALK=0xf5f4ec
SAND=0xa78c5d
SLATE=0x566469
DORM_PITCH=3.24
SCHOOL_PITCH=3.75
DECK=10.08
TOP=13.12
TREES=[(-24,38),(51,28),(20,21),(-23,17),(39,-2),(40,-16),(33,-22),(44,-21),(57,-18),(-23,-34)]
COURTS=[(-11,14,-33),(10,-15,-42),(-13,-8.2,90),(16,4,0)]

def court(x,y,a):
 return rotate(box(x-7.253,y-3.567,x+7.253,y+3.567),a)

def frame(f,u,z,w,h,c,t=.14,off=.264):
 for sign in (-1.,1.):
  f.post(u+sign*(w-t)/2,off,z,t,off+.03,h,c,STONE)
  f.strip(u,off,z+sign*(h-t)/2,w-2*t,off+.03,t,c,STONE)
def residence(f,i,count,seed):
 rng=random.Random(82174*seed+i*67)
 top=count*DORM_PITCH
 if f.w<8:return
 if f.w<=20:
  # Blank end panels and recesses; no full run of balcony bays here.
  width=min(4.04,f.w*.37)
  f.panel(0,.044,top*.5,width,top,SLATE,STONE)
  for level in range(count):
   z=(level+.5)*DORM_PITCH+.09
   f.panel(0,.073,z,width-.45,2.15,0x3b5660,GLASS,bulb(WHITE,.066))
   f.strip(0,.186,z+1.12,width-.16,.182,.189,PLASTER,STONE)
   f.panel(0,.09,z,width-.461,.081,MID,METAL)
  for j in range(9):f.post((j-4)*(width-.243)/9,.197,top/2,.083,.153,top,SAND,METAL)
  f.post(-width/2-.22,.171,top/2,.393,.184,top,MOSS,STONE)
  return
 n=round((f.w-1.1)/4.423);span=(f.w-1.08)/n
 for j in range(n):
  u=(j+.5-n/2)*span
  side=1. if j%2 else -1.
  x=u-side*span*.136; aux=u+side*span*.349
  for level in range(count):
   z=(level+.5)*DORM_PITCH+.11
   if not level and j in (n//2,n//2+1):
    f.panel(u,.016,1.465,span-.062,2.934,0x394e55,GLASS,bulb(WHITE,.113))
    f.post(u,.073,1.436,.076,.06,2.883,MID,METAL)
    f.strip(u,.81,2.87,span,.822,.129,SLATE,METAL)
    continue
   color=rng.choice([MOSS,IVY,0xb3c856,PLASTER,0xc2c9ba])
   width=.629*span
   glass=rng.choice([0x3a535a,0x42626c,0x293f4a])
   light=bulb(rng.choice([TEA,WHITE]),.178 if rng.random()<.34 else .012)
   f.panel(x,.021,z-.053,width-.155,2.413,glass,GLASS,light)
   frame(f,x,z,width,2.722,color,t=.167,off=.397)
   f.panel(x,.046,z+.134,.068,2.263,METAL_LIGHT,METAL)
   f.panel(x,.042,z+.692,width-.258,.068,METAL_LIGHT,METAL)
   # Each projecting balcony has a shallow deck and a slender rail.
   f.strip(x,.457,z-1.287,width,.494,.136,0x9ca291,STONE)
   f.panel(x,.463,z-.36,width-.064,.062,SAND,METAL)
   for t in range(7):f.panel(x+(t-3)*(width-.186)/6,.452,z-.812,.028,.906,SAND,METAL)
   f.panel(aux,.025,z+.367,.741,1.284,DARK,GLASS,bulb(ICE,.036))
   f.panel(aux,.048,z+.29,.733,.043,METAL_LIGHT,METAL)
   f.panel(aux,.048,z-.151,.737,.093,MID,METAL)
   if level%2==j%2:
    for t in range(3):f.panel(aux,.095,z-.71+t*.113,.74,.056,SAND,METAL)
 f.band(top-.096,.391,.28,PLASTER,.431,STONE)
def study(f,i,count):
 if f.w<5.1:return
 tall=count*SCHOOL_PITCH
 if f.w<24:
  w=.488*f.w
  f.panel(0,.035,tall*.5,w,tall,SLATE,METAL)
  for j in range(count):
   z=(j+.5)*SCHOOL_PITCH
   f.panel(0,.046,z,w-.184,2.84,0x355766,GLASS,bulb(WHITE,.073))
   f.panel(0,.061,z+.596,w-.212,.075,MID,METAL)
  for u in np.arange(-w/2,w/2,.439):
   f.post(u,.281,tall/2,.092,.286,tall,0xad7b49,WOOD)
  frame(f,0,tall*.5,w+.491,tall,PLASTER,.237,.332)
  return
 rng=random.Random(73419+i)
 n=round((f.w-1.044)/8.25);dx=(f.w-1.044)/n
 for j in range(n):
  u=(j+.5-n/2)*dx
  f.panel(u,.014,1.732,dx-.049,3.691,0x2f454c,GLASS,bulb(TEA,.073))
  for x in range(5):f.post(u+(x-2)*dx/5,.168,1.733,.099,.212,3.679,MID,METAL)
  f.post(u-dx/2,.501,1.687,.554,.569,4.45,PLASTER,STONE)
  for level in range(1,count):
   z=(level+.5)*SCHOOL_PITCH
   reveal=0x91b631 if rng.random()>.37 else 0xc9d3ba
   frame(f,u,z,dx-.017,SCHOOL_PITCH-.01,PLASTER,.281,.551)
   f.panel(u,.085,z,dx-.31,3.623,reveal,STONE)
   f.panel(u,.148,z+.12,dx-1.024,2.487,0x344f5a,GLASS,bulb(WHITE,.102 if rng.random()<.46 else .014))
   f.strip(u,.258,z-1.103,dx-1.005,.2,.134,PLASTER,STONE)
   f.panel(u,.218,z+.677,dx-1.03,.077,MID,METAL)
   for t in range(6):
    f.post(u+(dx-1.067)*(t-2.5)/5,.211,z+.123,.063,.071,2.411,SLATE,METAL)
   if (j+level)%3==0:
    for t in range(6):f.post(u+(t-2.5)*.215+dx*.309,.465,z,.103,.354,3.184,0xb08050,WOOD)
 f.band(SCHOOL_PITCH,.639,.316,PLASTER,.653,STONE)
 f.band(tall-.118,.597,.436,PLASTER,.643,STONE)

def pave(p,geometry,c,d=.095):
 for co,tri in triangulate(sh.segmentize(geometry,1.98)):
  vertices=[(x,y,p.surface(x,y)+d)for x,y in co]
  p.mesh(vertices,tri,c,m=STONE)
def theatre():
 # The published section shows a sunken courtyard. The runtime ground is
 # continuous, so only a fan of coloured paving is represented at grade.
 return Point(40.,14.).buffer(13.1,quad_segs=24)
def patio(p):
 p.section('餐厅院落 · 露天剧场铺装意向')
 ring=theatre()
 adj=[p.into(shape(JY,k))for k,*_ in HALLS]
 # Preserve actual sampled tree positions. The dark circular surrounds are
 # drawn only in the new paving, leaving the city tree collection intact.
 trees=TREES
 holes=sh.union_all([Point(*q).buffer(1.364,quad_segs=7)for q in trees])
 garden=p.domain.buffer(7.39,quad_segs=6).union(ring.buffer(.51))
 for wall in [p.domain,*adj]:
  garden=garden.difference(wall.buffer(.066))
 apron=garden.difference(holes).difference(ring)
 pave(p,apron,0xbbb9ad)
 pave(p,garden.intersection(holes.buffer(.296)).difference(holes),0x766f60,.133)
 pave(p,apron.intersection(p.domain.buffer(3.33)).difference(p.domain.buffer(2.916)),0x797b76,.139)
 pave(p,ring,0xc9bea7,.105)
 for i in range(7):
  r=6.191+i*.977
  for j in range(26):
   a=(j-13)*.142+.278
   d=.14 if j%7 else .061
   edge=circular(40.,14.,r,a,a+d,n=2)+circular(40.,14.,r+.767,a+d,a,n=2)
   q=Polygon(edge)
   pave(p,q,0xb29575 if j%7 else 0x948a75,.151)
   if j%7:
    edge=circular(40.,14.,r,a,a+d,n=2)+circular(40.,14.,r+.073,a+d,a,n=2)
    pave(p,Polygon(edge),0x74664e,.174)
 for i in range(12):
  g=Point(40.,14.).buffer(3.078+i*.157)
  pave(p,g.difference(g.buffer(-.099)),0xa19076,.148)

def setback(p,profile):
 apron=p.domain.buffer(3.742,quad_segs=2).difference(p.domain)
 for k in DATA[JY]['blocks']:
  if k in p.ids:continue
  g=p.into(shape(JY,k))
  if apron.intersects(g):apron=apron.difference(g.buffer(.166))
 pave(p,apron,0xbdbdb4)
 pave(p,apron.difference(p.domain.buffer(3.456,quad_segs=2)),0x888982,.137)
 for a,b in outlines(profile):
  f=Face(p,a,b)
  if f.w<24:continue
  for u in np.arange(-f.w/2+1.84,f.w/2-1.177,2.3):
   f.box(u,.742,f.foot(u,.777)+.131,.078,1.405,.036,0x898981,STONE)
def block(doc,oid,title,bands,apartments):
 p=Tower(JY,[oid])
 roof=(DORM_PITCH if apartments else SCHOOL_PITCH)*bands
 p.section('公寓群 · 外部体量推算' if apartments else '教学区 · 低层体量推算')
 p.extrude(p.domain,-.597,roof,PLASTER,m=STONE)
 terrace(p,p.domain,roof+.009,0xbbbcb5,False)
 parapet=p.domain.difference(p.domain.buffer(-.21,join_style='mitre'))
 p.extrude(parapet,roof+.211,roof+.857,PLASTER,m=STONE)
 anchor=sh.maximum_inscribed_circle(p.domain,tolerance=.075).coords[0]
 long=max(outlines(p.domain),key=lambda x:length(*x))
 rot=Face(p,*long).angle
 f=Face.axis(p,*anchor,5.9,rot)
 f.box(0.,0.,roof+1.176,5.27,3.638,2.33,0xc4c9c5,STONE)
 f.box(0.,0.,roof+2.375,5.46,3.817,.114,0xadb8b7,METAL)
 for u in (-1.6,0,1.6):
  f.panel(u,1.826,roof+1.384,1.249,.861,SLATE,METAL)
  for k in range(5):f.panel(u,1.861,roof+1.081+k*.155,1.218,.04,MID,METAL)
 p.section('青白窗套与栏杆'if apartments else'白框窗洞与木色竖片')
 for i,(a,b) in enumerate(outlines(p.domain.simplify(.03))):
  f=Face(p,a,b)
  if apartments:residence(f,i,bands,int(oid[-2:]))
  else:study(f,i,bands)
 if not apartments:setback(p,p.domain.simplify(.03))
 h=round(roof+2.432,3)
 if apartments:
  basis='参考建筑师公布的公寓实景和花瓣形餐厅周边位置。无逐栋楼高记录。'
  detail='保留社区地图轮廓，按约六到七排窗带估算。立面、分翼用途及屋面小间均为示意。'
 else:
  basis='校界内的遥感轮廓。参考公开总图和教学楼照片估算低层体量，轮廓与用途有偏差风险。'
  detail='保留原轮廓，按校舍照片约五至六层的尺度推算。只表现现有轮廓范围，未补绘缺失的中庭和连接楼。'
 p.add(doc,'金苹果锦城一中 · '+title,h,basis,detail,LINKS,use='school',
       src='photo'if apartments else'evidence',estimatedBands=bands,surveyed=False)
 # CBMF identifiers are local inventory keys, not OSM way identifiers.
 if not oid.startswith('w'):doc.j['nodes'][-1]['extras']['links']=LINKS.copy()

def badminton(p,x,y,angle):
 f=Face.axis(p,x,y,13.4,math.radians(angle))
 h=DECK+.032
 f.box(0,0,h-.033,14.506,7.134,.068,0x539b86,STONE)
 def stripe(u,v,w,d):
  p.q(*(f.xyz(u+a*w/2,v+b*d/2,h+.022)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]),CHALK,BLANK,STONE)
 for s in (-1,1):
  for d in (3.05,2.59):stripe(0,s*d,13.4,.059)
  for u in (6.7,5.94,1.98):stripe(s*u,0,.059,6.10)
  stripe(s*4.34,0,4.72,.059)
  f.box(0,s*3.168,h+.739,.066,.075,1.477,DARK,METAL)
 f.box(0,0,h+1.492,.044,6.389,.066,CHALK,METAL)
 for j in range(5):f.box(0,0,h+.964+j*.103,.014,6.332,.014,DARK,METAL)
def lantern(p):
 # A ribbed shallow barrel light, interpreted from the published roof axon.
 f=Face.axis(p,0,0,14.,math.radians(-12))
 f.box(0,0,DECK+.575,14.,6.6,1.134,PLASTER,STONE)
 def pt(x,i):
  a=i*pi/10
  return f.xyz(x,3.191*cos(a),DECK+1.116+1.857*sin(a))
 for i in range(10):
  p.q(pt(-6.811,i),pt(6.811,i),pt(6.811,i+1),pt(-6.811,i+1),0x79a9b3,bulb(TEA,.118),GLASS)
  for s in (-1.,1.):
   u=s*6.811
   p.tri(f.xyz(u,0,DECK+1.075),pt(u,i),pt(u,i+1),0x456272,bulb(TEA,.077),GLASS)
 for k in range(13):
  u=(k-6)*1.135
  p.strip([pt(u,i)for i in range(11)],.119,.089,METAL_LIGHT,m=METAL)
 f.box(0,0,TOP-.063,13.873,.219,.126,PLASTER,METAL)

def dining(doc):
 p=Tower(JY,[DINING])
 p.section('花瓣形餐厅 · 架空体量示意')
 g=p.domain
 inside=g.buffer(-2.031,join_style='mitre')
 p.extrude(inside,-.662,4.046,0x384b54,m=METAL)
 for a,b in outlines(inside):
  f=Face(p,a,b)
  n=max(1,round(f.w/1.526))
  for i in range(n):
   u=f.w*((i+.5)/n-.5)
   f.panel(u,.061,1.926,f.w/n-.061,4.126,0x25454f,GLASS,bulb(TEA,.169))
   f.panel(u,.078,2.791,f.w/n,.066,MID,METAL)
 p.extrude(g,3.921,4.539,PLASTER,m=STONE)
 p.extrude(g,4.517,DECK-.636,0x304650,m=METAL)
 p.extrude(g,DECK-.664,DECK-.039,CHALK,m=STONE)
 p.extrude(g,DECK-.051,DECK,0x91b490,m=STONE)
 p.extrude(g.difference(g.buffer(-.296,join_style='mitre')),DECK-.04,DECK+.287,PLASTER,m=STONE)
 p.section('餐厅 · 玻璃与遮阳竖片')
 for j,(a,b) in enumerate(outlines(g)):
  f=Face(p,a,b)
  n=max(2,round(f.w/.824));w=f.w/n
  for i in range(n):
   u=(i+.5-n/2)*w
   f.panel(u,.028,6.985,w-.039,4.871,0x376171,GLASS,bulb(WHITE,.123 if i%5 else .082))
   f.post(u-w/2,.278,6.984,.063,.301,4.891,
          [MOSS,IVY,PLASTER,0xb9c862][(i+j)%4],METAL)
   if i%6==2:
    f.p.revolve(*f.xy(u,-.642),[(-.47,.231),(4.01,.231)],CHALK,m=STONE,N=9)
   if i%2==0:f.post(u,.015,DECK+.62,.044,.066,1.075,MID,METAL)
  f.band(6.273,.11,.136,MID,.097,METAL)
  f.band(DECK-.414,.31,.706,CHALK,.297,STONE)
  f.band(DECK+.841,.07,.045,MID,.017,METAL)
  f.band(DECK+1.161,.08,.078,MID,.022,METAL)
  f.band(4.443,.291,.311,CHALK,.284,STONE)
  f.panel(0,.21,4.211,f.w,.071,CHALK,LED,bulb(WHITE,.447))
 p.section('活动屋面 · 球场线与采光棚推算')
 for args in COURTS:badminton(p,*args)
 lantern(p)
 for x,y,a in [(-10,-20,.17),(5,18.3,.41)]:
  f=Face.axis(p,x,y,5,a)
  f.box(0,0,DECK+.29,5.,2.4,.6,0x768783,METAL)
  for i in range(12):f.box((i-5.5)*.392,0,DECK+.66,.222,2.504,.143,PLASTER,METAL)
 patio(p)
 p.add(doc,'金苹果锦城一中 · 花瓣形餐厅',TOP,
       '校方和设计资料描述花瓣形餐厅，设计图显示六组就餐区。社区地图有对应的多瓣轮廓。',
       '按架空空间和活动屋面估算。采光棚、运动场线与铺装均为推算，露天剧场仅用地面扇形图案示意。',
       LINKS,use='school',src='photo',surveyed=False,estimatedRoof_m=DECK)
def build(doc):
 campus=shape(JY,CAMPUS,True)
 for oid,*_ in [*HALLS,*WINGS,(DINING,)]:
  assert campus.covers(shape(JY,oid))
  assert DATA[JY]['blocks'][oid]['source']in('match','blend','cb')
 for a in HALLS:block(doc,*a,True)
 for a in WINGS:block(doc,*a,False)
 dining(doc)
if __name__=='__main__':build_extra(JY,build)
