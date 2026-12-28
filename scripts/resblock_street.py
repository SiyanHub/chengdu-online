"""Number 12, round the corner from Shuangcheng 3rd Road.

Fictional, unnamed local shops and playable tea tables. No private tenant
names, access codes, room layouts or residential interiors are modelled.
"""
from resblock_towers import *
STORE_TOP=10.24
LACQUER=0x714532
BAMBOO=0xc49862
JADE=0x39554a
INDIGO=0x294956
SIGN=[('面点',MAROON),('书屋',INDIGO),('花房',JADE),('小吃',RUST),('杂货',BROWN),('盖碗茶',JADE),('茶铺',JADE)]
GATE=(4958.23,-939.11)
def pavement(f,total,depth,off=.073):
 p=f.p
 n=round(total/1.272);m=round(depth/1.158)
 for i in range(n):
  for j in range(m):
   def pt(u,v):
    a=total*((i+u)/n-.5);b=depth*(j+v)/m
    return f.xyz(a,b,f.foot(a,b)+off)
   shade=(0xaba99e if j in (0,m-2)else[0xc7c7b9,0xbabcad,0xbab9ac][(i*j+i*7+j*17)%3])
   p.q(pt(.003,.003),pt(.997,.003),pt(.997,.997),pt(.003,.997),shade,BLANK,STONE)
def furnish(f,u):
 p=f.p;seat=f.foot(u,2.87)+.512;top=f.foot(u,2.195)+.814
 # Both furniture sets leave a clear approach from the street.
 sx,sy=f.xy(u,2.87)
 for j in range(7):
  f.box(u+(j-3)*.063,2.87,seat-.021,.059,.428,.042,
    0xc39255 if j%2 else BAMBOO,WOOD)
 for s in (-1,1):
  f.box(u+s*.177,2.87,seat-.067,.047,.413,.067,LACQUER,WOOD)
  f.box(u,2.87+s*.163,seat-.239,.382,.031,.036,LACQUER,WOOD)
  for t in (-1,1):
   f.box(u+s*.173,2.87+t*.164,seat-.248,.052,.055,.435,0x875234,WOOD)
 # Single stone-and-wood pedestal set back from the footwell.
 wx,wy=f.xy(u,2.119)
 p.revolve(wx,wy,[(top-.77,.251),(top-.686,.287),(top-.647,.184),(top-.607,.091),
      (top-.239,.091),(top-.176,.164),(top-.091,.19)],BROWN,m=METAL,N=16)
 p.revolve(wx,wy,[(top-.105,.365),(top-.071,.432),(top-.041,.432)],LACQUER,m=WOOD,N=24)
 p.revolve(wx,wy,[(top-.046,.442),(top-.009,.442),(top,.428)],BAMBOO,m=WOOD,N=32)
 p.revolve(wx,wy,[(top-.082,.434),(top-.071,.434)],BRASS,m=METAL,N=24,caps=False)
 # The bowl and the tea animation are attached at runtime.
 handle=f.xy(u-.257,2.018)
 p.revolve(*handle,[(top,.047),(top+.037,.079),(top+.095,.072),(top+.126,.045),
    (top+.138,.047),(top+.153,.016),(top+.173,.021)],0x865640,m=CERAMIC,N=14)
 p.pipe(f.xyz(u-.234,2.018,top+.052),f.xyz(u-.131,2.044,top+.122),.025,0x865640,m=CERAMIC,N=8,r2=.014)
 p.line([f.xyz(u-.323-.043*sin(a),2.018,top+.076+.039*cos(a))for a in np.linspace(0,pi,7)],.009,
        0x865640,m=CERAMIC,N=6)
 return [round(float(v),5)for v in (*p.geo(sx,sy),p.elev+seat,*p.geo(*f.xy(u,2.195)),p.elev+top,1)]
