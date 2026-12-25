"""Small wooden, tile and masonry elements. Local reconstructions, no photographic textures."""
from kuan_base import *

def ribbed(f,z,a,b,d,c=TILE,curve=.17,rise=0.,width=0.,face=True):
 """Tiled porch skirt sloping from (a,z) to (b,z-d) in front of a wall."""
 p=f.p;A=.5*(width or f.w);t=f.xyz
 def height(x,y):return z-d*y+curve*(abs(x)/A)**6+.054*(y*y-y)+rise
 n=6 if curve else 1
 points=np.linspace(-A,A,n+1)
 for u0,u1 in zip(points,points[1:]):
  for u,v in ((0.,.58),(.58,1.)):
   def pt(x,y,off=0.):return t(x,a+y*(b-a),height(x,y)+off)
   p.q(pt(u0,u),pt(u1,u),pt(u1,v),pt(u0,v),c,BLANK,CLAY)
  p.q(pt(u0,1.),pt(u1,1.),pt(u1,1.,-.113),pt(u0,1.,-.113),RIM,BLANK,CERAMIC)
  if face:
   p.q(pt(u0,1.,-.113),pt(u1,1.,-.113),pt(u1,.0,-.113),pt(u0,.0,-.113),PINE,BLANK,WOOD)
  for j in (0,1):
   if (not j and u0==-A)or(j and u1==A):
    q=points[-1]if j else points[0]
    p.beam(pt(q,0.,.01),pt(q,1.,.01),.104,.155,RIM,m=CERAMIC)
 step=max(4,round(2*A/.231))
 for j in range(step):
  u=((j+.5)/step*2-1)*A;ww=min(.098,A/step)
  c1=0x646d6e if j%4 else 0x6d7677
  p.q(pt(u-ww,0.,.012),pt(u+ww,0.,.012),pt(u+ww,1.,.019),pt(u-ww,1.,.019),c1,BLANK,CLAY)
  if face:
   e=height(u,1.)
   f.panel(u,b+.011,e-.048,ww*1.7,.131,c1,CERAMIC)
   if j%2:f.panel(u,b-.043,e-.18,.082,.121,CHESTNUT,WOOD)

def lantern(p,x,y,z,r=.223,scale=1.,style=0,wire=0.,a=0.):
 # In daylight the silk is a solid colour. At night the source is the
 # warm internal light, attenuated at each cap and paper reinforcement.
 bright=style%3
 c=[0xb3261d,0xd37826,0xf0cd99][bright]
 H=[1.23,1.06,1.56][bright]*r*scale
 l=bulb([(1.,.106,.023),(1.,.341,.077),(1.,.615,.236)][bright],1.718)
 t=.54 if bright==2 else .352
 body=[(-1,t),(-.854,.693),(-.526,.94),(0.,1.),(.526,.94),(.854,.693),(1.,t)]
 if bright==2:body=[(-1,t),(-.87,.78),(-.64,.961),(.64,.961),(.87,.78),(1.,t)]
 detailed=r>.211 or (-62<x<3 and y>-20)or(-137<x<-111 and y>4)
 n=12 if detailed else 8
 start=len(p.v)
 p.revolve(x,y,[(z+h*H,r*k)for h,k in body],c,l,0,N=n,spin=a,caps=False)
 for j,(h,k) in enumerate(body):
  # Silk is darkest at the backing rings. Paint alternating facets subtly
  # brighter so the shade does not flatten under night illumination.
  for i in range(n+1):
   q=start+j*(n+1)+i
   level=(1.-.27*(h*h))*(1. if i%2 else .947)
   p.rgb[q]=scaled(c,level)
   p.lights[q]=(*bulb(l,level**3),0)
 if detailed:
  for i in range(0,n,2):
   alpha=a+2*pi*i/n
   ribbon=[]
   for h,k in body:
    ribbon.append([(x+r*(k+.012)*cos(alpha+s*.024),y+r*(k+.012)*sin(alpha+s*.024),z+h*H)for s in (-1,1)])
   p.loft(ribbon,(0x7d2118,0xa45d2e,0x8c643b)[bright],bulb(WARM,.129),WOOD,True)
 for sign in (-1,1):
  q=z+H*sign
  p.revolve(x,y,[(q-.032,r*(t+.085)),(q+.032,r*(t+.085))],WALNUT,BLANK,WOOD,N=8,caps=False)
  q=z+.849*sign*H
  edge=.831 if bright==2 else .746
  p.revolve(x,y,[(q-.011,r*edge),(q+.011,r*edge)],GOLD,bulb(WARM,.273),COPPER,N=n,caps=False,spin=a)
 if bright!=2:
  drop=z-H
  p.revolve(x,y,[(drop-r*.986,r*.113),(drop-r*.286,r*.057),(drop-r*.244,r*.112),(drop-.016,r*.064)],BRASS,bulb(WARM,.207),COPPER,N=5,caps=False)
  if detailed:
   for sign in (-1,1):
    p.pipe((x,y,drop-r*.24),(x+sign*r*.137,y,drop-r*.885),r*.019,SCARLET,bulb(WARM,.154),WOOD,N=4,r2=r*.044,caps=False)
 if wire>0:p.pipe((x,y,z+H),(x,y,z+H+wire),.011,INK,N=4,caps=False)

