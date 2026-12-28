"""Courtyard residential elevations. One tile-preserving mesh per building."""
from resblock_base import *
# Frontages looking towards the three common gardens. The two entrances,
# window schedules and roof machinery are artistic allowances.
FRONTS={1:[2,6],2:[3,7],3:[3,7],4:[1],5:[1],6:[3],7:[10],8:[10],9:[2],10:[0],11:[10]}
GLASS_SET=(0x394f59,0x48626a,0x547280,0x3e5961,0x485e65,0x3f525d,0x51666b)
WALL_SET=(FIRED,MAROON,RUST,0x965b4b,0xa0614d)
BRICK=21
def film(f,u,v,z,w,h,color,m=18,lit=BLANK):
 # Separate opening coordinates for the existing domestic material shader.
 if min(w,h)<.004:return
 p=f.p
 if not hasattr(p,'panels'):p.panels=[]
 p.panels.append((len(p.v),0.,1.))
 f.panel(u,v,z,w,h,color,m,lit)
def clerestory(f,u,w,lo,rng,close):
 if w<.5:return
 z=lo+1.841
 film(f,u,.052,z,min(w*.65,1.362),1.322,GLASS_SET[0],17,bulb(WHITE,.025 if rng.random()<.22 else .006))
 if close:f.strip(u,.21,z-.712,min(w*.8,1.585),.224,.096,TAN,STONE)
def bay(f,u,w,z,rng,close,broad):
 tint=rng.choice(GLASS_SET);intensity=rng.uniform(.103,.377)if rng.random()>.676 else rng.uniform(.001,.021)
 light=bulb(rng.choice([NIGHT,WARM,WARM,WHITE,ICE]),intensity)
 ww=w*(.861 if broad else .695)
 h=2.264 if broad else 1.932
 lo=z+(.373 if broad else .662)
 mid=lo+h*.5
 if broad:
  # Three-sided bay with exposed returns; enough depth to read from below.
  f.post(u,.453,mid,ww+.129,.468,h+.181,0x736554,METAL)
  film(f,u,.473,mid,ww,h,tint,19,light)
  f.strip(u,.581,lo-.092,ww+.248,.599,.177,PALE,STONE)
  if close:
   f.strip(u,.536,lo+h+.048,ww+.248,.546,.108,TAN,STONE)
   for sign in (-1.,1.):
    f.post(u+sign*(ww*.5+.043),.533,mid,.087,.103,h+.157,HIGHLIGHT,STONE)
 else:
  if close:
   f.post(u,.245,mid,ww+.203,.258,h+.218,BROWN,METAL)
   f.strip(u,.338,lo-.127,ww+.358,.344,.105,PALE,STONE)
   f.strip(u,.293,lo+h+.088,ww+.288,.297,.132,TAN,STONE)
  else:
   f.panel(u,.049,mid,ww+.121,h+.146,0x6c4e43,METAL)
   f.panel(u,.15,lo-.071,ww+.245,.104,TAN,STONE)
  film(f,u,.274 if close else .097,mid,ww,h,tint,18 if ww>1.3 else 17,light)
def balcony(f,u,w,z,rng,close):
 span=w-.203
 tint=rng.choice(GLASS_SET);warm=rng.choice([TEA,WARM,WHITE])
 film(f,u,.079,z+1.478,span,2.543,tint,19,bulb(warm,rng.uniform(.13,.254)if rng.random()>.67 else .014))
 f.strip(u,1.017,z+.003,w-.043,1.041,.223,PALE,STONE)
 film(f,u,.927,z+.628,span,1.057,0x403b35,20)
 f.panel(u,.955,z+1.169,span,.076,IRON,METAL)
 if close:
  for side in (-1.,1.):
   f.panel(u+side*(span/2-.051),.965,z+.649,.077,1.125,BLACK,METAL)
   f.p.q(f.xyz(u+side*span*.5,.124,z+.15),f.xyz(u+side*span*.5,.945,z+.15),
         f.xyz(u+side*span*.5,.945,z+.794),f.xyz(u+side*span*.5,.124,z+.794),TAN,BLANK,STONE)
  f.strip(u,.955,z+1.166,span,.081,.086,IRON,METAL)
  f.panel(u,.959,z+.227,span,.125,BROWN,METAL)
def acunit(f,u,z,rng):
 if rng.random()<.26:return
 f.post(u,.317,z+.776,.847,.338,.604,0xb5b5a6,METAL)
 film(f,u,.332,z+.776,.841,.599,0xc1c4b3,16)
 f.strip(u,.419,z+.443,.991,.461,.089,TAN,STONE)
