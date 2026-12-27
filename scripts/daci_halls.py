"""Main axis of Daci Temple, secondary courts, colonnades and outdoor altars."""
from daci_gate import *

# Heights refer to highest roof ornament. The main hall is constrained by
# a published approximate 20 m. Other heights are shape estimates.
MAIN={stem(92):('藥師殿',11.48,False),stem(91):('觀音殿',14.24,True),
 'w1252255141':('大雄寶殿',20.,True),'w1252255145':('藏經樓',18.87,True)}
AUX=(stem(90),stem(93),stem(94),stem(95),temple(397),temple(398),
     temple(401),temple(402),temple(403),temple(404),temple(405))
TEA_CUT=box(36.223,28.811,39.471,40.073)

def main_tablet(f,z,name):
 main=name=='大雄寶殿'
 if main:
  # Width and height of the tablet from the 2004 restoration account.
  f.box(0,.147,z,4.6,.311,1.5,0xe0ceb1,WOOD)
  f.box(0,.315,z+.086,4.367,.067,1.129,0x793423,WOOD)
  for t in (-1,1):
   f.panel(0,.354,z+.086+t*.504,4.247,.029,0xe9c17e,COPPER)
   f.panel(2.11*t,.355,z+.086,.041,1.018,0xe9c17e,COPPER)
  f.print(name,0,.374,z+.082,3.734,.807,0xefd7a6,bulb(TEA,.597),761,.026,tol=.006)
  for i in range(15):
   x=(i-7)*.28
   light=0xc79749 if i%2 else 0xb48745
   f.blade(x-.167,z-.686,x,z-.516+.019*sin(i),.041,.323,light,COPPER)
   f.blade(x+.167,z-.686,x,z-.516+.019*sin(i),.041,.326,light,COPPER)
 elif name=='藏經樓':
  # The two-character book-shaped plaque reported on the library.
  for j,t in enumerate('藏經'):
   sign=j*2-1
   f.box(sign*.876,.123,z,1.736,.313,1.427,0x5e3228)
   f.box(sign*.876,.277,z,1.566,.117,1.245,0xbd9b58)
   f.print(t,sign*.876,.349,z,.909,.911,0x402718,BLANK,755,.033)
  f.box(0,.17,z, .097,.473,1.477,0x885a39)
  for i in range(9):
   x=(i-4)*.344
   f.blade(x-.062,z-.928,x+.038*i-.159,z-.716,.125,.247,0xb48849,COPPER)
 else:
  plate(f,name,z,3.447,1.267,.231,0x452a21,0xe3bc72,.711)
  for i in (-1,1):f.box(i*1.79,.156,z,.135,.297,1.258,0x9c7551,METAL)

def tall_panels(f,h,doors=False,seed=0):
 w=f.w
 if w<1.62:return
 n=max(1,round(w/2.812))
 for j in range(n):
  q=f.span(w*((j+.5)/n-.5),w/n-.226)
  low=q.foot()+.243
  window_h=min(3.31,h-low-.41)
  if window_h<1.421:continue
  if doors and abs(j-(n-1)/2)<1.23:
   wicket(q,low,window_h,min(2.217,q.w-.18),True)
  else:
   timber_window(q,low+.939,window_h-.873,3+seed,WALNUT,False,.159)
   q.panel(0,.068,low+.527,q.w,.633,0x773626)
   q.panel(0,.079,low+.527,q.w-.177,.474,0x914634)
   q.panel(0,.092,low+.527,q.w-.294,.36,0x82422a)
 f.band(h,.234,.297,0x703827,.137)

