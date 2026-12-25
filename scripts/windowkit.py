"""Space-efficient projecting home windows, lintels, screens, shades and sills.
A wall runs left to right as seen from outside. z is absolute in Place units.
"""
from sitework import *
from signs import letters
COIL=16;PANE=17;DOUBLE=18;TRIPLE=19;SECURE=20;FACE=21;CAP=22;GREEN=23;BOW=24;PATIO=25
WHITE_PLASTIC=0xE6E2D8; ALUM=0xB4B5AD;APRON=0xC58771;TILE=0xD6C7B9
def panel(p,a,b,c,d,col,lit,mat,x0=0.,x1=1.):
 if not hasattr(p,'panels'):p.panels=[]
 p.panels.append((len(p.v),x0,x1));p.q(a,b,c,d,col,lit,mat)
def glass_dye(rng):
 c=scaled(rng.choice((0x547178,0x728788,0x6C8691,0x43616D,0x415861,0x5F7176,0x5E7677,0x526877)),rng.uniform(.764,1.072))
 k=rng.random()
 mix=rng.choice(PALETTE)
 if k<.3:t=bulb(mix,rng.uniform(.152,.74))
 elif k<.41:t=bulb(mix,rng.uniform(.062,.196))
 else:t=bulb((.149,.203,.28),rng.uniform(.026,.119))
 return c,t