def shop(f,label,color,index):
 z=f.foot()+.049
 width=f.w-.131
 f.panel(0,.018,z+2.024,width,4.051,0x252522,WOOD)
 h=2.759
 for j in range(4):
  u=(j-1.5)*width/4
  f.panel(u,.068,z+h/2,width/4-.12,h,0x29434c if j in(0,3)else 0x264047,GLASS,
    bulb(TEA,.173 if j%2 else .214))
  f.post(u-width/8,.188,z+h/2,.105,.138,h,0x644b30,METAL)
  f.strip(u,.192,z+.151,width/4,.171,.247,LACQUER,WOOD)
  if j in(1,2):
   f.panel(u,.099,z+1.392,width/4,.038,0xe0c99a,METAL)
   x=(.148 if j==2 else -.148)
   f.box(x,.261,z+1.351,.042,.046,.977,BRASS,METAL)
   for t in (.918,1.792):f.box(x,.204,z+t,.053,.142,.047,BROWN,METAL)
  else:
   for k in range(4):
    f.post(u+(k-1.5)*width/16,.17,z+h/2,.046,.061,h,0xae8c5e,WOOD)
   for t in (1.94,2.163,2.389):
    f.strip(u,.179,z+t,width/4,.118,.041,0xae8c5e,WOOD)
 for s in (-1.,1.):
  x=width*s*.495
  f.box(x,.161,z+1.833,.221,.437,4.045,BROWN,STONE)
  f.box(x,.165,z+.109,.277,.458,.697,0x413936,STONE)
 f.box(0,.238,z+3.347,width+.034,.436,1.032,color,METAL)
 for h in (2.896,3.814):
  f.strip(0,.472,z+h,width-.054,.134,.041,BRASS,METAL)
 if label:
  f.print(label,0,.489,z+3.371,1.537,.577,HIGHLIGHT,bulb(TEA,1.337),627,.013,'serif')
 for s in (-1,1):
  for k in range(3):
   f.panel(s*(width/2-.284-k*.133),.471,z+3.365,.047,.404-.098*k,BRASS,METAL)
 # Tea canopy reaches the small tables, other canopies shelter the doors.
 d=3.337 if label in ('盖碗茶','茶铺')else 1.189
 for j in range(12):
  u=(j-5.5)*width/12
  c=color if j%3 else 0xe2c097
  f.p.q(f.xyz(u-width/24,.26,z+2.842),f.xyz(u+width/24,.26,z+2.842),
        f.xyz(u+width/24,d,z+2.641),f.xyz(u-width/24,d,z+2.641),c,BLANK,WEAVE)
  f.panel(u,d,z+2.576,width/12,.144,c,WEAVE)
 f.box(0,d-.092,z+2.542,width,.073,.074,BROWN,METAL)
 f.box(0,d-.096,z+2.49,width-.14,.049,.037,HIGHLIGHT,LED,bulb(TEA,.701))
 for sign in (-1.,1.):
  x=sign*(width*.5-.171)
  f.p.beam(f.xyz(x,.13,z+2.337),f.xyz(x,d-.066,z+2.534),.046,.064,BROWN,m=METAL)
 f.p.luminaire(*f.xy(0,d-.084),z+2.483,4.5,.352,0)
 if label in ('茶铺','盖碗茶'):
  # A fascia above the awning remains legible from the footpath.
  f.box(0,d-.139,z+2.941,2.138,.22,.522,JADE,METAL)
  f.box(0,d-.127,z+3.22,2.222,.271,.057,BRASS,METAL)
  f.print(label,0,d-.011,z+2.933,1.326,.326,HIGHLIGHT,bulb(TEA,1.053),690,0,'serif')
  for u in (-1.72,1.72):
   f.box(u,2.251,z+2.573,.134,.123,.067,HIGHLIGHT,LED,bulb(TEA,1.32))
   f.p.luminaire(*f.xy(u,2.257),z+2.427,3.543,.76,0)
  for sign in (-1.,1.):
   u=sign*(width*.5-.39)
   for j in range(4):f.box(u,.18,z+.33+j*.396,.613,.254,.055,LACQUER,WOOD)
   for j in range(3):
    for k in range(3):
     x=u+(k-1)*.172
     y=z+.383+j*.396
     f.p.revolve(*f.xy(x,.254),[(y,.053),(y+.148,.071),(y+.211,.056)],(JADE,FIRED,BAMBOO)[k],m=CERAMIC,N=8)
     f.p.revolve(*f.xy(x,.254),[(y+.211,.067),(y+.236,.068)],BRASS,m=METAL,N=8)
