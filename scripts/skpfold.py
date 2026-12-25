"""Folded lawn beside the western entry steps, water curtain,
and the champagne-coloured canopies leading into G Avenue."""
from skpbase import *
def lawnfan(p):
 p.section('西主入口 · 中央台阶及两侧草坡')
 X=-35.991;Y=-691.654;end=-649.776
 N=42
 a=[0.,.294,.654,.957,1.]
 def span(t):return 9.684+5.663*t+1.411*easing((t-.443)*2.1)
 def grade(t):return mix(L1,PL,t)
 # Insert a flat landing after each flight; reparameterise the height.
 heights=np.repeat(np.arange(N+1)/N,1)
 h=np.insert(heights,[14,28],[13./N,27./N])
 d=np.array([1.77 if i else .9 for i in np.r_[False,np.diff(h)==0.]])
 d[-1]=.944;U=np.cumsum(d)/np.sum(d);U[0]=0.
 for k in range(len(U)-1):
  t0,t1=U[k:k+2];h0,h1=grade(h[k]),grade(h[k+1])
  z=h1+.016
  l,r=span(t0),span(t1)
  y0=mix(Y,end,t0);y1=mix(Y,end,t1)
  p.q((X-l,y0,z),(X+l,y0,z),(X+r,y1,z),(X-r,y1,z),0x72777A,bulb(WHITE,.155),MARBLE)
  p.q((X-l,y0,h0-.008),(X+l,y0,h0-.008),(X+l,y0,z),(X-l,y0,z),0x474B4C,bulb(WHITE,.117),STONE)
  if k%4==3:p.beam((X-l,y0-.01,z-.041),(X+l,y0-.01,z-.041),.043,.033,ALABASTER,bulb(TAN,.603),LED)
  if k%2==1:p.pipe((X,y0,h0),(X,y0,h0+1.064),.037,0x957452,bulb(TAN,.267),METAL,N=7)
  p.beam((X,y0,h0+1.065),(X,y1,h1+1.065),.073,.072,GOLD,bulb(TAN,.342),METAL)
 for sign in [-1.,1.]:
  C=26.051
  paths=[];profiles=[]
  for k,t in enumerate(U):
   r=span(t);v=grade(h[k])
   y=mix(Y,end,t)
   ztop=PL+.029-.32*(1-easing(t*7.11))
   row=[]
   for u in np.linspace(0,1,13):
    x=X+mix(r,C,u)*sign
    z=mix(v+.062,ztop+.046,sin(u*pi*.5)**.883)
    row.append((x,y,z))
   paths.append((X+sign*r,y,v+.235))
   profiles.append(row)
  p.loft(profiles,0x5D6C37,bulb(WHITE,.159),LAWN,True)
  for x in profiles[::3]:p.line(x,.021,0x455530,bulb(WHITE,.085),METAL,N=5)
  # The two banks die into the plaza without leaving an open underside.
  B=np.array(profiles[0]);base=B.copy();base[:,2]=L1-.131
  p.loft([B,base],GOLD,bulb(TAN,.491),LACE)
  p.strip(B,.174,.086,ALABASTER,bulb(TAN,.762),STONE)
  p.strip(paths,.247,.509,BRONZE,bulb(TAN,.394),METAL)
  p.strip(np.array(paths)+[0,0,.288],.206,.056,ALABASTER,bulb(TAN,1.286),LED)
  for a in np.arange(.101,.976,.19):
   x=X+sign*(span(a)+.75);y=mix(Y,end,a)
   p.luminaire(x,y,grade(a)+.349,5.48,.447)
  for K in range(6):
   tt=(K+.417)/6;u=.496+.11*cos(K*4.031)
   x=X+sign*mix(span(tt),C,u)
   y=mix(Y,end,tt);z=mix(grade(tt),PL+.04,sin(u*pi*.5)**.883)
   p.pipe((x,y,z-.412),(x,y,z+.553),.046,GRAPHITE,bulb(TAN,.128),METAL,N=7,caps=True)
   p.block(x,y,z+.597,.208,.147,.124,0xDEB175,bulb(TAN,1.243),LED)
   p.luminaire(x,y,z+.321,5.24,.43)
 flat(p,sh.box(X-26.08,end-.059,X+26.08,-643.864),PL+.014,0x939392,bulb(WHITE,.235),MARBLE,h=.741)
