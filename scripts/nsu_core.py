"""Primary quadrangle at Chengdu Neusoft University. See research/neusoft.md.
The clock face and its fixed hands are decorative, not a clock service.
"""
from scholar import *
CX,CY=-14.11,106.77
def tower(m):
 x,y=CX,CY
 p=College('clock')
 base=sh.box(x-4.153,y-4.153,x+4.153,y+4.153)
 p.stamp(base)
 z=p.base(base.bounds,.193)
 p.section('01  石砌基座',BRICKGREY)
 p.block(x,y,z+3.151,8.342,8.342,10.057,0xBFBFB2,CLEAR,BRICKGREY)
 p.block(x,y,z+8.21,8.572,8.572,.294,REDWOOD,CLEAR,METAL)
 p.block(x,y,z+8.385,8.39,8.39,.088,SNOW,CLEAR,METAL)
 p.section('02  砖塔身与竖向采光窗',YELLOWBRICK)
 # Seven levels of shaft openings (two in the plinth and five in brick).
 p.block(x,y,z+18.207,7.43,7.43,19.662,0xB39C73,CLEAR,YELLOWBRICK)
 for i in (-1,1):
  for j in (-1,1):
   p.block(x+i*3.334,y+j*3.334,z+19.609,.988,.988,22.474,0x9B8769,CLEAR,YELLOWBRICK)
 p.section('03  钟室、挑檐与深色四坡顶',22)
 p.block(x,y,z+29.282,7.123,7.123,3.681,PLASTER,CLEAR,22)
 p.block(x,y,z+31.162,7.815,7.815,.32,REDWOOD,bulb(WHITE,.091),METAL)
 p.block(x,y,z+31.367,7.79,7.79,.136,0xE7E6DF,bulb(WHITE,.226),LED)
 p.block(x,y,z+33.411,6.97,6.97,4.132,PLASTER,bulb(WHITE,.174),22)
 p.hipped((x-3.467,y-3.467,x+3.467,y+3.467),z+35.47,4.169,.956,0x262D38,REDWOOD,shrink=.999)
 p.pipe((x,y,z+38.73),(x,y,z+43.925),.096,0x323437,BLANK,METAL,N=8,r2=.045)
 p.ellipsoid(x,y,z+39.41,.211,.211,.247,BRASS,CLEAR,COPPER,N=10,K=5)
 for ang in angles(4):
  u,v=cos(ang),sin(ang)
  s=Side(p,(x-5*u,y-5*v),(x+5*u,y+5*v),p.rng)
  for j in range(2):
   a=z+1.983+j*4.148
   p.window(s,5,a,1.235,1.45 if not j else 2.517,4.171,red=SLAB,style=DOUBLE)
   s.slab(5,4.44,a-(.819 if not j else 1.352),1.827,.345,.124,RED,CLEAR,METAL)
  for j in range(5):
   a=z+10.456+3.748*j
   s.slab(5,3.781,a,1.741,.071,3.643,PLASTER,CLEAR,22)
   p.window(s,5,a,1.001,2.154,3.805,red=0xB0B4AC,style=DOUBLE)
   for sign in (-1,1):
    s.slab(5,4.039,a+sign*1.317,2.014,.325,.171,REDWOOD,bulb(WHITE,.104),METAL)
  s.slab(5,3.826,z+27.595,5.96,.326,.188,REDWOOD,CLEAR,METAL)
  for k in range(4):
   s.slab(5+1.739*(k-1.5),3.812,z+29.268,.282,.376,3.612,REDWOOD,bulb(AMBER,.103),METAL)
  for k in (-1,0,1):
   p.window(s,5+k*1.739,z+28.819,1.14,1.415,3.571,red=RED,style=DOUBLE)
  for k in (-1,1):
   s.slab(5+3.03*k,3.897,z+33.54,.811,.737,4.229,SNOW,bulb(WHITE,.178),22)
   s.slab(5+k*2.893,3.982,z+31.999,1.17,.866,.214,REDWOOD,CLEAR,METAL)
  # Gable ring and centered clock inset.
  at=lambda a,t,h:s.pt(5+a,t+.636,z+h)
  s.slab(5,4.681,z+33.39,2.404,1.37,4.286,PLASTER,bulb(WHITE,.18),22)
  s.front(5,4.698,z+33.614,1.171,1.47,0x526068,bulb(WHITE,.324),DOUBLE,True)
  s.box(5,4.743,z+32.773,1.277,.228,.132,SLAB)
  def profile(r,t):
   return [at(r*cos(q),t,35.415+r*sin(q))for q in np.linspace(0,pi,29)]
  rim=profile(1.174,4.04)
  for a,b in zip(rim,rim[1:]):p.tri(at(0,4.04,35.415),a,b,PLASTER,bulb(WHITE,.21),22)
  for edge in (-1,1):s.slab(5+edge*1.269,5.051,z+35.229,.232,1.692,.441,REDWOOD,CLEAR,METAL)
  p.loft([profile(1.177,4.038),profile(1.181,2.913)],PLASTER,BLANK,METAL,True)
  p.loft([profile(1.162,4.39),profile(1.432,4.39)],REDWOOD,bulb(AMBER,.122),METAL,True)
  p.loft([profile(1.433,4.39),profile(1.433,2.542)],0x3D3B3B,BLANK,SLATE,True)
  p.line(profile(1.297,4.418),.046,0xd09669,bulb(AMBER,1.174),LED,N=5)
  for r,t,c,lt in ((.824,4.102,0xa47c40,CLEAR),(.737,4.135,0x283538,bulb(WHITE,.146))):
   p.pipe(at(0,4.045,35.413),at(0,t,35.413),r,c,lt,METAL,N=32)
  for a in angles(12):
   p.beam(at(.54*cos(a),4.156,35.411+.54*sin(a)),at(.67*cos(a),4.156,35.411+.67*sin(a)),.034,.031,SNOW,bulb(WHITE,1.07),LED)
  for length,a in ((.37,2.598),(.516,.524)):
   p.beam(at(0,4.174,35.41),at(length*cos(a),4.181,35.41+length*sin(a)),.055,.051,SNOW,bulb(WHITE,1.666),LED)
  for sign in (-1,1):
   s.slab(5+3.716*sign,3.844,z+18.793,.059,.084,20.512,0xD29867,bulb(AMBER,.392),LED)
   p.luminaire(*s.pt(5+3.71*sign,4.68,z+.741),4.844,.324)
 p.output(m,'成都东软学院 · 钟楼',[6777,6746],anchor=(x,y),kind='tower',
  remark='按校园图、两翼教学楼和校方钟楼近照拟合。基座、砖砌塔身、环窗、拱饰和锥顶分段建模。高度含尖杆，刻度与指针为示意，并非实时报时。')
