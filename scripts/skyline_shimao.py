"""Mengzhuiwan Shimao tower and adjoining west shopping gallery."""
from skyline_base import *
TOWER='w695763872';WEST='w695763873';SITE='w727119938'
REF=['https://www.shimaogroup.com/html/yewu/sy/20180911/277.html',
 'https://www.shimaoco.com/mobile/business.aspx?id=449&type=12',
 'https://cj.sina.com.cn/article/detail/1834507152/378332',
 way(SITE)]
WREF=['https://www.shimaogroup.com/smlist/wap_view.php?aid=278',REF[0],REF[2]]
Z=188.;CORNICE=186.5;MALL=23.
SIGN=0xf5d394
HOTEL=0x776142
TEAL=0x29424c
# The hotel starts on the 32nd floor. Relative heights and mullion spacing
# are an interpretation of the owner's photographs, not a floor schedule.
BANDS=[*np.linspace(9.3,128.47,30),*np.linspace(137.5,181.88,13)]
def core(f,side):
 w=f.w
 f.panel(0,0,Z*.5,w,Z,0x24323d,METAL,bulb(ICE,.014))
 for i in range(1,10):
  f.panel((i/10-.5)*w,.022,Z/2,.047,Z,0x17232f,METAL)
 for z in np.linspace(8.,185.,40):f.panel(0,.012,z,w,.041,0x182636,METAL)
 # The return wall carries a vertical hotel identification on each side
 # in the model. The reverse facade is inferred where photographs end.
 for k,c in enumerate('茂御酒店'):
  f.print(c,0,.162,176.41-4.616*k,3.63,3.66,SIGN,bulb(TEA,1.82),668,.024,'sans',.033)
 for j in range(30):
  t=j*pi/15;s=t+pi/15
  f.blade(2.11*cos(t),181.414+2.11*sin(t),2.11*cos(s),181.414+2.11*sin(s),.147,.193,SIGN,LED,bulb(TEA,1.47))
 f.print('M',0,.169,181.4,2.635,2.34,SIGN,bulb(TEA,1.47),582,.062,'serif',.019)
 u=side*(w/2-.51)
 f.box(u,.238,97.,.747,.573,181.487,HOTEL,COPPER)
 for i in (-1,1):f.panel(u+.235*i,.531,97.,.152,181.487,0xffc67a,LED,bulb(HONEY,1.881))
 for k in range(36):
  f.panel(u,.531,8.+k*4.98,.255,3.91,0xb79b71,METAL,bulb(HONEY,.339))
def lobby(f,base,hotel=False):
 h=9.3-base
 n=max(1,round(f.w/1.75))
 for i in range(n):
  u=(i+.5-n/2)*f.w/n
  f.panel(u,0,base+h/2,f.w/n,h,0x374e57,GLASS,bulb(TEA,.061 if i%5 else .125))
  f.post(u-f.w/(2*n),.16,base+h/2,.109,.175,h,0x48545c,METAL)
  if not i%4:f.post(u-f.w/(2*n),.38,base+h/2,.361,.413,h,0x81898c,METAL)
 for z in (4.135,6.78,8.985):
  f.band(z,.26,.128,MID,.215,METAL)
  if z>6:f.panel(0,.247,z-.144,f.w,.055,CHAMPAGNE,LED,bulb(TEA,.547))
 if f.w>20. and f.w<45:
  z=max(-.632,f.foot()+.08)
  entrance(f,12.178,z,3.751,'茂御酒店'if hotel else'世茂大厦',1)
  canopy(f,6.868,f.w*.77,5.065,1)
  flagstones(f,f.w*.737,7.47)
