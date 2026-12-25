"""Detailed visible-level toll plazas grouped in 4 km cells."""
from tollfloor import *
from base import data,save,Path,dump,json
from stock import open_roofs
import sys
def fascia(p):
 q=p.layout;Z=p.low;H=p.high
 p.section('金属顶棚 · 贴合原始投影')
 p.extrude(q,Z,H-.107,PALE,bulb(POOL,.075),METAL)
 roof=q.buffer(-.327,join_style='mitre')
 p.extrude(roof,H-.125,H-.039,0x8B989F,BLANK,METAL)
 band=q.boundary.buffer(.078,quad_segs=2,join_style='mitre')
 p.extrude(band,H-.207,H,0xBBC6C9,bulb(POOL,.118),METAL)
 if p.under:
  p.extrude(band,Z+.041,Z+.136,0x52ACC3,bulb((.21,.648,1.),.596),METAL)
 else:
  for z,a,c,clr in [(Z+.121,.158,BLUE,0.),(Z+.335,.071,0x51A7B8,.935),(H-.314,.065,0xCCD8D9,.419)]:
   p.extrude(band,z,z+a,c,bulb((.37,.793,1.),clr),METAL)
 for x in np.arange(-.5*p.W+1.22,.5*p.W-.3,1.733):
  line=sh.LineString([(x,-p.D),(x,p.D)]).intersection(roof)
  for shape in sh.get_parts(line):
   if shape.is_empty or shape.length<.117:continue
   a,b,c,d=shape.bounds
   p.block(x,(b+d)*.5,H-.021,.066,d-b,.036,0xC5CBC5,BLANK,METAL)
 for px,n,r in p.vv['posts']:
  x,y=p.local(px,n)
  z=p.grade(x,y)
  p.revolve(x,y,[(z-.281,r+.101),(z+.94,r+.079),(z+1.117,r),(Z-.622,r),(Z-.097,r+.191),(Z+.015,r+.191)],0xA9B4B7,bulb(POOL,.074),METAL,10)
  p.revolve(x,y,[(Z-.298,r+.118),(Z-.228,r+.197)],0xC7D8D5,bulb(POOL,.489),LED,10)
  p.block(x,y,Z-.06,1.322,1.225,.232,0x657984,BLANK,METAL)
 # A line of lettering faces both directions. Name is omitted if absent.
 name=p.vv.get('title','')
 if name and not p.under:
  tag=name.replace('收费站','').replace('绕城高速','').replace('（京昆高速）','').strip() or '收费站'
  tag=tag.replace('Ａ','A').replace('Ｂ','B')
  scale=min(1.337,(H-Z)*.62,p.W*.326/(len(tag)*1.34));width=min(p.W*.413,scale*len(tag)*1.59)
  for s in [-1,1]:
   r=sh.LineString([(0,-p.D),(0,p.D)]).intersection(q)
   if r.is_empty:continue
   c=r.bounds[1 if s==-1 else 3]
   y=c+s*.112
   p.block(0,y,(Z+H)*.5+.034,width+.765,.225,scale*1.242,0xD3D8D7,bulb(WHITE,.271),METAL)
   letters(p,tag,0,y+.127*s,(Z+H)*.5+.039,width,scale,0xC82C28,bulb((1.,.073,.042),1.421),METAL,0 if s<0 else pi,thick=.118,spacing=.395,tol=.0069)
