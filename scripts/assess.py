"""Screen-space diagnostics for local architectural interpretation.
Combines numerical terrain labels with mapped building outlines, in metres.
Local axis y points upward on paper. Result is a QC diagram only.
"""
from sino_register import *
from stock import stock
import sino_register as sr
from sitework import *
from PIL import Image, ImageDraw, ImageFont
def diagram(key,xy,angle=0,bounds=(-115,-115,115,115),size=690,step=20,alts=('lc','sino'),mark='',fg=True):
 p=Place(*xy,angle*pi/180)
 l,b,r,t=bounds
 i,j=map(int,key.split('_'))
 lo,bo,hi,up=sr.rect(i,j)
 w=round(size*(r-l)/(t-b))
 n,x=np.mgrid[:size,:w]
 x=l+(x+.5)*(r-l)/w;y=t-(n+.5)*(t-b)/size
 X,Y=p.geo(x,y)
 def img(arr):
  d=len(arr)
  return arr[np.clip(((up-Y)*d/T).astype('i4'),0,d-1),np.clip(((X-lo)*d/T).astype('i4'),0,d-1)]
 def grid(pt):
  return round((pt[0]-l)*w/(r-l)),round((t-pt[1])*size/(t-b))
 cols=np.array([[90,90,90],[36,86,56],[121,156,82],[227,184,88],[113,112,109],[22,113,193],[216,211,192],[92,80,84],[218,193,97],[134,127,125],[178,173,164],[107,109,95],[25,167,70],[204,135,106],[231,231,231]],'u1')
 out=Image.new('RGB',(len(alts)*w,size))
 for m,kind in enumerate(alts):
  if kind=='sino':a=cols[LABELS[img(regrid(i,j,4096))]]
  elif kind=='lc':
   raw=array(key,'lc')
   a=cols[img(raw)] if raw is not None else np.zeros((size,w,3),'u1')
  elif kind=='chm':a=(img(array(key,'chm'))[:,:,None]*np.array([4,14,9])).clip(0,255).astype('u1')
  elif kind=='dem':
   h=sample(ground(),X,Y)
   print('elevation range',h.min(),h.max())
   a=cv2.applyColorMap(np.clip(255*(h-h.min())/max(.01,h.max()-h.min()),0,255).astype('u1'),cv2.COLORMAP_TURBO)[:,:,::-1]
  model=Image.fromarray(a)
  draw=ImageDraw.Draw(model,'RGBA')
  txt=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',10)
  if fg:
   for g,k,*_ in stock(key)[0]:
    u=into(g,p)
    if not u.intersects(sh.box(*bounds)):continue
    for poly in sh.get_parts(u):
     draw.line([grid(v) for v in poly.exterior.coords],(164,15,50,203) if k[0]!='c' else (0,174,255,251),2)
  start=lambda o:ceil(o/step)*step
  for c in range(start(l),r,step):
   draw.line((grid((c,b)),grid((c,t))),(243,229,227,91),1)
   draw.text((grid((c,b))[0],size-18),str(c),font=txt,fill='white',stroke_width=1,stroke_fill='black')
   draw.text((grid((c,t))[0],2),str(c),font=txt,fill='white',stroke_width=1,stroke_fill='black')
  for c in range(start(b),t,step):
   draw.line((grid((l,c)),grid((r,c))),(243,229,227,91),1)
   draw.text((3,grid((l,c))[1]),str(c),font=txt,fill='white',stroke_width=1,stroke_fill='black')
  out.paste(model,(m*w,0))
 out.save('checks/v2/'+mark+'.jpg',quality=96)