def elevation(f,idx):
 p=f.p;rng=p.rng
 floor=LOBBY;h=DECK-LOBBY
 vertical=p.no in (4,5,6,9,10)
 end=vertical and f.w<27 or not vertical and abs(f.si)>.8
 primary=f.w>30 or not end and f.w>=13
 if f.w<4.2:
  f.panel(0,.022,(DECK+floor)/2,f.w,h,RUST,BRICK)
  return
 # Narrow solid end bays use recessed service slots and occasional fan trays.
 if end:
  w=min(3.598,f.w*.532)
  u=0 if f.w<8 else (-1 if idx%2 else 1)*.14*f.w
  f.panel(u,.023,(DECK+floor)/2,w,h,0x775245,BRICK)
  if f.w>=8:
   # Heavy end-wall reveals, paired mouldings and stepped tonal relief.
   for s in (-1,1):
    x=s*(f.w*.5-.729)
    f.post(x,.223,(DECK+floor)/2,.731,.24,h,TAN,STONE)
    f.post(x+s*.386,.288,(DECK+floor)/2,.292,.302,h,PALE,STONE)
    f.panel(x,.241,DECK-9.968,.119,19.213,0xb99563,LED,bulb(WARM,.456))
   for low in (LOBBY+8.97,DECK-14.88,DECK-3.733):
    f.band(low,.268,.252,TAN,.281,STONE)
    f.band(low+.146,.323,.095,PALE,.34,STONE)

  for sign in (-1.,1.):
   f.post(u+sign*w*.528,.243,(DECK+floor)/2,.199,.276,h,PALE,STONE)
  for j in range(ROWS):
   z=floor+j*STOREY
   clerestory(f,u-.38,w*.673,z,rng,j<5)
   if w>2.9 and (j<10 or j%4==1):acunit(f,u+.91,z+.76,rng)
  if f.w>8:
   x=-.237*f.w if u>0 else .237*f.w
   f.panel(x,.026,DECK-12.721,2.04,3.941,0x704d3c,BRICK)
   f.print(str(p.no),x,.064,DECK-12.709,1.615,2.212,PALE,BLANK,693,0,'sans')
  return
 n=max(1,round((f.w-.614)/(3.626 if primary else 3.831)))
 step=(f.w-.679)/n;side=rng.randint(0,1)
 # Art Deco vertical piers. The cold joints break near the roof.
 for col in range(n):
  u=(col+.5-n/2)*step
  if primary:
   stack='deck'if col%6==(1+side) and f.w>11. else 'bay'if col%4==(2+side)%4 else 'room'
  else:stack='room'
  bg=PALE if stack=='bay' else rng.choice(WALL_SET) if stack=='room' else SHALE
  if f.w<12:bg=PALE
  f.panel(u,.018,(floor+DECK)*.5,step,h,bg,BRICK if bg!=PALE else STONE)
  if stack=='deck':
   for s in (-1,1):f.post(u+s*(step/2-.042),1.083,(floor+DECK)/2,.175,1.12,h,TAN,STONE)
  if col%4==0 and col>0 and f.w>12.:
   x=u-step/2
   f.post(x,.421,(floor+DECK)/2,.251,.432,h,PALE,STONE)
   f.panel(x,.433,(floor+DECK)/2,.066,h,BRASS,METAL)
  for j in range(ROWS):
   z=floor+j*STOREY
   close=(j<3)
   if stack=='deck':
    balcony(f,u,step,z,rng,close)
   else:
    bay(f,u,step,z,rng,close,stack=='bay')
    if stack=='room'and step>3.366 and col%5==2 and j%3!=1:acunit(f,u+step*.177,z-.336,rng)
  if stack=='room' and col%3==2 and step>3.12:
   x=u+step*.458
   f.panel(x,.074,(floor+DECK)*.5,.061,h,0x69584b,METAL)
  if stack=='deck':
   f.strip(u,1.117,DECK-.196,step+.071,1.125,.244,HIGHLIGHT,STONE)
 # Soldier courses at base, upper levels, and corners. Broad horizontal bands
 # recur only at changes of finish. The sill remains below all glass.
 for sign in (-1.,1.):
  u=sign*(f.w*.5-.213)
  f.post(u,.306,(floor+DECK)/2,.459,.322,h,PALE,STONE)
  f.panel(u,.32,DECK-5.119,.116,9.525,BRASS,METAL)
 for j in (0,3,26,30):
  z=floor+j*STOREY
  f.band(z+.019,.379,.265,TAN,.385,STONE)
  f.band(z+.107,.454,.086,HIGHLIGHT,.468,STONE)
 for s in (-1,1):
  x=s*(f.w/2-.463)
  f.panel(x,.482,DECK-5.616,.087,10.339,PALE,LED,bulb(NIGHT,.612))