def gallery(p,a,b,w=3.37,rise=4.16,h0=None):
 x,y=a;xx,yy=b;L=hypot(xx-x,yy-y)
 s=Side(p,a,b,p.rng)
 h=max(p.surface(x,y),p.surface(xx,yy))+.328 if h0 is None else h0
 p.gdn.clear((x+xx)/2,(y+yy)/2,L,w,s.angle)
 p.section('架空连廊与石柱',BRICKGREY)
 s.box(L/2,0,h-.454,L,w,.973,0xB0B2AB,CLEAR,STONE)
 s.box(L/2,0,h+.056,L+.062,w+.096,.111,PLINTH,CLEAR,MARBLE)
 s.box(L/2,0,h+rise,L,w+.89,.244,PLASTER,CLEAR,METAL)
 s.box(L/2,0,h+rise+.211,L,w+.93,.196,REDWOOD,CLEAR,METAL)
 s.box(L/2,0,h+rise+.362,L,w+.719,.142,BLACKTILE,BLANK,SLATE)
 lanes=max(1,round(L/4.239))
 for i in range(lanes+1):
  u=L*i/lanes
  if xx*x<0 and -3.58<s.pt(u,0)[0]<2.80:
   s.box(u,0,h+rise-.42,(L/lanes)*1.99,w,.394,REDWOOD,CLEAR,METAL)
   continue
  for sign in (-1,1):
   off=sign*(w/2-.296)
   s.box(u,off,h+rise/2,.447,.447,rise,0xBFC1AF,CLEAR,BRICKGREY)
   s.box(u,off,h+rise-.497,.564,.597,.829,REDWOOD,CLEAR,METAL)
   s.box(u,off,h+rise-.473,.513,.626,.408,SNOW,bulb(WHITE,.26),METAL)
   s.box(u,off,h+.313,.637,.591,.56,PLINTH,BLANK,STONE)
   if i<lanes:
    s.box(u+.5*L/lanes,off,h+rise-.318,L/lanes,.27,.182,RED,CLEAR,METAL)
  if i<lanes:
   s.box(u+.5*L/lanes,0,h+rise-.18,.353,.53,.114,SNOW,bulb(WHITE,1.41),LED)
   if not i%2:p.luminaire(*s.pt(u+.5*L/lanes,0,h+rise-.302),6.027,.42)
