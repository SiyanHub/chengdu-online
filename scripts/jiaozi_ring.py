"""交子之环。Fit centre from mapped OSM walkway, diameters from China
MCC5 reports. Red gridded ribbons touch down in eight bays. Local X east
along the avenue, Y north, Z relative to the crossing. Heights approximate.
"""
from sitework import *
from arbor import Garden
from icelace import rail,ribbons
CENTRE=(-547.031747,-8302.725339)
MID=7.583;KEY='0_-2'
RED=0xBF2732;REDLIGHT=0xE34246;STEEL=0xB9A37F;GLASSWIRE=15
BRIDGE=0xBB2C32;LANE=0x235679;WALK=0x8F3B42
ORANGE=(1.,.254,.064);SHINE=(1.,.366,.109);EMBER=(1.,.063,.016)
GLOW=(1.,.731,.409);SKY=(.132,.338,.562)
def place():return Place(*CENTRE,.021)
def level(x,y):return MID-.0147*x-.00336*y
def polar(a,r,z=0):
 x=r*np.cos(a);y=r*np.sin(a);h=level(x,y)+z
 return np.stack(np.broadcast_arrays(x,y,h),axis=-1)
def offset(theta):return .5+.5*np.cos(8.*theta)
def section(t,u):
 # A smooth doubly-curved canopy. The inner arch rises from and returns
 # to the rail. At midspan the far edge forms a thin horizontal eave.
 a=offset(t);k=np.power(a,.697)
 r=45.373+(4.454+.66*k)*u+.402*(1.-k)*np.sin(pi*u)
 h0=.331+4.019*k
 h1=4.526+.275*k+.156*np.cos(4.*t+.297)
 crown=(.318+.78*(1.-k))*np.sin(pi*.96*u)
 z=h0+(h1-h0)*u+crown
 return polar(t,r,z)