def finish(f):
 f.band(LOBBY-.252,.513,.591,TAN,.539,STONE)
 f.band(LOBBY-.057,.754,.214,PALE,.77,STONE)
 f.band(LOBBY-.511,.706,.115,BROWN,.727,STONE)
 f.panel(0,.742,LOBBY-.547,f.w,.056,HIGHLIGHT,LED,bulb(WARM,.574))
 f.band(DECK-.163,.636,.374,HIGHLIGHT,.662,STONE)
 f.band(DECK+.132,.711,.186,TAN,.728,STONE)
 f.panel(0,.742,DECK+.063,f.w,.074,HIGHLIGHT,LED,bulb(NIGHT,.81))
 f.band(DECK+.939,.369,.161,HIGHLIGHT,.387,STONE)
 if f.w<10:return
 n=max(1,round(f.w/6.42))
 for j in range(n):
  u=(j+.5-n*.5)*f.w/n
  f.post(u,.117,DECK+.618,.403,.17,.803,TAN,STONE)
def porch(f,unit):
 # Tuck closed lobbies into the open pilotis. No private space inside.
 p=f.p;z=f.foot(0,-.25)+.104
 f.box(0,-.873,z+2.183,6.601,1.974,4.569,0x756350,STONE)
 f.box(0,-.251,z+2.12,5.743,.94,4.533,BROWN,STONE)
 for sign in (-1.,1.):
  u=2.766*sign
  f.box(u,.125,z+2.178,.807,.981,4.609,TAN,STONE)
  for k in range(7):f.strip(u,.631,z+.387+k*.577,.811,.073,.026,0x9b8768,STONE)
  f.box(u,.657,z+1.654,.296,.151,.846,BRASS,METAL)
  f.box(u,.737,z+1.654,.182,.049,.675,HIGHLIGHT,LED,bulb(WARM,1.27))
  f.box(u,.272,z+.169,1.004,.991,.389,BROWN,STONE)
  f.box(u,.149,z+3.963,.971,1.215,.213,PALE,STONE)
  f.panel(sign*1.691,.289,z+1.494,1.012,2.983,GLAZE,GLASS,bulb(TEA,.141))
  f.panel(sign*.579,.293,z+1.493,1.128,2.981,0x274451,GLASS,bulb(WARM,.178))
  for t in ((0.,1.143,2.249)if sign>0 else(1.143,2.249)):f.post(sign*t,.371,z+1.506,.077,.108,3.053,BRASS,METAL)
  f.box(sign*.133,.434,z+1.5,.042,.058,1.372,BRASS,METAL)
  for h in (.848,2.171):f.box(sign*.133,.371,z+h,.051,.123,.058,BROWN,METAL)
 f.strip(0,.479,z+.072,4.637,.279,.151,BROWN,METAL)
 f.strip(0,.532,z+3.374,4.719,.328,.732,0x392f2a,METAL)
 f.print(str(p.no)+'栋 · '+str(unit)+'单元',0,.554,z+3.367,2.28,.329,0xf8e2b7,bulb(TEA,.926),632,0,'sans')
 cap=min(4.159,z+3.901)
 f.box(0,1.701,cap,7.305,3.756,.294,BROWN,METAL)
 f.box(0,1.701,cap+.126,7.481,3.881,.095,BRASS,METAL)
 f.box(0,3.57,cap-.117,7.247,.101,.055,HIGHLIGHT,LED,bulb(WARM,.848))
 for k in range(9):
  u=(k-4)*.776
  f.box(u,1.976,cap-.162,.757,2.971,.049,TAN,WOOD)
  if k%2:
   f.box(u,2.773,cap-.192,.149,.15,.024,HIGHLIGHT,LED,bulb(WARM,1.34))
 p.luminaire(*f.xy(0,1.964),cap-.212,6.16,.577,0)
 f.box(0,.498,z-.44,6.593,1.319,.88,0xbab09d,STONE)
 f.box(0,1.24,z-.334,6.843,.458,.444,0xa49c89,STONE)
 # Two short rails clear of the closed double doors.
 for s in (-1.,1.):
  for d in (1.618,2.802):f.box(s*2.93,d,f.foot(s*2.93,d)+.489,.062,.067,.925,BROWN,METAL)
  f.box(s*2.93,2.21,z+.843,.076,1.328,.074,BRASS,METAL)