def administrative(m):
 p=College('a3')
 p.section('A3 · 北翼',22)
 h=p.base((-56,73,-12,144),.47)
 p.wing((-55.81,116.72,-22.13,140.14),2,4.043,h,3,True,stoneEnds=False,glassTop=0,roof=3.27,shrink=.414)
 p.stonewall((-21.65,114.47,-21.65,143.73),h-1.82,h+12.09,1.114)
 p.section('A3 · 南翼',22)
 p.wing((-55.94,75.355,-22.43,98.07),2,4.043,h,3,True,stoneEnds=False,glassTop=0,roof=3.01,shrink=.416,boards=(1,))
 p.stonewall((-22.12,72.412,-22.12,100.851),h-1.826,h+12.09,1.114)
 p.stonewall((-55.942,101.339,-22.15,101.339),h-1.33,h+11.596,1.074)
 p.stonewall((-55.942,113.756,-21.71,113.756),h-1.33,h+11.596,1.074)
 for a,b in [(98.29,101.175),(113.852,116.18)]:p.stonewall((-56.961,a,-56.961,b),h-1.23,h+11.677,1.186)
 gallery(p,(-14.84,78.22),(-14.84,103.02),3.715,4.372,h)
 gallery(p,(-14.84,110.671),(-14.84,136.69),3.715,4.372,h)
 gallery(p,(-22.5,135.77),(-14.784,135.77),3.591,4.346,h)
 gallery(p,(-22.54,79.56),(-14.79,79.56),3.567,4.37,h)
 # Shallow entry stairs and stone landing on the campus-pond side.
 drape(p,sh.box(-58.46,73.69,-9.13,142.932),.156,0xB3B1A0,CLEAR,MARBLE)
 p.output(m,'成都东软学院 A3',[6782,6757,6759],2,anchor=(-39.28,109.11))
 p=College('a1')
 p.section('A1 · 三面庭院',22)
 h=p.base((26,123,102,175),.469)
 p.wing((27.69,129.16,52.352,166.202),3,3.98,h,3,True,stoneEnds=False,glassTop=4,roof=3.861,boards=(3,))
 p.wing((53.83,158.86,92.52,172.922),3,3.98,h,stoneEnds=False,roof=2.96)
 p.wing((52.92,124.06,94.595,138.23),3,3.98,h,stoneEnds=False,roof=3.01)
 p.wing((92.79,124.27,101.362,172.799),3,3.98,h,stoneEnds=False,roof=2.315)
 for X in (53.085,92.857):p.stonewall((X,121.73,X,174.45),h-2.18,h+16.281,1.286)
 gallery(p,(28.,133.12),(-14.78,133.12),4.1,4.376,h)
 p.output(m,'成都东软学院 A1',[6797,6784],3)
 p=College('a2')
 p.section('A2 · 红窗与斜屋面',22)
 h=p.base((8.014,44,84.86,96),.414)
 p.wing((9.27,54.45,30.21,88.235),3,4.046,h,3,True,stoneEnds=False,glassTop=6,roof=3.6,shrink=.429,boards=(3,))
 p.wing((31.312,44.78,74.9,59.676),3,4.046,h,0,True,stoneEnds=False,roof=3.13)
 p.wing((31.312,80.52,74.9,95.285),3,4.046,h,stoneEnds=False,roof=3.13)
 p.wing((74.912,55.41,85.069,85.318),3,4.046,h,stoneEnds=False,roof=2.753)
 for X in (30.961,74.53):p.stonewall((X,41.984,X,97.485),h-1.93,h+16.12,1.216)
 gallery(p,(14.86,88.11),(14.86,121.54),3.936,4.17,h)
 gallery(p,(14.86,121.52),(28.794,121.52),3.96,4.17,h)
 gallery(p,(28.794,121.52),(28.794,130.212),3.95,4.17,h)
 p.output(m,'成都东软学院 A2',[6738,6717,6723,6756],3)
 p=College('a4')
 p.section('A4 · 信息中心',22)
 h=p.base((-189,76,-138,143),.362)
 p.wing((-187.54,79.57,-172.64,132.97),3,3.995,h,1,True,stoneEnds=False,roof=3.08)
 for side,y in enumerate([76.43,116.68]):
  p.wing((-171.87,y,-140.434,y+23.65),2,4.057,h,1 if side else -1,True,stoneEnds=False,roof=3.16,shrink=.481)
  p.stonewall((-172.324,y-1.49,-172.324,y+25.4),h-2.36,h+11.991,1.194)
 for T in (75.384,101.518,115.683,142.027):p.stonewall((-188.51,T,-140.314,T),h-2.16,h+11.68,1.126)
 p.output(m,'成都东软学院 A4',[6793,6769,6773,6805,6809],3)
 p=College('a5');p.section('A5 教学楼',22)
 h=p.base((-247,126,-214,166),.223)
 p.wing((-244.682,127.08,-215.754,155.043),2,3.989,h,0,True,glassTop=3,roof=3.51,shrink=.368)
 gallery(p,(-215.49,131.371),(-188.047,131.371),3.373,4.064,h)
 p.output(m,'成都东软学院 A5',[6830,6827,6839],2)
def run():
 m=GLB()
 tower(m);administrative(m)
 publish(m,'nsucore')
if __name__=='__main__':run()