class Side:
 def __init__(self,p,a,b,rng):
  self.p=p;self.x,self.y=a;u=b[0]-a[0];v=b[1]-a[1];self.L=hypot(u,v)
  self.u=u/self.L;self.v=v/self.L
  self.angle=atan2(v,u);self.rng=rng
 def pt(self,s,t,z=0):return (self.x+self.u*s+self.v*t,self.y+self.v*s-self.u*t,z)
 def box(self,s,t,z,w,d,h,col,lit=BLANK,m=STONE):
  self.p.block(*self.pt(s,t,z),w,d,h,col,lit,m,self.angle)
 def front(self,x,t,z,w,h,col,lit=BLANK,m=STONE,film=False):
  a=x-w/2;b=x+w/2;u=z-h/2;v=z+h/2
  geom=(self.pt(a,t,u),self.pt(b,t,u),self.pt(b,t,v),self.pt(a,t,v))
  if film:panel(self.p,*geom,col,lit,m)
  else:self.p.q(*geom,col,lit,m)
 def slab(self,s,t,z,w,d,h,col,lit=BLANK,m=STONE,top=True,bottom=True,back=False):
  """Slab with faces omitted where fully embedded in wall or other structure."""
  a=s-w*.5;b=s+w*.5;u=z-h*.5;v=z+h*.5
  pt=self.pt;q=self.p.q
  A,B,C,D=(pt(a,t,u),pt(b,t,u),pt(b,t,v),pt(a,t,v))
  E,F,G,H=(pt(a,t-d,u),pt(b,t-d,u),pt(b,t-d,v),pt(a,t-d,v))
  q(A,B,C,D,col,lit,m);q(E,A,D,H,scaled(col,.951),lit,m);q(B,F,G,C,col,lit,m)
  if top:q(D,C,G,H,scaled(col,.967),lit,m)
  if bottom:q(E,F,B,A,scaled(col,.76),lit,m)
  if back:q(F,E,H,G,col,lit,m)
 def awning(self,x,t,z,w,depth,color):
  a=x-w*.5;b=x+w*.5;pt=self.pt
  self.p.q(pt(a,t,z),pt(a,t+depth,z-.206),pt(b,t+depth,z-.206),pt(b,t,z),color,BLANK,4)
  self.front(x,t+depth,z-.285,w,.16,scaled(color,.91))
  for s in [a+.065,b-.065]:
   self.p.beam(pt(s,t,z-.47),pt(s,t+depth-.085,z-.218),.038,.03,0x726F69,m=METAL)
 def boxwindow(self,x,z,w,h=1.82,d=.29,m=DOUBLE,rail=False):
  pt=self.pt;r=self.rng
  # reveal, overhanging drip cap, ceramic sill and slim aluminum frame
  c,lit=glass_dye(r)
  self.front(x,.012,z,w+.147,h+.221,0x6F6D68)
  if d>.18:
   for side in [-1,1]:
    q=x+side*.5*w;u=z-h*.5;v=z+h*.5
    panel(self.p,pt(q,.006,u),pt(q,d,u),pt(q,d,v),pt(q,.006,v),scaled(c,.79),bulb(lit,.557),PANE)
  self.front(x,d,z,w,h,c,lit,m,True)
  self.slab(x,d+.074,z-h*.5-.068,w+.19,d+.11,.136,0xD1CEC3)
  if d>.19:self.slab(x,d+.084,z+h*.5+.087,w+.215,d+.118,.174,0xD6D3CA)
  if rail:
   self.front(x,d+.101,z-h*.194,w,h*.529,0x92999A,m=SECURE,film=True)
  if 13<z<25 and r.random()<.047 and not rail:
   self.awning(x,.02,z+h*.5+.163,w+.254,.795,r.choice([0x657576,0x636B79,0x987159]))
 def ac(self,x,z,w=.826,t=.044,d=.393,sill=True):
  h=w*.692;c=scaled(self.rng.choice((0xCFCCC3,0xD2D3CC,0xE1DAC5,0xB2B2A7)),self.rng.uniform(.93,1.043))
  if sill:self.slab(x,t+d+.058,z-.059,w+.124,d+t+.089,.124,0x8C8C80)
  self.slab(x,t+d,z+h*.5,w,d,h,c,m=METAL)
  self.front(x,t+d+.009,z+h*.5,.975*w,.962*h,c,m=COIL,film=True)
 def downpipe(self,q,H,z=-.16,d=.18):
  self.box(q,d,(z+H)/2,.112,.115,H-z,0xA9A299,m=METAL)
  self.front(q,d+.064,(z+H)/2,.055,H-z,0xD0CCC0,m=METAL)
 def bow(self,x,z,w,h=2.01,d=.923,apron=APRON,col=WHITE_PLASTIC,fd=3.05,openbal=False):
  # A bay with curved head and overhanging base band, five glazing lights.
  pt=self.pt;rng=self.rng;p=self.p
  arc=[(x+u*w/2,d*(1.-.71*u*u)) for u in (-1.,-.661,-.239,.239,.661,1.)]
  pts=[(x-w/2,-.038)]+arc+[(x+w/2,-.038)]
  a=z-h*.5;b=z+h*.5;low=z+h/2-fd
  c,lit=glass_dye(rng)
  for i,(A,B) in enumerate(zip(pts,pts[1:])):
   u,v=A;m,n=B
   color=scaled(c,rng.uniform(.914,1.036))
   if openbal:
    panel(p,pt(u,v,a),pt(m,n,a),pt(m,n,a+.586),pt(u,v,a+.586),0xAEADA6,BLANK,SECURE)
   else:panel(p,pt(u,v,a),pt(m,n,a),pt(m,n,b),pt(u,v,b),color,lit,BOW)
   # pink apron plus top and bottom cream edges
   for mn,mx,o,colour in [(low,low+.173,.018,col),(low+.173,a-.156,.0,apron),(a-.156,a,.025,col)]:
    p.q(pt(u,v+o,mn),pt(m,n+o,mn),pt(m,n+o,mx),pt(u,v+o,mx),colour,BLANK,FACE if o==0 else 0)
  # Every unit has a solid floor and head, closing the outward projection.
  for h0 in (a,b):
   for k in range(1,len(pts)-1):p.tri(pt(*pts[0],h0),pt(*pts[k],h0),pt(*pts[k+1],h0),0xB1ABA2)
  if openbal:
   self.front(x,.016,z,w-.19,h*.953,c,lit,TRIPLE,True)
   for q in [-1,1]:self.box(x+q*(w*.5-.053),d*.15,z,.11,d*.362,h,col)
   outline=[pt(u,v,a+.594) for u,v in pts]
   p.strip(outline,.048,.047,0x6E7574,m=METAL)
   if rng.random()<.693:
    self.box(x+.23,d*.627,a+.204,.881,.268,.37,0x965E43)
    p.ellipsoid(*pt(x+.212,d*.624,a+.417),.37,.38,.325,0x467246,m=FOLIAGE,N=6,K=3)
  return pts
 def door(self,x,grade,title=None,wide=False):
  p=self.p;d=2.34 if wide else 1.74;r=self.rng
  w=3.82 if wide else 2.82
  stone=0x967661 if wide else 0x9F8274
  self.front(x,.079,grade+1.195,w+.306,2.396,0x67544A,m=STONE)
  for side in [-1,1]:
   self.slab(x+side*(w*.5-.091),d-.212,grade+1.317,.31,.328,2.691,stone,m=MARBLE,back=True)
   self.slab(x+side*(w*.5-.091),d-.181,grade+.379,.39,.408,.8,0x74635D,m=MARBLE,back=True)
   self.front(x+side*.508,.086,grade+1.211,.983,2.275,0x304548,bulb(AMBER,.068),PANE,True)
   self.box(x+side*.127,.145,grade+1.115,.045,.083,.669,0xC7BEB2,m=METAL)
  self.slab(x,d+.101,grade+2.648,w+.439,d+.19,.247,0xCCA092,m=MARBLE)
  self.slab(x,d+.183,grade+2.825,w+.579,d+.302,.13,0xE6DDD2)
  self.front(x,d+.111,grade+2.649,w*.476,.242,0x57382C,m=METAL)
  if title:
   letters(p,title,*self.pt(x,d+.129,grade+2.65),min(.976,.222*len(title)),.166,0xE3C6A3,bulb(AMBER,.41),METAL,a=self.angle,thick=.027,tol=.008)
  self.p.luminaire(*self.pt(x,d*.891,grade+2.49),6.2,.298,0)
  self.box(x,d*.5,grade+2.49,.9,.199,.083,0xFCE9C7,bulb(AMBER,1.83),LED)
  for i in range(3):
   self.slab(x,d+.491-.227*i,grade-.094+.101*i,w+.43-.1*i,d+.553-.226*i,.113,0xA49E96)
