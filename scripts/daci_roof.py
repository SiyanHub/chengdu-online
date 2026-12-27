"""Layered tiled roofs, end walls and carved beamwork in the Daci courtyards."""
from daci_base import *
from kuan_roof import ridge as plain_ridge

def ridge_tip(p,f,x,z,s,small=False):
 # Upturned, fish-tail end with a layered glazed fin.
 scale=.621 if small else 1.
 def xyz(u,v,h):return f.xyz(x+s*u*scale,v*scale,z+h*scale)
 met=0x817256
 line=[(-1.084,.073),(-.665,.163),(-.258,.422),(.015,.681),(.209,1.13),(.107,.791),(-.157,.772),(-.354,.686),(-.496,.293)]
 for i in (-1,1):
  q=Polygon([(x+s*u*scale,z+h*scale)for u,h in line]).buffer(0)
  f.curve(q,.115*i*scale,.038*i*scale,0x506462,CERAMIC)
  for j in range(4):
   u=-.641+.171*j;h=.199+.087*j
   p.beam(xyz(u,.174*i,h),xyz(u+.149,.166*i,h+.254),.046,.061,0xb4955c,m=COPPER)
  ring(f,x-s*.261*scale,i*.179*scale,z+.578*scale,.121*scale,.041*scale,0xc4a16d,COPPER,n=9)
 p.strip([xyz(u,0,h)for u,h in line[:5]],.275*scale,.131*scale,met,m=CERAMIC)

def hall_roof(p,x,y,w,d,a,low,high,hip=0.,upper=True,bold=True):
 """Curved eaves around a straight ridge. Lower hipped corners lead to
 a short gable on the main halls. hip=0 retains the mapped gabled roof."""
 f=Face.axis(p,x,y,w,a)
 A=w/2;D=d/2;rise=high-low
 cut=.585 if upper else 1.
 lift=min(1.233 if bold else .769,rise*.485,.092*A)
 tw=.169 if bold else .116
 def xyz(u,v,h):return f.xyz(u,-v,h)
 def lift_z(u,t):
  return low+rise*(.537*t+.463*t*t)+lift*abs(u)**5*(1-t)**1.54
 def width(t):return A-hip*min(1,t/cut)
 def pt(u,t,side,h=0.):return xyz(width(t)*u,side*D*(1.-t),lift_z(u,t)+h)
 levels=[0.,.17,.352,cut,.768,1.] if cut<1 else [0.,.263,.584,.781,1.]
 panels=np.linspace(-1,1,13)
 for side in (-1,1):
  # A continuous tile mantle, soffit and exposed frontal fascia.
  rows=[[pt(u,t,side)for u in panels]for t in levels]
  p.loft(rows,0x414949,BLANK,CLAY,smooth=True)
  p.loft([[pt(u,t,side,-tw)for u in panels]for t in levels],0x523528,BLANK,WOOD,True)
  p.loft([rows[0],[pt(u,0,side,-tw)for u in panels]],0x262f31,BLANK,CERAMIC,True)
  # Narrow raised barrel tiles including the rounded visible ends.
  n=round(w/(.294 if bold else .363))
  for j in range(n):
   u=(j+.5)/n*2-1
   h=.101/A if bold else .112/A
   c=0x536061 if j%3 else 0x5f6868
   p.loft([[pt(u-h,t,side,.028),pt(u+h,t,side,.028)]for t in levels],c,BLANK,CLAY,True)
   p.q(pt(u-h,0,side,.029),pt(u+h,0,side,.029),pt(u+h,0,side,-tw+.034),pt(u-h,0,side,-tw+.034),0x69706a,BLANK,CERAMIC)
   if j%2==1:
    p.q(pt(u-h,0,side,-tw-.024),pt(u+h,0,side,-tw-.024),pt(u+h,.129,side,-tw-.038),pt(u-h,.129,side,-tw-.038),0x895b30,BLANK,WOOD)
  for sign in (-1,1):
   seam=[pt(sign,t,side,.097)for t in levels]
   p.strip(seam,.275,.237,0x353e40,m=CERAMIC)
   p.strip([pt(sign,t,side,.245)for t in levels],.107,.087,0x948363,m=CERAMIC)
   p.beam(pt(sign,0,side,.227),pt(sign*1.018,-.047,side,.595),.221,.144,0x5c716a,m=CERAMIC)
   # Small abstract finials placed along the eave in diminishing scale.
   if bold:
    for t in (.096,.166,.227):
     ax,ay,az=pt(sign,t,side,.233)
     p.revolve(ax,ay,[(az,.106),(az+.079,.117),(az+.196,.072),(az+.291,.107),(az+.364,.037)],0x807a60,BLANK,CERAMIC,N=6,caps=False)
 for sign in (-1,1):
  # Side shoulder between the two upturned corner ridges.
  end=[t for t in levels if t<=cut]
  if hip:
   rows=[]
   for t in end:
    rows.append([xyz(sign*width(t),q*D*(1-t),lift_z(q,t))for q in panels])
   p.loft(rows,0x465152,BLANK,CLAY,True)
   p.loft([[ (u,v,h-tw)for u,v,h in row]for row in rows],0x64382b,BLANK,WOOD,True)
   p.loft([rows[0],[(u,v,h-tw)for u,v,h in rows[0]]],RIM,BLANK,CERAMIC,True)
   if cut<1:
    p.strip(rows[-1],.143,.178,TILE,m=CERAMIC)
  if (hip and cut<1)or not hip:
   # Vertical timber gable above each side shoulder.
   top=[t for t in levels if t>=cut]if hip else levels
   bottom=lift_z(0,cut)-.009 if hip else low-.242
   for side in (-1,1):
    for s,t in zip(top,top[1:]):
     p.q(pt(sign,s,side),pt(sign,t,side),
        xyz(sign*width(t),side*D*(1-t),bottom),xyz(sign*width(s),side*D*(1-s),bottom),0x9f7044,BLANK,WOOD)
   for j in range(-4,5):
    t=1-abs(j)*(.093 if hip else .178)
    p.beam(xyz(sign*width(t),j*D*(.093 if hip else .178),bottom),
      xyz(sign*width(t),j*D*(.093 if hip else .178),lift_z(sign,t)),.131,.123,0x632f20,m=WOOD)
 # Glazed ridge, bronze cap and sculpted termini.
 A1=width(1.)
 f.box(0,0,high+.139,A1*2+.21,.483,.347,0x414c48,BRICK)
 f.box(0,0,high+.374,A1*2+.364,.281,.154,0x686957,CERAMIC)
 for sign in (-1,1):ridge_tip(p,f,sign*A1,high+.273,sign,not bold)
 if bold:
  p.revolve(x,y,[(high+.416,.387),(high+.652,.306),(high+.771,.173),(high+1.025,.268),(high+1.31,.062)],0xa9935f,BLANK,COPPER,N=9)
 return high+(1.46 if bold else 1.083)