def glazing(f,seed,num,base=-1.4,title=False):
 if f.w<.061:return
 rng=random.Random(seed+812);channel=f.w/num
 if base<9.:lobby(f,base,seed==7)
 # Five grouped glazed frames on the broad sides. Bronze separators
 # straddle pairs of hotel windows and groups of three office windows.
 f.panel(0,0,(188.+max(base,9.3))/2,f.w,188.-max(base,9.3),0x243c4c,GLASS,bulb(ICE,.015))
 ph=max(base,9.3)
 for i in range(num):
  u=(i+.5-num*.5)*channel;w=channel-.28
  count=max(1,round(w/1.42))
  f.post(u-channel*.5,.531,(188+ph)/2,.656,.55,188-ph,0x22323e,METAL,bulb(ICE,.022))
  f.panel(u-channel*.5,.545,(188+ph)/2,.087,188.-ph,MID,METAL)
  for k in range(1,count):
   x=u+(k/count-.5)*w
   f.panel(x,.192,(CORNICE+ph)/2,.114 if not k%2 else .061,CORNICE-ph,0x314652,METAL)
  for j,(a,b)in enumerate(zip(BANDS,BANDS[1:])):
   if b<=ph:continue
   start=max(a,ph)
   if b-start<.22:continue
   light=rng.random()<.27
   split=j in (29,30)
   tone=0x427589 if split else 0x405f70 if j>30 else 0x324d5d
   if split:
    f.panel(u,.041,(b+start)*.5,w,b-start,tone,GLASS,bulb(ICE,.062))
   else:
    for k in range(count):
     xx=u+(k+.5-count/2)*w/count
     gl=light and rng.random()<.847
     c=scaled(tone,rng.uniform(.86,1.2)if k%3==0 else rng.uniform(.947,1.096))
     f.panel(xx,.043,(b+start)/2,w/count,b-start,c,GLASS,bulb(TEA,rng.uniform(.052,.175))if gl else bulb(ICE,.018))
     if gl:
      f.panel(xx,.066,b-.726,w/count-.186,.204,0x97a09b,GLASS,bulb(TEA,rng.uniform(.435,1.115)))
      if k%2:f.panel(xx,.058,b-1.717,w/count-.135,.553,0x596469,GLASS,bulb(TEA,.093))
   f.panel(u,.128,b-.241,w,.476,0x2b3943,METAL)
   if j%3==1 or j in (28,30,41):
    f.strip(u,.291,b-.352,w,.204,.399,TEAL,METAL)
    f.panel(u,.311,b-.242,w-.21,.146,0xb79064,LED,bulb(HONEY,.887))
  f.panel(u,.079,184.19,w,4.59,0x506574,GLASS,bulb(ICE,.073))
  f.strip(u,.423,186.743,channel,.421,1.465,0x26343c,METAL)
  f.panel(u,.457,186.288,w,.101,0xacb6b7,METAL,bulb(TEA,.525))
 if title:
  f.print('SHIMAO 世茂',0,.985,185.752,min(36.,f.w*.89),3.38,0xe9dec4,bulb(TEA,2.22),722,.062,'sans',.031)
def tower(doc):
 p=Tower(SHIMAO,[TOWER])
 assert shape(SHIMAO,SITE,True).contains(shape(SHIMAO,TOWER))
 p.section('塔楼 · 按猛追湾地块轮廓对位')
 p.extrude(p.domain,-2.28,-.747,0x7a7f7e,m=MARBLE)
 sides=[Face(p,a,b)for a,b in outlines(p.domain)]
 assert 61<sides[0].w<62 and 62<sides[6].w<64
 for j,f in enumerate(sides):
  if j in (0,6):
   p.section('西侧五联幕墙与酒店竖标' if j==0 else '东侧五联幕墙与转角')
   sign=1 if j==0 else -1
   w=f.w*.166
   g=f.span(sign*(w-f.w)*.5,w)
   core(g,sign)
   glazing(f.span(sign*w*.5,f.w-w),j,5,MALL-.63 if j==0 else -1.38,True)
  elif f.w<7:
   p.section('内折竖缝 · 深色金属回边')
   f.panel(0,0,(Z-2.)/2,f.w,Z+2.,0x263a46,METAL)
   for i in range(6):f.post((i-2.5)*f.w/6,.113,Z*.5,.084,.124,Z,0x405460,METAL)
  elif j==7:
   p.section('北端酒店入口和石材端墙')
   lobby(f,-1.5,True)
   w=f.w*.29
   for i in (-1,1):
    g=f.span(i*(f.w-w)*.5,w)
    g.panel(0,0,98.61,w,178.78,0x263540,METAL,bulb(ICE,.013))
    for z in np.linspace(10.,187.,68):g.panel(0,.025,z,w,.047,0x182631,METAL)
   glazing(f.span(0,f.w-2*w),j,2,9.3)
  else:
   p.section('猛追湾横街办公门厅与玻璃雨篷')
   glazing(f,j,3 if f.w>16 else 1)
 p.section('平屋顶 · 设备带与屋面压边')
 terrace(p,p.domain,185.035,0xb2b3ac)
 for i in range(-3,4):
  for side in (-1,1):vents(p,-.281*i*6+side*7.15,i*6.+side*1.841,185.045,5.2,3.6,1.21,.246)
 p.block(0,1.,186.081,7.744,19.07,2.07,0x73868b,m=METAL,a=.246)
 p.block(0,1.,187.177,8.141,19.561,.141,0xbbc2c3,m=METAL,a=.246)
 p.add(doc,'成都世茂大厦 · 茂御酒店',Z,'世茂股份项目资料 · 建筑高度 188 米',
  '猛追湾横街 99 号，办公与酒店共用一栋塔楼。原图 60 层按楼层模型估为 225 米，现采用项目资料中的总高。立面、金色线脚、酒店楼层带和入口为照片推定，实际总层数待核。',REF,
  use='commercial',hotelBand=[32,43])