def ring(f,u,v,z,r,w,c=BRASS,m=COPPER,lit=BLANK,n=12):
 for j in range(n):
  a,b=2*pi*j/n,2*pi*(j+1)/n
  x=lambda a,t:f.xyz(u+t*cos(a),v,z+t*sin(a))
  f.p.q(x(a,r),x(b,r),x(b,r-w),x(a,r-w),c,lit,m)

def plate(f,text,z,w=None,h=.556,v=.18,color=0x2f302d,trim=BRASS,lit=.214,frame=True):
 w=w or min(.9*f.w,len(text)*h*.926+.291)
 f.box(0,v,z,w,.118,h,color,WOOD)
 if frame:
  for i in (-1,1):
   f.panel(0,v+.065,z+i*(h*.5-.046),w-.091,.019,trim,METAL)
   f.panel(i*(w*.5-.054),v+.066,z,.018,h-.073,trim,METAL)
 ink=min(w-.352,len(text)*h*.864)
 f.print(text,0,v+.072,z,ink,h*.641,GOLD,bulb(TEA,lit),weight=750)
 if w-ink>.702:
  for sign in (-1,1):
   u=sign*(w+ink)*.25
   for j in (-1,1):
    f.blade(u-.085,z,u,z+j*.085,.017,v+.073,trim,COPPER)
    f.blade(u+.085,z,u,z+j*.085,.017,v+.073,trim,COPPER)

def timber_window(f,z,h,style=0,wood=PINE,inner=False,lit=.174,deluxe=False):
 """Glazed opening with alternating restrained fretwork patterns."""
 w=f.w
 if w<.37 or h<.275:return
 frames=max(1,round(w/(.825 if deluxe else 1.19)))
 q=w/frames
 v=.041
 gl=bulb(TEA,lit*(.73 if style%3==2 else 1.))
 f.panel(0,v,z+h/2,w,h,0x405157 if style%4 else 0x425358,WINDOW,gl)
 if style%5 in (0,1):
  # Dark interior fabric and asymmetric light behind the glazing.
  f.panel(0,v+.004,z+h*.77,w,h*.43,0x604635,WINDOW,bulb(WARM,lit*.539))
 for i in range(frames+1):
  x=w*(i/frames-.5)
  if i==0 or i==frames:f.post(x,v+.083,z+h/2,.083,.118,h+.103,wood)
  else:f.panel(x,v+.072,z+h/2,.064,h+.052,wood)
 for j,t in enumerate((0.,.775,1.)):
  if j!=1:f.strip(0,v+.096,z+h*t,w+.18,.122,.092 if not j else .08,wood)
  else:f.panel(0,v+.075,z+t*h,w+.05,.059,wood)
 if inner and not deluxe:return
 for j in range(frames):
  mid=-w*.5+(j+.5)*q
  a=z+h*.783;b=z+h-.02
  if style%4==0:
   k=max(1,round(q/.32));r=min((b-a)*.46,q/k*.481)
   for t in range(k):
    x=mid+((t+.5)/k-.5)*q
    for l in (-1,1):
     for sign in (-1,1):f.blade(x+l*r,(a+b)*.5,x,(a+b)*.5+sign*r,.027,.115,wood)
   f.panel(mid,.118,(a+b)*.5,.026,.17,wood)
  elif style%4==1:
   for t in (-.323,-.114,.114,.323):f.panel(mid+t*q,.119,(a+b)/2,.034,b-a,wood)
  elif style%4==2:
   f.panel(mid,.116,(a+b)*.5,q,.033,wood)
   for sign in (-1,1):
    f.panel(mid+sign*q*.261,.114,(a+b)*.5,.028,b-a,wood)
  else:
   for t in (-.36,.36):
    f.panel(mid+t*q,.116,(a+b)*.5,.033,b-a-.101,wood)
    f.panel(mid,.118,(a+b)*.5+t*(b-a),q*.73,.035,wood)
  if not deluxe and style%3!=2:continue
  for sign in (-1,1):
   f.panel(mid+sign*q*.261,.116,z+h*.378,.028,h*.756,wood)
   f.panel(mid,.118,z+h*(.386+.217*sign),q-.015,.036,wood)
   if deluxe:
    f.panel(mid,.117,z+h*(.386+.162*sign),q-.015,.021,wood)
    f.panel(mid+sign*q*.307,.118,z+h*.378,.017,h*.756,wood)

