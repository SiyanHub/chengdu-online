"""Stone shore details, restrained bank planting and terracotta tree tubs.
No claim that individual boulders or trees are placed from a survey.
"""
from quearch import *
import random
def bonsai(p,x,y,z,rng,H=3.04):
 p.revolve(x,y,[(z,.422),(z+.064,.496),(z+.14,.472),(z+.648,.61),(z+.661,.656),(z+.749,.651)],0x73645A,bulb(WARM,.098),STONE,14)
 p.revolve(x,y,[(z+.726,.68),(z+.805,.674)],0xABA499,bulb(WARM,.135),STONE,14)
 p.revolve(x,y,[(z+.804,.591),(z+.821,.576)],0x493C2B,BLANK,STONE,14)
 F=0x635038
 def trunk(t):return x+sin(t*4)*.115,y+.141*cos(t*6),z+.806+(H-.97)*t
 m=[trunk(t)for t in np.linspace(0,1,7)]
 for i,(A,B)in enumerate(zip(m,m[1:])):p.pipe(A,B,.094-i*.011,F,BLANK,WOOD,7,r2=.083-i*.011)
 for i in range(12):
  t=.214+i*.069
  u,v,w=trunk(t)
  b=rng.uniform(0,.82)+i*2.4
  k=(1.21-.88*t)*rng.uniform(.674,.957)
  x1=u+cos(b)*k;y1=v+sin(b)*k
  p.pipe((u,v,w),(x1,y1,w+.162),.032,F,BLANK,WOOD,5,.016)
  c=scaled(0x345237,rng.uniform(.84,1.25))
  for j in range(3):
   p.ellipsoid(x1+rng.uniform(-.177,.177),y1+rng.uniform(-.16,.16),w+.203+.062*j,.341-.034*j,.263,.135,c,bulb((.36,.46,.071),.071),FOLIAGE,8,4)
def gravel(p,rng):
 # Height follows the same boundary-distance rule used by the flat shoal.
 shore=p.cut-p.water
 for g in sh.get_parts(shore):
  if g.area<.8:continue
  a,b,c,d=g.bounds
  line=g.intersection(p.cut.boundary)
  n=round(g.area*.812)
  for _ in range(n):
   x=rng.uniform(a,c);y=rng.uniform(b,d);pt=sh.Point(x,y)
   if not g.contains(pt):continue
   z=WATERZ+.029+min(.869,line.distance(pt)*.095)
   R=rng.uniform(.084,.25)
   k=.48*rng.random()+.181
   if abs(y)>8.9 and abs(x)>24.7 and rng.random()>.86:R=R*2.43
   if abs(y)<8.5 and abs(x)>30.:continue
   p.ellipsoid(x,y,z,R,R*rng.uniform(.669,1.267),R*k,scaled(rng.choice((0x8C7D69,0xACA89C,0x6C7167,0xB8B0A0)),rng.uniform(.866,1.052)),BLANK,STONE,6,4,False)
def bank(p):
 p.section('河滩 · 砾石、堤岸与桥头花台')
 rng=random.Random(31547)
 for side in (-1,1):
  for s in (-1,1):
   bonsai(p,38.767*side,s*4.287,DECK+.171,rng,3.315)
   bonsai(p,38.461*side,s*7.183,DECK+.171,rng,3.829)
 for b in range(-121,129,13):
  g=p.cut.intersection(sh.box(-210,b,160,b+13))
  if g.is_empty:continue
  x0,t0,x1,t1=g.bounds
  p.gdn.clear((x0+x1)*.5,(t0+t1)*.5,x1-x0+10.3,t1-t0+7.23)
 gravel(p,rng)
 # Site alternatives in the background are preserved. Keep the tow path and
 # the river clear. Restrict context planting to banks with sufficient space.
 bounds=sh.box(-122,-110,95,108)
 banks=p.cut.buffer(12.7,quad_segs=2)-p.cut.buffer(2.842,quad_segs=3)
 cuts=[sh.box(-118,-13.24,95,12.22)]
 for oid,g,rank,w,*_ in data('traffic/'+TID)[0]:
  if g.distance(sh.Point(*XY))>193:continue
  cuts.append(into(g,p).buffer(w*.5+1.74))
 for g,i,*_ in stock(TID)[0]:
  if g.distance(sh.Point(*XY))>185:continue
  cuts.append(into(g,p).buffer(1.581))
 strip=(banks&bounds)-sh.union_all(cuts)
 occupied=[]
 for g in sh.get_parts(strip):
  if g.area<10.:continue
  a,b,c,d=g.bounds
  for _ in range(int((d-b)*(c-a)/12)):
   x=rng.uniform(a,c);y=rng.uniform(b,d)
   if not g.contains(sh.Point(x,y)):continue
   v=rng.random()
   h= rng.uniform(3.7,8.269) if v>.41 else rng.uniform(1.212,2.318)
   if min([hypot(x-u,y-w)-r for u,w,r in occupied]+[20.])<h*.33+.861:continue
   k=.344*h
   if abs(y)<23 and abs(x)>25:h*=.758
   if x<0 and -55<y<-47:continue
   occupied.append((x,y,k))
   p.gdn.tree(x,y,h,k,rng.choice([0,1,0,1,1,2,0]))
 # Paved landing on the eastern embankment. Approach slopes have an independent handrail.
 land=sh.Polygon([(32.22,32.86),(39.,-5.),(31.,-28.),(41.5,-48.36),(67.38,-1.463),(63.56,21.7),(39.,40.)])
 pad=land-sh.union_all(cuts)-p.cut.buffer(2.324)
 drape(p,pad,.037,0xB3ADA3,bulb(WARM,.025),MARBLE)
 for s in (-1,1):
  for x in [42.,48.,54.,60.]:
   y=s*10.438
   if y<0:y-=1.71
   z=p.surface(x,y)
   p.block(x,y,z+.196,4.34,1.435,.448,0x938873,bulb(WARM,.077),STONE)
   p.block(x,y,z+.395,4.581,1.605,.184,LIME,bulb(WARM,.117),STONE)
   p.block(x,y,z+.518,4.286,1.347,.093,0x574D42,BLANK,STONE)
   for R in np.linspace(-1.823,1.823,9):
    p.ellipsoid(x+R,y,z+.77,.39,.571,.41,scaled(0x626C3B,rng.uniform(.887,1.145)),bulb((.811,.502,.234),.049),FOLIAGE,9,5)
