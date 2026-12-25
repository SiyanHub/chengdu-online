"""South bank studios, west portal, labs, gym and shared-use halls.
Keyed to local candidate plans and the campus map. East-west and north-south
bay widths, floors and façade types are estimates from exterior references.
"""
from scholar import *
from nsu_core import gallery
CLOUD=0xB8B9AE
GRAPHITE=0x575450
BASALT=0x817F73
SAND=0xA49E89
TILE=0x343333
TEAL=0x31484D
MAROON=0x812437
FROST=0xAEB5B7
STEEL=0x3A4649
def units(p,bounds,n=3,entry=0,glass=-1,align=-1,front=None,back=0,wid=4.52,tint=GRAPHITE,level=3.961,cavern=False,sign=1,sloping=0,base=None):
 # Use finely divided windows on the public frontage, white stucco with
 # irregular thin windows on stairs and a pale continuous outer masonry frame.
 l,b,r,t=bounds
 x=(l+r)/2;y=(b+t)/2
 z=p.base(bounds,.214) if base is None else base
 corner=[(l,b),(r,b),(r,t),(l,t),(l,b)]
 low=min(sitegrade(p,corner))-.481;top=z+n*level
 p.stamp(sh.box(l,b,r,t))
 p.block(x,y,(low+top)/2,r-l,t-b,top-low,tint,BLANK,22)
 p.border(sh.box(l,b,r,t),z+.28,SAND,.337,.534,m=BRICKGREY)
 for i,(a,d) in enumerate(zip(corner,corner[1:])):
  s=Side(p,a,d,p.rng)
  if i==align:
   s.slab(s.L/2,.526,(low+top+1.44)/2,s.L+.871,.823,top+1.44-low,BASALT,BLANK,SHALE)
   s.slab(s.L/2,.57,top+1.447,s.L+1.08,.94,.11,PLINTH,CLEAR,METAL)
   for off in [1.45,s.L-1.45]:
    for j in range(n):s.front(off,.551,z+level*(j+.53),.63,level*.582,GLAZE,glass_dye(p.rng)[1],PANE,True)
   continue
  if i==glass:
   # Stone slot and bright metal frame against deep tinted glazing.
   s.slab(s.L/2,.135,z+level*n*.534,s.L-2.66,.436,level*n*.882,0x273B3F,BLANK,METAL)
   screen(p,s.pt(1.426,.195)[:2],s.pt(s.L-1.426,.195)[:2],z+.839,top-.332,n*2,spacing=1.574,glass=TEAL,metal=0x738182,slab=0x525F60,sill=.0,fin=.067,night=.142,step=4,edgewidth=.076,glow=.51)
   s.slab(s.L/2,.78,z+.472,s.L+.42,.87,.328,FROST,BLANK,METAL)
   for off in (1.143,s.L-1.143):s.box(off,.339,z+(top-z)/2,.51,.699,top-z+.798,BASALT,BLANK,SHALE)
   # Cantilever above the northern glazing, same reach as visible on the aerial view.
   y0=top+(sloping or 1.274);y1=top-.653
   shade=0x77726B if sloping else GRAPHITE
   for j in [0,.196]:p.q(s.pt(1.035,-4.73,y0+j),s.pt(1.035,1.788,y1+j),s.pt(s.L-1.035,1.788,y1+j),s.pt(s.L-1.035,-4.73,y0+j),shade,BLANK,METAL)
   for u in np.arange(1.05,s.L-1.026,.732):p.beam(s.pt(u,-4.71,y0+.197),s.pt(u,1.798,y1+.198),.054,.046,scaled(shade,1.29),COVERED,METAL)
   s.slab(s.L/2,1.834,y1+.088,s.L-1.831,.159,.241,0x625956,CLEAR,METAL)
  else:
   short=(i%2==int(r-l>=t-b))
   step=max(2,round((s.L-2.05)/(5.816 if short else wid)))
   dx=(s.L-2.05)/step
   for j in range(n):
    h=z+j*level
    for k in range(step):
     u=1.025+dx*(k+.5)
     if i==entry and not j and abs(u-s.L/2)<3.4:continue
     if short and k<1:
      for off in [-.422,.422]:
       s.front(u+off,.02,h+level*.61,.417,level*.674,TEAL,glass_dye(p.rng)[1],PANE,True)
     else:
      w=dx*(.816 if not short else .686)
      d=level*(.794 if not short else .692)
      c,lit=glass_dye(p.rng)
      s.front(u,.039,h+level*.532,w+.155,d+.17,0x19262F,CLEAR,METAL)
      s.front(u,.058,h+level*.532,w,d,TEAL,bulb(lit,.866),GLASS)
      s.slab(u,.149,h+level*.722,w,.172,.071,FROST,CLEAR,METAL)
      for side in (-1,1):
       s.slab(u+.168*w*side,.148,h+level*.536,.069,.189,d+.17,FROST,CLEAR,METAL)
      if j:s.slab(u,.178,h+.37,w+.27,.233,.14,0x868681,BLANK,STONE)
   for u in [.134,s.L-.134]:
    s.slab(u,.249,z+(top-z)*.5,.23,.382,top-z+.17,tint,BLANK,22)
  if i==entry:
   p.entrance(s,s.L/2,z,level,width=min(s.L*.585,5.592),canopy=True,columns=False)
   if sign:
    s.slab(s.L*.5,.126,z+4.206,2.116,.141,1.168,0xEAE4D9,CLEAR,METAL)
    letters(p,p.code.upper(),*s.pt(s.L*.5,.182,z+4.23),1.68,.743,0x302F2A,CLEAR,METAL,a=s.angle,thick=.077)
 p.block(x,y,top+.057,r-l+.286,t-b+.286,.209,0x77756C,CLEAR,BRICKGREY)
 p.block(x,y,top+.167,r-l-.682,t-b-.682,.077,0x595754,BLANK,TILEMAT)
 p.border(sh.box(l,b,r,t),top+.377,BASALT,.417,.723,BRICKGREY)
 p.border(sh.box(l,b,r,t),top+.791,0xA29E92,.484,.099,METAL)
 if n>=3 and r-l>15 and t-b>14:
  W=min(14.21,(r-l)*.38)
  p.block(x-W*.068,y-.93,top+.088,W+1.27,4.157,.487,CLOUD,BLANK,METAL)
  for i in range(3):
   u=x-W*.5+W*i/3+.748
   hvac(p,u,y-.93,top+.318,width=1.36,depth=2.53,h=.876,N=1)
 return z,top