def gallery(doc):
 p=Tower(SHIMAO,[WEST],datum(SHIMAO,*center(shape(SHIMAO,TOWER))))
 assert shape(SHIMAO,SITE,True).contains(shape(SHIMAO,WEST))
 p.section('西翼商业裙楼 · 楔形尽端与天然石材')
 p.extrude(p.domain,-1.76,-.302,0x8e908d,m=MARBLE)
 for j,(a,b)in enumerate(outlines(p.domain)):
  f=Face(p,a,b)
  if j==4:continue # common wall against the tower
  f.panel(0,0,MALL*.5-.561,f.w,MALL+1.122,0xafa99b,MARBLE,bulb(TEA,.046))
  for h in np.arange(1.3,MALL,.925):f.panel(0,.012,h,f.w,.026,0x898579,MARBLE)
  if f.w<20:
   if j==0:
    f.print('52+',0,.186,17.852,4.91,2.113,0xead6ac,bulb(TEA,1.43),688,.09,'sans')
    f.print('世茂',0,.183,14.311,3.473,1.216,FROST,bulb(WHITE,.914),688,.043,'sans')
   continue
  p.section('跃层橱窗 · 连排玻璃、挑檐及夜灯')
  n=round((f.w-5.38)/4.106);w=(f.w-5.38)/n
  for i in range(n):
   u=(i+.5-n/2)*w
   z=f.foot(u,.1)
   # Each shopfront is seated on the terrain, not a shared floating floor.
   for k in range(3):
    x=u+w*(k-1)/3
    f.panel(x,.041,(z+5.648)*.5,w/3,5.867-z,0x364d55,GLASS,bulb(TEA,.114 if (i+k)%3 else .268))
    f.post(x-w/6,.139,(z+5.664)*.5,.072,.123,5.885-z,0x656967,METAL)
    if k==1:
     f.box(x,.091,z+1.956,w/3-.097,.092,3.46,0x46606a,GLASS,bulb(TEA,.093))
     for s in (-1,1):f.box(x+s*.174,.224,z+1.367,.047,.11,.972,FROST,METAL)
   f.strip(u,.457,5.67,w,.489,.715,0x565854,METAL)
   f.panel(u,.492,5.39,w-.174,.095,SIGN,LED,bulb(TEA,.836))
   if i%3==1:f.post(u-w/2,.615,3.223,.673,.661,7.781,0x989891,MARBLE)
   for k in range(2):
    x=u+w*(k*.5-.25)
    f.box(x,.652,12.841,w/2,1.321,8.785,0x374d59,GLASS,bulb(ICE,.056 if i%4 else .147))
    f.post(x-w/4,1.536,12.944,.195,.37,8.836,MID,METAL)
    f.panel(x,1.397,12.193,w*.5,.545,0x293d47,METAL)
    f.panel(x,1.547,16.893,w*.5-.238,.091,0xd6cfd9,LED,bulb((.597,.493,1.),.632))
  for h in (8.421,17.177):
   f.box(0,.829,h,f.w-4.817,1.726,.312,0x6c797f,METAL)
   f.panel(0,1.709,h-.02,f.w-4.938,.098,0xebdbb6,LED,bulb(TEA,.634))
  f.print('世茂 52+',0,.22,20.215,10.181,1.442,FROST,bulb(TEA,1.225),629,.071,'sans')
  f.box(0,.857,6.291,f.w-5.923,1.776,.351,0x575e61,METAL)
  flagstones(f,f.w*.872,5.711)
  for x in np.linspace(-f.w*.38,f.w*.38,5):p.luminaire(*f.xy(x,1.61),6.24,8.15,.42,0)
 p.section('屋面 · 内收百叶和设备')
 terrace(p,p.domain,MALL-1.817)
 for i in range(-2,3):
  for j in (-1,1):
   x=i*6.;y=j*4.46
   if p.domain.contains(Point(x,y).buffer(4)):vents(p,x,y,MALL-1.816,5.461,3.473,1.034)
 p.add(doc,'成都世茂 52+ · 商业裙楼',MALL,'按业主照片估形 · 推定约 23 米',
  '西侧楔形裙房原始高度是遥感混合估值。依据开发商实景可见的立面层带、相邻主楼和商业体量推定，未获竣工标高或完整楼层表。',WREF,use='retail',src='photo')
def build(doc):
 tower(doc)
 gallery(doc)
if __name__=='__main__':model(SHIMAO,build)