def spine(p,x,A,B,w,reverse):
 # Smooth bifurcation of the raised seams. The bridge ends on columns on
 # the canyon side and makes a shallow arch above the service path.
 def edge(y,u,off=0.):
  d=(y-A)/(B-A)
  h=PL+.462+3.164*(1-easing((d-.141)*2.081))
  h+=.192*(1-abs(u)**1.71)
  t=sin(pi*trim((d-.061)*1.166))**4
  return (x+(w*.5)*u+1.2*u*t*(1.-abs(u)**2),y,h+off)
 rib=np.linspace(-1.,1.,7)
 pts=np.linspace(A,B,31)
 for j,(y0,y1)in enumerate(zip(pts,pts[1:])):
  for k,(u,v) in enumerate(zip(rib,rib[1:])):
   a,b,c,d=edge(y0,u),edge(y0,v),edge(y1,v),edge(y1,u)
   p.q(a,b,c,d,0x9BA7AF,bulb(WHITE,.314),47)
  if j%2==0:p.beam(edge(y0,-1,.00),edge(y0,1,.0),.082,.085,0xB6ADA0,bulb(WHITE,.233),METAL)
  for k,u in enumerate([-1,-.343,.343,1.]):
   a,b=edge(y0,u),edge(y1,u)
   if abs(u)==1.:
    p.q(a,b,edge(y1,u,-.596),edge(y0,u,-.596),0xAE8D6A,bulb(TAN,.422),METAL)
    p.beam(edge(y0,u,-.57),edge(y1,u,-.57),.09,.087,ALABASTER,bulb(TAN,1.106),LED)
   p.beam(a,b,.233 if abs(u)==1 else .139,.179,0xB8A289,bulb(WHITE,.542),METAL)
  if j%5==2:
   for u in [-.956,.956]:
    a,b,h=edge(y0,u)
    p.block(a,b,(h+L1)*.5,.249,.262,h-L1,BRONZE,bulb(TAN,.219),METAL)
 for u in [-.887,.887]:
  a,b,h=edge(B,u)
  p.block(a,b-.053,(h+L1)*.5,.648,.442,h-L1,0xA6845B,bulb(TAN,.308),METAL)
 p.beam(edge(B,-1,-.146),edge(B,1,-.146),.305,.596,0xBCA078,bulb(WHITE,.413),METAL)
 p.beam(edge(B,-1,-.387),edge(B,1,-.387),.348,.08,ALABASTER,bulb(TAN,1.277),LED)
 p.luminaire(x,B,PL-.445,8.572,.841)
def folds(p):
 p.section('入口 · 玻璃廊盖与曲面压顶')
 for x in [-131.137,-67.512,-6.057]:
  for s in [-1,1]:
   y=-723.411+s*31.674;A=-802.842 if s==-1 else -641.738
   w=7.547 if x<-111 else 8.451
   spine(p,x,A,y,w,s)
 # Softened white cornices extend around the shop fronts in the arcade.
 for x in (-161.2,-99.541,-35.997,26.378):
  for s in [-1,1]:
   if x==-35.997 and s==1:continue
   y=-723.33+s*30.933
   p.block(x,y,PL-.404,54.786,2.198,.588,0xD1CEBD,bulb(WHITE,.387),MARBLE)
   p.block(x,y-s*.953,PL-.676,54.892,.356,.105,BRONZE,bulb(TAN,1.188),METAL)
   for k in range(24):
    X=x-26.184+k*2.277
    p.block(X,y,PL-.099,.021,2.18,.046,BRONZE,bulb(TAN,.289),METAL)