COVERED=bulb(WHITE,.019);TILEMAT=1
def monolith(p,l,b,r,t,z,h,c=BASALT):
 p.stonewall((l,b,r,t),z-1.49,h,1.069,c,26)
def sill(p,x,y,z,top,wide=9,side=1):
 # End wall with a full-height slot divided by a low lintel; seen at west entrance.
 h=top-z+1.84
 for dx in [-.336,0,.336]:
  p.block(x,y+dx*wide,z+h/2-.625,1.34,wide*.228,h+1.25,BASALT,BLANK,BRICKGREY)
 p.block(x,y,z+h-.157,1.34,wide*.894,.544,BASALT,BLANK,BRICKGREY)
 p.block(x,y,z+h-2.18,1.313,wide*.871,.526,BASALT,BLANK,BRICKGREY)
 p.block(x,y,z+h+.193,1.484,wide*.939,.124,0x92938B,CLEAR,METAL)
def west(m):
 # The two west façades create the pedestrian passage facing the rotary sign.
 p=College('b1')
 p.section('B1 · 西立面通窗和石门廊',BRICKGREY)
 z,t=units(p,(-306.25,-195.93,-255.18,-165.11),3,entry=0,glass=3,tint=0x5D5552)
 units(p,(-299.29,-165.52,-261.821,-150.76),2,entry=2,align=1,tint=CLOUD,sign=0)
 for a,c in [(-308.42,-285.386),(-276.113,-253.81)]:monolith(p,a,-196.83,c,-196.83,z,t+1.467)
 p.block(-280.748,-196.83,t+.298,9.332,1.082,2.338,BASALT,BLANK,SHALE)
 # A gap in the stone wall opposite the sliding door.
 p.output(m,'成都东软学院 B1',[6563,6562,6539,'c965912','c965917'],3)
 p=College('c1')
 p.section('C1 · 西门双槽石屏',BRICKGREY)
 z,t=units(p,(-305.68,-252.7,-268.29,-225.24),3,entry=2,glass=3,tint=GRAPHITE)
 sill(p,-307.62,-220.137,z,t,11.79)
 monolith(p,-308.297,-241.56,-308.297,-224.46,z,t+2.096)
 monolith(p,-303.88,-235.073,-265.665,-235.073,z,t+1.563)
 for y in [-247.34,-238.63]:
  drape(p,sh.box(-309.71,y,-309.35,y+3.253),.162,CLOUD,BLANK,MARBLE)
 p.output(m,'成都东软学院 C1',[6365,6368,6382,6367],3)
 # Separate studios. The C series floor count is suggested by the campus room numbers.
 plans=[
  ('b2',[6592,6582],(-231.16,-160.21,-213.666,-125.82),3,3,2,1),
  ('b3',[6649],(-307.73,-132.23,-281.44,-94.873),3,1,3,0),
  ('b5',[6674,6670],(-250.61,-93.284,-225.322,-55.92),3,3,1,0),
  ('b6',[6687],(-301.41,-74.49,-275.53,-37.23),3,0,3,2),
  ('c2',[6493,6416],(-224.11,-206.74,-189.67,-176.99),3,0,1,2),
  ('c3',[6364,6346],(-238.41,-250.608,-202.284,-225.66),3,2,3,0),
  ('c5',[6440,6415],(-161.064,-191.39,-126.522,-164.73),3,0,2,3),
  ('c6',[6352,6336,6351,6326],(-174.553,-245.53,-135.538,-218.883),3,2,1,0),
  ('c7',[6438,6414],(-98.792,-179.462,-63.844,-152.84),3,1,2,3),
  ('c8',[6342,6322],(-105.547,-238.261,-67.573,-215.332),3,2,1,0)]
 for code,ids,g,n,entry,glass,slab in plans:
  p=College(code)
  p.section(code.upper()+' · 通窗、檐口与屋面',BRICKGREY)
  water=code in ['c5','c7']
  tint=0x605955 if code in ['c5','c3','b2','b3']else 0x837C6E if code in ['b5','c6','b6'] else 0x726A5F
  z,t=units(p,g,n,entry,glass,slab,wid=4.74,tint=tint,sloping=1.313 if water else 0)
  l,b,r,top=g
  if water:
   monolith(p,l+.425,b-1.714,l+.425,top+1.743,z,t+2.048)
   p.block(r-.933,top+.873,z+6.23,2.293,1.514,12.74,MAROON,CLEAR,METAL)
   # Short concrete overlook above the south bank.
   deck=sh.box(l+1.685,top+.12,r-1.624,top+(2.17 if code=='c5' else 1.723))
   p.extrude(deck,z-.482,z+.073,CLOUD,COVERED,MARBLE)
   p.border(deck,z+1.071,STEEL,.073,.085,METAL)
   for v in np.arange(l+2.198,r-1.651,2.217):
    p.block(v,deck.bounds[3],z+.576,.066,.069,1.046,STEEL,BLANK,METAL)
  else:
   if r-l>=top-b:
    monolith(p,r-4.79,b-1.54,r-4.79,top+1.73,z,t+1.54,SAND)
    p.block(l+(r-l)*.416,(b+top)/2,t+.863,(r-l)*.314,2.618,1.411,0x8B887C,BLANK,SHALE)
   else:monolith(p,l-1.773,b+3.852,r+1.093,b+3.852,z,t+1.853,SAND)
  title={'b2':'智能科学与工程学院','b3':'信息与商务管理学院','b5':'大学生创业中心','c2':'计算机与软件学院','c3':'实验实训中心','c5':'外国语学院','c7':'数智应用技术学院','c8':'数字艺术与设计学院'}.get(code)
  p.output(m,'成都东软学院 '+code.upper()+(' · '+title if title else ''),ids,n)

