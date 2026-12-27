"""Interpretive craft displays and house fittings, separate from footprint and height logic."""
from town_skin import *
RICE=0xbb8e52
SANDAL='https://sc.cnr.cn/sc/2014jiaodiantu/20160827/t20160827_523090827.shtml'
GOOSE='https://www.newslqy.com/news/292067'
def wicker(p,x,y,z,r=.248,h=.242,c=0xc69a62):
 p.revolve(x,y,[(z,r*.681),(z+h*.16,r*.736),(z+h*.9,r),(z+h,r*.993),(z+h*.998,r*.916),(z+h*.177,r*.662)],c,BLANK,WEAVE,N=11,caps=False)
 for pos,rad in ((.226,.772),(.566,.896),(.901,1.023)):
  p.pipe((x,y,z+h*pos),(x,y,z+h*pos+.018),r*rad,0x9d713b,N=11,m=WEAVE,caps=False)
def produce(p,x,y,z,c):
 for j in range(7):
  t=j*pi/3
  u,v=(0,0)if j==6 else(.136*cos(t),.136*sin(t))
  low=z+(.027 if j==6 else 0)
  p.revolve(x+u,y+v,[(low,.059),(low+.061,.075),(low+.103,.039)],scaled(c,1-.15*(j%2)),BLANK,WEAVE,N=6)
def awning(f,height,c):
 # Individually scalloped ends below a pitched cloth shade.
 w=f.w
 n=round(w/.453)
 deep=1.927
 z=height-.612
 for k in range(n):
  l=w*(k/n-.5);r=w*((k+1)/n-.5);m=av(l,r)
  shade=c if k%3!=1 else scaled(c,1.082)
  f.p.q(f.xyz(l,0,height),f.xyz(r,0,height),f.xyz(r,deep,z),f.xyz(l,deep,z),shade,BLANK,WEAVE)
  f.p.q(f.xyz(l,deep,z),f.xyz(r,deep,z),f.xyz(r,deep,z-.17),f.xyz(l,deep,z-.17),shade,BLANK,WEAVE)
  f.p.q(f.xyz(l,deep,z-.17),f.xyz(r,deep,z-.17),f.xyz(m+.05,deep,z-.243),f.xyz(m-.05,deep,z-.243),shade,BLANK,WEAVE)
  f.panel(m,deep+.004,z-.121,r-l,.019,0xd1b07c,WEAVE)
 for sign in (-1,1):
  x=sign*w*.469
  f.p.beam(f.xyz(x,0,height-.056),f.xyz(x,deep,z-.037),.051,.047,0x775032,m=WOOD)
 f.box(0,deep-.061,z-.113,w,.058,.057,0x493426)
def banner(q,word,height,color,offset=.947):
 v=offset+.522
 q.box(0,.794,height, .106,1.977,.111,0x694021)
 q.p.beam(q.xyz(0,.052,height+.317),q.xyz(0,.887,height),.078,.071,0x693422,m=WOOD)
 h=.856
 for direction in (-1,1):
  f=Face.axis(q.p,*q.xy(0,v),.641,q.angle+direction*pi*.5)
  f.panel(0,.026,height-.521,.627,h,color,WEAVE)
  f.panel(0,.033,height-.881,.641,.08,0xe5b36e,WEAVE)
  f.panel(0,.034,height-.197,.568,.034,0xd9b474,WEAVE)
  f.print(word,0,.044,height-.545,.475,.476,0xf4d9a2,bulb(TEA,.332),720,0,'serif',.013)
  for j in range(5):f.panel((j-2)*.121,.023,height-.981,.098,.121,color,WEAVE)
  for sign in (-1,1):f.box(.25*sign,0,height-.071,.038,.043,.152,0x915130)
def winejar(q,u,z,c):
 x,y=q.xy(u,.011)
 q.p.revolve(x,y,[(z,.152),(z+.167,.263),(z+.439,.282),(z+.513,.242),(z+.62,.121),(z+.67,.123)],c,BLANK,CERAMIC,N=10)
 q.p.revolve(x,y,[(z+.553,.249),(z+.617,.185),(z+.669,.154)],0x9f2e1f,BLANK,WEAVE,N=10)
 q.p.pipe((x,y,z+.621),(x,y,z+.658),.192,0xbd7c33,N=9,m=WEAVE)
 q.p.q(q.xyz(u,.29,z+.491),q.xyz(u+.167,.29,z+.333),q.xyz(u,.29,z+.173),q.xyz(u-.167,.29,z+.333),0xad3321,BLANK,WEAVE)
 q.print('酒',u,.293,z+.334,.181,.187,0xf0c571,BLANK,600,0,'serif',.021)
