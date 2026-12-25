"""Reusable curved timber roof planes, tiled verges, eaves and decorative masonry."""
from placekit import *
tile=0x384146;slate=0x687274;end=0x333D40;oxide=0x942F1B;copper=0xB28548
gold=(1,.379,.054)
def roof(p,x,y,z,w,d,rise,ridge=None,flare=1,lamps=1,dense=True,tone=tile,fan=0):
 # Half ridge from hip to hip. Distinct pyramidal form for a bare point.
 ridge=max(.1,w-.66*d) if ridge is None else max(.14,ridge)
 hi=ridge/2
 def pos(s,h,u,t,add=0):
  # Slope parameter t runs towards gutter. Corners turn upwards in both directions.
  e=.5*d*t;l=hi+t*(w*.5-hi)
  wing=(abs(u)**7)*flare*(.12+.96*t**3.3)
  top=z+rise*((1-t)**1.68)+wing+add
  if h==0:return (x+u*l,y+s*e,top)
  return (x+s*l,y+u*e,top-.08*flare*(1.-abs(u))*t)
 for h in (0,1):
  count=max(8,round((w if not h else d)/(.225 if dense else .425)))
  na=max(16,round(count*.65)) if dense else 14
  for s in (-1,1):
   def pt(u,t,add=0):return pos(s,h,u,t,add)
   v=np.linspace(-1,1,na+1);t=np.linspace(0,1,10)
   for j in range(len(t)-1):
    a=t[j];b=t[j+1]
    plume=(.53+.62*(1-b)+.88*b**4) if b>.35 else (.274+.25*(.35-b))
    p.loft([[pt(k,r) for k in v] for r in (a,b)],tone,bulb(gold,plume*lamps),CERAMIC,True)
   if dense:
    ts=np.linspace(0,1,8)
    # Barrel tiles. Lines converge towards each hip.
    for u in np.linspace(-.99,.99,count):
     f=1.-abs(u)*.5
     for a,b in zip(ts,ts[1:]):
      g=max(a,.012)
      du=.064/(hi+g*(w/2-hi) if h==0 else d*.5*g)
      dv=.064/(hi+b*(w/2-hi) if h==0 else d*.5*b)
      if du>.18:continue
      c=bulb(gold,(.065+.32*float(a>.48)+.199*b*b)*lamps*f)
      p.q(pt(u-du,g,.01),pt(u-dv,b,.01),pt(u,b,.072),pt(u,g,.072),slate,c,CERAMIC)
      p.q(pt(u,g,.072),pt(u,b,.072),pt(u+dv,b,.01),pt(u+du,g,.01),end,c,CERAMIC)
   rim=[pt(a,1) for a in v]
   p.strip([(a,b,c-.132) for a,b,c in rim],.2,.285,oxide,bulb(gold,.22*lamps),WOOD)
   p.strip([(a,b,c-.233) for a,b,c in rim],.23,.062,copper,bulb(gold,.62*lamps),COPPER)
   p.strip([(a,b,c+.054) for a,b,c in rim],.234,.13,slate,bulb(gold,2.8*lamps),CERAMIC)
   for a,b in zip(v,v[1:]):
    p.q(pt(a,.56,-.13),pt(b,.56,-.13),pt(b,1,-.15),pt(a,1,-.15),0x5B2612,bulb(gold,.072*lamps),WOOD)
   if h==0:
    for corner in (-1,1):
     edge=[pt(corner,k,.105) for k in np.linspace(0,1,13)]
     p.strip(edge,.206,.233,slate,bulb(gold,1.18*lamps),CERAMIC)
     X,Y,Z=edge[-1]
     p.strip([(X,Y,Z),(X+.178*corner,Y+s*.204,Z+.11),(X+.261*corner,Y+s*.31,Z+.355*flare)],.143,.14,end,bulb(gold,1.02*lamps),CERAMIC)
     if dense and flare>.72:
      for k in [.785,.855,.922]:
       a,b,c=pt(corner,k,.3)
       p.revolve(a,b,[(c-.09,.112),(c+.086,.091),(c+.13,.06),(c+.2,.022)],slate,bulb(gold,.49*lamps),CERAMIC,6)
 if ridge>.4:
  p.block(x,y,z+rise+.04,ridge+.28,.41,.44,end,bulb(gold,.11*lamps),CERAMIC)
  p.block(x,y,z+rise+.256,ridge+.48,.51,.128,slate,bulb(gold,.44*lamps),CERAMIC)
  for s in (-1,1):
   A=x+s*hi;H=z+rise
   p.strip([(A-.44*s,y,H+.19),(A+s*.012,y,H+.345),(A+s*.23,y,H+.57),(A+s*.285,y,H+.90*flare)],.31,.24,slate,bulb(gold,.68*lamps),CERAMIC)
   p.revolve(A,y,[(H+.116,.245),(H+.42,.318),(H+.56,.129),(H+.69,.06)],copper,bulb(gold,.55*lamps),COPPER,9)
 else:
  p.revolve(x,y,[(z+rise-.03,.258),(z+rise+.18,.26),(z+rise+.3,.135),(z+rise+.475,.189),(z+rise+.619,.084),(z+rise+.909,.054),(z+rise+1,.001)],copper,bulb(gold,.92*lamps),COPPER,12)
def lantern(p,a,b,c,s=1):
 p.pipe((a,b,c+.23*s),(a,b,c+.515*s),.018*s,0x382011,N=5)
 p.revolve(a,b,[(c+s*z,r*s) for z,r in [(-.267,.102),(-.221,.152),(-.147,.225),(0,.26),(.147,.225),(.221,.152),(.267,.102)]],0xDC260F,(3.8,.079,.012),WOOD,12)
 for sign in (-1,1):p.revolve(a,b,[(c+s*sign*.24,s*.139),(c+s*sign*.3,s*.126)],copper,(.76,.29,.049),COPPER,9)
 p.pipe((a,b,c-.295*s),(a,b,c-.568*s),.028*s,0xC77C0B,(.57,.18,.002),WOOD,N=5,r2=.051*s)