def shutters(f,z,h,wood=LACQUER,style=0,fancy=False):
 n=max(2,round(f.w/.812))
 for j in range(n):
  w=f.w/n;u=(j+.5)*w-f.w/2
  f.panel(u,.074,z+h/2,w-.02,h,wood)
  f.panel(u,.085,z+.471,w-.132,.726,scaled(wood,.743))
  f.panel(u,.091,z+.465,w-.199,.638,scaled(wood,1.186))
  if fancy:
   for sign in (-1,1):
    f.blade(u+.218*sign,z+.469,u,z+.726,.023,.1,0x946448)
    f.blade(u+.218*sign,z+.469,u,z+.214,.023,.1,0x946448)
  f.panel(u+.5*w-.023,.12,z+h*.5,.052,h,WALNUT)
 timber_window(f,z+.877,h-.877,style,wood,False,.138,fancy)
 f.strip(0,.177,z+.893,f.w,.136,.076,scaled(wood,1.263))
 if f.w>1.4:
  for sign in (-1,1):f.box(sign*.103,.147,z+1.057,.031,.067,.248,BRASS,COPPER)

def wicket(f,z,h,w,wide=False):
 f.panel(0,.035,z+h*.5,w+.15,h+.173,INK,STONE)
 for j in (-1,1):
  u=j*(w*.25+.008)
  f.panel(u,.078,z+h*.5,.5*w-.025,h,LACQUER if wide else CHESTNUT)
  for pos in (.22,h-.218):f.panel(u,.094,z+pos,.5*w-.037,.119,0x522f26)
  for t in (-1,0,1):f.panel(u+t*w*.135,.099,z+h/2,.016,h-.551,WALNUT)
  f.panel(j*.17,.11,z+1.133,.126,.192,BRASS,METAL)
  ring(f,j*.17,.126,z+1.037,.096,.018,0xe4bc69)
 f.strip(0,.183,z+h+.065,w+.36,.14,.153,PINE)
 for sign in (-1,1):f.post(sign*(w*.5+.086),.173,z+h*.5,.151,.148,h+.187,PINE)

def bench(p,x,y,z,a,c=0x795238,w=1.671):
 f=Face.axis(p,x,y,w,a)
 for j in (-1,0,1):f.box(0,j*.126,z+.411,w,.117,.063,c)
 for j in (-1,1):f.box(j*w*.368,0,z+.182,.142,.319,.401,0x80786a,STONE)

def tea_table(p,x,y,z,a,kind=0,chairs=2):
 f=Face.axis(p,x,y,1.,a)
 wood=0x92603c if kind%2 else 0xa47743
 f.box(0,0,z+.703,.765,.658,.076,wood)
 f.box(0,0,z+.619,.689,.608,.116,scaled(wood,.76))
 for i in (-1,1):
  for j in (-1,1):f.box(i*.292,j*.253,z+.308,.055,.055,.705,wood)
 for u in (-.207,.141):
  xx,yy=f.xy(u,.018)
  p.revolve(xx,yy,[(z+.747,.075),(z+.759,.085),(z+.766,.041),(z+.811,.077),(z+.826,.069),(z+.842,.021)],0xf1e8d6,bulb(TEA,.051),CERAMIC,N=7)
 for side in (-1,1) if chairs==2 else (1,):
  seat=Face.axis(p,*f.xy(side*.733,0),1.,a-side*pi*.5)
  c=0xc29459
  seat.box(0,0,z+.423,.476,.433,.056,c)
  seat.box(0,-.203,z+.745,.477,.034,.174,0xaa7443)
  for j in (-1,1):
   seat.box(.218*j,-.194,z+.415,.046,.046,.97,wood)
   seat.box(.218*j,.186,z+.273,.046,.046,.613,wood)
   seat.box(.218*j,-.01,z+.614,.057,.49,.057,c)
  seat.box(0,-.212,z+.872,.552,.049,.048,wood)

def pot(p,x,y,z,r=.27,branch=True):
 p.revolve(x,y,[(z-.039,r*.579),(z+r*.994,r*.895),(z+r*1.231,r),(z+r*1.331,r*.907)],0x6c6553,BLANK,STONE,N=7)
 for i,c in enumerate((0x536936,0x3e613f,0x718535)):
  q=i*2.1
  p.ellipsoid(x+r*.57*cos(q),y+r*.585*sin(q),z+r*1.56,r*.743,r*.626,r*(.64+.231*i),c,BLANK,FOLIAGE,N=5,K=3)
 if branch:
  for j in range(3):
   q=2.09*j;u=x+cos(q)*r*1.18;v=y+sin(q)*r*1.18;h=z+r*(2.63+.392*j)
   p.pipe((x,y,z+r),(u,v,h),r*.069,0x665138,m=WOOD,N=4,caps=False)
   p.ellipsoid(u,v,h,r*.595,r*.714,r*.724,0x6b843e,BLANK,FOLIAGE,N=5,K=3)