def shoerack(q,z):
 for s in (-1,1):
  q.box(s*q.w*.47,0,z+.848,.089,.094,1.702,0x8a552a)
  q.box(s*q.w*.47,0,z+.017,.112,.739,.097,0x724629)
 for j in range(3):
  y=z+.511+j*.541
  q.box(0,0,y,q.w,.098,.071,0x86532f)
  for k in range(5):
   u=q.w*.17*(k-2)
   for s in (-1,1):
    x=u+.063*s
    q.box(x,.067,y-.158,.084,.051,.241,0xc29c59,WEAVE)
    q.panel(x,.103,y-.063,.108,.106,0xd7b470,WEAVE)
    for i in range(3):q.panel(x,.117,y-.073-i*.066,.097,.016,0x806533,WEAVE)
    q.blade(x-.046,y-.137,x,y-.057,.014,.123,0x744927)
    q.blade(x+.046,y-.137,x,y-.057,.014,.123,0x80512f)
def display_goods(f,seed,opening):
 # Typical market goods. No mapping between stalls and identifiable traders.
 flags={344:'茶',366:'布',374:'米',377:'编',382:'饼',402:'饭',403:'酱',404:'粉',407:'木',412:'糖',421:'茶',428:'豆',432:'酒',436:'面',438:'茶'}
 colors=(0x245f59,0x863221,0xa4462a,0x31516a,0x8d6036)
 pos=(opening*.5+1.623)*(1 if seed%2 else -1)
 c=colors[seed%5]
 if f.w>7.981:
  q=f.span(pos,1.)
  banner(q,flags[seed],q.foot()+3.393,c,.949)
 if seed in (344,366,377,382,403,404,407,421,432,436):
  q=f.span(-pos,3.074)
  awning(q,q.foot()+3.334,c)
  if seed in (344,366,404,407):return
 else:q=f.span(-pos,2.317)
 if seed in (428,412)or Point(q.xy(0,1.167)).distance(ROADS)<1.367:return
 if Point(q.xy(0,.971)).distance(ALL)<.512:return
 z=q.foot(0,.91)+.218
 q=q.span(0,2.387,.969)
 if seed==377:shoerack(q,z)
 elif seed in (403,432):
  for j in range(3):winejar(q,.665*(j-1),z,(0x563726,0x6f3e22,0x653723)[j])
 elif seed in (382,374,436):
  q.box(0,0,z+.653,q.w,.672,.083,0x895733)
  q.box(0,0,z+.467,q.w-.105,.519,.271,0x6c4325)
  for a in (-1,1):
   for b in (-1,1):q.box(a*1.094,b*.25,z+.292,.086,.093,.644,0x704621)
  for j in range(3):
   x,y=q.xy((j-1)*.709,0)
   wicker(q.p,x,y,z+.692,.291,.152)
   produce(q.p,x,y,z+.816,[0xdb872c,0xe5c184,0x8c9341][j])
 elif seed==402:
  # Menu board oriented toward the lower street.
  q.box(0,0,z+.813,.798,.118,1.295,0x745132)
  q.panel(0,.083,z+.813,.712,1.133,0x273834)
  for side in (-1,1):
   q.box(side*.266,0,z+.117,.081,.081,.333,0x654225)
   q.box(side*.266,0,z+.033,.106,.601,.069,0x593621)
  for i,t in enumerate(('油烫鹅','凉粉','面片汤')):q.print(t,0,.097,z+1.157-i*.332,.218*len(t),.202,0xf2e2bd,bulb(TEA,.131),550,0,'serif',.015)
 else:
  for j in (-1,0,1):
   h=.369+.089*(j+1)
   x,y=q.xy(j*.759,0)
   wicker(q.p,x,y,z,.332,h)
   produce(q.p,x,y,z+h-.012,[0xdb892d,0xcf6735,0xb8a354][j])