def support(m):
 p=College('a10')
 p.section('风雨操场 · 室内馆体和屋盖',BRICKGREY)
 g=(-302.19,114.95,-268.74,171.02)
 z,t=units(p,g,1,entry=0,glass=-1,align=3,wid=4.3,tint=0xAAA395,level=10.421)
 x=(g[0]+g[2])/2;y=(g[1]+g[3])/2
 # Architectural envelope only. Reduce large-volume window lighting at night.
 for sign in (-1,1):
  L=x+sign*16.933
  p.block(L,y,t-.216,.851,57.916,.883,0x544538,CLEAR,METAL)
  for off in np.linspace(-27.722,27.722,9):
   p.block(L,y+off,z+5.222,.928,.692,12.891,BASALT,BLANK,SHALE)
  for Y in [115.368,170.764]:
   p.block(L,Y,z+5.568,3.125,3.681,13.318,SAND,BLANK,SHALE)
 p.hipped(g,t+.837,ridge=3.87,eave=1.082,color=0x4B5158,shrink=.366,glaze=9)
 p.output(m,'成都东软学院 · A10 风雨操场',[6859],1,kind='sports_hall')
 p=College('a6')
 p.section('A6 · 南向前廊',BRICKGREY)
 z,t=units(p,(-295.629,4.664,-237.34,50.85),3,0,2,-1,wid=4.392,tint=0xADA592)
 for side in [-1,1]:
  dx=-266.51+side*34.089
  p.wing((dx-4.376,15.364,dx+4.376,42.481),level=2,floor=4.166,base=z,door=3 if side==-1 else 1,roof=2.91,stoneEnds=True)
  monolith(p,dx-5.63,42.811,dx+5.844,42.811,z,t+.572,SAND)
 for xx in [-289.136,-243.991]:
  monolith(p,xx,2.545,xx,52.451,z,t+1.508,SAND)
 p.output(m,'成都东软学院 A6',[6751,6747,6739,'c1041610',6706],3)
 p=College('a7')
 p.section('A7 · 南侧生活服务建筑',BRICKGREY)
 z,t=units(p,(-40.663,-228.523,-2.046,-166.722),3,2,3,-1,tint=0xADA896,wid=5.42)
 p.wing((-36.982,-237.387,-2.973,-228.711),2,4.181,z,door=0,stoneEnds=True,flat=True)
 # Keep the passage through the north lobby visible.
 for l,r in [(-37.027,-26.016),(-16.647,-2.472)]:p.wing((l,-166.869,r,-159.176),2,4.181,z,stoneEnds=False,flat=True)
 for yy in [-223.644,-172.973]:
  monolith(p,-42.17,yy,.791,yy,z,t+1.867,SAND)
 p.block(-47.48,-197.92,z+3.597,13.62,12.238,9.51,BASALT,BLANK,BRICKGREY)
 p.stamp(sh.box(-54.29,-204.039,-40.67,-191.801))
 screen(p,(-54.339,-191.995),(-54.339,-203.614),z+1.15,z+7.43,3,1.886,glass=TEAL,sill=.32,rib=2)
 p.output(m,'成都东软学院 A7',[6409,6362,6297,6396],3)
 p=College('a8')
 p.section('A8 · 东侧建筑与入口雨棚',BRICKGREY)
 z,t=units(p,(165.673,-40.23,214.87,-.664),3,3,0,2,tint=0xB1AFA0,wid=4.558,level=3.88)
 for xx in [171.67,209.843]:monolith(p,xx,-42.387,xx,1.535,z,t+1.726)
 p.output(m,'成都东软学院 A8',[6652],3)
 p=College('a9')
 p.section('A9 · 北侧多功能楼',BRICKGREY)
 z,t=units(p,(166.41,194.112,209.841,241.45),3,0,2,1,wid=4.972,tint=0xADA291)
 p.wing((151.443,197.324,165.11,237.17),level=3,floor=3.937,base=z,door=3,roof=2.477,stoneEnds=True)
 for xx in [165.654,203.45]:monolith(p,xx,192.409,xx,243.74,z,t+1.377)
 p.output(m,'成都东软学院 A9',[6808,6840,6831,6835],3)
def run():
 m=GLB();west(m);publish(m,'nsusouth')
 m=GLB();support(m);publish(m,'nsuhalls')
if __name__=='__main__':run()
