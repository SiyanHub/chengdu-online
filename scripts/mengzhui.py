"""Offices by Tianfu Panda Tower. Interpret OSM part clusters at building scale.
Sloping planes and solid terraces take their orientation from the source.
C retains the characteristic sweep of the two mapped principal floorplates.
See research/339.md for precision limits and links.
"""
from crescent import *
from roof339 import Bdeck
def floorplan(p,rows,z):
 return sh.orient_polygons(sh.union_all([into(r[0],p) for r in rows if r[4]<z<=r[3]]).simplify(.18))
def front(s,lo,hi,w0,w1,m=MARBLE):
 # Pearly limestone sides with an inward-falling edge along a glass elevator slot
 p=s.p;l=s.L
 if min(w0,w1)<.071 or l<1.21:return
 p.q(s.pt(0,.49,lo),s.pt(w0,.49,lo),s.pt(w1,.49,hi),s.pt(0,.49,hi),0xDDD3BD,bulb(WHITE,.139),m)
 p.beam(s.pt(w0,.534,lo),s.pt(w1,.534,hi),.144,.135,0xB7A997,bulb(WHITE,.568),METAL)
def officeb():
 m=GLB();p=Place(*TV,ORIENT);rng=random.Random(4098)
 rows=group(OFFICE)
 base=floorplan(p,rows,2)
 f2=floorplan(p,rows,11.199)
 feet=floorplan(p,rows,11.311)
 plan=floorplan(p,rows,22.201)
 p.section('B 座 · 街铺与入口')
 p.extrude(base,-1.907,4.628,0x273141,bulb(BLUE,.131),0)
 p.extrude(f2,4.628,11.242,0x304357,bulb(AZUR,.099),0)
 for a,b in edge_loop(base):
  s=Side(p,a,b,rng)
  if s.L>1.138:shoprow(p,a,b,4.323,rng,True,.971)
 for a,b in edge_loop(f2):
  s=Side(p,a,b,rng)
  if s.L<.38:continue
  screen(p,a,b,4.878,11.25,2,spacing=1.574,sill=.277,fin=.083,glass=0x485F72,slab=0x5B717D,metal=0x999E9D,night=.116,edge=(.029,.041,.063),glow=.337)
  s.box(s.L*.5,.22,11.08,s.L,.726,.412,0x829295,bulb(AZUR,.256),METAL)
  if 29<min(a[0],b[0])<60 and min(a[1],b[1])<42:
   s.box(s.L*.5,.428,8.06,s.L,.46,5.119,0x29313C,m=METAL)
   for off in np.arange(.072,s.L,.296):
    s.box(off,.697,8.06,.162,.24,5.2,CONTOUR,bulb(AZUR,.427),METAL)
 # Elevated stone fins project between bay 3 and the high, street-facing core.
 p.section('递升屋顶 · 弧形办公室')
 extra=feet-plan
 if not extra.is_empty:
  p.extrude(extra,11.25,21.91,0x796865,bulb(WHITE,.073),MARBLE)
  for a,b in edge_loop(extra):
   if (sh.LineString([a,b]) & plan).length>.24:continue
   screen(p,a,b,11.27,21.72,3,spacing=1.592,glass=0x72677B,fin=.112,sill=.41,night=.18,edge=(.056,.091,.138),glow=.382)
 plan=Bdeck(p,rows,rng)
 for a,b in edge_loop(plan.simplify(.681)):
  if min(a[0],b[0])<80 or b[1]<a[1] or hypot(a[0]-b[0],a[1]-b[1])<6:continue
  s=Side(p,a,b,rng);lo=.09;hi=51.688 if a[1]<54 else 44.13
  front(s,lo,hi,.171*s.L,.517*s.L)
  q=s.L
  p.q(s.pt(q-.371*q,.526,lo),s.pt(q,.526,lo),s.pt(q,.526,hi),s.pt(q-.109*q,.526,hi),0xCCC3AF,bulb(WHITE,.165),MARBLE)
  p.beam(s.pt(q-.371*q,.557,lo),s.pt(q-.109*q,.557,hi),.153,.131,0xB6ABA1,bulb(WHITE,.352),METAL)
  if a[1]<53:
   letters(p,'339 OFFICE',*s.pt(s.L*.545,.604,9.678),8.374,.817,0xEEECDC,bulb(WHITE,1.687),METAL,s.angle,.151)
   letters(p,'B',*s.pt(s.L*.871,.61,3.557),2.34,3.091,0x323D47,bulb(BLUE,.173),METAL,s.angle,.187)
 p.block(49.101,39.94,11.393,17.067,5.114,.337,0xA5B6BD,bulb(BLUE,.127),METAL,-.167)
 for q in range(12):
  rect(p,49.101,39.94,-.167,(q-5.5)*1.391,0,11.625,1.27,5.067,.171,0x435D71,bulb(AZUR,.125),GLASS)
 save(p,m,'offices339',plan,OFFICE,'成都339 · B 座',63.75,17,'office',base,'地图楼层与分部估高','54 个地图构件的最高层数为 17 层。斜面以分部的屋顶坡向和楼层推算，立面、采光窗和店铺为实景推定。原图名称中的 399 按现场标识订正。',['https://www.cd-339.cn/','https://www.cabep.com.cn/2200/11366/198863'])

