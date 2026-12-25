"""交子双塔。Physical ellipsoid, independent inner and outer walls.
The upper lip curves down into an opening on the park side. Model dimensions
are inferred from the mapped base, programme and architectural photographs.
"""
from icelace import *
from stock import stock
from conservation import revise,proof
K='0_-2'
SOUTH='w475895964';NORTH='w475895965'
FROST=0xC1C8C9;RAIL=0x89979E;TINT=0x34495B;PANEL=0x526A7B;DEEP=0x192E3F
MOON=(.644,.824,1.);LOW=(.066,.104,.158)
def register():
 a={}
 for oid,side,lev,use in [(SOUTH,'南塔 · 写字楼',48,'office'),(NORTH,'北塔 · 公寓',58,'apartments')]:
  a[oid]=proof(K,'doc','交子双塔 · '+side,218.,lev,'交子公园金融商务区资料，南塔 48 层、北塔 58 层。远景以椭圆切顶轮廓代表双层外皮。',kind=use,tags={'roof:shape':'flat'})
 revise(a)
def unit_row(a):return a[:,:2]/np.maximum(np.linalg.norm(a[:,:2],axis=1),1.e-6)[:,None]
def make_tower(model,g,side):
 south=side<0
 num=48 if south else 58
 name='南塔 · 写字楼' if south else '北塔 · 公寓'
 oid=SOUTH if south else NORTH
 rx,ry=(28.49,18.918) if south else (26.239,17.189)
 angle=atan2(side*(.503 if south else .517),-.864 if south else -.856)
 p=Place(*g.centroid.coords[0],angle)
 # X toward the western side and outside, -X toward the conference hall.
 rng=random.Random(num)
 def scale(z):
  t=np.asarray(z)/218
  return 1.042-.315*(t-.322)**2
 def ellipse(theta,z,delta=0):
  t,z=np.broadcast_arrays(theta,z)
  return np.column_stack([(rx*scale(z)+delta)*np.cos(t)+1.072*(z/218)**2,(ry*scale(z)+delta)*np.sin(t),z])
 # Arc-length stationing prevents stretching panels on the narrow ends.
 t=np.linspace(0,pi,640)
 s=np.r_[0,np.cumsum(np.hypot(rx*np.diff(np.cos(t)),ry*np.diff(np.sin(t))))]
 def station(n,open_angle=0,t=t,s=s):
  d=np.interp(pi-open_angle,t,s)
  arc=np.linspace(-d,d,n+1)
  return np.interp(abs(arc),s,t)*np.sign(arc)
 def shape(z,n=94,offset=0):
  return sh.Polygon(ellipse(station(n),z,offset)[:,:2])
 base=shape(0)
 print(oid,'footprint overlap IoU',round((outside(base,p)&g).area/(outside(base,p)|g).area,4),'model',rx,ry)
 p.section('首层 · 退入玻璃门厅与入口雨棚',MARBLE)
 p.extrude(shape(0,95,.18),-1.39,.385,0x949C9B,bulb(MOON,.057),MARBLE)
 p.extrude(shape(0,95,-.745),.32,.642,0xBCBDB5,bulb(WHITE,.094),MARBLE)
 p.extrude(shape(0,95,-2.297),.32,7.79,DEEP,bulb(WHITE,.081),GLASS)
 ts=station(84)
 for i,(a,b) in enumerate(zip(ts,ts[1:])):
  A,B=ellipse([a,b],0,-1.576)[:,:2]
  if i%4==0:p.revolve(*A,[(.576,.372),(.791,.354),(7.935,.353)],0xADB4B3,bulb(MOON,.229),METAL,N=12)
  blade(p,A,B,0,.637,7.994,scaled(0x41545C,rng.uniform(.8,1.08)),bulb(rng.choice(PALETTE),rng.uniform(.167,.623)),GLASS)
  side_line(p,A,B,.125,.189,.138,RAIL,4.375,LOW)
  side_line(p,A,B,.127,.249,.064,PALE,7.557,bulb(WHITE,2.143),LED)
  p.pipe((*A,.621),(*A,7.822),.067,SILVER,LOW,METAL,N=5,caps=False)
 for theta in (0,side*1.79):
  t=np.linspace(theta-.337,theta+.337,16)
  a=ellipse(t,5.067,-1.593);b=ellipse(t,5.234,3.811)
  p.loft([a,b,b+[0,0,.384],a+[0,0,.367]],0xACBDC2,bulb(WHITE,.29),METAL,True)
  rail(p,b,.16,.122,0xF2D6B2,bulb(WHITE,1.472),LED)
  for phi in t[::3]:
   pt=ellipse(phi,5.139,2.61)[0]
   p.pipe((*pt[:2],p.surface(*pt[:2])),pt,.148,0xA29D8C,LOW,METAL)
 p.section('内幕墙 · '+str(num)+' 层竖向玻璃与叠阶楼板',GLASS)
 n=94 if south else 88;st=station(n)
 # Lobby first level, regular upper levels, stepped back plant room.
 top_glass=202.865 if south else 203.241
 heights=np.linspace(7.845,top_glass,num)
 for k,(z0,z1) in enumerate(zip(heights,heights[1:])):
  setback=(.782 if k%2 else .813)+max(0.,k+4-num)*1.128
  a=ellipse(st,(z0+z1)/2,-setback)
  b=a.copy();a[:,2]=z0;b[:,2]=z1
  mid=a.copy();mid[:,2]=z0+min(.695,(z1-z0)*.186)
  for j in range(n):
   if j%3==0:
    c=scaled(TINT,rng.uniform(.861,1.227))
    glow=bulb(rng.choice(PALETTE),rng.uniform(.218,.717)) if rng.random()<.284 else bulb(MOON,rng.uniform(.004,.028))
   p.q(mid[j],mid[j+1],b[j+1],b[j],c,glow,MEDIA_GLASS)
  p.loft([a,mid],PANEL,bulb(MOON,.027),MEDIA_TRIM,True)
  lo=ellipse(st,z0,-setback+.254);hi=ellipse(st,z1,-setback+.254)
  rail(p,lo,.592,.136,RAIL,LOW,MEDIA_TRIM)
  q=.5*(a+b);q[:,2]=0;d=q/np.linalg.norm(q,axis=1)[:,None]
  ribbons(p,a+.063*d,b+.063*d,.068,d,RAIL,LOW,MEDIA_TRIM)
  if k>=num-6:
   p.extrude(shape(z0,n,-setback+.489),z0-.158,z0+.077,0xAEC0C1,LOW,MEDIA_TRIM)
  if k%12==11:rail(p,hi-[0,0,.39],.357,.308,0x444F5D,LOW,MEDIA_TRIM)
 z=top_glass
 p.extrude(shape(z,96,-2.926),z-.027,z+.208,0x798287,LOW,METAL)
 p.section('屋面 · 核心筒与冷却设备',METAL)
 p.block(.256,-.132,z+1.375,19.533,9.621,2.746,0xA2A6A0,BLANK,METAL)
 p.block(1.253,1.182,z+3.218,16.914,5.296,1.252,0xC9CBC5,LOW,METAL)
 for v in (-1,1):
  for u in [-7.731,-3.483,.784,5.016]:
   hvac(p,u,7.342*v,z+.208,0,3.675,3.743,2.37,1)
  p.block(11.832,v*4.31,z+1.198,4.578,6.372,2.241,0x949998,LOW,METAL)
  p.block(-13.134,v*3.519,z+.961,4.194,6.592,1.762,0x8F9897,LOW,METAL)
  p.strip([(-12.791,v*3.095,z+1.888),(-12.7,v*4.687,z+2.052),(-7.525,v*4.679,z+2.618)],.66,.38,SILVER,LOW,METAL)
 # Full silver ice-flower screen over the staggered glass. Slightly wider bays on south.
 p.section('金属外网 · 五类分格与横向环梁',MEDIA_RIB)
 count=74 if south else 68
 def ordinary(z):
  angle=.127+.162*(z/198.)**2.08
  return ellipse(station(count,angle),z)
 rows=[]
 for i,z in enumerate(np.linspace(7.692,197.551,54)):
  row=ordinary(z)
  rows.append(row)
  if i:
   frost(p,rows[-2],row,i,.0934,MEDIA_RIB,LOW,FROST)
  if i%2==0 or not i:
   rail(p,row,.121,.154,RAIL,LOW,MEDIA_TRIM)
  if i%9==0 or not i:
   rail(p,row-[0,0,.193],.134,.135,FROST,LOW,MEDIA_TRIM)
 # The lip curves toward the inner edge, where exposed slabs become visible.
 p.section('顶冠 · 内侧弧形开口和切边',MEDIA_RIB)
 angleset=station(count,.299)
 peak=197.611+20.389*np.power(np.maximum(0,np.cos(angleset*.552)),.601)
 peak[0]=peak[-1]=198.648
 for j,f in enumerate(np.linspace(.167,1,6)):
  row=ellipse(angleset,(1.-f)*197.551+f*peak)
  frost(p,rows[-1],row,j+2,.0886,MEDIA_RIB,LOW,FROST)
  rail(p,row,.137,.128,SILVER,bulb(MOON,.267),MEDIA_TRIM)
  # Rear annular screen / maintenance gantry. Mask the sky above the
  # roof without closing the eastern notch or the opening seen from above.
  a,b=rows[-1].copy(),row.copy()
  for edge in (a,b):
   edge[:,:2]-=unit_row(edge)*.554
  if j>=0:p.loft([a,b],0x414A54,bulb(MOON,.082),MEDIA_TRIM,True)
  for i in range(1,len(a)-1,4):
   if j>=1:p.beam(a[i],b[i],.173,.191,SILVER,LOW,MEDIA_TRIM)
  if j in (1,3,5):p.loft([b,row],SILVER,LOW,MEDIA_TRIM,True)
  rows.append(row)
 for curve in [[row[0] for row in rows],[row[-1] for row in rows],rows[-1]]:
  pipepath(p,curve,.231,FROST,bulb(MOON,.527),MEDIA_RIB,N=6)
 for t in [-.573,.573]:
  u=ellipse(t,217.627)[0]
  p.ellipsoid(*u,.224,.226,.229,0xBB3324,(3.391,.024,.014),LED,7,5)
 p.export(model,'交子双塔 · '+name,oid=oid,use='office' if south else 'apartments',span=218,key=K,floors=num,area=round(g.area,2),source='doc',basis='交子公园金融商务区',detailText='园区公布高度 218 米。北塔公寓 58 层，南塔写字楼 48 层。椭圆外皮、朝向园区的开口及冰花网据设计介绍与实景推算。灯光为创作示意。',replaces=[oid])
def make():
 register()
 shapes={r[1]:r[0] for r in stock(K)[0]}
 m=GLB()
 for oid,side in [(SOUTH,-1),(NORTH,1)]:make_tower(m,shapes[oid],side)
 publish(m,'twins')
if __name__=='__main__':make()