def spanning(f,z,deep=False):
 # Coloured tie-beam with bands and small angled struts.
 f.strip(0,.141,z,f.w,.408,.479,0x315e56)
 for s in (-1,1):
  f.strip(0,.184,z+s*.203,f.w+.04,.366,.076,0xb78d4b)
  f.strip(0,.184,z+s*.117,f.w,.139,.038,0xa85d34)
 if not deep:return
 n=max(2,int(f.w/1.232))
 for j in range(n):
  x=f.w*((j+.5)/n-.5)
  for s in (-1,1):
   f.blade(x-.293,z,x,z+.098*s,.02,.195,GOLD)
   f.blade(x+.293,z,x,z+.098*s,.02,.195,GOLD)
  f.panel(x,.197,z,.071,.054,GOLD)

def corbel(f,u,z,scale=1.,ornate=True):
 p=f.p
 for k in range(3 if ornate else 2):
  s=k*scale
  off=.094+.165*s
  h=z+scale*(.13+.197*k)
  c=(0x82402c,0x1e5148,0x8a4030)[k]
  w=scale*(.437+.333*k)
  f.box(u,off,h,w,.314+.152*s,.15*scale,c)
  f.panel(u,off+.159+.076*s,h,w*.945,.036*scale,BRASS)
  if ornate:
   for sign in (-1,1):
    f.box(u+sign*w*.327,off+.166,h+.089*scale,.167*scale,.496+.18*s,.121*scale,0x663628 if k%2 else 0x365b4f)
    f.blade(u,h-.073*scale,u+.459*w*sign,h+.097*scale,.052*scale,off+.345+.092*s,0xc38d4d)
 if ornate:
  f.box(u,.438,z+.623*scale,.244,1.251,.141*scale,0x594234)
  f.box(u,.864,z+.676*scale,.534,.241,.14*scale,0x98704a)

def pillar(p,x,y,z,h,r=.248,c=DAN,n=10):
 # Limestone shoe, slightly tapered painted wood column and a bronze neck.
 p.revolve(x,y,[(z-.111,r*1.638),(z+.11,r*1.603),(z+.162,r*1.733),(z+.229,r*1.569),(z+.377,r*1.177)],
   0x898478,BLANK,STONE,N=n,caps=False)
 p.revolve(x,y,[(z+.341,r),(z+h-.093,r*.883)],c,BLANK,WOOD,N=n,caps=False)
 for t in (.407,h-.285):
  p.revolve(x,y,[(z+t,r*1.077),(z+t+.097,r*1.065)],0xb4864a,BLANK,COPPER,N=n,caps=False)
 p.block(x,y,z+h-.093,r*2.489,r*2.388,.24,0x662a1d,m=WOOD)