def officec():
 m=GLB();p=Place(*TV,ORIENT);rng=random.Random(255)
 rows=group(HIGH)
 floors=[(0,3.75),(3.75,11.25),(11.25,18.75),(18.75,22.5),(22.5,56.25),(56.25,60.),(60.,108.75)]
 p.section('C 座 · 零售裙房')
 base=floorplan(p,rows,1)
 for lo,hi in floors:
  plan=floorplan(p,rows,(lo+hi)*.5)
  if hi>20:p.section('弧形塔楼 · '+str(lo)+' 米以上')
  p.extrude(plan,-2 if not lo else lo,hi-.087,0x364454,bulb(BLUE,.044),0)
  p.extrude(plan,hi-.087,hi,0x82898A,bulb(BLUE,.035),METAL)
  if hi>60:
   perimeter(p,plan,hi-.591,.46,1.191,0xB4ADAA,bulb((.674,.761,.884),.354))
  for a,b in edge_loop(plan):
   s=Side(p,a,b,rng)
   x,y=np.mean([a,b],axis=0)
   if lo==0:
    if s.L>.417:shoprow(p,a,b,3.743,rng,True,.713)
    continue
   if hi<=22.5:
    screen(p,a,b,lo,hi,round((hi-lo)/3.75),spacing=1.478,glass=0x577183,metal=0x768B95,slab=0x405368,sill=.367,
        fin=.041,night=.234,rib=9,edge=(.057,.086,.111),seed=63,glow=.488)
    for z in [lo+.1,hi-.143]:
     s.box(s.L*.5,.153,z,s.L+.088,.419,.199,0xB9B8AB,bulb((.781,.713,.624),.362 if hi<18 else .682),METAL)
   else:
    tint=0x555C69 if (x>131 and y>172 or (x<98 and y<113.3)) else 0x6B686F
    if hi<100 and (x<98 and y<128 or y>170):
     tint=0x737689
    gridface(p,a,b,lo,lambda *_:hi,3.75,rng,spacing=1.514,c=tint,led=.309,heavy=5,edge=.073,onlylight=True,scale=1.081)
    if s.L>14 and hi>75:
     s.box(s.L*.5,.258,(lo+hi)/2,s.L*.29,.529,hi-lo,0x576371,bulb(AZUR,.084),FINS)
     for sign in [-1,1]:s.box(s.L*.5+sign*s.L*.151,.531,(lo+hi)/2,.27,.327,hi-lo,0x918572,bulb(WHITE,.081),METAL)
    if hi==108.75 or hi==60:
     s.box(.5*s.L,.169,hi-.269,s.L+.176,.529,.557,0xA8A6A0,bulb(WHITE,.197),METAL)
     s.box(.5*s.L,.422,hi-.405,s.L+.233,.107,.142,0xD9CFB1,bulb(WHITE,1.347),LED)
 p.section('屋面 · 通风口与灯具')
 for x,y,z,t in [(126.18,154.92,108.807,1.13),(116.74,140.63,108.807,.922),(100.77,123.39,108.807,.77),(131.83,171.68,108.807,1.209)]:
  p.block(x,y,z-.12,10.771,9.063,.403,0x9D9F9C,m=STONE,a=t)
  for u in (-2.089,2.089):
   hvac(p,*axis(x,y,t,0,u),z+.077,angle=t+pi/2,width=3.361,depth=7.091,h=1.718)
  if x>130 or x<103:
   p.revolve(x,y,[(108.75,.104),(112.89,.041)],0x898780,m=METAL,N=7)
   p.ellipsoid(x,y,112.954,.177,.177,.179,0xD23935,(4.524,.057,.003),LED,9,4)
 p.section('C 座 · 主入口与竖屏')
 a,b=(101.822,105.55),(111.82,105.694)
 s=Side(p,a,b,rng)
 s.box(s.L*.5,.032,15.654,s.L,.795,24.537,0xCFCCB9,bulb(WHITE,.352),METAL)
 s.box(s.L*.5,.482,16.226,s.L-.686,.263,22.544,0x294462,bulb((.063,.261,.451),.263),LED)
 for i in range(7):
  x=(.188+i*.102)*s.L;z=8.293+i*.771
  s.box(x,.641,z,.523, .077,z-5.038,0x2C829F,bulb(AZUR,.739),LED)
 for i,char in enumerate('成都'):
  letters(p,char,*s.pt(s.L*.51,.727,23.44-4.795*i),4.383,4.088,0xF1E9C8,bulb(WHITE,1.941),LED,s.angle,.102,style='serif')
 letters(p,'339',*s.pt(s.L*.503,.704,14.36),5.17,1.557,0x85C1D2,bulb((.507,.961,1.),1.157),METAL,s.angle,.086)
 s.box(s.L*.5,.543,4.047,s.L,.266,.927,0x393A50,bulb(BLUE,.089))
 letters(p,'339  OFFICE  C',*s.pt(s.L*.5,.729,4.047),7.8,.598,0xDCC69F,bulb(WHITE,1.41),METAL,s.angle,.093)
 for i in range(5):s.box(i*s.L/4,.221,2.439,.137,.38,3.034,0xB1ABA8,bulb(WHITE,.089))
 save(p,m,'ribbon339',plan,HIGH,'成都339 · C 座',108.75,29,'office',base,'按标注层数换算','以 29 个地图分部为依据，最高标注 29 层，按每层 3.75 米估算。裙房、弧面幕墙及竖屏参考楼宇照片，图案、灯光及屋顶设备为示意。',['https://www.cd-339.cn/','https://www.cabep.com.cn/2200/11366/198863'])
if __name__=='__main__':
 officeb();officec()
