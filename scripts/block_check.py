"""Small map with CHRUC classifications. Blue OSM, red CBMF, grey canopy hatching.
For spotting mismatches only. Off-nadir labels can be displaced dozens of m.
"""
import sys
from base import rect
from surface_data import array
import shapely as s, numpy as np
from PIL import Image,ImageDraw,ImageFont
from stock import stock
from pathlib import Path
def check(key,bbox,prefix,scale=2,include=False,roads=False):
 l,b,r,u=rect(*map(int,key.split('_')))
 x0,y0,x1,y1=bbox
 sh=s.box(*bbox)
 f=lambda x,y:(round((x-x0)*scale),round((y1-y)*scale))
 xy=f(x1,y0)
 raster=np.full((*xy[::-1],3),238,dtype=np.uint8)
 for n in ['lc','chm']:
  data=array(key,n)
  if data is None:continue
  h=(r-l)/len(data)
  coord=lambda x,y:(round((x-l)/h),round((u-y)/h))
  part=np.array(Image.fromarray(data).crop((*coord(x0,y1),*coord(x1,y0))).resize(xy,0))
  if n=='lc':
   for i,c in enumerate([(220,220,220),(154,192,137),(186,217,149),(203,200,163),(187,174,138),(120,187,217),(102,106,108),(206,199,188),(225,212,157),(181,186,178)]):raster[part==i]=c
  else:
   canopy=part>=6
   raster[canopy]=(raster[canopy]*.65+np.array([3,60,8])).clip(0,255)
 img=Image.fromarray(raster)
 pen=ImageDraw.Draw(img)
 fnt=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
 g,removed,*_=stock(key)
 if roads:
  import pyogrio
  db=pyogrio.raw.read('city/Chengdu_vectors.gpkg',layer='road',bbox=bbox)
  for way in s.from_wkb(db[2]):
   for line in s.get_parts(way.intersection(sh)):
    if s.get_type_id(line)==1:pen.line([f(*uv)for uv in line.coords],fill='#ffffff',width=2)
 labels=[]
 for a,oid,name,h,*tail in g+(removed if include else []):
  if not a.intersects(sh) or a.area<28:continue
  color='#b92d12' if oid[0]=='c' else '#002676'
  for ring in s.get_parts(a):
   pen.line([f(x,y)for x,y in ring.exterior.coords],fill=color,width=2)
  xx,yy=f(*a.representative_point().coords[0])
  if a.area>max(60,100/scale):labels.append(((xx,yy),oid[0]+oid[-4:],color))
 for point,txt,col in labels:pen.text(point,txt,fill=col,font=fnt,anchor='mm',stroke_width=1,stroke_fill='#ffffff')
 img.save(Path('checks/v2')/(prefix+'.jpg'),quality=95)
if __name__=='__main__':check(sys.argv[1],tuple(map(int,sys.argv[2:6])),sys.argv[6],float(sys.argv[7]),'inc' in sys.argv,'ways' in sys.argv)