def web(p):
 p.section('中国红廊架 · 波浪主梁',METAL)
 def beam(row,w,d,c,lit):
  # Use the second principal direction of the grid, rather than world Z,
  # for the in-plane width at the two sides of every diagonal.
  s,v=row
  pts=section(s,v)
  N=np.cross(section(s+.0001,v)-pts,section(s,v+.001)-pts)
  N/=np.maximum(1.e-9,np.linalg.norm(N,axis=1))[:,None]
  D=np.gradient(pts,axis=0)
  W=np.cross(N,D);W*=(.5*w)/np.linalg.norm(W,axis=1)[:,None].clip(1e-8);N*=.5*d
  p.loft([pts+W+N,pts-W+N,pts-W-N,pts+W-N,pts+W+N],c,lit,METAL,True)
 a=np.linspace(0,TAU,576+1)
 for v,w,h in [(0,.295,.362),(1,.306,.389)]:
  beam((a,v),w,h,RED,bulb(EMBER,.783))
  pipepath(p,section(a,v)+[0,0,-.169],.044,0xFF7866,bulb(ORANGE,2.67),LED,5,False)
 # Solid diamond braces, filigree in both principal diagonal directions.
 # The tributary net occupies the gaps. Spine spacing increases at flares.
 p.section('错列菱形桁架与细格栅',METAL)
 for k in range(80):
  for s in (-1,1):
   a=TAU*k/80
   u=np.linspace(0,1,9)
   beam((a+s*u*(TAU/80),u),.216,.186,REDLIGHT,bulb(EMBER,.759))
 for s in (-1,1):
  phi=angles(400)
  u=np.linspace(0,1,7)[:,None]
  t=phi[None,:]+s*(u*TAU/80)
  pts=section(t,u)
  # Narrow steel strips; give the grid depth in the glancing view.
  tangent=np.gradient(pts,axis=0)
  Q=np.roll(pts,-1,axis=1)-np.roll(pts,1,axis=1)
  n=np.cross(Q,tangent)
  n*=.022/np.linalg.norm(n,axis=-1)[...,None].clip(1.e-8)
  side=np.cross(tangent,n)
  side*=.028/np.linalg.norm(side,axis=-1)[...,None].clip(1.e-8)
  for off in [n,side]:
   x=(pts-off)[:-1].reshape(-1,3);y=(pts+off)[:-1].reshape(-1,3)
   z=(pts+off)[1:].reshape(-1,3);q=(pts-off)[1:].reshape(-1,3)
   v=np.stack([x,y,z,q],axis=1).reshape(-1,3)
   f=(np.arange(len(x))[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3)
   p.mesh(v,f,0xEE5C5C,bulb(EMBER,.423),METAL)
 p.section('桁架节点照明',LED)
 for a in angles(80):
  for u in (.103,.884):
   x,y,z=section(a,u)
   p.ellipsoid(x,y,z-.112,.182,.184,.142,0xFAD5BE,bulb(SHINE,4.28),LED,7,4)
 for a in angles(8,pi/8,TAU+pi/8):
  x,y,z=section(a,0.)
  p.pipe((x,y,z-.431),(x,y,z+.273),.262,RED,bulb(EMBER,.412),METAL,N=8)
def hedge(p,points,low=.074,high=1.326,color=RED):
 pts=np.array(points)
 L=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
 def row(q):return pts+[0,0,q]
 p.loft([row(low+.128),row(high-.077)],0xBC3A42,bulb(EMBER,.343),GLASSWIRE,True)
 for z,w,d,c,li,m in [(low,.224,.175,0xC69072,bulb(SHINE,.166),METAL),(low+.122,.158,.081,0xFECE92,bulb(GLOW,1.227),LED),(high-.047,.144,.086,color,bulb(ORANGE,.513),METAL),(high,.149,.038,0xF58D63,bulb(ORANGE,1.454),LED)]:
  rail(p,row(z),w,d,c,li,m)
 stations=np.linspace(0,L[-1],max(2,round(L[-1]/1.634)+1))
 v=np.array([np.interp(stations,L,x) for x in pts.T]).T
 for x,y,z in v:p.block(x,y,z+(low+high)/2,.11,.127,high-low,color,bulb(EMBER,.286),METAL)
def deck(p):
 p.section('结构环 · 香槟金箱梁',METAL)
 a=np.linspace(0,TAU,289)
 # Inner diameter 90, outer diameter 110. Main girder centred on the roadway.
 stations=[(45,0),(45,-.259),(45.561,-.531),(47.77,-1.317),(48.472,-1.779),(51.615,-1.779),(52.364,-1.334),(54.461,-.529),(55,-.265),(55,0)]
 rows=[polar(a,r,z) for r,z in stations]
 for i in range(len(rows)-1):
  p.loft(rows[i:i+2],scaled(STEEL,.831+.057*(i%4)),bulb(AMBER,.116 if i>0 and i<7 else .275),METAL,True)
 for r,z,c,d,lum in [(45.04,-.138,0xF1D7A9,.122,.92),(45.86,-.592,0xC8AD81,.053,.411),(54.89,-.172,0xFFF0BE,.097,1.432),(54.33,-.61,STEEL,.082,.183)]:
  rail(p,polar(a,r,z),.178,d,c,bulb(GLOW,lum),LED if lum>.7 else METAL)
 p.section('通行环 · 蓝色骑行道与赭红人行道',0)
 for r1,r2,c,l,m in [(45.,45.678,0xD3B479,bulb(SHINE,.478),METAL),(45.678,45.811,0xF1DEAB,bulb(GLOW,.739),LED),(45.811,50.509,WALK,bulb(ORANGE,.267),0),(50.509,50.622,0xFFF3E5,bulb(GLOW,.468),0),(50.622,54.771,LANE,bulb(SKY,.176),0),(54.771,55.,0xD6B492,bulb(GLOW,.486),METAL)]:
  p.loft([polar(a,r1),polar(a,r2)],c,l,m,True)
 p.section('防护栏与人行照明',METAL)
 hedge(p,polar(a,45.127),high=1.363)
 # Leave the four corners open for the extensions.
 for k in range(4):
  t=k*pi/2
  hedge(p,polar(np.linspace(t-.503,t+.503,49),54.859))
 # Repeated Y/V framing in the four quadrants.
 p.section('斜向支腿与桥台',METAL)
 for t in angles(4,pi/4,TAU+pi/4):
  x,y,z=polar(t,50.1)
  h=p.surface(x,y)
  p.block(x,y,h+.213,5.583,4.019,.878,0x83796A,bulb(AMBER,.19),STONE,t)
  for side in (-1,1):
   start=polar(t+.017*side,50.24)
   start[2]=h+.459
   finish=polar(t+.179*side,50.345,-1.314)
   p.beam(start,finish,3.014,1.336,STEEL,bulb(GLOW,.21),METAL)
   p.beam(start+[0,0,.454],finish+[0,0,.536],3.016,.17,0xD3BC97,bulb(GLOW,.268),METAL)
   for u in [-.46,.46]:
    p.beam(start+[u*cos(t),u*sin(t),-.59],finish+[u*cos(t),u*sin(t),-.501],.074,.18,0xDAB279,bulb(GLOW,.68),LED)

def stairs(p,start,end,w,z1,z0,steps=42,col=0xA18F77,landing=1.366):
 # A straight flight with two intermediate landings. Start on the bridge,
 # end at ground level. Beam and handrails share the piecewise step profile.
 d=np.subtract(end,start);length=np.linalg.norm(d);d=d/length
 n=np.asarray([-d[1],d[0]])
 def row(s,z,x=0):
  return np.r_[np.array(start)+s*d+x*n,z]
 slots=[steps//3,2*steps//3]
 tread=(length-2*landing)/steps;dz=(z1-z0)/steps
 pts=[row(0,z1)]
 dist=0
 for i in range(steps):
  a=z1-i*dz;b=a-dz
  run=tread+(landing if i+1 in slots else 0.)
  p.q(row(dist,a,-w*.5),row(dist,a,w*.5),row(dist,b,w*.5),row(dist,b,-w*.5),scaled(col,.733),bulb(AMBER,.221),STONE)
  p.q(row(dist,b,-w*.5),row(dist,b,w*.5),row(dist+run,b,w*.5),row(dist+run,b,-w*.5),col,bulb(GLOW,.152),STONE)
  if i%3==1:p.beam(row(dist+run-.05,b+.009,-w*.47),row(dist+run-.05,b+.009,w*.47),.086,.023,0xE6B888,bulb(GLOW,.827),LED)
  dist+=run
  if i+1 in slots:pts.append(row(dist-landing,b))
  pts.append(row(dist,b))
 # Close stringers / risers at visible sides with a continuous tapered beam.
 for side in (-1,1):
  path=np.array(pts)+np.r_[side*w*.5*n,0]
  p.loft([path,path-[0,0,.578]],STEEL,bulb(AMBER,.139),METAL,True)
  hedge(p,path,high=1.129)
 p.loft([np.array(pts)+np.r_[side*w*.5*n,-.576] for side in (-1,1)],STEEL,bulb(AMBER,.156),METAL,True)
 if w>5:
  pipepath(p,np.array(pts)+[0,0,.894],.042,0xBA9A7D,bulb(AMBER,.221),METAL,N=6)
  for v in pts[1::5]:p.pipe(v,v+[0,0,.895],.042,0xA18871,bulb(AMBER,.129),METAL,N=6)
def branches(p):
 for u,v,half,final,base in [(1,1,80.66,103.2,27.69),(1,-1,65.46,81.0,18.597),(-1,1,55.078,69.45,21.19),(-1,-1,60.248,78.722,22.894)]:
  side=('东' if u>0 else '西')+('北' if v>0 else '南')
  p.section(side+' · 骑行连接弧与步梯',METAL)
  q=lambda a,b:np.asarray([a*u,b*v])
  def t(a,b,h=.0):return np.r_[q(a,b),level(a*u,b*v)+h]
  def vec(a):return q(55*cos(a),55*sin(a))
  # Blue fan joins exactly at the lighted outside rail.
  a,b=vec(.503),vec(pi/2-.503)
  lo=base-2.61;up=base+2.61
  c=q(55.1,lo);d=q(55.1,up)
  P=q(44.031,44.014);Q=q(37.664,44.014)
  path1=np.array(bezier([a,q(50.756,lo+.475),c],10))
  path2=np.array(chain(d,[q(48.357,up+.072),q(44.067,34.141),P],n=14))
  path3=np.array(bezier([Q,q(30.854,48.253),b],10))
  sideA=np.stack([vec(vv) for vv in np.linspace(pi/2-.503,.503,24)])
  patch=sh.make_valid(sh.Polygon(np.vstack([path1,path2,path3,sideA]))).buffer(.023)
  p.extrude(patch,-.573,.014,0x8F785D,bulb(AMBER,.169),METAL,fn=lambda x,y,z:(x,y,level(x,y)+z))
  p.extrude(patch,.025,.025,LANE,bulb(SKY,.243),0,fn=lambda x,y,z:(x,y,level(x,y)+z))
  def zpath(pts):
   x,y=pts.T
   return np.c_[x,y,level(x,y)+.022]
  for seg in [path1,path2,path3]:hedge(p,zpath(seg))
  zz=level(*((P+Q)/2))
  G=q(40.848,61.627)
  stairs(p,(P+Q)/2,G,6.367,zz+.021,p.surface(*G)+.151,43,0x8B3844 if v<0 else 0x416489)
  x0,y0=q(55.1,base)
  zz=level(x0,y0)+.012
  if half<55.31:half=55.31
  run=half-55.1
  head=level(half*u,base*v)-run*.043
  to=q(final,base)
  under=p.surface(*to)+.158
  # Side rail extensions, straight descent and end landing.
  edges=[]
  for sign in [-1,1]:
   e=[t(55.1,base+sign*2.61,.014),np.r_[q(half,base+sign*2.61),head]]
   hedge(p,e)
   edges.append(np.stack(e))
  p.loft([edges[0],edges[1]],LANE,bulb(SKY,.251),0,True)
  p.loft([edges[0],edges[0]-[0,0,.594],edges[1]-[0,0,.594],edges[1]],STEEL,bulb(GLOW,.193),METAL,True)
  if run>4.8:
   for sx in np.linspace(58,half-1,2 if run>13 else 1):
    centre=q(sx,base)
    h=p.surface(*centre)
    top=level(*centre)-(sx-55.1)*.043-.51
    p.revolve(*centre,[(h-.2,.732),(h+1.576,.637),(top-1.075,.524),(top,1.196)],STEEL,bulb(SHINE,.136),METAL,N=12)
  stairs(p,q(half,base),to,5.22,head,under,int(round((head-under)/.168)),0x9B9994,1.1)
  # Luminous fascia and the red fan-shaped landing at the street side
  topz=sitegrade(p,[P,Q],-.204)
  centre=(P+Q)*.5
  p.revolve(*centre,[(topz.mean(),.873),(zz-2.428,.576),(zz-.47,1.224)],STEEL,bulb(AMBER,.212),METAL,N=12)
  eCentre=q(53.146,base+1.008)
  p.revolve(*eCentre,[(p.surface(*eCentre)-.127,.87),(zz-2.285,.619),(zz-.443,1.156)],STEEL,bulb(AMBER,.142),METAL,N=12)
  tv=q(40.85,61.7)
  g=sh.Polygon([tv+q(dx,dy) for dx,dy in [(-3.221,-.076),(3.221,-.076),(6.245,6.32),(-6.245,6.32)]])
  drape(p,g,.134,0xB94640 if v<0 else 0x526D82,bulb(SHINE,.187),MARBLE)
def build():
 p=place();m=GLB()
 deck(p);web(p);branches(p)
 arb=Garden(p)
 arb.clear(0,0,118.8,122)
 for u,v,end,base in [(1,1,103.2,27.69),(1,-1,81.0,18.597),(-1,1,69.45,21.19),(-1,-1,78.722,22.894)]:
  arb.clear(u*end*.5,base*v,end+10,16.56)
  arb.clear(u*40.2,v*59.8,16,24)
 p.export(m,'交子之环',**arb.export(),oid='w987278581',key=KEY,use='bridge',area=round(pi*(55*55-45*45),2),source='photo',basis='工程报道直径与地图中心线',detailText='钢桥主体内径 90 米、外径 110 米。红色交织廊架、蓝色外道与四角梯道按施工图像及步道走向推算，桥面和高差非实测。')
 publish(m,'jiaozi')
if __name__=='__main__':build()