def spine(p):
 p.extrude(p.domain,-.611,8.908,0x8e5b4e,m=BRICK)
 terrace(p,p.domain,8.919,0xb7b5ac)
 ring=p.domain.difference(p.domain.buffer(-.27,join_style='mitre'))
 p.extrude(ring,8.922,STORE_TOP,0x916f5a,m=STONE)
 chairs=[]
 for i,(a,b)in enumerate(outlines(p.domain)):
  f=Face(p,a,b)
  n=7 if i%2 else 3
  p.section('两层店面与上沿')
  for j in range(n):
   dx=f.w/n
   mid=(j+.5-n/2)*dx
   if i==3:
    label,color=SIGN[j]
    shop(f.span(mid,dx),label,color,j)
   elif i==0:
    shop(f.span(mid,dx),['早点','面馆','小食'][j],(JADE,BROWN,MAROON)[j],j)
   else:
    f.panel(mid,.072,2.013,dx-.42,3.258,0x304654,GLASS,bulb(WARM,.126))
    f.post(mid-dx/2,.311,2.177,.376,.374,4.723,TAN,STONE)
   for t in range(3):
    u=mid+(t-1)*dx*.244
    film(f,u,.104,6.419,dx*.229,2.895,GLAZE,18,bulb(TEA,.097 if t else .174))
    f.post(u-dx*.126,.245,6.384,.096,.239,2.979,BROWN,METAL)
   f.post(mid-dx*.447,.397,6.597,.312,.428,4.29,PALE,STONE)
   f.strip(mid,.339,4.984,dx*.786,.387,.167,TAN,STONE)
   f.strip(mid,.381,7.94,dx*.791,.399,.194,TAN,STONE)
  for h in (4.378,8.678,10.066):
   f.band(h,.547,.342,PALE,.581,STONE)
   f.band(h-.216,.424,.095,BROWN,.491,METAL)
   f.panel(0,.593,h-.153,f.w-.028,.052,HIGHLIGHT,LED,bulb(NIGHT,.531))
  if i==3:
   p.section('街角茶铺 · 可坐茶席')
   pavement(f,f.w,7.115)
   for u in (11.638,15.417):chairs.append(furnish(f,u))
  elif i==0:pavement(f,f.w,6.16)
 angle=Face(p,*list(outlines(p.domain))[3]).angle
 for k in range(3):
  f=Face.axis(p,0,0,15.,angle)
  vents(p,*f.xy(11*(k-1),1.316),8.955,5.703,2.581,.902,angle)
 return chairs
def archway(p):
 # South-facing corner. The original road and trees remain where they were.
 f=Face.axis(p,*p.local(*GATE),12.18,math.radians(-10.27))
 z=f.foot()
 p.section('街角门廊 · 游戏入口')
 pavement(f.span(0,13.1,-4.3),13.1,13.465)
 for side in (-1.,1.):
  x=side*4.727
  f.box(x,0,z+1.977,1.817,2.041,4.861,0x93644b,MARBLE)
  f.box(x,0,z+.112,2.14,2.284,.791,BROWN,STONE)
  f.box(x,.821,z+2.743,1.631,.71,4.382,BROWN,STONE)
  for k in range(8):f.strip(x,1.189,z+.675+k*.496,1.601,.046,.041,0x584132,STONE)
  for u in (-.418,.418):
   f.box(x+u,1.233,z+2.041,.169,.167,2.463,BRASS,METAL)
   f.box(x+u,1.333,z+2.041,.101,.043,2.134,HIGHLIGHT,LED,bulb(WARM,1.64))
  for d in (1.583,-1.558):
   f.box(x,d,z+2.068,.387,.426,4.599,0x453c36,METAL)
  for k in range(3):
   f.box(x,0,z+4.28+k*.227,2.391-.266*k,2.412-.226*k,.273,TAN,STONE)
 f.box(0,0,z+4.407,12.413,4.371,.541,BROWN,METAL)
 f.box(0,0,z+4.666,12.617,4.621,.126,TAN,STONE)
 for k in range(24):
  f.box((k-11.5)*.469,0,z+4.124,.219,4.254,.195,0x936342,WOOD)
  if k%3==1:f.box((k-11.5)*.469,.889,z+4.014,.097,1.676,.037,HIGHLIGHT,LED,bulb(WARM,.96))
 f.box(0,1.862,z+4.252,7.91,.788,1.078,0x513930,STONE)
 f.print('华润二十四城',0,2.283,z+4.389,4.054,.514,HIGHLIGHT,bulb(TEA,1.213),673,.018,'serif')
 f.print('CRC TWENTY-FOUR CITY',0,2.294,z+3.959,3.01,.141,BRASS,bulb(WARM,.888),584,0,'sans',.013)
 for side in (-1.,1.):p.luminaire(*f.xy(side*2.441,.581),z+3.976,6.541,.499,0)
def retail(doc,landscape=None):
 p=Residence(12)
 tea=spine(p)
 archway(p)
 if landscape:landscape(p)
 p.register(doc,STORE_TOP,teaSeats=tea,commercialInterpretation=True)
