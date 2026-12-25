"""Small planting groups shared by manual sites. Tree heights and locations
are illustrative. Store in the model extras to use the same species engine
as the city's canopy, with editable coordinates in the project CRS.
"""
from sitework import *
class Garden:
 def __init__(self,p,seed=913):
  self.p=p;self.s=random.Random(seed);self.sites=[];self.bands=[]
 def clear(self,x,y,w,d,a=0):
  p=self.p
  self.bands.append([round(u,5) for u in (*p.geo(x,y),w*.5,d*.5,p.co*cos(a)-p.si*sin(a),p.si*cos(a)+p.co*sin(a))])
 def tree(self,x,y,h,r,kind=None,z=None):
  p=self.p
  x0,n0=p.geo(x,y)
  if z is None:z=p.surface(x,y)+.08
  index=self.s.choice([0,0,1,0,1,2]) if kind is None else kind
  self.sites.append([round(x0,3),round(n0,3),round(z+p.elev,3),round(h,2),round(r,2),index,self.s.randrange(254)])
 def export(self):
  return dict(planting=self.sites,openings=self.bands)
