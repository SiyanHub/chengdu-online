"""Gate houses, vertical street markers and corridor ornament."""
from kuan_detail import *
def bracket(f,u,z,depth=.73,wood=PINE):
 for d,h,w,c in ((.27,.15,.157,wood),(.43,.135,.189,CHESTNUT),(.562,.099,.141,0x99603a)):
  f.box(u,d*.488,z+d*.79,w,d,h,c)
 f.box(u,depth*.681,z+.564,.451,.27,.09,wood)
 for sign in (-1,1):f.blade(u,z+.211,u+.311*sign,z+.555,.06,depth*.667,wood)

def crest(f,z,w,text=None,style=0,tilt=False):
 # Freestanding stepped grey-brick parapet. A second return conceals the
 # street-facing upper edge of the brick screen, without bridging the lane.
 half=w*.5
 for i,(span,h)in enumerate(((w,.291),(w*.871,.23),(w*.677,.269),(w*.538,.091))):
  f.box(0,0,z+h*.5,span,.443,h,0x747775,BRICK)
  f.box(0,.01,z+h-.02,span+.214,.571,.075,0x464b48,CLAY)
  z+=h
 f.box(0,.021,z+.057,w*.578,.389,.091,0x565e5d,STONE)

def portal(f,z,h,num,tag=None,style=0):
 # Slender wooden supports at either side of a real traversable threshold.
 w=f.w;p=f.p;wide=w+.985
 wood=(0x743a26,0x5e3422,0x583925,0x462c20)[style%4]
 lime=(0xb0a694 if style%2 else 0x9d9b90)
 arch=style in (2,6) or num in (235,241)
 for m in (-1,1):
  u=m*(w*.5+.182)
  f.box(u,.134,z+h*.5,.373,.571,h+.067,0x6e7272 if arch else 0x797974,BRICK)
  f.box(u,.188,z+.223,.562,.629,.634,0x858681,STONE)
  f.box(u,.184,z+.534,.532,.642,.117,lime,STONE)
  f.box(u,.223,z+h-.038,.593,.671,.156,0x996c41 if not arch else LIGHT,STONE)
  if arch:
   f.box(u,.432,z+h*.506,.136,.067,h-.93,0x92918b,STONE)
   for q in (0,1,2):
    f.box(u,.17,z+h-.291+q*.078,.41+.086*q,.621+q*.04,.078,lime,STONE)
  else:
   p.pipe(f.xyz(u,.323,z+.474),f.xyz(u,.323,z+h-.037),.125,wood,BLANK,WOOD,N=8,r2=.112,caps=False)
   if style%3==0 or tag:
    f.panel(u,.448,z+1.554,.186,1.685,0xab3021,WOOD)
    for idx in range(7):
     # Brass fastening studs on a lacquered door jamb.
     f.panel(u+.061*m,.456,z+.832+idx*.243,.021,.021,GOLD,METAL)
   bracket(f,u,z+h-.474)
  # Open folded panels against inside returns.
  f.box(m*(w*.5-.074),-.657,z+h*.477,.122,1.092,h*.949,wood)
  for i in (.175,.78):
   f.box(m*(w*.5-.112),-.666,z+i*h,.114,1.144,.106,0x523125)
 f.box(0,.122,z+h+.088,w+.911,.686,.273,0x565754 if arch else wood,STONE if arch else WOOD)
 f.box(0,.16,z+h+.397,w+.746,.471,.44,0x838682 if arch else scaled(wood,1.182),BRICK if arch else WOOD)
 f.box(0,.135,z+h+.622,w+1.14,.781,.163,0x414947 if arch else PINE,STONE if arch else WOOD)
 f.box(0,.21,z+h+.567,w+1.021,.722,.06,0xa3977d)
 for j in np.linspace(-w*.449,w*.449,6):
  f.box(j,.431,z+h+.121,.099,.19,.129,BRASS if style%3==0 else 0x946143,COPPER)
 if tag:
  # The wood apron projects past the lintel. Keep the tablet in front
  # of both, readable even from a 1.64 m walking camera.
  plate(f,tag,z+h+.271,min(2.27,w*.841,.497*len(tag)+.646),.506,.864,0x282624 if num!=223 else 0x562f23,lit=.441 if num!=223 else .776)
  for j in (-1,1):
   f.box(w*.259*j,.653,z+h+.289,.127,.465,.081,0x5e422d)
 else:
  f.panel(0,.433,z+h+.418,w*.913,.254,0x373631 if arch else 0x653e2c)
  for i in range(7):
   x=(i-3)*w*.12
   for j in (-1,1):
    f.blade(x-.094,z+h+.419,x,z+h+.42+j*.09,.025,.456,0x9a8060)
    f.blade(x+.094,z+h+.419,x,z+h+.42+j*.09,.025,.456,0x9a8060)
 if arch:
  for q in (1,-1):
   for k in range(3):
    f.box(q*(w*.389+.196*k),.158,z+h+.745-.095*k,.128,.555,.248,RIM,STONE)
  f.p.beam(f.xyz(-w*.5-.448,.504,z+h+.689),f.xyz(0,.504,z+h+1.158),.173,.174,0x6b6c67,m=BRICK)
  f.p.beam(f.xyz(w*.5+.448,.504,z+h+.689),f.xyz(0,.504,z+h+1.158),.173,.174,0x6b6c67,m=BRICK)
 else:
  ribbed(f,z+h+1.047,-.25,1.02,.363,TILE,.218,width=w+1.442)
  f.box(0,-.191,z+h+1.091,w+1.39,.271,.154,RIM,CERAMIC)
  f.box(0,.686,z+h+.443,w+1.197,.143,.119,wood)
 for j in (-1,1):
  u=(w*.5+.487)*j
  f.box(u,.496,z+h+.28,.083,1.059,.077,0x453933)
  bright=0 if style%4!=3 else 2
  radius=.257 if tag else .216
  lantern(p,*f.xy(u,.877),z+h-.272,radius,1.,bright,.56-radius*(1.23 if bright==0 else 1.56))
 f.box(0,.024,z+.033,w,.228,.081,0xb5ad9a,STONE)
 p.luminaire(*f.xy(0,.981),z+.037,3.258,.338,0)