def fitting(f,z,opening):
 # Original paired verses. No address or name is attached to the inferred doorway.
 a=opening*.5+.17
 for j,words in ((1,'老街石板迎春至'),(-1,'小院茶香待客来')):
  f.box(j*a,.194,z+1.388,.231,.176,2.489,0x843021)
  f.panel(j*a,.297,z+1.412,.197,2.293,0xaf3323,WEAVE)
  for i,c in enumerate(words):f.print(c,j*a,.307,z+2.304-i*.291,.181,.202,0xefca7f,bulb(TEA,.141),697,0,'serif',.005)
  f.box(j*(a+.514),.546,z+2.861,.083,1.081,.071,TIMBER[1])
  lantern(f.p,*f.xy(j*(a+.514),.931),z+2.212,.222,1.,0,.343,f.angle)
  f.box(j*(a+.781),.367,z+.087,.763,.592,.192,0x8c897d,STONE)
  f.box(j*(a+.781),.367,z+.307,.591,.488,.292,0xa79b84,STONE)
  f.box(j*(a+.781),.367,z+.522,.702,.578,.151,0x898478,STONE)
  for k in (1,2):
   x=(a+.939+.477*k)*j
   f.box(x,.913,z+2.841,.088,1.873,.092,TIMBER[3])
   f.box(x,.167,z+2.683,.163,.264,.497,TIMBER[0])
   f.p.beam(f.xyz(x,.167,z+2.531),f.xyz(x,.784,z+2.852),.074,.083,TIMBER[3],m=WOOD)
 f.box(0,1.774,z+2.981,7.964,.177,.206,TIMBER[1])
 f.box(0,1.782,z+3.076,7.997,.186,.036,0x997750)
 f.box(0,.281,z+2.833,1.355,.066,.368,0xa93723)
 f.print('福滿人家',0,.326,z+2.843,1.223,.278,0xf4d497,bulb(TEA,.147),720,0,'serif',.009)
def breezeway(p,A,front,opening,z,cap):
 # Thick lintel and recesses on the inside of the entry bay.
 f=A.face(p,0,0,opening)
 for j in (-1,1):
  q=A.face(p,j*(opening*.5-.027),front*.5,front-.642,-j*pi*.5)
  q.band(z+.278,.181,.987,0x848078,.129,STONE)
  q.band(z+.792,.226,.129,0x685939,.188)
  for i in (-1,1):
   v=q.span(i*.773,1.161)
   fret(v,z+1.089,1.138,0x65402d,.117,True)
   v.box(0,.123,z+1.034,1.316,.192,.086,CHESTNUT)
 for i in range(4):
  f.box(0,-front*(i+.277)/4,z+2.642,f.w+.147,.151,.166,0x7e4a2a)
 # The upstairs canopy extends to the timber posts on the rear gallery.
 q=A.face(p,0,14.141,12.917)
 alley_canopy(q,cap+.44,2.465,.492,True)
 q.box(0,1.751,cap-.188,q.w,.271,.257,0x68412b)
 for u in (-6.243,-4.211,0,4.127,6.23):
  q.box(u,1.123,cap-.312,.152,2.144,.156,0x865233)
  q.box(u,.295,cap-.438,.642,.716,.124,0x683c21)
 # Gallery as seen from the stair landing.
 frontwall=A.face(p,0,front,12.89,pi)
 frontwall.band(z+3.29,.269,.197,0x693d29,.211)
 frontwall.band(z+6.493,.352,.293,0x69452b,.342)
 for u in (-5.949,-3.216,-1.718,1.718,3.216,5.949):
  frontwall.post(u,.296,z+3.237,.149,.178,6.489,0x68422d)
 lattice(frontwall.span(0,2.644,.106),z+3.594,0x794228,False,1,True)
 for sign in (-1,1):
  u=3.777*sign
  frontwall.box(u,.621,z+3.531,.082,1.466,.099,0x664126)
  lantern(p,*frontwall.xy(u,1.078),z+2.997,.182,.911,0,.29)
 # Woven drying trays hang on the western wall of the courtyard.
 q=A.face(p,6.442,9.487,6.142,-pi*.5)
 q.box(0,.04,z+1.693,5.668,.183,.167,0x774829)
 for j in range(4):
  x=q.w*((j+.5)/4-.5);z0=z+1.529+.174*(j%2)
  r=.467 if j%2 else .542
  p.pipe(q.xyz(x,.115,z0),q.xyz(x,.213,z0),r,0xb08649,m=WEAVE,N=18,r2=r*1.089)
  ring(q,x,.238,z0,r*1.077,.026,0x875622,WEAVE,n=18)
  ring(q,x,.237,z0,r*.719,.014,0x976832,WEAVE,n=15)
  for k in range(-3,4):
   s=k*r*.244;d=(r*r-s*s)**.5
   q.blade(x+s,z0-d,x+s,z0+d,.012,.243,0x926736,WEAVE)
   q.blade(x-d,z0+s,x+d,z0+s,.012,.242,0x926736,WEAVE)
