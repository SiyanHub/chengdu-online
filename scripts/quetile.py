"""Curved sweeping eaves designed from the Queqiao elevations.
A roof can be a hipped skirt, a complete hipped roof, or hip-and-gable.
Every verge, barrel course and upturned terminal is independent geometry.
"""
from queplot import *

def wing(p,x,y,z,w,d,rise,ridge=None,flare=1.,cut=.0,gable=.0,a=0,
         skirt=False,glow=1.,density=1.,signs=(-1,1),ornament=True):
 # z is the eave. t increases from ridge to gutter; the inside can be
 # cut out for the next storey. Lengths are in metres.
 U=w*.5;V=d*.5
 Hi=max(.3,U-V*.715) if ridge is None else ridge*.5
 C=cos(a);S=sin(a)
 def at(u,v,h):return (x+u*C-v*S,y+u*S+v*C,z+h)
 def span(t):return Hi+(U-Hi)*max(0,(t-gable)/(1.-gable))
 def riseAt(t):return rise*(1.-t)**1.63
 def wingAt(t):return flare*(.122+.841*t**3.86)
 def corner(t):return riseAt(t)+wingAt(t)
 def pt(i,s,q,t,h=0):
  # Match the two sides exactly along each diagonal. Confine the curl to
  # the outer few metres even along a 37 m arcade.
  B=span(t);D=V*t
  if i==0:
   f=abs(q)**max(5,B/ .768)
   return at(B*q,D*s,riseAt(t)+f*wingAt(t)+h)
  f=abs(q)**max(4,D/.795)
  return at(B*s,D*q,riseAt(t)+f*wingAt(t)+h)
 tint=bulb(HONEY,.043*glow)
 muted=bulb(HONEY,.138*glow)
 edge=bulb((1.,.602,.182),4.012*glow)
 crest=bulb((1.,.586,.21),2.698*glow)
 def ridge_tip(X,Y,Z,d1,d2,h,r):
  points=[(X+u*d1*r,Y+u*d2*r,Z+h*v)for u,v in ((-.17,-.033),(.084,.024),(.23,.114),(.342,.251),(.414,.438),(.433,.609))]
  for n,(A,B) in enumerate(zip(points,points[1:])):
   p.pipe(A,B,.11-.016*n,CAP,bulb(HONEY,.387*glow),CERAMIC,7,.096-.017*n,False)
   p.pipe((A[0],A[1],A[2]+.098-.014*n),(B[0],B[1],B[2]+.083-.014*n),.022,OCHRE,crest,LED,5,None,False)
  if ornament:
   for n in range(2):
    b=.38+n*.353
    v=Z-.138*n-.025
    a1=X-b*d1*r;b1=Y-b*d2*r
    p.revolve(a1,b1,[(v-.134,.096),(v+.046,.101),(v+.129,.072),(v+.17,.086),(v+.241,.024)],CAP,muted,CERAMIC,8)
    p.ellipsoid(a1+.061*d1,b1+.061*d2,v+.172,.083,.064,.053,0x707477,crest,CERAMIC,6,4)
 for i in range(1 if skirt else 2):
  tmin=cut if not i else max(cut,gable,.001)
  for s in signs if i==0 else (-1,1):
   def point(q,t,h=0):return pt(i,s,q,t,h)
   size=w if not i else d
   n=max(12,2*round(size/1.13))
   us=np.linspace(-1,1,n+1)
   ts=np.array(sorted(set(np.linspace(tmin,1,max(6,round((1.-tmin)*11)+1)).tolist()+([gable] if gable>tmin else []))))
   for j,t in enumerate(ts[:-1]):
    t1=ts[j+1]
    p.loft([[point(q,v) for q in us]for v in (t,t1)],TILE,bulb(HONEY,(.03+.093*t1**6)*glow),CERAMIC,True)
    if t1>.68 or cut:
     p.loft([[point(q,v,-.147) for q in us]for v in (t,t1)],0x502219,muted,WOOD,True)
   nlines=max(12,round(size/.239*density))
   for j in range(nlines):
    q=(j+.5)*2/nlines-1
    c=scaled(CAP,(.94,.96,1.004,.865,.998)[j%5])
    for t,u in zip(ts,ts[1:]):
     if i and t<.095:continue
     # Conical run-out on the short side of hips.
     k=.057/(V if i else U)
     p.q(point(q-k,t,.007),point(q-k,u,.007),point(q,u,.066),point(q,t,.066),c,tint,CERAMIC)
     p.q(point(q,t,.066),point(q,u,.066),point(q+k,u,.007),point(q+k,t,.007),0x394147,tint,CERAMIC)
    A,B=point(q,1.,-.052),point(q,.988,-.052)
    p.pipe(B,A,.075,0x71787A,tint,CERAMIC,6,caps=True)
    if j%2==1:
     for t,u in ((.71,.879),(.879,1.)):
      p.beam(point(q,t,-.188),point(q,u,-.188),.11,.125,PRETTY,muted,WOOD)
   for h,wd,th,m,c,j in ((-.232,.216,.098,WOOD,PRETTY,muted),(-.102,.248,.173,WOOD,0x692019,muted),(.012,.242,.122,CERAMIC,0x4C5458,tint),(-.193,.253,.035,LED,OCHRE,edge)):
    p.strip([point(q,1,h) for q in us],wd,th,c,j,m)
   if cut:
    p.loft([[point(q,tmin,h) for q in us]for h in (0,-.17)],FIR,tint,WOOD,True)
   if i:continue
   for sign in (-1.,1.):
    edgeTs=sorted(set(ts.tolist()+np.linspace(tmin,1.,13).tolist()))
    P=[point(sign,k,.132)for k in edgeTs]
    p.strip(P,.184,.209,CAP,bulb(HONEY,.35*glow),CERAMIC)
    p.strip(np.asarray(P)+[0,0,.122],.051,.047,OCHRE,crest,LED)
    ridge_tip(*P[-1],sign*C-s*S,s*C+sign*S,flare,.698)
    if skirt:
     p.loft([[point(sign,t,h)for t in ts]for h in (-.235,0.)],PRETTY,muted,WOOD)
 if not cut:
  # Raised ridge and sculpted chiwen. The upper gable contains the white panel.
  p.block(*at(0,0,rise+.057),Hi*2+.112,.373,.274,0x434A50,muted,CERAMIC,a)
  p.block(*at(0,0,rise+.211),Hi*2+.194,.422,.085,0x6A7277,muted,CERAMIC,a)
  p.block(*at(0,0,rise+.265),Hi*2+.206,.066,.05,OCHRE,crest,LED,a)
  for s in (-1,1):
   ridge_tip(*at(s*Hi,0,rise+.23),s*C,s*S,flare*.853,.891)
   if gable:
    A=s*(Hi-.144);b=riseAt(gable)-.168
    pts=np.linspace(-gable,gable,21)
    eaves=[at(A,V*t,riseAt(abs(t))-.036)for t in pts]
    p.loft([eaves,[at(A,V*t,b)for t in pts]],CHALK,bulb(HONEY,.162*glow),STONE)
    p.strip(eaves,.113,.136,PRETTY,muted,WOOD)
    p.block(*at(A,0,b+.145),.156,gable*d+.025,.117,PINE,muted,WOOD,a)
    p.beam(at(A,0,b),at(A,0,rise-.03),.098,.097,PRETTY,muted,WOOD)
    for g in (-1,1):
     p.line([at(A,V*gable*.61*g,b+.15),at(A,.061*g,b+.229),at(A,.002*g,rise-.123)],.035,BRONZE,muted,WOOD,5)