def gate_screen(f,z,h=4.51):
 f.box(0,0,z+h*.5-.193,f.w,.515,h+.387,0x858784,BRICK)
 f.box(0,0,z+.324,f.w+.116,.679,.738,0x535b5f,STONE)
 f.box(0,0,z+.697,f.w+.165,.731,.106,0x969588,STONE)
 for sign in (-1,1):
  f.box(sign*(f.w*.5-.206),.038,z+h*.527,.349,.677,h-.039,0x6d7371,BRICK)
  f.box(sign*(f.w*.5-.206),.038,z+h-.095,.463,.79,.146,0x454b4d,CERAMIC)
 f.box(0,0,z+h-.168,f.w+.172,.762,.165,0x96958b,STONE)
 f.box(0,.035,z+h-.029,f.w+.312,.831,.093,0x454b4d,CERAMIC)
 crest(f,z+h,f.w*.917)

def alley_title(f,z,txt,latin,direction=0,bright=False):
 # Gold vertical lettering on one side of the street instead of an
 # unsupported decorative arch across a mapped public footpath.
 e=.65 if bright else .347
 w=1.261;v=.374
 f.box(0,v-.052,z+2.694,w,.096,3.805,0x303737,STONE)
 for i in (-1,1):
  f.panel(i*(w*.5-.061),v+.005,z+2.694,.02,3.671,0x90704a,METAL)
  f.panel(0,v+.008,z+2.694+1.833*i,w-.121,.02,0x90704a,METAL)
 for j,t in enumerate(txt):
  f.print(t,0,v+.023,z+3.931-.916*j,.737,.724,0xe9c685,bulb(TEA,e),790,.019,tol=.0049)
 f.print(latin,0,v+.03,z+1.479,.985,.114,0xeed095,bulb(TEA,e*.79),style='sans',weight=730)
 if direction:
  f.panel(0,v+.029,z+1.198,.594,.042,GOLD,METAL)
  for m in (-1,1):f.blade(.295*direction,z+1.198,.14*direction,z+1.198+m*.107,.041,v+.031,GOLD,METAL)
 f.box(0,.417,z+4.62,1.273,.463,.094,WALNUT)
 f.box(0,.573,z+4.561,.96,.073,.029,SUN,LED,bulb(WARM,1.85))

def arcade(f,z,h=3.76,c=0x757a78):
 # Approximate the angled Kai Lu gate remembered for its round arch.
 p=f.p;w=f.w
 opening=1.414
 top=z+2.276
 portal_outline=[(-w/2,z-.24),(-w/2,z+h-.222),(-1.92,z+h-.07),(-1.78,z+h+.188)]
 upper=[(x,z+h+.188+.637*cos(x*pi/3.56))for x in np.linspace(-1.78,1.78,19)]
 crestline=upper+[(1.92,z+h-.07),(w/2,z+h-.222)]
 def hole(r):
  return Polygon([(-r,z-.39),(-r,top),*[(r*cos(a),top+r*sin(a))for a in np.linspace(pi,0,19)],(r,z-.39)])
 outside=Polygon([*portal_outline,*crestline,(w*.5,z-.24)])
 g=outside-hole(opening)
 f.curve(g,-.276,.506,c,BRICK)
 for idx,(r,m) in enumerate(((.147,0x989994),(.206,0x666b6a),(.322,0x96948a))):
  prev=(0,.147,.206)[idx]
  f.curve((hole(opening+r)-hole(opening+prev))&g,.229,.057+idx*.021,m,STONE)
 for idx in range(21):
  a=idx*pi/21;b=(idx+1)*pi/21-.012
  def xy(q,r):return (r*cos(q),top+r*sin(q))
  f.curve(Polygon([xy(a,1.575),xy(b,1.575),xy(b,1.735),xy(a,1.735)]),.312,.045,0x9b9b91 if idx%2 else 0x9a9588,STONE)
 for q in (-1,1):
  u=q*1.941
  for off,wid,col,h1 in ((.302,.341,0x929590,2.544),(.388,.187,0x777a77,2.311)):
   f.box(u,off,z+1.231,wid,.146,h1,col,STONE)
  f.box(u,.137,z+.32,.659,.868,.74,0x616761,STONE)
  f.box(u,.133,z+2.632,.746,.834,.137,0xa5a297,STONE)
  f.box(u,.118,z+2.791,.568,.773,.164,0x606764,STONE)
  lantern(p,*f.xy(u,.681),z+2.433,.169,1.04,0,.187)
 for a,b in zip(upper,upper[1:]):
  p.beam(f.xyz(a[0],0,a[1]),f.xyz(b[0],0,b[1]),.731,.127,0x5c625f,m=STONE)
 f.box(0,.236,z+h+.144,1.68,.238,.634,0xb3aa94,STONE)
 f.box(0,.36,z+h+.144,1.481,.063,.463,0x43433d,STONE)
 f.print('恺庐',0,.399,z+h+.142,.882,.373,0xd6c5a2,bulb(TEA,.119),760,.016)
 p.luminaire(*f.xy(0,.784),z+.078,2.807,.32,0)