def main_hall(doc,oid):
 g=B[oid];row=STOCK[oid];name,top,hip=MAIN[oid]
 p=Site()
 x,y,w,d,a=profile(g)
 z=grade(x,y)+.207
 large=w>34
 entrance=Face.axis(p,x,y,w,a)
 outer=entrance.span(0,w-.161,d*.5-.397)
 rear=Face(p,entrance.xy(w*.5-.261,-d*.5+.391),entrance.xy(-w*.5+.261,-d*.5+.391))
 core=g.buffer(-2.611 if w>23 else -1.972,join_style='mitre')
 eave=z+(6.225 if large else 5.713 if hip else 5.223)
 p.section('石台基、殿墙与回廊')
 p.extrude(core,min(elevations(g))-.291,eave+.639,0xae5728,m=BRICK)
 for edge in frames(p,core,1.2):
  if edge.w<2.783:continue
  edge.band(edge.foot()+.529,.187,.584,0x8b8a7d,.123,STONE)
  tall_panels(edge,eave-1.019,edge.co>.784,1 if hip else 0)
 # Keep the surrounding stone galleries on the public ground, including
 # the open passage under the eaves. The surrounding slab follows the DEM.
 paving(p,g-core,.244,0x99998f,WALK)
 for side,f in enumerate((outer,rear)):
  divisions=9 if large else 7 if hip else 5
  for k in range(divisions+1):
   u=(k/divisions-.5)*(f.w-.862)
   ax,ay=f.xy(u,0)
   ground=grade(ax,ay)+.21
   r=.286 if large else .245
   pillar(p,ax,ay,ground,eave-ground-.416,r,0x9e3020,n=10)
   corbel(f,u,eave-.654,1.193 if large else .964,side==0)
   if side==0 and k in (1,divisions-1,divisions//2,divisions//2+1):
    v=eave-1.57
    if k in (1,divisions-1):
     f.box(u,.442,v-1.048,.352,.128,3.33,0x40231c)
     for s in (-1,1):f.panel(u+s*.146,.513,v-1.048,.021,3.247,0x9d7347,COPPER)
     for j in range(6):
      t=v+.234-j*.517
      f.blade(u-.078,t,u+.081,t-.097,.017,.517,0xdcac58,COPPER)
      f.blade(u+.037,t+.084,u-.042,t-.174,.019,.519,0xeec786,COPPER)
    else:
     f.box(u,.349,v-.537,.142,.272,2.821,0x70543d)
   if side==0 and k< divisions and k!=divisions//2:
    uu=u+.5*(f.w-.862)/divisions
    f.box(uu,.339,eave-.612,.112,.862,.111,0x46372a)
    lamp=0 if (k+divisions)%3 else 2
    lantern(p,*f.xy(uu,.631),eave-1.512,.32 if large else .257,1.09,lamp,.597)
    ax,ay=f.xy(uu,.887)
    if k%2==0:p.luminaire(ax,ay,grade(ax,ay)+.232,3.374,.298,0)
  spanning(f,eave-1.073,side==0)
  f.box(0,.197,eave-.414,f.w+.491,.941,.341,0x8d3d27)
 for j in (-1,1):
  a1=entrance.xy(j*(w*.5-.452),-d*.5+.333);a2=entrance.xy(j*(w*.5-.452),d*.5-.388)
  f=Face(p,a1,a2)if j<0 else Face(p,a2,a1)
  for k in range(1,5):
   u=(k/5.-.5)*f.w
   h=f.foot(u)+.247
   pillar(p,*f.xy(u),h,eave-h-.413,.237)
   corbel(f,u,eave-.579,.83,False)
  spanning(f,eave-.94)
 p.section('檐下殿额与檐廊灯')
 main_tablet(outer.span(0,4.7,.741),eave-1.414,name)
 for q in (-1,1):outer.box(q*1.043,.351,eave-1.159,.126,.847,.216,0x70412d)
 if large:
  p.section('重檐、斗拱与上层外廊')
  # Lower tiled hip skirt and a second upper clerestory.
  hall_roof(p,x,y,w+2.391,d+2.486,a,eave,z+8.895,4.714,False,False)
  upper=g.buffer(-1.462,join_style='mitre')
  cap=z+11.095
  p.extrude(upper,eave+.518,cap+.071,0x904b27,m=BRICK)
  for f in frames(p,upper):
   f.band(cap-2.846,.274,.233,0x664128,.237,WOOD)
   f.band(cap-2.697,.286,.063,0xb98646,.25,COPPER)
   count=max(1,int(f.w/3.88))
   for i in range(count):
    s=f.w*((i+.5)/count-.5)
    q=f.span(s,f.w/count-.277)
    timber_window(q,cap-2.611,1.724,1,0x603629,True,.147)
    f.post(s+.5*f.w/count,.214,cap-1.982,.243,.217,3.891,0x963328)
    if f.co>.6:corbel(f,s,cap-.568,.84,False)
   spanning(f,cap-.571)
  hall_roof(p,x,y,w+1.1,d+1.437,a,cap,z+top-1.471,5.178,True,True)
 else:
  p.section('歇山顶、吻兽与青灰筒瓦'if hip else '两坡瓦顶、山花与屋脊')
  hall_roof(p,x,y,w+2.066,d+2.113,a,eave,z+top-1.486,4.071 if hip else 0.,True,True)
 text='保留地图屋顶型式和占地。柱间、彩绘、檐饰、回廊尺度及门窗为推演，殿内未开放。'
 if oid=='w1252255141':text+='按公开报道估计高约二十米，殿额面板拟用修缮报道中的长四点六米、高一点五米。字体与山水线饰重绘。'
 if oid=='w1252255145':text+='藏经楼书形匾额参考修缮报道。'
 return finish(p,doc,oid,'大慈寺 · '+row['name'],2 if oid=='w1252255145'else 1,text,[BUDDHIST,TEMPLE,TABLET])

def wings(oid,g):
 cuts={stem(93):[(-51,-36,-34,9),(-36,-26,-27,-13)],stem(94):[(41,-33,55,28)],
       stem(95):[(15,29,30.7,82.013),(44.493,30,57,98),(32.1,49.,45.6,70.5)],
       temple(402):[(-57,58,-49.3,82)]}
 for rect in cuts.get(oid,[]):
  q=box(*rect)
  for part in pieces(g&q,3.):yield part
  g=g-q
 for part in pieces(g,3.):yield part

def aux(doc,oid):
 p=Site();g=B[oid];row=STOCK[oid]
 level=row['levels']or(1 if oid in (temple(401),temple(403),temple(404),temple(405))else 2)
 p.section('灰砖墙体及侧院')
 eave=footprint(g)+3.74+(level-1)*2.803
 hcol=0x9a4b2d if oid in (temple(403),stem(90))else 0xbc7b34
 if oid==stem(95):
  p.extrude(g-TEA_CUT,min(elevations(g))-.213,eave,hcol,m=BRICK)
  p.extrude(g&TEA_CUT,grade(37.827,34.2)+3.46,eave,hcol,m=BRICK)
 else:p.extrude(g,min(elevations(g))-.213,eave,hcol,m=BRICK)
 for part in wings(oid,g):
  plain_ridge(p,part,eave,.42,hcol)
 p.section('朱棂、檐廊与回廊木构')
 for i,f in enumerate(frames(p,g,3.147)):
  if Point(f.xy(0,1.9)).within(g):continue
  if f.w<4.7:continue
  if oid==stem(95) and TEA_CUT.intersects(LineString([f.a,f.b])):
   f.band(eave-.314,.378,.281,0x77322a,.29)
   for j in range(4):
    u=f.w*((j+.5)/4-.5)
    q=f.span(u,f.w*.194)
    timber_window(q,eave-2.814,1.771,3,CHESTNUT,True,.218)
    if abs(q.x-37.847)>q.w*.5+2:timber_window(q,q.foot()+1.447,1.477,2,WALNUT,False,.143)
   continue
  h=f.foot()
  f.band(h+.496,.171,.608,0x746e63,.091,STONE)
  n=max(1,round(f.w/4.314))
  for j in range(n):
   u=f.w*((j+.5)/n-.5)
   face=f.span(u,.684*f.w/n)
   if j%4==2 and f.w>9.07:wicket(face,f.foot(u)+.196,2.513,min(1.814,face.w*.86),True)
   else:timber_window(face,f.foot(u)+1.278,1.672,i%3,WALNUT,True,.102)
   for k in range(level-1):
    timber_window(face,eave-2.714-k*2.78,1.916,1,0x6c2e1e,True,.136)
   f.post(u+.463*f.w/n,.148,(eave+f.foot(u))*.5,.118,.187,eave-f.foot(u),0x873524)
  for k in range(level):
   f.band(eave-.248-k*2.78,.321,.243,0x603928,.297)
   f.band(eave-.115-k*2.78,.346,.131,0x4c4f4a,.321,CLAY)
  if row['name']and f.si>.86:plate(f,'祈福殿',eave-.647,2.336,.697,.412)
 name=row['name']or ('东厢房'if g.centroid.x>0 else '西厢房')
 finish(p,doc,oid,'大慈寺 · '+name,level,
  '侧院依据地图轮廓和已标楼层。未标层数处依街区形态推断。屋檐、隔扇、墙色与院落用途均需核实。',[BUDDHIST])
def halls(doc):
 entrance(doc)
 for oid in MAIN:main_hall(doc,oid)
 for oid in AUX:aux(doc,oid)
 print('Daci temple',len(PARTS),'buildings',sum(q['triangles']for q in PARTS.values()),'triangles',flush=True)