def lanes(p):
 xs=p.setup;z=p.low
 for j,(a,b) in enumerate(zip(xs,xs[1:])):
  d=p.face or (1 if j>=len(xs)//2 else -1)
  x=(a+b)*.5
  # Where the mapped outline tapers, set each signal at the actual canopy edge.
  r=sh.LineString([(x,-p.D),(x,p.D)]).intersection(p.layout)
  if r.is_empty:continue
  y=r.bounds[1 if d==1 else 3]
  u=.57 if p.under else 1.
  y1=y+d*.209
  for k in (-1,1):
   p.block(x+k*1.195,y1,z-.111,.061,.102,.642*u,0x6D716E,BLANK,METAL)
  p.block(x,y1,z-.433*u,3.165,.416,.799*u,DARK,BLANK,METAL)
  etc=j==0 or j==len(xs)-2 or len(xs)>5 and j in (1,len(xs)-3)
  # Direction display and green down-arrow.
  p.block(x-.451*d,y1-.219*d,z-.443*u,1.756,.037,.639*u,0x2D6C84,bulb((.097,.273,.344),.661),METAL)
  if etc:letters(p,'ETC',x-.444*d,y1-.254*d,z-.457*u,1.188,.456*u,YELLOW,bulb((1.,.639,.061),1.873),LED,0. if d==1 else pi,.041,spacing=.13,tol=.007)
  else:
   for w in (-1,1):
    p.block(x-.441*d+w*.265,y1-.259*d,z-.455*u,.406,.048,.122*u,PALE,bulb(POOL,1.479),LED)
  X=x+.883*d;Y=y1-.236*d
  green=bulb((.096,1.,.42),2.92)
  p.block(X,Y,z-.411*u,.116,.097,.414*u,0x3AE47B,green,LED)
  for i in [-1,1]:
   p.beam((X,Y,z-.63*u),(X+i*.246,Y,z-.398*u),.091,.092,0x64E595,green,LED)
   p.block(x,p.axis+p.D*.186*i,z-.044,1.468,.281,.11,PALE,bulb(POOL,1.16),LED)
  p.luminaire(x,p.axis,z-.113,min(10.115,p.D*.582),.903,1)
  if p.D>12:p.luminaire(x,y1,z-.717,8.692,.681,1)
def booth(m,oid,v,k,roads,blocks):
 p=Station(oid,v,roads,blocks)
 bed=p.apron()
 from tollmarks import guide
 guide(p,bed)
 p.section('收费亭与岛头缓冲带')
 for j,x in enumerate(p.setup):p.island(j,x)
 fascia(p)
 p.section('车道指示与照明')
 lanes(p)
 title=v.get('title') or '高速收费站'
 ref=['https://www.openstreetmap.org/way/'+oid[1:]] if oid.startswith('w') else []
 ref+=['https://www.openstreetmap.org/node/'+q[1:] for q in v['points']][:3]
 quality='顶棚轮廓' if v['match']=='roof' else '收费节点与建筑轮廓匹配'
 p.export(m,title,span=v['h'],oid=oid,key=k,use='roof',area=round(v['area'],1),source='rule',basis=quality+' · 尺度推算',replaces=[oid],links=ref,parked=p.cars,**p.gdn.export(),
  detailText=f'{quality}。棚宽约 {p.W:.1f} 米。顶棚高度、广场渐变区、收费岛数量、ETC 标识和车辆均按场景推算，不表示实际车道配置。')
 limits=np.min(p.margins,axis=0)
 return dict(key=k,name=title,lanes=len(p.setup)-1,points=v['points'],vehicles=len(p.cars),minWidth=round(limits[0],3),minHeight=round(limits[1],3),over=v['over'],deck=v['deck'],basis=v['match'])
def one(k,items):
 roads=data('traffic/'+k)[0]
 other=[(r[0],r[1])for r in stock(k)[0] if r[4]<1.]
 m=GLB()
 checks={o:booth(m,o,v,k,roads,other) for o,v in items}
 key='gates'+k
 number=publish(m,key)
 refs=[[key,round(float(v['anchor'][0]),2),round(float(v['anchor'][1]),2),1540] for o,v in items]
 return refs,checks,number
def run():
 refs=[];checks={};tri=0
 tasks={k:[(o,v)for o,v in q.items()if v['gate']]for k,q in open_roofs().items()}
 for k,items in tasks.items():
  if not items or len(sys.argv)>1 and k not in sys.argv[1:]:continue
  ref,row,n=one(k,items)
  refs+=ref;checks.update(row);tri+=n
 assert refs
 status=dict(stations=len(checks),lanes=sum(v['lanes'] for v in checks.values()),vehicles=sum(v['vehicles']for v in checks.values()),minWidth=min(v['minWidth'] for v in checks.values()),minHeight=min(v['minHeight']for v in checks.values()),triangles=tri)
 print(status)
 if len(sys.argv)==1:
  dump('checks/v2/tollgates.json',dict(status=status,gates=checks),True)
  # Do not generate code. The viewer merges this data at application build time.
  file=Path('viewer/next/gates.json')
  byfile={}
  for name,x,n,r in refs:byfile.setdefault(name,[]).append([x,n])
  dump(file,[[name,points,1540]for name,points in sorted(byfile.items())])
if __name__=='__main__':run()