def pilotis(p,front):
 g=p.domain
 # Recessed, closed cores; the covered colonnade can be seen through from
 # either side of the garden. Retain the measured footprint at the wall line.
 body=g.buffer(-2.162,join_style='mitre')
 p.extrude(body,-1.567,LOBBY-.151,0x706150,m=STONE)
 for a,b in outlines(body):
  f=Face(p,a,b)
  n=max(1,round(f.w/2.31))
  if f.w<1.6:continue
  for i in range(n):
   u=(i+.5-n*.5)*f.w/n
   f.panel(u,.031,2.472,f.w/n-.22,3.579,0x2e444c,GLASS,bulb(TEA,.044))
   f.panel(u,.042,3.571,f.w/n-.18,.084,TAN,METAL)
  f.band(.478,.096,.282,BROWN,.099,STONE)
 for i,(a,b) in enumerate(outlines(g)):
  f=Face(p,a,b)
  divisions=max(1,round(f.w/5.5))
  gates=[]
  if i in front:
   gates=[0]if len(front)>1 else [-f.w*.24,f.w*.24]
  for j in range(divisions+1):
   u=(j/divisions-.5)*(f.w-.845)
   if f.w<4 or any(abs(u-k)<3.403 for k in gates):continue
   f.box(u,-.451,2.031,.706,.783,5.876,0xab977c,STONE)
   f.box(u,-.423,.103,.846,.921,1.247,0x6f5b48,STONE)
   f.box(u,-.376,4.266,.831,.927,.477,PALE,STONE)
   f.panel(u,-.042,2.271,.213,2.962,BRASS,METAL)
   if j%2==1:f.panel(u,-.031,2.267,.076,2.71,PALE,LED,bulb(NIGHT,.446))
  for n,u in enumerate(gates):porch(f.span(u,7.37),front.index(i)+n+1)
def crown(p):
 g=p.domain
 p.extrude(g,DECK,DECK+.035,0xb6b5aa,m=STONE)
 edge=g.difference(g.buffer(-.276,join_style='mitre'))
 p.extrude(edge,DECK+.011,DECK+.951,PALE,m=STONE)
 # One short stair overrunning the roof in each half, aligned to the major
 # edge. Preserve the notched residential plate, including its small ends.
 a,b=max(outlines(g.minimum_rotated_rectangle),key=lambda q:length(*q))
 ang=Face(p,a,b).angle
 q=rotate(g,-ang,origin=(0,0),use_radians=True)
 for sign in (-1,1):
  y1,y2=q.bounds[1],q.bounds[3]
  half=q.intersection(box(0 if sign>0 else -66,y1,66 if sign>0 else 0,y2))
  cx,cy=half.centroid.coords[0]
  rect=box(cx-5.352,cy-2.631,cx+5.352,cy+2.631)
  assert q.buffer(-.23).covers(rect)
  X=cx*cos(ang)-cy*sin(ang);Y=cx*sin(ang)+cy*cos(ang)
  f=Face.axis(p,X,Y,10.6,ang)
  f.box(0,0,DECK+1.818,10.312,4.971,3.609,TAN,STONE)
  f.box(0,0,HIGH-.127,10.707,5.261,.254,PALE,STONE)
  for s in (-1.,1.):
   face=f if s>0 else Face(p,f.b,f.a)
   face.panel(0,2.511,DECK+2.146,8.853,1.572,BROWN,METAL)
   for j in range(8):face.strip(0,2.64,DECK+1.517+j*.175,8.752,.142,.061,0x92856d,METAL)
   face.panel(0,2.65,HIGH-.185,10.657,.066,HIGHLIGHT,LED,bulb(WARM,.575))
   for i in (-1,1):face.post(i*4.58,2.611,DECK+1.76,.374,.166,3.493,MAROON,BRICK)
  vents(p,*f.xy(-sign*8.,0.),DECK+.044,3.81,2.224,1.206,ang)
  ventilator=box(cx-sign*8.2-1.7,cy-1.1,cx-sign*8.2+1.7,cy+1.1)
  assert q.covers(ventilator)
def residential(doc,j,landscape=None):
 p=Residence(j)
 p.section('底层架空廊 · 双单元门厅推算')
 pilotis(p,FRONTS[j])
 p.section('原有轮廓 · 红褐砖与浅色线脚')
 p.extrude(p.domain,LOBBY-.414,DECK-.006,MAROON,m=BRICK)
 p.section('住宅窗格与阳台 · 外部示意')
 for idx,(a,b)in enumerate(outlines(p.domain)):
  f=Face(p,a,b)
  elevation(f,idx)
  finish(f)
 p.section('上人屋面与机房示意')
 crown(p)
 if landscape:landscape(p)
 p.register(doc,HIGH,deck_m=DECK,entrance_m=LOBBY,nominalLevelPitch_m=STOREY,
           comparisonLevelCount=33,modelWindowBands=ROWS,estimatedUnits=2)
